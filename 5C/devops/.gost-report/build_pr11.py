from gost_report import Report, TitleConfig, MIREA_PROFILE
import gost_report

gost_report._TITLE_TOP_GAP = 4
gost_report._TITLE_MID_GAP = 2

r = Report(TitleConfig(
    work_type="Практическое занятие",
    work_number="№11",
    topic="Управление конфигурациями. Ansible, роли, идемпотентность, автоматический деплой",
    discipline="Инструменты девопс",
    student_name="Валекжанин В.С.",
    student_group="ЭФБО-04-24",
    year="2026",
), profile=MIREA_PROFILE)

r.toc_static([
    (1, "Введение", 3),
    (1, "1 Подготовка узлов и структура проекта", 5),
    (1, "2 Роли base и ssh", 9),
    (1, "3 Роли nginx и app", 13),
    (1, "4 Bootstrap, деплой и идемпотентность", 16),
    (1, "5 Инциденты: drift и недоступная версия образа", 21),
    (1, "6 Аудит verify.yml и условия сдачи", 26),
    (1, "7 Ответы на контрольные вопросы", 32),
    (1, "Заключение", 36),
    (1, "Список использованных источников", 37),
])

r.bib.add("metod", type="web",
          authors=["Гиматдинов Д.М."],
          title="DEV_11. Управление конфигурациями. Ansible, роли, идемпотентность, автоматический деплой: методические указания к практическим занятиям",
          url="https://gitverse.ru/dgimatdinov/DevOps_2026/content/master/DEV_11.md",
          accessed="02.12.2026")
r.bib.add("ansible-start", type="web",
          authors=["Ansible"],
          title="Getting Started",
          url="https://docs.ansible.com/projects/ansible/latest/getting_started/",
          accessed="02.12.2026")
r.bib.add("ansible-inventory", type="web",
          authors=["Ansible"],
          title="Using inventory",
          url="https://docs.ansible.com/projects/ansible/latest/inventory_guide/intro_inventory.html",
          accessed="02.12.2026")
r.bib.add("ansible-handlers", type="web",
          authors=["Ansible"],
          title="Error handling in playbooks: handlers and failure",
          url="https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_error_handling.html",
          accessed="02.12.2026")
r.bib.add("ansible-connections", type="web",
          authors=["Ansible"],
          title="Connection methods and details: passwords and sshpass",
          url="https://docs.ansible.com/projects/ansible/latest/inventory_guide/connection_details.html",
          accessed="02.12.2026")
r.bib.add("deb822", type="web",
          authors=["Ansible"],
          title="ansible.builtin.deb822_repository module",
          url="https://docs.ansible.com/projects/ansible/latest/collections/ansible/builtin/deb822_repository_module.html",
          accessed="02.12.2026")
r.bib.add("authorized-key", type="web",
          authors=["Ansible"],
          title="ansible.posix.authorized_key module",
          url="https://docs.ansible.com/projects/ansible/latest/collections/ansible/posix/authorized_key_module.html",
          accessed="02.12.2026")
r.bib.add("ufw", type="web",
          authors=["Ansible"],
          title="community.general.ufw module",
          url="https://docs.ansible.com/projects/ansible/latest/collections/community/general/ufw_module.html",
          accessed="02.12.2026")
r.bib.add("docker-image", type="web",
          authors=["Ansible"],
          title="community.docker.docker_image module",
          url="https://docs.ansible.com/projects/ansible/latest/collections/community/docker/docker_image_module.html",
          accessed="02.12.2026")
r.bib.add("docker-container", type="web",
          authors=["Ansible"],
          title="community.docker.docker_container module",
          url="https://docs.ansible.com/projects/ansible/latest/collections/community/docker/docker_container_module.html",
          accessed="02.12.2026")
r.bib.add("docker-install", type="web",
          authors=["Docker"],
          title="Install Docker Engine on Ubuntu",
          url="https://docs.docker.com/engine/install/ubuntu/",
          accessed="02.12.2026")
r.bib.add("nginx-proxy", type="web",
          authors=["Nginx"],
          title="Module ngx_http_proxy_module",
          url="https://nginx.org/ru/docs/http/ngx_http_proxy_module.html",
          accessed="02.12.2026")
r.bib.add("docker-firewall", type="web",
          authors=["Docker"],
          title="Packet filtering and firewalls",
          url="https://docs.docker.com/engine/network/packet-filtering-firewalls/",
          accessed="02.12.2026")

r.h1("Введение", center=True)
r.text("Цель работы: сформировать навыки воспроизводимой настройки удалённого сервера "
       "и развёртывания контейнеризированного приложения средствами Ansible.")
r.text("Задачи работы по методическим указаниям [1]:")
r.bullet([
    "настроить inventory и безопасный переход от первичного доступа по паролю "
    "к последующим запускам по SSH-ключу;",
    "реализовать роли base, ssh, nginx и app с разделением обязанностей;",
    "установить Docker Engine из официального репозитория, настроить Nginx как "
    "reverse proxy и запустить образ GHCR по полному SHA;",
    "проверить идемпотентность повторным запуском без изменений;",
    "обнаружить и устранить ручное расхождение конфигурации;",
    "исследовать поведение плейбука при недоступной новой версии образа.",
])
r.text("Ansible работает по модели push: управляющий узел читает inventory, "
       "подключается к управляемым узлам по SSH и выполняет модули на самом узле; "
       "постоянный агент на управляемом узле не нужен, достаточно Python и SSH [2]. "
       "Схема узлов работы: управляющий узел, хостовая macOS с Ansible и sshpass; "
       "управляемый узел, VM с Ubuntu Server 24.04 arm64 по адресу 192.168.252.3, "
       "порт 22. Первичный доступ, пользователь student по паролю; последующий, "
       "пользователь devops по ключу ~/.ssh/devops_vm из работы № 5.")
r.text("В методических указаниях управляемый узел возвращается к снимку чистой "
       "установки VirtualBox. В среде курса VM работает в Multipass, и роль чистой "
       "установки выполняет свежий экземпляр devops-vm-pr11 из образа Ubuntu "
       "Server 24.04: пользователь student создан при подготовке, парольная "
       "аутентификация на этом этапе включена, NAT-проброс портов не требуется, "
       "подключение идёт напрямую по адресу экземпляра. Развёртываемое приложение "
       "не собирается на сервере: плейбук загружает публичный образ "
       "ghcr.io/vladcheck/devops-ci-app, выпущенный конвейером работы № 10, "
       "по тегу полного SHA коммита 84135cae1b4c60743ed9b788f06e87a4d10867c8. "
       "Проект размещён в репозитории devops-course-2026 на ветке feature/ansible.")

r.h1("1 Подготовка узлов и структура проекта")
r.task("Задание 1. Проект, inventory и переменные.")
r.text("Управляющий узел подготовлен до запусков: Ansible с ansible-core 2.22.0 "
       "и sshpass 1.06 установлены через Homebrew, формула sshpass берётся из "
       "стороннего tap, потому что в основном репозитории Homebrew её нет [13]. "
       "Для модулей работы нужны коллекции ansible.posix, community.docker и "
       "community.general, их версии закреплены в requirements.yml и установлены "
       "командой ansible-galaxy collection install. При установке подтянулась "
       "зависимость community.library_inventory_filtering_v1 1.1.5.")
l1 = r.listing('''---
collections:
  - name: ansible.posix
    version: "1.6.2"
  - name: community.docker
    version: "4.5.0"
  - name: community.general
    version: "9.5.0"''', "Состав коллекций ansible/requirements.yml")
r.text(f"Состав коллекций приведён {r.ref.on_listing(l1)}. Коллекция "
       "community.docker начиная с версии 3 не использует Docker SDK for Python: "
       "её модули обращаются к Docker API через клиент, встроенный в коллекцию, "
       "поэтому на VM требуется только библиотека requests, пакет python3-requests, "
       "а установка зависимостей на управляющий узел недостаточна [1].")
r.text("Управляемый узел подготовлен как чистая установка: обновлены пакеты, "
       "создан пользователь student в группе sudo, включена парольная "
       "аутентификация SSH на порту 22, ключ хоста принят при первой проверке "
       "подключения ssh student@192.168.252.3. Ответственность ролей разделена "
        "так, как показано в таблице 1.")
t1 = r.table([
    ["Роль", "Ответственность"],
    ["base", "Проверка ОС, базовые пакеты, официальный репозиторий Docker, служба Docker"],
    ["ssh", "Пользователь devops, SSH-ключ, sudo, hardening SSH, UFW"],
    ["nginx", "Пакет Nginx, reverse proxy, активация ресурса, проверка конфигурации"],
    ["app", "Загрузка образа, контейнер, проверка /health"],
], caption="Роли проекта и их ответственность")
r.text(f"Порядок ролей в плейбуке отражён {r.ref.in_table(t1)}: Docker "
       "и зависимости появляются до контейнера, пользователь и ключ до отключения "
       "парольной аутентификации, reverse proxy до внешней проверки [1].")
f1 = r.figure("pr11/1.png", "Структура проекта ansible, inventory и переменные")
r.text(f"Структура проекта показана {r.ref.on_figure(f1)}: каталоги inventory, "
       "group_vars и roles с четырьмя ролями; рядом видны оба inventory без "
       "паролей и переменные app_image и app_tag с полным SHA. Проект закоммичен "
       "в ветку feature/ansible до первого запуска, коммит a9c8818.")
l2 = r.listing('''[vm]
devops-vm ansible_host=192.168.252.3 ansible_port=22 ansible_user=student''',
       "Первичный inventory inventory/bootstrap.ini")
l3 = r.listing('''[vm]
devops-vm ansible_host=192.168.252.3 ansible_port=22 ansible_user=devops ansible_private_key_file=~/.ssh/devops_vm''',
       "Основной inventory inventory/prod.ini")
r.text(f"Первичный inventory приведён {r.ref.on_listing(l2)}, основной "
       f"{r.ref.on_listing(l3)}. Оба описывают один узел группы vm: bootstrap "
       "подключается от student на порт 22 и используется только один раз, "
       "prod от devops по ключу. Инвентарь сопоставляет логическое имя узла "
       "параметрам подключения [3].")
l4 = r.listing('''---
app_image: "ghcr.io/vladcheck/devops-ci-app"
app_tag: "84135cae1b4c60743ed9b788f06e87a4d10867c8"
app_container_name: "devops-ci-app"
app_host_port: 5000
app_internal_port: 5000''', "Переменные group_vars/all.yml")
r.text(f"Переменные приведены {r.ref.on_listing(l4)}. Версия образа вынесена "
       "в переменную app_tag: новая версия приложения меняется одним значением "
       "без правки ролей, плейбук не содержит SHA внутри роли [1].")
l5 = r.listing('''[defaults]
inventory = inventory/prod.ini
retry_files_enabled = False
host_key_checking = True
force_handlers = True
timeout = 15

[ssh_connection]
pipelining = True''', "Конфигурация ansible/ansible.cfg")
r.text(f"Конфигурация приведена {r.ref.on_listing(l5)}. Файл рассчитан на запуск "
       "из каталога ansible: без явной опции -i плейбук берёт prod.ini из "
       "ansible.cfg. Параметр force_handlers = True гарантирует, что уведомлённые "
       "handlers SSH и Nginx выполнятся даже при отказе более поздней задачи [4].")
l6 = r.listing('''---
- name: Configure and deploy devops VM
  hosts: vm
  become: true
  roles:
    - base
    - ssh
    - nginx
    - app''', "Плейбук ansible/site.yml")
r.text(f"Плейбук приведён {r.ref.on_listing(l6)}: при become true "
       "административные задачи выполняются через sudo. После первичной настройки учётная "
       "запись devops получает NOPASSWD, и последующие запуски идут без "
       "интерактивного ввода. Переход bootstrap в prod устроен так: первый запуск "
       "подключается от student по паролю, роль ssh устанавливает ключ devops, "
       "sudoers и отключает парольную аутентификацию; все последующие запуски "
       "используют prod.ini и работают без пароля.")

r.h1("2 Роли base и ssh")
r.task("Задание 2. Роли base и ssh.")
l7 = r.listing('''---
- name: Assert supported VM platform
  ansible.builtin.assert:
    that:
      - ansible_distribution == "Ubuntu"
      - ansible_distribution_version is version("24.04", "==")
      - ansible_architecture == "aarch64"
    fail_msg: "Требуется Ubuntu Server 24.04 arm64"

- name: Install base packages and remote module dependencies
  ansible.builtin.apt:
    name:
      - ca-certificates
      - curl
      - gnupg
      - openssh-server
      - ufw
      - python3-debian
      - python3-requests
    state: present
    update_cache: true
    cache_valid_time: 3600

- name: Add Docker official repository
  ansible.builtin.deb822_repository:
    name: docker
    types: [deb]
    uris: https://download.docker.com/linux/ubuntu
    suites: "{{ ansible_distribution_release }}"
    components: [stable]
    signed_by: https://download.docker.com/linux/ubuntu/gpg
    architectures: [arm64]
    state: present
    enabled: true

- name: Install Docker Engine
  ansible.builtin.apt:
    name:
      - docker-ce
      - docker-ce-cli
      - containerd.io
      - docker-buildx-plugin
      - docker-compose-plugin
    state: present
    update_cache: true

- name: Enable Docker service
  ansible.builtin.service:
    name: docker
    state: started
    enabled: true''', "Роль base, ansible/roles/base/tasks/main.yml")
r.text(f"Роль base приведена {r.ref.on_listing(l7)}. Первая задача проверяет "
       "платформу и прерывает работу на неподдерживаемой системе. Пакет "
       "python3-debian нужен модулю deb822_repository, python3-requests, модулям "
       "community.docker на VM для обращения к Docker API; пакет docker.io "
       "не используется, Docker Engine ставится из официального репозитория "
       "с ключом подписи [1, 11]. Две адаптации под среду курса: методичка "
       "проверяет архитектуру x86_64 и задаёт architectures [amd64], управляемый "
       "узел курса arm64, поэтому проверяется aarch64 и репозиторий Docker "
       "объявлен для arm64; образ работы № 10 собран сразу для двух платформ, "
       "поэтому arm64-вариант образа существует.")
l8 = r.listing('''---
- name: Create devops user
  ansible.builtin.user:
    name: devops
    shell: /bin/bash
    groups: sudo
    append: true
    create_home: true

- name: Create SSH directory
  ansible.builtin.file:
    path: /home/devops/.ssh
    state: directory
    owner: devops
    group: devops
    mode: "0700"

- name: Install devops user public key
  ansible.posix.authorized_key:
    user: devops
    state: present
    key: "{{ lookup('file', lookup('env', 'HOME') + '/.ssh/devops_vm.pub') }}"
    manage_dir: false

- name: Allow non-interactive automation sudo
  ansible.builtin.copy:
    content: "devops ALL=(ALL) NOPASSWD:ALL\\n"
    dest: /etc/sudoers.d/devops
    owner: root
    group: root
    mode: "0440"
    validate: "visudo -cf %s"

- name: Harden SSH only after key installation
  ansible.builtin.copy:
    content: |
      PermitRootLogin no
      PasswordAuthentication no
      PubkeyAuthentication yes
      PermitEmptyPasswords no
      AllowUsers student devops ubuntu
      X11Forwarding no
    dest: /etc/ssh/sshd_config.d/00-ansible-hardening.conf
    owner: root
    group: root
    mode: "0644"
    validate: "sshd -t -f %s"
  notify: Restart SSH

- name: Allow management and web ports
  community.general.ufw:
    rule: allow
    port: "{{ item }}"
    proto: tcp
  loop:
    - "22"
    - "80"

- name: Set incoming firewall policy
  community.general.ufw:
    default: deny
    direction: incoming

- name: Set outgoing firewall policy
  community.general.ufw:
    default: allow
    direction: outgoing

- name: Enable firewall
  community.general.ufw:
    state: enabled
    logging: low''', "Роль ssh, ansible/roles/ssh/tasks/main.yml")
r.text(f"Роль ssh приведена {r.ref.on_listing(l8)}. Порядок задач зафиксирован: "
       "сначала пользователь, каталог и открытый ключ, затем sudoers и отключение "
       "паролей; запись user public key выполняет модуль authorized_key, ключ "
       "читается lookup-ом на управляющем узле [8]. Опция validate у задач copy "
       "проверяет содержимое до установки: visudo -cf для sudoers и sshd -t для "
       "конфигурации sshd, битый файл на узел не попадает. Префикс 00- выбран "
       "потому, что файлы из каталога sshd_config.d обрабатываются в "
       "лексикографическом порядке и первое встреченное значение директивы "
       "выигрывает: 00-ansible-hardening.conf читается раньше 50-cloud-init.conf "
       "и 60-cloudimg-settings.conf, поэтому строка PasswordAuthentication no "
       "не будет перебита значениями из более поздних файлов. В AllowUsers "
       "добавлена учётная запись ubuntu: так в среде Multipass работает канал "
       "гипервизора, это аналог резервной консоли, который методичка сохраняет "
       "через пользователя student. UFW получает политику deny incoming, "
       "разрешение портов 22 и 80 и уровень логирования low [9].")
l9 = r.listing('''---
- name: Restart SSH
  ansible.builtin.service:
    name: ssh
    state: restarted''', "Handlers роли ssh, ansible/roles/ssh/handlers/main.yml")
r.text(f"Handlers роли ssh приведён {r.ref.on_listing(l9)}: перезапуск службы "
       "выполняется только при фактическом изменении файла hardening, а не при "
       "каждом запуске плейбука.")

r.h1("3 Роли nginx и app")
r.task("Задание 3. Роли nginx и app.")
l10 = r.listing('''server {
    listen 80 default_server;
    listen [::]:80 default_server;
    server_name _;

    location / {
        proxy_pass http://127.0.0.1:{{ app_host_port }};
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}''', "Шаблон reverse proxy, ansible/roles/nginx/templates/devops-ci-app.conf.j2")
r.text(f"Шаблон reverse proxy приведён {r.ref.on_listing(l10)}: ресурс слушает "
       "порт 80 как default_server и передаёт запросы приложению на "
       "127.0.0.1:5000 с заголовками Host, X-Real-IP, X-Forwarded-For и "
       "X-Forwarded-Proto [12]. Порт подставляется из group_vars, шаблон "
       "остаётся общим при смене переменной.")
l11 = r.listing('''---
- name: Install Nginx
  ansible.builtin.apt:
    name: nginx
    state: present
    update_cache: true
    cache_valid_time: 3600

- name: Configure reverse proxy site
  ansible.builtin.template:
    src: devops-ci-app.conf.j2
    dest: /etc/nginx/sites-available/devops-ci-app
    owner: root
    group: root
    mode: "0644"
  notify: Reload Nginx

- name: Disable default site
  ansible.builtin.file:
    path: /etc/nginx/sites-enabled/default
    state: absent
  notify: Reload Nginx

- name: Enable application site
  ansible.builtin.file:
    dest: /etc/nginx/sites-enabled/devops-ci-app
    src: /etc/nginx/sites-available/devops-ci-app
    state: link
  notify: Reload Nginx

- name: Ensure Nginx service is enabled and started
  ansible.builtin.service:
    name: nginx
    state: started
    enabled: true''', "Роль nginx, ansible/roles/nginx/tasks/main.yml")
r.text(f"Задачи роли nginx приведены {r.ref.on_listing(l11)}: шаблон размещается "
       "в sites-available, ресурс default отключается удалением симлинка, "
       "ресурс приложения включается новым симлинком, все три задачи уведомляют "
       "одно событие Reload Nginx.")
l12 = r.listing('''---
- name: Validate Nginx configuration
  ansible.builtin.command: nginx -t
  changed_when: false
  listen: Reload Nginx

- name: Reload Nginx
  ansible.builtin.service:
    name: nginx
    state: reloaded
  listen: Reload Nginx''', "Handlers роли nginx, ansible/roles/nginx/handlers/main.yml")
r.text(f"Handlers роли nginx приведены {r.ref.on_listing(l12)}: два handler "
       "подписаны на одно событие через listen и выполняются в порядке "
       "объявления. Сначала nginx -t проверяет конфигурацию, reload запускается "
       "только после успешной проверки, сломанный шаблон не перезагружает "
       "службу. Флаг changed_when: false нужен потому, что модуль command всегда "
       "сообщает об изменении, а проверка конфигурации систему не меняет; без "
       "флага каждый прогон показывал бы фиктивное changed. Handlers выполняются "
       "в конце play, после роли app; health-check это не мешает, потому что "
       "задача uri обращается к контейнеру напрямую, минуя Nginx.")
l13 = r.listing('''---
- name: Allow devops to inspect Docker
  ansible.builtin.user:
    name: devops
    groups: docker
    append: true

- name: Pull reviewed application image
  community.docker.docker_image:
    name: "{{ app_image }}"
    tag: "{{ app_tag }}"
    source: pull
    state: present

- name: Run application container
  community.docker.docker_container:
    name: "{{ app_container_name }}"
    image: "{{ app_image }}:{{ app_tag }}"
    state: started
    restart_policy: unless-stopped
    published_ports:
      - "127.0.0.1:{{ app_host_port }}:{{ app_internal_port }}"

- name: Wait for application health
  ansible.builtin.uri:
    url: "http://127.0.0.1:{{ app_host_port }}/health"
    return_content: true
  register: app_health
  retries: 15
  delay: 2
  until: >
    (app_health.status | default(-1)) == 200 and (app_health.json | default({})).get("status") == "ok"''',
       "Роль app, ansible/roles/app/tasks/main.yml")
r.text(f"Роль app приведена {r.ref.on_listing(l13)}. docker_image вызывается без "
       "force_source: при неизменном SHA повторный запуск не загружает образ "
       "заново; docker_container сравнивает существующий контейнер с желаемой "
       "конфигурацией и пересоздаёт его только при расхождении [10, 11]. "
       "Публикация порта задана строкой 127.0.0.1:5000:5000: привязка к loopback "
       "исключает обход Nginx. Docker открывает опубликованные порты собственными "
       "правилами iptables, которые обрабатываются раньше правил UFW, поэтому "
       "при публикации вида 5000:5000 на всех интерфейсах порт был бы доступен "
       "извне несмотря на политику deny incoming; защиту обеспечивает именно "
       "привязка к 127.0.0.1 [14]. Задача uri проверяет ответ /health до 15 раз "
       "с паузой 2 секунды и условием until: код ответа 200 и поле status в JSON "
       "равно ok; плейбук завершается только после готовности приложения.")

r.h1("4 Bootstrap, деплой и идемпотентность")
r.task("Задание 4. Bootstrap, деплой и идемпотентность.")
r.text("Перед первым запуском выполнены проверки синтаксиса и inventory: "
       "ansible-inventory -i inventory/bootstrap.ini --graph и ansible-inventory "
       "--graph показали узел devops-vm в группе vm в обоих случаях, вторая "
       "команда подтвердила, что ansible.cfg подключился и выбрал prod.ini; "
       "ansible-playbook --syntax-check прошёл для обоих inventory без ошибок.")
r.text("Первичный запуск выполнен командой ansible-playbook -i "
       "inventory/bootstrap.ini site.yml --ask-pass --ask-become-pass: пароль "
       "student введён на оба запроса. Первый запуск устанавливает пакеты и "
       "Docker, продолжается несколько минут.")
f2 = r.figure("pr11/2.png", "Первичный запуск: итоговая строка PLAY RECAP")
r.text(f"Итог первичного запуска показан {r.ref.on_figure(f2)}: ok=27, "
       "changed=18, unreachable=0, failed=0. Handlers выполнились в конце play "
       "после роли app: Restart SSH, затем nginx -t, затем Reload Nginx, каждый "
       "только после соответствующего изменения.")
f3 = r.figure("pr11/3.png", "Переход на ключ: whoami, sudo -n true, ansible all -m ping")
r.text(f"Переход на ключ показан {r.ref.on_figure(f3)}: вход devops по ключу "
       "без пароля вернул devops и sudo-ok, команда sudo -n true прошла без "
       "запроса пароля, модуль ping ответил pong для узла группы vm.")
f4 = r.figure("pr11/4.png", "Проверка отказа парольной аутентификации")
r.text(f"Отказ парольного входа показан {r.ref.on_figure(f4)}: попытка "
       "подключиться от student только по паролю завершилась ответом Permission "
       "denied (publickey), сервер предлагает только ключ. Парольная "
       "аутентификация отключена после установки ключа, как требует порядок "
       "задач роли ssh.")
f5 = r.figure("pr11/5.png", "Внешняя проверка цепочки с управляющего узла")
r.text(f"Внешняя цепочка клиент, Nginx, контейнер показана "
       f"{r.ref.on_figure(f5)}: curl http://192.168.252.3/health вернул "
       "{{\"status\": \"ok\"}}, curl корневого маршрута вернул сведения о службе "
       "devops-ci-app с версией 1.0.0 и статусом running.")
f6 = r.figure("pr11/6.png", "Порты, контейнер и UFW на управляемом узле")
r.text(f"Состояние узла показано {r.ref.on_figure(f6)}: ss -tlnp видит порт 80 "
       "nginx на всех интерфейсах, порт 22 sshd и порт 5000 только на "
       "127.0.0.1; docker ps показывает контейнер devops-ci-app из образа с "
       "тегом полного SHA и публикацией 127.0.0.1:5000; ufw status verbose "
       "подтверждает политику deny incoming с разрешениями 22 и 80 [14].")
f7 = r.figure("pr11/7.png", "Повторный запуск: changed=0")
r.text(f"Идемпотентность подтверждена повторным запуском ansible-playbook "
       f"site.yml через prod inventory, {r.ref.on_figure(f7)}: ok=24, changed=0, "
       "failed=0, restart SSH и reload Nginx не вызывались, потому что ни одна "
       "задача не изменила состояние. changed=0 означает, что плейбук выполнился "
       "полностью и заново собрал факты, но фактическое состояние узла уже "
       "совпало с желаемым; это результат сверки, а не пропуск работы [1].")

r.h1("5 Инциденты: drift и недоступная версия образа")
r.task("Задание 5. Drift и неудачная смена версии.")
r.text("Инцидент 1 имитирует ручное вмешательство администратора: на VM удалён "
       "контейнер командой docker rm -f devops-ci-app, в файле ресурса nginx "
       "порт 5000 заменён на 5001, конфигурация проверена и перезагружена. VM "
       "вручную не исправлялась.")
f8 = r.figure("pr11/8.png", "Симптом drift: контейнер удалён, nginx указывает на 5001, curl вернул 502")
r.text(f"Симптом показан {r.ref.on_figure(f8)}: curl -i http://192.168.252.3/health "
       "вернул HTTP/1.1 502 Bad Gateway, контейнер удалён, а Nginx дополнительно "
       "указывает на неверный порт.")
f9 = r.figure("pr11/9.png", "Восстановление плейбуком: changed=3, health ok на VM")
r.text(f"Восстановление выполнено только плейбуком, {r.ref.on_figure(f9)}: "
       "ansible-playbook site.yml вернул ok=26, changed=3, failed=0. Изменения "
       "получили три задачи: Configure reverse proxy site переписала шаблон, "
       "Run application container пересоздала контейнер, handler Reload Nginx "
       "перезагрузил службу после успешного nginx -t. Задача Wait for "
       "application health прошла ещё до reload handlers, потому что обращается "
       "к контейнеру на 127.0.0.1:5000 напрямую. Проверка curl в нижней части "
       "рисунка выполнена сразу после завершения плейбука и вернула 502: запрос "
       "попал в окно плавной перезагрузки, ответ отдал старый воркер ещё с "
       "портом 5001.")
f10 = r.figure("pr11/10.png", "Проверка после завершения reload: 200 и status ok")
r.text(f"Повторная проверка показана {r.ref.on_figure(f10)}: после завершения "
       "перезагрузки воркеров curl вернул 200 с {{\"status\": \"ok\"}} и сведениями "
       "о службе. Drift устранён без ручных правок на VM.")
r.text("Инцидент 2 проверяет поведение при недоступной версии: в group_vars "
       "значение app_tag временно заменено на заведомо несуществующее из сорока "
       "нулей, запуск выполнен командой ansible-playbook site.yml.")
f11 = r.figure("pr11/11.png", "Отказ загрузки образа при несуществующем теге, прежний контейнер работает")
r.text(f"Результат показан {r.ref.on_figure(f11)}: задача Pull reviewed "
       "application image завершилась отказом с ошибкой 404 Client Error и "
       "сообщением failed to resolve reference для тега из сорока нулей, задача "
       "Run application container не выполнялась, PLAY RECAP содержит failed=1. "
       "В той же сессии curl вернул {{\"status\": \"ok\"}}, а docker ps показывает "
       "работающий прежний контейнер из тега 84135cae1b. Красный плейбук не "
       "означает падение сервиса: отказ произошёл на ранней стадии загрузки, "
       "до изменения контейнера [1].")
f12 = r.figure("pr11/12.png", "Возврат к зафиксированному SHA: changed=0 и health 200")
r.text(f"Восстановление показано {r.ref.on_figure(f12)}: файл group_vars "
       "возвращён к зафиксированному значению командой git restore, повторный "
       "запуск вернул ok=24, changed=0, failed=0, curl подтвердил 200. "
       "Сопоставление инцидентов приведено в таблице 2.")
t2 = r.table([
    ["Инцидент", "Первое изменение", "Симптом", "Восстановление"],
    ["Ручной drift", "Удалён контейнер, nginx переведён на порт 5001",
     "502 Bad Gateway", "changed=3: шаблон, контейнер, reload"],
    ["Несуществующий тег", "app_tag заменён на сорок нулей",
     "failed=1 на задаче pull, 404 от реестра", "git restore, повторный запуск changed=0"],
], caption="Сопоставление двух инцидентов")
r.text(f"{r.ref.table(t2, cap=True)} сопоставляет два инцидента: drift ломает сервис и "
       "требует изменений для восстановления, отказ загрузки не трогает "
       "работающий контейнер и устраняется возвратом одной переменной.")

r.h1("6 Аудит verify.yml и условия сдачи")
r.task("Задание для самостоятельной работы. Автоматический аудит результата.")
l14 = r.listing('''---
- name: Verify deployed configuration
  hosts: vm
  become: true
  gather_facts: true
  tasks:
    - name: Check SSH effective configuration
      ansible.builtin.command: sshd -T
      register: sshd_effective
      changed_when: false

    - name: Assert password authentication is disabled
      ansible.builtin.assert:
        that:
          - "'passwordauthentication no' in sshd_effective.stdout"
          - "'permitrootlogin no' in sshd_effective.stdout"

    - name: Read container facts
      community.docker.docker_container_info:
        name: "{{ app_container_name }}"
      register: container_info

    - name: Assert container is running
      ansible.builtin.assert:
        that:
          - container_info.container.State.Running

    - name: Check direct application health
      ansible.builtin.uri:
        url: "http://127.0.0.1:{{ app_host_port }}/health"
      register: direct_health

    - name: Assert health payload
      ansible.builtin.assert:
        that:
          - direct_health.status == 200
          - direct_health.json.status == "ok"''',
       "Read-only аудит ansible/verify.yml")
r.text(f"Аудит приведён {r.ref.on_listing(l14)} и использует тот же prod.ini из "
       "ansible.cfg, ничего не меняя. Отдельный read-only плейбук удобен для "
       "проверки из CI: запуск аудита в конце конвейера отвечает на вопрос, "
       "действительно ли узел находится в описанном состоянии, и не вносит "
       "изменений, которые нельзя различить от drift. Команда sshd -T снабжена "
       "changed_when: false, потому что модуль command всегда сообщает об "
       "изменении, а вывод эффективной конфигурации узел не меняет; без флага "
       "аудит сам получал бы changed=1 и терял бы смысл read-only проверки.")
f13 = r.figure("pr11/13.png", "Первый запуск verify.yml: changed=0")
r.text(f"Первый запуск показан {r.ref.on_figure(f13)}: все три проверки "
       "утверждений прошли, PLAY RECAP содержит ok=7, changed=0, failed=0.")
f14 = r.figure("pr11/14.png", "Второй запуск verify.yml: changed=0")
r.text(f"Второй запуск показан {r.ref.on_figure(f14)}: повторный аудит снова "
       "вернул ok=7, changed=0, failed=0, чтение состояния не меняет узел.")
f15 = r.figure("pr11/15.png", "Negative test: контейнер остановлен, аудит вернул failed=1")
r.text(f"Negative test показан {r.ref.on_figure(f15)}: после ручного docker stop "
       "devops-ci-app аудит завершился отказом на утверждении "
       "container_info.container.State.Running со значением evaluated_to false, "
       "PLAY RECAP содержит failed=1. Аудит обнаруживает остановленный контейнер.")
f16 = r.figure("pr11/16.png", "Восстановление основным плейбуком: changed=1 и health ok")
r.text(f"Восстановление показано {r.ref.on_figure(f16)}: ansible-playbook "
       "site.yml пересоздал контейнер, вернув ok=24, changed=1, failed=0, "
       "curl подтвердил {{\"status\": \"ok\"}}.")
r.text("Документация сервера дополнена разделом Ansible в файле "
       "docs/server-setup.md: в документе курса заняты разделы 10 и 11, новый "
       "раздел добавлен двенадцатым и описывает расположение проекта, узлы, "
       "inventory, учётные записи, роли, адрес образа, SHA, порт, health "
       "endpoint и команды запусков без паролей и закрытых ключей. Проект слит "
       "через Pull Request № 5 из feature/ansible в main.")
f17 = r.figure("pr11/17.png", "Pull Request № 5 слит в main, два коммита проекта")
r.text(f"Слитый Pull Request показан {r.ref.on_figure(f17)}: репозиторий "
       "github.com/vladcheck/devops-course-2026, PR № 5 merged, два коммита "
       "a9c8818 и 65ae507, слияние выполнено merge-коммитом ed41b73f8905.")
r.text("Таблица 3 сверяет каждое условие сдачи из методических указаний "
       "с командой, рисунком или файлом проекта.")
t3 = r.table([
    ["Условие", "Подтверждение"],
    ["Существуют роли base, ssh, nginx, app", "Дерево ansible/roles, рисунок 1"],
    ["Bootstrap выполнен от student, prod работает по ключу",
     "Рисунки 2 и 3: failed=0, whoami, sudo-ok, ping"],
    ["Парольная аутентификация отключена после установки ключа",
     "Рисунок 4: Permission denied (publickey); sshd -T в verify.yml"],
    ["Docker установлен из официального репозитория",
     "deb822_repository в листинге 7, docker ps на рисунке 6"],
    ["Nginx настроен reverse proxy, default site отключён",
     "Листинги 10 и 11, внешний curl на рисунке 5"],
    ["Приложение развёрнуто по полному SHA из GHCR",
     "group_vars в листинге 4, docker ps на рисунке 6"],
    ["Порт 5000 доступен только на loopback",
     "ss -tlnp и published_ports на рисунке 6"],
    ["Повторный site.yml даёт changed=0, failed=0", "Рисунок 7"],
    ["Drift воспроизведён и устранён только плейбуком",
     "502 на рисунке 8, changed=3 и 200 на рисунках 9 и 10"],
    ["Несуществующий тег дал failed pull без остановки прежнего сервиса",
     "Рисунок 11: failed=1 и одновременный health ok"],
    ["verify.yml не меняет состояние и обнаруживает остановленный контейнер",
     "Рисунки 13 и 14, negative test на рисунке 15"],
    ["В репозитории нет закрытого ключа и паролей",
     "inventory в листингах 2 и 3, bootstrap по --ask-pass"],
    ["ansible.cfg содержит force_handlers = True, на VM установлен python3-requests",
     "Листинг 5, роль base в листинге 7"],
], caption="Условия сдачи и их подтверждение")
r.text(f"Все тринадцать условий, перечисленные {r.ref.in_table(t3)}, выполнены. Итоговое "
       "состояние: ветка main репозитория devops-course-2026 на merge-коммите "
       "PR № 5, экземпляр devops-vm-pr11 обслуживает приложение "
       "ghcr.io/vladcheck/devops-ci-app:84135cae1b4c60743ed9b788f06e87a4d10867c8 "
       "через Nginx на порту 80, повторные запуски site.yml и verify.yml дают "
       "changed=0.")

r.h1("7 Ответы на контрольные вопросы")
r.numbered([
    "Постоянный агент не нужен: Ansible по SSH копирует модуль на узел, "
    "выполняет его локальным интерпретатором Python и удаляет его с узла "
    "сразу после работы. Модули выполняются на управляемом узле, управляющий узел "
    "только готовит и запускает их; на узле достаточно Python и SSH-сервера.",
    "bootstrap.ini описывает первичный доступ: пользователь student, порт 22, "
    "пароль по --ask-pass и --ask-become-pass. prod.ini описывает рабочий "
    "доступ: пользователь devops, ключ ~/.ssh/devops_vm, без интерактивного "
    "ввода. Первый запуск интерактивный, потому что ключ ещё не установлен и "
    "sudo для student требует пароль; после роли ssh запуск по ключу идёт "
    "без запросов, поэтому один и тот же плейбук разделяет два режима.",
    "Установка ключа раньше отключения паролей гарантирует, что в момент "
    "блокировки парольной аутентификации рабочий способ входа уже существует. "
    "Обратный порядок рискует оставить узел без доступа по SSH: пароль уже "
    "отключён, ключ ещё не установлен, остаётся только консоль.",
    "NOPASSWD:ALL даёт учётной записи devops полный административный доступ "
    "без второго подтверждения: компрометация ключа равна компрометации узла. "
    "В учебной работе он используется осознанно, потому что повторный запуск "
    "и будущий запуск из CI в КР № 3 должны быть полностью неинтерактивными; "
    "в промышленной среде список команд sudo ограничивают, а ключ защищают "
    "как полноценный root-доступ.",
    "Handler выполняется только при изменении уведомившей его задачи и только "
    "в конце play, обычная задача выполняется при каждом прогоне. Nginx "
    "проверяется перед reload, чтобы не перезагружать службу с битой "
    "конфигурацией: nginx -t в первом handler отбирает ошибку, reload "
    "запускается только после успешной проверки.",
    "changed=0 означает, что плейбук выполнился полностью, пересобрал факты "
    "и не нашёл расхождений между фактическим и желаемым состоянием. Это не "
    "«плейбук не выполнялся»: все задачи отработали и проверили состояние, "
    "ни одна не потребовала изменений.",
    "Специализированные модули сравнивают желаемое описание с фактическим "
    "состоянием и меняют только расхождение, поэтому повторный запуск не "
    "выполняет лишних действий. Безусловные command: docker run и "
    "command: systemctl restart выполняют действие при каждом прогоне: "
    "контейнер пересоздавался бы без нужды, службы перезапускались бы на "
    "каждом запуске, идемпотентность и changed=0 стали бы недостижимы.",
    "Коллекции это код модулей, они устанавливаются на управляющем узле и "
    "оттуда передаются на узел при запуске. Модулям community.docker "
    "нужен Python-клиент обращения к Docker API на самом узле; начиная с "
    "версии 3 коллекция использует встроенный клиент на базе библиотеки "
    "requests, поэтому на VM ставится пакет python3-requests, а Docker SDK "
    "for Python (python3-docker) не требуется.",
    "Тег полного SHA неизменяем и указывает на образ, собранный из "
    "проверенного CI коммита: конфигурация сервера связывается с конкретным "
    "источником. latest перемещается при каждой публикации, поэтому развёрнутая "
    "ранее версия остаётся неизвестной и повторный запуск может незаметно "
    "сменить код приложения.",
    "Задача загрузки образа стоит до задачи контейнера: отказ на "
    "несуществующем теге прервал play раньше любых изменений контейнера, "
    "поэтому прежний контейнер продолжил работать. Хуже был бы обратный "
    "порядок: пересоздание контейнера из образа, которого нет в локальном "
    "кэше, остановило бы работающую версию до успешной загрузки новой.",
    "При drift обнаружены два расхождения: отсутствие контейнера devops-ci-app "
    "и отличие файла ресурса nginx от шаблона (порт 5001). Их устранили задача "
    "Configure reverse proxy site, переписавшая шаблон, задача Run application "
    "container, пересоздавшая контейнер, и handler Reload Nginx, применивший "
    "конфигурацию после успешного nginx -t.",
    "Docker открывает опубликованные порты собственными правилами iptables, "
    "которые обрабатываются раньше правил UFW, поэтому межсетевой экран не "
    "защищает опубликованный порт от внешнего доступа. Привязка "
    "127.0.0.1:5000 закрывает обход Nginx на уровне самой публикации, а UFW "
    "пропускает снаружи только 80 для reverse proxy и 22 для управления.",
    "uri на VM проверяет непосредственный ответ приложения на 127.0.0.1:5000 "
    "и JSON-контракт status=ok. curl с управляющего узла дополнительно "
    "доказывает всю цепочку клиент, Nginx, контейнер: работу reverse proxy, "
    "симлинков ресурса, правила UFW и доступность порта 80 снаружи.",
    "Read-only аудит должен сам давать changed=0, иначе аудит становится "
    "источником изменений: его итог нельзя отличить от реального drift, а "
    "повторные прогоны в CI меняли бы узел. Нулевой changed доказывает, что "
    "проверка только читала состояние.",
    "При запуске из GitHub Actions потребуются секреты: отдельный ключ деплоя "
    "без парольной фразы, отпечаток или сам ключ хоста для проверки known_hosts "
    "и адрес VM; их нельзя выводить в журнал. ansible.cfg уже не содержит "
    "паролей, доступ идёт по ключу через prod.ini; репозиторий с self-hosted "
    "runner делается приватным либо включает обязательное одобрение запусков "
    "для внешних изменений.",
    "Handlers выполняются в конце play, после всех ролей. Если после записи "
    "sshd-конфигурации упадёт задача роли app, по умолчанию уведомлённый "
    "Restart SSH не выполнится: файл уже изменён, при следующем запуске задача "
    "вернёт ok и handler никогда не вызовется, парольный вход останется "
    "включённым при отключающем конфиге на диске. force_handlers = True "
    "заставляет уведомлённые handlers выполниться и при отказе поздних задач.",
    "GitHub-hosted runner работает в облаке и не видит адрес узла в приватном "
    "сегменте хоста: до 192.168.252.3 он не дойдёт. Варианты для КР № 3: "
    "self-hosted runner на хостовой системе, VM в облаке или сетевой туннель "
    "вида Tailscale; GitHub рекомендует self-hosted runner только для "
    "приватных репозиториев либо с обязательным одобрением запусков внешних "
    "изменений.",
    "Docker публикует порты правилами в цепочке iptables, обрабатываемой до "
    "правил UFW: пакет к опубликованному порту попадает в цепочку Docker "
    "раньше, чем в цепочку INPUT с политикой deny, и принимается. Поэтому "
    "публикация на всех интерфейсах открыта извне независимо от UFW, а "
    "защиту даёт привязка публикации к 127.0.0.1.",
])

r.h1("Заключение", center=True)
r.numbered([
    "Собран проект ansible/ с четырьмя ролями, двумя inventory без паролей, "
    "group_vars с адресом образа и полным SHA, ansible.cfg с "
    "force_handlers = True; проект слит в main через Pull Request № 5.",
    "Первичный запуск от student по паролю вернул ok=27, changed=18, "
    "failed=0; переход на ключ подтверждён whoami, sudo-ok и ping, парольный "
    "вход отклоняется ответом Permission denied (publickey).",
    "Повторный запуск через prod inventory вернул ok=24, changed=0, "
    "failed=0: идемпотентность подтверждена, handlers SSH и Nginx при этом "
    "не вызывались.",
    "Ручной drift, удалённый контейнер и правка ресурса nginx с симптомом "
    "502, устранён одним плейбуком: changed=3, последующая проверка вернула "
    "200 со status=ok.",
    "Несуществующий app_tag дал отказ загрузки образа с ошибкой 404 и "
    "failed=1 без остановки прежнего контейнера; возврат переменной восстановил "
    "зелёный запуск с changed=0.",
    "Read-only аудит verify.yml дважды вернул changed=0 и обнаружил "
    "остановленный контейнер в negative test; документация сервера дополнена "
    "разделом Ansible без секретов.",
])

r.bib.references()

r.save("ИД ПР №11.docx")
