"""Stage 1 check: does the push-pull converter reach 380 V at the lowest battery voltage?

Switched model with ideal switches, a full-bridge rectifier and an averaged 2 kW load.
D is the total fraction of the period in which either primary switch conducts, so the
rectified secondary is n*V_in for a fraction D and V_bus = n*D*V_in - V_rect.
"""
F_SW, L_O, C_BUS, R_LOAD = 25e3, 1e-3, 1360e-6, 380**2 / 2000   # L_O is an assumed value
V_RECT = 4.0                             # two diode drops


def bus_voltage(n, duty, v_in, t_end=0.4, steps=100):
    half = 1 / F_SW / 2                  # one pulse per half period
    dt = half / steps
    i = v = total = 0.0
    count = int(t_end / dt)
    tail = count // 4
    for k in range(count):
        v_rect = n * v_in if (k % steps) < duty * steps else 0.0
        i = max(i + (v_rect - V_RECT - v) / L_O * dt, 0.0)
        v += (i - v / R_LOAD) / C_BUS * dt
        if k >= count - tail:
            total += v
    return total / tail


if __name__ == "__main__":
    print("battery 21 V, duty 0.85")
    for n in (11, 22):
        print(f"  n = {n}: V_bus = {bus_voltage(n, 0.85, 21.0):.0f} V maximum")
