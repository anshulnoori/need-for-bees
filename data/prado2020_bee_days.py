from pathlib import Path

import numpy as np
import pandas as pd

raw = Path(__file__).parent
b = pd.read_csv(raw / "Bee_Life_History_Traits_RSOS.csv", sep=";", decimal=",")
b = b[b.LSP.notna()]
b["site"] = np.where(b.experiment == "alberto2018", "B", "A")
b["tagged"] = pd.to_datetime(b.Date_intro, dayfirst=True)
temps = pd.read_csv(raw / "prado2020_temperatures.csv", parse_dates=["date"])
T = {(x.site, x.date): x.T for x in temps.itertuples()}
rows = []
for x in b.itertuples():
    first = np.floor(x.AFF) if pd.notna(x.AFF) else np.nan
    last = first if pd.notna(x.AFF) else np.floor(x.LSP)
    for k in range(int(last) + 1):
        rows.append((k, T[(x.site, x.tagged + pd.Timedelta(days=k))], int(k == first)))
pd.DataFrame(rows, columns=["k", "T", "y"]).to_csv(raw / "prado2020_bee_days.csv", index=False)
