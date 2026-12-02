from gost_report import Report, TitleConfig, MIREA_PROFILE
import gost_report

gost_report._TITLE_TOP_GAP = 4
gost_report._TITLE_MID_GAP = 2

r = Report(TitleConfig(
    work_type="Практическое занятие",
    work_number="№10",
    topic="Непрерывная интеграция и публикация образа. GitHub Actions, pytest, Docker, GHCR",
    discipline="Инструменты девопс",
    student_name="Валекжанин В.С.",
    student_group="ЭФБО-04-24",
    year="2026",
), profile=MIREA_PROFILE)

r.toc_static([
    (1, "Введение", 3),
    (1, "1 Схема конвейера и структура репозитория", 4),
    (1, "2 Конвейер публикации и инцидент с правами реестра", 7),
    (1, "3 Инцидент с модульным тестом", 15),
    (1, "4 Инцидент запуска контейнера", 19),
    (1, "5 Самостоятельная проверка образа на VM", 22),
    (1, "6 Сопоставление инцидентов и условия сдачи", 27),
    (1, "7 Ответы на контрольные вопросы", 30),
    (1, "Заключение", 33),
    (1, "Список использованных источников", 34),
])

r.bib.add("metod", type="web",
          authors=["Гиматдинов Д.М."],
          title="DEV_10. Непрерывная интеграция и публикация образа. GitHub Actions, pytest, Docker, GHCR: методические указания к практическим занятиям",
          url="https://gitverse.ru/dgimatdinov/DevOps_2026/content/master/DEV_10.md",
          accessed="02.12.2026")
r.bib.add("publish", type="web",
          authors=["GitHub"],
          title="Publishing Docker images",
          url="https://docs.github.com/en/actions/use-cases-and-examples/publishing-packages/publishing-docker-images",
          accessed="02.12.2026")
r.bib.add("actions-package", type="web",
          authors=["GitHub"],
          title="Publishing and installing a package with GitHub Actions",
          url="https://docs.github.com/en/packages/managing-github-packages-using-github-actions-workflows/publishing-and-installing-a-package-with-github-actions",
          accessed="02.12.2026")
r.bib.add("registry", type="web",
          authors=["GitHub"],
          title="Working with the Container registry",
          url="https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry",
          accessed="02.12.2026")
r.bib.add("permissions", type="web",
          authors=["GitHub"],
          title="About permissions for GitHub Packages",
          url="https://docs.github.com/en/packages/learn-github-packages/about-permissions-for-github-packages",
          accessed="02.12.2026")
r.bib.add("syntax", type="web",
          authors=["GitHub"],
          title="Workflow syntax for GitHub Actions",
          url="https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions",
          accessed="02.12.2026")
r.bib.add("pytest", type="web",
          authors=["pytest"],
          title="How to write and report assertions",
          url="https://docs.pytest.org/en/stable/how-to/assert.html",
          accessed="02.12.2026")
r.bib.add("flask", type="web",
          authors=["Pallets Projects"],
          title="Testing Flask Applications",
          url="https://flask.palletsprojects.com/en/stable/testing/",
          accessed="02.12.2026")
r.bib.add("dockerfile", type="web",
          authors=["Docker"],
          title="Dockerfile reference",
          url="https://docs.docker.com/reference/dockerfile/",
          accessed="02.12.2026")
r.bib.add("gunicorn", type="web",
          authors=["Gunicorn"],
          title="Running Gunicorn",
          url="https://docs.gunicorn.org/en/stable/run.html",
          accessed="02.12.2026")
r.bib.add("pylint", type="web",
          authors=["Pylint"],
          title="User Guide",
          url="https://pylint.readthedocs.io/en/latest/user_guide/index.html",
          accessed="02.12.2026")
r.bib.add("checks", type="web",
          authors=["GitHub"],
          title="Troubleshooting required status checks",
          url="https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks",
          accessed="02.12.2026")

r.h1("Введение", center=True)
r.text("Цель работы: построить последовательный CI-конвейер, который останавливается "
       "при дефекте и публикует Docker-образ в GitHub Container Registry только после "
       "успешных проверок.")
r.text("Задачи работы по методическим указаниям [1]:")
r.bullet([
    "реализовать цепочку «статический анализ, модульные тесты, сборка образа, "
    "smoke-test, публикация» с зависимостями заданий через needs;",
    "на событии Pull Request выполнять проверки без публикации, публиковать только "
    "из push в main;",
    "публиковать образ с двумя тегами: полный SHA коммита и latest;",
    "выпустить образ для двух платформ amd64 и arm64, чтобы образ загружался на "
    "учебную VM с архитектурой arm64;",
    "исследовать три класса отказов: нарушение функционального требования, ошибка "
    "запуска контейнера и отказ авторизации в реестре;",
    "проверить опубликованный образ вне CI на VM из практической работы № 7.",
])
r.text("Работа выполняется в новом публичном репозитории "
       "github.com/vladcheck/devops-ci-app. Проверки, сборка и запуск контейнера "
       "идут на GitHub-hosted runner, локальные Python и Docker не используются. "
       "Конвейер опирается на GitHub Actions из практической работы № 9 и модель "
       "Docker-образа из работы № 7; опубликованный образ применяется дальше "
       "в работе № 11 и КР № 3.")

r.h1("1 Схема конвейера и структура репозитория")
r.task("Задание 1. Шаблон приложения и тесты.")
r.text("Конвейер это цепочка доказательств: каждый этап отвечает на отдельный вопрос "
       "и не доказывает свойства следующего этапа. Состав этапов приведён "
       "в таблице 1.")
t1 = r.table([
    ["Этап", "Проверяемое свойство", "Чего этап не доказывает"],
    ["Pylint", "Код соответствует правилам статического анализа", "Корректность поведения"],
    ["pytest", "Сценарии HTTP-интерфейса возвращают ожидаемый результат", "Работоспособность собранного образа"],
    ["docker build", "Инструкции Dockerfile выполнились, образ создан", "Успешный запуск процесса в контейнере"],
    ["smoke-test", "Контейнер запускается и отвечает на /health", "Отсутствие прикладных дефектов"],
    ["docker push", "Образ передан в реестр", "Работоспособность будущего деплоя"],
], caption="Этапы конвейера и проверяемые свойства")
r.text(f"Схема конвейера линейна: lint, затем test, затем image. {r.ref.in_table(t1)} "
       "перечисляет проверяемые свойства этапов, из которых видно, почему вывод "
       "«тесты прошли, значит образ работает» некорректен: тесты вызывают фабрику "
       "приложения напрямую, а Gunicorn в контейнере использует отдельно заданную "
       "точку входа. Задания связаны ключом needs в порядке lint, test, image, "
       "поэтому отказ lint не запускает test, а отказ test не запускает сборку "
       "образа. Пропущенное из-за отказа задание получает статус skipped, который "
       "GitHub засчитывает обязательной проверке как успешный, поэтому обязательными "
       "назначаются все три задания [6, 12].")
f1 = r.figure("pr10/1.png", "Структура репозитория и первые коммиты")
r.text(f"Структура репозитория после начального коммита показана {r.ref.on_figure(f1)}: "
       "пакет app с приложением и requirements.txt, каталог tests с двумя тестами, "
       "Dockerfile, файлы .gitignore и .dockerignore, файл requirements-dev.txt "
       "с версиями pylint и pytest для CI.")
l1 = r.listing('''"""HTTP-приложение для проверки CI-конвейера."""
from flask import Flask, jsonify


def create_app():
    """Создаёт и настраивает экземпляр приложения."""
    application = Flask(__name__)

    @application.get("/health")
    def health():
        """Возвращает результат простой проверки жизнеспособности."""
        return jsonify(status="ok")

    @application.get("/")
    def index():
        """Возвращает сведения о службе."""
        return jsonify(
            service="devops-ci-app",
            version="1.0.0",
            status="running",
        )

    return application


app = create_app()''', "Приложение app/app.py")
r.text(f"Код приложения приведён {r.ref.on_listing(l1)}. Фабрика create_app "
       "возвращает экземпляр Flask с двумя маршрутами: /health отдаёт JSON со "
       "статусом ok, корневой маршрут отдаёт имя службы и версию. Переменная app "
       "на уровне модуля служит точкой входа Gunicorn. Тесты используют тестовый "
       "клиент Flask, который вызывает приложение без сетевого сервера [8]; "
       "первый тест проверяет код и тело ответа /health, второй проверяет "
       "сведения о службе [7].")
l2 = r.listing('''FROM python:3.12-slim

LABEL org.opencontainers.image.source="https://github.com/vladcheck/devops-ci-app"
LABEL org.opencontainers.image.description="DevOps CI sample application"

RUN useradd --system --no-create-home app

WORKDIR /app
COPY app/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ ./app/

USER app
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--access-logfile", "-", "app.app:app"]''', "Dockerfile приложения")
r.text(f"Dockerfile приведён {r.ref.on_listing(l2)}. Точка входа app.app:app "
       "читается как: пакет app, модуль app.py, переменная app. Сокращение до "
       "app:app передало бы Gunicorn сам пакет, а не вызываемое приложение из "
       "app/app.py; эта ошибка намеренно воспроизводится в разделе 4. Инструкция "
       "USER app переводит процесс на непривилегированного пользователя после "
       "установки зависимостей от root [9]. OCI-метка source связывает "
       "GHCR-пакет с репозиторием [3]. Файл requirements-dev.txt не копируется "
       "в образ: .dockerignore исключает его, pylint и pytest нужны только "
       "заданиям lint и test, производственный образ несёт flask и gunicorn "
       "из app/requirements.txt [10].")

r.h1("2 Конвейер публикации и инцидент с правами реестра")
r.task("Задание 2. Конвейер и инцидент с GHCR.")
l3 = r.listing('''name: CI — verify and publish image
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
  workflow_dispatch:

permissions:
  contents: read

env:
  IMAGE_NAME: ghcr.io/${{ github.repository }}

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - name: Pylint
        run: python -m pylint app --score=no

  test:
    needs: lint
    steps:
      - name: Unit tests
        run: python -m pytest -q

  image:
    needs: test
    # ИНЦИДЕНТ 1: для push в GHCR права пока недостаточно.
    permissions:
      contents: read''', "Первая версия ci.yml, задание image без packages: write")
r.text(f"Первая версия workflow приведена {r.ref.on_listing(l3)} в сокращении: "
       "полные шаги установки зависимостей опущены. Верхний блок permissions "
       "выдаёт только contents: read; задание image наследует этот уровень. "
       "Условие if: github.event_name == 'push' && github.ref == 'refs/heads/main' "
       "стоит на шагах входа в реестр и публикации, поэтому Pull Request собирает "
       "образ и проверяет его, но не меняет публикуемые теги [2, 6]. Событие "
       "pull_request_target не используется: сочетание повышенных прав и "
       "непроверенного кода из fork создаёт риск [1].")
r.text("Коммит с workflow отправлен в main, запуск получил идентификатор "
       "46900992424.")
f2 = r.figure("pr10/2.png", "Запуск 46900992424: lint и test успешны, image отказал")
r.text(f"{r.ref.on_figure(f2, cap=True)} виден граф запуска: lint и test зелёные, "
       "image красная. Последним успешным этапом был smoke-test: контейнер "
       "собрался, ответил на /health значением ok, разбор JSON прошёл, "
       "docker exec smoke id показал пользователя app. Вход в реестр также "
       "завершился успешно, отказал следующий шаг публикации.")
f3 = r.figure("pr10/3.png", "Журнал Push image: отказ создания пакета в GHCR")
r.text(f"Журнал шага Push image {r.ref.on_figure(f3)} содержит строку: "
       "«ERROR: failed to push ghcr.io/vladcheck/devops-ci-app:aecfdd5d…: "
       "denied: installation not allowed to Create organization package», "
       "процесс завершился с кодом 1.")
r.text("Разбор инцидента 1:")
r.numbered([
    "Симптом: lint, test, сборка и smoke-test успешны, docker push отклонён "
    "реестром.",
    "Последний зелёный этап: smoke-test контейнера.",
    "Журнал: denied: installation not allowed to Create organization package.",
    "Причина: у GITHUB_TOKEN задания image нет права packages: write; успешный "
    "вход в реестр подтверждает личность токена, но не право записи пакета [4, 5].",
    "Исправление: заданию image добавлен собственный блок permissions с "
    "packages: write, правка внесена через Pull Request № 1.",
    "Подтверждение восстановления: запуск по push в main 46902763238 прошёл "
    "полностью, оба шага публикации выполнились.",
])
l4 = r.listing('''  image:
    needs: test
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write''', "Исправление прав задания image")
r.text(f"Исправление показано {r.ref.on_listing(l4)}: добавлена ровно одна строка "
       "packages: write, остальной workflow не менялся. Re-run отказавшего запуска "
       "не применялся: повтор использует прежний коммит workflow, исправление "
       "требует нового запуска [1].")
f4 = r.figure("pr10/4.png", "Pull Request № 1: проверки зелёные, слияние выполнено")
r.text(f"Pull Request № 1 после проверки слит {r.ref.on_figure(f4)}; запуск на "
       "PR выполнил сборку и smoke-test, шаги входа и публикации были пропущены "
       "условием события.")
f5 = r.figure("pr10/5.png", "Запуск 46902763238: smoke-test вернул ok, пользователь app")
r.text(f"Первый публикационный запуск показан {r.ref.on_figure(f5)}: вывод "
       "smoke-test содержит json со значением ok, а docker exec smoke id "
       "показывает пользователя app с uid 999, контейнер работает не от root.")
f6 = r.figure("pr10/6.png", "Версии пакета GHCR: теги latest и полного SHA")
r.text(f"Пакет devops-ci-app опубликован с двумя тегами одного образа, "
       f"{r.ref.on_figure(f6)} показывает страницу версий: тег latest и тег, "
       "равный полному SHA коммита слияния. Полный SHA даёт воспроизводимый "
       "деплой: разворачивается именно проверенная версия; latest удобен для "
       "ручной проверки, но не сообщает, какая версия разворачивалась ранее [1, 3].")
f7 = r.figure("pr10/7.png", "Страница пакета: видимость Public, команда docker pull")
r.text(f"Видимость пакета Public {r.ref.on_figure(f7)}; анонимная загрузка нужна "
       "учебной VM без аутентификации. Первый созданный пакет GHCR по умолчанию "
       "приватный, для учебных работ видимость меняют на public [3].")
f8 = r.figure("pr10/8.png", "Правило protect-main с обязательными проверками")
r.text(f"После зелёного запуска создано правило ветки protect-main "
       f"{r.ref.on_figure(f8)}: цель default branch main, включено требование "
       "успешных обязательных проверок, обязательными назначены lint, test, "
       "image. Правило хранится с пустым списком исключений. Одной проверки "
       "image недостаточно: при отказе lint или test задание image получает "
       "skipped, пропущенная обязательная проверка засчитывается как успешная, "
       "и слияние остаётся разрешённым; слияние блокирует только красная "
       "обязательная проверка [12].")
f9 = r.figure("pr10/9.png", "Обязательные проверки и отклонение прямого push правилом")
r.text(f"{r.ref.on_figure(f9, cap=True)} виден список трёх обязательных проверок "
       "и результат попытки прямого push в main: получен отказ GH013: Repository "
       "rule violations found, правило требует успешных проверок для нового "
       "коммита. Все дальнейшие изменения вносятся через ветку и Pull Request.")

r.h1("3 Инцидент с модульным тестом")
r.task("Задание 3. Инцидент с модульным тестом.")
r.text("В ветке fix/health-response значение статуса в /health заменено с ok на "
       "unhealthy и отправлен Pull Request № 2.")
f10 = r.figure("pr10/10.png", "Запуск 46905171517: lint зелёный, test красный, image skipped")
r.text(f"Результат показан {r.ref.on_figure(f10)}: lint зелёный, потому что "
       "замена строкового литерала не нарушает ни синтаксиса, ни включённых "
       "правил статики [11]; test красный; image отмечена skipped и сборку не "
       "начинала из-за needs: test. Обычное слияние заблокировано обязательной "
       "проверкой test.")
f11 = r.figure("pr10/11.png", "Журнал pytest: ожидаемый и фактический JSON")
r.text(f"Журнал Unit tests {r.ref.on_figure(f11)} содержит различие ожидаемого и "
       "фактического значений: assert {'status': 'unhealthy'} == {'status': 'ok'} "
       "и строку FAILED tests/test_app.py::test_health, один тест не прошёл, "
       "второй прошёл [7].")
f12 = r.figure("pr10/12.png", "Слияние PR № 2 заблокировано обязательной проверкой test")
r.text(f"{r.ref.on_figure(f12, cap=True)} видна блокировка слияния: блок "
       "«Required checks failing», кнопка слияния неактивна. Если бы "
       "обязательной оставалась только проверка image, слияние было бы "
       "разрешено: image получила skipped, который засчитывается как успех, "
       "и ни одна обязательная проверка не оказалась бы красной [12].")
r.text("Значение ok возвращено коммитом «fix: restore healthy status contract» "
       "в ту же ветку, цепочка стала зелёной.")
f13 = r.figure("pr10/13.png", "PR № 2 после исправления: шаги публикации пропущены")
r.text(f"{r.ref.on_figure(f13, cap=True)} виден зелёный запуск PR № 2 после "
       "исправления: задание image выполнило сборку и smoke-test, а шаги "
       "Log in to GHCR и Push image отмечены пропущенными, потому что событие "
       "pull_request. Новый тег SHA коммита PR в реестре не появился; после "
       "слияния запуск по push в main опубликовал новый SHA и обновил latest.")
r.text("Различие событий: push в main публикует, Pull Request только "
       "доказывает собираемость; это условие if на шагах входа и публикации, "
       "оно привязано к имени события и ссылке на ветку [2, 6].")

r.h1("4 Инцидент запуска контейнера")
r.task("Задание 4. Инцидент запуска контейнера.")
r.text("В ветке fix/gunicorn-entrypoint последняя строка Dockerfile заменена: "
       "вместо app.app:app указано app:app, отправлен Pull Request № 3.")
f14 = r.figure("pr10/14.png", "Запуск 46906187817: lint и test зелёные, image красная")
r.text(f"Результат показан {r.ref.on_figure(f14)}: Pylint и оба теста зелёные, "
       "docker build зелёный, потому что инструкция CMD не запускает процесс "
       "во время сборки [9]; отказал smoke-test. Первым отказавшим этапом "
       "оказался smoke-test, все предыдущие обязаны были остаться зелёными: "
       "тесты импортируют фабрику create_app из пакета app напрямую и точку "
       "входа Gunicorn не проверяют вовсе [1].")
f15 = r.figure("pr10/15.png", "Журнал smoke-test: отказ загрузки приложения Gunicorn")
r.text(f"Журнал шага Smoke-test container {r.ref.on_figure(f15)}: пятнадцать "
       "попыток curl не получили ответа, затем сработал обработчик cleanup, "
       "который печатает docker logs smoke даже при отказе. Журнал Gunicorn "
       "содержит строку «Application object must be callable.», reason: "
       "«App failed to load». Сокращённая точка входа app:app передала Gunicorn "
       "сам пакет app, а не вызываемое WSGI-приложение; приложением служит "
       "переменная app из модуля app/app.py, на которую указывает полная запись "
       "app.app:app [10].")
r.text("Точка входа восстановлена коммитом «fix: use full gunicorn application "
       "entrypoint», отправлен новый запуск PR.")
f16 = r.figure("pr10/16.png", "PR № 3 после исправления: smoke-test зелёный")
r.text(f"Повторный запуск показан {r.ref.on_figure(f16)}: smoke-test получил "
       "json со значением ok, docker exec smoke id подтвердил пользователя app, "
       "PR № 3 слит, запуск в main опубликовал новый SHA.")
r.text("Сопоставление трёх инцидентов приведено в разделе 6.")

r.h1("5 Самостоятельная проверка образа на VM")
r.task("Задание для самостоятельной работы. Загрузка и проверка образа вне CI.")
f18 = r.figure("pr10/18.png", "Загрузка образа на VM по latest и по полному SHA")
r.text(f"На VM из практической работы № 7 образ загружен анонимно по обоим "
       f"тегам, {r.ref.on_figure(f18)}: docker pull ghcr.io/vladcheck/devops-ci-app:latest "
       "и docker pull с тегом полного SHA 84135cae1b4c60743ed9b788f06e87a4d10867c8. "
       "Обе загрузки сообщили одинаковый Digest sha256:6c6f52aafb109cb3b5612988…, "
       "аутентификация не потребовалась, что подтверждает публичную видимость "
       "пакета. Анонимная загрузка возможна только для публичного пакета [3].")
f19 = r.figure("pr10/19.png", "Запуск контейнеров на VM: /health и пользователь app")
r.text(f"Контейнер ci-app запущен из тега latest на порт 5001, контейнер "
       f"ci-app-sha из тега SHA на порт 5002, {r.ref.on_figure(f19)}: оба запроса "
       "curl к /health вернули JSON со значением ok, docker exec ci-app id "
       "показал пользователя app с uid 999, журнал контейнера содержит строки "
       "запуска Gunicorn 26.2.0 и запись о запросе GET /health с кодом 200. "
       "После проверки контейнеры удалены, образ и пакет сохранены для "
       "практической работы № 11.")
f20 = r.figure("pr10/20.png", "Сравнение digest и image id двух тегов на VM")
r.text(f"{r.ref.on_figure(f20, cap=True)} выполнено сравнение: docker image inspect "
       "вернул одинаковый RepoDigest sha256:6c6f52aa… для обоих тегов, "
       "docker images показывает одинаковый image id 6c6f52aab10. Запуск по SHA "
       "воспроизводимее запуска по latest: тег latest перемещается при каждой "
       "публикации, а SHA-тег указывает на один и тот же набор слоёв; digest "
       "даёт ещё более точную ссылку, чем тег, поскольку даже тег теоретически "
       "может быть перезаписан. При будущем Ansible-деплое в docs/server-setup.md "
       "записывают адрес образа, выбранный SHA-тег, порт и адрес health endpoint.")
r.task("Факультативное задание. Логирование digest публикации.")
f17 = r.figure("pr10/17.png", "Журнал Push image: digest обоих тегов совпадают")
r.text(f"Шаг публикации дополнен сравнением digest двух тегов; {r.ref.on_figure(f17)} "
       "показывает журнал финального запуска 46909657729: digest тега SHA и digest "
       "тега latest равны sha256:6c6f52aa…. Одинаковый digest подтверждает "
       "идентичность содержимого: оба тега указывают на один манифест, повторной "
       "сборки для второго тега не было. Digest отличается от локального image id: "
       "digest вычислен реестром по манифесту и верен для загруженного содержимого, "
       "image id локальный идентификатор конфигурации образа.")
r.text("Выведение digest в журнал потребовало двух доработок, обе внесены через "
       "Pull Request по правилу protect-main. Запуск 46907496075 отказал: buildx "
       "не печатает строку digest формата docker push, grep по пустому журналу "
       "вернул код 1. Запуск 46908526791 отказал по той же причине: строка digest "
       "у buildx идёт в поток stderr, который tee не сохранял. Итоговый шаг читает "
       "digest командой docker buildx imagetools inspect для каждого тега и "
       "сравнивает значения; оба значения совпали, проверка вернула успех.")
r.text("Факультативное задание с публикацией по версионному тегу v* не "
       "выполнялось: на него ушёл бы отдельный цикл ветка, проверка, слияние, "
       "и в работе оно не требовалось.")

r.h1("6 Сопоставление инцидентов и условия сдачи")
r.text("Три инцидента работы различаются этапом первого отказа и тем, какие "
       "проверки дефект принципиально не могут обнаружить. Сопоставление "
       "приведено в таблице 2.")
t2 = r.table([
    ["Инцидент", "Последний зелёный этап", "Первый отказавший этап", "Почему предыдущие проверки не помогли"],
    ["Нет packages: write", "Smoke-test", "docker push", "Проверки приложения не проверяют права реестра"],
    ["status=unhealthy", "Pylint", "pytest", "Статический анализ не знает прикладной контракт"],
    ["Точка входа app:app", "pytest и docker build", "Smoke-test", "Тесты не запускают команду контейнера"],
], caption="Сопоставление трёх инцидентов")
r.text(f"{r.ref.in_table(t2)} показывает закономерность: каждый следующий этап "
       "проверяет новый слой системы, и дефект обнаруживается там, где этот слой "
       "впервые выполняется. К факультативным отказам digest-шага относится "
       "четвёртый случай: grep по журналу, который сборщик не заполняет; дефект "
       "обнаружил сам шаг публикации, исправление читает digest через "
       "imagetools inspect.")
r.text("Таблица 3 сверяет каждое условие сдачи из методических указаний "
       "с коммитом, запуском или рисунком из журналов.")
t3 = r.table([
    ["Номер", "Условие", "Подтверждение"],
    ["1", "Workflow содержит последовательность lint, test, image",
     "needs-цепочка в ci.yml, графы запусков на рисунках 2 и 10"],
    ["2", "Pylint и два pytest-теста успешны",
     "Журналы зелёных запусков 46901622528, 46902763238"],
    ["3", "Образ собран, smoke-test возвращает status=ok",
     "Шаги Build image и Smoke-test container, рисунок 5"],
    ["4", "Контейнер работает не от root",
     "uid=999(app) в выводе docker exec smoke id, рисунки 5 и 19"],
    ["5", "Воспроизведён отказ GHCR и добавлено только необходимое право",
     "Запуск 46900992424, denied в журнале; строка packages: write, рисунок 3"],
    ["6", "GHCR содержит теги полного SHA и latest",
     "Страница версий пакета, рисунок 6"],
    ["7", "Проверки lint, test, image обязательны для main",
     "Правило protect-main, рисунки 8 и 9"],
    ["8", "Failed test останавливает сборку и блокирует PR",
     "Запуск 46905171517: image skipped, слияние заблокировано, рисунок 12"],
    ["9", "PR выполняет build и smoke-test, но не публикует",
     "Шаги Log in to GHCR и Push image skipped, рисунок 13"],
    ["10", "Неверная точка входа обнаружена smoke-test и исправлена",
     "Запуск 46906187817, журнал Gunicorn, зелёный запуск на рисунках 15 и 16"],
    ["11", "Образ загружен по SHA и проверен вне CI",
     "Команды VM, health-ответ со значением ok, рисунки 18 и 19"],
    ["12", "В репозитории и журналах нет токенов и паролей",
     "Токен передаётся через env шага, секреты в репозитории отсутствуют"],
], caption="Условия сдачи и их подтверждение")
r.text(f"Все двенадцать условий из {r.ref.in_table(t3)} выполнены. Итоговое "
       "состояние: ветка main на коммите 84135cae1b4c60743ed9b788f06e87a4d10867c8, "
       "шесть слитых Pull Request, финальный запуск публикации 46909657729, "
       "образ ghcr.io/vladcheck/devops-ci-app с тегами полного SHA и latest, "
       "digest sha256:6c6f52aafb109cb3b5612988f447ef6de80a49689bc26e7c92282d00c69339da.")

r.h1("7 Ответы на контрольные вопросы")
r.numbered([
    "Ключ needs образует цепочку lint, test, image. Параллельный запуск не "
    "допускается по смыслу: последующий этап должен стартовать только после "
    "успеха предыдущего, иначе публикация уйдёт в реестр при упавших тестах, "
    "а время на бессмысленные этапы будет потрачено.",
    "Pylint проверяет синтаксис и правила статики, строковый литерал unhealthy "
    "корректен с точки зрения языка; pytest сравнивает фактический JSON с "
    "контрактом {'status': 'ok'} и фиксирует различие.",
    "Этап docker build выполняет инструкции Dockerfile и создаёт образ, но не "
    "запускает команду CMD. Ошибка в точке входа, отсутствующем модуле или "
    "правах процесса проявляется только при запуске контейнера.",
    "Точка входа app.app:app означает пакет app, модуль app.py, переменную app. "
    "Запись app:app указывает на сам пакет, а не на вызываемое WSGI-приложение, "
    "поэтому Gunicorn завершается с сообщением Application "
    "object must be callable.",
    "Smoke-test запускает реальный процесс Gunicorn в контейнере и опрашивает "
    "HTTP-порт; тестовый клиент Flask вызывает приложение в процессе теста без "
    "сети и не проверяет ни точку входа, ни публикацию порта, ни пользователя "
    "процесса.",
    "Аутентификация подтверждает личность токена, авторизация определяет "
    "разрешённые операции. Вход в реестр проходит с правом только чтения, "
    "поэтому login успешен, а push отклоняется без packages: write.",
    "Заданию image нужны contents: read и packages: write. Задания lint и test "
    "работают только с кодом и не обращаются к реестру, лишние права им не "
    "выдаются: минимизация permissions сужает последствия компрометации "
    "запуска.",
    "Условие if на шагах входа, тегирования и публикации проверяет событие и "
    "ветку; для PR шаги пропускаются, но сборка, smoke-test и разбор JSON "
    "health-ответа всё равно выполняются, PR доказывает собираемость образа.",
    "Полный SHA неизменяем и указывает на конкретный коммит, latest перемещается "
    "при каждой публикации, поэтому развёрнутая ранее версия остаётся "
    "неизвестной. Digest точнее тега: он идентифицирует содержимое манифеста "
    "непосредственно и защищён от перезаписи тега.",
    "Оба тега назначаются одной сборке одним манифестом: docker tag и buildx "
    "создают вторую ссылку на те же слои без новых слоёв и новой сборки, "
    "поэтому digest у тегов совпадает.",
    "Имя образа GHCR допускает только строчные буквы; значение github.repository "
    "приводится к нижнему регистру, чтобы владелец с заглавными буквами в логине "
    "не получил отказ реестра на тегировании.",
    "Re-run failed jobs повторяет запуск с тем же коммитом workflow, из которого "
    "он был создан. Исправленный permissions живёт в новом коммите, поэтому "
    "требуется новый запуск по новому push, а не повтор старого.",
    "Пропущенная обязательная проверка засчитывается как успешная: при отказе "
    "lint или test итоговая image получает skipped, и формально ветка защищена. "
    "На практике применяют два способа: назначить обязательными все проверки, "
    "как в этой работе, либо добавить итоговое задание с if: "
    "${{ !cancelled() }}, которое явно проверяет needs.<job>.result, и сделать "
    "обязательным только его.",
    "Файл requirements-dev.txt исключён .dockerignore и не попадает в COPY: "
    "pylint и pytest нужны заданиям проверки, производственный образ несёт "
    "только flask и gunicorn, это уменьшает размер образа и поверхность атаки.",
    "Событие pull_request_target выполняет workflow из базовой ветки с повышенными "
    "правами над кодом из fork. Непроверенный Dockerfile с правом packages: "
    "write позволил бы автору fork опубликовать образ от имени репозитория или "
    "извлечь секреты окружения.",
    "Развёртывание по SHA берёт из реестра именно проверенный CI образ: VM "
    "не собирает приложение заново, результат совпадает с проверенным на всех "
    "этапах артефактом, время деплоя сокращается, а воспроизводимость "
    "обеспечивается неизменностью SHA-тега.",
])

r.h1("Заключение", center=True)
r.numbered([
    "Собран публичный репозиторий devops-ci-app с Flask-приложением, двумя "
    "pytest-тестами, Dockerfile с непривилегированным пользователем app и "
    "конвейером lint, test, image на GitHub Actions.",
    "Воспроизведены три плановых инцидента: отказ push в GHCR без packages: "
    "write, отказ pytest при подмене статуса, отказ smoke-test при сокращённой "
    "точке входа; каждый задокументирован журналом и исправлен через Pull "
    "Request, все шесть Pull Request слиты после зелёных проверок.",
    "Ветвь main защищена правилом protect-main с обязательными проверками lint, "
    "test, image; прямые push отклоняются кодом GH013.",
    "Опубликован многоархитектурный образ ghcr.io/vladcheck/devops-ci-app для "
    "amd64 и arm64 с тегами полного SHA и latest, digest обоих тегов совпадает "
    "и зафиксирован в журнале публикации.",
    "Образ проверен вне CI на VM: анонимная загрузка по обоим тегам, запуск, "
    "health-ответ ok, пользователь процесса app, digest и image id тегов "
    "совпадают.",
])

r.bib.references()

r.save("ИД ПР №10.docx")
