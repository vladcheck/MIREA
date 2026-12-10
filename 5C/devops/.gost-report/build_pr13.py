from gost_report import Report, TitleConfig, MIREA_PROFILE
import gost_report

gost_report._TITLE_TOP_GAP = 4
gost_report._TITLE_MID_GAP = 2

# Личные поля преподавателя берутся из .gost-report.env; ФИО/группа/год заданы
# явно, как в соседних билдерах (глобальный конфиг ~/.config/gost-report/config
# отсутствует, env-источника для полей студента нет).
r = Report(TitleConfig(
    work_type="Практическое занятие",
    work_number="№13",
    topic="Инфраструктура как код. Terraform, HCL, управление ресурсами GitHub",
    discipline="Инструменты девопс",
    student_name="Валекжанин В.С.",
    student_group="ЭФБО-04-24",
    year="2026",
), profile=MIREA_PROFILE)

# Номера страниц сверены с PDF-рендером (pypdf, 46 стр.).
r.toc_static([
    (1, "Введение", 3),
    (1, "1 Задание 1. Проект и создание репозитория", 6),
    (1, "2 Задание 2. Защита ветки и коллаборатор", 12),
    (1, "3 Задание 3. Webhook и проверка доставки", 21),
    (1, "4 Самостоятельная работа. События и отключение webhook", 25),
    (1, "5 Задание 4. Drift и восстановление", 28),
    (1, "6 Самостоятельная работа. Конфигурация в Git", 33),
    (1, "7 Завершение работы и условия сдачи", 38),
    (1, "8 Ответы на контрольные вопросы", 41),
    (1, "Заключение", 44),
    (1, "Список использованных источников", 45),
])

r.bib.add("metod", type="web",
          authors=["Гиматдинов Д.М."],
          title="DEV_13. Инфраструктура как код. Terraform, HCL, управление ресурсами GitHub: методические указания к практическим занятиям",
          url="https://gitverse.ru/dgimatdinov/DevOps_2026/content/master/DEV_13.md",
          accessed="07.12.2026")
r.bib.add("provider-docs", type="web",
          authors=["HashiCorp"],
          title="GitHub Provider // Terraform Registry, версия 6.7.5",
          url="https://registry.terraform.io/providers/integrations/github/6.7.5/docs",
          accessed="07.12.2026")
r.bib.add("tf-plan", type="web",
          authors=["HashiCorp"],
          title="Terraform plan command reference // HashiCorp Developer",
          url="https://developer.hashicorp.com/terraform/cli/commands/plan",
          accessed="07.12.2026")
r.bib.add("gh-deliveries", type="web",
          authors=["GitHub"],
          title="Viewing webhook deliveries // GitHub Docs",
          url="https://docs.github.com/en/webhooks/testing-and-troubleshooting-webhooks/viewing-webhook-deliveries",
          accessed="07.12.2026")
r.bib.add("tf-install", type="web",
          authors=["HashiCorp"],
          title="Install Terraform // HashiCorp Developer",
          url="https://developer.hashicorp.com/terraform/install",
          accessed="07.12.2026")
r.bib.add("issue2839", type="web",
          authors=[],
          title="InternalValidate: resource github_actions_secret, No Update defined, must set ForceNew on destroy_on_drift // integrations/terraform-provider-github, issue № 2839",
          url="https://github.com/integrations/terraform-provider-github/issues/2839",
          accessed="07.12.2026")
r.bib.add("tf-sensitive", type="web",
          authors=["HashiCorp"],
          title="Manage sensitive data in your configuration // HashiCorp Developer",
          url="https://developer.hashicorp.com/terraform/language/manage-sensitive-data",
          accessed="07.12.2026")
r.bib.add("gh-emails", type="web",
          authors=["GitHub"],
          title="Email addresses // GitHub Docs",
          url="https://docs.github.com/en/account-and-profile/concepts/email-addresses",
          accessed="07.12.2026")

r.h1("Введение", center=True)
r.text(f"Цель работы: сформировать практические навыки декларативного управления "
       f"инфраструктурой средствами Terraform на примере ресурсов GitHub "
       f"{r.bib.cite('metod')}.")
r.text("Задачи работы по методическим указаниям [1]:")
r.bullet([
    "описать ресурсы и зависимости между ними на языке HCL;",
    "настроить провайдер integrations/github и аутентификацию без хранения "
    "токена в Git;",
    "создать репозиторий, правило защиты ветки, коллаборатора и webhook "
    "средствами Terraform;",
    "исследовать назначение команд init, validate, plan, apply и файла состояния;",
    "обнаружить и устранить расхождение конфигурации, вызванное ручным "
    "изменением, подтвердить отсутствие изменений при повторном планировании.",
])
r.text(f"Инфраструктура как код управляет ресурсами через машиночитаемые "
       f"конфигурации, которые хранятся в Git. Terraform работает декларативно: "
       f"конфигурация описывает желаемое состояние, plan рассчитывает необходимые "
       f"изменения, провайдер выполняет запросы к API GitHub {r.bib.cite('metod')}. "
       f"Провайдер integrations/github даёт типы ресурсов, используемые в работе: "
       f"github_repository, github_branch_protection, "
       f"github_repository_collaborator и github_repository_webhook "
       f"{r.bib.cite('provider-docs')}.")
r.text(f"Файл terraform.tfstate связывает адреса ресурсов в HCL с реальными "
       f"объектами GitHub; удаление state не удаляет инфраструктуру, Terraform "
       f"теряет соответствие и при следующем plan может попытаться создать ресурсы "
       f"повторно {r.bib.cite('metod')}. Файл .terraform.lock.hcl фиксирует "
       f"выбранную версию провайдера и контрольные суммы и, в отличие от state, "
       f"хранится в Git. Цикл управления образуют команды init, fmt, validate, "
       f"plan и apply: validate проверяет синтаксис без обращения к API, plan "
       f"рассчитывает изменения по свежим данным API, apply исполняет план и "
       f"записывает новый state {r.bib.cite('tf-plan')}.")
r.text(f"Drift, расхождение фактической конфигурации с описанием в HCL, "
       f"обнаруживается при обычном plan на этапе обновления сведений об "
       f"управляемых ресурсах; apply устраняет расхождение, если провайдер "
       f"поддерживает соответствующее изменение. No changes означает отсутствие "
       f"запланированных изменений, а не контроль всех настроек GitHub "
       f"{r.bib.cite('metod')}. Webhook отличается от GitHub Actions: при "
       f"наступлении события GitHub отправляет HTTP POST на заданный URL, и само "
       f"наличие webhook в настройках доставку не доказывает, её показывает журнал "
       f"Recent Deliveries {r.bib.cite('gh-deliveries')}.")
r.text(f"В работах № 9 и № 10 защита ветки настраивалась вручную через интерфейс "
       f"GitHub, в работе № 11 желаемое состояние VM описывалось плейбуком "
       f"Ansible; здесь тот же декларативный подход применён к настройкам самого "
       f"GitHub {r.bib.cite('metod')}. Terraform 1.17.3 установлен на хостовой "
       f"macOS по официальной инструкции {r.bib.cite('tf-install')}; VM, Docker и "
       f"облачная инфраструктура не требуются, стенды предыдущих работ не "
       f"затрагиваются. Управляемый объект, новый публичный репозиторий "
       f"vladcheck/devops-terraform-lab в личном аккаунте vladcheck.")
r.text(f"Пин провайдера из методических указаний, версия 6.7.2, в среде курса не "
       f"работает с Terraform 1.17.3: validate и plan падают с ошибкой "
       f"InternalValidate у ресурса github_actions_secret, «No Update defined, "
       f"must set ForceNew on: destroy_on_drift». Это известный дефект релиза "
       f"6.7.2, issue № 2839 репозитория integrations/terraform-provider-github, "
       f"исправлен в 6.7.3; остаточная вариация 6.7.4 исправлена в 6.7.5 "
       f"{r.bib.cite('issue2839')}. Использован минимальный рабочий пин той же "
       f"ветки провайдера, в providers.tf зафиксирована версия 6.7.5. Ресурсы, "
       f"задействованные в работе, repository, branch_protection, collaborator и "
       f"webhook, с этой версией работают штатно; ресурс github_actions_secret "
       f"не используется.")
r.text("Реестр registry.terraform.io в день работы периодически отдавал сообщение "
       "«Content not available in your region»: первые попытки init завершались "
       "ошибкой Invalid provider registry host, затем реестр стал доступен, "
       "провайдер установлен из Registry, .terraform.lock.hcl получил подписанные "
       "хэши. На случай повторного отказа заготовлено файловое зеркало из zip "
       "архивов GitHub releases с блоком provider_installations filesystem_mirror "
       "в ~/.terraformrc; в состав проекта оно не входит.")
r.text(f"Токен GitHub нигде не хранится и в файлы не записывается: перед каждой "
       f"командой он задаётся в терминале через переменную окружения GITHUB_TOKEN, "
       f"значение берётся из локального сеанса gh командой gh auth token; state и "
       f"сохранённые планы содержат значения переменных, поэтому исключены из Git "
       f"{r.bib.cite('tf-sensitive')}.")

r.h1("1 Задание 1. Проект и создание репозитория")
r.task("Задание 1. Проект, конфигурация и создание репозитория.")
r.text("Проект создан в отдельном каталоге terraform-github с git init -b main; "
       "umask 077 ограничивает права новых файлов в текущем терминале. Файл "
       ".gitignore создан до первого запуска Terraform [1].")
l1 = r.listing('''.terraform/
*.tfstate
*.tfstate.*
*.tfplan
*.tfvars
*.tfvars.json
crash*.log
.env''', "Файл .gitignore проекта")
r.text(f"Состав .gitignore приведён {r.ref.on_listing(l1)}. Файлы state и "
       f"сохранённых планов содержат сведения об инфраструктуре и значения "
       f"переменных, поэтому в Git не попадают; .terraform.lock.hcl, наоборот, "
       f"хранится в Git {r.bib.cite('tf-sensitive')}.")
l2 = r.listing('''terraform {
  required_version = ">= 1.6.0"

  required_providers {
    github = {
      source  = "integrations/github"
      version = "6.7.5"
    }
  }
}

provider "github" {
  owner = var.github_owner
  token = var.github_token
}''', "Файл providers.tf: требуемая версия Terraform и провайдер github")
r.text(f"Блок terraform приведён {r.ref.on_listing(l2)}. Версия провайдера "
       f"зафиксирована значением 6.7.5 вместо пина 6.7.2 из методических "
       f"указаний, причина изложена во введении. Токен провайдер получает из "
       f"переменной github_token со значением по умолчанию null; при null "
       f"провайдер читает переменную окружения GITHUB_TOKEN, задаваемую перед "
       f"каждой командой.")
l3 = r.listing('''variable "github_owner" {
  description = "GitHub owner (personal account login)"
  type        = string
}''', "Переменная github_owner в variables.tf")
r.text(f"На момент задания 1 в variables.tf описана одна переменная "
       f"{r.ref.on_listing(l3)}; её значение подставлено в terraform.tfvars, "
       f"который в Git не входит. Переменные collaborator_login и webhook_url "
       f"добавляются в заданиях 2 и 3.")
l4 = r.listing('''resource "github_repository" "lab" {
  name        = "devops-terraform-lab"
  description = "Managed by Terraform"
  visibility  = "public"
  auto_init   = true
  has_issues  = true
}

output "repository_url" {
  value = github_repository.lab.html_url
}''', "Ресурс github_repository.lab и output в main.tf")
r.text(f"Исходный состав main.tf приведён {r.ref.on_listing(l4)}: auto_init "
       f"инициализирует репозиторий коммитом с README, ветка берётся из "
       f"настройки аккаунта, в подразделе 3.3 методических указаний выбрана "
       f"main; output выводит URL репозитория [1].")
r.text("Готовность проверена до init: terraform version вернул Terraform v1.17.3 "
       "на darwin_arm64, запрос GET /user к API GitHub ответил логином vladcheck, "
       "ssh -T git@github.com приветствием Hi vladcheck! (рисунок 1). При init "
       "провайдер integrations/github установлен версии 6.7.5 с подписью "
       "HashiCorp partner, создан .terraform.lock.hcl.")
f1 = r.figure("pr13/1.png", "Готовность среды: terraform v1.17.3, запрос /user, ssh -T и init с установкой провайдера 6.7.5")
r.text(f"Готовность среды и установка провайдера показаны {r.ref.on_figure(f1)}.")
r.text("terraform fmt вернул форматирование без замечаний, validate завершился "
       "сообщением Success!, план показал 1 to add, 0 to change, 0 to destroy "
       "(рисунок 2).")
f2 = r.figure("pr13/2.png", "fmt, validate и первый план: 1 to add, 0 to change, 0 to destroy")
r.text(f"Первый план показан {r.ref.on_figure(f2)}. Содержимое сохранённого плана "
       f"выведено командой terraform show lab.tfplan: ресурс github_repository.lab "
       f"с именем devops-terraform-lab, видимость public, auto_init и has_issues "
       f"включены (рисунок 3).")
f3 = r.figure("pr13/3.png", "Содержимое сохранённого плана: terraform show lab.tfplan")
r.text(f"Содержимое плана показано {r.ref.on_figure(f3)}. Проверенный план "
       f"применён командой apply lab.tfplan без дополнительного подтверждения: "
       f"1 added, в state появился адрес github_repository.lab, output "
       f"repository_url вернул https://github.com/vladcheck/devops-terraform-lab "
       f"(рисунок 4).")
f4 = r.figure("pr13/4.png", "apply lab.tfplan: 1 added, state list и output repository_url")
r.text(f"Результат apply показан {r.ref.on_figure(f4)}. Репозиторий в интерфейсе "
       f"GitHub публичный, ветка main существует, вкладка Issues доступна, README "
       f"создан auto_init (рисунок 5).")
f5 = r.figure("pr13/5.png", "Репозиторий devops-terraform-lab на GitHub: Public, ветка main, вкладка Issues")
r.text(f"Созданный репозиторий показан {r.ref.on_figure(f5)}.")
r.link("https://github.com/vladcheck/devops-terraform-lab",
       "Репозиторий devops-terraform-lab, управляемый Terraform")

r.h1("2 Задание 2. Защита ветки и коллаборатор")
r.task("Задание 2. Защита ветки и коллаборатор.")
r.text("В variables.tf добавлена переменная collaborator_login; в terraform.tfvars "
       "записан логин одногруппника slopslopus, сам файл в Git не входит. В main.tf "
       "добавлены два ресурса [1].")
l5 = r.listing('''resource "github_branch_protection" "main" {
  repository_id = github_repository.lab.node_id
  pattern       = "main"

  enforce_admins = true

  required_pull_request_reviews {
    required_approving_review_count = 1
    dismiss_stale_reviews           = true
  }
}

resource "github_repository_collaborator" "reviewer" {
  repository = github_repository.lab.name
  username   = var.collaborator_login
  permission = "push"
}''', "Ресурсы github_branch_protection.main и github_repository_collaborator.reviewer")
r.text(f"Ресурсы защиты приведены {r.ref.on_listing(l5)}. Правило для ветки main "
       f"требует одного одобрения PR, сбрасывает устаревшие одобрения при новых "
       f"коммитах и действует и на администратора через enforce_admins; право push "
       f"даёт коллаборатору запись в учебный репозиторий. Обязательные проверки "
       f"статуса не настраиваются: workflow в репозитории нет [1]. Выражение "
       f"github_repository.lab.node_id в repository_id задаёт зависимость: "
       f"правило создаётся только после репозитория, узел которого Terraform "
       f"узнаёт лишь при создании; то же для collaborator через "
       f"github_repository.lab.name.")
r.text("terraform fmt и validate прошли без замечаний, план показал 2 to add "
       "(рисунок 6), apply вернул 2 added, state вырос до трёх ресурсов "
       "(рисунок 7).")
f6 = r.figure("pr13/6.png", "План двух ресурсов: github_branch_protection.main и github_repository_collaborator.reviewer")
r.text(f"План двух ресурсов показан {r.ref.on_figure(f6)}.")
f7 = r.figure("pr13/7.png", "apply: 2 added, state list из трёх ресурсов")
r.text(f"Результат apply показан {r.ref.on_figure(f7)}: в state три адреса, "
       f"github_repository.lab, github_branch_protection.main и "
       f"github_repository_collaborator.reviewer.")
r.text("В Settings на вкладке Branches появилось правило для pattern main "
       "(рисунок 8); форма правила показывает включённые Require a pull request "
       "before merging и Require approvals (рисунок 9). В Settings на вкладке "
       "Collaborators приглашение slopslopus находится в состоянии Pending Invite "
       "(рисунок 10): до принятия приглашения доступ не предоставлен [1].")
f8 = r.figure("pr13/8.png", "Правило защиты ветки main в списке Settings, Branches")
r.text(f"Правило в списке показано {r.ref.on_figure(f8)}.")
f9 = r.figure("pr13/9.png", "Форма правила: обязательное одобрение и сброс устаревших одобрений")
r.text(f"Форма правила показана {r.ref.on_figure(f9)}.")
f10 = r.figure("pr13/10.png", "Приглашение slopslopus в состоянии Pending Invite")
r.text(f"Состояние приглашения показано {r.ref.on_figure(f10)}. Приглашение "
       f"принято до первого одобрения: выполнять review может только "
       f"коллаборатор с принятым доступом [1].")
r.text("Сквозной тест защиты: в ветке test/protection изменён README коммитом "
       "9c8769c, открыт PR №1 «Add branch protection test» в main. До одобрения "
       "слияние заблокировано: статус Approval required, требуется ещё одно "
       "одобрение, кнопка Merge неактивна (рисунок 11).")
f11 = r.figure("pr13/11.png", "PR №1 заблокирован: Approval required, слияние недоступно")
r.text(f"Блокировка до одобрения показана {r.ref.on_figure(f11)}.")
r.text("slopslopus после просмотра изменения выполнил approve в 11:10:18 UTC, "
       "ревью получило статус APPROVED, PR перешёл в состояние Ready to merge "
       "(рисунок 12).")
f12 = r.figure("pr13/12.png", "PR №1 после одобрения slopslopus: Ready to merge")
r.text(f"Одобрение показано {r.ref.on_figure(f12)}.")
r.text("Новый коммит babe307d «docs: approval dismiss test line» в той же ветке "
       "сбросил устаревшее одобрение: ревью помечено DISMISSED, reviewDecision "
       "вернулся в REVIEW_REQUIRED, PR снова заблокирован (рисунок 13). Так "
       "работает dismiss_stale_reviews из HCL.")
f13 = r.figure("pr13/13.png", "Новый коммит babe307d сбросил одобрение: ревью DISMISSED, снова Approval required")
r.text(f"Сброс одобрения показан {r.ref.on_figure(f13)}.")
r.text("После повторного одобрения slopslopus в 12:29:42 UTC запрос №1 слит в "
       "main merge-коммитом 97dcee596a52a558f0436808bddeed1d34ba1951 в "
       "12:31:53 UTC (рисунок 14). Ветка test/protection удалена, в списке веток "
       "остались main и test/pr-webhook (рисунок 15). Полный цикл ревью "
       "зафиксирован в API: одобрение в 11:10, сброс после нового коммита, "
       "повторное одобрение в 12:29, слияние. Сквозной тест завершён до защиты, "
       "правило защиты при этом не отключалось [1].")
f14 = r.figure("pr13/14.png", "PR №1 после повторного одобрения: merge выполнен")
r.text(f"Слияние после повторного одобрения показано {r.ref.on_figure(f14)}.")
f15 = r.figure("pr13/15.png", "Ветка test/protection удалена после merge")
r.text(f"Удаление ветки показано {r.ref.on_figure(f15)}.")

r.h1("3 Задание 3. Webhook и проверка доставки")
r.task("Задание 3. Webhook и проверка доставки.")
r.text("Приёмником событий выбран учебный канал сервиса smee.io; URL канала в Git "
       "и отчёт не включается, на скриншотах значение закрыто [1]. В variables.tf "
       "добавлена sensitive переменная webhook_url, в main.tf добавлен ресурс "
       "github_repository_webhook.events.")
l6 = r.listing('''resource "github_repository_webhook" "events" {
  repository = github_repository.lab.name
  active     = true
  events     = ["issues"]

  configuration {
    url          = var.webhook_url
    content_type = "json"
    insecure_ssl = false
  }
}''', "Ресурс github_repository_webhook.events на момент задания 3")
r.text(f"Ресурс webhook приведён {r.ref.on_listing(l6)}: событие issues, активный "
       f"webhook, url из sensitive переменной, content_type json, insecure_ssl "
       f"false, проверка TLS включена. Секрет подписи в учебном канале не "
       f"используется; реальный обработчик обязан проверять заголовок "
       f"X-Hub-Signature-256 [1]. К этому моменту variables.tf содержит все "
       f"четыре переменные проекта.")
l7 = r.listing('''variable "github_owner" {
  description = "GitHub owner (personal account login)"
  type        = string
}

variable "collaborator_login" {
  description = "GitHub-логин коллаборатора, приглашаемого в учебный репозиторий"
  type        = string
}

variable "webhook_url" {
  description = "HTTPS URL приёмника webhook (учебный канал smee.io)"
  type        = string
  sensitive   = true
}

variable "github_token" {
  description = "GitHub PAT; передаётся через переменную окружения GITHUB_TOKEN (см. README), в terraform.tfvars не записывается"
  type        = string
  sensitive   = true
  default     = null
}''', "Файл variables.tf после всех дополнений")
r.text(f"Итоговый состав variables.tf приведён {r.ref.on_listing(l7)}. Флаг "
       f"sensitive скрывает значение в обычном выводе, но не защищает его в state "
       f"и сохранённых планах, поэтому эти файлы исключены из Git "
       f"{r.bib.cite('tf-sensitive')}.")
r.text("План показал 1 to add, значение url в выводе скрыто как sensitive value; "
       "apply вернул 1 added, state вырос до четырёх ресурсов (рисунок 16).")
f16 = r.figure("pr13/16.png", "План и apply webhook: 1 to add, url скрыт как sensitive value, state из четырёх ресурсов")
r.text(f"План и apply webhook показаны {r.ref.on_figure(f16)}. Страница webhook в "
       f"Settings подтверждает content_type json и включённую проверку SSL, поле "
       f"Payload URL на скриншоте закрыто (рисунок 17).")
f17 = r.figure("pr13/17.png", "Страница webhook: content_type json, проверка SSL включена, URL канала скрыт")
r.text(f"Страница webhook показана {r.ref.on_figure(f17)}.")
r.text("Факт доставки доказывает журнал: записи получены через gh API, содержимое "
       "тождественно вкладке Recent Deliveries, те же поля события, действия, "
       "HTTP-кода, времени и GUID [4]. Четыре доставки с кодом 200: ping в "
       "10:27:24 UTC при создании webhook, issues.status_changed в 10:28:21 и "
       "issues.opened в 10:28:21 при создании Issue №2 «Terraform webhook test», "
       "запись opened имеет GUID ec161386-f228-11f1-921a-eed2aa97a36a, и "
       "pull_request.opened в 10:35:00 при создании PR №3 (рисунок 18).")
f18 = r.figure("pr13/18.png", "Журнал доставок: ping и события issues с кодом 200")
r.text(f"Журнал доставок показан {r.ref.on_figure(f18)}. Успешный apply создал "
       f"webhook, но создание ресурса и доставку связывают только событие и "
       f"запись журнала с кодом 2xx; создание ресурса само по себе доставку не "
       f"гарантирует [1]. Состав доставок сведён в таблицу 1.")
t1 = r.table([
    ["Событие", "Код HTTP", "Время, UTC", "Что произошло"],
    ["ping", "200", "10:27:24", "Создание webhook"],
    ["issues.status_changed", "200", "10:28:21", "Создание Issue №2 Terraform webhook test"],
    ["issues.opened", "200", "10:28:21", "Создание Issue №2 Terraform webhook test"],
    ["pull_request.opened", "200", "10:35:00", "Создание PR №3"],
], caption="Журнал доставок webhook: события и коды ответов")
r.text(f"Доставки перечислены {r.ref.in_table(t1)}: все четыре завершились кодом "
       f"200, учебный канал подтвердил приём каждого события.")

r.h1("4 Самостоятельная работа. События и отключение webhook")
r.task("Задание для самостоятельной работы. Расширение событий и отключение webhook.")
r.text("Список событий расширен до issues и pull_request: план предложил "
       "обновление in-place, apply вернул 1 changed, пересоздания ресурса не "
       "потребовалось (рисунок 19).")
f19 = r.figure("pr13/19.png", "Расширение событий: план и apply update in-place, 1 changed")
r.text(f"Изменение списка событий показано {r.ref.on_figure(f19)}.")
r.text("Проверка нового события: в ветке test/pr-webhook изменён README коммитом "
       "bc58ce9, открыт PR №3 «Webhook pull_request event test»; в журнале "
       "появилась доставка pull_request с действием opened и кодом 200 в "
       "10:35:00 UTC, четвёртая строка таблицы 1 и рисунка 18. Слияние для "
       "проверки доставки не требовалось, PR №3 оставлен открытым.")
r.text("Отключение: в HCL значение active заменено на false, план показал "
       "обновление in-place с true на false, apply выполнен; по данным API GitHub "
       "webhook неактивен (рисунок 20).")
f20 = r.figure("pr13/20.png", "Отключение webhook: план обновляет active с true на false, API подтверждает отключение")
r.text(f"Отключение показано {r.ref.on_figure(f20)}.")
r.text("Отсутствие доставки: Issue №4 «Webhook disabled test issue» создана в "
       "10:36:50 UTC, позже отключения; в журнале нет ни одной доставки позже "
       "10:35:00, тогда как при активном webhook событие issues создало бы "
       "доставку, как в задании 3 (рисунок 21). Старые записи остались в пределах "
       "трёхдневного срока хранения журнала [1].")
f21 = r.figure("pr13/21.png", "Issue №4 создана после отключения webhook, новых доставок в журнале нет")
r.text(f"Отсутствие новой доставки показано {r.ref.on_figure(f21)}: контролируемая "
       f"пауза отделяет запись Issue №4 от последней доставки, отключённый "
       f"webhook события не отправляет.")

r.h1("5 Задание 4. Drift и восстановление")
r.task("Задание 4. Инцидент drift и восстановление через apply.")
r.text("Перед инцидентом зафиксировано исходное состояние: state list содержит "
       "четыре адреса, github_repository.lab, github_branch_protection.main, "
       "github_repository_collaborator.reviewer и github_repository_webhook.events; "
       "plan -detailed-exitcode вернул No changes. Your infrastructure matches "
       "the configuration. с кодом 0 (рисунок 22). Состояние репозитория выведено "
       "командой terraform state show github_repository.lab (рисунок 23), "
       "состояние правила защиты, github_branch_protection.main (рисунок 24): "
       "required_approving_review_count 1, dismiss_stale_reviews true, "
       "enforce_admins true.")
f22 = r.figure("pr13/22.png", "Четыре ресурса в state, plan -detailed-exitcode вернул No changes с кодом 0")
r.text(f"Исходное состояние показано {r.ref.on_figure(f22)}.")
f23 = r.figure("pr13/23.png", "terraform state show github_repository.lab")
r.text(f"Состояние ресурса репозитория показано {r.ref.on_figure(f23)}.")
f24 = r.figure("pr13/24.png", "terraform state show github_branch_protection.main")
r.text(f"Состояние правила защиты показано {r.ref.on_figure(f24)}.")
r.text("Инцидент: значение dismiss_stale_reviews изменено с true на false вне "
       "Terraform, вызовом API GitHub, GraphQL-мутацией updateBranchProtectionRule "
       "для правила BPR_kwDOWJ_mgc4FNwWb; HCL не менялся. Форма правила в Settings "
       "в момент эксперимента была недоступна, экран macOS блокировался; "
       "изменение выполнено API-вызовом, что по смыслу идентично ручной правке в "
       "интерфейсе: состояние GitHub меняется мимо Terraform (рисунок 25).")
f25 = r.figure("pr13/25.png", "Ручное изменение вне HCL: dismiss_stale_reviews переключён с true на false через API GitHub")
r.text(f"Ручное изменение показано {r.ref.on_figure(f25)}.")
r.text("Разбор инцидента. Симптом: правило защиты в GitHub расходится с описанием "
       "в HCL. Доказательство: значение dismiss_stale_reviews до изменения true, "
       "после изменения false по данным API, обычный plan показывает 1 to change "
       "у github_branch_protection.main. Причина: правило менялось вне Terraform, "
       "и Terraform обнаружил drift на этапе refresh, сравнив свежие данные API "
       "GitHub с state и HCL; ни один файл HCL при этом не редактировался.")
r.text("Исправление: HCL остался источником желаемого состояния. План сформирован "
       "заново командой plan -detailed-exitcode с сохранением в lab.tfplan: "
       "0 to add, 1 to change, 0 to destroy, dismiss_stale_reviews восстанавливается с false "
       "на true, код возврата 2 (рисунок 26). Коды возврата plan -detailed-exitcode: "
       "0 означает отсутствие изменений, 1 ошибку планирования, 2 наличие "
       "запланированных изменений, ошибкой не являющееся [3].")
f26 = r.figure("pr13/26.png", "План восстановления: 0 to add, 1 to change, 0 to destroy, код возврата 2")
r.text(f"План восстановления показан {r.ref.on_figure(f26)}. Правило вручную не "
       f"исправлялось: применён проверенный план, apply вернул 1 changed, "
       f"повторный plan показал No changes с кодом 0 (рисунок 27). Репозиторий "
       f"при этом не пересоздавался.")
f27 = r.figure("pr13/27.png", "apply плана и повторный план: 1 changed, затем No changes с кодом 0")
r.text(f"Восстановление и проверка показаны {r.ref.on_figure(f27)}: флажок "
       f"вернулся к значению из HCL, drift устранён средствами Terraform.")

r.h1("6 Самостоятельная работа. Конфигурация в Git")
r.task("Задание для самостоятельной работы. Сохранение конфигурации и публикация.")
r.text("Создан terraform.tfvars.example с заглушками вместо реальных значений; "
       "README описывает назначение проекта, копирование примера командой cp, "
       "замену заглушек, настройку токена через переменную окружения и порядок "
       "init, fmt, validate, plan и apply проверенного плана; отдельно оговорено, "
       "что клонирование Git-репозитория не восстанавливает состояние Terraform, "
       "для существующей инфраструктуры нужен исходный state либо импорт [1].")
l8 = r.listing('''github_owner       = "your-github-login"
collaborator_login = "reviewer-github-login"
webhook_url        = "https://example.com/webhook"''', "Файл terraform.tfvars.example с заглушками")
r.text(f"Пример файла переменных приведён {r.ref.on_listing(l8)}; реальный "
       f"terraform.tfvars с настоящими значениями в Git не входит.")
l9 = r.listing('''resource "github_repository" "lab" {
  name        = "devops-terraform-lab"
  description = "Managed by Terraform"
  visibility  = "public"
  auto_init   = true
  has_issues  = true
}

resource "github_branch_protection" "main" {
  repository_id = github_repository.lab.node_id
  pattern       = "main"

  enforce_admins = true

  required_pull_request_reviews {
    required_approving_review_count = 1
    dismiss_stale_reviews           = true
  }
}

resource "github_repository_collaborator" "reviewer" {
  repository = github_repository.lab.name
  username   = var.collaborator_login
  permission = "push"
}

resource "github_repository_webhook" "events" {
  repository = github_repository.lab.name
  active     = true
  events     = ["issues", "pull_request"]

  configuration {
    url          = var.webhook_url
    content_type = "json"
    insecure_ssl = false
  }
}

output "repository_url" {
  value = github_repository.lab.html_url
}''', "Итоговый файл main.tf с двумя событиями webhook")
r.text(f"Итоговый main.tf приведён {r.ref.on_listing(l9)}: после повторного "
       f"включения webhook активны оба события, конфигурация соответствует "
       f"живым четырём ресурсам.")
r.text(f"Идентификация git настроена локально для репозитория: имя пользователя "
       f"и noreply-адрес на домене users.noreply.github.com, соответствующий "
       f"приватному режиму email аккаунта "
       f"{r.bib.cite('gh-emails')}. Перед коммитом "
       f"выполнены fmt, validate и plan, план вернул No changes; в индекс добавлены "
       "ровно семь файлов, .gitignore, main.tf, providers.tf, variables.tf, "
       ".terraform.lock.hcl, terraform.tfvars.example и README.md; просмотр "
       "diff --cached подтвердил отсутствие токенов и URL канала (рисунок 28).")
f28 = r.figure("pr13/28.png", "git-идентификация с noreply-адресом, validate, plan без изменений и staged diff из семи файлов")
r.text(f"Подготовка коммита показана {r.ref.on_figure(f28)}.")
r.text("Коммит 3b6983d «feat: manage github repository with terraform» отправлен "
       "в новый публичный репозиторий terraform-github, созданный командой "
       "gh repo create vladcheck/terraform-github --public; remote origin "
       "указывает на git@github.com:vladcheck/terraform-github.git, push -u "
       "origin main выполнен (рисунок 29). git ls-files показывает ровно семь "
       "файлов: state, планы и tfvars в репозиторий не попали [1].")
f29 = r.figure("pr13/29.png", "Коммит 3b6983d, git ls-files из семи файлов, создание репозитория terraform-github и push")
r.text(f"Публикация показана {r.ref.on_figure(f29)}.")
r.link("https://github.com/vladcheck/terraform-github",
       "Репозиторий terraform-github с конфигурацией HCL")
r.link("https://github.com/vladcheck/devops-terraform-lab/pull/1",
       "Запрос на слияние №1 в devops-terraform-lab, сквозной тест защиты")
r.text("Webhook включён обратно: план показал обновление active с false на true, "
       "apply выполнен, итоговый plan вернул No changes; изменения зафиксированы "
       "коммитом fdce7d3 «fix: re-enable webhook after delivery checks» и "
       "отправлены, по данным API GitHub webhook снова активен (рисунок 30).")
f30 = r.figure("pr13/30.png", "Повторное включение webhook: apply, итоговый план No changes, коммит fdce7d3 и push")
r.text(f"Повторное включение показано {r.ref.on_figure(f30)}: четыре управляемых "
       f"ресурса живы, состояние сохранено для защиты.")

r.h1("7 Завершение работы и условия сдачи")
r.text("До защиты сохранены все четыре ресурса. Очистка выполнена по обязательному "
       "подразделу 6.2 методических указаний: из main.tf удалены блоки "
       "github_repository_collaborator.reviewer, github_repository_webhook.events "
       "и github_branch_protection.main, из variables.tf, terraform.tfvars и "
       "terraform.tfvars.example удалены collaborator_login и webhook_url, README "
       "актуализирован [1]. Без коллаборатора владелец не получил бы обязательное "
       "одобрение собственного PR, а enforce_admins не разрешает обход правила, "
       "поэтому защита удаляется вместе с временными ресурсами.")
r.text("План очистки показал 0 to add, 0 change, 3 to destroy и уничтожает ровно "
       "три временных ресурса: github_branch_protection.main, "
       "github_repository_collaborator.reviewer с приглашением 349431154 и "
       "github_repository_webhook.events с идентификатором 721807347; "
       "github_repository.lab в плане удаления нет (рисунок 31).")
r.text("apply вернул Apply complete! 0 added, 0 changed, 3 destroyed, state list "
       "содержит только github_repository.lab, итоговый план вернул No changes "
       "(рисунок 32). Проверки в GitHub: hooks пуст, collaborators содержит "
       "только владельца vladcheck, приглашений нет, запрос правила защиты вернул "
       "404, репозиторий остаётся публичным с веткой main. Полное удаление "
       "инфраструктуры и токен с областью delete_repo не использовались. "
       "Актуальная конфигурация зафиксирована коммитом 1de0e09 «chore: remove "
       "temporary collaborator, webhook and branch protection» и отправлена в "
       "terraform-github.")
f31 = r.figure("pr13/31.png", "План очистки: 0 to add, 0 change, 3 to destroy, репозиторий сохраняется")
r.text(f"План очистки показан {r.ref.on_figure(f31)}.")
f32 = r.figure("pr13/32.png", "apply очистки: 3 destroyed, повторный план без изменений, в GitHub нет коллаборатора, webhook и правила защиты")
r.text(f"Результат очистки показан {r.ref.on_figure(f32)}: управляемым остаётся "
       f"только github_repository.lab, повторные планы возвращают No changes с "
       f"кодом 0.")
r.text("Таблица 2 сверяет условия сдачи из методических указаний с артефактами "
       "работы.")
t2 = r.table([
    ["Условие", "Подтверждение"],
    ["Репозиторий создан через Terraform",
     "apply 1 added и URL на рисунке 4, интерфейс на рисунке 5"],
    ["Ветка main защищена, требуется одно одобрение",
     "HCL в листинге 5, заблокированный PR на рисунке 11, сброс на рисунке 13, "
     "повторное одобрение и merge на рисунках 12 и 14"],
    ["Коллаборатор добавлен средствами Terraform",
     "Ресурс reviewer в листинге 5, приглашение Pending Invite на рисунке 10, "
     "одобрения slopslopus на рисунках 12 и 14"],
    ["Webhook создан, доставка проверена",
     "Ресурс в листинге 6, журнал доставок с кодами 200 на рисунке 18 и в таблице 1"],
    ["Ручной drift обнаружен и устранён через apply",
     "План с кодом 2 на рисунке 26, восстановление и No changes с кодом 0 "
     "на рисунке 27"],
    ["Самостоятельная работа выполнена",
     "Доставка pull_request на рисунке 18, отключение на рисунке 20, отсутствие "
     "доставки на рисунке 21, публикация на рисунке 29"],
    ["HCL и lock-файл в Git, state, планы и токен отсутствуют",
     "git ls-files из семи файлов на рисунке 29, .gitignore в листинге 1, "
     "staged diff без секретов на рисунке 28"],
], caption="Условия сдачи и их подтверждение")
r.text(f"Все семь условий, перечисленные {r.ref.in_table(t2)}, подтверждены "
       f"артефактами работы. Итоговое состояние: в GitHub сохранён репозиторий "
       f"devops-terraform-lab без управляемых вспомогательных ресурсов, "
       f"конфигурация HCL опубликована в terraform-github коммитами 3b6983d, "
       f"fdce7d3 и 1de0e09, повторные планы возвращают No changes.")

r.h1("8 Ответы на контрольные вопросы")
r.text("Методические указания завершают работу десятью контрольными вопросами. "
       "Ниже приведены ответы на них по материалам выполненной работы.")
cqa = [
    ("Чем Terraform отличается от Ansible в задачах настоящей работы?",
     "Terraform описывает желаемые объекты на HCL, создаёт их через API GitHub "
     "и хранит связь с реальными ресурсами в state. Ansible в работе № 11 "
     "настраивал уже существующие виртуальные машины по протоколу SSH. "
     "Инструменты работают на разных уровнях: первый управляет самими "
     "ресурсами GitHub, второй меняет конфигурацию готовых узлов."),
    ("Для чего нужны провайдер, блок resource и файл .terraform.lock.hcl?",
     "Провайдер задаёт плагин, который переводит вызовы Terraform в запросы "
     "к API GitHub. Блок resource описывает одну единицу управления, например "
     "репозиторий или правило защиты ветки. Файл .terraform.lock.hcl фиксирует "
     "выбранную версию провайдера и её контрольные суммы, поэтому повторные "
     "установки дают одинаковый результат. В отличие от state, lock-файл "
     "хранится в Git."),
    ("Как ссылка github_repository.lab.name задаёт зависимость ресурсов?",
     "Ссылка на атрибут name ресурса github_repository.lab передаёт имя "
     "репозитория в ресурсы collaborator и webhook. Terraform видит "
     "зависимость и создаёт репозиторий раньше зависимых ресурсов. Имя до "
     "первого apply неизвестно, поэтому порядок создания нельзя вывести без "
     "такой ссылки."),
    ("Чем validate отличается от plan, а plan от apply?",
     "Команда validate проверяет синтаксис и внутреннюю согласованность "
     "конфигурации без обращений к API. Plan сравнивает конфигурацию с state "
     "и свежим состоянием GitHub и вычисляет разницу, ничего не меняя. "
     "Apply исполняет сохранённый план и записывает новый state."),
    ("Для чего нужен terraform.tfstate? Почему его удаление не уничтожает "
     "инфраструктуру?",
     "Файл terraform.tfstate связывает адреса ресурсов из HCL с реальными "
     "объектами GitHub. Его удаление не затрагивает созданные ресурсы: они "
     "продолжают существовать в GitHub и после потери файла. Terraform при "
     "этом теряет соответствие, и следующий plan посчитает ресурсы новыми "
     "и предложит создать их заново."),
    ("Почему токен передаётся через переменную окружения, а state и планы "
     "не включаются в Git?",
     "Токен передаётся через переменную окружения и не попадает в файлы, "
     "историю команд и Git. State и сохранённые планы содержат "
     "идентификаторы ресурсов и значения переменных, поэтому такие файлы "
     "перечислены в .gitignore. В работе токен задавался командой export "
     "перед каждым запуском Terraform, а plan маскировал секретные значения."),
    ("Почему приглашение коллаборатора не гарантирует возможности выполнить "
     "review?",
     "Приглашение остаётся ожидающим, пока приглашённый пользователь его "
     "не примет. До принятия у коллаборатора нет доступа на запись, поэтому "
     "поставить одобряющий review он не может. Страница настроек в этот "
     "период показывает приглашение со статусом pending."),
    ("Что обеспечивают enforce_admins и dismiss_stale_reviews? Почему здесь "
     "не используются required status checks?",
     "Флаг enforce_admins распространяет правило защиты на владельца "
     "репозитория. Флаг dismiss_stale_reviews сбрасывает устаревшие одобрения "
     "при появлении новых коммитов в ветке. Required status checks не "
     "использовались, потому что в учебном репозитории нет CI-воркфлоу, "
     "и проверять статусы было нечего."),
    ("Почему успешное создание webhook не доказывает успешную доставку "
     "события?",
     "Создание webhook фиксирует только конфигурацию: адрес приёмника, "
     "список событий и признак активности. Факт доставки доказывает журнал "
     "Recent Deliveries с кодом ответа 2xx от приёмной стороны. Успешный "
     "apply гарантирует лишь запись в state, поэтому после создания ресурса "
     "журнал проверялся отдельно."),
    ("Как Terraform обнаружил drift? Что означают No changes и коды возврата "
     "plan -detailed-exitcode?",
     "Plan начинается с этапа refresh: Terraform запрашивает свежее состояние "
     "ресурсов у GitHub и сравнивает его с конфигурацией. Ручное изменение "
     "флага расходилось с HCL, поэтому план показал одну замену. Пустой план "
     "печатает No changes. Код возврата ноль означает отсутствие изменений, "
     "единица сообщает об ошибке, двойка фиксирует запланированные изменения."),
]
for qi, (cq, ca) in enumerate(cqa, 1):
    r.text(f"Вопрос {qi}. {cq}", bold=True)
    r.text(ca)

r.h1("Заключение", center=True)
r.numbered([
    "Проект terraform-github описывает четыре ресурса GitHub на HCL: репозиторий "
    "devops-terraform-lab, правило защиты main с одним обязательным одобрением и "
    "сбросом устаревших одобрений, приглашение коллаборатора slopslopus и "
    "webhook; конфигурация опубликована в репозитории terraform-github коммитами "
    "3b6983d, fdce7d3 и 1de0e09, в Git попали ровно семь файлов.",
    "Провайдер integrations/github установлен версии 6.7.5 вместо пина 6.7.2 из "
    "методических указаний: релиз 6.7.2 содержит известный дефект InternalValidate "
    "у github_actions_secret (issue № 2839), задействованные ресурсы работают "
    "штатно.",
    "Цикл init, fmt, validate, plan, apply выполнен без ошибок: планы вернули "
    "1 to add, 2 to add и 1 to add, state вырос до четырёх ресурсов, output "
    "repository_url вернул адрес созданного репозитория.",
    "Сквозной тест защиты: PR №1 заблокирован без одобрения, одобрение slopslopus "
    "открыло слияние, новый коммит babe307d сбросил устаревшее одобрение, после "
    "повторного одобрения в 12:29:42 UTC запрос слит merge-коммитом 97dcee5 и "
    "ветка test/protection удалена.",
    "Доставки webhook подтверждены журналом с кодами 200: ping при создании, "
    "события issues при создании Issue №2, pull_request после расширения списка "
    "событий; после отключения webhook новая Issue №4 доставки не создала.",
    "Drift устранён средствами Terraform: ручное изменение dismiss_stale_reviews "
    "вне HCL дало план с кодом возврата 2, apply восстановил флажок, повторный "
    "план вернул No changes с кодом 0; очистка удалила три временных ресурса, "
    "репозиторий сохранён.",
])

r.bib.references()

r.save("ИД ПР №13.docx")
