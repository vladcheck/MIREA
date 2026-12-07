# ПР13 FIGURES — финальная нумерация 1..32 (ПОЛНЫЙ КОМПЛЕКТ)

Канонические нумерованные копии: `5C/devops/docs/figures/pr13/1.png .. 32.png` (их использует сборщик отчёта).
Сырые оригиналы: `5C/devops/13/raw-pr13-*.png` (дескриптивные имена). Номера закреплены, менять порядок нельзя.

| № | Raw (13/) | Что показывает | «В отчёт» пункт |
|---|-----------|----------------|-----------------|
| 1 | raw-pr13-ready-init | готовность: terraform v1.17.3, GET /user → login vladcheck, ssh -T «Hi vladcheck!», init с установкой integrations/github v6.7.5 и созданием .terraform.lock.hcl | табл. 3 поз. 1,2,6; init (з.1) |
| 2 | raw-pr13-fmt-validate-plan | fmt OK, validate Success!, «Plan: 1 to add, 0 to change, 0 to destroy» | HCL + первый план (з.1) |
| 3 | raw-pr13-show-plan | terraform show lab.tfplan — содержимое плана | первый план (з.1) |
| 4 | raw-pr13-apply-state | apply: 1 added; state list: github_repository.lab; output repository_url = https://github.com/vladcheck/devops-terraform-lab | результат apply, список ресурсов, ссылка (з.1) |
| 5 | raw-pr13-repo-created | GitHub UI: devops-terraform-lab — Public, ветка main, вкладка Issues, README | ссылка на созданный репозиторий (з.1) |
| 6 | raw-pr13-plan2 | «Plan: 2 to add» — github_branch_protection.main + github_repository_collaborator.reviewer | план двух ресурсов (з.2) |
| 7 | raw-pr13-apply2-state | apply: 2 added; state list = 3 ресурса | план двух ресурсов (з.2) |
| 8 | raw-pr13-branch-protection | Settings → Branches: правило main в списке | правило защиты (з.2) |
| 9 | raw-pr13-branch-rule-detail | форма правила: Require a pull request before merging + Require approvals включены, pattern main | правило защиты (з.2) |
| 10 | raw-pr13-collaborator-invite | Settings → Collaborators: slopslopus — Pending Invite | состояние приглашения (з.2) |
| 11 | raw-pr13-pr-blocked | PR №1: «Approval required», Approvals: 1 still required, Merge неактивна | PR до одобрения (з.2) |
| 12 | raw-pr13-pr-approved | PR №1 после одобрения slopslopus: «Ready to merge», Approvals 1, ревью APPROVED | одобрение (з.2) |
| 13 | raw-pr13-approval-dismissed | PR №1 после нового коммита babe307: сброс устаревшего одобрения, снова «Approval required», значок stale у ревью | после сброса одобрения (з.2) |
| 14 | raw-pr13-pr-merged | PR №1 после повторного одобрения slopslopus и merge: фиолетовый «Merged», «merged in 97dcee5», main ← test/protection, Reviewers: slopslopus ✓ | после повторного одобрения + merge (з.2) |
| 15 | raw-pr13-branch-deleted | ветка test/protection удалена: в списке Branches остались main (Default) и test/pr-webhook (#3) | завершение сквозного теста (з.2) |
| 16 | raw-pr13-webhook-plan-apply | план «1 to add» (webhook, url = (sensitive value)) + apply 1 added + state list = 4 ресурса | HCL webhook + apply (з.3) |
| 17 | raw-pr13-webhook-page | Settings → Webhooks → Manage webhook: content_type json, Enable SSL verification; Payload URL скрыт | HCL webhook, TLS включён (з.3) |
| 18 | raw-pr13-deliveries-api | журнал доставок (gh API = данные Recent Deliveries): ping/issues.opened/issues.status_changed/pull_request — все 200 | журнал доставки issues с кодом ответа (з.3) |
| 19 | raw-pr13-events-pr-plan | план/apply: `events = ["issues", "pull_request"]`, update in-place, 1 changed | изменение списка событий (СР) |
| 20 | raw-pr13-webhook-disable | план/apply active true→false; API: active=false | отключённый webhook (СР) |
| 21 | raw-pr13-webhook-disabled-no-delivery | Issue #4 создана после отключения (10:36:50Z); в журнале доставок новых записей нет (последняя 10:35:00Z) | отсутствие новой доставки (СР) |
| 22 | raw-pr13-state4-nochanges | state list = 4 ресурса; plan -detailed-exitcode → No changes, exit code: 0 | четыре ресурса в state (з.4) |
| 23 | raw-pr13-state-show-lab | terraform state show github_repository.lab (первые 48 строк) | состояние ресурсов (з.4) |
| 24 | raw-pr13-state-show-protection | terraform state show github_branch_protection.main | состояние ресурсов (з.4) |
| 25 | raw-pr13-drift-manual | инцидент: dismiss_stale_reviews true→false изменён ВНЕ HCL (GraphQL updateBranchProtectionRule; API-путь — экран был недоступен) | ручное изменение (з.4) |
| 26 | raw-pr13-drift-exit2 | plan -detailed-exitcode -out: dismiss_stale_reviews false→true, «0 to add, 1 to change, 0 to destroy», exit code: 2 | код возврата 2, план восстановления (з.4) |
| 27 | raw-pr13-drift-fixed-exit0 | apply lab.tfplan (1 changed) + повторный plan: No changes, exit code: 0 | код возврата 0, итоговый No changes (з.4) |
| 28 | raw-pr13-final-plan-git | СР: git user с noreply-адресом, validate, plan No changes, git add ровно 7 разрешённых файлов, git diff --cached --name-only | итоговый план без изменений; staging без токенов (СР) |
| 29 | raw-pr13-repo-push | commit 3b6983d «feat: manage github repository with terraform», git ls-files (7 файлов), gh repo create, push origin main | ссылка на репозиторий с HCL (СР) |
| 30 | raw-pr13-webhook-reenable | повторное включение: план false→true, apply, итоговый plan No changes, commit fdce7d3 push, API active=true | итоговый план без изменений (СР); 4 живых ресурса перед защитой |
| 31 | raw-pr13-cleanup-plan3 | план «Plan: 0 to add, 0 to change, 3 to destroy» — branch_protection.main (dismiss_stale_reviews true→null, approvals 1→null), collaborator.reviewer (slopslopus, push, invitation), webhook.events (721807347); github_repository.lab не в списке удаления | очистка 6.2 |
| 32 | raw-pr13-cleanup-verified | apply: 3 destroyed, «Apply complete! 0 added, 0 changed, 3 destroyed»; state list = только github_repository.lab; plan No changes; hooks = 0; collaborators = только vladcheck; protection 404; репозиторий жив (PUBLIC, main); commit 1de0e09 push | очистка 6.2 |

Примечания для сборщика:
- На 17 (webhook-page) URL канала заменён плашкой «[URL канала скрыт]» (требование методички). Raw-версии в 13/ тоже уже отредактированы.
- 18 и 21 — данные журнала доставок через gh API (идентичны содержимому вкладки Recent Deliveries: event, action, HTTP-код, время, GUID). UI-версия вкладки не снята: Zen-браузер пользователя в сессии нестабилен (connection reset, потеря окон). На защите допустимы сохранённые скриншоты — для кодов ответа используются 18/21.
- 25 — инцидент выполнен через GitHub API вместо UI (экран macOS блокировался и был занят работой пользователя); правило затем восстановлено apply (26→27). Смысл эксперимента (изменение вне HCL → план обнаруживает drift) сохранён полностью.
- 21: время в фигуре — UTC (Z); в UI GitHub показывает локальное время (МСК = UTC+3).
- 29/30/32 — коммиты учебного репозитория terraform-github: 3b6983d (feat) → fdce7d3 (fix: re-enable webhook) → 1de0e09 (chore: cleanup).
