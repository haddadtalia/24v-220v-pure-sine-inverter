"""Prototype: 24 V boost -> 50 Hz square-wave H-bridge -> 380:220 transformer -> LC -> bulb.

Cycle-by-cycle switched model comparing two boost controllers.

Usage: python sim_prototype.py cm     average current-mode control (1 us step)
       python sim_prototype.py vm     voltage-mode PI control      (2 us step)
"""
import sys
import numpy as np

V_IN, V_REF, T_RAMP = 24.0, 380.0, 0.15          # soft start 24 -> 380 V
L, R_L, R_ON, C_BUS, V_D = 1e-3, 0.05, 0.01, 470e-6, 0.7
F_SW = 20e3
N_TR = 380 / 220
LF, R_LF, CF, R_BULB = 1.3, 0.5, 5.4e-6, 484.0   # 100 W bulb
T_DEAD, T_END = 100e-6, 0.5                      # dead time enlarged for visibility


def simulate(mode):
    ts = 1e-6 if mode == "cm" else 2e-6
    per = 1 / F_SW
    i = v = i_lf = v_c = 0.0       # plant states
    integ = v_m = i_m = 0.0        # integrator and one-step-delayed measurements
    log = []
    for k in range(int(round(T_END / ts))):
        t = k * ts
        v_ref = V_IN + min(t / T_RAMP, 1.0) * (V_REF - V_IN)
        e = v_ref - v_m
        if mode == "cm":           # outer PI sets a current reference (max 25 A)
            integ = min(max(integ + 30 * e * ts, 0.0), 25.0)
            i_ref = min(max(e + integ, 0.0), 25.0)
            d = 1 - (V_IN - 6.3 * (i_ref - i_m)) / max(v_m, V_IN)
        else:                      # feed-forward + PI acting directly on duty cycle
            integ = min(max(integ + 1e-2 * e * ts, -0.2), 0.2)
            d = 1 - V_IN / v_ref + 2e-5 * e + integ
        d = min(max(d, 0.0), 0.95)
        switch_on = d > (t % per) / per
        v_m, i_m = v, i

        # H-bridge state; during dead time the diodes follow the load current
        ph = t % 0.02
        if T_DEAD <= ph < 0.01:
            s = 1
        elif 0.01 + T_DEAD <= ph:
            s = -1
        else:
            s = -1 if i_lf > 0 else (1 if i_lf < 0 else 0)
        v_ab, v_sec, i_bus = s * v, s * v / N_TR, s * i_lf / N_TR

        i_d = 0.0
        if switch_on:
            i += (V_IN - (R_L + R_ON) * i) / L * ts
        else:
            if i > 0 or V_IN > v + V_D:
                i = max(i + (V_IN - (R_L + R_ON) * i - V_D - v) / L * ts, 0.0)
            i_d = i
        v = max(v + (i_d - i_bus) / C_BUS * ts, 0.0)
        i_lf += (v_sec - v_c - R_LF * i_lf) / LF * ts
        v_c += (i_lf - v_c / R_BULB) / CF * ts
        if k % 10 == 0:
            log.append((t, v, v_ab, v_sec, v_c))
    return np.array(log).T


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "cm"
    if mode not in ("cm", "vm"):
        sys.exit(__doc__)
    t, v_bus, v_ab, v_sec, v_bulb = simulate(mode)
    w = t >= T_END - 0.1
    x = np.abs(np.fft.rfft(v_bulb[w]))
    rms = lambda y: np.sqrt(np.mean(y**2))
    print(f"control mode      {mode}")
    print(f"DC bus (mean)     {v_bus[w].mean():.1f} V")
    print(f"bridge peak       {np.abs(v_ab[w]).max():.0f} V")
    print(f"secondary         {rms(v_sec[w]):.1f} V RMS")
    print(f"bulb              {rms(v_bulb[w]):.1f} V RMS, {rms(v_bulb[w])**2 / R_BULB:.1f} W")
    print(f"bulb THD          {100 * np.sqrt(np.sum(x[10::5][:49]**2)) / x[5]:.1f} %")
    np.savez(f"prototype_{mode}.npz", t=t, v_bus=v_bus, v_ab=v_ab, v_sec=v_sec, v_bulb=v_bulb)
