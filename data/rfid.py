import re
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

raw = Path(__file__).parent


def tag(s: object) -> str:
    return re.sub(r"[^0-9a-z]", "", str(s).lower())


def bee_days(r: pd.DataFrame, t: pd.DataFrame, name: str) -> None:
    # Trips from Colin et al.'s RFID reads; Prado et al.'s trip filter (2 s to 180 min).
    r["out"] = r[["ANT3", "ANT4"]].sum(axis=1)
    r["into"] = r[["ANT1", "ANT2"]].sum(axis=1)
    r["minute"] = r.ReadTime.dt.round("min")
    r = r.sort_values(["EPC", "ReadTime"]).groupby(["EPC", "minute"], as_index=False).first()
    r = r[r.groupby("EPC").EPC.transform("size") > 1].sort_values(["EPC", "ReadTime"])
    r = r[(r.out - r.groupby("EPC").out.shift(-1)).abs().fillna(1) != 0].copy()
    r["dt"] = r.groupby("EPC").ReadTime.diff().dt.total_seconds().fillna(0)
    r["dt_next"] = r.groupby("EPC").dt.shift(-1)
    trip = r.dt.where(r.out == 0, r.dt_next)
    r = r[~((trip < 2) | (trip > 180 * 60))].merge(
        t[["EPC", "location", "dateTagging", "lat"]], on=["EPC", "location"]
    )

    # Daily time-activity budget: number of trips, mean duration, mean time of day
    trips = r[r.into != 0].copy()
    trips["start"] = trips.ReadTime - pd.to_timedelta(trips.dt, unit="s")
    trips["age"] = (trips.start.dt.normalize() - trips.dateTagging.dt.normalize()).dt.days
    trips["tod"] = (trips.start - trips.start.dt.normalize()).dt.total_seconds()
    budget = trips.groupby(["EPC", "dateTagging", "lat", "age"], as_index=False).agg(
        Number=("dt", "size"), Duration=("dt", "mean"), Time=("tod", "mean")
    )
    budget["name"] = budget.EPC + "_" + budget.dateTagging.dt.strftime("%Y%m%d")
    budget.to_csv(raw / f"{name}_budget.csv", index=False)

    # Age at onset of foraging with the aof R package
    subprocess.run(
        ["Rscript", raw / "aof.R", raw / f"{name}_budget.csv", raw / f"{name}_aof.csv"],
        check=True,
    )
    aof = pd.read_csv(raw / f"{name}_aof.csv").set_index("name").AOF

    # One row per bee per day until her first foraging day, or her last flight day
    temps = pd.read_csv(raw / f"{name}_temperatures.csv", parse_dates=["date"])
    T = {(round(x.lat, 4), x.date): x.T for x in temps.itertuples()}
    rows = []
    for (bee, tagged, lat), g in budget.groupby(["name", "dateTagging", "lat"]):
        first = np.floor(aof[bee]) if pd.notna(aof[bee]) else np.nan
        last = first if pd.notna(first) else g.age.max()
        for k in range(int(last) + 1):
            rows.append(
                (k, T[(round(lat, 4), tagged.normalize() + pd.Timedelta(days=k))], int(k == first))
            )
    pd.DataFrame(rows, columns=["k", "T", "y"]).to_csv(raw / f"{name}_bee_days.csv", index=False)
