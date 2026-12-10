import pandas as pd
from rfid import bee_days, raw, tag

r = pd.read_excel(raw / "Data-controls.xlsx").rename(columns={"EPC(PC)": "EPC"})
t = pd.read_excel(raw / "Tags-controls-only.xlsx")
r["EPC"] = r.EPC.map(tag)
t["EPC"] = t.EPC.map(tag)
t = t[(t.treatment == "control") & t.EPC.isin(r.EPC) & (t.EPC != "300833b2ddd906c000000000")]
bee_days(r[r.EPC.isin(t.EPC)].copy(), t, "colin2022")
