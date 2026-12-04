"""Draw manuscript Figure 1 from the monthly accounts for the three calibrations."""
import csv
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
CASES = ("conservative", "central", "aggressive")


def main():
    with (ROOT / "reports/r7_synthesis/monthly_accounts.csv").open() as source:
        accounts = {(row["month"], row["fx_case"]): row for row in csv.DictReader(source)}
    months = sorted({month for month, case in accounts})
    central = [accounts[month, "central"] for month in months]
    observed = [float(row["observed_quote"]) for row in central]
    purchases = [float(row["min_purchases_removed_usdm"]) for row in central]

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
            values = [float(accounts[month, label]["without_purchases_quote"]) for month in months]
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

    output = ROOT / "manuscript/figures/figure_1_lari_paths.svg"
    output.parent.mkdir(exist_ok=True)
    fig.savefig(output, metadata={"Date": None, "Title": "Dollar purchases and the monthly lari"})
    plt.close(fig)
    lines = output.read_text().splitlines()
    output.write_text("\n".join(line.rstrip() for line in lines) + "\n")


if __name__ == "__main__":
    main()
