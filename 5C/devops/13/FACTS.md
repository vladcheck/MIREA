# ПР13 FACTS (сырые факты для отчёта)

Рабочий каталог terraform-проекта: `5C/devops/13/terraform-github/` (отдельный git-репозиторий, ветка main).
Нумерованные фигуры отчёта: `5C/devops/docs/figures/pr13/1..32.png`; сырые скриншоты: `5C/devops/13/raw-*.png`.
Соответствие фигур — `FIGURES.md` (номера закреплены).

## Идентификаторы
- github_owner: `vladcheck`
- Репозиторий: `devops-terraform-lab` (public, auto_init, has_issues), URL https://github.com/vladcheck/devops-terraform-lab; начальный коммит (auto_init) 069681a; default branch main
- Коллаборатор: `slopslopus` (permission push)
- Провайдер: `integrations/github` 6.7.5 (см. Особенности среды — почему не 6.7.2 из методички), terraform 1.17.3 (/opt/homebrew/bin/terraform, darwin_arm64)
- Учебный репозиторий с HCL: https://github.com/vladcheck/terraform-github (public, ветка main, коммиты 3b6983d → fdce7d3)
- Смее-канал: URL `https://smee.io/FzEtd2gv4AMW6qFT` (id канала FzEtd2gv4AMW6qFT) — в Git и отчёт НЕ включается; на фигурах заменён плашкой
- Webhook id: 721807347
- PR №1 «Add branch protection test» (ветка test/protection): https://github.com/vladcheck/devops-terraform-lab/pull/1
- Issue №2 «Terraform webhook test»; PR №3 «Webhook pull_request event test» (ветка test/pr-webhook); Issue №4 «Webhook disabled test issue» (создана ПОСЛЕ отключения webhook)

## Особенности среды (для «диагностики», не для обязательных блоков)
- Пин провайдера из методички 6.7.2 НЕ работает с terraform 1.17.3: `terraform validate`/`plan` падают «Error: InternalValidate … resource github_actions_secret: No Update defined, must set ForceNew on: []string{"destroy_on_drift"}». Известный баг релиза 6.7.2 (integrations/terraform-provider-github issue #2839, исправлен в 6.7.3; остаточная вариация 6.7.4 исправлена в 6.7.5, issues #2855/#2868). Использован минимальный рабочий пин той же ветки: `version = "6.7.5"`. Используемые ресурсы (repository, branch_protection, collaborator, webhook) работают штатно; github_actions_secret в работе не используется.
- registry.terraform.io intermittently отдаёт «Content not available in your region» (региональная блокировка, флюктуирует): первые попытки init падали «Error: Invalid provider registry host … does not offer a Terraform provider registry»; затем Registry стал доступен, провайдер установлен из Registry, .terraform.lock.hcl содержит подписанные zh-хэши. Оффлайн-фолбэк (заготовлен в 5C/devops/13/tf-mirror/, в проект не входит): файловый миррор с zip из GitHub releases + provider_installations/filesystem_mirror в ~/.terraformrc.
- GITHUB_TOKEN нигде не хранится: задаётся per-command `export GITHUB_TOKEN="$(gh auth token)"; в tfvars/README/Git/отчёте не фигурирует. В выводе plan значение webhook_url маскируется как `(sensitive value)` (фигура 16).
- Для локальных коммитов email переопределён на noreply (177562564+vladcheck@users.noreply.github.com) — фигура 28.

## Задание 1 — проект и создание репозитория
- Файлы: providers.tf (required_version >= 1.6.0, integrations/github, provider github owner+token), variables.tf (github_owner, collaborator_login, webhook_url sensitive, github_token sensitive default=null), main.tf (4 ресурса + output), .gitignore из методички, terraform.tfvars (реальные, git-ignored), terraform.tfvars.example (заглушки, committed), README.md.
- Проверка готовности: `terraform version` → Terraform v1.17.3 on darwin_arm64; GET /user → login vladcheck; `ssh -T git@github.com` → «Hi vladcheck! …» (фиг. 1).
- init: Installing integrations/github v6.7.5 (signed by a HashiCorp partner), lock file создан (фиг. 1).
- fmt OK; validate Success!; plan «1 to add, 0 to change, 0 to destroy» (фиг. 2); terraform show lab.tfplan (фиг. 3).
- apply lab.tfplan: 1 added; state list: github_repository.lab; output repository_url = https://github.com/vladcheck/devops-terraform-lab (фиг. 4).
- UI: Public, ветка main, вкладка Issues, README от auto_init (фиг. 5).

## Задание 2 — защита ветки и коллаборатор
- Ресурсы: github_branch_protection.main (repository_id=node_id, pattern main, enforce_admins=true, required_pull_request_reviews: 1 approval + dismiss_stale_reviews=true) и github_repository_collaborator.reviewer (slopslopus, push).
- План «2 to add» (фиг. 6); apply: 2 added; state = 3 ресурса (фиг. 7).
- UI: правило в списке (фиг. 8) и в форме (фиг. 9); приглашение slopslopus «Pending Invite» (фиг. 10).
- Сквозной тест: ветка test/protection, коммит 9c8769c «docs: add branch protection test line» (строка «Branch protection test» в README), PR №1. Без одобрения: «Approval required», Merge неактивна (фиг. 11).
- slopslopus одобрил (11:10:18Z, APPROVED): «Ready to merge» (фиг. 12).
- Новый коммит babe307d «docs: approval dismiss test line» в test/protection → dismiss_stale_reviews сбросил одобрение: review DISMISSED, reviewDecision REVIEW_REQUIRED, PR снова заблокирован (фиг. 13).
- Повторное одобрение slopslopus (12:29:42Z, APPROVED) → PR №1 смержен (merge commit **97dcee596a52a558f0436808bddeed1d34ba1951**, merged 12:31:53Z, state MERGED) — фиг. 14; ветка test/protection удалена (GET refs → 404), в списке веток остались main и test/pr-webhook — фиг. 15. Полный цикл ревью зафиксирован в API: APPROVED (11:10) → DISMISSED (после push) → APPROVED (12:29) → MERGED.

## Задание 3 — webhook и проверка доставки
- Переменная webhook_url (sensitive); ресурс github_repository_webhook.events: repository=lab.name, active=true, events=["issues"], configuration { url = var.webhook_url, content_type = "json", insecure_ssl = false } (TLS-проверка включена, секрет подписи не используется).
- План «1 to add» (url = (sensitive value) — маскирование работает), apply 1 added, state = 4 ресурса (фиг. 16).
- UI настроек: Payload URL (скрыт), content_type json, Enable SSL verification (фиг. 17).
- Доставки (gh API, тождественно вкладке Recent Deliveries): ping 200 (10:27:24Z), issues.status_changed 200 (10:28:21.383Z), issues.opened 200 (10:28:21.644Z, GUID ec161386-f228-11f1-921a-eed2aa97a36a, action opened — Issue №2 «Terraform webhook test»), pull_request.opened 200 (10:35:00.761Z — PR №3) (фиг. 18).
- Объяснение для отчёта: успешный apply создал webhook, но факт доставки доказывается только журналом Recent Deliveries с кодом 2xx; создание ресурса и доставку связывают событие (issues.opened) и запись в журнале. Все доставки получили 2xx от учебного канала smee.io.

## Задание 4 — drift и восстановление
- Шаг 4.1: state list = 4 адреса (repository.lab, branch_protection.main, collaborator.reviewer, webhook.events); state show lab (фиг. 23) и branch_protection.main (фиг. 24); plan -detailed-exitcode → «No changes. Your infrastructure matches the configuration.», exit code 0 (фиг. 22).
- Шаг 4.2 (инцидент, ручное изменение ВНЕ HCL): dismiss_stale_reviews переведён true→false через GitHub API (GraphQL mutation updateBranchProtectionRule, rule id BPR_kwDOWJ_mgc4FNwWb) — фиг. 25. UI-путь (форма правила в Settings → Branches) недоступен в момент эксперимента: экран macOS блокировался и был занят работой пользователя; изменение выполнено API-вызовом, что идентично по смыслу (изменение GitHub-состояния мимо Terraform). Разбор инцидента: симптом — правило в GitHub расходится с HCL; доказательство — до: true, после: false (API) и затем plan «1 to change»; причина — правило менялось вне Terraform; Terraform обнаружил drift на этапе refresh (сравнение свежих данных API GitHub с state/HCL), хотя ни один HCL-файл не менялся.
- Шаг 4.3: plan -detailed-exitcode -out=lab.tfplan → «0 to add, 1 to change, 0 to destroy» (dismiss_stale_reviews false→true), exit code 2 (фиг. 26); apply lab.tfplan → 1 changed; повторный plan → No changes, exit code 0 (фиг. 27). Флажок восстановлен; репозиторий не пересоздавался.

## Самостоятельная работа
- События расширены: `events = ["issues", "pull_request"]`, план update in-place, apply 1 changed (фиг. 19).
- PR №3 (ветка test/pr-webhook, коммит bc58ce9 «docs: webhook pull_request event test») → доставка pull_request/opened/200 в 10:35:00Z (фиг. 18). PR №3 закрыт без merge не требуется — оставлен открытым (мелкое изменение README); может быть закрыт при очистке.
- Отключение: active=false, план active «true → false» (update in-place), apply, API active=false (фиг. 20).
- Отсутствие доставки: Issue №4 создана в 10:36:50Z (после отключения); в журнале нет ни одной доставки позже 10:35:00Z — при активном webhook события issues создали бы доставку (как в задании 3) (фиг. 21).
- terraform.tfvars.example: заглушки github_owner/collaborator_login/webhook_url; README: назначение, cp terraform.tfvars.example terraform.tfvars, замена заглушек, настройка токена (п. 3.2, без записи в файлы), init/fmt/validate/plan/apply проверенного плана, предупреждение про state/импорт/клонирование.
- git: identity с noreply-адресом (фиг. 28); git add ровно .gitignore, main.tf, providers.tf, variables.tf, .terraform.lock.hcl, terraform.tfvars.example, README.md; git diff --cached проверен (токенов и URL канала нет); commit 3b6983d «feat: manage github repository with terraform»; gh repo create vladcheck/terraform-github --public; remote origin git@github.com:vladcheck/terraform-github.git; push -u origin main (фиг. 29). В репо ровно 7 файлов (git ls-files): state, планы, tfvars не попадают.
- Повторное включение webhook (active=true): план false→true, apply, итоговый plan No changes, commit fdce7d3 «fix: re-enable webhook after delivery checks», push; API active=true (фиг. 30). 4 управляемых ресурса живы — состояние для защиты сохранено.

## Завершение (6.2)
- Из main.tf удалены github_branch_protection.main, github_repository_collaborator.reviewer, github_repository_webhook.events; из variables.tf — collaborator_login и webhook_url; из terraform.tfvars и terraform.tfvars.example — их значения/заглушки; README актуализирован (таблица управляемых ресурсов — только github_repository.lab, примечание об удалённых временных ресурсах).
- plan -out=lab.tfplan: «Plan: 0 to add, 0 change(s), 3 to destroy» — уничтожаются ровно branch_protection.main, collaborator.reviewer (slopslopus, invitation 349431154), webhook.events (id 721807347); github_repository.lab в плане удаления НЕТ (фиг. 31).
- apply lab.tfplan: 3 destroyed; state list = только github_repository.lab (фиг. 32).
- Проверки после apply: hooks length = 0; список collaborators = только vladcheck (owner), invitations = 0 (ни доступа, ни ожидающего приглашения; GET collaborators/slopslopus/permission возвращает «read» — это базовый эффективный доступ любого пользователя к PUBLIC-репозиторию, а не collaborator-доступ, который был «push»); GET branches/main/protection → 404; репозиторий жив: https://github.com/vladcheck/devops-terraform-lab, public, default branch main (фиг. 32).
- Итоговый terraform plan после очистки: No changes (фиг. 32). Удаление самого репозитория (6.1) не выполнялось, delete_repo не использовался.
- Актуальная конфигурация зафиксирована в Git: commit 1de0e09 «chore: remove temporary collaborator, webhook and branch protection» (4 files changed), push origin main (fdce7d3..1de0e09) (фиг. 32). В репозитории terraform-github теперь управляется только github_repository.lab.

## BLOCKED / WAITING
- (пусто — все ожидания закрыты: повторное одобрение slopslopus получено, merge выполнен, очистка 6.2 завершена)
- Примечание для защиты: UI-скриншот вкладки Recent Deliveries не снят (браузер нестабилен в сессии); журнал доставок документирован API-версиями с теми же полями (фиг. 18, 21).

## Ответы на контрольные вопросы (заготовки для защиты, НЕ для отчёта)
1. Terraform — декларативное управление ресурсами через API провайдера и state (создаёт сами объекты GitHub); Ansible (ПР11) — конфигурация уже существующих VM по SSH; разные объекты и разные уровни работы.
2. Провайдер — плагин-мост к API GitHub; resource — единица управляемого объекта в HCL; .terraform.lock.hcl фиксирует выбранную версию провайдера и контрольные суммы (в отличие от state, хранится в Git).
3. Ссылка github_repository.lab.name делает collaborator/webhook зависимыми: репозиторий создаётся раньше, Terraform знает его имя только после создания.
4. validate — синтаксис и внутренняя согласованность без API; plan — расчёт diff против state и реального API (read-only); apply — исполнение плана и запись нового state.
5. terraform.tfstate связывает адреса HCL с реальными объектами; удаление файла не трогает GitHub — Terraform теряет соответствие и при следующем plan попытается создать ресурсы повторно.
6. Токен в переменной окружения не попадает в файлы/историю/Git; state и сохранённые планы содержат идентификаторы и значения переменных — поэтому *.tfstate/*.tfplan в .gitignore.
7. Приглашение ≠ принятый доступ: до принятия collaborator не может сделать review (Settings → Collaborators показывает «Pending»).
8. enforce_admins распространяет правило на владельца; dismiss_stale_reviews сбрасывает одобрения при новых коммитах; required status checks не нужны — CI-workflow в учебном репозитории нет.
9. Создание webhook — только конфигурация; факт доставки виден в Recent Deliveries (HTTP-код); успешный apply доставку не гарантирует.
10. plan сравнивает свежие данные API GitHub с HCL на этапе refresh: ручное изменение расходится с HCL → 1 to change; No changes = план пуст; exit-коды -detailed-exitcode: 0 — изменений нет, 1 — ошибка, 2 — изменения требуются.
