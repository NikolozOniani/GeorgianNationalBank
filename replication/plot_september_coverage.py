"""Draw manuscript Figure 2 from the September policy and stress calculations."""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]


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
    fig, ax = plt.subplots(figsize=(7.4, 3.7))
    fig.subplots_adjust(left=.105, right=.97, bottom=.17, top=.82)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#dedede", linewidth=.55)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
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
    target = ROOT / "manuscript/figures/figure_2_september_coverage.svg"
    fig.savefig(target, metadata={"Title": "September 2026 reserve coverage", "Date": None})
    plt.close(fig)
    lines = target.read_text().splitlines()
    target.write_text("\n".join(line.rstrip() for line in lines) + "\n")


if __name__ == "__main__":
    main()
