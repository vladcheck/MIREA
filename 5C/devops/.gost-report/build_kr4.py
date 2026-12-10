from gost_report import Report, TitleConfig, MIREA_PROFILE
import gost_report

gost_report._TITLE_TOP_GAP = 4
gost_report._TITLE_MID_GAP = 2

r = Report(TitleConfig(
    work_type="Контрольная работа",
    work_number="№4",
    topic="Инфраструктура как код, GitOps и наблюдаемость. Terraform, Argo CD, Prometheus, Grafana",
    discipline="Инструменты девопс",
    student_name="Валекжанин В.С.",
    student_group="ЭФБО-04-24",
    year="2026",
), profile=MIREA_PROFILE)

r.toc_static([
    (1, "Введение", 3),
    (1, "1 Допуск и подготовка среды", 4),
    (1, "2 Задание 1. Репозиторий средствами Terraform", 8),
    (1, "3 Задание 2. GitOps-деплой", 14),
    (1, "4 Задание 3. Мониторинг и выпуск новой версии", 19),
    (1, "5 Хронометраж", 26),
    (1, "6 Ссылка на репозиторий", 27),
    (1, "7 Ответы на контрольные вопросы", 28),
    (1, "Заключение", 31),
    (1, "Список использованных источников", 32),
])

r.bib.add("metod", type="web", authors=[],
          title="Контрольная работа № 4. Инфраструктура как код, GitOps и наблюдаемость. Terraform, Argo CD, Prometheus, Grafana // Курс Инструменты девопс",
          url="https://gitverse.ru/dgimatdinov/DevOps_2026", accessed="03.12.2026")
r.bib.add("tf-plan", type="web", authors=[],
          title="Terraform. plan // HashiCorp Developer",
          url="https://developer.hashicorp.com/terraform/cli/commands/plan", accessed="03.12.2026")
r.bib.add("gh-provider", type="web", authors=[],
          title="GitHub Provider 6.7.2 // Terraform Registry",
          url="https://registry.terraform.io/providers/integrations/github/6.7.2/docs", accessed="03.12.2026")
r.bib.add("argo-sync", type="web", authors=[],
          title="Argo CD. Automated Sync Policy",
          url="https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/", accessed="03.12.2026")
r.bib.add("k8s-metrics", type="web", authors=[],
          title="Kubernetes. Metrics Reference",
          url="https://v1-35.docs.kubernetes.io/docs/reference/instrumentation/metrics/", accessed="03.12.2026")
r.bib.add("kubelet-auth", type="web", authors=[],
          title="Kubernetes. Kubelet authentication/authorization",
          url="https://kubernetes.io/docs/reference/access-authn-authz/kubelet-authn-authz/", accessed="03.12.2026")
r.bib.add("prom-config", type="web", authors=[],
          title="Prometheus. Configuration",
          url="https://prometheus.io/docs/prometheus/latest/configuration/configuration/", accessed="03.12.2026")
r.bib.add("grafana-prov", type="web", authors=[],
          title="Grafana. Provision Grafana",
          url="https://grafana.com/docs/grafana/latest/administration/provisioning/", accessed="03.12.2026")

r.h1("Введение", center=True)
r.text("Цель контрольной работы: объединить инструменты практических работ № 13, № 14 и № 15 в один "
       "сквозной путь. Terraform создает репозиторий GitHub, Argo CD развертывает приложение из этого "
       "репозитория в кластере k3d, Prometheus и Grafana показывают метрики. Изменение коммита в Git "
       "доходит до новых Pod и до новых временных рядов на дашборде без единой ручной команды "
       "развертывания [1].")
r.text("Задачи работы:")
r.bullet([
    "проверить условия допуска и подготовить каталог Terraform и стек мониторинга;",
    "создать репозиторий devops-gitops-exam ресурсом Terraform и устранить дрифт описания;",
    "перенести манифесты приложения и развернуть их через Argo CD в namespace devops16;",
    "построить дашборд Grafana с двумя панелями по правилам работы № 14;",
    "выпустить версию 1.2.0-valekzhanin изменением Git и доказать восстановление после ручного масштабирования.",
])
r.text("Главное правило работы: после подключения Application все плановые изменения приложения "
       "выполняются только через Git. Кнопка Sync и ручной kubectl apply для Deployment не "
       "используются, ручное изменение состояния допускается лишь в предусмотренном эксперименте "
       "с масштабированием. Ресурсы практических работ № 13, № 14 и № 15 не изменялись: приложение "
       "demo-web осталось в namespace devops-demo, для контрольной выделены отдельный репозиторий "
       "и namespace devops16.")

r.h1("1 Допуск и подготовка среды")
r.text("Пять условий допуска проверены до заданий; результаты сведены в таблицу 1.")
t1 = r.table([
    ["Условие", "Подтверждение"],
    ["Terraform и провайдер integrations/github подготовлены; init проходит в новом проекте",
     "Terraform v1.17.3; провайдер 6.7.5 из lock-файла работы № 13 (версия 6.7.2 имеет известную ошибку валидации с Terraform 1.17.3); init завершен успешно"],
    ["Действующий токен, SSH и свободное имя devops-gitops-exam",
     "GET /user вернул vladcheck; ssh -T git@github.com ответил приветствием владельца; имя репозитория в списке отсутствовало"],
    ["Кластер devops15 из работы № 15, узел Ready",
     "k3d cluster list показал devops15 1/1; контекст k3d-devops15; узел k3d-devops15-server-0 Ready, K3s v1.35.9+k3s1"],
    ["Argo CD работает, учебный образ импортирован",
     "Семь Pod argocd в состоянии Running; приложение demo-web Synced и Healthy; образ nginx:1.31.10-alpine в хранилище узла"],
    ["Prometheus и Grafana готовы, target kubelet в состоянии UP",
     "Deployment prometheus и grafana в namespace monitoring16 развернуты; target kubelet health=up; запрос up{job=\"kubelet\"} вернул 1"],
], caption="Условия допуска и их подтверждение")
r.text(f"Каждое условие допуска закрыто до первого задания, подтверждения приведены "
       f"{r.ref.in_table(t1)}.")
r.text("Каталог Terraform подготовлен заранее: umask 077 задает права 700 на каталог "
       "terraform-github-exam. Из работы № 13 перенесены только providers.tf, variables.tf с "
       "объявлением владельца, .gitignore и .terraform.lock.hcl; прежний state, планы и main.tf "
       "не копировались. Файл terraform.tfvars содержит единственное значение владельца.")
r.text("Стек мониторинга установлен файлом конфигурации мониторинга в namespace monitoring16. "
       "Файл содержит Deployment и Service Prometheus и Grafana, ConfigMap с настройкой опроса и "
       "права для доступа к kubelet. Использованы образы prom/prometheus:v3.13.5 и "
       "grafana/grafana:13.2.4-ubuntu из работы № 14, загруженные в хранилище узла заранее.")
l1 = r.listing('''scrape_configs:
- job_name: kubelet
  scheme: https
  authorization:
    type: Bearer
    credentials_file: /var/run/secrets/kubernetes.io/serviceaccount/token
  tls_config:
    ca_file: /var/run/secrets/kubernetes.io/serviceaccount/ca.crt
    server_name: kubernetes.default.svc
  kubernetes_sd_configs:
  - role: node
  relabel_configs:
  - target_label: __address__
    replacement: kubernetes.default.svc:443
  - source_labels: [__meta_kubernetes_node_name]
    target_label: __metrics_path__
    replacement: /api/v1/nodes/${1}/proxy/metrics/resource
  metric_relabel_configs:
  - source_labels: [__name__]
    regex: container_cpu_usage_seconds_total|container_memory_working_set_bytes
    action: keep
  - source_labels: [namespace]
    regex: devops16
    action: keep
  - source_labels: [container]
    regex: web
    action: keep''', "Настройка опроса kubelet в ConfigMap Prometheus")
r.text(f"Настройка опроса приведена {r.ref.on_listing(l1)}. Метрики ресурсов читаются с эндпоинта "
       "kubelet /metrics/resource через прокси Kubernetes API с проверкой сертификата и токеном "
       "ServiceAccount [5, 6]. Вторичная фильтрация оставляет в хранилище только две метрики "
       "контейнера web из namespace devops16, поэтому остальные серии не попадают в Prometheus "
       "[4, 7]. Опрашивается единственный узел кластера; данные хранятся в emptyDir и теряются "
       "вместе с Pod, поэтому результаты зафиксированы скриншотами сразу.")
f1 = r.figure("kr4/1.png", "Допуск: Terraform, токен, SSH, кластер, Argo CD, мониторинг")
r.text(f"Единая проверка допуска показана {r.ref.on_figure(f1)}: версия Terraform, ответ /user, "
       "отсутствие имени репозитория в списке, приветствие SSH, готовый кластер и оба пода "
       "мониторинга в состоянии Running.")
f2 = r.figure("kr4/2.png", "Prometheus targets: kubelet в состоянии UP")
r.text(f"Готовность источника метрик показана {r.ref.on_figure(f2)}: target kubelet опрашивает "
       "узел через API-прокси, состояние UP, запрос up{job=\"kubelet\"} возвращает 1. Метрик "
       "приложения devops16 до его развертывания нет, что соответствует ожиданию [8].")

r.h1("2 Задание 1. Репозиторий средствами Terraform")
r.task("Задание 1. Ресурс github_repository, план, state, дрифт описания и восстановление.")
r.text("В каталоге создан main.tf с одним ресурсом github_repository; токен передается переменной "
       "окружения и не попадает в файлы [3].")
l2 = r.listing('''resource "github_repository" "lab" {
  name        = "devops-gitops-exam"
  description = "Managed by Terraform"
  visibility  = "public"
  auto_init   = true
  has_issues  = true
}

output "repository_url" {
  value = github_repository.lab.html_url
}''', "Ресурс github_repository.lab в main.tf")
r.text(f"Ресурс приведен {r.ref.on_listing(l2)}: публичный репозиторий с начальным коммитом README "
       "на ветке main и включенными Issues.")
r.text("Проверка конфигурации прошла по порядку: terraform fmt не нашел отклонений, validate "
       "вернул Success, план зафиксировал одно добавление. Сохраненный план применен командой "
       "terraform apply lab.tfplan; повторное планирование показало отсутствие изменений.")
f3 = r.figure("kr4/3.png", "fmt, validate, план на одно добавление и содержимое плана")
r.text(f"Проверка конфигурации показана {r.ref.on_figure(f3)}: план Plan: 1 to add содержит ресурс "
       "github_repository.lab с параметрами имени, описания и видимостью public.")
f4 = r.figure("kr4/4.png", "Apply плана, state list и повторный план без изменений")
r.text(f"Создание репозитория показано {r.ref.on_figure(f4)}: Apply complete вернул 1 added, "
       "terraform state list содержит единственный адрес github_repository.lab, повторный план "
       "ответил No changes, конфигурация и инфраструктура совпадают.")
r.text("Репозиторий https://github.com/vladcheck/devops-gitops-exam создан Terraform с начальным "
       "коммитом d11dd7d «Initial commit», ветка main, вкладка Issues доступна [2].")
f5 = r.figure("kr4/5.png", "Репозиторий devops-gitops-exam: public, main, README, Issues")
r.text(f"Созданный репозиторий показан {r.ref.on_figure(f5)}: описание Managed by Terraform в "
       "панели About задано Terraform, README получен от auto_init, видимость public.")
r.text("Дрифт внесен вручную в интерфейсе GitHub: описание в панели About заменено на "
       "«Manual change», файлы HCL при этом не менялись [1].")
f6 = r.figure("kr4/6.png", "Дрифт: описание Manual change против README от Terraform")
r.text(f"Ручное изменение показано {r.ref.on_figure(f6)}: панель About содержит Manual change, "
       "начальное содержимое README остается без изменений, состояние GitHub расходится с HCL.")
r.text("Обнаружение дрифта выполнено командой terraform plan -detailed-exitcode. План показал "
       "одну операцию изменения и вернул код 2, после применения сохраненного плана описание "
       "восстановлено, повторный план вернул код 0. Смысл кодов возврата сведен в таблицу 2 [2].")
t2 = r.table([
    ["Код plan -detailed-exitcode", "Значение"],
    ["0", "Изменений нет, инфраструктура совпадает с конфигурацией"],
    ["1", "Ошибка выполнения планирования"],
    ["2", "План содержит изменения, инфраструктура расходится с конфигурацией"],
], caption="Коды возврата plan -detailed-exitcode")
r.text(f"Коды возврата перечислены {r.ref.in_table(t2)}; код 2 здесь означал ровно одно поле "
       "description без пересоздания ресурса.")
f7 = r.figure("kr4/7.png", "План с кодом 2, применение и повторный план с кодом 0")
r.text(f"Цикл дрифта показан {r.ref.on_figure(f7)}: строка description = \"Manual change\" -> "
       "\"Managed by Terraform\", код 2, Apply complete с одним изменением, затем No changes и "
       "код 0. State не удалялся, репозиторий не пересоздавался.")

r.h1("3 Задание 2. GitOps-деплой")
r.task("Задание 2. Перенос манифестов, Application exam-web, развертывание через Argo CD.")
r.text("Репозиторий склонирован, автор коммитов настроен на адрес GitHub noreply. Из работы № 15 "
       "перенесены только k8s/deployment.yml, k8s/service.yml и argocd/application.yml; HCL и "
       "state в репозиторий приложения не копировались. В Deployment установлены replicas: 1 и "
       "APP_VERSION: \"1.0.0\", имя demo-web, контейнер web, образ, метки, пробы и лимиты "
       "сохранены; Service остался без изменений.")
l3 = r.listing('''apiVersion: apps/v1
kind: Deployment
metadata:
  name: demo-web
spec:
  replicas: 1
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
              memory: "128Mi"''', "Deployment k8s/deployment.yml на момент развертывания")
r.text(f"Deployment приведен {r.ref.on_listing(l3)}.")
l4 = r.listing('''apiVersion: v1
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
      targetPort: 80''', "Service k8s/service.yml")
r.text(f"Service приведен {r.ref.on_listing(l4)}: ClusterIP выбирает Pod по метке app.")
l5 = r.listing('''apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: exam-web
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/vladcheck/devops-gitops-exam.git
    targetRevision: main
    path: k8s
  destination:
    server: https://kubernetes.default.svc
    namespace: devops16
  syncPolicy:
    automated:
      prune: false
      selfHeal: true''', "Application argocd/application.yml")
r.text(f"Application приведен {r.ref.on_listing(l5)}: источник новый репозиторий, ветка main, "
       "путь k8s, назначение namespace devops16, автоматическая синхронизация с самовосстановле"
       "нием и prune: false [4]. Сам Application размещается в namespace argocd.")
r.text("Коммит c98c6ae «feat: define demo deployment and service» отправлен в main напрямую: "
       "для нового индивидуального репозитория прямой push разрешен.")
f8 = r.figure("kr4/8.png", "Перенос манифестов, коммит и push, SHA c98c6ae")
r.text(f"Отправка манифестов показана {r.ref.on_figure(f8)}: три файла по каталогам, автор с "
       "noreply-адресом, push d11dd7d..c98c6ae, команда rev-parse вернула полный SHA исходного "
       "коммита c98c6ae42b23ba26c368e6face6fee1960f00a4.")
r.text("Namespace devops16 создан командой kubectl create namespace. Манифесты приложения "
       "проверены серверной сухой прогонкой и не применялись вручную: Deployment и Service "
       "создает Argo CD из Git. В argocd применен только файл application.yml.")
f9 = r.figure("kr4/9.png", "Argo CD: exam-web Synced и Healthy, дерево ресурсов")
r.text(f"Развертывание показано {r.ref.on_figure(f9)}: статусы Healthy и Synced to main "
       "(c98c6ae), дерево содержит Service, Deployment, ReplicaSet и Pod в namespace devops16, "
       "автосинхронизация включена.")
f10 = r.figure("kr4/10.png", "Ресурсы devops16, REVISION и HTTP-ответ приложения версии 1.0.0")
r.text(f"Готовое приложение показано {r.ref.on_figure(f10)}: Deployment 1/1, Pod "
       "demo-web-565464748f-xdmv9 Running, Service ClusterIP, REVISION совпадает с отправленным "
       "SHA, запрос через Service вернул версию 1.0.0. На появление метрик отведена минута, "
       "в это время настраивались панели Grafana.")

r.h1("4 Задание 3. Мониторинг и выпуск новой версии")
r.task("Задание 3. Дашборд из двух панелей, версия 1.2.0-valekzhanin, самовосстановление.")
r.text("В Grafana создан дашборд DevOps exam с двумя панелями Time series, источник Prometheus. "
       "Запросы составлены по правилам работы № 14: фильтры по job, namespace и container, "
       "группировка суммированием по Pod, легенда {{pod}}. Диапазон последних 15 минут, "
       "обновление каждые 15 секунд [4, 7].")
l6 = r.listing('''# панель CPU, единица Percent (0-100)
sum by (pod) (rate(container_cpu_usage_seconds_total{job="kubelet",namespace="devops16",container="web"}[1m])) * 100

# панель RAM, единица МиБ
sum by (pod) (container_memory_working_set_bytes{job="kubelet",namespace="devops16",container="web"}) / 1024 / 1024''',
       "Запросы PromQL панелей CPU и RAM")
r.text(f"Запросы панелей приведены {r.ref.on_listing(l6)}. Загрузка процессора считается через "
       "rate за минуту и выражается в процентах одного ядра, память рабочего набора делится на "
       "1024 в степени 2 и выражается в МиБ; rate для памяти не требуется, поскольку это "
       "мгновенная величина [4]. Экспорт дашборда сохранен в файл dashboard.json и приложен к "
       "отчету.")
f11 = r.figure("kr4/11.png", "Дашборд до обновления: серия исходного Pod на обеих панелях")
r.text(f"Исходное состояние показано {r.ref.on_figure(f11)}: обе панели получают серию "
       "demo-web-565464748f-xdmv9, для rate накопилось достаточно измерений, низкая загрузка "
       "процессора допустима.")
r.text("В Git изменены только два параметра Deployment: версия 1.2.0-valekzhanin и replicas: 2. "
       "Коммит aa92256 отправлен в main, кнопка Sync не нажималась.")
f12 = r.figure("kr4/12.png", "Diff двух параметров, коммит и push, SHA aa92256")
r.text(f"Изменение версии показано {r.ref.on_figure(f12)}: diff содержит replicas 1 -> 2 и "
       "APP_VERSION 1.0.0 -> 1.2.0-valekzhanin, push c98c6ae..aa92256, rev-parse вернул SHA "
       "aa9225650ab580676d6351de9a2b70cc39195080.")
r.text("Argo CD обнаружил изменение и выполнил синхронизацию автоматически в пределах трех "
       "минут; ожидание нового ReplicaSet заняло еще около минуты [4].")
f13 = r.figure("kr4/13.png", "REVISION равен HEAD, новый ReplicaSet 2/2, ответ приложения версии 1.2.0-valekzhanin")
r.text(f"Выпуск версии показан {r.ref.on_figure(f13)}: SHA из Git и REVISION Argo CD совпадают "
       "посимвольно, прежний ReplicaSet остановлен на нуле, новый demo-web-58695dd7d7 держит два "
       "готовых Pod, запрос через Service вернул версию 1.2.0-valekzhanin.")
f14 = r.figure("kr4/14.png", "Дашборд после обновления: две новые серии и исторический участок")
r.text(f"Обновление метрик показано {r.ref.on_figure(f14)}: на обеих панелях появились серии "
       "demo-web-58695dd7d7-7jd6g и demo-web-58695dd7d7-qlsvn с моментами запуска Pod, прежняя "
       "серия xdmv9 осталась на историческом участке графика, имена серий совпадают с выводом "
       "kubectl. Рост процессора вдвое не требуется, переходные точки затухают сами.")
r.text("Эксперимент с самовосстановлением: без изменения Git Deployment масштабирован вручную "
       "до одной реплики. Политика selfHeal сравнила живое состояние с Git и вернула replicas: 2 "
       "без нажатия Sync и без ручного отката [4].")
f15 = r.figure("kr4/15.png", "Ручное масштабирование до 1/1 и восстановление 2/2 за четыре секунды")
r.text(f"Самовосстановление показано {r.ref.on_figure(f15)}: после scale до одной реплики цикл "
       "наблюдения с шагом две секунды зафиксировал 1/1 в 22:21:16 и 2/2 уже в 22:21:18, "
       "контроллер реагирует на событие кластера быстрее опроса Git.")
f16 = r.figure("kr4/16.png", "Финал: 2/2, Synced Healthy, прежний SHA, чистое рабочее дерево")
r.text(f"Итог эксперимента показан {r.ref.on_figure(f16)}: Deployment снова 2/2, приложение "
       "Synced Healthy на прежнем SHA aa9225650ab580676d6351de9a2b70cc39195080, HTTP-ответ "
       "с версией 1.2.0-valekzhanin, rev-parse не изменился, рабочее дерево чисто. Ручное "
       "масштабирование отменилось, потому что spec вернулся к состоянию из Git, а Git остался "
       "единственным источником желаемого состояния.")

r.h1("5 Хронометраж")
r.text("Фактическая продолжительность этапов зафиксирована по журналу сессии; план взят из "
       "методических указаний [1].")
t3 = r.table([
    ["Этап", "Содержание", "План, мин", "Факт, мин"],
    ["1", "Проверка допуска", "5", "8"],
    ["2", "Задание 1. Репозиторий средствами Terraform", "10", "35"],
    ["3", "Задание 2. GitOps-деплой", "10", "20"],
    ["4", "Задание 3. Мониторинг и выпуск новой версии", "15", "20"],
    ["5", "Итоговый контроль, резерв", "5", "10"],
    ["", "Итого", "45", "93"],
], caption="Плановое и фактическое время этапов")
r.text(f"Хронометраж приведен {r.ref.in_table(t3)}. Фактическое время задания 1 выше плана "
       "из-за подготовки окружения и повторной фиксации кодов возврата; остальные этапы уложились "
       "в оценку методических указаний.")

r.h1("6 Ссылка на репозиторий")
r.text("Репозиторий контрольной работы создан Terraform и содержит три манифеста приложения, "
       "история включает исходный коммит развертывания и коммит выпуска версии.")
r.link("https://github.com/vladcheck/devops-gitops-exam", "Репозиторий devops-gitops-exam")
r.text("SHA двух версий: развертывание 1.0.0 выполнено коммитом c98c6ae42b23ba26c368e6face6fee1960f00a4, "
       "выпуск 1.2.0-valekzhanin выполнен коммитом aa9225650ab580676d6351de9a2b70cc39195080. "
       "Токены, пароли и kubeconfig в репозиторий не попадали: файл .gitignore закрывает state, "
       "планы и tfvars.")

r.h1("7 Ответы на контрольные вопросы")
r.text("Методические указания выносят на защиту два вопроса из десяти, приведённых "
       "в задании. Ниже даны ответы на все десять по материалам контрольной работы.")
cqa = [
    ("Зачем Terraform нужен state? Что означают коды возврата 0, 1 и 2 у plan "
     "-detailed-exitcode?",
     "State хранит соответствие адресов ресурсов из HCL реальным объектам "
     "GitHub. Перед каждым планом Terraform обновляет его данными API "
     "и сравнивает с конфигурацией. Код ноль означает отсутствие изменений, "
     "единица сообщает об ошибке, двойка показывает запланированные "
     "изменения. В контрольной работе дрифт дал код два, а восстановление "
     "вернуло ноль."),
    ("Почему ручное изменение описания обнаружилось без изменения HCL? "
     "Почему коммит Git сам по себе не служит state?",
     "Plan начинается с этапа refresh: Terraform заново запрашивает состояние "
     "ресурсов у GitHub и сверяет его с state и конфигурацией. Описание "
     "репозитория менялось в веб-интерфейсе, поэтому расхождение нашлось "
     "при чтении API, а не в файлах. Коммит хранит только текст манифестов "
     "и не знает, какие объекты созданы и под какими идентификаторами. Эту "
     "связь держит state, поэтому история коммитов его не заменяет."),
    ("Чем отличаются Terraform apply и автоматическая синхронизация Argo CD?",
     "Apply исполняет заранее посчитанный план и записывает новый state "
     "после применения. Синхронизация Argo CD сравнивает живой кластер "
     "с манифестами из Git и приводит кластер к ним. Первый инструмент "
     "управляет ресурсами аккаунта, второй следит за ресурсами внутри "
     "кластера. В работе Terraform создал репозиторий, а Argo CD развернул "
     "из него приложение."),
    ("Чем auto-sync отличается от self-heal? Почему ручное масштабирование "
     "до одной реплики отменилось?",
     "Auto-sync переносит в кластер новые коммиты, когда они появляются "
     "в Git. Self-heal откатывает изменения, сделанные в кластере в обход "
     "репозитория. Команда scale изменила только живой объект Deployment, "
     "а манифест остался с двумя репликами. Контроллер нашёл расхождение "
     "и вернул две реплики без нового коммита и без кнопки Sync."),
    ("Почему после изменения версии появились новые Pod, но имя Service "
     "сохранилось?",
     "Новый шаблон пода создал очередной ReplicaSet, который заменил старые "
     "экземпляры по схеме RollingUpdate. Селектор Service не менялся, метки "
     "новых подов ему по-прежнему соответствуют. Service смотрит на метки, "
     "а не на имена подов, поэтому трафик плавно перешёл на новые "
     "экземпляры, и его имя осталось прежним."),
    ("Что означают Synced и Healthy? Может ли приложение быть Synced при "
     "ImagePullBackOff?",
     "Synced означает совпадение живого состояния кластера с манифестами "
     "из Git, а Healthy оценивает работоспособность по пробам и событиям. "
     "Если манифест указывает на несуществующий тег образа, Argo CD применит "
     "его корректно и сохранит статус Synced, однако приложение получит "
     "Degraded: поды встанут в ImagePullBackOff. Исправление в такой ситуации "
     "делается коммитом отката в Git, а старые экземпляры продолжают "
     "отвечать на запросы, пока идёт сбой."),
    ("Почему CPU вычисляется через rate, а RAM без него? Что означает сто "
     "процентов загрузки на панели CPU?",
     "Метрика CPU копит секунды процессорного времени и растёт монотонно, "
     "поэтому rate переводит прирост в скорость за минуту. Память измеряется "
     "мгновенным значением рабочего набора, и самой величины в мебибайтах "
     "достаточно. Сто процентов на панели означают одно полностью занятое "
     "ядро, а при нескольких ядрах панель показывает и большие значения."),
    ("Что означает значение up, равное единице? Почему это ещё не доказывает "
     "наличие метрик приложения или доступность его HTTP-интерфейса?",
     "Единица в метрике up означает, что последний опрос kubelet прошёл "
     "успешно. Успешный опрос гарантирует только доступность страницы метрик "
     "самого узла. Нужные серии по подам приложения появляются позже, после "
     "обнаружения контейнеров, а HTTP-интерфейс пода эта метрика "
     "не проверяет."),
    ("Почему метрики VM из ПР № 14 не подходят для наблюдения за локальным "
     "кластером k3d?",
     "Стек ПР14 собирал метрики виртуальной машины и контейнеров Docker "
     "через Node Exporter и cAdvisor. Узел k3d сам живёт в одном контейнере, "
     "поэтому cAdvisor видит весь кластер как единый контейнер и отдельные "
     "поды внутри него не различает. Метрики подов отдаёт kubelet, поэтому "
     "мониторинг КР4 подключён к нему через API Kubernetes."),
    ("Почему в запросах требуется фильтр namespace и группировка по Pod?",
     "Kubelet отдаёт метрики всех контейнеров кластера, включая системные "
     "namespace. Без фильтра по namespace на панели появились бы сотни "
     "посторонних серий. Группировка sum by (pod) собирает контейнеры одного "
     "пода в одну линию с легендой по имени пода. На графике остаются только "
     "поды приложения devops16, и имена серий совпадают с выводом kubectl."),
]
for qi, (cq, ca) in enumerate(cqa, 1):
    r.text(f"Вопрос {qi}. {cq}", bold=True)
    r.text(ca)

r.h1("Заключение", center=True)
r.numbered([
    "Репозиторий devops-gitops-exam создан ресурсом github_repository: план содержал одно добавление, state хранит один адрес, повторный план вернул No changes.",
    "Дрифт описания обнаружен без изменения HCL: plan -detailed-exitcode вернул код 2 на единственное поле description, применение плана восстановило значение и вернуло код 0.",
    "Argo CD развернул приложение из нового репозитория в namespace devops16 без ручного apply: REVISION совпал с SHA c98c6ae, запрос через Service вернул версию 1.0.0.",
    "Выпуск 1.2.0-valekzhanin выполнен изменением двух параметров Deployment в Git: новый ReplicaSet поднял два Pod, серии новых Pod появились на обеих панелях дашборда, прежняя серия сохранилась на историческом участке.",
    "Ручное масштабирование до одной реплики отменено политикой selfHeal за четыре секунды при неизменном SHA, что подтверждает Git как единственный источник желаемого состояния.",
    "Метрики читаются с kubelet через API-прокси с токеном ServiceAccount и фильтруются до двух метрик контейнера web, дашборд экспортирован в dashboard.json и приложен к отчету.",
])

r.bib.references()

r.save("ИД КР №4.docx")
