from gost_report import Report, TitleConfig, MIREA_PROFILE
import gost_report

gost_report._TITLE_TOP_GAP = 4
gost_report._TITLE_MID_GAP = 2

r = Report(TitleConfig(
    work_type="Контрольная работа",
    work_number="№3",
    topic="Автоматический деплой. GitHub Actions + Ansible",
    discipline="Инструменты девопс",
    student_name="Валекжанин В.С.",
    student_group="ЭФБО-04-24",
    year="2026",
), profile=MIREA_PROFILE)

r.toc_static([
    (1, "Введение", 3),
    (1, "1 Допуск и self-hosted runner", 4),
    (1, "2 Задание 1. Настройка автоматического деплоя", 7),
    (1, "3 Задание 2. Изменение кода", 13),
    (1, "4 Задание 3. Откат", 16),
    (1, "5 Диагностика отказа деплоя", 20),
    (1, "6 Ссылки на репозиторий и запросы на слияние", 22),
    (1, "Заключение", 23),
    (1, "Список использованных источников", 24),
])

r.bib.add("metod", type="web", authors=[],
          title="Контрольная работа № 3. Автоматический деплой. GitHub Actions + Ansible // Курс Инструменты девопс",
          url="https://gitverse.ru/dgimatdinov/DevOps", accessed="02.12.2026")
r.bib.add("self-hosted", type="web", authors=[],
          title="About self-hosted runners // GitHub Docs",
          url="https://docs.github.com/en/actions/hosting-your-own-runners/managing-self-hosted-runners/about-self-hosted-runners", accessed="02.12.2026")
r.bib.add("adding-runner", type="web", authors=[],
          title="Adding self-hosted runners // GitHub Docs",
          url="https://docs.github.com/en/actions/hosting-your-own-runners/managing-self-hosted-runners/adding-self-hosted-runners", accessed="02.12.2026")
r.bib.add("secure-use", type="web", authors=[],
          title="Secure use reference // GitHub Docs",
          url="https://docs.github.com/en/actions/reference/security/secure-use", accessed="02.12.2026")
r.bib.add("workflow-syntax", type="web", authors=[],
          title="Workflow syntax for GitHub Actions // GitHub Docs",
          url="https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions", accessed="02.12.2026")
r.bib.add("ansible-vars", type="web", authors=[],
          title="Ansible. Variable precedence: где жить переменным",
          url="https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_variables.html", accessed="02.12.2026")
r.bib.add("git-revert", type="web", authors=[],
          title="git-revert // Git Documentation",
          url="https://git-scm.com/docs/git-revert", accessed="02.12.2026")
r.bib.add("checkout-action", type="web", authors=[],
          title="actions/checkout. Usage and inputs",
          url="https://github.com/actions/checkout", accessed="02.12.2026")

r.h1("Введение", center=True)
r.text("Цель контрольной работы: соединить конвейеры практических работ № 10 и № 11 в один "
       "автоматический путь. Пуш в main сам проверяет код, публикует образ в GHCR и разворачивает "
       "его на виртуальной машине через Ansible, а изменение версии и откат доходят до узла без "
       "ручных команд [1].")
r.text("Задачи работы:")
r.bullet([
    "зарегистрировать self-hosted runner с меткой devops-vm на управляющем узле и проверить условия допуска;",
    "добавить задание deploy в workflow и выполнить деплой по Pull Request с совпадением SHA образа и коммита;",
    "провести изменение версии через ветку и Pull Request и разобрать задачи плейбука со статусом changed;",
    "выполнить откат версии через git revert и конвейер, сравнить развёрнутые SHA;",
    "воспроизвести отказ одного звена цепочки деплоя и найти его по журналам Actions и Ansible.",
])
r.text("Главное правило работы: при выполнении заданий 1-3 на виртуальную машину не заходят для "
       "изменений и не запускают ansible-playbook вручную; все изменения проходят через Pull "
       "Request в репозитории приложения. Приложение хранится в репозитории "
       "github.com/vladcheck/devops-ci-app, конфигурации из работы № 11 переносятся в его каталог "
       "ansible. Управляющий узел, macOS, выполняет деплой через self-hosted runner и читает ключ "
       "~/.ssh/devops_vm из работы № 5, поэтому секреты в GitHub не создаются [3].")

r.h1("1 Допуск и self-hosted runner")
r.text("Условия допуска проверены до заданий; их выполнение сведено в таблицу 1.")
t1 = r.table([
    ["Условие", "Подтверждение"],
    ["Последний запуск на main зелёный: lint, test, image; правило protect-main требует эти проверки; пакет GHCR публичный",
     "Запуск 46909657729 со статусом success; страница пакета ghcr.io/vladcheck/devops-ci-app открыта без входа"],
    ["Виртуальная машина в состоянии после работы № 11: плейбук отрабатывает без паролей и с changed=0, приложение отвечает",
     "ansible-playbook site.yml вернул ok=24, changed=0, failed=0; curl на /health через Nginx вернул {\"status\": \"ok\"}"],
    ["Self-hosted runner зарегистрирован в devops-ci-app с меткой devops-vm и находится в состоянии Idle",
     "Runner JM79LT0766-MBP зарегистрирован командой config.sh с меткой devops-vm, API возвращает статус online"],
    ["Для публичного репозитория включено одобрение запусков от внешних участников",
     "В Settings → Actions → General выбрано обязательное одобрение для workflow из форков; все запуски заданий идут из веток владельца"],
], caption="Условия допуска и их подтверждение")
r.text(f"Каждое условие допуска проверено до первого деплоя, подтверждения приведены "
       f"{r.ref.in_table(t1)}.")
f1 = r.figure("kr3/1.png", "Допуск: повторный запуск site.yml даёт changed=0, Nginx отвечает")
r.text(f"Идемпотентность стенда показана {r.ref.on_figure(f1)}: повторный прогон плейбука не меняет "
       "узел, задача проверки жизнеспособности отвечает без ввода пароля, внешний запрос через "
       "Nginx возвращает статус ok.")
r.text("Runner ставится по официальной схеме: каталог ~/actions-runner-dir, архив "
       "actions-runner-osx-arm64, команда config.sh с адресом репозитория, токеном регистрации и "
       "меткой devops-vm, затем запуск ./run.sh в отдельном терминале [4]. Токен регистрации "
       "получен запросом gh api repos/vladcheck/devops-ci-app/actions/runners/registration-token; "
       "токен одноразовый и срок его жизни ограничен часом.")
l1 = r.listing('''cd ~/actions-runner-dir
./config.sh --url https://github.com/vladcheck/devops-ci-app \\
  --token "$TOKEN" --labels devops-vm --unattended
./run.sh''', "Регистрация и запуск runner на управляющем узле")
r.text(f"Команды runner приведены {r.ref.on_listing(l1)}. Управление процессом остаётся "
       "ручным: запуск в отдельном окне терминала, остановка Ctrl+C, повторный запуск той же "
       "командой ./run.sh; перерегистрация не требуется, каталог ~/actions-runner-dir хранит "
       "настройки и учётные данные runner. Для задания runner наследует переменные оболочки "
       "владельца, поэтому ansible-playbook, ключ ~/.ssh/devops_vm и known_hosts доступны без "
       "секретов в GitHub [3].")
f2 = r.figure("kr3/2.png", "Консоль runner: подключение и ожидание заданий")
r.text(f"Готовность runner показана {r.ref.on_figure(f2)}: строка Listening for Jobs означает, что "
       "процесс подключён к GitHub и ждёт задание с меткой devops-vm.")
r.text("Runner выполняет код workflow на управляющем узле от имени владельца и получает доступ к "
       "ключу виртуальной машины, поэтому риски ограничивают тремя мерами: задание deploy "
       "запускается только по пушу в main и никогда по pull_request, запуски из чужих форков "
       "требуют одобрения, ключи и пароли в репозиторий не попадают [5].")

r.h1("2 Задание 1. Настройка автоматического деплоя")
r.task("Задание 1. Перенос конфигураций, задание deploy, деплой по merge.")
r.text("Каталог ansible из репозитория devops-course-2026 перенесён в репозиторий приложения в "
       "ветке feature/cd. В состав вошли плейбуки site.yml и verify.yml, роли base, ssh, nginx, "
       "app, inventory и group_vars; проверка git ls-files подтверждает отсутствие ключей и "
       "паролей в каталоге.")
l2 = r.listing('''[vm]
devops-vm ansible_host=192.168.252.3 ansible_port=22 ansible_user=devops ansible_private_key_file=~/.ssh/devops_vm''',
       "Основной inventory ansible/inventory/prod.ini")
l3 = r.listing('''app_image: "ghcr.io/vladcheck/devops-ci-app"
app_tag: "84135cae1b4c60743ed9b788f06e87a4d10867c8"
app_container_name: "devops-ci-app"
app_host_port: 5000
app_internal_port: 5000''', "Переменные ansible/group_vars/all.yml")
r.text(f"Inventory приведён {r.ref.on_listing(l2)}, переменные {r.ref.on_listing(l3)}. Значение "
       "app_image совпадает с образом, который публикует workflow, а app_tag остаётся зафиксиро"
       "ванным значением из работы № 11: задание deploy не правит этот файл, тег текущего коммита "
       "передаётся параметром и имеет наивысший приоритет [6].")
l4 = r.listing('''  deploy:
    needs: image
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    runs-on: [self-hosted, devops-vm]
    permissions:
      contents: read
    concurrency:
      group: deploy-devops-vm
      cancel-in-progress: false
    env:
      VM_HOST: 192.168.252.3
    steps:
      - name: Checkout
        uses: actions/checkout@v7
        with:
          persist-credentials: false
      - name: Deploy with Ansible
        working-directory: ansible
        run: ansible-playbook site.yml --extra-vars "app_tag=${GITHUB_SHA}"
      - name: Check through Nginx
        run: curl --fail --silent --show-error "http://${VM_HOST}/health"''',
       "Задание deploy в .github/workflows/ci.yml")
r.text(f"Задание deploy приведено {r.ref.on_listing(l4)} полностью. Требования методических "
       "указаний выполнены следующим образом: запуск только после успешного image и только для "
       "пуша в main даёт связка needs с условием if; исполнение на self-hosted runner с меткой "
       "devops-vm задаёт список runs-on; тот же SHA, что опубликовал image, уходит в плейбук "
       "параметром app_tag со значением GITHUB_SHA; проверка curl с флагом --fail завершается "
       "ненулевым кодом и при недоступности сервиса, и при коде HTTP ошибки, чего обычный curl "
       "не делает на ответах 404 и 502; группа concurrency deploy-devops-vm с cancel-in-progress "
       "равным false ставит второй деплой в очередь и не прерывает начавшийся; право contents "
       "read ограничивает токен, а persist-credentials равное false отключает сохранение токена "
       "в локальном git [7, 8].")
f3 = r.figure("kr3/3.png", "Проверки Pull Request № 7: deploy получил статус skipped")
r.text(f"Проверки Pull Request № 7 показаны {r.ref.on_figure(f3)}: lint, test и image зелёные, "
       "задание deploy получило статус skipped, потому что условие if не выполняется для события "
       "pull_request. Это подтверждает, что деплой не запускается в Pull Request ни при каких "
       "правках ветки.")
r.text("После merge цепочка на main прошла за 2 минуты 36 секунд: lint 20 секунд, test 10 "
       "секунд, image 1 минуту 26 секунд, deploy 27 секунд.")
f4 = r.figure("kr3/4.png", "Граф запуска на main: задания lint, test, image, deploy")
r.text(f"Граф запуска показан {r.ref.on_figure(f4)}: последовательность lint, test, image, deploy "
       "зелёная, запуск № 17 создан пушем merge-коммита 86d879e в main.")
r.text("На странице запуска видна служебная пометка Checkout о блокировке файла .gitconfig во "
       "временном каталоге runner. Это известный артефакт actions/checkout на self-hosted runner: "
       "шаг копирует пользовательский git-конфигурационный файл в общий каталог _temp и при "
       "очистке встречает уже удалённый путь. Пометка не влияет на результат: все четыре задания "
       "завершились со статусом success, шаг Checkout отработал, задание deploy развернуло образ.")
f5 = r.figure("kr3/5.png", "Консоль runner в момент выполнения задания deploy")
r.text(f"Захват задания показан {r.ref.on_figure(f5)}: в терминале runner появилась строка "
       "Running job: deploy, задание выполняется на управляющем узле.")
f6 = r.figure("kr3/6.png", "Журнал шага Deploy with Ansible: PLAY RECAP с changed=2")
r.text(f"Журнал шага показан {r.ref.on_figure(f6)}: PLAY RECAP вернул ok=24, changed=2, "
       "unreachable=0, failed=0. Статус changed получили две задачи роли app: загрузка образа с "
       "новым тегом и пересоздание контейнера, остальные задачи ролей base, ssh, nginx прошли со "
       "статусом ok.")
f7 = r.figure("kr3/7.png", "Совпадение SHA: ls-remote main равен тегу образа контейнера")
r.text(f"Совпадение SHA показано {r.ref.on_figure(f7)}: git ls-remote origin main вернул "
       "86d879e2716a17fff3d16d9fbd51e6e6b6296766, docker inspect показывает образ "
       "ghcr.io/vladcheck/devops-ci-app с тегом того же коммита, внешний curl отвечает версией "
       "1.0.0. Требования таблицы 2 методических указаний сведены в таблицу 2.")
t2 = r.table([
    ["Требование таблицы 2", "Выполнение"],
    ["Запуск только после image и только для пуша в main", "needs: image и if по событию push и ссылке refs/heads/main"],
    ["Исполнение на self-hosted runner с меткой devops-vm", "runs-on: [self-hosted, devops-vm]"],
    ["Деплой того же SHA, что опубликовал image, без правки group_vars/all.yml", "ansible-playbook с --extra-vars app_tag=${GITHUB_SHA}; git log файла group_vars содержит один коммит переноса"],
    ["Проверка через Nginx с ненулевым кодом при отказе и HTTP ошибке", "curl --fail http://192.168.252.3/health в шаге Check through Nginx"],
    ["Два деплоя не пересекаются, начавшийся не прерывается", "concurrency group deploy-devops-vm, cancel-in-progress: false"],
    ["deploy получает только GITHUB_TOKEN с правом contents: read", "job permissions contents: read, persist-credentials: false"],
], caption="Требования к заданию deploy и их выполнение")
r.text(f"Все шесть требований, перечисленные {r.ref.in_table(t2)}, выполнены, деплой на main "
       f"зелёный.")

r.h1("3 Задание 2. Изменение кода")
r.task("Задание 2. Версия 1.1.0 через ветку и Pull Request.")
r.text("Ответ приложения до изменения зафиксирован: curl на корневой путь возвращал версию "
       "1.0.0. В ветке feature/version файлы app/app.py и tests/test_app.py получили версию "
       "1.1.0-valekzhanin, коммит c14af0e отправлен в Pull Request № 8.")
r.text("Проверки Pull Request № 8 повторили картину задания 1: lint, test и image зелёные, "
       "задание deploy со статусом skipped, виртуальная машина во время проверки Pull Request не "
       "трогалась. Слияние выполнено merge-коммитом 8ad1bc6 в 17:12 UTC. Событие push этого "
       "слияния не превратилось в запуск: в момент слияния GitHub Actions переживал аварию "
       "статусом major_outage, и событие было потеряно на стороне GitHub. Конвейер запущен "
       "повторно слиянием Pull Request № 10 с документацией деплоя в README; его merge-коммит "
       "18edd83 содержит тот же код приложения с версией 1.1.0-valekzhanin, и на этот push "
       "цепочка main, включая deploy, отработала штатно.")
f8 = r.figure("kr3/8.png", "Ответы curl до и после деплоя: версия сменилась на 1.1.0-valekzhanin")
r.text(f"Смена версии показана {r.ref.on_figure(f8)}: первый запрос отвечает версией 1.0.0, "
       "второй, после завершения задания deploy, версией 1.1.0-valekzhanin. Время от merge до "
       "завершения deploy составило 2 минуты 41 секунда: слияние в 19:19:01 UTC, задание deploy "
       "завершено в 19:21:42 UTC, из них сам деплой занял 39 секунд; итог разбора задач журнала "
       "приведён ниже.")
f9 = r.figure("kr3/9.png", "PLAY RECAP второго деплоя: changed у задач загрузки образа и контейнера")
r.text(f"Журнал второго деплоя показан {r.ref.on_figure(f9)}: статус changed снова получили "
       "только две задачи роли app, Pull reviewed application image и Run application container, "
       "итог ok=24, changed=2, failed=0. Остальные задачи вернули ok: состояние узла уже "
       "совпадает с описанным в ролях base, ssh и nginx, у Ansible нет причины менять ключи, "
       "конфигурацию SSH или Nginx повторно. Изменилось одно значение, тег образа, поэтому "
       "изменения касаются только задач, работающих с этим значением; идемпотентность ролей не "
       "нарушилась, и задача Wait for application health вернула ok без изменений.")
f10 = r.figure("kr3/10.png", "Pull Request № 8 слит, версия приложения изменена двумя файлами")
r.text(f"Слитый Pull Request показан {r.ref.on_figure(f10)}: ветка feature/version с коммитом "
       "c14af0e, слияние merge-коммитом 8ad1bc6, изменение затронуло два файла по одной строке "
       "в каждом.")

r.h1("4 Задание 3. Откат")
r.task("Задание 3. Возврат версии 1.0.0 через git revert.")
r.text("Смоделирована ситуация ошибочной версии: версия 1.1.0-valekzhanin оказалась в main, и "
       "её нужно вернуть к 1.0.0 без входа на виртуальную машину. Pull Request № 8 слит "
       "merge-коммитом, поэтому по таблице методических указаний применяется команда git revert "
       "с параметром -m 1 и SHA merge-коммита [9].")
l5 = r.listing('''git switch main && git pull
git switch -c revert/version
git revert -m 1 8ad1bc6b8270cec04020b784a2e984bb127a3f0e --no-edit
git push -u origin revert/version''', "Откат версии через git revert merge-коммита")
r.text(f"Команды отката приведены {r.ref.on_listing(l5)}. Автоматический revert вернул строку "
       "версии к 1.0.0 в обоих файлах; коммит отката получил номер 4735218 и уходит в Pull "
       "Request № 9. git reset и force push не используются: откат остаётся обычным коммитом с "
       "прозрачной историей [9].")
f11 = r.figure("kr3/11.png", "Pull Request № 9 с коммитом отката")
r.text(f"Pull Request отката показан {r.ref.on_figure(f11)}: единственный коммит Revert, "
       "изменения снова по одной строке в app/app.py и tests/test_app.py, проверка lint, test и "
       "image зелёная, deploy skipped.")
r.text("После merge Pull Request № 9 конвейер развернул прежнюю версию: curl вернул 1.0.0.")
f12 = r.figure("kr3/12.png", "Ответ curl после отката и сравнение SHA деплоев")
r.text(f"Результат отката показан {r.ref.on_figure(f12)}: приложение отвечает версией 1.0.0. "
       "Развёрнутые SHA заданий 1 и 3 сравниваются в таблице 3.")
t3 = r.table([
    ["Деплой", "SHA коммита", "Версия в ответе приложения", "Тег образа на узле"],
    ["Задание 1", "86d879e2716a17fff3d16d9fbd51e6e6b6296766", "1.0.0", "86d879e2716a17fff3d16d9fbd51e6e6b6296766"],
    ["Задание 2", "18edd8385ffa2702d20902d60ca898d91a1ecf59", "1.1.0-valekzhanin", "18edd8385ffa2702d20902d60ca898d91a1ecf59"],
    ["Задание 3", "31260a8a0b9527b1b2b451b566a09e08f2559084", "1.0.0", "31260a8a0b9527b1b2b451b566a09e08f2559084"],
], caption="Сравнение деплоев заданий 1, 2 и 3")
r.text(f"{r.ref.table(t3, cap=True)} сопоставляет три деплоя: SHA заданий 1 и 3 различаются, потому что "
       "откат выполнен новым коммитом, а не перемещением указателя; содержимое приложения при "
       "этом совпадает, версия в обоих случаях 1.0.0, различаются только теги образов, каждый "
       "деплой собрал и опубликовал образ своего коммита.")

r.h1("5 Диагностика отказа деплоя")
r.text("Как на защите, в стенд вносится неисправность, после чего задание deploy последнего "
       "запуска перезапускается кнопкой Re-run jobs. Ручное вмешательство имитирует отказ звена "
       "и выполняется вне заданий 1-3, которые прошли только через конвейер. Первая проба "
       "показала силу идемпотентности: остановленная служба Nginx была поднята самим плейбуком "
       "при перезапуске, задача управления службой вернула changed=1, и деплой остался зелёным, "
       "потому что плейбук привёл узел к желаемому состоянию до шага внешней проверки. Для "
       "учебного отказа выбрана неисправность, которую плейбук не исправляет: служба Docker "
       "остановлена и замаскирована на уровне systemd, поэтому ни демон, ни контейнер не "
       "поднимаются.")
f13 = r.figure("kr3/13.png", "Перезапуск deploy завершён неудачей: задача управления Docker упала")
r.text(f"Результат показан {r.ref.on_figure(f13)}: попытка № 4 задания deploy покраснела. "
       "Локализация отказа по журналам. PLAY RECAP содержит ok=5, failed=1: плейбук дошёл до "
       "узла, значит GitHub, runner и SSH работают, пять начальных задач роли base прошли. "
       "Упала задача управления службой Docker с сообщением Unable to start service docker, "
       "unit docker.service is masked; приложение и Nginx до задач роли app дело не дошло, шаг "
       "Check through Nginx не выполнялся. Отказ находится в звене Docker, между Ansible и "
       "приложением.")
r.text("Устранение выполнено на защите разрешённым способом: с юнитов docker.service и "
       "docker.socket снята маска, служба запущена, контейнер поднялся политикой перезапуска "
       "unless-stopped, запрос /health через Nginx снова вернул статус ok. Задание deploy "
       "перезапущено Re-run jobs.")
f14 = r.figure("kr3/14.png", "Повторный запуск deploy зелёный, PLAY RECAP без изменений")
r.text(f"Восстановление показано {r.ref.on_figure(f14)}: попытка № 5 завершилась success, "
       "PLAY RECAP вернул ok=24, changed=0, failed=0, проверка через Nginx прошла. Вывод "
       "диагностики: красный шаг не всегда означает ошибку конвейера; журнал показывает, что "
       "цепочка доставки сработала, а отказ живёт на управляемом узле, и место отказа видно по "
       "имени упавшей задачи роли.")

r.h1("6 Ссылки на репозиторий и запросы на слияние")
r.text("Материалы работы размещены в публичном репозитории приложения и трёх запросах на "
       "слияние; четвёртый запрос с документацией доставил повторный запуск цепочки после "
       "сбоя GitHub Actions.")
r.link("https://github.com/vladcheck/devops-ci-app", "Репозиторий devops-ci-app")
r.link("https://github.com/vladcheck/devops-ci-app/pull/7",
       "Запрос на слияние № 7: каталог ansible и задание deploy")
r.link("https://github.com/vladcheck/devops-ci-app/pull/8",
       "Запрос на слияние № 8: версия 1.1.0-valekzhanin")
r.link("https://github.com/vladcheck/devops-ci-app/pull/9",
       "Запрос на слияние № 9: откат версии к 1.0.0")
r.link("https://github.com/vladcheck/devops-ci-app/pull/10",
       "Запрос на слияние № 10: документация деплоя, повторный запуск цепочки")

r.h1("Заключение", center=True)
r.numbered([
    "Конвейер lint, test, image, deploy выполняется автоматически на пуш в main, задание deploy работает на self-hosted runner с меткой devops-vm.",
    "SHA коммита попадает в тег образа через параметр app_tag, файл group_vars остаётся неизменным, проверка через Nginx падает вместе с сервисом благодаря curl --fail.",
    "Изменение версии и откат доходят до узла только через Pull Request и конвейер, ручной вход на виртуальную машину для изменений не выполнялся.",
    "Отказ звена Docker найден по журналу Actions и Ansible: плейбук упал на задаче управления службой с сообщением о замаскированном юните, восстановление и повторный запуск вернули конвейер в зелёное состояние.",
])

r.bib.references()

r.save("ИД КР №3.docx")
