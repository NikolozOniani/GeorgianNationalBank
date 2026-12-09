"""Draw manuscript Figure 2 from the September and monthly reserve coverage tests."""
import csv
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]


def plot_monthly_shortfalls(ax, full_stock_bn):
    with (ROOT / "reports/r7_frontier/rolling_protection.csv").open() as source:
        rows = sorted(
            (row for row in csv.DictReader(source)
             if row["months"] == "12" and row["stress"] == "scaled_sales"
             and float(row["from_september_gross_usdm"]) == 5000
             and float(row["to_september_gross_usdm"]) / 1000 == full_stock_bn
             and "2025-01" <= row["origin"] <= "2026-09"),
            key=lambda row: row["origin"],
        )
    dates = [date.fromisoformat(row["origin"] + "-01") for row in rows]
    proportional = [float(row["low_policy_shortfall_usdm"]) for row in rows]
    full = [float(row["high_policy_shortfall_usdm"]) for row in rows]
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


def main():
    with (ROOT / "reports/r7_frontier/policies.csv").open() as source:
        stocks = [float(row["september_gross_usdm"]) / 1000
                  for row in csv.DictReader(source) if row["fx_case"] == "central"]
    low, high = min(stocks), max(stocks)
    with (ROOT / "reports/r7_synthesis/reserve_stresses.csv").open() as source:
        stress = {row["stress"]: row for row in csv.DictReader(source)
                  if row["origin"] == "2026-09" and row["months"] == "12"}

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

    # The joint case uses the payment schedule with the bank call and the
    # portfolio values after discounting securities. Amounts in the files are USD millions.
    cases = [
        ("Public payments", "public_float", "public_float", "#292929", ":", "s"),
        ("Public payments and scaled sales", "scaled_sales", "scaled_sales", "#155779", "-", "o"),
        ("With scaled sales, bank call and securities haircut", "sales_bank100", "five_pct_security_haircut",
         "#80522c", "--", "^"),
    ]
    for label, dues_case, asset_case, color, style, marker in cases:
        need = float(stress[dues_case]["required_usable_usdm"])
        available_low = float(stress[asset_case]["without_purchases_usdm"])
        available_high = float(stress[asset_case]["with_purchases_usdm"])
        share_needed = (need - available_low) / (available_high - available_low)
        threshold = low + share_needed * (high - low)
        ax.plot([low, threshold, high], [(need - available_low) / 1000, 0, 0],
                color=color, linestyle=style, linewidth=1.65, label=label)
        ax.plot(threshold, 0, marker=marker, markerfacecolor="white",
                markeredgecolor=color, markersize=5, zorder=4)
        offset = {"public_float": (9, 23), "scaled_sales": (-56, 11),
                  "sales_bank100": (10, 26)}[dues_case]
        ax.annotate(f"{threshold:.3f}", (threshold, 0), xytext=offset,
                    textcoords="offset points", color=color, fontsize=8.8,
                    arrowprops={"arrowstyle": "-", "color": color, "lw": .65})
    ax.legend(loc="upper right", frameon=False, handlelength=3)
    plot_monthly_shortfalls(monthly_ax, high)
    target = ROOT / "manuscript/figures/figure_2_september_coverage.svg"
    fig.savefig(target, metadata={"Title": "Reserve holdings and twelve-month payment shortfalls",
                                  "Date": None})
    plt.close(fig)
    lines = target.read_text().splitlines()
    target.write_text("\n".join(line.rstrip() for line in lines) + "\n")


if __name__ == "__main__":
    main()
