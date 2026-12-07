from gost_report import Report, TitleConfig, MIREA_PROFILE
import gost_report

gost_report._TITLE_TOP_GAP = 4
gost_report._TITLE_MID_GAP = 2

# Личные поля преподавателя берутся из .gost-report.env; ФИО/группа/год заданы
# явно, как в соседних билдерах (глобальный конфиг ~/.config/gost-report/config
# отсутствует, env-источника для полей студента нет).
r = Report(TitleConfig(
    work_type="Практическое занятие",
    work_number="№15",
    topic="Kubernetes и GitOps. k3d (K3s), Deployment, Service, Argo CD",
    discipline="Инструменты девопс",
    student_name="Валекжанин В.С.",
    student_group="ЭФБО-04-24",
    year="2026",
), profile=MIREA_PROFILE)

# Номера страниц сверены с PDF-рендером (pypdf).
r.toc_static([
    (1, "Введение", 3),
    (1, "1 Задание 1. Кластер k3d и приложение demo-web", 6),
    (1, "2 Задание 2. Установка Argo CD и подключение репозитория", 11),
    (1, "3 Задание 3. Автоматическое обновление из Git", 14),
    (1, "4 Задание 4. Drift и self-heal", 17),
    (1, "5 Самостоятельная работа. Ошибочный образ и откат через Git", 20),
    (1, "6 Завершение работы и условия сдачи", 25),
    (1, "Заключение", 26),
    (1, "Список использованных источников", 27),
])

r.bib.add("metod", type="web",
          authors=["Гиматдинов Д.М."],
          title="DEV_15. Kubernetes и GitOps. k3d (K3s), Deployment, Service, Argo CD: методические указания к практическим занятиям",
          url="https://gitverse.ru/dgimatdinov/DevOps_2026/content/master/DEV_15.md",
          accessed="07.12.2026")
r.bib.add("k3d", type="web",
          authors=["k3d"],
          title="Overview // k3d Documentation",
          url="https://k3d.io/stable/",
          accessed="07.12.2026")
r.bib.add("k8s-deployments", type="web",
          authors=["Kubernetes"],
          title="Deployments // Kubernetes Documentation",
          url="https://kubernetes.io/docs/concepts/workloads/controllers/deployment/",
          accessed="07.12.2026")
r.bib.add("k8s-service", type="web",
          authors=["Kubernetes"],
          title="Service // Kubernetes Documentation",
          url="https://kubernetes.io/docs/concepts/services-networking/service/",
          accessed="07.12.2026")
r.bib.add("portforward", type="web",
          authors=["Kubernetes"],
          title="kubectl port-forward // Kubernetes Documentation",
          url="https://kubernetes.io/docs/reference/kubectl/generated/kubectl_port-forward/",
          accessed="07.12.2026")
r.bib.add("argo-start", type="web",
          authors=["Argo CD"],
          title="Getting Started // Argo CD Documentation",
          url="https://argo-cd.readthedocs.io/en/stable/getting_started/",
          accessed="07.12.2026")
r.bib.add("argo-autosync", type="web",
          authors=["Argo CD"],
          title="Automated Sync Policy // Argo CD Documentation",
          url="https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/",
          accessed="07.12.2026")
r.bib.add("argo-release", type="web",
          authors=["Argo CD"],
          title="Release v3.6.1 // GitHub",
          url="https://github.com/argoproj/argo-cd/releases/tag/v3.6.1",
          accessed="07.12.2026")
r.bib.add("nginx-hub", type="web",
          authors=["Nginx"],
          title="Official Image // Docker Hub",
          url="https://hub.docker.com/_/nginx",
          accessed="07.12.2026")

r.h1("Введение", center=True)
r.text(f"Цель работы: сформировать практические навыки декларативного "
       f"разворачивания контейнеризированного приложения в Kubernetes и "
       f"управления его состоянием по принципам GitOps {r.bib.cite('metod')}.")
r.text("Задачи работы по методическим указаниям [1]:")
r.bullet([
    "развернуть кластер Kubernetes средствами k3d и исследовать его ресурсы средствами kubectl;",
    "описать Deployment и Service в YAML и проверить работоспособность приложения;",
    "установить Argo CD и подключить репозиторий GitHub с автоматической синхронизацией;",
    "выполнить выпуск новой версии приложения через изменение в Git;",
    "обнаружить и устранить ручное расхождение состояния кластера средствами self-heal.",
])
r.text(f"K3s это облегчённый дистрибутив Kubernetes для низкоресурсных сред; "
       f"k3d запускает его узлы в Docker-контейнерах, поэтому отдельная VM для "
       f"кластера не требуется, Docker уже работал на управляющем узле в "
       f"предыдущих работах {r.bib.cite('k3d')}. Кластер в этой работе "
       f"одноузловой: контейнер server-0 выполняет и управляющую плоскость, и "
       f"рабочие нагрузки.")
t_res = r.table([
    ["Ресурс", "Назначение"],
    ["Namespace", "логическое разделение ресурсов кластера"],
    ["Pod", "минимальная единица размещения одного или нескольких контейнеров"],
    ["ReplicaSet", "поддержание заданного количества Pod с одинаковым шаблоном"],
    ["Deployment", "управление ReplicaSet, репликами и последовательным обновлением приложения"],
    ["Service", "стабильное имя и сетевой доступ к подходящим Pod"],
    ["Application", "ресурс Argo CD, связывающий источник в Git с целевым кластером"],
], caption="Ресурсы Kubernetes, используемые в работе")
r.text(f"{r.ref.table(t_res, cap=True)} перечисляет ресурсы, которыми оперирует "
       f"работа. Deployment описывает желаемое количество реплик и шаблон Pod; "
       f"изменение шаблона запускает RollingUpdate: создаётся новый ReplicaSet, "
       f"а старый постепенно уменьшается до нуля, удаление отдельного Pod "
       f"восстанавливает контроллер ReplicaSet без изменения Git "
       f"{r.bib.cite('k8s-deployments')}. Service выбирает Pod по меткам через "
       f"селектор и сохраняет стабильное имя и адрес при замене Pod; тип "
       f"ClusterIP даёт доступ внутри кластера, а для локального просмотра "
       f"применяется kubectl port-forward, который направляет запросы к одному "
       f"выбранному Pod и не проверяет распределение нагрузки между репликами "
       f"{r.bib.cite('k8s-service')}.")
r.text("Схема GitOps в работе выглядит так: репозиторий GitHub с YAML-манифестами "
       "в ветке main задаёт желаемое состояние; Argo CD периодически "
       "получает его содержимое и применяет к Kubernetes API; контроллер "
       "Deployment создает и держит Pod. Argo CD читает публичный репозиторий по "
       "HTTPS, персональный токен, Secret и webhook не требуются.")
t_sync = r.table([
    ["Параметр", "Назначение"],
    ["automated", "применять обнаруженные изменения из Git автоматически"],
    ["selfHeal: true", "восстанавливать управляемые ресурсы при ручном расхождении с Git"],
    ["prune: false", "не удалять автоматически управляемые ресурсы, исключённые из Git"],
], caption="Параметры автоматической синхронизации Argo CD")
r.text(f"Параметры синхронизации заданы {r.ref.in_table(t_sync)}: автоматическое "
       f"применение изменений из Git включено вместе с самовосстановлением, "
       f"автоудаление исключённых ресурсов выключено {r.bib.cite('argo-autosync')}.")
r.text("Статусы Synced и Healthy не тождественны. Первый означает соответствие "
       "управляемых ресурсов желаемому состоянию из Git, второй работоспособность "
       "по проверкам Argo CD. Применённый Deployment с ошибочным образом остаётся "
       "Synced, потому что манифест применён точно, но не становится Healthy, "
       "потому что новые Pod не готовы. Даже статус Healthy не заменяет "
       "проверку HTTP-ответа приложения; этот случай воспроизведён в "
       "самостоятельной работе.")
r.text("Требование безопасности: все команды kubectl выполняются только в "
       "выделенном контексте k3d-devops15 с проверкой текущего контекста в каждом "
       "новом терминале. Учебная установка Argo CD имеет широкие полномочия в "
       "кластере, другие кластеры и репозитории к ней не подключались, "
       "kubeconfig в Git не добавлялся.")

r.h1("1 Задание 1. Кластер k3d и приложение demo-web")
r.task("Задание 1. Развёртывание кластера k3d, описание Deployment и Service "
       "в YAML, проверка работоспособности приложения.")
r.text("Кластер собран командой k3d cluster create из одного сервера без "
       "дополнительных агентов, образ узла rancher/k3s:v1.35.9-k3s1, порт API "
       "127.0.0.1:6550. Сборка выполнялась с флагами отключения Traefik и "
       "встроенного балансировщика ServiceLB, потому что в работе используются "
       "только ClusterIP и port-forward; служебный балансировщик k3d сохранён "
       "для доступа к API на loopback. Версия kubectl 1.35.9 выбрана под "
       "минорную версию сервера, методические указания допускают отклонение не "
       "более чем на одну минорную версию [1].")
l1 = r.listing('''k3d cluster create devops15 --servers 1 --agents 0 \\
  --image rancher/k3s:v1.35.9-k3s1 \\
  --api-port 127.0.0.1:6550 \\
  --k3s-arg '--disable=traefik@server:0' \\
  --k3s-arg '--disable=servicelb@server:0' \\
  --wait --timeout 180s
kubectl config use-context k3d-devops15
docker pull nginx:1.31.10-alpine
k3d image import nginx:1.31.10-alpine -c devops15''',
       "Создание кластера devops15 и импорт учебного образа")
r.text(f"Команды подготовки приведены {r.ref.on_listing(l1)}. Хранилище образов "
       f"K3s отдельно от Docker, поэтому учебный образ импортирован в кластер "
       f"отдельной командой {r.bib.cite('k3d')}. Узел k3d-devops15-server-0 "
       f"перешёл в состояние Ready, в пространстве kube-system работают "
       f"coredns, local-path-provisioner и metrics-server, отключённых "
       f"Traefik и ServiceLB в списке нет (рисунок 1).")
f1 = r.figure("pr15/1.png", "Кластер devops15: контекст, версии клиента и сервера, узел Ready")
r.text(f"Готовность кластера показана {r.ref.on_figure(f1)}: версия клиента и "
       f"сервера совпадает (1.35.9), текущий контекст k3d-devops15.")
r.text("Для приложения создан namespace devops-demo. Манифесты размещены в "
       "публичном репозитории devops-gitops в каталоге k8s: deployment.yml "
       "описывает Deployment demo-web на две реплики с образом "
       "nginx:1.31.10-alpine, readinessProbe по HTTP-запросу к корневой "
       "странице и лимитами ресурсов; service.yml описывает Service demo-web "
       "типа ClusterIP с портом 80. Страница приложения формируется при старте "
       "контейнера из переменной APP_VERSION, поэтому меняется конфигурация "
       "запуска, а не содержимое образа.")
l2 = r.listing('''apiVersion: apps/v1
kind: Deployment
metadata:
  name: demo-web
spec:
  replicas: 2
  progressDeadlineSeconds: 120
  selector:
    matchLabels:
      app: demo-web
  template:
    metadata:
      labels:
        app: demo-web
    spec:
      containers:
        - name: web
          image: nginx:1.31.10-alpine
          imagePullPolicy: IfNotPresent
          command: ["/bin/sh", "-c"]
          args:
            - |
              set -e
              printf 'version=%s\\n' "$APP_VERSION" > /usr/share/nginx/html/index.html
              exec nginx -g 'daemon off;'
          env:
            - name: APP_VERSION
              value: "1.0.0"
          ports:
            - containerPort: 80
          readinessProbe:
            httpGet:
              path: /
              port: 80
            periodSeconds: 2
          resources:
            requests:
              cpu: "50m"
              memory: "32Mi"
            limits:
              cpu: "200m"
              memory: "128Mi"''',
       "Файл k8s/deployment.yml: Deployment demo-web на две реплики")
r.text(f"Манифест Deployment приведён {r.ref.on_listing(l2)}. Запросы ресурсов "
       f"учитываются планировщиком при размещении, лимиты ограничивают "
       f"потребление; readinessProbe с периодом 2 секунды решает, готов ли "
       f"контейнер принимать трафик.")
l3 = r.listing('''apiVersion: v1
kind: Service
metadata:
  name: demo-web
spec:
  type: ClusterIP
  selector:
    app: demo-web
  ports:
    - name: http
      port: 80
      targetPort: 80''',
       "Файл k8s/service.yml: Service demo-web типа ClusterIP")
r.text(f"Манифест Service приведён {r.ref.on_listing(l3)}. Метка app: demo-web "
       f"совпадает в шаблоне Pod, селекторе Deployment и селекторе Service; "
       f"именно это совпадение связывает Service с Pod {r.bib.cite('k8s-service')}.")
r.text("Перед применением манифесты проверены на API-сервере командой apply с "
       "флагом --dry-run в режиме server, затем применены; rollout status подтвердил "
       "успешное развёртывание, две реплики в состоянии Available (рисунок 2).")
f2 = r.figure("pr15/2.png", "Проверка и применение манифестов, вывод get deploy,rs,pods,svc")
r.text(f"Применение показано {r.ref.on_figure(f2)}: Deployment 2/2, "
       f"ReplicaSet demo-web-565464748f держит два Pod, Service получил адрес "
       f"10.43.198.242.")
r.text("EndpointSlice сервиса содержит две конечные точки с адресами обоих Pod, "
       "то есть обе реплики прошли readinessProbe. В отдельном терминале запущен "
       "port-forward с локального порта 8080 на порт 80 сервиса; ответ curl "
       "прошёл через проброс к одному Pod, ответ wget из контейнера через "
       "demo-web по имени сервиса, оба вернули версию 1.0.0 (рисунок 3).")
f3 = r.figure("pr15/3.png", "Конечные точки Service и HTTP-ответы с версией 1.0.0")
r.text(f"Конечные точки и ответы показаны {r.ref.on_figure(f3)}. Первый запрос "
       f"идёт через port-forward к выбранному Pod, второй через Service к "
       f"любой готовой реплике {r.bib.cite('portforward')}. Манифесты "
       f"зафиксированы коммитом feat: define demo deployment and service в "
       f"ветку main репозитория devops-gitops.")

r.h1("2 Задание 2. Установка Argo CD и подключение репозитория")
r.task("Задание 2. Установка Argo CD и подключение репозитория GitHub с "
       "автоматической синхронизацией.")
r.text("Argo CD установлен в namespace argocd из манифеста версии v3.6.1 "
       "командой kubectl apply с флагами --server-side и --force-conflicts. "
       "Server-side apply необходим для больших определений пользовательских "
       "ресурсов; принудительное разрешение конфликтов допустимо только в "
       "выделенном учебном кластере. Готовность CRD applications.argoproj.io "
       "подтверждена командой wait, затем дождались готовности трёх основных "
       "компонентов (рисунок 4).")
f4 = r.figure("pr15/4.png", "Компоненты Argo CD: rollout status и Pod пространства argocd")
r.text(f"Компоненты показаны {r.ref.on_figure(f4)}: сервер, репо-сервер и "
       f"контроллер приложений развернуты, семь Pod в состоянии Running "
       f"{r.bib.cite('argo-start')}.")
r.text("Интерфейс Argo CD проброшен на https://127.0.0.1:8081 командой "
       "port-forward; предупреждение о самоподписанном сертификате для "
       "локального адреса ожидаемо, проверка TLS глобально не отключалась. "
       "Начальный пароль получен из Secret argocd-initial-admin-secret и не "
       "включался в отчёт, снимки экрана и Git; вход выполнен под "
       "пользователем admin. Интерфейс подтвердил карточку приложения demo-web "
       "в состояниях Healthy и Synced с указанием репозитория, ветки main, "
       "пути k8s и namespace devops-demo (рисунок 5).")
f5 = r.figure("pr15/5.png", "Приложение demo-web в Argo CD: статусы Healthy и Synced")
r.text(f"Карточка приложения показана {r.ref.on_figure(f5)}. Связь с Git "
       f"оформлена ресурсом Application; его манифест хранится в репозитории "
       f"рядом с k8s, но вне этого каталога, чтобы Argo CD не пытался "
       f"управлять собственным описанием.")
l4 = r.listing('''apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: demo-web
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/vladcheck/devops-gitops.git
    targetRevision: main
    path: k8s
  destination:
    server: https://kubernetes.default.svc
    namespace: devops-demo
  syncPolicy:
    automated:
      prune: false
      selfHeal: true''',
       "Файл argocd/application.yml: Application с auto-sync и self-heal")
r.text(f"Манифест Application приведён {r.ref.on_listing(l4)}. Поля source "
       f"задают репозиторий, ветку и путь к манифестам, поля destination "
       f"целевой кластер и namespace; Argo CD управляет уже существующими "
       f"Deployment и Service из задания 1, копии ресурсов не создавались "
       f"{r.bib.cite('argo-autosync')}.")
r.text("В дереве ресурсов приложения видны Service, Deployment, управляемый им "
       "ReplicaSet и два Pod, все объекты здоровы; приложение синхронизировано "
       "с веткой main, последняя синхронизация прошла к коммиту с манифестами "
       "задания 1 (рисунок 6). После подключения Argo CD приложение менялось "
       "только через Git, ручные kubectl apply не выполнялись, исключение "
       "составляет контролируемый эксперимент задания 4.")
f6 = r.figure("pr15/6.png", "Дерево ресурсов demo-web: Service, Deployment, ReplicaSet, два Pod")
r.text(f"Дерево ресурсов показано {r.ref.on_figure(f6)}; манифест Application "
       f"зафиксирован коммитом gitops: configure automatic synchronization.")

r.h1("3 Задание 3. Автоматическое обновление из Git")
r.task("Задание 3. Выпуск новой версии приложения через изменение в Git.")
r.text("Перед изменением зафиксированы имена ReplicaSet и Pod: реплики жили в "
       "ReplicaSet demo-web-565464748f (рисунок 7). В deployment.yml изменено "
       "только значение APP_VERSION с 1.0.0 на 1.1.0; коммит feat: update demo "
       "version to 1.1.0 отправлен в main, его идентификатор 2331c38.")
f7 = r.figure("pr15/7.png", "Состояние Pod до обновления, коммит и SHA 2331c38")
r.text(f"Исходное состояние и коммит показаны {r.ref.on_figure(f7)}. Кнопка "
       f"Sync в интерфейсе не нажималась: по методическим указаниям "
       f"обнаружение коммита может занимать до трёх минут, фактическое "
       f"обнаружение уложилось в этот интервал.")
r.text("Обновление наблюдали командой get pods с флагом watch. Новый Pod прошли "
       "стадии Pending, ContainerCreating и Running со готовой пробой, затем "
       "старые Pod перешли в Terminating и завершились (рисунок 8).")
f8 = r.figure("pr15/8.png", "Наблюдение get pods -w: замена Pod при RollingUpdate")
r.text(f"Наблюдение показано {r.ref.on_figure(f8)}. Развертывание выполнено "
       f"стратегией RollingUpdate {r.bib.cite('k8s-deployments')}: новый "
       f"ReplicaSet demo-web-79475f7588 набрал две готовые реплики, прежний "
       f"ReplicaSet остался в списке с нулём желаемых, текущих и готовых "
       f"реплик.")
r.text("Application вернул статусы Synced и Healthy, поле REVISION содержит "
       "тот же SHA 2331c38, что и git rev-parse HEAD: желаемое состояние "
       "кластера совпадает с отправленным коммитом (рисунок 9). Проброс порта "
       "8080 перезапущен, потому что прежний туннель был привязан к удалённому "
       "Pod; ответ приложения стал 1.1.0.")
f9 = r.figure("pr15/9.png", "Статусы Application, ReplicaSet после обновления и ответ 1.1.0")
r.text(f"Итог обновления показан {r.ref.on_figure(f9)}. Имена Pod изменились, "
       f"потому что RollingUpdate создал новый ReplicaSet с новым шаблоном и "
       f"новыми случайными суффиксами; имя Service сохранилось, потому что "
       f"Service это отдельный стабильный объект, который выбирает Pod по "
       f"меткам {r.bib.cite('k8s-service')}.")

r.h1("4 Задание 4. Drift и self-heal")
r.task("Задание 4. Обнаружение и устранение ручного расхождения состояния "
       "кластера средствами self-heal.")
r.text("Расхождение создано командой kubectl scale с уменьшением реплик до "
       "одной без изменения Git. Команда scale меняет поле replicas живого "
       "объекта Deployment, значение вернулось с двух к одной, никакого нового "
       "коммита при этом не появлялось (рисунок 10).")
f10 = r.figure("pr15/10.png", "Ручное масштабирование deployment/demo-web до одной реплики")
r.text(f"Ручное изменение показано {r.ref.on_figure(f10)}: до команды две "
       f"готовые реплики, после команды желаемое, текущее и готовое "
       f"значения равны единице.")
r.text("Обратное масштабирование вручную не выполнялось и кнопка Sync не "
       "нажималась. Argo CD заметил расхождение живого объекта с Git и "
       "политикой selfHeal вернул replicas: 2 из репозитория; наблюдение за "
       "Deployment зафиксировало полный переход двух реплик к одной и обратно "
       "к двум за десятки секунд (рисунок 11).")
f11 = r.figure("pr15/11.png", "Наблюдение self-heal: переход 2, 1, 2 реплик без изменения Git")
r.text(f"Самовосстановление показано {r.ref.on_figure(f11)}. Восстановление "
       f"заняло меньше интервала опроса репозитория, потому что контроллер "
       f"Argo CD реагирует на события кластера и сравнивает живой объект с "
       f"Git при первом же обновлении {r.bib.cite('argo-autosync')}.")
r.text("После восстановления Deployment снова держит две готовые реплики, "
       "Application в состояниях Synced и Healthy, ответ приложения остался "
       "ответ 1.1.0, а git rev-parse HEAD возвращает прежний SHA 2331c38 и "
       "рабочий каталог чист (рисунок 12).")
f12 = r.figure("pr15/12.png", "После self-heal: две реплики, Synced и Healthy, прежний SHA")
r.text(f"Итог эксперимента показан {r.ref.on_figure(f12)}.")
r.text("Разбор эксперимента. Без Argo CD кластер сам поддерживал бы одну "
       "реплику: команда scale изменила spec живого объекта, и контроллер "
       "Deployment считает новое значение желаемым, Kubernetes не знает об "
       "исходном файле в Git. Этот эксперимент отличается от удаления "
       "отдельного Pod: удаление не меняет ни Git, ни spec, поэтому ReplicaSet "
       "восстанавливает число реплик своими силами, без self-heal Argo CD; "
       "именно этот случай показан в конце самостоятельной работы.")

r.h1("5 Самостоятельная работа. Ошибочный образ и откат через Git")
r.task("Задание для самостоятельной работы. Диагностика ошибочного образа и "
       "исправление через Git.")
r.text("В deployment.yml тег образа намеренно заменён на несуществующий "
       "nginx:devops-nonexistent-15; изменение зафиксировано отдельным "
       "коммитом feat: point demo image at nonexistent tag и отправлено в "
       "main, его SHA 5fedd42. Argo CD обнаружил новый коммит и применил "
       "манифест, кластер получил новый ReplicaSet demo-web-6bc5bd6d78.")
r.text("Новый Pod не смог загрузить образ: реестр вернул ошибку not found для "
       "запрошенного тега, статус Pod менялся от ErrImagePull к "
       "ImagePullBackOff с периодическими повторами; события Pod содержат "
       "полную причину отказа (рисунок 13).")
f13 = r.figure("pr15/13.png", "События Pod с ошибочным образом: ErrImagePull и ImagePullBackOff")
r.text(f"События показаны {r.ref.on_figure(f13)}. Две прежние готовые реплики "
       f"продолжали работать: стандартный RollingUpdate на двух репликах не "
       f"удаляет старые Pod, пока новый не готов, поэтому приложение "
       f"оставалось доступным во время инцидента.")
r.text("Через 120 секунд без прогресса, значение progressDeadlineSeconds из "
       "манифеста, Deployment получил состояние ProgressDeadlineExceeded. "
       "Argo CD показывает приложение в состоянии Synced, потому что манифест "
       "с ошибочным тегом применён точно, но HEALTH становится Degraded, "
       "потому что новые Pod не проходят проверки готовности (рисунок 14).")
f14 = r.figure("pr15/14.png", "Приложение в Argo CD: Synced при Degraded во время инцидента")
r.text(f"Расхождение статусов показано {r.ref.on_figure(f14)}. Это и есть "
       f"различие Synced и Healthy: первый статус описывает соответствие "
       f"кластера Git, второй работоспособность по проверкам; манифест может "
       f"быть применён безошибочно и при этом описывать неработающее "
       f"приложение {r.bib.cite('metod')}.")
r.text("Исправление выполнено через Git командой git revert --no-edit HEAD, "
       "она создала коммит Revert feat: point demo image at nonexistent tag с "
       "SHA 7912377, отменяющий только коммит с ошибочным тегом; новый коммит "
       "отправлен в main (рисунок 15).")
f15 = r.figure("pr15/15.png", "Коммит отката 7912377 и его отправка в main")
r.text(f"Откат показан {r.ref.on_figure(f15)}. Правка образа командой kubectl "
       f"set image не выполнялась: она изменила бы живой объект снова, и "
       f"self-heal откатил бы такую правку к ошибочному манифесту из Git.")
r.text("Argo CD синхронизировал откат: статус стал Synced и Healthy, REVISION "
       "совпал с SHA коммита отката 7912377, ReplicaSet с ошибочным образом "
       "остался в списке с нулём реплик, две готовые реплики вернулись, "
       "перезапущенный проброс порта вернул версию 1.1.0 (рисунок 16).")
f16 = r.figure("pr15/16.png", "После отката: Synced и Healthy, две реплики, ответ 1.1.0")
r.text(f"Восстановление показано {r.ref.on_figure(f16)}. Карточка приложения "
       f"после инцидента вернулась к состоянию Healthy и Synced, фильтры "
       f"интерфейса показывают ноль приложений в статусе Degraded "
       f"(рисунок 17).")
f17 = r.figure("pr15/17.png", "Приложение после восстановления: Healthy и Synced")
r.text(f"Итог самостоятельной работы показан {r.ref.on_figure(f17)}. Манифесты "
       f"работы хранятся в публичном репозитории devops-gitops; история "
       f"коммитов сохраняет и ошибочный коммит, и коммит отката, что и "
       f"составляет доказательство исправления через Git.")
r.link("https://github.com/vladcheck/devops-gitops",
       "Репозиторий devops-gitops с манифестами работы")

r.h1("6 Завершение работы и условия сдачи")
r.text("Пробросы портов 8080 и 8081 остановлены. Кластер devops15 сохранён "
       "работающим до защиты: на защите требуется показать соответствие SHA в "
       "Git и Argo CD, две готовые реплики и устранение ручного изменения. "
       "После проверки выполняется k3d cluster stop devops15, возобновление "
       "командой k3d cluster start devops15; удаление кластера запрещено до "
       "контрольной работы № 4, оно уничтожило бы ресурсы кластера. Для "
       "контрольной работы № 4 учтено, что мониторинг из работы № 14 сам не "
       "собирает метрики k3d, потребуется источник метрик внутри кластера.")
r.text("Условия сдачи из методических указаний сверены с артефактами работы.")
t_cond = r.table([
    ["Условие", "Подтверждение"],
    ["Локальный кластер k3d devops15 работает", "контекст k3d-devops15, узел Ready, рисунок 1"],
    ["Deployment содержит две готовые реплики, Service работает", "манифесты, EndpointSlice, HTTP-ответ, рисунки 2 и 3"],
    ["Argo CD подключён к main, включены auto-sync и self-heal", "application.yml, статусы Synced и Healthy, рисунки 5 и 6"],
    ["Версия 1.1.0 получена автоматически из Git", "SHA 2331c38, новые Pod, ответ приложения, рисунки 7-9"],
    ["Ручное масштабирование исправлено без нового коммита", "вывод scale, восстановление 2/2, рисунки 10-12"],
    ["Ошибочный образ диагностирован и исправлен через Git", "события Pod, коммит отката, Healthy, рисунки 13-17"],
    ["Манифесты сохранены в Git, секретов нет", "репозиторий devops-gitops, проверка содержимого коммитов"],
], caption="Условия сдачи и их подтверждение")
r.text(f"Все семь условий, перечисленные {r.ref.in_table(t_cond)}, подтверждены "
       f"материалами работы; для защиты сохранён работающий кластер и открытая "
       f"история коммитов репозитория devops-gitops.")

r.h1("Заключение", center=True)
r.numbered([
    "Кластер k3d devops15 из одного узла K3s v1.35.9 развёрнут на управляющем компьютере, Traefik и ServiceLB отключены, учебный образ nginx импортирован в кластер.",
    "Deployment demo-web на две реплики с readinessProbe, запросами и лимитами ресурсов и Service типа ClusterIP описаны в YAML, проверены server-side dry-run и rollout, обе конечные точки прошли проверки готовности.",
    "Argo CD v3.6.1 установлен server-side apply, подключён к ветке main публичного репозитория devops-gitops с автоматической синхронизацией и self-heal, дерево ресурсов показывает Service, Deployment, ReplicaSet и два Pod.",
    "Версия 1.1.0 выпущена изменением Git без нажатия Sync: SHA коммита совпал с полем REVISION Application, старый ReplicaSet остался с нулём реплик, ответ приложения сменился на 1.1.0.",
    "Ручное масштабирование до одной реплики устранено self-heal без нового коммита, SHA и рабочий каталог не изменились, Kubernetes без Argo CD считал бы изменённое значение желаемым.",
    "Ошибочный тег образа дал состояние Synced при Degraded, откат через git revert вернул Healthy с совпадением SHA коммита отката, различие синхронизации и работоспособности продемонстрировано живым инцидентом.",
    "Манифесты работы сохранены в публичном репозитории devops-gitops, секреты в коммиты не попадали, кластер сохранён для защиты и контрольной работы № 4.",
])

r.bib.references()

r.save("ИД ПР №15.docx")
