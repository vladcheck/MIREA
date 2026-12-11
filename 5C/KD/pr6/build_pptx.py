#!/usr/bin/env python3
"""Доделать ПР6_Презентация_проекта.pptx по замечаниям препода, сохраняя стиль.

Замечания → правки:
1. «слишком кратко, и то и другое, где сами методы» — слайд-свалка «Исследование» разбит
   на: что за ресурс / методы / аудитория / персоны / JTBD / прямые конкуренты /
   косвенные конкуренты / выводы исследования.
2. «Всплывающие окна и вайрфрейм, и дизайн» — попапы отдельно в разделе вайрфрейма
   и отдельным слайдом в разделе итогового дизайна.
3. «Показать все части варфрейма/десктопа, чтобы видно» — десктопные вайрфрейм и дизайн
   нарезаны на крупные части (~875 px на слайд, вдвое крупнее прежнего).
4. «Конкуренты — аудитория, формулировки» — конкретные формулировки из ПР2.

Запуск из 5C/KD/pr6:  uv run --with python-pptx --no-project python build_pptx.py
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

SRC = 'ПР6_Презентация_проекта_v1.pptx'  # нетронутая копия исходника
OUT = 'ПР6_Презентация_проекта.pptx'

RED = RGBColor(0xC2, 0x50, 0x50)     # кикер
RULE = RGBColor(0xE0, 0x70, 0x70)    # красная линейка, полосы
INK = RGBColor(0x1F, 0x1F, 0x1F)     # заголовки/текст
GRAY = RGBColor(0x4A, 0x4A, 0x4A)    # чипы номеров, рамки чипов
MUT = RGBColor(0x6B, 0x6B, 0x6B)     # подписи
BOR = RGBColor(0xD9, 0xD9, 0xD9)     # рамки картинок
CHIP = RGBColor(0xF2, 0xF2, 0xF2)    # фон карточек
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = 'Arial'
IN = Inches

prs = Presentation(SRC)
BLANK = next((l for l in prs.slide_layouts if l.name == 'Blank'), prs.slide_layouts[6])

# ---------- helpers ----------

def next_id(slide):
    ids = [int(sp.get('id')) for sp in slide.shapes._spTree.iter() if sp.get('id')]
    return max(ids) + 1

def _margins(tf_ref=None):
    if tf_ref is not None:
        return dict(ml=tf_ref.margin_left, mr=tf_ref.margin_right,
                    mt=tf_ref.margin_top, mb=tf_ref.margin_bottom)
    return dict(ml=0, mr=0, mt=0, mb=0)

def add_tb(slide, x, y, w, h, paras, margins=None):
    """paras: [(runs, align, space_after_pt, line_spacing)] ;
    runs: [(text, size, bold, color)]"""
    tb = slide.shapes.add_textbox(IN(x), IN(y), IN(w), IN(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    m = margins or _margins()
    tf.margin_left, tf.margin_right = m['ml'], m['mr']
    tf.margin_top, tf.margin_bottom = m['mt'], m['mb']
    first = True
    for runs, align, sp_after, line in paras:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = align
        if sp_after is not None:
            p.space_after = Pt(sp_after)
        if line is not None:
            p.line_spacing = line
        for text, size, bold, color in runs:
            r = p.add_run()
            r.text = text
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.color.rgb = color
    return tb

def add_shape(slide, x, y, w, h, fill=None, line=None, linew_pt=1.0, rounded=False):
    shp = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
        IN(x), IN(y), IN(w), IN(h))
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(linew_pt)
    shp.shadow.inherit = False
    return shp

def shape_text(shp, runs, align=PP_ALIGN.CENTER):
    tf = shp.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = IN(0.05)
    tf.margin_top = tf.margin_bottom = IN(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    for text, size, bold, color in runs:
        r = p.add_run()
        r.text = text
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color

def add_pic(slide, path, x, y, w, h, border=True):
    pic = slide.shapes.add_picture(path, IN(x), IN(y), IN(w), IN(h))
    if border:
        add_shape(slide, x - 0.02, y - 0.02, w + 0.04, h + 0.04,
                  fill=None, line=BOR, linew_pt=1.0)
    return pic

def num_chip(slide, x, y, n):
    add_shape(slide, x, y, 0.36, 0.36, fill=GRAY, rounded=True)
    add_tb(slide, x, y + 0.015, 0.36, 0.33,
           [([(str(n), 14, True, WHITE)], PP_ALIGN.CENTER, 0, 1.0)])

def header(slide, kicker, title, pnum=None):
    """Шапка в стиле существующих слайдов (замер со слайда 2)."""
    add_tb(slide, 0.60, 0.30, 9.00, 0.32,
           [([(kicker, 12, True, RED)], PP_ALIGN.LEFT, 0, 1.0)])
    add_tb(slide, 0.60, 0.58, 11.50, 0.62,
           [([(title, 28, True, INK)], PP_ALIGN.LEFT, 0, 1.0)])
    add_shape(slide, 0.62, 1.24, 1.55, 0.05, fill=RULE)
    if pnum is not None:
        add_tb(slide, 12.35, 7.12, 0.60, 0.30,
               [([(str(pnum), 10, False, MUT)], PP_ALIGN.RIGHT, 0, 1.0)])

def body_tb(slide, x, y, w, h, items, size=14, sp=10):
    """Маркированный список «— …» с жирными вводными (bold до «:» или до « — »)."""
    paras = []
    for it in items:
        if isinstance(it, str):
            runs = [(it, size, False, INK)]
        else:  # (bold_part, rest)
            runs = [(it[0], size, True, INK), (it[1], size, False, INK)]
        paras.append((runs, PP_ALIGN.LEFT, sp, 1.0))
    return add_tb(slide, x, y, w, h, paras)

def card(slide, x, y, w, h, paras, fill=CHIP):
    add_shape(slide, x, y, w, h, fill=fill, rounded=True)
    add_tb(slide, x + 0.25, y + 0.18, w - 0.5, h - 0.36, paras)

def chip_note(slide, y, text, size=13):
    add_shape(slide, 0.60, y, 12.13, 0.62, fill=CHIP, rounded=True)
    add_tb(slide, 0.90, y + 0.15, 11.60, 0.35,
           [([(text, size, False, INK)], PP_ALIGN.LEFT, 0, 1.0)])

# ---------- 1. правки существующих слайдов ----------

def edit_kept():
    s2 = prs.slides[1]  # цель и структура: уточнить этап 2
    for sh in s2.shapes:
        if sh.name == 'TextBox 14':
            sh.text_frame.paragraphs[0].runs[0].text = \
                'Исследование: методы, аудитория, конкуренты'

    s_pop = prs.slides[6]  # попапы: кикер и заголовок раздела вайрфрейма
    for sh in s_pop.shapes:
        if sh.name == 'TextBox 1':
            sh.text_frame.paragraphs[0].runs[0].text = 'ПОПАПЫ · ВАЙРФРЕЙМ'
        elif sh.name == 'TextBox 2':
            sh.text_frame.paragraphs[0].runs[0].text = 'Всплывающие окна: вайрфрейм'

# ---------- 2. новые слайды ----------

def new_slide():
    return prs.slides.add_slide(BLANK)

def slide_resurs():
    s = new_slide()
    header(s, 'ИССЛЕДОВАНИЕ', '«Матпрофи» — что за ресурс', 3)
    body_tb(s, 0.60, 1.55, 6.70, 4.9, [
        '— Авторский образовательный ресурс по высшей математике, работает с 2010 года (автор — Александр Емелин).',
        ('— Продукт: ', 'бесплатные уроки «на пальцах», таблицы и методички + платные услуги: решение задач, контрольные, консультации.'),
        ('— Сильные стороны: ', 'узнаваемый бренд в нише, качественные бесплатные материалы, личный стиль автора.'),
        ('— Проблемы для редизайна: ', 'табличная вёрстка 2010-х, главная — сплошной текст без первого экрана и оффера, нет адаптива.'),
    ])
    add_pic(s, '../pr2/screenshots/mathprofi.png', 7.55, 1.70, 5.15, 3.62)
    add_tb(s, 7.55, 5.42, 5.15, 0.30,
           [([('Главная страница mathprofi.ru сегодня', 11, False, MUT)], PP_ALIGN.CENTER, 0, 1.0)])

def slide_methods():
    s = new_slide()
    header(s, 'ИССЛЕДОВАНИЕ', 'Методы исследования', 4)
    rows = [
        ('Анализ компании и продукта', 'описание ресурса, услуг, сильных и слабых сторон'),
        ('Аудитория в общих чертах', 'возраст, география, доход, ключевые потребности'),
        ('Метод персонажей', '2 персоны: цели, боли и решения на лендинге'),
        ('JTBD (jobs to be done)', '4 сценария «когда → хочет → чтобы» с решениями'),
        ('Сравнительный анализ конкурентов', '6 сайтов: сильные и слабые стороны'),
    ]
    y = 1.60
    for i, (name, desc) in enumerate(rows, 1):
        num_chip(s, 0.70, y, i)
        add_tb(s, 1.25, y - 0.02, 11.40, 0.40,
               [([(name, 15, True, INK)], PP_ALIGN.LEFT, 0, 1.0)])
        add_tb(s, 1.25, y + 0.32, 11.40, 0.35,
               [([(desc, 12.5, False, MUT)], PP_ALIGN.LEFT, 0, 1.0)])
        y += 0.92
    chip_note(s, 6.35,
              'Результат — требования к редизайну: первый экран с оффером, каталог с поиском, прозрачный заказ, блок доверия')

def slide_audience():
    s = new_slide()
    header(s, 'ИССЛЕДОВАНИЕ', 'Аудитория в общих чертах', 5)
    cards = [
        ('Возраст и статус', 'Студенты 17–45 лет: очная, заочная и вечерняя форма обучения, колледжи и вузы.'),
        ('География', 'Вся Россия и страны СНГ, преимущественно города, где расположены вузы.'),
        ('Доход', 'Неоднороден: от студентов без собственного дохода до работающих специалистов со вторым образованием.'),
        ('Ключевая особенность', 'Дефицит времени (работа, семья): нужны быстрые готовые решения, понятные объяснения и помощь в любое время.'),
    ]
    pos = [(0.60, 1.60), (6.75, 1.60), (0.60, 4.30), (6.75, 4.30)]
    for (t, d), (x, y) in zip(cards, pos):
        card(s, x, y, 5.95, 2.45, [
            ([(t, 15, True, INK)], PP_ALIGN.LEFT, 8, 1.0),
            ([(d, 12.5, False, INK)], PP_ALIGN.LEFT, 0, 1.05),
        ])

def slide_personas():
    s = new_slide()
    header(s, 'ИССЛЕДОВАНИЕ', 'Метод персонажей: Дмитрий и Ольга', 6)
    data = [
        ('Дмитрий, 21 год', 'студент 2 курса заочного отделения технического вуза, работает полный рабочий день',
         [('Цель: ', 'сдать зачёт и экзамен, найти разобранные типовые задачи (пределы, производные, интегралы, матрицы) и научиться решать самостоятельно.'),
          ('Боли: ', 'занят весь день на работе, учится только вечером; слабая школьная база; репетитор дорог и недоступен поздним вечером.'),
          ('Решение на лендинге: ', 'первый экран с оффером, каталог тем с поиском, быстрая заявка на консультацию 24/7.')]),
        ('Ольга, 34 года', 'бухгалтер, учится на вечернем отделении экономического вуза, воспитывает ребёнка 6 лет',
         [('Цель: ', 'понять теорию вероятностей и математическую статистику, а не просто списать — предмет нужен для профессии.'),
          ('Боли: ', 'после работы и домашних дел нет сил на длинные лекции; много устаревшей литературы; боится не потянуть программу.'),
          ('Решение на лендинге: ', 'блок «с чего начать» для взрослых, короткие объяснения с примерами, отзывы таких же студентов.')]),
    ]
    for (name, role, rows), x in zip(data, [0.60, 6.75]):
        paras = [([(name, 16, True, INK)], PP_ALIGN.LEFT, 4, 1.0),
                 ([(role, 11.5, False, MUT)], PP_ALIGN.LEFT, 10, 1.0)]
        for lead, rest in rows:
            paras.append(([(lead, 12.5, True, INK), (rest, 12.5, False, INK)],
                          PP_ALIGN.LEFT, 8, 1.05))
        card(s, x, 1.50, 5.95, 5.30, paras)

def slide_jtbd():
    s = new_slide()
    header(s, 'ИССЛЕДОВАНИЕ', 'Сценарии JTBD: когда → хочет → чтобы', 7)
    cards = [
        ('Когда завтра зачёт, а вечером только начал готовиться — ', 'хочет за несколько минут найти разобранный пример нужного типа — ',
         'чтобы выучить алгоритм и сдать зачёт.', 'каталог тем с поиском и типовыми примерами на первом экране.'),
        ('Когда не решается задача из контрольной — ', 'хочет быстро заказать решение у проверенного специалиста — ',
         'чтобы сдать работу в срок.', 'форма заказа с ценой и сроком ответа.'),
        ('Когда разбирается в теме после рабочего дня — ', 'хочет короткое понятное объяснение без лишней теории — ',
         'чтобы освоить материал и применять его на работе.', 'разборы «на пальцах» с пошаговыми примерами.'),
        ('Когда сомневается, подойдёт ли материал — ', 'хочет увидеть отзывы взрослых студентов и данные автора — ',
         'чтобы убедиться в качестве и не тратить время.', 'блок доверия: отзывы и квалификация автора.'),
    ]
    pos = [(0.60, 1.50), (6.75, 1.50), (0.60, 4.30), (6.75, 4.30)]
    for (a, b, c, sol), (x, y) in zip(cards, pos):
        card(s, x, y, 5.95, 2.55, [
            ([(a, 12.5, True, INK), (b, 12.5, False, INK), (c, 12.5, False, INK)],
             PP_ALIGN.LEFT, 8, 1.05),
            ([('На лендинге: ', 12.5, True, RED), (sol, 12.5, False, INK)],
             PP_ALIGN.LEFT, 0, 1.05),
        ])

def _competitors(kicker, title, pnum, entries):
    s = new_slide()
    header(s, kicker, title, pnum)
    xs = [0.60, 4.85, 9.10]
    W = 3.75
    for (img, name, dom, desc, plus, minus), x in zip(entries, xs):
        add_pic(s, img, x, 1.50, W, W * 900 / 1280)
        add_tb(s, x, 4.20, W, 0.30,
               [([(name, 13.5, True, INK)], PP_ALIGN.LEFT, 0, 1.0)])
        add_tb(s, x, 4.48, W, 0.26,
               [([(dom, 11, False, MUT)], PP_ALIGN.LEFT, 0, 1.0)])
        add_tb(s, x, 4.80, W, 2.10, [
            ([(desc, 11.5, False, INK)], PP_ALIGN.LEFT, 5, 1.05),
            ([('Силы: ', 11.5, True, INK), (plus, 11.5, False, INK)], PP_ALIGN.LEFT, 5, 1.05),
            ([('Слабости: ', 11.5, True, RED), (minus, 11.5, False, INK)], PP_ALIGN.LEFT, 0, 1.05),
        ])

def slide_direct():
    _competitors('ИССЛЕДОВАНИЕ', 'Прямые конкуренты', 8, [
        ('../pr2/screenshots/matburo.png', 'МатБюро', 'matburo.ru',
         'Помощь студентам с 2006 года: решение задач по математике, цены от 70 ₽ за пример, оформление в Word.',
         'прозрачные цены, понятная воронка заказа, много отзывов.',
         'консервативный дизайн, слабый мобильный адаптив.'),
        ('../pr2/screenshots/laplas.png', 'LAPLAS UNIVERSITY', 'laplascourses.ru',
         'Онлайн-платформа курсов по математике и физике для студентов и профессионалов.',
         'современный лаконичный дизайн, карточки курсов, шаги записи.',
         'узкая линейка, нет бесплатных материалов, цены скрыты до заявки.'),
        ('../pr2/screenshots/vsesdal.png', 'ВсёСдал!', 'vsesdal.com',
         'Сервис выполнения контрольных, домашних работ и решения задач по высшей математике.',
         'чёткая воронка, калькулятор стоимости, гарантии возврата.',
         'агрессивная реклама, перегруженный интерфейс, нет обучающего контента.'),
    ])

def slide_indirect():
    _competitors('ИССЛЕДОВАНИЕ', 'Косвенные конкуренты', 9, [
        ('../pr2/screenshots/khan.png', 'Khan Academy', 'khanacademy.org',
         'Бесплатная международная платформа видеоуроков и практики по математике и статистике.',
         'геймификация, структурированные уроки, отличный мобильный UX.',
         'школьная и базовая вузовская программа, нет помощи с конкретными контрольными.'),
        ('../pr2/screenshots/wolfram.png', 'Wolfram Alpha', 'wolframalpha.com',
         'Сервис мгновенного автоматического решения задач: пределы, интегралы, уравнения.',
         'пошаговые решения, мощные калькуляторы, приложения на всех платформах.',
         'шаги — по платной подписке, нет человеческих объяснений, сложен для слабой подготовки.'),
        ('../pr2/screenshots/profi.png', 'Профи.ру', 'profi.ru',
         'Маркетплейс репетиторов по математике: подбор по цене и формату (онлайн/офлайн).',
         'большая база проверенных репетиторов, рейтинги и отзывы.',
         'нет материалов для самостоятельного изучения, дороже бесплатных ресурсов.'),
    ])

def slide_findings():
    s = new_slide()
    header(s, 'ИССЛЕДОВАНИЕ', 'Выводы исследования', 10)
    body_tb(s, 0.60, 1.55, 12.20, 1.10, [
        '— Продукт сильный, подача слабая: устаревший визуал, нет первого экрана с оффером, нет целевых кнопок, нет адаптива.',
        ('В редизайн берём лучшие практики конкурентов:', ''),
    ])
    body_tb(s, 0.60, 2.85, 12.20, 3.20, [
        ('— первый экран с оффером и целевой кнопкой ', '— практика LAPLAS UNIVERSITY и Khan Academy;'),
        ('— прозрачные цены и простая воронка заказа ', '— практика МатБюро и «ВсёСдал!»;'),
        ('— блок доверия: ', 'автор, квалификация, отзывы студентов;'),
        ('— каталог тем ', 'с быстрым поиском по типовым задачам.'),
    ])
    chip_note(s, 6.35, 'Эти требования легли в основу архитектуры, вайрфреймов и итогового дизайна')

def slide_wf_parts():
    caps = ['Шапка, оффер с поиском', 'Каталог тем', 'Услуги и автор',
            'Отзывы, подписка, футер']
    for i in range(4):
        s = new_slide()
        header(s, 'ВАЙРФРЕЙМ · ДЕСКТОП',
               f'Вайрфрейм: десктоп — часть {i + 1} из 4', 12 + i)
        h = 5.35
        w = h * 1440 / 875
        x = (13.333 - w) / 2
        add_pic(s, f'assets/crops/wf-{i + 1}.png', x, 1.45, w, h)
        add_tb(s, 1.0, 6.92, 11.33, 0.30,
               [([(caps[i] + ' · десктопная версия, 1440 px', 11, False, MUT)],
                 PP_ALIGN.CENTER, 0, 1.0)])

def slide_dz_parts():
    caps = ['Каталог тем', 'Услуги с ценами, автор', 'Отзывы, подписка, футер']
    hs = [815, 815, 814]
    for i in range(3):
        s = new_slide()
        header(s, 'ИТОГОВЫЙ ДИЗАЙН · ДЕСКТОП',
               f'Итоговый дизайн: десктоп — часть {i + 2} из 4', 19 + i)
        h = 5.35
        w = h * 1440 / hs[i]
        x = (13.333 - w) / 2
        add_pic(s, f'assets/crops/dz-{i + 1}.png', x, 1.45, w, h)
        add_tb(s, 1.0, 6.92, 11.33, 0.30,
               [([(caps[i] + ' · десктопная версия, 1440 px', 11, False, MUT)],
                 PP_ALIGN.CENTER, 0, 1.0)])

def slide_pw_desktop():
    s = new_slide()
    header(s, 'ПОПАПЫ · ВАЙРФРЕЙМ', 'Всплывающие окна: вайрфрейм — десктоп', 17)
    items = [
        ('assets/crops/wfp-order.png', 'заказ решения задач'),
        ('assets/crops/wfp-prices.png', 'цены на занятия'),
        ('assets/crops/wfp-consult.png', 'назначить консультацию'),
        ('assets/crops/wfp-write-author.png', 'написать автору'),
    ]
    W = 2.90
    x = 0.64
    for (img, cap), i in zip(items, range(4)):
        from struct import unpack
        with open(img, 'rb') as f:
            f.seek(16)
            px, py = unpack('>II', f.read(8))
        h = W * py / px
        add_pic(s, img, x, 1.55, W, h)
        add_tb(s, x - 0.10, 1.55 + h + 0.08, W + 0.20, 0.28,
               [([(cap, 11, False, MUT)], PP_ALIGN.CENTER, 0, 1.0)])
        x += W + 0.15
    add_tb(s, 0.60, 5.55, 12.20, 1.10, [
        ([('Стиль наследует вайрфрейм: ', 13, True, INK),
          ('серые линии 1 px, без заливки и цвета. Контент попапа - заголовок, поля или строки, кнопка, подсказка. Сетка та же, что у десктопного вайрфрейма (12 колонок).',
           13, False, INK)], PP_ALIGN.LEFT, 0, 1.05)])

def slide_pw_mobile():
    s = new_slide()
    header(s, 'ПОПАПЫ · ВАЙРФРЕЙМ', 'Всплывающие окна: вайрфрейм - мобильные', 18)
    items = [
        ('assets/crops/wfp-order-mob.png', 'заказ решения'),
        ('assets/crops/wfp-prices-mob.png', 'цены на занятия'),
        ('assets/crops/wfp-consult-mob.png', 'назначить консультацию'),
        ('assets/crops/wfp-write-author-mob.png', 'написать автору'),
        ('assets/crops/wfp-menu-mob.png', 'бургер-меню (только мобильный)'),
    ]
    _popup_row(s, items, top=1.55)
    add_tb(s, 0.60, 4.55, 12.20, 1.10, [
        ([('Фрейм iPhone - 390 px: ', 13, True, INK),
          ('те же четыре формы, что и на десктопе, перестроенные сверху вниз. Пятый попап - бургер-меню: оно есть только в мобильной версии и открывается по кнопке ☰. Тапы - не меньше 44 px.',
           13, False, INK)], PP_ALIGN.LEFT, 0, 1.05)])

def slide_pwd_mobile():
    s = new_slide()
    header(s, 'ПОПАПЫ · ИТОГОВЫЙ ДИЗАЙН', 'Всплывающие окна: итоговый дизайн - мобильные', 25)
    items = [
        ('assets/crops/wfd-order-mob.png', 'заказ решения'),
        ('assets/crops/wfd-prices-mob.png', 'цены на занятия'),
        ('assets/crops/wfd-consult-mob.png', 'назначить консультацию'),
        ('assets/crops/wfd-write-author-mob.png', 'написать автору'),
        ('assets/crops/wfd-menu-mob.png', 'бургер-меню (только мобильный)'),
    ]
    _popup_row(s, items, top=1.55)
    add_tb(s, 0.60, 4.55, 12.20, 1.10, [
        ([('Мобильный дизайн: ', 13, True, INK),
          ('палитра, шрифты и стиль идентичны десктопным попапам - синяя кнопка #1F4E8C, обводки 1 px. Бургер-меню повторяет композицию своего вайрфрейма.',
           13, False, INK)], PP_ALIGN.LEFT, 0, 1.05)])

def _popup_row(s, items, top):
    """Ряд карточек одной высоты, ширина по аспекту, ряд отцентрирован."""
    from struct import unpack
    dims = []
    for img, _ in items:
        with open(img, 'rb') as f:
            f.seek(16)
            px, py = unpack('>II', f.read(8))
        dims.append((img, px, py))
    GAP = 0.12
    H = (12.13 - GAP * (len(items) - 1)) / sum(716.0 / py for _, px, py in dims)
    widths = [H * px / py for _, px, py in dims]
    total = sum(widths) + GAP * (len(items) - 1)
    x = (13.333 - total) / 2
    for (img, cap), w in zip(items, widths):
        add_pic(s, img, x, top, w, H)
        add_tb(s, x - 0.15, top + H + 0.07, w + 0.30, 0.28,
               [([(cap, 10.5, False, MUT)], PP_ALIGN.CENTER, 0, 1.0)])
        x += w + GAP

def slide_pwd_desktop():
    s = new_slide()
    header(s, 'ПОПАПЫ · ИТОГОВЫЙ ДИЗАЙН', 'Всплывающие окна: итоговый дизайн - десктоп', 24)
    items = [
        ('assets/crops/wfd-order.png', 'заказ решения задач'),
        ('assets/crops/wfd-prices.png', 'цены на занятия'),
        ('assets/crops/wfd-consult.png', 'назначить консультацию'),
        ('assets/crops/wfd-write-author.png', 'написать автору'),
    ]
    W = 2.90
    x = 0.64
    for (img, cap) in items:
        from struct import unpack
        with open(img, 'rb') as f:
            f.seek(16)
            px, py = unpack('>II', f.read(8))
        h = W * py / px
        add_pic(s, img, x, 1.55, W, h)
        add_tb(s, x - 0.10, 1.55 + h + 0.08, W + 0.20, 0.28,
               [([(cap, 11, False, MUT)], PP_ALIGN.CENTER, 0, 1.0)])
        x += W + 0.15
    add_tb(s, 0.60, 5.55, 12.20, 1.10, [
        ([('Палитра и стиль итогового дизайна: ', 13, True, INK),
          ('белая карточка, синяя кнопка #1F4E8C, обводки 1 px, поля и кнопки не меньше 44 px. Композиция каждого попапа повторяет свой вайрфрейм.',
           13, False, INK)], PP_ALIGN.LEFT, 0, 1.05)])

# ---------- 3. структура: удаление и порядок ----------

def delete_slides(idxs):
    id_lst = prs.slides._sldIdLst
    elems = list(id_lst)
    for i in sorted(idxs, reverse=True):
        sldId = elems[i]
        rId = sldId.get(qn('r:id'))
        prs.part.drop_rel(rId)
        id_lst.remove(sldId)

def reorder(final_elem_seq):
    id_lst = prs.slides._sldIdLst
    for el in final_elem_seq:
        id_lst.remove(el)
        id_lst.append(el)

def renumber():
    for i, s in enumerate(prs.slides, 1):
        if i == 1:
            continue
        for sh in s.shapes:
            if (sh.has_text_frame and sh.top > IN(7.0) and sh.left > IN(12.0)
                    and sh.width < IN(1.0)):
                t = sh.text_frame.paragraphs[0].runs
                if t and t[0].text.strip().isdigit():
                    t[0].text = str(i)

def sanitize_dashes():
    """Длинное (—) и среднее (–) тире → дефис, во всех текстах всех слайдов."""
    n = 0
    for s in prs.slides:
        for sh in s.shapes:
            if not sh.has_text_frame:
                continue
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    if '\u2014' in r.text or '\u2013' in r.text:
                        n += r.text.count('\u2014') + r.text.count('\u2013')
                        r.text = r.text.replace('\u2014', '-').replace('\u2013', '-')
    print('dashes replaced:', n)

def main():
    edit_kept()
    slide_resurs()
    slide_methods()
    slide_audience()
    slide_personas()
    slide_jtbd()
    slide_direct()
    slide_indirect()
    slide_findings()
    slide_wf_parts()
    slide_pw_desktop()
    slide_pw_mobile()
    slide_dz_parts()
    slide_pwd_desktop()
    slide_pwd_mobile()

    # элементы sldIdLst: старые 0..10 (после добавления новые идут 11..28)
    elems = list(prs.slides._sldIdLst)
    old = elems[:11]
    new = elems[11:]
    # новые по порядку добавления: 8 исследований, pw-desktop, pw-mobile,
    # 4 wf, 3 dz, pwd-desktop, pwd-mobile
    order = (old[0], old[1],
             new[0], new[1], new[2], new[3], new[4], new[5], new[6], new[7],
             old[3],
             new[8], new[9], new[10], new[11],
             old[5],
             new[12], new[13],
             old[7],
             new[14], new[15], new[16],
             old[8],
             new[17], new[18],
             old[9], old[10])
    delete_slides([2, 4, 6])  # свалка «исследование», мелкий wf-десктоп, попапы с картинками дизайна
    reorder(list(order))
    renumber()
    sanitize_dashes()
    prs.save(OUT)
    print('slides:', len(prs.slides.__iter__.__self__._sldIdLst))

if __name__ == '__main__':
    main()
