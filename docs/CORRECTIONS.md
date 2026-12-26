# Corrections to the report

`Inverter_Report.pdf` is the original course report, unchanged except that student IDs and some names were removed. A later review found the problems below. The README, code and diagrams in this repository use the corrected values.

## 1. Transformer ratio: 22, not 11

The report defines D as the total fraction of the period in which *either* switch conducts, but uses `V_bus + V_F = 2·n·D·V_in`. That formula is for the duty cycle of *one* switch, so the factor of 2 is counted twice.

With D as defined, `V_bus + V_rect = n·D·V_in`. At 21 V and D = 0.85, n = 11 gives only about 192 V. Reaching 380 V needs n = 384 / (0.85 × 21) = 21.5, so **n = 22**.

With n = 22, the centre-tapped rectifier in the report would put about 1270 V across each diode. A **full-bridge rectifier** halves that to 634 V, so the 800 V diodes still fit. It needs four diodes instead of two and has two diode drops instead of one. The duty cycle range stays almost the same (0.61–0.83).

Check: `simulation/check_push_pull.py`

## 2. THD: 1.1 % with dead time, not 0.85 % without

The report specifies 1.5 µs of dead time but simulates without it. Adding it to the original design gives 203.7 V and 6.1 % THD, which misses the 3 % target.

The final design adds dead-time compensation and a 20 Ω + 14 µF damping branch across the filter capacitor. At full load it gives 220.6 V and 1.1 % THD. THD stayed at or below 2 % at half, quarter and 100 W load, and with the compensation mismatched by ±30 %.

The original 0.85 % was also partly a time-step effect. With a step of 0.05 µs instead of 0.25 µs, the same ideal circuit gives about 0.15 %.

Check: `simulation/sim_spwm_inverter.py`

## Affected parts of the report

Equations 4 and 5, Tables 2, 7 and 8, Figures 1, 2, 3, 7 and 8, and the matching statements in the abstract, Chapter 4 and the conclusion.
