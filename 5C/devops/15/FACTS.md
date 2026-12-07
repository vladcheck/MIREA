# ПР15 FACTS (сырые факты для отчёта)

Тема (из PDF): Kubernetes и GitOps. k3d (K3s), Deployment, Service, Argo CD.
Дисциплина: Инструменты девопс, семестр 5C, занятие 15 из 16, блок «Инфраструктура как код, наблюдаемость и оркестрация» (3 из 4). Индивидуальная, до 90 мин.
Среда: ЛОКАЛЬНО на Mac (arm64), k3d + Argo CD; VM НЕ нужна. Docker 29.8.2 (OrbStack). Ссылка на материал: https://gitverse.ru/dgimatdinov/DevOps_2026/content/master/DEV_15.md
Связь: КР3 (занятие 12) GitHub Actions + Ansible push; ПР13 желаемое/фактическое состояние; КР4 (следующее занятие) добавит Prometheus/Grafana поверх GitOps-деплоя.

## Цель и задачи (дословно из PDF)
Цель: сформировать практические навыки декларативного развёртывания контейнеризированного приложения в Kubernetes и управления его состоянием по принципам GitOps.
Задачи:
а) развернуть кластер Kubernetes средствами k3d и исследовать его ресурсы средствами kubectl;
б) описать Deployment и Service в YAML, проверить работоспособность приложения;
в) установить Argo CD и подключить репозиторий GitHub с автоматической синхронизацией;
г) выполнить выпуск новой версии приложения через изменение в Git;
д) обнаружить и устранить ручное расхождение состояния кластера средствами self-heal.

## Версии (зафиксированы методичкой, ВСЕ ПРОВЕРЕНЫ docker manifest / curl HEAD 2026-12-07)
- k3d 5.x (установлен brew: v5.9.0; дефолтный образ k3d v1.36.4-k3s1 не используется)
- k3s: rancher/k3s:v1.35.9-k3s1 (EXISTS)
- kubectl: 1.35.x (скачан точный v1.35.9 darwin/arm64 -> W/5C/devops/15/bin/kubectl)
- nginx:1.31.10-alpine (EXISTS)
- Argo CD: v3.6.1, manifest https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.1/manifests/install.yaml (HTTP 200)
- Ориентир машины: 8 ГиБ RAM (лучше 16), 4 CPU, 20 ГиБ места; Docker >= 4 ГиБ RAM.

## Отклонения PDF ↔ реальность (пополнять по ходу)
1. kubectl на хосте: PDF требует 1.35.x. brew даёт 1.37.3 (разрыв +2 минорные от сервера 1.35, вне допуска ±1 из PDF); /usr/local/bin/kubectl это шим OrbStack (1.33.x), затеняющий brew в PATH. Решение: скачан бинарник v1.35.9 darwin/arm64 в W/5C/devops/15/bin/kubectl, ВСЕ вызовы kubectl полным путём. Проверка версии при старте: kubectl version (client 1.35.9, server v1.35.9-k3s1).
2. kubeconfig: k3d по умолчанию мержит контексты в ~/.kube/config (там живёт orbstack). Изоляция: KUBECONFIG=$HOME/.config/kubeconfig только для k3d/kubectl ПР15 (контекст k3d-devops15 единственный в файле). В Git kubeconfig не добавляется (требование PDF).
3. UI-кадры: у 127.0.0.1:8081 самоподписанный сертификат НЕ вызвал предупреждение в Zen (страница логина открылась сразу — исключение сертификата уже было в браузере или Zen пропускает localhost). Логин: попытки кликов по координатам через System Events НЕ работают, работает клавиатурная навигация (фокус в Username при открытии страницы; select-all заменяет текст; Tab → Password; Return). ГОНКИ ОКОН: 2 раза регион -R поймал ЧУЖОЕ окно поверх (второй раз — личные чаты пользователя в Telegram, кадр УДАЛЕН немедленно); решение: capture-by-window-id `screencapture -x -l<CGWindowID>` (id 1829 получен swift-скриптом CGWindowList в /tmp/winid.swift, работает под перекрытием). Навигация cmd+L+URL в Zen стала нестабильной после смены размеров окна: 3 раза URL не применился (страница осталась на Tiles) — принято: Tiles-карточка как замена дерева для состояний Degraded/Healthy; дерево снято в healthy-состоянии ранее.
4. Импорт образа: `k3d image import nginx:1.31.10-alpine -c devops15` с пуллом OrbStack падает ВНУТРИ с ложным итоговым SUCCESS («ctr: content digest … not found» — multi-arch `docker save` OrbStack несовместим с ctr import). Обход: `docker save --platform linux/arm64 -o /tmp/nginx1510.tar` + `k3d image import /tmp/nginx1510.tar -c devops15` — образ в узле (проверено crictl images: 29.1MB, id 7f2d42982b613). В отчёте не упоминается, в FACTS для защиты.
5. Репозиторий: PDF предполагает НОВЫЙ публичный репозиторий devops-gitops у студента; фактически создан vladcheck/devops-gitops (публичный, main, README). Изменения по PDF идут прямо в main индивидуального репо (без PR). УТОЧНЕНИЕ РОДИТЕЛЯ (2026-12-07, вечер): СР-артефакт ПР15 = сам репозиторий devops-gitops (PDF-структура СР другая), PR в devops-course-2026 НЕ создаётся — первоначальный бриф тут не применим. Ссылка для отчёта: https://github.com/vladcheck/devops-gitops (main, коммиты f8c97a1 → a03ade6 → 93e586f → 2331c38 → 5fedd42 → 7912377; история честная, включая битый и revert-коммиты).
6. GitHub email privacy: включена; локально в devops-gitops установлен noreply 177562564+vladcheck@users.noreply.github.com (требование PDF 3.2), автор коммитов виден в UI-кадрах как noreply.
7. Скорость Argo: Git-изменения обнаруживались быстрее заявленных PDF «до трёх минут» (30–60 c в з.3, ~2.5 мин в СР); self-heal при drift — ~10–30 c (event-driven: контроллер реагирует на cluster event, а не ждёт Git-poll). В отчёте писать аккуратно: «обнаружение заняло меньше трёх минут».
8. Задание 4: PDF предлагает один scale-цикл; фактически их два (первый переход 2→1 не снят watcher'ом — он стартовал позже, heal был быстрее; второй цикл с живым watcher дал полный переход 2/2→1/1→2/2 в одном кадре). Это тот же эксперимент, доказательства объединены в фигуре 11; в FACTS оба цикла расписаны.

## Топология (для отчёта, схема ТЕКСТОМ)
GitHub (YAML, ветка main репозитория devops-gitops) <- Argo CD получает изменения -> Kubernetes API -> Deployment -> ReplicaSet -> Pod.
- Argo CD читает ПУБЛИЧНЫЙ репозиторий по HTTPS: без PAT, без Secrets, без webhook (poll каждые ~3 мин).
- syncPolicy.automated (auto-sync), selfHeal: true (восстановление ручных расхождений), prune: false (не удалять ресурсы, исключённые из Git).
- Synced (соответствие Git) НЕ равно Healthy (работоспособность по пробам); Deployment с битым образом может быть Synced но не Healthy; Healthy не заменяет HTTP-проверку.
- Traefik и ServiceLB (klipper) k3s ОТКЛЮЧЕНЫ флагами --disable; доступ к приложению только ClusterIP + kubectl port-forward; port-forward идёт к ОДНОМУ выбранному Pod (не балансировка); k3d serverlb (docker-proxy) сохранён для API на loopback.
- Ресурсы K8s (таблица 1 PDF): Namespace, Pod, ReplicaSet, Deployment, Service, Application (CRD Argo CD).

## Кластер (команды подготовки, факт)
- k3d cluster create devops15 --servers 1 --agents 0 --image rancher/k3s:v1.35.9-k3s1 --api-port 127.0.0.1:6550 --k3s-arg '--disable=traefik@server:0' --k3s-arg '--disable=servicelb@server:0' --wait --timeout 180s
- kubectl config use-context k3d-devops15; kubectl get nodes -> 1 узел Ready
- Образ в кластер: docker pull nginx:1.31.10-alpine; k3d image import nginx:1.31.10-alpine -c devops15 (хранилище образов K3s отдельно от Docker)
- Манифест Argo CD: /tmp/devops15-argocd.yaml (curl -fL ...)
- Порт 6550 свободен до создания (проверить); API только 127.0.0.1.
- Контекст проверять В КАЖДОМ новом терминале: kubectl config current-context (требование безопасности PDF); учебная установка Argo CD имеет широкие полномочия, другие кластеры/репо не подключать.

## Задание 1. Deployment и Service
Репо devops-gitops: mkdir -p k8s argocd; namespace devops-demo (kubectl create namespace devops-demo).
k8s/deployment.yml: demo-web, replicas 2, progressDeadlineSeconds 120, образ nginx:1.31.10-alpine (IfNotPresent), command sh -c + args: printf version=$APP_VERSION > index.html; exec nginx -g daemon off; env APP_VERSION="1.0.0"; containerPort 80; readinessProbe httpGet / :80 periodSeconds 2; requests 50m/32Mi, limits 200m/128Mi.
k8s/service.yml: demo-web ClusterIP, port 80 -> targetPort 80, selector app: demo-web (метка совпадает в шаблоне Pod, селекторе Deployment и Service).
Проверка: kubectl -n devops-demo apply --dry-run=server -f k8s/; apply; rollout status deployment/demo-web --timeout=180s (ожидаются 2/2); get deploy,rs,pods,svc -o wide; get endpointslice -l kubernetes.io/service-name=demo-web (две конечные точки).
Доступ: терминал A: kubectl -n devops-demo port-forward --address 127.0.0.1 svc/demo-web 8080:80; терминал B: curl --fail http://127.0.0.1:8080/ -> version=1.0.0; kubectl -n devops-demo exec deployment/demo-web -- wget -qO- http://demo-web/ -> version=1.0.0 (второй запрос через Service). Конфликт 8080 -> сменить порт.
Коммит: git add k8s/; git commit -m "feat: define demo deployment and service"; git push.
В ОТЧЁТ (з.1): манифесты (листинги), вывод get deploy,rs,pods,svc, endpointslice, HTTP-ответ 1.0.0.

## Задание 2. Argo CD
- kubectl create namespace argocd; kubectl apply -n argocd --server-side --force-conflicts -f /tmp/devops15-argocd.yaml (SSA нужен для больших CRD; force-conflicts только в учебном кластере); wait crd/applications.argoproj.io Established.
- rollout status argocd-server / argocd-repo-server / statefulset argocd-application-controller (по 300s); get pods (Completed задания нормальны).
- port-forward: kubectl -n argocd port-forward --address 127.0.0.1 svc/argocd-server 8081:443 (порт 8081 свободен).
- Пароль: kubectl -n argocd get secret argocd-initial-admin-secret -o go-template='{{.data.password | base64decode}}{{"\n"}}' (в Git/отчёт/скриншоты НЕ включать); вход admin на https://127.0.0.1:8081; самоподписанный сертификат = ожидаемо; TLS-проверку глобально не отключать; Argo CD CLI не требуется.
- argocd/application.yml: Application demo-web, ns argocd; project default; source repoURL https://github.com/vladcheck/devops-gitops.git targetRevision main path k8s; destination server https://kubernetes.default.svc namespace devops-demo; syncPolicy automated prune false selfHeal true. Файл ВНЕ k8s/; namespace уже создан; Argo управляет СУЩЕСТВУЮЩИМИ ресурсами, копии не создаёт.
- kubectl apply -f argocd/application.yml; commit "gitops: configure automatic synchronization"; push.
- В UI открыть приложение demo-web, дождаться Synced + Healthy; в дереве Deployment, Service, ReplicaSet, Pod; проверить источник/ветку/namespace.
- ПОСЛЕ подключения Argo CD: менять приложение ТОЛЬКО через Git (исключение — эксперимент з.4).
- В ОТЧЁТ (з.2): компоненты Argo CD, манифест Application (листинг), дерево ресурсов, статусы Synced/Healthy.

## Задание 3. Обновление из Git
- Зафиксировать имена rs,pods ДО: kubectl -n devops-demo get rs,pods
- Изменить ТОЛЬКО APP_VERSION 1.0.0 -> 1.1.0; commit "feat: update demo version to 1.1.0"; push; git rev-parse HEAD (запомнить SHA).
- НЕ нажимать Sync. Обнаружение до ~3 мин + старт Pod. Наблюдение kubectl -n devops-demo get pods -w; Ctrl+C после появления новых Pod.
- Статус: kubectl -n argocd get application demo-web -o custom-columns=SYNC:.status.sync.status,HEALTH:.status.health.status,REVISION:.status.sync.revision -> REVISION = отправленный SHA.
- rollout status; get rs,pods: старый ReplicaSet обычно остаётся с 0 реплик; два новых готовых Pod.
- Перезапустить port-forward 8080 (старый Pod заменён): curl -> version=1.1.0.
- Разбор: имена Pod сменились (новый ReplicaSet/шаблон), имя Service сохранилось (стабильный selector/Service).
- В ОТЧЁТ (з.3): SHA, автосинк, Pod до/после, HTTP-ответ 1.1.0.

## Задание 4. Drift и self-heal
- Терминал A: kubectl -n devops-demo get deployment demo-web -w (наблюдение).
- Терминал B: kubectl -n devops-demo scale deployment/demo-web --replicas=1 (без изменения Git; НЕ откатывать вручную; НЕ жать Sync).
- selfHeal вернёт replicas: 2 из Git. После восстановления: get deployment,pods; kubectl -n argocd get application demo-web; exec wget -> version=1.1.0; git rev-parse HEAD (прежний SHA); git status (чисто).
- OutOfSync может быть кратковременным: сохранить вывод scale и наблюдений, автоматизацию не отключать.
- Разбор (обязателен): без Argo CD ReplicaSet сам поддерживал бы 1 реплику (manual scale = новое желаемое для k8s); отличие от удаления Pod: удаление Pod не меняет spec, ReplicaSet восстанавливает сам БЕЗ self-heal.
- В ОТЧЁТ (з.4): доказательство scale, автовосстановление, неизменный SHA, объяснение self-heal.

## СР (раздел 5). Ошибочный образ и откат через Git
- В k8s/deployment.yml тег -> nginx:devops-nonexistent-15; ОТДЕЛЬНЫЙ коммит; push в main; ждать обнаружения SHA Argo CD.
- get pods (новый Pod); describe pod ИМЯ_НОВОГО -> ErrImagePull / ImagePullBackOff, причина в Events (failed to resolve reference ... not found).
- RollingUpdate: старые готовые Pod СОХРАНЯЮТСЯ, новый не готов; через 120 с без прогресса Deployment может получить ProgressDeadlineExceeded; Argo CD: Synced но НЕ Healthy.
- Откат: git revert --no-edit HEAD (коммит отката), push, ждать автосинк; проверить Synced/Healthy, 2/2, HTTP через НОВЫЙ port-forward -> version=1.1.0. НЕ исправлять kubectl set image.
- В ОТЧЁТ (СР): ошибочный SHA, Events Pod, статусы Argo CD до/после, коммит отката, объяснение Synced vs Healthy.

## Факультатив (раздел 6; в отчёт НЕ входит, в FACTS зафиксировать)
- kubectl -n devops-demo delete pod ИМЯ (один готовый); Deployment НЕ менять; ReplicaSet создаёт новый Pod, 2/2 восстанавливается. Без self-heal Argo CD: spec не менялся, счётчик реплик тот же.

## Таблица 6. Условия сдачи (сводить в отчёте таблицей с подтверждениями)
1. Кластер devops15 работает: контекст k3d-devops15, узел Ready
2. Deployment 2/2, Service работает: манифесты, EndpointSlice, HTTP-ответ
3. Argo CD подключён к main, auto-sync + self-heal: application.yml, Synced/Healthy
4. Версия 1.1.0 автоматически из Git: SHA, новые Pod, ответ приложения
5. Ручное масштабирование исправлено без нового коммита: вывод scale, 2/2
6. Ошибочный образ диагностирован и исправлен через Git: Events, коммит отката, Healthy
7. Манифесты в Git, секретов нет: репозиторий, проверка содержимого коммитов
Защита: показать соответствие SHA в Git и Argo CD, 2 готовые реплики, автоустранение ручного изменения, разница самовосстановление K8s vs self-heal Argo CD.

## Контрольные вопросы (10) — заготовки для защиты, НЕ для отчёта
1. Pod — минимальная единица размещения; Deployment управляет ReplicaSet, тот держит N Pod по шаблону; обновление шаблона = новый ReplicaSet (RollingUpdate).
2. Service стабилен (имя+ClusterIP), выбирает Pod по selector=labels; адреса Pod меняются, селектор остаётся.
3. readinessProbe решает, пускать ли трафик; requests — планирование размещения; limits — потолок потребления.
4. port-forward привязан к конкретному Pod; после обновления Pod заменён, туннель умер — перезапуск.
5. GitOps: агент (Argo CD) сам тянет желаемое состояние из Git и reconcile кластер; push (Actions+Ansible): CI сам толкает изменения на цель.
6. repoURL/targetRevision/path — источник (что и откуда); destination server+namespace — цель (куда).
7. auto-sync применяет изменения Git; self-heal откатывает ручные правки к Git; prune удаляет ресурсы, исчезнувшие из Git (у нас false).
8. scale изменил только live-объект, Git прежний; selfHeal сравнил live vs Git и вернул replicas: 2.
9. Synced = живое состояние равно манифесту из Git (манифест с битым образом применён корректно); Healthy = работоспособность по пробам; инцидент СР с nginx:devops-nonexistent-15.
10. revert меняет Git -> Argo CD сам приводит кластер; ручной set image — снова drift, который self-heal откатит.

## Среда и особенности сессии (не для отчёта)
- kubectl ПОЛНЫЙ ПУТЬ: /Users/vlad.valekzhanin/orca/workspaces/MIREA/devops/5C/devops/15/bin/kubectl (v1.35.9). PATH-версии не использовать.
- KUBECONFIG=$HOME/.config/kubeconfig (изолирован от orbstack ~/.kube/config). В bash-вызовах экспортировать явно.
- docker = OrbStack 29.8.2; k3d brew v5.9.0.
- gh: vladcheck, ssh-протокол. GITHUB_TOKEN только export GITHUB_TOKEN="$(gh auth token)"; не печатать/не хранить.
- НЕ ТРОГАТЬ: devops-ci-app (VM), gitlink devops-course-2026 в MIREA (устаревший пин M — НЕ стейджить в PR).
- Канон фигур: R/5C/devops/docs/figures/pr15/1.png..N.png; сырьё: W/5C/devops/15/raw-pr15-*.png.
- Терминальные кадры: shot.py (R/.omp/skills/devops-5c-prs/shot.py) --do-script '<cmd>' --name <slug> --out <dir>; сессия Terminal одна, --close-session в конце.
- UI-кадры Argo CD: Zen inline (open -a Zen https://127.0.0.1:8081; System Events bounds; screencapture -x -R; прочитать PNG). HEADLESS ЗАПРЕЩЁН. TLS-предупреждение самоподписанного сертификата: драйвить AppleScript (Advanced -> Accept the Risk); логин admin + пароль из Secret (keystroke); пароль не должен попасть в кадры/логи.
- Два port-forward держать: svc/demo-web 8080:80, svc/argocd-server 8081:443; после замены Pod перезапускать 8080.

## Статус по заданиям (ФИНАЛ — заполнять по мере выполнения)
- Подготовка (3.1/3.2): DONE. Кластер devops15 создан (v1.35.9-k3s1, узел k3d-devops15-server-0 Ready, context k3d-devops15); kubectl client v1.35.9 = server v1.35.9+k3s1; kube-system: coredns, local-path-provisioner, metrics-server 1/1 (traefik/servicelb отсутствуют — отключены). nginx:1.31.10-alpine импортирован (29.1MB, image ID 7f2d42982b613). Манифест argocd /tmp/devops15-argocd.yaml (37254 строк). Репо vladcheck/devops-gitops: public, main, README f8c97a1, noreply-identity 177562564+vladcheck@users.noreply.github.com.
- Задание 1: DONE. namespace devops-demo; dry-run server OK; apply OK; rollout successfully rolled out; deploy 2/2, rs demo-web-565464748f 2/2, pods 7fn9p+frp6n 1/1, svc ClusterIP 10.43.198.242; endpointslice demo-web-tgmvg: 10.42.0.5,10.42.0.6 (ДВЕ); curl 8080 -> version=1.0.0; exec wget svc -> version=1.0.0. Коммит a03ade6 "feat: define demo deployment and service". Фигуры: cluster-ready, apply-rollout, endpoints-http.
- Задание 2: DONE. argocd ns; apply --server-side --force-conflicts (exit 0); crd Established; rollout status x3 OK; 7 pods Running (application-controller-0, applicationset, dex, notifications, redis, repo-server, server). Application demo-web создан, СРАЗУ Synced+Healthy (усыновил существующие ресурсы, без пересоздания). Коммит 93e586f "gitops: configure automatic synchronization". UI: страница Applications (карточка demo-web Healthy/Synced) + дерево ресурсов (svc+deploy -> rs -> 2 pods, все Healthy), Synced to main(93e586f), Last Sync OK to a03ade6. Пароль из argocd-initial-admin-secret (17 байт), в кадры/факты не попал. Фигуры: argocd-pods (терминал), zen-apps-page, zen-app-tree (UI).
- Задание 3: DONE. Плохой SHA не нужен; bad commit 2331c38 "feat: update demo version to 1.1.0" (push 20:52). Argo обнаружил и засинкрил ЗА ~30-60 c (не 3 мин: poll повез timing). pods -w: полный RollingUpdate (Pending -> ContainerCreating -> Running; старые Terminating -> Completed); новый rs demo-web-79475f7588 2/2, старый demo-web-565464748f 0 (сохранён); SYNC=Synced HEALTH=Healthy REVISION=2331c3861da09e1666bcf11ab0a1e9bb45f585a1 = git rev-parse HEAD (ТОЧНОЕ совпадение); curl (НОВЫЙ port-forward) -> version=1.1.0. Service имя сохранилось. Фигуры: bump-commit (before+commit+push), pods-watch (терминал, переход), after-110 (статусы+rs,pods+curl).
- Задание 4: DONE. Цикл 1: scale 2/2 -> 1/1 (20:57:30, drift-scale); self-heal вернул 2/2 ЗА ~30 c (event-driven БЫСТРЕЕ 3-мин Git-poll: контроллер реагирует на cluster event). watcher3 опоздал, переход не снят. Цикл 2 (21:02:31): тот же scale с живым watcher: depwatch5: 2/2 -> 2/1 -> 1/1 -> 1/2 -> 2/2 ПОЛНЫЙ переход в одном окне (selfheal-watch). Финал: deployment 2/2 (pods dm9sn 9m57s + rxq55 46s), application Synced/Healthy, wget version=1.1.0, git rev-parse HEAD = 2331c38 (НЕ ИЗМЕНИЛСЯ), git status: working tree clean. NOTE: при scale вниз ReplicaSet убил pod pb54s; heal создал rxq55. Фигуры: drift-scale, selfheal-watch, selfheal-final.
- СР: DONE. Битый образ: commit 5fedd423fd9d5333208567c34dff53f0b53cf1e9 «feat: point demo image at nonexistent tag» (push 21:04:20). Argo обнаружил ~21:06:59 (Last Sync), применил: RS demo-web-6bc5bd6d78 1/0/0, pod cnjrj 0/1 ErrImagePull → ImagePullBackOff; Events: Pulling nginx:devops-nonexistent-15 → Failed rpc «failed to resolve reference docker.io/library/nginx:devops-nonexistent-15: not found» → ErrImagePull → BackOff → ImagePullBackOff. СТАРЫЕ ПОД ВЫЖИЛИ (dm9sn/rxq55 Running) — maxUnavailable=0 при 2 репликах. 21:09:02 deployment condition ProgressDeadlineExceeded (120 c по progressDeadlineSeconds), Argo HEALTH=Degraded при SYNC=Synced (Synced но не Healthy подтверждено и терминалом и UI). Откат: git revert --no-edit HEAD → 79123772e58bfef90bf9b435edc0f91df804f378 «Revert …» (push ~21:10:30). Восстановление ~21:11:26 (<1 мин): Synced/Healthy, REVISION=7912377; битый RS 0/0/0, хороший RS 79475f7588 снова 2/2 (шаблон совпал с существующим RS — новые поды не создавались); новый port-forward + curl → version=1.1.0. UI: Tiles-кадры ДО (Degraded+Synced) и ПОСЛЕ (Healthy+Synced) — симметричная пара. Фигуры: 13 badpod-events, 14 ui-degraded-tiles, 15 revert-push, 16 recovered-110, 17 ui-healthy-tiles.
- Факультатив: DONE (в отчёт НЕ входит, raw для защиты). 21:13: delete pod demo-web-79475f7588-dm9sn → «pod deleted from devops-demo namespace»; +6 c новый xjzxt Running (7s); 2/2 восстановлено; RS 79475f7588 остался 2 2 2 — ReplicaSet сам восстановил счётчик, spec не менялся, self-heal Argo CD не требовался. Raw: pr15-pod-delete-recreate.
- Отчёт: DONE (build 2026-12-07 21:22). docs/ИД ПР №15.docx (13.36 МБ) + ИД ПР №15.pdf (5.37 МБ, 27 стр.) + .docx.gost-meta.json (checks: title_geometry pass, gost pass). ensure_env: 0 FAIL 0 WARN (после правки 7 WARN run 1: «является», --dry-run=server и пять «version=1.x» переписаны словами; заодно исправлены опечатки «не готовness», «запрет losing», «демо-web»). toc_static сверен с pypdf-рендером: 3/6/11/14/17/20/25/26/27, ALL_OK (1 итерация). slop_check: 0 хитов маркеров, 97 абзацев, 159 предложений, средняя длина 14.2 слов. Состав: 4 листинга (cluster create/import, deployment.yml, service.yml, application.yml), 3 таблицы (ресурсы K8s, syncPolicy, условия сдачи), 17 фигур pr15/1..17 по FIGURES.md, ссылка на devops-gitops через r.link, заключение из 7 пунктов. Все блоки «В отчёт» покрыты.

## Гигиена (остаток)
- port-forward 8080/8081: закрыть в конце.
- shot.py --close-session в конце.
- Zen: закрыть мои окна/перечислить оставленные.
- k3d cluster: ПОСЛЕ проверки PDF требует stop devops15 (НЕ delete до КР4!); для защиты оставляем РАБОТАЮЩИМ (см. решение по ходу; задокументировать).
- devops-gitops / devops-course-2026: ветки вернуть, черновики убрать.

## Журнал сессии 2026-12-07
- (старт) k3d v5.9.0, kubectl v1.35.9 скачан, все пин-версии PDF подтверждены существующими (k3s v1.35.9-k3s1, nginx 1.31.10-alpine, argocd v3.6.1 manifest HTTP 200).
- 20:39 кластер devops15 создан (29 c); 20:42 импорт образа через docker save --platform (обход ctr-digest бага); 20:44 репо devops-gitops создан + README f8c97a1.
- 20:45-20:47 з.1: apply, rollout 2/2, endpointslice, curl/wget 1.0.0; коммит a03ade6.
- 20:48-20:51 з.2: Argo CD SSA, 7 pods Running; application.yml 93e586f; Application сразу Synced/Healthy; UI-логин в Zen (клавиатурный ввод; два промаха с паролем в Username — кадры с утечкой УДАЛЕНЫ); кадры cards+tree.
- 20:52-20:55 з.3: bump 2331c38, watcher pods -w поймал полный RollingUpdate; REVISION=SHA; curl 1.1.0.
- 20:56-21:03 з.4: scale 2→1 (drift-scale), heal ~30 c; повторный цикл с живым watcher: полный 2/2→1/1→2/2 (selfheal-watch); финал SHA неизменен.
- 21:04-21:11 СР: битый 5fedd42 → ErrImagePull/ImagePullBackOff → ProgressDeadlineExceeded 21:09:02 → Synced+Degraded (терминал+UI Tiles) → revert 7912377 → восстановление 21:11:26 → curl 1.1.0.
- 21:13 факультатив: delete pod → RS сам восстановил 2/2 (xjzxt).
- 21:15 чекпойнт: канон 1..17 в R/5C/devops/docs/figures/pr15/, FIGURES.md финал, FACTS дополнен (отклонения 3-8), tmp с паролем и чужими кадрами вычищен. Port-forward 8080/8081 живут (pid в /tmp/pf8080.pid, /tmp/pf8081.pid); кластер РАБОТАЕТ.
- Turn-лимит 30 мин: оборвал на первом поллинге СР (21:04-21:06); продолжение с чекпойнта прошло штатно.
