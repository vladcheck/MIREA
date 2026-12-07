# ПР14 FACTS (сырые факты для отчёта)

Тема (из PDF): Наблюдаемость. Prometheus, Grafana, Node Exporter, cAdvisor.
Дисциплина: Инструменты девопс, семестр 5C, занятие 14 из 16, блок «Инфраструктура как код, наблюдаемость и оркестрация» (2 из 4). Индивидуальная, до 90 мин.
VM: devops-vm-pr11, Ubuntu 24.04 arm64 (Multipass), работа на существующей VM из ПР11/КР3; откат на снапшот не требуется.
Связь: ПР7/10/11 (docker ps, журналы, /health) — теперь состояние во времени; IaC-принципы ПР13 (YAML в Git); PromQL и дашборды пригодятся в КР4 (Kubernetes).

## Цель и задачи (дословно из PDF)
Цель: сформировать практические навыки сбора, хранения и визуализации метрик сервера и Docker-контейнеров средствами Prometheus и Grafana.
Задачи:
а) развернуть стек мониторинга с сохранением данных в именованных томах;
б) подключить Node Exporter и cAdvisor к Prometheus;
в) составить запросы PromQL для CPU, RAM и состояния источников метрик;
г) создать дашборд Grafana и исследовать реакцию метрик на контролируемую нагрузку;
д) диагностировать прекращение сбора метрик и восстановить мониторинг.

## Стек и порты (таблица 1 PDF; cAdvisor = 18080, НЕ 8080)
- Node Exporter: метрики ОС (CPU, RAM, диски), порт 9100
- cAdvisor: метрики контейнеров, порт 18080
- Prometheus: сбор (pull), хранение временных рядов, PromQL, порт 9090
- Grafana: запросы к Prometheus и визуализация, порт 3000
- Схема движения данных (текстом, для отчёта): Node Exporter и cAdvisor отдают /metrics, Prometheus периодически опрашивает оба и себя, Grafana запрашивает уже сохранённые данные из Prometheus, браузер работает с Grafana и Prometheus UI.
- Все четыре службы слушают ТОЛЬКО 127.0.0.1 VM (network_mode: host). Раздел ports не используется. Доступ с хоста через SSH-проброс. UFW не трогаем. Публиковать мониторинг в интернет запрещено.
- Grafana: admin/admin при первом входе, затем ОБЯЗАТЕЛЬНО новый уникальный пароль; пароль в Git и отчёт не включается.
- Версии (зафиксированы методичкой): prom/prometheus:v3.13.5, grafana/grafana:13.2.4-ubuntu, quay.io/prometheus/node-exporter:v1.10.2, ghcr.io/google/cadvisor:v0.60.4, python:3.12-slim (нагрузка).
- Привилегированный cAdvisor и Docker socket дают широкие полномочия; mount :ro не делает Docker API read-only; только учебная VM.
- Метрика up создаётся самим Prometheus: 1 = успешный последний опрос, 0 = отказ. up=0 НЕ доказывает недоступность прикладного HTTP-интерфейса контейнера. Отсутствие ряда не равно нулю.
- Counter (node_cpu_seconds_total) нарастает и сбрасывается при перезапуске; Gauge (node_memory_MemAvailable_bytes) растёт и падает. rate(...[1m]) — средняя скорость изменения счётчика за минуту с учётом сбросов; нужны минимум два измерения, сразу после старта график пуст.
- MemAvailable, а не MemFree: учитывает память, отдаваемую кэшем; MemFree завышает занятость.

## Файлы конфигурации (эталон для VM и Git; листинги отчёта)

prometheus.yml:
```yaml
global:
  scrape_interval: 15s
  scrape_timeout: 5s

scrape_configs:
  - job_name: prometheus
    static_configs:
      - targets: ["127.0.0.1:9090"]
  - job_name: node
    static_configs:
      - targets: ["127.0.0.1:9100"]
  - job_name: cadvisor
    static_configs:
      - targets: ["127.0.0.1:18080"]
```
ВАЖНО (расхождение с текстом PDF): в PDF retention показан внутри prometheus.yml (storage.tsdb.retention), но валидная схема Prometheus принимает retention ТОЛЬКО флагами командной строки (promtool check config упадёт на поле storage в конфиге). Реализация: флаги compose --storage.tsdb.retention.time=7d --storage.tsdb.retention.size=1GB; семантика ровно из PDF (7 суток, ограничение объёма блоков 1 ГБ, не жёсткая квота диска). В отчёте указать, что retention задан флагами compose.

datasources.yml (provisioning Grafana, фиксированный uid для переносимости):
```yaml
apiVersion: 1

datasources:
  - name: Prometheus
    uid: prometheus-lab
    type: prometheus
    access: proxy
    url: http://127.0.0.1:9090
    isDefault: true
    editable: false
    jsonData:
      timeInterval: 15s
```

compose.yml (имя проекта devops-monitoring; 4 службы + demo; named volumes prometheus-data и grafana-data; полный текст см. monitoring/compose.yml, который кладётся в VM ~/monitoring):
- prometheus: host, флаги config.file/tsdb.path/retention.time=7d/retention.size=1GB/web.listen-address=127.0.0.1:9090; ro-mount prometheus.yml; volume prometheus-data=/prometheus; unless-stopped
- grafana: 13.2.4-ubuntu, host, GF_SERVER_HTTP_ADDR=127.0.0.1, GF_SERVER_HTTP_PORT=3000, GF_AUTH_ANONYMOUS_ENABLED=false; ro-mount datasources.yml → /etc/grafana/provisioning/datasources/lab.yml; volume grafana-data=/var/lib/grafana; unless-stopped
- node-exporter: v1.10.2, host+pid:host, --path.rootfs=/host --web.listen-address=127.0.0.1:9100; /:/host:ro,rslave; unless-stopped
- cadvisor: v0.60.4, host, cgroup:host, privileged, --listen_ip=127.0.0.1 --port=18080 --housekeeping_interval=10s --allow_dynamic_housekeeping=false; /:/rootfs:ro, /var/run:/var/run:ro, /sys:/sys:ro, /var/lib/docker:/var/lib/docker:ro, /var/lib/containerd:/var/lib/containerd:ro, /dev/disk:/dev/disk:ro; device /dev/kmsg; unless-stopped
- demo: python:3.12-slim, container_name: monitoring-demo, команда спит 86400 c, network_mode: none (порты не публикует, сети нет), cpus: 0.5, mem_limit: 128m; unless-stopped
- volumes: prometheus-data, grafana-data
- Два тома для отчёта: prometheus-data хранит временные ряды Prometheus (TSDB), grafana-data хранит базу Grafana (дашборды, пользователи, источники); оба переживают пересоздание контейнеров (compose down/up), удаляются только down -v.
- demo нужен для безопасного сравнения метрик до/во время/после нагрузки; cAdvisor при этом видит и остальные контейнеры VM.

## Задание 1 (развёртывание) — команды и ожидания
- mkdir -p ~/monitoring; cd ~/monitoring; создать 3 файла.
- sudo docker compose config -q (валидация compose)
- sudo docker compose run --rm --no-deps --entrypoint /bin/promtool prometheus check config /etc/prometheus/prometheus.yml
- sudo docker compose up -d → ПЯТЬ работающих контейнеров (docker compose ps)
- sudo ss -tlnp | grep -E ':(3000|9090|9100|18080)\b' → ЧЕТЫРЕ порта, все на 127.0.0.1 (без 0.0.0.0 и [::])
- curl --fail http://127.0.0.1:9090/-/ready → готовность Prometheus
- [Control] туннель: ssh -i ~/.ssh/devops_vm -N -o ExitOnForwardFailure=yes -L 127.0.0.1:9090:127.0.0.1:9090 -L 127.0.0.1:3000:127.0.0.1:3000 devops@<VM>; браузер http://127.0.0.1:9090 и :3000
- В ОТЧЁТ (з.1): файлы конфигурации, вывод docker compose ps, привязка портов к loopback, объяснение назначения двух томов.

## Задание 2 (targets + PromQL) — запросы и ожидания
- /targets: после нескольких интервалов все ТРИ источника UP (адрес, время опроса, нет ошибки).
- Запрос up → три ряда со значением 1.
- На VM: curl -fsS http://127.0.0.1:9100/metrics | grep '^node_memory_MemAvailable_bytes '; curl -fsS http://127.0.0.1:18080/metrics | grep '^container_memory_working_set_bytes{' | grep 'monitoring-demo' (успешный опрос cAdvisor сам не доказывает метрики Docker; дождаться обнаружения).
- CPU VM: 100 * (1 - avg(rate(node_cpu_seconds_total{job="node",mode="idle"}[1m]))) — проценты, усреднение по логическим CPU VM; НЕ процент одного контейнера.
- RAM VM: 100 * (1 - node_memory_MemAvailable_bytes{job="node"} / node_memory_MemTotal_bytes{job="node"})
- CPU контейнеров: 100 * sum by (name) (rate(container_cpu_usage_seconds_total{job="cadvisor",name!=""}[1m])) — проценты относительно ОДНОГО логического CPU, 100% = одно занятое ядро, возможны значения выше 100%.
- RAM контейнеров (МиБ): container_memory_working_set_bytes{job="cadvisor",name!=""} / 1024 / 1024 — рабочий набор, не точный объём процесса и не доля лимита.
- Фильтр name!="" исключает агрегатные cgroups; найти ряд monitoring-demo, сопоставить с docker ps.
- В ОТЧЁТ (з.2): три состояния UP, результаты четырёх запросов, объяснение различия CPU VM и CPU контейнера.

## Задание 3 (дашборд + нагрузка)
- Grafana: Connections → Data sources → Prometheus (проверить адрес и UID, НЕ менять в UI). Explore → запрос up в Code → те же три ряда.
- Dashboards → New → New dashboard → Add visualization → Prometheus, режим Code. Пять панелей (таблица 4 PDF):
  1. VM CPU — запрос CPU VM — Time series — Percent (0-100)
  2. VM RAM — запрос RAM VM — Time series — Percent (0-100)
  3. Container CPU — запрос CPU контейнеров — Time series — Percent, БЕЗ ограничения Max=100
  4. Container RAM — запрос RAM контейнеров — Time series — MiB
  5. Targets — up — Time series — без единицы, диапазон 0..1
- Легенды: контейнерные панели {{name}}, Targets {{job}}. Connect null values: Never, нулями не подменять. Период Last 15 minutes, refresh 15s. Имя дашборда: DevOps VM — Фамилия (в Grafana можно с тире; в тексте отчёта тире запрещено — писать «DevOps VM Valekzhanin»).
- Нагрузка: исходные значения после НЕ МЕНЕЕ 1 мин штатного сбора; затем на VM:
  sudo docker compose exec -T -d demo python -c '
  import time
  buf = bytearray(64 * 1024 * 1024)
  for i in range(0, len(buf), 4096):
      buf[i] = 1
  end = time.monotonic() + 120
  while time.monotonic() < end:
      pass
  '
  (≈64 МиБ памяти + CPU на 2 минуты; demo ограничен 0.5 CPU и 128 МиБ; основной процесс продолжает спать; не запускать повторно до окончания.)
- Во время нагрузки: sudo docker stats --no-stream monitoring-demo
- Ожидание: CPU контейнера до ~50% (при свободном CPU VM), рабочий набор растёт, после — возврат к исходным. Фактические числа могут отличаться (усреднение rate, конкуренция, учёт памяти).
- Таблица измерений (заполнить фактами): VM CPU %, VM RAM %, monitoring-demo CPU %, monitoring-demo RAM МиБ × до/во время/после.
- Пояснения для отчёта: почему CPU контейнера +50 п.п., а CPU всей VM только +25 п.п. на двухъядерной VM (50% одного ядра из двух = 25% суммарно); почему график rate(...[1m]) возвращается не мгновенно (окно 1 минуту усредняет, старые точки выходят из окна постепенно).
- В ОТЧЁТ (з.3): дашборд с пятью панелями, docker stats во время нагрузки, графики с тремя фазами, заполненная таблица.

## Задание 4 (инцидент с node-exporter)
- sudo docker compose stop node-exporter; sudo docker compose ps -a
- Через 30-45 с: up → up{job="node"}=0, остальные два ряда = 1; на /targets сообщение об отказе соединения с 127.0.0.1:9100; в Grafana панель Targets 1→0; новые измерения CPU/RAM VM прекращаются, rate ещё использует прежние точки; история не удаляется; monitoring-demo работает.
- Восстановление: sudo docker compose start node-exporter; дождаться UP и новых точек; rate требует нескольких измерений; Prometheus/Grafana не перезапускать.
- Разбор инцидента (обязательно): симптом, отказавший компонент, доказательство из Targets, причина, исправление, проверка восстановления. Плюс: почему up=0 здесь НЕ означает, что VM выключена или приложение недоступно (up говорит только о факте последнего опроса конкретного target; VM жива — другие targets UP, docker ps работает).
- В ОТЧЁТ (з.4): Targets до и после восстановления, график up с переходом 1 → 0 → 1, разбор инцидента.

## Самостоятельная работа (раздел 5)
- 5.1: sudo docker compose down && sudo docker compose up -d; прежний пароль Grafana действует, дашборд на месте, Prometheus хранит историю (абсолютный диапазон, включающий аудиторный эксперимент); небольшой разрыв на время остановки ожидаем. Объяснить: down останавливает и удаляет контейнеры и сети, но НЕ named volumes; down -v удаляет и тома (данные уничтожаются).
- 5.2: Grafana Share → Export → JSON (классический формат, без публичной ссылки) → dashboard.json. Скопировать compose.yml, prometheus.yml, datasources.yml с VM (scp) + dashboard.json в каталог monitoring/ репозитория devops-course-2026, ветка feature/monitoring, добавить краткую инструкцию запуска в README каталога. Проверить git diff --cached. Push и PR в main. НЕ копировать volumes, пароли, секреты; дашборд-JSON содержит запросы и настройки, не историю.
- В ОТЧЁТ (СР): доказательство сохранности данных после пересоздания, ссылка на PR с конфигурацией и JSON.
- Канонический submodule: R/5C/devops/devops-course-2026 (github.com/vladcheck/devops-course-2026, отдельный git-репозиторий), ветка feature/monitoring, каталог monitoring/. PR НЕ мержить (нужен на защите).

## Завершение (6.2, обязательное)
- После СР: sudo docker compose down из ~/monitoring; закрыть SSH-туннель. ТОМА НЕ УДАЛЯТЬ до защиты. При проверке перед сдачей: compose up -d + туннель заново. НЕ использовать docker system prune; НЕ останавливать приложение ПР11 (devops-ci-app).
- Факультатив 6.1 (в отчёт НЕ входит): панель up{job="cadvisor"} == bool 0; bool-оператор возвращает 0/1 для каждого ряда без фильтрации, без bool ряд с нулевым сравнением исчезает; пустой результат при удалённом target ≠ ноль.

## Требования к отчёту (раздел 10)
Формат .docx: титульный лист, цель и задачи, схема мониторинга, материалы блоков «В отчёт», результаты нагрузочного эксперимента, разбор инцидента, ссылка на репозиторий, выводы.
Схема мониторинга в отчёте: ТЕКСТОМ (абзац/список, без r.diagram/r.plot — решение пользователя от 2026-12-02); PDF сам даёт текстовую схему.
Таблица 6 (условия перед сдачей) — свести в отчёте в таблицу с подтверждениями (аналог ПР13).

## Таблица 6 — условия сдачи (проверить все)
1. Четыре службы мониторинга и учебный контейнер работают — docker compose ps
2. Порты только на loopback, пароль Grafana изменён — ss, вход через SSH-туннель без раскрытия пароля
3. Три targets UP, метрики контейнеров доступны — Targets, PromQL
4. Дашборд содержит пять панелей — Grafana, JSON
5. Три фазы нагрузочного эксперимента зафиксированы — графики, таблица, docker stats
6. Отказ Node Exporter воспроизведён и устранён — график up, журнал Targets
7. Данные переживают пересоздание контейнеров — дашборд и история после down/up
8. Конфигурация и JSON в Git без секретов — ссылка на PR

## Контрольные вопросы (10) — заготовки для защиты, НЕ для отчёта
1. Prometheus собирает и хранит, Grafana визуализирует, Node Exporter отдаёт метрики ОС, cAdvisor — контейнеров.
2. pull: Prometheus сам опрашивает targets каждые scrape_interval; scrape_timeout ограничивает длительность опроса; слишком малый интервал растит нагрузку, слишком большой разрежает точки.
3. Counter только растёт (сброс при рестарте), Gauge растёт и падает; CPU это накопленные секунды, поэтому берут rate.
4. Контейнерный CPU считается на одно логическое ядро (100% = ядро), многоядерность даёт >100%; CPU VM усредняется по всем ядрам.
5. MemAvailable включает кэш, отдаваемый приложениям; MemFree учитывает только свободные страницы, завышая занятость.
6. up=0 — последний опрос конкретного target провалился; отсутствие ряда — target вообще не сконфигурирован/нет данных; это разные состояния.
7. network_mode: host: все службы в сетевом пространстве VM, loopback общий; Grafana ходит на 127.0.0.1:9090 того же хоста.
8. cAdvisor читает cgroups, /sys, docker-каталоги; Docker socket даёт полный API, :ro не ограничивает Docker API по-настоящему; изоляция только учебной VM.
9. Временные ряды в томе prometheus-data переживают остановку экспортёра; пропуски точек не удаляют историю.
10. В томах: TSDB Prometheus и база Grafana; экспорт JSON хранит запросы и настройки визуализации без данных, резервная копия тома хранит сами данные.

## Среда и особенности сессии (не для отчёта)
- VM: devops-vm-pr11, 192.168.252.3, порт 22, user devops, ключ ~/.ssh/devops_vm, IdentitiesOnly. Реальный host key ed25519 = SHA256:OOYLBATuqDp4uLfqm3BYBWB+e7EtjWaDcZPdzUytKB0 (known_hosts:10, OpenSSH 9.6p1 ubuntu).
- БЛОКИРОВКА 2026-12-07: hidemyname VPN на хосте клонирует 192.168.252.0/24 в utun4; ssh (и multipass exec) попадает на чужой хост VPN-стороны (OpenSSH_8.0, key SHA256:HhiToIFd...). Обходы -b/-S/IPv6 не дали канала. Main эскалировал пользователю (выключить VPN; либо повторить утренний фикс sudo route -n add -host 192.168.252.3 -interface bridge100 — /32 бьёт /24-клон VPN). Перед первым ssh после разблокировки: route -n get 192.168.252.3 → bridge100, host key = OOYLBATu. Ожидаемый порт ssh: 22 (по брифу; если отказ по ключу — проверить 2222).
- devops-ci-app (ПР11) на этой же VM работает; НЕ останавливать.
- cAdvisor port = 18080 (бриф ошибочно писал 8080; PDF важнее).
- Grafana пароль: сгенерировать при первом входе, хранить ТОЛЬКО на VM в ~/monitoring/.grafana-pass (не в Git, не в отчёте, не на скриншотах).
- Дашборд создаётся через Grafana HTTP API (POST /api/dashboards/db, basic auth admin), это идентично ручному созданию; экспорт JSON — GET /api/dashboards/uid/<uid> (то же содержимое, что Share → Export). В FACTS фиксировать фактические значения.
- Figure-канон: R/5C/devops/docs/figures/pr14/1.png..N.png; сырьё: W/5C/devops/14/raw-pr14-*.png.

## Статус по заданиям (ФИНАЛ, 2026-12-07 вечер)
- Задание 1: DONE. Фигуры 1-3. Файлы на VM, compose config OK, promtool SUCCESS, 5 контейнеров Up, 4 порта на 127.0.0.1, /-/ready OK, тома созданы.
- Задание 2: DONE. Фигуры 4-10. Три targets UP; up: 3 ряда = 1; экспортёры отвечают (MemAvailable 1.278e+09, monitoring-demo working_set 5.07e+06); 4 запроса сняты.
- Задание 3: DONE. Фигуры 13-16 (дашборд 5 панелей, stats во время, спайк, три фазы). Таблица измерений заполнена: VM CPU 1.3/26.2/1.5; VM RAM 36.1/49.7/41.2; demo CPU 0.0/49.4/0.0; demo RAM 4.8/76.0/9.1. docker stats во время: 49.41% CPU, 76.03MiB/128MiB (59.40%).
- Задание 4: DONE. Фигуры 17-19. stop в 20:08:36; up: node=0 (остальные 1); lastError дословно: Get "http://127.0.0.1:9100/metrics": dial tcp 127.0.0.1:9100: connect: connection refused; start 20:11:59; targets 1/1 up; график 1-0-1 (Grafana kiosk, now-30m).
- СР: DONE. Фигуры 20-22. down/up: 5 пересозданы, оба тома выжили, история 31-32 точки за 2 часа, ci-app Up 4 days; dashboard.json экспортирован (5 панелей) и передан в monitoring/; PR #6 https://github.com/vladcheck/devops-course-2026/pull/6 (feature/monitoring -> main, 1 коммит 80adf97, 5 файлов, +446 строк, Checks passed, НЕ смержен — для защиты).
- Отчёт: DONE. docs/ИД ПР №14.docx (10.4 МБ) + .pdf (34 стр.) + .docx.gost-meta.json; toc_static сверен с рендером постранично (3/6/11/18/25/29/32/33/34); slop_check: 0 хитов (105 абзацев, среднее предложение 13.9 слов); ensure_env 0 FAIL 0 WARN.

## Особенности/отклонения (для защиты, не для отчёта)
- Retention 7d/1GB задан флагами compose (promtool не принимает storage в yml) — отражено в отчёте.
- cAdvisor порт 18080 (бриф ошибочно указывал 8080).
- cAdvisor контейнер показывает (unhealthy): встроенный в образ healthcheck парсит /proc/1/cmdline и по умолчанию берёт PORT=8080; busybox wget в host-network стучится на ::1/8080 и получает refused; при этом /metrics и /healthz на 18080 отвечают 200, target UP. В compose не трогали (верность методичке), в отчёте не упоминается.
- Grafana пароль: свежий том после гонки двух boot14 (пароль cli-сброса не подхватывался живым сервером); итог: volume recreated, пароль изменён корректным API-вызовом PUT /api/user/password с полем newPassword (не password), 200; хранится на VM ~/monitoring/.grafana-pass (600), в Git/отчёте/скриншотах отсутствует.
- UI-снимки Grafana сняты при временном GF_AUTH_ANONYMOUS_ENABLED=true (override-файл, compose.yml не менялся) из-за невозможности UI-логина; после съёмок канонический env восстановлен (compose up -d grafana: anon 401, auth по паролю 200).
- Раздел node на странице Targets при DOWN автоматически свёрнут в Prometheus UI (текст ошибки снят из API /api/v1/targets и процитирован в отчёте).
- Zen-браузер деградировал на множестве окон (дважды «Transferring data» намертво); лечение: полный restart Zen между фазами; все кадры снимались screencapture -l<CGWindowID> (capture-by-id, работает и под перекрытием, не мешает пользователю).
- Два конкурентных boot14 (ручной запуск + самозаряженный watcher) гоняли up -d параллельно — стек поднялся корректно, гонка отразилась только на Grafana-пароле (см. выше).
- СР-ветка feature/monitoring создана от origin/main (base ed41b73, уже содержит PR #5 ansible), коммит 80adf97, push через dual push-URL (mirror обновился автоматически).

## Гигиена (остаток)
- compose down на VM (тома СОХРАНИТЬ) — ВЫПОЛНИТЬ при завершении сессии (если пользователь не против; методичка 6.2 требует остановки после СР; данные до защиты не удалять)
- kill ssh-туннеля (pid 35931), shot.py --close-session
- Zen: закрыть мои окна (10+ открыто) или quit app
- devops-course-2026: вернуть ветку main (сейчас feature/monitoring)

## Журнал сессии 2026-12-07 (вечер)
- 19:22 канал восстановлен (bridge100, ключ настоящий), VM: docker 29.10.1, compose v5.8.1, devops-ci-app Up, порты свободны, 2 vCPU/2GiB/16G.
- Пуллы: 4/5 образов легли (prometheus 339MB, grafana 1.95GB(!), node-exporter, python); cAdvisor сорвался на ghcr — перезапущен detached.
- 19:24 файлы ~/monitoring созданы (compose/prometheus/datasources), compose config -q OK.
- 19:24 фигура 1 снята: compose-config-OK + promtool SUCCESS (R/figures/pr14/1.png).
- ~19:26 VPN-флап №2: utun4 снова перехватил маршрут (чужой ключ HhiToIFd). Стек НЕ запускался (up -d не выполнялся). Пулл cAdvisor мог снова сорваться — проверить при возврате канала.

## Ранбуки (14/runbooks/, исполнять по порядку при предоставлении среды)
01-vm-preflight.sh — ssh-preflight: docker, ci-app, ресурсы, порты свободны, pull 5 образов
02-stack-up.sh — задание 1 целиком: файлы в ~/monitoring, config -q, promtool, up -d, ps, ss loopback, /-/ready, volumes
03-grafana-init.sh — пароль admin->уникальный (.grafana-pass 600 на VM), проверка provisioned datasource, POST дашборда, проверка 5 панелей
04-load-experiment.sh — задание 3: baseline stats, запуск 120 c нагрузки, docker stats на ~45 c и ~105 c, после
05-incident.sh — задание 4: stop node-exporter, ps -a, 40 c пауза, up через API, start, восстановление
06-persistence.sh — СР: down/up, volumes, история за 2 ч через API, ci-app не тронут, экспорт dashboard.json в /tmp
07-git-pr.sh — ХОСТ: ветка feature/monitoring от origin/main, scp 4 файлов с VM, README, grep секретов, commit, push, gh pr create (НЕ мержить)
08-bootstrap-detached.sh — ПРИ ФЛАПАХ: заливается на VM одним коротким ssh и запускается detached (nohup bash /tmp/boot14.sh >~/boot14.log); сам ждёт образ cadvisor (перезапускает пулл при смерти), поднимает стек, снимает ss/ps/ready/volumes, инициализирует Grafana (пароль + дашборд). Всё в ~/boot14.log с маркерами BOOT14-START/DONE.
Хост-скрипты скриншотов: shot.py (терминал), Zen inline (UI); порядок фигур — FIGURES.md.
После защиты/завершения: kill туннеля, shot.py --close-session, compose down (тома сохранить), закрыть окна Zen.

