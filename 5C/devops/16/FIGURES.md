# КР4 FIGURES — план нумерации 1..N

Канонические нумерованные копии: `5C/devops/docs/figures/kr4/1.png .. N.png` (использует build_kr4.py).
Сырые оригиналы: `5C/devops/16/raw-kr4-<slug>.png`.
Терминальные кадры — shot.py (Terminal.app сессия); UI-кадры (GitHub, Argo CD, Grafana, Prometheus targets) — Zen capture-by-window-id (`screencapture -x -l<id>`); всё проверять чтением PNG.

| № | Raw slug (16/) | Что показывает | «В отчёт» пункт |
|---|----------------|----------------|-----------------|
| 1 | kr4-admission | terraform version; GET /user → vladcheck; имя devops-gitops-exam свободно (0 в списке репо); ssh -T git@github.com; k3d cluster list (devops15 1/1); контекст k3d-devops15; узел Ready; argocd поды; monitoring16 поды 1/1 | допуск: все 5 условий таблицы 1 |
| 2 | kr4-prom-targets | Prometheus UI /targets: endpoint kubelet (https), health UP, instance k3d-devops15-server-0 | подготовка 2.2: target kubelet UP |
| 3 | kr4-fmt-validate-plan | terraform fmt, validate Success!, plan «1 to add», terraform show lab.tfplan | з.1: первый план |
| 4 | kr4-apply-state | apply lab.tfplan (1 added), output repository_url, state list = github_repository.lab, повторный plan «No changes» | з.1: создание + идемпотентность |
| 5 | kr4-repo-ui | GitHub UI devops-gitops-exam: public, ветка main, README от auto_init, вкладка Issues, About «Managed by Terraform» | з.1: URL репозитория |
| 6 | kr4-drift-ui | GitHub UI About = «Manual change» (ручное изменение описания) | з.1: ручной дрифт |
| 7 | kr4-drift-exit2 | plan -detailed-exitcode -out=lab.tfplan → «1 to change» (description), echo $? = 2; apply плана → 1 changed; повторный plan → No changes, echo $? = 0 | з.1: план восстановления и коды 2/0 |
| 8 | kr4-gitops-clone-push | git clone devops-gitops-exam; git config noreply; k8s/deployment.yml + k8s/service.yml + argocd/application.yml (APP_VERSION 1.0.0, replicas 1, exam-web, devops16); commit + push в main; rev-parse SHA | з.2: манифесты + SHA исходного коммита |
| 9 | kr4-argocd-exam-ui | UI Argo CD: карточка/дерево exam-web Synced + Healthy, repo vladcheck/devops-gitops-exam, main, k8s, devops16 | з.2: Synced/Healthy |
| 10 | kr4-exam-web-http | kubectl -n devops16 get deploy,rs,pods,svc (1/1, имя Pod); exec wget http://demo-web/ → version=1.0.0 | з.2: реплика + HTTP-ответ |
| 11 | kr4-dashboard-before | Grafana «DevOps exam»: панели CPU (rate*100) и RAM (/1024^2), серия исходного Pod, легенда {{pod}}, диапазон 15m, refresh 15s | з.3: скриншот ДО |
| 12 | kr4-bump-push | git diff (APP_VERSION 1.0.0→1.2.0-valekzhanin, replicas 1→2); commit; push; rev-parse = новый SHA | з.3: новый SHA |
| 13 | kr4-rollout-120 | SYNC/HEALTH/REVISION = Synced Healthy <новый SHA>; rs: старый 0, новый 2/2; pods 2 Running; wget → version=1.2.0-valekzhanin | з.3: Pod после + HTTP |
| 14 | kr4-dashboard-after | Grafana ПОСЛЕ: две новые серии по именам Pod (прежняя серия исторически) | з.3: скриншот ПОСЛЕ |
| 15 | kr4-selfheal-watch | scale --replicas=1 (БЕЗ Git, БЕЗ Sync) → деплой-ватчер: 2/2→1/1→2/2 средствами self-heal | з.3: доказательство self-heal |
| 16 | kr4-selfheal-final | финал: deployment 2/2; application Synced/Healthy; wget version=1.2.0-valekzhanin; rev-parse = прежний SHA; git status clean | з.3: неизменный SHA + объяснение |

Примечания:
- dashboard.json экспортируется из UI Grafana (Задание 3/отчёт-приложение) — кадром не является.
- Порядок зеркалит ход работ; номера закрепляются по мере съёмки.
