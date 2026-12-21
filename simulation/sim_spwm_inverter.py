"""Final design: 380 V DC link -> unipolar SPWM full bridge -> LC filter -> RL load.

Time-domain model with ideal switches. The DC link is an ideal 380 V source
(the push-pull stage, dead time and switch losses are not modelled).

Usage: python sim_spwm_inverter.py [modulation_index]     (default 0.834)
"""
import sys
import numpy as np

V_BUS, F_SW, F0 = 380.0, 20e3, 50.0
LF, R_LF, CF = 1.8e-3, 0.05, 14e-6       # output filter
R_LOAD, L_LOAD = 15.488, 36.97e-3        # 2.5 kVA at cos(phi) = 0.8
DT, T_END = 0.25e-6, 0.2                 # 200 samples per carrier period


def simulate(ma):
    n = int(round(T_END / DT))
    t = np.arange(n) * DT
    ref = ma * np.sin(2 * np.pi * F0 * t)
    carrier = 2 * np.abs(2 * ((t * F_SW) % 1) - 1) - 1
    leg_a = np.where(ref > carrier, V_BUS, 0.0)
    leg_b = np.where(-ref > carrier, V_BUS, 0.0)
    v_ab = leg_a - leg_b

    i_l = v_c = i_o = 0.0
    v_out, i_out = np.empty(n), np.empty(n)
    for k, v in enumerate(v_ab.tolist()):
        di_l = (v - v_c - R_LF * i_l) / LF
        dv_c = (i_l - i_o) / CF
        di_o = (v_c - R_LOAD * i_o) / L_LOAD
        i_l += di_l * DT
        v_c += dv_c * DT
        i_o += di_o * DT
        v_out[k], i_out[k] = v_c, i_o
    return t, v_ab, v_out, i_out


def measure(t, v, i):
    """RMS, power and THD over the last five 50 Hz cycles."""
    w = t >= T_END - 0.1 - DT / 2
    v, i = v[w], i[w]
    n = len(v)
    fv, fi = np.fft.rfft(v), np.fft.rfft(i)
    k1 = int(round(F0 * n * DT))
    harmonics = np.abs(fv[2 * k1:1001 * k1:k1])     # 2nd to 1000th (50 kHz)
    v_rms, i_rms, p = np.sqrt(np.mean(v**2)), np.sqrt(np.mean(i**2)), np.mean(v * i)
    return dict(v_rms=v_rms, i_rms=i_rms, p=p, s=v_rms * i_rms, pf=p / (v_rms * i_rms),
                lag=np.degrees(np.angle(fv[k1]) - np.angle(fi[k1])),
                thd=100 * np.sqrt(np.sum(harmonics**2)) / np.abs(fv[k1]))


if __name__ == "__main__":
    ma = float(sys.argv[1]) if len(sys.argv) > 1 else 0.834
    t, v_ab, v_out, i_out = simulate(ma)
    m = measure(t, v_out, i_out)
    print(f"modulation index  {ma:.3f}")
    print(f"output voltage    {m['v_rms']:.1f} V RMS")
    print(f"output current    {m['i_rms']:.2f} A RMS, lagging {m['lag']:.1f} deg")
    print(f"power             {m['p']:.0f} W / {m['s']:.0f} VA (pf {m['pf']:.2f})")
    print(f"voltage THD       {m['thd']:.2f} %")
    np.savez("spwm_result.npz", t=t, v_ab=v_ab, v_out=v_out, i_out=i_out)
