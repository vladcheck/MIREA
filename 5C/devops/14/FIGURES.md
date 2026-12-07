# ПР14 FIGURES — план нумерации 1..21 (резерв с начала, менять порядок нельзя)

Канонические нумерованные копии: `5C/devops/docs/figures/pr14/1.png .. 21.png` (использует build_pr14.py).
Сырые оригиналы: `5C/devops/14/raw-pr14-<slug>.png`.
Терминальные кадры — shot.py (Terminal.app сессия); Grafana/Prometheus UI — Zen inline-рецепт; всё проверять чтением PNG.

| № | Raw slug (14/) | Что показывает | «В отчёт» пункт |
|---|----------------|----------------|-----------------|
| 1 | pr14-promtool-config | docker compose config -q (пусто = валидно) + promtool check config: SUCCESS | з.1 проверка конфигурации |
| 2 | pr14-compose-ps | docker compose ps: пять контейнеров Up (prometheus, grafana, node-exporter, cadvisor, monitoring-demo) | з.1: вывод docker compose ps |
| 3 | pr14-ports-ready | ss -tlnp: четыре порта 127.0.0.1:3000/9090/9100/18080, без 0.0.0.0/[::] + curl /-/ready: Prometheus Server is Ready | з.1: привязка портов к loopback |
| 4 | pr14-targets-up | Prometheus UI Status → Targets: три UP (prometheus, node, cadvisor), время последнего опроса, ошибок нет | з.2: три состояния UP |
| 5 | pr14-query-up | Prometheus /query up: три ряда, все value = 1 | з.2: запрос up |
| 6 | pr14-exporters-curl | На VM: curl 9100/metrics node_memory_MemAvailable_bytes + curl 18080/metrics с monitoring-demo | з.2: экспортёры возвращают метрики |
| 7 | pr14-query-vm-cpu | /query CPU VM (100*(1-avg(rate idle[1m]))) со значением | з.2: результат запроса |
| 8 | pr14-query-vm-ram | /query RAM VM (100*(1-MemAvailable/MemTotal)) со значением | з.2: результат запроса |
| 9 | pr14-query-container-cpu | /query CPU контейнеров (sum by name rate[1m]), ряды c именами Docker | з.2: результат + фильтр name!="" |
| 10 | pr14-query-container-ram | /query RAM контейнеров (/1024/1024), ряд monitoring-demo в МиБ | з.2: результат |
| 11 | pr14-grafana-datasource | Grafana Connections → Data sources → prometheus-lab: URL http://127.0.0.1:9090, UID | з.3 шаг 3.1 |
| 12 | pr14-grafana-explore-up | Grafana Explore, запрос up (Code): те же три ряда | з.3 шаг 3.1 |
| 13 | pr14-dash-before-load | Дашборд DevOps VM — Valekzhanin, пять панелей, исходные значения после ≥1 мин сбора | з.3: дашборд 5 панелей |
| 14 | pr14-load-stats | Запуск нагрузки (exec -T -d demo python ...) + docker stats --no-stream monitoring-demo во время нагрузки | з.3: docker stats |
| 15 | pr14-dash-during-load | Дашборд во время нагрузки: CPU контейнера ~50%, RAM вырос | з.3: фаза нагрузки |
| 16 | pr14-dash-three-phases | Дашборд, диапазон покрывает весь эксперимент: три фазы (до/рост/спад) на панелях Container CPU/RAM | з.3: графики с тремя фазами |
| 17 | pr14-targets-down | Prometheus /targets: node DOWN, сообщение о соединении с 127.0.0.1:9100 (connection refused) | з.4: доказательство из Targets |
| 18 | pr14-up-graph-recovery | График up в Prometheus за диапазон инцидента: переход 1 → 0 → 1 | з.4: график up |
| 19 | pr14-targets-restored | Prometheus /targets после восстановления: node снова UP, новых ошибок нет | з.4: Targets после восстановления |
| 20 | pr14-down-up-persist | compose down && up -d && compose ps: контейнеры пересозданы, работают | СР: пересоздание |
| 21 | pr14-persist-after-recreate | Grafana после пересоздания: дашборд на месте (вход под прежним паролем), история Prometheus за диапазон эксперимента видна | СР: сохранность данных |
| 22 | pr14-pr-monitoring | PR в devops-course-2026 (feature/monitoring → main): каталог monitoring/ с compose.yml, prometheus.yml, datasources.yml, dashboard.json, README | СР: ссылка на PR |

Резерв сверх плана (23+) — факультатив/пересъёмки не в отчёт.
Примечания:
- 14: терминальный кадр shot.py; команда нагрузки видна в истории окна.
- 16/18/20: диапазон времени в UI выставить так, чтобы покрывал эксперимент/инцидент (абсолютный диапазон допустим, методичка разрешает).
- 21: снимок после push ветки feature/monitoring; PR остаётся открытым.
