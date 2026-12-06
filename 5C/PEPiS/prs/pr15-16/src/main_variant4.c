/*====================================================================
 * Практическая работа № 15-16 «Исследование широтно-импульсной
 * модуляции» (учебная работа № 8 методички).
 * Платформа STM32F103C8, аппаратный ШИМ: таймер TIM2, канал CH2,
 * физический вывод PA1. ИНДИВИДУАЛЬНЫЙ ВАРИАНТ 4 (таблица 9.49):
 *   fPWM = 250 Гц, D1 = 25 %, D2 = 75 %;
 *   диагностическое изменение — «оставить физический вывод входом».
 *
 * РАСЧЁТ (по п. 3 методички):
 *   NPER = 1 000 000 / fPWM = 1 000 000 / 250 = 4000 отсчётов;
 *   TOP = NPER - 1 = 3999 (регистр TIM2->ARR);
 *   D1: NCOMPARE* = 4000 * 25 / 100 = 1000 -> COMPARE = 1000,
 *       Dрасч = 1000 / 4000 * 100 = 25.00 %;
 *   D2: NCOMPARE* = 4000 * 75 / 100 = 3000 -> COMPARE = 3000,
 *       Dрасч = 3000 / 4000 * 100 = 75.00 %;
 *   переход D1 -> D2 изменяет ТОЛЬКО PWM_DUTY_PERCENT (25U -> 75U);
 *   частота, предделитель PSC = 7 и TOP = 3999 не меняются.
 *
 * Диагностическое изменение (проверка по таблице 9.48): вывод PA1
 * остаётся входом — строка настройки GPIOA->CRL на альтернативный
 * push-pull НЕ выполняется; на проводе нет импульсов. Восстановление:
 * вернуть запись CRL (см. PWM_PIN_CONFIGURED), повторно проверить D2.
 * В Собранном виде ниже настройка CRL включена (исправное состояние).
 *====================================================================*/
#include "stm32f1xx.h"
#include <stdint.h>

#define PWM_FREQUENCY_HZ  250UL /* частота варианта 4, Гц */
#define PWM_DUTY_PERCENT  25U   /* D1 = 25 %; для D2 изменить на 75U */

#define PWM_PIN_CONFIGURED 1U   /* 1 — исправно; 0 — диагностический
                                 * случай (PA1 остаётся входом) */

/* Перевод тактирования на внутренний генератор HSI 8 МГц без PLL. */
static void Clock_HSI8_Init(void)
{
    RCC->CR |= RCC_CR_HSION;
    while ((RCC->CR & RCC_CR_HSIRDY) == 0U) { }
    RCC->CFGR &= ~(RCC_CFGR_SW | RCC_CFGR_HPRE |
                   RCC_CFGR_PPRE1 | RCC_CFGR_PPRE2);
    RCC->CFGR |= RCC_CFGR_SW_HSI;
    while ((RCC->CFGR & RCC_CFGR_SWS) != RCC_CFGR_SWS_HSI) { }
    SystemCoreClockUpdate();
}

/* Запись регистра сравнения по заданному заполнению в процентах.
 * Вариант 4: counts = 4000, D = 25 % -> CCR2 = 1000, D = 75 % -> 3000. */
static void TIM2_CH2_SetDuty(uint8_t percent)
{
    uint32_t counts = (uint32_t)TIM2->ARR + 1UL;
    if (percent < 1U) percent = 1U;
    if (percent > 99U) percent = 99U;
    TIM2->CCR2 = (counts * percent + 50UL) / 100UL;
}

/* Настройка TIM2 CH2 в PWM mode 1: fCNT = 1 МГц, TOP = 3999
 * (период 4000 отсчётов = 4 мс = 250 Гц). */
static void TIM2_CH2_PWM_Init(uint32_t frequency_hz,
                              uint8_t duty_percent)
{
    uint32_t counts;
    if (frequency_hz == 0UL) frequency_hz = 1UL;
    counts = 1000000UL / frequency_hz;

    RCC->APB2ENR |= RCC_APB2ENR_IOPAEN;
    RCC->APB1ENR |= RCC_APB1ENR_TIM2EN;
    RCC->APB1RSTR |= RCC_APB1RSTR_TIM2RST;
    RCC->APB1RSTR &= ~RCC_APB1RSTR_TIM2RST;

#if PWM_PIN_CONFIGURED
    /* Исправное состояние: PA1 — альтернативный push-pull 2 МГц. */
    GPIOA->CRL &= ~(GPIO_CRL_MODE1 | GPIO_CRL_CNF1);
    GPIOA->CRL |= GPIO_CRL_MODE1_1 | GPIO_CRL_CNF1_1;
#else
    /* Диагностическое изменение варианта 4: вывод PA1 остаётся входом
     * (MODE1 = 00, CNF1 = 00 — плавающий вход); таймер считает, но на
     * проводе импульсов нет (таблица 9.48: «на выводе постоянный
     * уровень»). */
#endif

    TIM2->CR1 = 0U;
    TIM2->PSC = 7U;                    /* 8 МГц / 8 = 1 МГц. */
    TIM2->ARR = counts - 1UL;          /* TOP = 3999. */
    TIM2->CCMR1 = TIM_CCMR1_OC2M_2 | TIM_CCMR1_OC2M_1 |
                  TIM_CCMR1_OC2PE;     /* PWM mode 1, preload. */
    TIM2->CCER = TIM_CCER_CC2E;
    TIM2->CR1 = TIM_CR1_ARPE;
    TIM2_CH2_SetDuty(duty_percent);
    TIM2->CNT = 0U;
    TIM2->EGR = TIM_EGR_UG;
    TIM2->SR = 0U;
    TIM2->CR1 |= TIM_CR1_CEN;
}

int main(void)
{
    Clock_HSI8_Init();
    TIM2_CH2_PWM_Init(PWM_FREQUENCY_HZ, PWM_DUTY_PERCENT);
    while (1) { }
}
