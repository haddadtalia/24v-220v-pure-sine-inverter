"""Redraws the result figures in ../images (run the simulations first)."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

NAVY, TEAL, GREY = "#16243B", "#0E9F9A", "#8A94A6"
plt.rcParams.update({"axes.grid": True, "grid.color": "#D9DEE7", "axes.titleweight": "bold"})

if os.path.exists("spwm_result.npz"):
    d = np.load("spwm_result.npz")
    ms = d["t"] * 1e3
    w, zoom = ms >= 160, (ms >= 164) & (ms <= 164.5)
    fig, ax = plt.subplots(3, 1, figsize=(9, 7.4), layout="constrained")
    ax[0].plot(ms[zoom], d["v_ab_final"][zoom], color=NAVY, lw=1)
    ax[0].set(title="H-bridge output (0.5 ms zoom)", ylabel="V")
    ax[1].plot(ms[w], d["v_out_dead_time"][w], color=GREY, lw=1.4, label="dead time only")
    ax[1].plot(ms[w], d["v_out_final"][w], color=TEAL, lw=1.8, label="with compensation and damping")
    ax[1].set(title="Output voltage with 1.5 µs dead time", ylabel="V")
    ax[1].legend(loc="upper right", fontsize=8.5)
    ax[2].plot(ms[w], d["i_out_final"][w], color=NAVY)
    ax[2].set(title="Load current, final design", ylabel="A", xlabel="time [ms]")
    fig.savefig("../images/final-waveforms.png", dpi=170)

    fig, ax = plt.subplots(figsize=(9, 3.8), layout="constrained")
    n = int(round(0.1 / (d["t"][1] - d["t"][0])))
    order = np.arange(2, 31)
    for name, color, label, dx in (("dead_time", GREY, "dead time only", -0.2),
                                   ("final", TEAL, "with compensation and damping", 0.2)):
        x = np.abs(np.fft.rfft(d[f"v_out_{name}"][-n:]))
        ax.bar(order + dx, 100 * x[order * 5] / x[5], width=0.4, color=color, label=label)
    ax.set(title="Output voltage harmonics", xlabel="harmonic order (1 = 50 Hz)", ylabel="% of fundamental")
    ax.legend()
    fig.savefig("../images/final-spectrum.png", dpi=170)
    print("saved final-waveforms.png and final-spectrum.png")

if os.path.exists("prototype_vm.npz") and os.path.exists("prototype_cm.npz"):
    fig, ax = plt.subplots(figsize=(9, 3.4), layout="constrained")
    for mode, color, label in (("vm", GREY, "voltage-mode PI, 2 µs step"),
                               ("cm", TEAL, "average current-mode control, 1 µs step")):
        d = np.load(f"prototype_{mode}.npz")
        ax.plot(d["t"] * 1e3, d["v_bus"], color=color, label=label)
    ax.axhline(380, color=NAVY, ls="--", lw=0.9)
    ax.set(title="Prototype boost stage: DC bus voltage", xlabel="time [ms]", ylabel="V")
    ax.legend()
    fig.savefig("../images/control-comparison.png", dpi=170)
    print("saved control-comparison.png")
