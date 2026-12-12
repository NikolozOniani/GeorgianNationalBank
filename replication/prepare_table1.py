"""Select the paper's Table 1 inputs and independent R1 benchmarks. Repository only."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "replication/package"
DATA = ROOT / "data/derived/episode_2026_11_09"
R1 = ROOT / "reports/r1_2026_11_10"


def csv_bytes(fields, rows):
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(fields)
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def extract():
    locks = json.loads((R1 / "inputs.lock.json").read_text())
    for item in json.loads((R1 / "catalogue.json").read_text()):
        locks[(R1 / item["file"]).relative_to(ROOT).as_posix()] = item["sha256"]

    def checked(path):
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != locks[path.relative_to(ROOT).as_posix()]:
            raise ValueError(f"Changed research input: {path.name}")
        return raw.decode("utf-8")

    def rows(path):
        return csv.DictReader(io.StringIO(checked(path)))

    fields = ("month", "auction_purchases_usdm", "auction_sales_usdm",
              "nonauction_net_purchases_usdm", "options_exercised_usdm", "nbg_swap_usdm")
    flows = [tuple(row[k] for k in fields) for row in rows(DATA / "intervention_monthly.csv")
             if "2025-01" <= row["month"] <= "2026-09"]
    accounts = [(r["date"], "gross_reserves", r["reserves_usdm"], r["source_id"])
                for r in rows(DATA / "reserve_stocks_monthly.csv")
                if r["date"] in ("2024-12-31", "2025-12-31")]
    accounts.extend((r["date"], "reserve_transactions", r["value"], r["source_id"])
                    for r in rows(DATA / "bop_bpm6.csv")
                    if r["date"] == "2025" and r["series_row"] == "39")
    accounts.extend((r["year"], r["series"], r["value"], r["source_id"])
                    for r in rows(R1 / "annual_report_observations.csv")
                    if r["year"] == "2025" and r["series"] in
                    ("government_fx_expenditure", "government_fx_loans_grants"))
    if (len(flows), len(accounts)) != (21, 5):
        raise ValueError("Unexpected Table 1 sample")

    sources = {r["id"]: r for r in json.loads(checked(ROOT / "data/source_manifest.json"))}
    register = []
    for file, key, period, locator in [
        ("intervention.csv", "fx_market", "2025-01 to 2026-09",
         "FEX, USD_Buy-eng C:D and USD_Sell-eng C:E, rows 117–137"),
        ("reserve_accounts.csv", "reserve_assets", "2024-12 and 2025-12",
         "OIR, first sheet B355 and B367, USD thousands divided by 1000"),
        ("reserve_accounts.csv", "bop_bpm6", "2025", "BOP-6, BOP–BPM6(short) EA39"),
        ("reserve_accounts.csv", "annual2025", "2025", "Annual report pp. 47–48, approximate flows"),
    ]:
        src = sources[key]
        if locks[src["local_path"]] != src["sha256"]:
            raise ValueError(f"Conflicting source pins for {key}")
        register.append((file, key, "National Bank of Georgia", src["url"], period,
                         src["retrieved_utc"], src["sha256"], locator))

    # The numerical references come from the existing accounting checkpoint,
    # independently of the new package code. Both panels use the same 2025 net flow.
    reference = []
    for r in rows(R1 / "episode_totals.csv"):
        for field in ("purchases_lower_bound_usdm", "sales_lower_bound_usdm", "net_purchases_usdm"):
            reference.append((r["window"] + "." + field, r[field]))
    bridge = {r["component"]: r["value_usdm"] for r in rows(R1 / "annual_2025_refined_bridge.csv")}
    for key in ("government_inflows_approx", "government_outflows_approx",
                "remaining_transaction_residual_approx", "bop_transactions",
                "all_nontransaction_residual", "reserve_change"):
        reference.append((key, bridge[key]))

    return {
        "data/intervention.csv": csv_bytes(fields, flows),
        "data/reserve_accounts.csv": csv_bytes(("period", "series", "value_usdm", "source_id"), accounts),
        "data/sources.csv": csv_bytes(("input_file", "source_id", "provider", "source_url",
                                       "observation_period", "retrieved_utc", "source_sha256",
                                       "source_locator"), register),
        "output/table1.csv": csv_bytes(("calculation", "value_usdm"), reference),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="update only the four package extracts")
    args = parser.parse_args()
    for filename, payload in extract().items():
        target = PACKAGE / filename
        if args.write:
            target.write_bytes(payload)
        elif target.read_bytes() != payload:
            raise SystemExit(f"Package differs from pinned extract: {filename}")
    print("Wrote Table 1 extracts." if args.write else "Table 1 extracts match the pinned research files.")
