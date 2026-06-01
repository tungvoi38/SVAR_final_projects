import matplotlib.pyplot as plt


def plot_irf(irf_long, impulse, responses, irftype="csirf", title=None, path=None):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    data = irf_long[(irf_long["impulse"].eq(impulse)) & (irf_long["irftype"].eq(irftype))]
    for r in responses:
        d = data[data["response"].eq(r)].sort_values("step")
        ax.plot(d["step"], d["value"], label=r)
    ax.axhline(0, linewidth=0.8)
    ax.set_xlabel("Months")
    ax.set_ylabel(irftype.upper())
    ax.set_title(title or f"{irftype.upper()} to {impulse}")
    ax.legend()
    fig.tight_layout()
    if path:
        fig.savefig(path, dpi=150)
    return fig, ax
