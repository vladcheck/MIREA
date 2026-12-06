# Символы схемы ПР 15-16

Глобальная таблица библиотек KiCad на машине не настроена, поэтому
`pr15-16.kicad_sch` несёт встроенные копии определений (`lib_symbols`),
вырезанные из штатных библиотек KiCad 10 (`/Applications/KiCad/
KiCad.app/Contents/SharedSupport/symbols/`), как в пр7-8 и пр11-12.

| Символ | Библиотека | Назначение на схеме |
|---|---|---|
| `STM32F103C8Tx` | MCU_ST_STM32F1 | U1: МК, ШИМ TIM2 CH2 на PA1 (вывод 11) |
| `STM32F103C_8-B_Tx` | MCU_ST_STM32F1 | родитель для раскрытия `extends` (в файл не пишется) |
| `R` | Device | R1 = 330 Ом — токоограничивающий резистор светодиода |
| `LED` | Device | LED1 — индикаторный светодиод (вертикальный, rot 90) |
| `Conn_01x02` | Connector_Generic | J1 — точка подключения Logic Analyzer / Oscilloscope |
| `PWR_FLAG` | power | PWR1 (шина 3V3), PWR2 (GND у J1.2) — для ERC |

Генератор: `tools/gen_schematic.py` (правит только он, не файл `.kicad_sch`).
Проверки: `kicad-cli sch erc` (0 нарушений, отчёт `kicad/tmp/pr1516-erc.rpt`),
нетлист `kicad/tmp/pr1516.net`: PA1 = U1.11 + J1.1 + R1.1,
R1.2 = LED1.A, LED1.K = GND = J1.2 + VSS/VSSA.
