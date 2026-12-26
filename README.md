# 24 V DC → 220 V AC Pure Sine Wave Solar Inverter

![MATLAB](https://img.shields.io/badge/MATLAB-Simulink%20%2B%20Simscape-16243B)
![Python](https://img.shields.io/badge/Python-switched%20simulation-3776AB?logo=python&logoColor=white)
![Control](https://img.shields.io/badge/Control-SPWM%20%C2%B7%20current--mode-0E9F9A)
![Status](https://img.shields.io/badge/Status-simulation%20only-orange)
![Course](https://img.shields.io/badge/MCE%20571-Power%20Electronics-555)

Design and simulation of a **2.5 kVA single-phase inverter** that powers an apartment from a 24 V photovoltaic battery bank. A 25 kHz push-pull converter raises the battery voltage to a 380 V DC link, and a full bridge driven by 20 kHz unipolar SPWM shapes it into a 220 V, 50 Hz sine wave with **1.1 % simulated THD**, dead time included.

![System architecture](images/block-diagram.png)

> Final project for **MCE 571 – Power Electronics**, Université La Sagesse (Fall 2026), Option 4: *Design Onduleur 24V – 220V pour alimentation d'un appartement du Panneau Photovoltaïque*.

---

## Results

Full load, SPWM stage fed from an ideal 380 V DC link, with 1.5 µs dead time:

| Quantity | Target | Simulated |
|---|---|---|
| Output voltage | 220 V RMS, 50 Hz | **220.6 V RMS, 50 Hz** |
| Output current | 11.36 A RMS | 11.39 A RMS |
| Power factor | 0.80 | 0.80 |
| Active / apparent power | 2000 W / 2500 VA | 2011 W / 2514 VA |
| Voltage THD | < 3 % | **1.1 %** |

**Dead time matters.** It protects the bridge from short circuits, but it also distorts the output:

| Case | Output | THD |
|---|---|---|
| No dead time (not realistic) | 220.3 V | 0.15 % |
| 1.5 µs dead time, nothing done about it | 203.7 V | 6.1 % |
| **Dead-time compensation + damped filter (final)** | **220.6 V** | **1.1 %** |

The compensation shifts the PWM reference according to the direction of the inductor current. The damping branch stops the LC filter from amplifying harmonics near its 1 kHz resonance, and costs about 19 W.

![Bridge voltage, output voltage and load current](images/final-waveforms.png)

## Design

| Block | Design values |
|---|---|
| Input | 24 V battery (21–28.8 V), 94.7 A nominal, 108.2 A maximum |
| Stage 1: push-pull DC–DC | 25 kHz, HF transformer n = 22, bridge rectifier with 800 V diodes, SG3525 controller, duty 0.61–0.83 |
| DC link | 380 V, 1360 µF (≈ 15 V pk-pk ripple at 100 Hz) |
| Stage 2: full bridge | 650 V MOSFETs/IGBTs, IR2110 drivers, unipolar SPWM at 20 kHz, m<sub>a</sub> ≈ 0.82 |
| Output filter | L<sub>f</sub> = 1.8 mH, C<sub>f</sub> = 14 µF (f<sub>c</sub> ≈ 1 kHz), damping branch 20 Ω + 14 µF |
| Load | 2 kW at cos φ = 0.8 (15.49 Ω + 37.0 mH) |
| Protection | 21 V under-voltage lock-out, 125 A DC fuse, 1.5 µs dead time, 16 A AC breaker |

<details>
<summary><b>Schematics and SPWM principle</b></summary>

**Stage 1: push-pull converter**
![Push-pull converter](images/push-pull.png)

**Stage 2: full bridge, LC filter and load**
![Full bridge](images/h-bridge.png)

**Unipolar SPWM.** The ripple appears at twice the carrier frequency (40 kHz), so the filter can be small.
![SPWM principle](images/spwm-principle.png)

**Output harmonics, before and after the fix**
![Output harmonics](images/final-spectrum.png)

</details>

## From prototype to final design

We started with the simplest chain that could work: boost converter → 50 Hz square-wave H-bridge → 380:220 transformer → LC filter → 100 W bulb. Simulating it showed why it does not scale to an apartment.

| Problem in the prototype | What we did |
|---|---|
| 24 → 380 V needs a **94 % duty cycle**. Voltage-mode PI control overshot, then sagged (324.8 V average in Simulink instead of 380 V). | **Average current-mode control** held the bus at 380.0 V in the switched model. The final design gets its gain from a transformer instead. |
| Filtering a 50 Hz square wave needed a **1.3 H inductor** and still left 5.3 % THD. | **20 kHz SPWM** moves the harmonics to 40 kHz. The inductor drops to 1.8 mH and THD to 1.1 %. |

![DC bus voltage under the two control schemes](images/control-comparison.png)

Both curves come from the Python switched model, where voltage-mode control settles near 297 V. The first Simulink run of the same scheme averaged 324.8 V. The exact value differs between the two models, but neither reaches 380 V.

<details>
<summary><b>Prototype block diagram and waveforms (corrected control)</b></summary>

![Prototype block diagram](images/prototype-block.png)
![Prototype waveforms](images/prototype-waveforms.png)

</details>

The [interactive presentation](docs/Inverter_Presentation.html) covers this prototype, with live animations of each stage. Download the file and open it in a browser.

![Interactive presentation](images/presentation.png)

> **Corrected since the course report.** The report used a transformer ratio of 11 and left dead time out of the simulation. This README and the code use the corrected design. Details are in [`docs/CORRECTIONS.md`](docs/CORRECTIONS.md).

## Run it

```bash
cd simulation
pip install -r requirements.txt
python sim_spwm_inverter.py      # final design, with and without dead time
python check_push_pull.py        # transformer ratio check
python sim_prototype.py cm       # prototype, average current-mode control
python sim_prototype.py vm       # prototype, voltage-mode PI control
python plot_results.py           # redraws the result figures
```

The sizing calculations are in [`matlab/inverter_sizing.m`](matlab/inverter_sizing.m) and need only base MATLAB.

## Repository structure

```
docs/         Full report (PDF), corrections, and interactive presentation (HTML)
images/       Schematics, block diagrams and simulation plots
matlab/       Sizing script
simulation/   Python switched-model simulations
```

## Scope and limitations

- **Simulation only.** No hardware was built.
- The prototype's first run used Simulink with Simscape Electrical. That model is not included here. The corrected controller and the final SPWM stage were simulated with the Python models in this repository.
- The final simulation uses ideal switches and an ideal 380 V link. The push-pull stage has only an ideal voltage check, so the 88 % efficiency figure is a design target.
- The SPWM stage runs open loop. The modulation index is fixed at 0.834, so the output rises by up to about 6 V at light load.

**Next steps:** closed voltage loop, a push-pull model with transformer losses, and a reduced-power hardware prototype.

## Team

**Talia Haddad** ([@haddadtalia](https://github.com/haddadtalia)) and **Roy Chahine**
Instructor: Dr. Joseph Bou Harb

---

© 2026 Talia Haddad and Roy Chahine. All rights reserved.
