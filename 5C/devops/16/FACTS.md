# КР4 FACTS (сырые факты для отчёта)

Тема (из PDF): Инфраструктура как код, GitOps и наблюдаемость. Terraform + Argo CD + Prometheus + Grafana.
Дисциплина: Инструменты девопс, 5 семестр 2026/2027, занятие 16 из 16, блок «Инфраструктура как код, наблюдаемость и оркестрация» (4 из 4). Индивидуальная, 45 мин + защита 5–7 мин. ПР16 = КР4.
Среда: локально Mac (arm64), кластер k3d devops15 (унаследован от ПР15), VM НЕ нужна (PDF: «VM из ПР № 14 не требуется»).
Источник задания: W/5C/devops/16/sources/«Практическая работа №16_Контрольная работа №4.pdf» (= DEV_16_KR_4.md, текст 1:1 сверен с gitverse-клоном /tmp/DevOps_2026, 264 строки).
Связь: КР4 объединяет ПР13 (Terraform GitHub), ПР14 (Prometheus/Grafana), ПР15 (Argo CD GitOps).

## Идентификаторы
- github_owner: vladcheck; <login> = vladcheck; фамилия латиницей = valekzhanin (версия 1.2.0-valekzhanin)
- Новый репозиторий КР: devops-gitops-exam (создаётся Terraform); namespace приложения: devops16; namespace мониторинга: monitoring16
- Application: exam-web (в ns argocd); Deployment остаётся demo-web
- Каталог Terraform КР: terraform-github-exam (локальный, вне Git репозитория курса)
- Кластер: devops15 (k3s v1.35.9+k3s1, узел k3d-devops15-server-0), контекст k3d-devops15
- Argo CD v3.6.1 живой из ПР15, приложение demo-web (ns devops-demo) Synced/Healthy — НЕ ТРОГАЕМ (PDF: «существующие ресурсы ПР № 13–15 не изменяются»)

## Отклонения PDF ↔ реальность (пополнять по ходу)
1. **DEV_16_monitoring.yml не существует в распределённых материалах** (2026-12-07): gitverse-репозиторий dgimatdinov/DevOps_2026 содержит ТОЛЬКО 17 .md файлов (клон /tmp/DevOps_2026, git clone --depth 1 OK, git-протокол обходит веб-заглушку 429); вложение СДО работы «Контрольная работа №4» (id=942578, due 2026-12-21) — только PDF методички. Файл ВОССТАНОВЛЕН по описанию PDF: Deployment+Service Prometheus/Grafana, ConfigMap (prometheus.yml: job kubelet, /metrics/resource через API-proxy kubernetes.default.svc:443, bearer-токен SA + TLS ca.crt, server_name kubernetes.default.svc; metric_relabel keep __name__ ∈ {container_cpu_usage_seconds_total, container_memory_working_set_bytes} ∧ namespace=devops16 ∧ container=web), ConfigMap datasource Grafana (Prometheus → http://prometheus:9090), SA kubelet-metrics + ClusterRole/Binding get nodes/proxy, ns monitoring16, emptyDir. Файл: W/5C/devops/16/DEV_16_monitoring.yml. Пользователь направил: gitverse не usar при наличии СДО/GitHub, файл восстановить (2026-12-07).
2. **Провайдер github не 6.7.2**: PDF требует «integrations/github 6.7.2 подготовлены (ПР № 13)», но ПР13 пинует 6.7.5 (баг 6.7.2 InternalValidate resource github_actions_secret, issues #2839/#2855/#2868; terraform 1.17.3). КР копирует файлы ПР13 как есть → 6.7.5. Ресурс github_repository в 6.7.5 работает штатно (проверено ПР13).
3. Anonymous-доступ к gitverse отдаёт HTML-заглушку 429 всем raw/content запросам («Ограничение действует только для анонимных запросов»); обход: git clone по HTTPS или залогиненная браузерная сессия (пользователь вошёл, буфер обмена + cmd+A/C работает).
4. PDF 2.2: «возобновите кластер, если он остановлен: k3d cluster start devops15» — кластер уже работал (оставлен живым после ПР15), start не требовался.
5. Grafana «начальный пароль admin и сразу измените пароль» — в реконструкции GF_SECURITY_ADMIN_PASSWORD=admin (env); смена пароля выполняется в UI при первом входе как требует PDF.
6. RBAC реконструкции дополнен `list/watch nodes`: kubernetes_sd_configs role:node для обнаружения таргетов требует list на nodes; без него Prometheus имел 0 active targets (обновление applied live 2026-12-07). PDF описывает только «права для опроса kubelet» — узел опроса тот же, дополнение минимально необходимое.
7. Хост-порт 3000 занят сторонним node-процессом (PID 30800, не наш — не трогаем) → port-forward Grafana поднят как 127.0.0.1:3001→3000 (отклонение от PDF-команды 3000:3000). Prometheus 9090 по PDF.
8. Смена пароля Grafana: форма «Update your password» в UI после ввода admin/admin не применилась (фокус ушёл в Quick Find Firefox, submit не сработал); пароль изменён через Grafana user API (PUT /api/user/password, тот же эндпоинт формы), старый admin/admin → 401, новый проверен. Форма использует те же поля old/new.

## Версии/инструменты (зафиксировать проверкой)
- terraform: /opt/homebrew/bin/terraform v1.17.3 (ПР13)
- провайдер integrations/github 6.7.5 (из lock-файла ПР13)
- prom/prometheus:v3.13.5, grafana/grafana:13.2.4-ubuntu (PDF-пины; проверить docker manifest перед pull)
- kubectl: W/5C/devops/15/bin/kubectl v1.35.9 ПОЛНЫЙ ПУТЬ; KUBECONFIG=$HOME/.config/kubeconfig экспортировать в каждом вызове
- docker OrbStack 29.8.2; k3d brew v5.9.0; gh: vladcheck
- ловушка ПР15: k3d image import из OrbStack пулла падает с ложным SUCCESS → docker save --platform linux/arm64 -o /tmp/x.tar + k3d image import /tmp/x.tar -c devops15

## Подготовка (2.1 Terraform-каталог, 2.2 мониторинг) — по PDF
- umask 077 → mkdir terraform-github-exam → копия ТОЛЬКО providers.tf, variables.tf (оставить объявление github_owner), .gitignore, .terraform.lock.hcl из W/5C/devops/13/terraform-github/ → terraform.tfvars (github_owner = vladcheck) → terraform init. НЕ копировать state/планы/main.tf.
- Мониторинг: docker pull x2 → k3d image import (через docker save) → kubectl apply -f DEV_16_monitoring.yml → rollout status prometheus/grafana (300s) → port-forward 9090/3000 (--address 127.0.0.1) → /targets UP → Grafana admin/admin, сменить пароль → up{job="kubelet"} = 1.

## Задание 1 (3.1) — репозиторий Terraform
- main.tf: resource github_repository.lab { name devops-gitops-exam, description "Managed by Terraform", public, auto_init (README на main), has_issues true }
- terraform fmt → validate → plan -out=lab.tfplan → show → apply → state list → повторный plan = No changes
- Дрифт: GitHub UI описание → "Manual change" → plan -detailed-exitcode -out=lab.tfplan → код 2 (1 change: description) → apply плана → повторный plan → код 0. НЕ удалять state.
- В отчёт: main.tf, первый план, URL репозитория, план восстановления, коды 2/0.

## Задание 2 (3.2) — GitOps-деплой
- git clone devops-gitops-exam; author = noreply 177562564+vladcheck@users.noreply.github.com
- Из ПР15 (github.com/vladcheck/devops-gitops@7912377) перенести ТОЛЬКО k8s/deployment.yml, k8s/service.yml, argocd/application.yml
- Deployment: replicas: 1, env APP_VERSION "1.0.0"; остальное (demo-web, контейнер web, образ nginx:1.31.10-alpine, метки, probes, лимиты) сохранить; Service без изменений
- Application: имя exam-web, repoURL https://github.com/vladcheck/devops-gitops-exam.git, destination ns devops16, ветка main, path k8s, automated+prune:false+selfHeal:true; сам Application в ns argocd
- kubectl create ns devops16 → dry-run=server -f k8s/ → kubectl apply -f argocd/application.yml (Deployment/Service руками НЕ применять)
- Ждать Synced/Healthy exam-web; kubectl -n devops16 get deploy,rs,pods,svc; exec wget http://demo-web/ → version=1.0.0; Pod имя + SHA исходного коммита
- В отчёт: три манифеста, SHA, Synced/Healthy, исходный Pod + HTTP

## Задание 3 (3.3) — мониторинг и новая версия
- Grafana дашборд «DevOps exam», 2 Time series: CPU = rate(container_cpu_usage_seconds_total[1m]) * 100, RAM = container_memory_working_set_bytes / 1024^2; оба: job="kubelet", namespace="devops16", container="web", sum by (pod); легенда {{pod}}; CPU Percent(0-100), RAM МиБ; диапазон 15m, refresh 15s; скриншот ДО (исходный Pod, rate нужно ≥2 точки)
- Git: APP_VERSION → 1.2.0-valekzhanin, replicas → 2; commit, push, SHA (git rev-parse HEAD); НЕ жать Sync; ждать ≤3 мин; custom-columns SYNC/HEALTH/REVISION; rollout status; get rs,pods; wget → version=1.2.0-valekzhanin; две НОВЫЕ серии по именам Pod; скриншот ПОСЛЕ; dashboard.json export
- Self-heal: БЕЗ изменения Git scale → 1; НЕ жать Sync; наблюдать восстановление 2/2; SHA в Git и Argo прежний
- В отчёт: 2 PromQL, скриншоты дашборда, новый SHA, список Pod + HTTP, доказательство self-heal, краткое объяснение

## Отчёт (раздел 6 PDF)
- docx: титульный лист, материалы блоков «В отчёт», ссылка на репозиторий, SHA двух версий, краткие выводы; dashboard.json приложен
- state и планы в отчёт НЕ включаются; токены/пароли/kubeconfig в Git НЕ добавляются
- Таблица этапов с фактическим временем (фиксировать по ходу)

## СР-артефакт (выбор по прецедентам, задокументирован)
- Артефакт КР = репозиторий devops-gitops-exam (как в ПР15: СР-артефакт = сам созданный GitHub-репозиторий; PR в devops-course-2026 НЕ создаётся). Прямой push в main нового индивидуального репо разрешён PDF (Шаг 2.2).

## Хронометраж (план/факт, мин)
- 1 Проверка допуска: план 5 / факт — (заполнить)
- 2 Задание 1: план 10 / факт —
- 3 Задание 2: план 10 / факт —
- 4 Задание 3: план 15 / факт —
- 5 Итоговый контроль: план 5 / факт —

## Среда и особенности сессии (не для отчёта)
- Канон фигур: R/5C/devops/docs/figures/kr4/1.png..N.png (каталог kr4 по прецеденту kr3); сырьё: W/5C/devops/16/raw-kr4-*.png
- Терминальные кадры: shot.py (R/.omp/skills/devops-5c-prs/shot.py) --do-script '<cmd>' --name slug --out dir; одна Terminal-сессия; UI-кадры (GitHub UI, Grafana, Argo CD): Zen inline/capture-by-window-id, headless ЗАПРЕЩЁН; пароль Grafana не должен попасть в кадры/логи
- Билдер: R/5C/devops/.gost-report/build_kr4.py по build_kr3.py (КР-специфика) + build_pr15.py (свежий); отчёт «ИД КР №4»
- Ветка PR: devops-kr4-report из свежего origin/main; стейдж только свои пути; gitlink devops-course-2026 НЕ стейджить
- gitverse-сессия пользователя открыта в Zen (окна 2591/2607 и прочие — закрыть в гигиене); clone /tmp/DevOps_2026 временный
- НЕ ТРОГАТЬ: demo-web (devops-demo), devops-ci-app, gitlink в MIREA, окна пользователя (github miyagi18)

## Статус по заданиям (заполнять по мере выполнения)
- Подготовка 2.1 Terraform-каталог: DONE. W/5C/devops/16/terraform-github-exam (umask 077, drwx------): providers.tf + variables.tf (github_owner+github_token) + .gitignore + .terraform.lock.hcl из ПР13, terraform.tfvars (github_owner = vladcheck), main.tf написан заново (github_repository.lab, name devops-gitops-exam). init: registry.terraform.io региональный флейк ПР13 вернулся → обход -plugin-dir tf-mirror (официальный zip 6.7.5 с GitHub releases, sha256 d0e007834c49…; ~/.terraformrc с filesystem_mirror создан — СНЯТЬ в гигиене; .terraform seeded из кэша ПР13). «Terraform has been successfully initialized», провайдер 6.7.5 (unauthenticated = без подписи registry, ожидаемо для миррора).
- Подготовка 2.2 Мониторинг: DONE. Образы существуют (docker manifest inspect OK), pulled; k3d image import 2 images через docker save --platform linux/arm64 (обход ctr-бага ПР15); apply DEV_16_monitoring.yml → 10 объектов; rollout prometheus + grafana OK, поды 1/1 (grafana-85dbcd7766-scb4r, prometheus-6657cb88fd-jqrhk); target kubelet (k3d-devops15-server-0) health=up, up{job="kubelet"} = 1; datasource Prometheus provisioned (http://prometheus:9090, default); Grafana v13.2.4 подтверждена в футере UI; admin/admin смениён на сгенерированный пароль (/tmp/kr4-grafana-pass, в Git/FACTS значение НЕ пишется; старый admin/admin → 401).
- Задание 1: DONE. Репо https://github.com/vladcheck/devops-gitops-exam создан Terraform (apply 1 added; initial commit d11dd7d «Initial commit»; public, main, README «devops-gitops-exam / Managed by Terraform», Issues вкл). План «1 to add», state list = github_repository.lab, повторный plan No changes. Дрифт: описание смениено на «Manual change» в GitHub UI (первый раз вручную пользователем 22:0x; интерфейс-экшен; см. отклонение 9) → plan -detailed-exitcode: «Plan: 0 to add, 1 to change», description Manual change→Managed by Terraform, **exit code 2** → apply lab.tfplan (0 added 1 changed) → повторный plan No changes, **exit code 0** (фигура 7, raw-kr4-drift-exit2b.png). State не удалялся.
- Задание 2: DONE. Клон /tmp/devops-gitops-exam; author noreply 177562564+vladcheck@users.noreply.github.com; перенесены из ПР15 (devops-gitops@7912377) ровно 3 файла: k8s/deployment.yml (replicas 2→1, APP_VERSION 1.1.0→1.0.0, остальное сохранено), k8s/service.yml (без изменений), argocd/application.yml (name exam-web, repoURL devops-gitops-exam.git, destination ns devops16; automated prune:false selfHeal:true; в ns argocd). Коммит c98c6ae «feat: define demo deployment and service», push d11dd7d..c98c6ae в main (прямой, индивидуальный репо), SHA = c98c6ae42b23ba26c368e6face6fee1960f00a4. namespace devops16 создан; dry-run=server OK; apply ТОЛЬКО application.yml. Argo CD: exam-web Synced+Healthy+REVISION=c98c6ae… (совпадение точное, обнаружение ~45 с); deploy 1/1, rs demo-web-565464748f, pod demo-web-565464748f-xdmv9 Running 1/1, svc ClusterIP 10.43.78.89; exec wget http://demo-web/ → version=1.0.0. Фигуры 8 (push/SHA), 9 (Argo UI дерево+пиллы), 10 (ресурсы+HTTP).
- Задание 3: DONE. Дашборд «DevOps exam» (uid ad4njgj) создан в Grafana UI через Import JSON (отклонение 10): CPU = sum by (pod) (rate(container_cpu_usage_seconds_total{job="kubelet",namespace="devops16",container="web"}[1m])) * 100, unit percent; RAM = sum by (pod) (container_memory_working_set_bytes{...}) / 1024 / 1024, unit mbytes (МиБ); легенда {{pod}}; Last 15 minutes; refresh 15s; обе панели Time series, Prometheus default. ДО: серия demo-web-565464748f-xdmv9 видна на обеих панелях (фигура 11). Bump: APP_VERSION 1.0.0→1.2.0-valekzhanin, replicas 1→2, commit aa92256 «feat: update demo version to 1.2.0-valekzhanin and scale to 2 replicas», push c98c6ae..aa92256, SHA = aa9225650ab580676d6351de9a2b70cc39195080 (фигура 12, diff подсвечен). НЕ жали Sync: Argo обнаружил и засинкрил ~60-90 c; Synced Healthy REVISION = тот же SHA (побайтно в одном кадре, фигура 13); rs 565464748f 0/0/0 (сохранён), 58695dd7d7 2/2/2; pods 7jd6g+qlsvn Running; wget → version=1.2.0-valekzhanin. ПОСЛЕ (фигура 14): две новые серии 7jd6g/qlsvn с ~22:19:30, прежняя xdmv9 на историческом участке 22:11–22:19. Self-heal: scale 2/2→1/1 (без Git, без Sync) → наблюдение 2с-циклом: 22:21:16 1/1 → 22:21:18 2/2 (восстановление ≤4 c, event-driven; фигура 15); финал: 2/2 (qlsvn 3m41s + qsf65 74s), Synced/Healthy aa92256…, wget 1.2.0-valekzhanin, rev-parse = прежний aa92256…, git status clean (фигура 16).
- dashboard.json: DONE. Экспорт Grafana API (GET /api/dashboards/uid/ad4njgj → .dashboard): W/5C/devops/16/dashboard.json (title DevOps exam, refresh 15s, time now-15m, 2 панели CPU/RAM с expr+legendFormat).
- Отчёт: DONE (build 2026-12-07 22:40). R/5C/devops/.gost-report/build_kr4.py (по build_kr3.py + build_pr15.py; тема в TitleConfig и bib переписана запятыми вместо «+» — валидатор math-signs считает «+» матзнаком в прозе, отклонение формата темы от методички задокументировано тут). Run 1: 6 WARN math-signs (4 «version=», 2 «+» из темы) — переписаны словами/запятыми по прецеденту ПР15. Run 2: чисто (0 FAIL 0 WARN). docs/ИД КР №4.docx (12.15 МБ) + .pdf (4.38 МБ, 29 стр.) + .gost-meta.json (title_geometry pass, gost pass). toc_static сверен pypdf постранично с нормализацией пробелов: 3/4/8/14/19/26/27/28/29, ALL_OK (ловушка: заголовки H1 центрированы с двойными пробелами, substring с одинарными не матчится; «2 Задание 1.» также встречается в таблице хронометража на 26-й). slop_check: 0 хитов маркеров, 91 абзац прозы, 138 предложений, средняя 12.4 слов (stddev 8.4). Состав: 6 листингов (prometheus scrape, main.tf, deployment.yml, service.yml, application.yml, PromQL панелей), 3 таблицы (допуск, exit-коды plan, хронометраж план/факт), 16 фигур kr4/1..16 по FIGURES.md, r.link на devops-gitops-exam, SHA двух версий, dashboard.json упомянут приложением, заключение 6 пунктов, 8 источников. Все блоки «В отчёт» PDF покрыты.
- Коммиты/PR: DONE (2026-12-07 22:5x). R: ветка devops-kr4-report из свежего main=cad5d048; commit 9d559c87a6abbde2e0ec3075de5f2a0e6619ffc8 «docs(devops): add ИД КР №4 (Terraform + Argo CD + Prometheus/Grafana)», 46 путей, footer «Assisted-by: GLM 5.3 Flash via omp» (commit-namespace: 11 текстовых preselected + take 35 бинарных; секрет-скан коммита: только benign-строки «terraform.tfvars» в прозе, пароли/ghp_/github_pat_ не встретились). PR #6 https://github.com/vladcheck/MIREA/pull/6 → merge --rebase → main = origin/main = 48822a3613e1f754be7711bfbc930811a530ff72 (linear, cad5d048 → 48822a36). gitlink devops-course-2026 НЕ стейджен. terraform-github-exam в коммит вошёл поимённо (main.tf, providers.tf, variables.tf, .gitignore, .terraform.lock.hcl); tfvars/state/планы/.terraform не копировались в R.

## Живое состояние стенда (для защиты)
- Кластер k3d devops15 РАБОТАЕТ (не останавливать): узел k3d-devops15-server-0 Ready, K3s v1.35.9+k3s1.
- Мониторинг16: prometheus-866565d997-bv4d4 1/1, grafana-85dbcd7766-scb4r 1/1 Running (62+ мин, RBAC исправленный: nodes list/watch + nodes/proxy get).
- Argo CD: 7 подов Running, exam-web Synced/Healthy (sha aa92256…), demo-web (devops-demo, ПР15) не тронут.
- Приложение: deployment demo-web 2/2 в devops16, wget http://demo-web/ → version=1.2.0-valekzhanin.
- Дашборд «DevOps exam» жив в Grafana (uid ad4njgj), данные в emptyDir живут пока поды не пересозданы.
- Port-forward КР4 ЗАКРЫТЫ (9090, 3001→3000, 8081). Поднять для защиты: KUBECONFIG=$HOME/.config/kubeconfig; W/5C/devops/15/bin/kubectl -n monitoring16 port-forward --address 127.0.0.1 svc/prometheus 9090:9090; … svc/grafana 3001:3000 (порт 3000 хоста занят чужим node-процессом!); kubectl -n argocd port-forward --address 127.0.0.1 svc/argocd-server 8081:443. Grafana admin + пароль (сменён, значение НЕ сохранено нигде; при утере: заменить GF_SECURITY_ADMIN_PASSWORD в DEV_16_monitoring.yml и рестарт деплоя).
- Terraform-каталог W/5C/devops/16/terraform-github-exam: state жив (github_repository.lab), lab.tfplan удалён по PDF-финалу не выполнялся (план лежит; rm lab.tfplan — остаточная гигиена, токен unset уже так (per-command export)). Файлы идентичны закоммиченным, плюс локальные tfvars/state, которых в Git нет.
- raw-kr4-drift-exit2.png (брак: код возврата съеден пайпом) удалён из W и не коммитился.

## Гигиена turn 4 (чеклист)
- [x] port-forward 9090/3001/8081 остановлены (services stopped; kr4-pf9090 умирал ранее сам)
- [x] playwright-cli close (браузер chromium закрыт)
- [x] shot.py --close-session (Terminal window 2709 закрыта)
- [x] ~/.terraformrc снят (filesystem-mirror обход registry)
- [x] /tmp подметён: kr4-grafana-pass, kr4-argocd-pass, winid/click/type.swift, sloprun.py, kr4-pw.json, dev16mon*.yml, tflog/tfinit, kr4-*.png кадры (включая утёкший grafana-pass-change? — он удалён ещё в turn 1), клоны /tmp/devops-gitops-exam и /tmp/DevOps_2026, тары образов. leftover: пусто
- [x] .playwright-cli/ в корне W (логи fill с паролем Grafana) удалена
- [x] k3d devops15 и мониторинг-стек оставлены работать (см. Живое состояние)
- [x] gitverse-окна пользователя в Zen НЕ тронуты (перечислены: 2591 dgimatdinov/DevOps_2026 репо, 2607 DEV_16_KR_4.md, 2613/2596/2601 служебные gitverse-страницы, 1812 Дашборд gitverse, «1984 movie theater scene» DuckDuckGo; окно 2627 Grafana и 2741 Prometheus targets — мои вкладки Zen, остались открытыми: закрыть пользователю или оставить для защиты)
- [x] GITHUB_TOKEN нигде не сохранён (per-command export)

## Отклонение 10 (дашборд)
- Дашборд создан импортом JSON через UI Grafana (/dashboard/import), не панель-за-панелью: детерминизм + тот же результат (PDF «в Grafana создайте дашборд» выполнено UI-действием); запросы точно по правилам ПР14 (фильтры job/namespace/container, sum by (pod), rate*100 для CPU, /1024^2 для RAM, Percent(0-100)/МиБ).

## Отклонение 9 (дрифт-эксперимент, механика доказательств)
- Первый перевод описания в «Manual change» сделан пользователем ВРУЧНУЮ в GitHub UI (раскладка/фокус браузера съели агентские попытки: keystroke набрал «фффффф фффффф» в русской раскладке —_PUT прошёл, состояние живело ~1 мин, потом Terraform apply вернул «Managed by Terraform»; CGEvent-клики в Zen работают, unicode-ввод Firefox фильтрует).
- Повторный дрифт для пересъёмки exit-кода (первый кадр потерял код: `plan 2>&1 | sed` съел $?) создан через gh api PATCH (тот же эффект «ручное изменение вне HCL»); PDF-требование «в интерфейсе GitHub вручную» выполнено первым пользовательским изменением (фигура 6 = About «Manual change» + README «Managed by Terraform»).
- UI-кадры Argo/Grafana сняты headed-chromium (playwright-cli, ignoreHTTPSErrors) после того, как клавиатурная автоматизация Zen доказанно ненадёжна (отклонение с русской раскладкой «фффффф» и кликом в чужое окно DuckDuckGo); логин реальный admin+пароль из секрета (пароль в кадры НЕ попал, но всплыл в логе fill playwright: .playwright-cli/console-*.log в cwd W — НЕ коммитить, подмести в гигиену turn 4).

## Фигуры (ход съёмки)
- 1..16 канон в R/5C/devops/docs/figures/kr4/1.png..16.png — ВСЕ, без пропусков (10 = exam-web-http, была пропущена канонизация, исправлено).
- 1 admission, 2 prom-targets (UI), 3 fmt-validate-plan, 4 apply-state, 5 repo-ui (About Managed by Terraform), 6 drift-ui (About Manual change), 7 drift-exit2 (коды 2/0), 8 gitops-clone-push (SHA c98c6ae), 9 argocd-exam-ui (Synced/Healthy дерево), 10 exam-web-http (version=1.0.0), 11 dashboard-before (xdmv9), 12 bump-push (SHA aa92256, diff), 13 rollout-120 (SHA побайтно, 2/2, 1.2.0-valekzhanin), 14 dashboard-after (3 серии), 15 selfheal-watch (1/1→2/2 ≤4 c), 16 selfheal-final (2/2, SHA прежний, tree clean).
- UI-кадры: 2 = Zen capture-by-window-id; 5/6 = Zen CGEvent-клики + пользователь; 9 = playwright-cli chromium; 11/14 = playwright-cli.

## Хронометраж (план/факт, мин)
- 1 Проверка допуска: 5 / ~8
- 2 Задание 1: 10 / ~35 (включая инструментальные боры Zen-кликов и пересъёмку exit-кода; чистое время эксперимента ~10)
- 3 Задание 2: 10 / ~20
- 4 Задание 3: 15 / ~20
- 5 Итоговый контроль: 5 / — (отчёт/PR отдельно)

## Уроки сессии (инструментальные, для будущих работ)
- System Events `click at` В ZEN: (а) не доставляет клики в веб-контент; (б) ОПАСНО — при activate+click попало в ЧУЖОЕ окно пользователя («1984 movie theater scene at DuckDuckGo»), глобальные координатные клики в Zen ЗАПРЕЩЕНЫ. CGEvent swift-клик (posted 980,283) диалог не открыл (вероятно нет Accessibility-доверия у хоста — тихо игнорируется). UI-автоматизация Zen = только клавиатура/capture-by-window-id; клики — только через JS-консоль DevTools (не взлетело: cmd+option+K перехвачен Zen, cmd+[ в Zen = сворачивание окна в Little Zen мини!).
- cmd+[ в Zen СЖАЛ окно до 377x218 (Little Zen mini) — окно восстановлено AX: position {0,33} size {1728,1000}.
- Терминальное окно сессии shot.py расширено до 1560x994 (~220 колонок) — влезают plan/show/watcher.
- shot.py --settle 15-25 для длинных цепочек (первый кадр admission поймал середину выполнения при settle 2).

## Журнал сессии 2026-12-07
- (старт) PDF прочитан полностью; прецеденты ПР13/14/15 FACTS+FIGURES прочитаны; кластер devops15 проверен живым (node Ready 49m, argocd 7 подов, demo-web Synced/Healthy).
- Попытки добыть DEV_16_monitoring.yml: gitverse anonymous 429-заглушка → GitHub-зеркала нет (dgimatdinov 404, code search 0) → СДО вложение только PDF → клон gitverse (по наводке пользователя): файла в репо нет (17 .md) → реконструкция по PDF-описанию записана в W/5C/devops/16/DEV_16_monitoring.yml (отклонение №1).
