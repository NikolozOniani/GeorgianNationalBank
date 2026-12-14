"""Prepare provider series locally. Only an explicit --prepare can contact a provider."""
import csv
from datetime import datetime, date
from decimal import Decimal
from hashlib import sha256
import io
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "local-inputs" / "monthly.json"
NAMES = ("vix", "sofr")


def sources():
    with (ROOT / "data/sources.csv").open(encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["access"] == "local"]
    if sorted(r["source_id"] for r in rows) != sorted(NAMES):
        raise ValueError("Incomplete local input register")
    return {r["source_id"]: r for r in rows}


def digest(series, places):
    # Fixed decimals and ISO dates make hashes independent of provider layout.
    text = "".join(f"{day},{series[day]:.{places}f}\n" for day in sorted(series))
    return sha256(text.encode("ascii")).hexdigest()


def records(name, raw):
    text = raw.decode("utf-8-sig")
    if name == "vix":
        for r in csv.DictReader(io.StringIO(text)):
            yield datetime.strptime(r["DATE"], "%m/%d/%Y").date(), r["CLOSE"]
    else:
        document = json.loads(text, parse_float=Decimal)
        if not isinstance(document, dict) or not isinstance(document.get("refRates"), list):
            raise ValueError("Expected a SOFR JSON file containing refRates")
        for r in document["refRates"]:
            if r.get("type", "SOFR") != "SOFR":
                raise ValueError("Unexpected rate type in SOFR file")
            yield date.fromisoformat(r["effectiveDate"]), r["percentRate"]


def aggregate(spec, raw):
    name = spec["source_id"]
    first, last = spec["observation_period"].split(" to ")
    daily = {}
    for day, value in records(name, raw):
        key = day.isoformat()
        if first <= key[:7] <= last:
            x = Decimal(str(value))
            if key in daily or not x.is_finite() or x != x.quantize(Decimal("0.01")):
                raise ValueError(f"Duplicate date or invalid {name} value on {day}")
            daily[key] = x
    if digest(daily, 2) != spec["daily_sha256"]:
        raise ValueError(f"{name} observations differ for {first} through {last}. "
                         "Supply the original vintage. Do not substitute revised observations.")
    groups = {}
    for day in sorted(daily):
        groups.setdefault(day[:7], []).append(float(daily[day]))
    monthly = {m: round(sum(v)/len(v), 9) for m, v in groups.items()}
    if digest(monthly, 9) != spec["monthly_sha256"]:
        raise ValueError(f"{name} monthly means differ from the study")
    print(f"{name} verified for {len(daily)} days and {len(monthly)} months.")
    return monthly


def prepare(paths):
    specs = sources()
    series = {}
    for i, name in enumerate(NAMES):
        spec = specs[name]
        if paths:
            raw = Path(paths[i]).read_bytes()
        else:
            print(f"Requesting {name} from {spec['provider']}...")
            with urlopen(spec["source_url"], timeout=60) as response:
                raw = response.read()
        if sha256(raw).hexdigest() != spec["source_sha256"]:
            print(f"{name} file differs from the original download. Checking the study window.")
        series[name] = aggregate(spec, raw)
    # Commit only verified means, never the raw downloads or partial preparations.
    LOCAL.parent.mkdir(exist_ok=True)
    with NamedTemporaryFile(dir=LOCAL.parent, delete_on_close=False) as tmp:
        tmp.write((json.dumps(series, sort_keys=True, allow_nan=False) + "\n").encode())
        tmp.close()
        Path(tmp.name).replace(LOCAL)


def load():
    if not LOCAL.is_file():
        raise ValueError("Local series missing. See README.md and run python replicate.py --prepare first.")
    series = json.loads(LOCAL.read_text(encoding="utf-8"))
    if not isinstance(series, dict) or set(series) != set(NAMES):
        raise ValueError("Incomplete local inputs")
    for name, spec in sources().items():
        values = series[name]
        if (not isinstance(values, dict) or any(type(x) not in (float, int) or x != round(x, 9)
                                                 for x in values.values())
                or digest(values, 9) != spec["monthly_sha256"]):
            raise ValueError(f"Local {name} means changed. Repeat --prepare.")
    return series
