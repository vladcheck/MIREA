# ПР15 FIGURES — финальный план нумерации 1..17

Канонические нумерованные копии: `5C/devops/docs/figures/pr15/1.png .. 17.png` (использует build_pr15.py).
Сырые оригиналы: `5C/devops/15/raw-pr15-<slug>.png`.
Терминальные кадры — shot.py (Terminal.app сессия, window 1869/1928); UI-кадры Argo CD — Zen capture-by-window-id (CGWindowID 1829, `screencapture -x -l<id>`); всё проверено чтением PNG.

| № | Raw slug (15/) | Что показывает | «В отчёт» пункт |
|---|----------------|----------------|-----------------|
| 1 | pr15-cluster-ready | Контекст k3d-devops15; kubectl version: Client v1.35.9 / Server v1.35.9+k3s1; узел k3d-devops15-server-0 Ready; kube-system pods (coredns, local-path-provisioner, metrics-server; traefik/servicelb нет) | подготовка: кластер работает |
| 2 | pr15-apply-rollout | server dry-run OK; apply; rollout successfully rolled out; get deploy,rs,pods,svc -o wide (2/2, ClusterIP 10.43.198.242) | з.1: вывод get deploy,rs,pods,svc |
| 3 | pr15-endpoints-http | EndpointSlice demo-web-tgmvg: 10.42.0.5+10.42.0.6; curl 8080 → version=1.0.0; exec wget через svc → version=1.0.0 | з.1: конечные точки + HTTP 1.0.0 |
| 4 | pr15-argocd-pods | rollout status argocd-server/repo-server/controller OK; get pods argocd: 7 Running | з.2: готовые компоненты Argo CD |
| 5 | pr15-ui-apps-healthy | UI Applications: карточка demo-web Healthy+Synced, repo vladcheck/devops-gitops, main, k8s, in-cluster, devops-demo | з.2: статусы Synced/Healthy |
| 6 | pr15-ui-tree-healthy | UI дерево: svc demo-web + deploy demo-web → rs demo-web-565464748f → 2 pods; Synced to main(93e586f); Last Sync OK | з.2: дерево ресурсов (Deployment, Service, ReplicaSet, Pod) |
| 7 | pr15-bump-commit | get rs,pods ДО (565464748f ×2); git diff --cached (APP_VERSION 1.0.0→1.1.0); commit «feat: update demo version to 1.1.0»; push; rev-parse HEAD = 2331c38… | з.3: SHA коммита |
| 8 | pr15-pods-watch | pods -w: новые 79475f7588-pb54s/dm9sn Pending→ContainerCreating→Running 1/1; старые frp6n/7fn9p Terminating→Completed | з.3: автоматическая синхронизация, Pod до/после |
| 9 | pr15-after-110 | rev-parse HEAD = SYNC/HEALTH/REVISION: Synced Healthy 2331c38… (совпадение); rs: старый 0, новый 2/2; curl → version=1.1.0 | з.3: SHA=REVISION + HTTP 1.1.0 |
| 10 | pr15-drift-scale | 20:57:30: get 2/2 → «manual scale to 1 (drift)» → scaled → get 1/1 | з.4: доказательство ручного изменения |
| 11 | pr15-selfheal-watch | Цикл 1 (2/2→1/1) + watcher depwatch5: 2/2→2/1→1/1→1/2→2/2 полный переход live | з.4: автоматическое восстановление |
| 12 | pr15-selfheal-final | deployment,pods 2/2 (dm9sn+rxq55); application Synced/Healthy; wget → version=1.1.0; rev-parse HEAD = 2331c38 (не изменился); git status clean | з.4: неизменный Git-коммит |
| 13 | pr15-badpod-events | git log+rev-parse = 5fedd42 (битый SHA); pods: cnjrj 0/1 ErrImagePull + 2 старых Running; describe pod Events: Pulling nginx:devops-nonexistent-15 → Failed NotFound → ErrImagePull → BackOff → ImagePullBackOff | СР: ошибочный SHA, события Pod |
| 14 | pr15-ui-degraded-tiles | UI Tiles: карточка demo-web Status: Degraded ♥ + Synced ✓; Created 20:45:21; Last Sync 21:06:59; фильтры Degraded 1 / Synced 1 | СР: Synced, но не Healthy |
| 15 | pr15-revert-push | application (Synced/Degraded? нет — до отката); git revert --no-edit HEAD → Revert «…»; push 5fedd42..7912377; rev-parse HEAD = 7912377…; pods (cnjrj ещё ImagePullBackOff) | СР: коммит отката |
| 16 | pr15-recovered-110 | SYNC/HEALTH/REVISION: Synced Healthy 7912377… (SHA отката); rs: битый 0/0/0, хороший 2/2/2; pods 2 Running; curl → version=1.1.0 | СР: восстановление после отката |
| 17 | pr15-ui-healthy-tiles | UI Tiles: карточка Status: Healthy ♥ + Synced ✓; Last Sync 21:11:26; фильтры Healthy 1 / Synced 1, Degraded 0 | СР: Healthy после восстановления |

Резерв (в отчёт НЕ входит, raw для защиты):
- pr15-pod-delete-recreate — факультатив 6: delete pod dm9sn → «pod deleted» → +6 с новый xjzxt Running 7s → 2/2 восстановлено, RS 79475f7588 без изменений (2 2 2). Самовосстановление ReplicaSet без self-heal Argo CD.

Примечания:
- Порядок зеркалит ход работ; 14 и 17 — одинаковый ракурс Tiles «до/после» (Degraded→Healthy).
- UI-кадры сняты capture-by-window-id после двух чужих оверлеев (см. FACTS, отклонение №3).
