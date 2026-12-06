# -*- coding: utf-8 -*-
"""Тесты регистровой модели ШИМ TIM2 для ПР 15-16 (вариант 4)."""

import math

import pytest

from pwm_model import (
    FCNT_HZ,
    PSC,
    TICK_US,
    TIM2CLK_HZ,
    V_D1_PERCENT,
    V_D2_PERCENT,
    V_FPWM_HZ,
    Tim2Pwm,
    calc_registers,
    edges_count,
    measure,
    pin_waveform,
    results_json,
    scenario_diagnostic,
    scenario_general,
    scenario_variant4,
    PIN_INPUT_FLOATING,
)


# ------------------------------------------------------------- тактирование
def test_fcnt_is_1mhz_from_psc7():
    """fCNT = TIM2CLK / (PSC + 1) = 8 МГц / 8 = 1 МГц (1 мкс на отсчёт)."""
    assert TIM2CLK_HZ == 8_000_000
    assert PSC == 7
    assert FCNT_HZ == 1_000_000
    assert TICK_US == 1


# ------------------------------------------------------------- расчёты п. 3
def test_calc_general_modes_top_and_compare():
    """Общая часть: NPER = 1000, TOP = 999, COMPARE = 250/500/750."""
    for duty, compare in ((25, 250), (50, 500), (75, 750)):
        regs = calc_registers(1000, duty)
        assert regs["nper"] == 1000
        assert regs["top"] == 999
        assert regs["compare"] == compare
        assert regs["d_calc_percent"] == pytest.approx(duty)


def test_calc_variant4_registers():
    """Вариант 4: NPER = 4000, TOP = 3999, COMPARE = 1000 и 3000."""
    d1 = calc_registers(V_FPWM_HZ, V_D1_PERCENT)
    d2 = calc_registers(V_FPWM_HZ, V_D2_PERCENT)
    assert V_FPWM_HZ == 250
    assert d1["nper"] == d2["nper"] == 4000
    assert d1["top"] == d2["top"] == 3999
    assert d1["compare"] == 1000
    assert d2["compare"] == 3000
    assert d1["d_calc_percent"] == pytest.approx(25.0)
    assert d2["d_calc_percent"] == pytest.approx(75.0)


def test_calc_compare_rounds_to_nearest():
    """Округление COMPARE к ближайшему целому (листинг 9.23).

    Искусственный дробный случай: counts = 8, D = 60 % -> NCOMPARE* = 4.8
    -> COMPARE = 5, реализуемое Dрасч = 5/8 = 62.5 %.
    """
    counts, duty = 8, 60
    compare = (counts * duty + 50) // 100
    assert compare == 5
    assert compare / counts * 100 == pytest.approx(62.5)


# ------------------------------------------------------------- общая часть
@pytest.mark.parametrize("duty,expect", [(25, 250), (50, 500), (75, 750)])
def test_general_part_measurements(duty, expect):
    """1 кГц: T = 1000 мкс, tвкл = 250/500/750 мкс, fизм и Dизм совпали."""
    regs = calc_registers(1000, duty)
    m = measure(regs["top"], regs["compare"])
    assert m["t_us"] == 1000
    assert m["t_on_us"] == expect
    assert m["f_meas_hz"] == pytest.approx(1000.0)
    assert m["d_meas_percent"] == pytest.approx(duty)


def test_general_part_period_stable_across_modes():
    """Период не изменяется при смене только PWM_DUTY_PERCENT."""
    rows = scenario_general()
    assert [r["t_us"] for r in rows] == [1000, 1000, 1000]
    assert all(r["match"] for r in rows)


# ---------------------------------------------------------- вариант 4: D1
def test_variant4_d1():
    """D1 = 25 %: T = 4 мс, tвкл = 1 мс, fизм = 250 Гц, Dизм = 25.00 %."""
    regs = calc_registers(V_FPWM_HZ, V_D1_PERCENT)
    m = measure(regs["top"], regs["compare"])
    assert m["t_us"] == 4000
    assert m["t_on_us"] == 1000
    assert m["f_meas_hz"] == pytest.approx(250.0)
    assert m["d_meas_percent"] == pytest.approx(25.0)


def test_variant4_d2():
    """D2 = 75 %: T = 4 мс, tвкл = 3 мс, fизм = 250 Гц, Dизм = 75.00 %."""
    regs = calc_registers(V_FPWM_HZ, V_D2_PERCENT)
    m = measure(regs["top"], regs["compare"])
    assert m["t_us"] == 4000
    assert m["t_on_us"] == 3000
    assert m["f_meas_hz"] == pytest.approx(250.0)
    assert m["d_meas_percent"] == pytest.approx(75.0)


def test_variant4_transition_changes_only_compare():
    """Переход D1 -> D2: меняется только COMPARE; PSC/TOP/частота прежние."""
    rows = scenario_variant4()
    assert rows[0]["top"] == rows[1]["top"] == 3999
    assert rows[0]["t_us"] == rows[1]["t_us"] == 4000
    assert rows[0]["f_meas_hz"] == rows[1]["f_meas_hz"]
    assert rows[0]["compare"] == 1000 and rows[1]["compare"] == 3000
    d1, d2 = rows
    assert d1["f_err_percent"] == pytest.approx(0.0)
    assert d1["d_err_pp"] == pytest.approx(0.0)
    assert d2["f_err_percent"] == pytest.approx(0.0)
    assert d2["d_err_pp"] == pytest.approx(0.0)


# ------------------------------------------------- предзагрузка и UG
def test_preload_applies_only_at_update_event():
    """При OC2PE/ARPE новая CCR/ARR попадает в теневые регистры только
    в момент события обновления (без UG — не сразу)."""
    t = Tim2Pwm(top=3999, compare=1000)
    t.ug()
    t.write_duty(3000)
    t.write_arr(1999)
    # до события обновления действует прежняя конфигурация
    assert t.compare == 1000 and t.top == 3999
    assert t.level_at(999) == 1 and t.level_at(1000) == 0
    t.update_event()
    # после события обновления применены обе записи
    assert t.compare == 3000 and t.top == 1999


def test_ug_applies_immediately():
    """UG (EGR.UG) переносит preload немедленно, как в листинге 9.23."""
    t = Tim2Pwm(top=3999, compare=1000)
    t.write_duty(3000)
    assert t.compare == 1000
    t.ug()
    assert t.compare == 3000
    assert t.cnt == 0


def test_pwm_mode1_waveform_shape():
    """Форма PWM mode 1: активен при CNT < CCR; доля высокого = D."""
    samples, edges = None, None
    samples, edges = pin_waveform(9, 5, "alternate_push_pull", periods=2)
    assert samples[:5] == [1] * 5
    assert samples[5:10] == [0] * 5
    assert edges == [0, 10]
    assert edges_count((samples, edges)) == 2


# ----------------------------------------------------------- диагностика
def test_diagnostic_pin_left_as_input_has_no_edges():
    """PA1 остаётся входом: на проводе нет фронтов (таблица 9.48)."""
    regs = calc_registers(V_FPWM_HZ, V_D2_PERCENT)
    samples, edges = pin_waveform(regs["top"], regs["compare"],
                                  PIN_INPUT_FLOATING, periods=3)
    assert edges == []
    assert all(s is None for s in samples)


def test_diagnostic_full_cycle():
    """Полный цикл: исправный D2 -> изменение -> восстановление -> D2."""
    diag = scenario_diagnostic()
    assert diag["top"] == 3999 and diag["compare"] == 3000
    assert diag["d2_edges_before"] == 3
    assert diag["d2_edges_broken"] == 0
    assert diag["d2_edges_after_fix"] == 3


# --------------------------------------------------------------- протокол
def test_results_json_protocol_consistent():
    """Протокол модели согласован: совпадение частоты/заполнения везде."""
    data = results_json()
    assert data["params"]["variant"] == 4
    assert len(data["general"]) == 3
    for row in data["general"]:
        assert row["match"] is True
        assert row["t_us"] == 1000
    d1, d2 = data["variant4"]
    assert d1["compare"] == 1000 and d2["compare"] == 3000
    assert math.isclose(d1["d_meas_percent"], 25.0)
    assert math.isclose(d2["d_meas_percent"], 75.0)
    assert data["diagnostic"]["d2_edges_broken"] == 0
