# -*- coding: utf-8 -*-
"""Бит-в-бит модель аппаратного ШИМ STM32F103C8 (TIM2 CH2, вывод PA1)
для практической работы № 15-16 (учебная работа № 8, вариант 4).

Proteus недоступен на данной macOS-среде, поэтому поведение прошивки
воспроизводится регистровой моделью уровня битов: счётчик TIM2 по 1 мкс,
PWM mode 1 (выход активен, пока CNT < CCR2), предзагрузка ARR/CCR2 с
событием обновления UG и режим физического вывода PA1 (альтернативный
push-pull даёт импульсы, вход — «нет фронтов»). Модель повторяет
семантику RM0008, использованную в листинге 9.23 методички.
"""

# ---------------------------------------------------------------------------
# Тактирование и платформа
# ---------------------------------------------------------------------------
TIM2CLK_HZ = 8_000_000   # TIM2CLK = HSI 8 МГц, APB1 без делителя
PSC = 7                  # предделитель TIM2
FCNT_HZ = TIM2CLK_HZ // (PSC + 1)  # 1 МГц: 1 отсчёт = 1 мкс
TICK_US = 1_000_000 // FCNT_HZ     # 1 мкс на отсчёт

# Параметры варианта 4 (таблица 9.49 методички)
VARIANT_NUMBER = 4
V_FPWM_HZ = 250
V_D1_PERCENT = 25
V_D2_PERCENT = 75

# Общая часть (п. 7 методички)
G_FPWM_HZ = 1000
G_DUTY_PERCENTS = (25, 50, 75)


# ---------------------------------------------------------------------------
# Расчёт регистров (п. 3 методички)
# ---------------------------------------------------------------------------
def calc_registers(f_pwm_hz, duty_percent):
    """NPER, TOP (ARR), COMPARE (CCR2) и реализуемое заполнение.

    Возвращает словарь с целочисленными значениями регистров и
    расчётным заполнением Dрасч; формула округления COMPARE повторяет
    листинг 9.23: (counts * percent + 50) / 100.
    """
    if f_pwm_hz <= 0:
        raise ValueError("fPWM must be positive")
    counts = 1_000_000 // f_pwm_hz          # NPER = fCNT / fPWM
    top = counts - 1                        # TOP = NPER - 1
    compare = (counts * duty_percent + 50) // 100  # к ближайшему целому
    return {
        "nper": counts,
        "top": top,
        "compare": compare,
        "d_calc_percent": compare / counts * 100.0,
    }


# ---------------------------------------------------------------------------
# Регистровая модель таймера с предзагрузкой (ARPE/OC2PE) и UG
# ---------------------------------------------------------------------------
class Tim2Pwm:
    """TIM2 в PWM mode 1: счёт 0..ARR, выход активен при CNT < CCR2.

    Предзагрузка повторяет RM0008: запись ARR/CCR2 при ARPE=1/OC2PE=1
    попадает в preload-регистры и переносится в теневые (действующие)
    только в момент события обновления (переполнение или программный
    UG). Это позволяет моделировать переход D1 -> D2 «на лету».
    """

    def __init__(self, top, compare):
        self.psc = PSC
        self.top = top
        self.compare = compare
        self.preload_arr = top
        self.preload_ccr = compare
        self.arpe = True
        self.oc2pe = True
        self.pending_arr = None
        self.pending_ccr = None
        self.cnt = 0

    def write_duty(self, compare):
        """Запись нового COMPARE (попадает в preload при OC2PE=1)."""
        if self.oc2pe:
            self.pending_ccr = compare
        else:
            self.compare = compare

    def write_arr(self, top):
        """Запись нового TOP (попадает в preload при ARPE=1)."""
        if self.arpe:
            self.pending_arr = top
        else:
            self.top = top

    def update_event(self):
        """Событие обновления: перенос preload в теневые регистры."""
        if self.pending_arr is not None:
            self.top = self.pending_arr
            self.pending_arr = None
        if self.pending_ccr is not None:
            self.compare = self.pending_ccr
            self.pending_ccr = None
        self.cnt = 0

    def ug(self):
        """Программное событие обновления TIM2->EGR.UG (как в прошивке)."""
        self.update_event()

    def level_at(self, cnt, top=None, compare=None):
        """Уровень выхода CH2 (PWM mode 1, активный уровень высокий)."""
        top = self.top if top is None else top
        compare = self.compare if compare is None else compare
        return 1 if cnt < compare else 0

    def tick(self):
        """Один отсчёт fCNT: возвращает уровень выхода на этом отсчёте."""
        level = self.level_at(self.cnt)
        self.cnt += 1
        if self.cnt > self.top:
            self.update_event()
        return level


# ---------------------------------------------------------------------------
# Измерение по временной диаграмме (аналог Logic Analyzer)
# ---------------------------------------------------------------------------
def run_waveform(top, compare, periods=3):
    """Модельная временная диаграмма: periods полных периодов.

    Возвращает (samples, edges): samples — уровни по 1 мкс,
    edges — отсчёты фронтов 0->1.
    """
    timer = Tim2Pwm(top, compare)
    timer.ug()
    total = (top + 1) * periods
    samples = [timer.tick() for _ in range(total)]
    edges = [0] if samples and samples[0] == 1 else []
    edges += [i for i in range(1, len(samples))
              if samples[i - 1] == 0 and samples[i] == 1]
    return samples, edges


def measure(top, compare, periods=3):
    """T, tвкл, fизм и Dизм по модельной диаграмме, как в таблицах 9.46/9.47.

    Tизм — расстояние между соседними передними фронтами, tвкл.изм —
    длительность активного состояния, fизм = 1/T, Dизм = tвкл/T.
    """
    samples, edges = run_waveform(top, compare, periods)
    if len(edges) < 2:
        raise ValueError("нет двух фронтов: импульсы отсутствуют")
    period_us = edges[1] - edges[0]
    high_us = sum(samples[: period_us])
    return {
        "t_us": period_us,
        "t_on_us": high_us,
        "f_meas_hz": 1_000_000.0 / period_us,
        "d_meas_percent": high_us / period_us * 100.0,
    }


# ---------------------------------------------------------------------------
# Режим физического вывода PA1 (диагностика таблицы 9.48)
# ---------------------------------------------------------------------------
PIN_ALT_PUSH_PULL = "alternate_push_pull"
PIN_INPUT_FLOATING = "input_floating"


def pin_waveform(top, compare, pin_mode, periods=3):
    """Уровни на проводе PA1 для заданной конфигурации GPIOA->CRL.

    alternate_push_pull: вывод управляется таймером — обычные импульсы.
    input_floating: PA1 остаётся входом (MODE1 = 00, CNF1 = 00), канал
    CH2 от провода отсоединён — фронтов нет, уровень на проводе не
    определяется таймером (модель возвращает None на каждом отсчёте).
    """
    if pin_mode == PIN_ALT_PUSH_PULL:
        return run_waveform(top, compare, periods)
    total = (top + 1) * periods
    return [None] * total, []


def edges_count(waveform):
    """Число фронтов 0->1 на диаграмме (None-уровни фронтов не дают).

    Начальное состояние «высокий» считается фронтом при t = 0 —
    так же, как в run_waveform.
    """
    samples, _ = waveform if isinstance(waveform, tuple) else (waveform, [])
    count = 1 if samples and samples[0] == 1 else 0
    count += sum(
        1
        for i in range(1, len(samples))
        if samples[i - 1] == 0 and samples[i] == 1
    )
    return count


# ---------------------------------------------------------------------------
# Сценарии работы (источники данных для отчёта и out/*.csv|json)
# ---------------------------------------------------------------------------
def scenario_general():
    """Общая часть: 1 кГц при 25, 50 и 75 % (таблица 9.46)."""
    rows = []
    for duty in G_DUTY_PERCENTS:
        regs = calc_registers(G_FPWM_HZ, duty)
        meas = measure(regs["top"], regs["compare"])
        rows.append({
            "d_set_percent": duty,
            "top": regs["top"],
            "compare": regs["compare"],
            **meas,
            "match": (round(meas["f_meas_hz"]) == G_FPWM_HZ
                      and round(meas["d_meas_percent"]) == duty),
        })
    return rows


def scenario_variant4():
    """Индивидуальная часть: вариант 4, D1 -> D2 (таблица 9.47).

    Переход выполняется как в методичке: изменяется только COMPARE,
    частота, PSC и TOP остаются прежними.
    """
    rows = []
    for name, duty in (("D1", V_D1_PERCENT), ("D2", V_D2_PERCENT)):
        regs = calc_registers(V_FPWM_HZ, duty)
        meas = measure(regs["top"], regs["compare"])
        f_err = abs(meas["f_meas_hz"] - V_FPWM_HZ) / V_FPWM_HZ * 100.0
        d_err = abs(meas["d_meas_percent"] - regs["d_calc_percent"])
        rows.append({
            "mode": name,
            "f_set_hz": V_FPWM_HZ,
            "d_set_percent": duty,
            "top": regs["top"],
            "compare": regs["compare"],
            "d_calc_percent": regs["d_calc_percent"],
            **meas,
            "f_err_percent": f_err,
            "d_err_pp": d_err,
        })
    return rows


def scenario_diagnostic():
    """Диагностическая часть: PA1 остаётся входом (таблица 9.48).

    До изменения — исправный D2; после — на проводе нет фронтов;
    после восстановления CRL — режим D2 подтверждается повторно.
    """
    regs = calc_registers(V_FPWM_HZ, V_D2_PERCENT)
    good = run_waveform(regs["top"], regs["compare"], periods=3)
    broken = pin_waveform(regs["top"], regs["compare"], PIN_INPUT_FLOATING,
                          periods=3)
    fixed = run_waveform(regs["top"], regs["compare"], periods=3)
    return {
        "top": regs["top"],
        "compare": regs["compare"],
        "d2_edges_before": edges_count(good),
        "d2_edges_broken": edges_count(broken),
        "d2_edges_after_fix": edges_count(fixed),
    }


def results_json():
    """Полный протокол модели для out/pwm_results.json."""
    general = scenario_general()
    variant = scenario_variant4()
    diag = scenario_diagnostic()
    return {
        "platform": "STM32F103C8",
        "timer": "TIM2",
        "channel": "CH2",
        "pin": "PA1",
        "params": {
            "tim2clk_hz": TIM2CLK_HZ,
            "psc": PSC,
            "fcnt_hz": FCNT_HZ,
            "tick_us": TICK_US,
            "variant": VARIANT_NUMBER,
        },
        "general": general,
        "variant4": variant,
        "diagnostic": diag,
    }
