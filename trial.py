import json, os
import numpy as np, pandas as pd
from storage import *
folder = os.path.join(HERE, "data"); t = table(folder); out = {}
print("weeks", len(t), "missing weather", int(t[["heat","cool"]].isna().any(axis=1).sum()), [str(d.date()) for d in t.index[t[["heat","cool"]].isna().any(axis=1)]][:20])
start = t.index.get_indexer([pd.Timestamp("2018-01-05")], method="bfill")[0]
rows = []
for i in range(start, len(t)):
    if t[["heat","cool"]].iloc[i].isna().any(): continue
    f, k = forecast(t, i); rows.append((t.index[i], t["change"].iloc[i], f, five_year(t, i), t["heat"].iloc[i], k[1], k[2]))
r = pd.DataFrame(rows, columns="week change forecast five heat a b".split()).set_index("week")
new = r[r["change"].isna()]; r = r.dropna()
def s(x): return {"weeks": len(x), "ours": round(float((x.change-x.forecast).abs().mean()),1), "five_year": round(float((x.change-x.five).abs().mean()),1), "bias": round(float((x.change-x.forecast).mean()),1), "worst": round(float((x.change-x.forecast).abs().max()),1), "within_10": round(float(((x.change-x.forecast).abs()<=10).mean()),3), "within_20": round(float(((x.change-x.forecast).abs()<=20).mean()),3)}
out["all"] = s(r); 
for y,g in r.groupby(r.index.year): out[str(y)] = s(g)
w = r[r.index.month.isin([11,12,1,2,3])]; out["winter"] = s(w); out["rest"] = s(r.drop(w.index))
out["share_explained"] = round(float(1-((r.change-r.forecast)**2).sum()/((r.change-r.change.mean())**2).sum()),3)
out["share_explained_five"] = round(float(1-((r.change-r.five)**2).sum()/((r.change-r.change.mean())**2).sum()),3)
out["bcf_per_heating_degree_day"] = round(float(r.a.iloc[-1]),3); out["bcf_per_cooling"] = round(float(r.b.iloc[-1]),3)
out["worst_weeks"] = [(str(i.date()), x.change, round(x.forecast), round(x.five), x.heat) for i,x in r.assign(e=(r.change-r.forecast).abs()).nlargest(8,"e").iterrows()]
out["last8"] = [(str(i.date()), x.change, round(x.forecast), round(x.five)) for i,x in r.tail(8).iterrows()]
if len(new): out["next"] = (str(new.index[0].date()), round(float(new.forecast.iloc[0])), round(float(new.five.iloc[0])), float(new.heat.iloc[0]))
# one cold day read as zero
heat = weather(folder, "heat"); d = []
for i in range(start, len(t)-1):
    if t.index[i].month in (12,1,2) and not np.isnan(t["heat"].iloc[i]):
        day = heat.reindex(pd.date_range(t.index[i]-pd.Timedelta(days=6), t.index[i])); f,_ = forecast(t,i); g,_ = forecast(t,i,heat=t["heat"].iloc[i]-day.iloc[-1]); d.append(g-f)
out["one_day_as_zero"] = {"weeks": len(d), "mean": round(float(np.mean(d)),1), "max": round(float(np.max(d)),1)}
r.to_csv("weeks.csv"); json.dump(out, open("results.json","w"), indent=1); print(json.dumps(out, indent=0))
