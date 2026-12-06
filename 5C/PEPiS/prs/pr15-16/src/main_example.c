/*====================================================================
 * Практическая работа № 15-16 «Исследование широтно-импульсной
 * модуляции» (учебная работа № 8 методички).
 * Платформа STM32F103C8, аппаратный ШИМ: таймер TIM2, канал CH2,
 * физический вывод PA1.
 *
 * ОБЯЗАТЕЛЬНАЯ ОБЩАЯ ЧАСТЬ (п. 7 методички): PWM_FREQUENCY_HZ = 1000,
 * PWM_DUTY_PERCENT = 25 (затем 50 и 75 без изменения частоты).
 * Расчёт: NPER = 1 000 000 / 1000 = 1000 отсчётов, TOP = 999,
 * COMPARE = NPER * D / 100 = 250 / 500 / 750.
 * Тактирование: HSI 8 МГц без PLL, TIM2CLK = 8 МГц, PSC = 7,
 * fCNT = TIM2CLK / (PSC + 1) = 8 МГц / 8 = 1 МГц (1 отсчёт = 1 мкс).
 * Код повторяет листинг 9.23 методички.
 *====================================================================*/
#include "stm32f1xx.h"
#include <stdint.h>

#define PWM_FREQUENCY_HZ  1000UL /* частота ШИМ общей части, Гц */
#define PWM_DUTY_PERCENT  25U    /* заполнение: 25, затем 50 и 75 % */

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
 * COMPARE округляется к ближайшему целому: (counts*D + 50)/100. */
static void TIM2_CH2_SetDuty(uint8_t percent)
{
    uint32_t counts = (uint32_t)TIM2->ARR + 1UL;
    if (percent < 1U) percent = 1U;
    if (percent > 99U) percent = 99U;
    TIM2->CCR2 = (counts * percent + 50UL) / 100UL;
}

/* Настройка TIM2 CH2 в PWM mode 1 с выходом на PA1.
 * fCNT = 1 МГц, период = counts отсчётов, TOP = counts - 1. */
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

    GPIOA->CRL &= ~(GPIO_CRL_MODE1 | GPIO_CRL_CNF1);
    GPIOA->CRL |= GPIO_CRL_MODE1_1 | GPIO_CRL_CNF1_1; /* альт. push-pull */

    TIM2->CR1 = 0U;
    TIM2->PSC = 7U;                    /* 8 МГц / 8 = 1 МГц. */
    TIM2->ARR = counts - 1UL;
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
