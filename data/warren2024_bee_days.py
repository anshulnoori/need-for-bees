import re
from pathlib import Path

import numpy as np
import pandas as pd

raw = Path(__file__).parent
experiment = "Cherry20"
r = pd.read_csv(raw / "FullCherry19-20CropRecov.csv").rename(
    columns={"EPC(PC)": "EPC", "Location": "location"}
)
t = pd.read_csv(raw / "taginfocherry1920.csv")
t["treatment"] = t.treatment.str.strip()
r["EPC"] = r["EPC"].map(lambda s: re.sub(r"[^0-9a-z]", "", str(s).lower()))
t["EPC"] = t["EPC"].map(lambda s: re.sub(r"[^0-9a-z]", "", str(s).lower()))
t["location"] = t.experiment.map({"Cherry19": "Grove", "Cherry20": "Jericho"})
t["dateTagging"] = pd.to_datetime(t.dateTagging, dayfirst=True)
r["location"] = r.location.str.strip()
r["ReadTime"] = pd.to_datetime(r.ReadTime, dayfirst=True)
t = t[(t.treatment == "Open") & (t.experiment == experiment)]
r = r.merge(t[["EPC", "location"]], on=["EPC", "location"])
r["out"] = r[["ANT3", "ANT4"]].sum(axis=1)
r["into"] = r[["ANT1", "ANT2"]].sum(axis=1)
r["minute"] = r.ReadTime.dt.round("min")
r = r.sort_values(["EPC", "ReadTime"]).groupby(["EPC", "minute"], as_index=False).first()
r = r[r.groupby("EPC").EPC.transform("size") > 1].sort_values(["EPC", "ReadTime"])
r = r[(r.out - r.groupby("EPC").out.shift(-1)).abs().fillna(1) != 0].copy()
r["dt"] = r.groupby("EPC").ReadTime.diff().dt.total_seconds().div(60).fillna(0)
r["dt_next"] = r.groupby("EPC").dt.shift(-1)
trip = r.dt.where(r.out == 0, r.dt_next)
bad = (trip < 2) | (trip > 600)
r = r[~bad].merge(t, on=["EPC", "location"])
r["date"] = r.ReadTime.dt.normalize()
day = (
    r[r.into != 0]
    .groupby(["EPC", "date", "dateTagging", "lat"], as_index=False)
    .agg(outside=("dt", "sum"))
)
day["age"] = (day.date - day.dateTagging.dt.normalize()).dt.days
temps = pd.read_csv(raw / "warren2024_temperatures.csv", parse_dates=["date"])
T = {(round(x.lat, 4), x.date): x.T for x in temps.itertuples()}
rows = []
for (_, tagged, lat), g in day.groupby(["EPC", "dateTagging", "lat"]):
    starts = g.age[g.outside > 20]
    first = starts.min() if len(starts) else np.nan
    last = first if len(starts) else g.age.max()
    for k in range(int(last) + 1):
        rows.append(
            (k, T[(round(lat, 4), tagged.normalize() + pd.Timedelta(days=k))], int(k == first))
        )
pd.DataFrame(rows, columns=["k", "T", "y"]).to_csv(raw / "warren2024_bee_days.csv", index=False)
