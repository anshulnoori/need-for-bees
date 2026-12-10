import pandas as pd
from rfid import bee_days, raw, tag

r = pd.read_csv(raw / "FullCherry19-20CropRecov.csv").rename(
    columns={"EPC(PC)": "EPC", "Location": "location"}
)
t = pd.read_csv(raw / "taginfocherry1920.csv")
t["treatment"] = t.treatment.str.strip()
r["EPC"] = r.EPC.map(tag)
t["EPC"] = t.EPC.map(tag)
t["location"] = t.experiment.map({"Cherry19": "Grove", "Cherry20": "Jericho"})
t["dateTagging"] = pd.to_datetime(t.dateTagging, dayfirst=True)
r["location"] = r.location.str.strip()
r["ReadTime"] = pd.to_datetime(r.ReadTime, dayfirst=True)
t = t[(t.treatment == "Open") & (t.experiment == "Cherry20")]
bee_days(r.merge(t[["EPC", "location"]], on=["EPC", "location"]), t, "warren2024")
