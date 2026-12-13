"""Draw both manuscript figures from freshly computed series."""
from datetime import date

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def save(fig, path, title):
    fig.savefig(path, metadata={"Date": None, "Title": title})
    plt.close(fig)
    lines = path.read_text(encoding="utf-8").splitlines()
    path.write_text("\n".join(line.rstrip() for line in lines) + "\n", encoding="utf-8", newline="\n")


def lari(rows, directory):
    plt.rcdefaults()
    months = [r["month"] for r in rows]
    observed = [r["observed"] for r in rows]
    purchases = [r["purchases"] for r in rows]
    CASES = ("conservative", "central", "aggressive")
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.spines.left": False, "axes.edgecolor": "#858585",
        "axes.linewidth": 0.6, "svg.fonttype": "none",
        "svg.hashsalt": "lari-monthly-paths",
    })
    fig, (rates, flows) = plt.subplots(
        2, 1, figsize=(7.4, 4.9), sharex=True, height_ratios=(1.8, 1)
    )
    fig.subplots_adjust(left=.115, right=.755, top=.925, bottom=.13, hspace=.36)
    for ax in (rates, flows):
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#dedede", linewidth=.5)
        ax.tick_params(axis="y", length=0, pad=4)
        ax.set_xlim(-.55, len(months) - .45)

    rates.set_title("A. Month-end exchange rate", loc="left", fontweight="bold", fontsize=10)
    rates.set_ylabel("GEL per US dollar")
    rates.set_ylim(2.0, 2.92)
    rates.set_yticks([2.0, 2.2, 2.4, 2.6, 2.8])
    rates.spines["bottom"].set_visible(False)
    rates.tick_params(axis="x", bottom=False)
    styles = {
        "conservative": ("#80522c", (0, (1, 1.5))),
        "central": ("#155779", (0, (6, 2))),
        "aggressive": ("#406454", (0, (6, 2, 1.3, 2))),
    }
    for label in (*CASES, "observed"):
        if label == "observed":
            values, color, style = observed, "#181818", "-"
        else:
            values = [r[label] for r in rows]
            color, style = styles[label]
        rates.plot(range(len(months)), values, color=color, linestyle=style, linewidth=1.7)
        rates.annotate(
            f"{label.capitalize()}  {values[-1]:.4f}",
            (len(months) - 1, values[-1]), xytext=(7, 0),
            textcoords="offset points", va="center", color=color, fontsize=8.6,
        )

    flows.set_title("B. Minimum gross dollar purchases", loc="left", fontweight="bold", fontsize=10)
    flows.bar(range(len(months)), purchases, width=.68, color="#657a83")
    flows.set_ylim(0, 680)
    flows.set_yticks([0, 200, 400, 600])
    flows.set_ylabel("USD million")
    dates = [date.fromisoformat(month + "-01") for month in months]
    ticks = [i for i, d in enumerate(dates) if d.month in (1, 4, 7, 10) or i == len(dates) - 1]
    labels = [
        dates[i].strftime("%b\n%Y" if dates[i].month == 1 or i == len(dates) - 1 else "%b")
        for i in ticks
    ]
    flows.set_xticks(ticks, labels)
    flows.tick_params(axis="x", length=3, width=.6)


    save(fig, directory / "figure_1_lari_paths.svg", "Dollar purchases and the monthly lari")


def plot_monthly_shortfalls(ax, full_stock_bn, rows):
    dates = [date.fromisoformat(row["month"] + "-01") for row in rows]
    proportional = [row["gap_target"] for row in rows]
    full = [row["gap_full"] for row in rows]
    x = range(len(dates))
    ax.vlines(x, full, proportional, color="#87949a", linewidth=1.25)
    # A small filled diamond inside an open circle shows when both policies give the same gap.
    ax.scatter(x, proportional, s=34, marker="o", facecolors="white", edgecolors="#155779",
               linewidths=1.3, zorder=3, label="USD 5 billion, proportional purchases")
    ax.scatter(x, full, s=9, marker="D", color="#292929", zorder=4,
               label=f"USD {full_stock_bn:.3f} billion, full purchases")

    ax.spines["top"].set_visible(False)
    ax.set_title("B. Shortfalls if the stress began at each month-end", loc="left",
                 fontsize=10, fontweight="bold")
    ax.set(xlim=(-.45, len(dates) - .55), ylim=(-26, 590),
           xlabel="Month-end at start of twelve-month stress",
           ylabel="Twelve-month shortfall (USD million)")
    ax.set_yticks(range(0, 501, 100))
    ticks = [i for i, d in enumerate(dates) if d.month in (1, 4, 7, 10) or i == len(dates) - 1]
    labels = [dates[i].strftime("%b\n%Y" if dates[i].month == 1 else "%b") for i in ticks]
    ax.set_xticks(ticks, labels)
    ax.set_xticks(x, minor=True)
    ax.tick_params(axis="x", length=3)
    ax.tick_params(axis="x", which="minor", length=2)
    largest = max(x, key=lambda i: proportional[i] - full[i])
    reduction = proportional[largest] - full[largest]
    ax.annotate(f"{dates[largest]:%B} gap falls by USD {reduction:.0f}m",
                (largest, proportional[largest]),
                xytext=(16, 4), textcoords="offset points", va="center", fontsize=8.4,
                arrowprops={"arrowstyle": "-", "color": "#606060", "lw": .65})
    ax.legend(loc="upper right", frameon=False, fontsize=8.5,
              title="September 2026 gross reserves", title_fontsize=8.5)


def protection(rows, coverage, directory):
    plt.rcdefaults()
    low, high = coverage["stock_low"]/1000, coverage["stock_full"]/1000
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9, "svg.fonttype": "none",
        "svg.hashsalt": "september-coverage", "axes.spines.right": False,
        "axes.linewidth": .6, "axes.edgecolor": "#858585",
    })
    fig, (ax, monthly_ax) = plt.subplots(2, 1, figsize=(7.4, 6.3), height_ratios=(1.1, 1))
    fig.subplots_adjust(left=.115, right=.975, bottom=.12, top=.86, hspace=.67)
    for panel in (ax, monthly_ax):
        panel.set_axisbelow(True)
        panel.grid(axis="y", color="#dedede", linewidth=.55)
        panel.spines["left"].set_visible(False)
        panel.tick_params(axis="y", length=0)
    ax.set_title("A. September 2026 coverage thresholds", loc="left", y=1.32,
                 fontsize=10, fontweight="bold")
    ax.set(xlim=(low - .08, high + .08), ylim=(-.13, 3.04),
           xlabel="September gross reserves (USD billion)",
           ylabel="Twelve-month shortfall (USD billion)")
    ax.set_xticks([3, 4, 5, 6, 7, 8])
    ax.set_yticks([0, .5, 1, 1.5, 2, 2.5, 3])
    share_axis = ax.secondary_xaxis("top", functions=(
        lambda stock: 100 * (stock - low) / (high - low),
        lambda share: low + (high - low) * share / 100,
    ))
    share_axis.set_xticks([0, 25, 50, 75, 100])
    share_axis.set_xlabel("Share of monthly minimum purchases retained (%)", labelpad=6)

    cases = [
        ("Public payments", "public", "#292929", ":", "s"),
        ("Public payments and scaled sales", "scaled", "#155779", "-", "o"),
        ("With scaled sales, bank call and securities haircut", "joint", "#80522c", "--", "^"),
    ]
    for label, key, color, style, marker in cases:
        threshold = coverage[key+"_threshold"] / 1000
        opening_gap = coverage[key+"_gap"] / 1000
        ax.plot([low, threshold, high], [opening_gap, 0, 0],
                color=color, linestyle=style, linewidth=1.65, label=label)
        ax.plot(threshold, 0, marker=marker, markerfacecolor="white",
                markeredgecolor=color, markersize=5, zorder=4)
        offset = {"public": (9, 23), "scaled": (-56, 11),
                  "joint": (10, 26)}[key]
        ax.annotate(f"{threshold:.3f}", (threshold, 0), xytext=offset,
                    textcoords="offset points", color=color, fontsize=8.8,
                    arrowprops={"arrowstyle": "-", "color": color, "lw": .65})
    ax.legend(loc="upper right", frameon=False, handlelength=3)
    plot_monthly_shortfalls(monthly_ax, high, rows)
    save(fig, directory / "figure_2_september_coverage.svg", "Reserve holdings and twelve-month payment shortfalls")
