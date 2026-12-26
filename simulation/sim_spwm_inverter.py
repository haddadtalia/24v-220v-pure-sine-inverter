"""Final design: 380 V DC link -> unipolar SPWM full bridge -> LC filter -> RL load.

Time-domain model with ideal switches and an ideal 380 V source. Runs three cases:
the original design without and with dead time, and the final design, which adds
dead-time compensation and a damping branch across the filter capacitor.

Usage: python sim_spwm_inverter.py        (about 30 s)
"""
import numpy as np

V_BUS, F_SW, F0 = 380.0, 20e3, 50.0
LF, R_LF, CF = 1.8e-3, 0.05, 14e-6       # output filter
R_DAMP, C_DAMP = 20.0, 14e-6             # series damping branch across CF
R_LOAD, L_LOAD = 15.488, 36.97e-3        # 2.5 kVA at cos(phi) = 0.8
T_DEAD = 1.5e-6
DT, T_END = 0.05e-6, 0.2                 # 1000 samples per carrier period
I_SOFT = 1.0                             # A, softens compensation near zero current


def simulate(ma, t_dead=0.0, compensate=False, damped=False):
    n = int(round(T_END / DT))
    per = int(round(1 / F_SW / DT))
    dead = int(round(t_dead / DT))
    k = np.arange(n)
    t = k * DT
    ref = (ma * np.sin(2 * np.pi * F0 * t)).tolist()
    carrier = (2 * np.abs(2 * (np.arange(per) / per) - 1) - 1).tolist()
    # each leg loses dead * V_BUS / per on average; same quantity in reference units
    boost = 2 * dead / per if compensate else 0.0

    i_l = v_c = i_o = v_d = shift = 0.0
    a = b = False
    since_a = since_b = dead             # samples since each leg last switched
    v_ab, v_out, i_out = np.empty(n), np.empty(n), np.empty(n)
    for j in range(n):
        c = j % per
        if boost and c % (per // 2) == 0:          # sample current at carrier peaks
            shift = boost * max(-1.0, min(1.0, i_l / I_SOFT))
        r = ref[j] + shift
        want_a, want_b = r > carrier[c], -r > carrier[c]
        since_a = 0 if want_a != a else since_a + 1
        since_b = 0 if want_b != b else since_b + 1
        a, b = want_a, want_b
        # both switches off: the diodes set the leg voltage from the current direction
        up_a = a if since_a >= dead else i_l < 0
        up_b = b if since_b >= dead else i_l > 0
        v = V_BUS * (up_a - up_b)
        di_l = (v - v_c - R_LF * i_l) / LF
        i_d = (v_c - v_d) / R_DAMP if damped else 0.0
        dv_c = (i_l - i_o - i_d) / CF
        di_o = (v_c - R_LOAD * i_o) / L_LOAD
        i_l += di_l * DT
        v_c += dv_c * DT
        i_o += di_o * DT
        v_d += i_d / C_DAMP * DT
        v_ab[j], v_out[j], i_out[j] = v, v_c, i_o
    return t, v_ab, v_out, i_out


def measure(t, v, i):
    """RMS, power and THD (to 50 kHz) over the last five 50 Hz cycles."""
    n = int(round(0.1 / DT))
    v, i = v[-n:], i[-n:]
    fv, fi = np.fft.rfft(v), np.fft.rfft(i)
    k1 = int(round(F0 * n * DT))
    harmonics = np.abs(fv[2 * k1:1001 * k1:k1])
    v_rms, i_rms, p = np.sqrt(np.mean(v**2)), np.sqrt(np.mean(i**2)), np.mean(v * i)
    return dict(v_rms=v_rms, i_rms=i_rms, p=p, s=v_rms * i_rms, pf=p / (v_rms * i_rms),
                thd=100 * np.sqrt(np.sum(harmonics**2)) / np.abs(fv[k1]))


CASES = {                                # (modulation index, dead time, compensation, damping)
    "ideal": (0.834, 0.0, False, False),
    "dead_time": (0.834, T_DEAD, False, False),
    "final": (0.834, T_DEAD, True, True),
}

if __name__ == "__main__":
    print(f"{'case':<13}{'m_a':>6}{'V RMS':>8}{'A RMS':>8}{'W':>7}{'VA':>7}{'pf':>6}{'THD %':>8}")
    saved = {}
    for name, (ma, td, comp, damp) in CASES.items():
        t, v_ab, v_out, i_out = simulate(ma, td, comp, damp)
        m = measure(t, v_out, i_out)
        print(f"{name:<13}{ma:>6.3f}{m['v_rms']:>8.1f}{m['i_rms']:>8.2f}{m['p']:>7.0f}"
              f"{m['s']:>7.0f}{m['pf']:>6.2f}{m['thd']:>8.2f}")
        saved.update({f"v_ab_{name}": v_ab, f"v_out_{name}": v_out, f"i_out_{name}": i_out})
    np.savez("spwm_result.npz", t=t[::10], **{k: x[::10] for k, x in saved.items()})
