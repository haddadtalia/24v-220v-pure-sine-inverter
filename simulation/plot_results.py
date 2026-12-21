"""Plot whatever result files exist in this folder (run the simulations first)."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

NAVY, TEAL, GREY = "#16243B", "#0E9F9A", "#8A94A6"
plt.rcParams.update({"axes.grid": True, "grid.color": "#D9DEE7"})

if os.path.exists("spwm_result.npz"):
    d = np.load("spwm_result.npz")
    ms = d["t"] * 1e3
    zoom, w = (ms >= 164) & (ms <= 166), ms >= 160
    fig, ax = plt.subplots(3, 1, figsize=(9, 7), layout="constrained")
    ax[0].plot(ms[zoom], d["v_ab"][zoom], color=NAVY, lw=0.8)
    ax[0].set(title="H-bridge output (2 ms zoom)", ylabel="V")
    ax[1].plot(ms[w], d["v_out"][w], color=TEAL)
    ax[1].set(title="Output voltage after the LC filter", ylabel="V")
    ax[2].plot(ms[w], d["i_out"][w], color=NAVY)
    ax[2].set(title="Load current", ylabel="A", xlabel="time [ms]")
    fig.savefig("plot_spwm.png", dpi=150)
    print("saved plot_spwm.png")

runs = [(m, c, l) for m, c, l in (("vm", GREY, "voltage-mode PI"), ("cm", TEAL, "average current-mode"))
        if os.path.exists(f"prototype_{m}.npz")]
if runs:
    fig, ax = plt.subplots(figsize=(9, 3.6), layout="constrained")
    for m, c, label in runs:
        d = np.load(f"prototype_{m}.npz")
        ax.plot(d["t"] * 1e3, d["v_bus"], color=c, label=label)
    ax.axhline(380, color=NAVY, ls="--", lw=0.9)
    ax.set(title="Prototype boost stage: DC bus voltage", xlabel="time [ms]", ylabel="V")
    ax.legend()
    fig.savefig("plot_control.png", dpi=150)
    print("saved plot_control.png")
