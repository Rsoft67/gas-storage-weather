"""How much of the weekly change in US gas storage is only the weather?

One line per week: change = base + a * heating degree days + b * cooling degree days,
plus the mean miss of the last few weeks (supply, exports and prices move slowly).
Every forecast uses only weeks that were already published.
"""
import datetime as dt
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
WINDOW, MEMORY = 156, 4          # three years to fit the line, four weeks of misses


def read_degree_days(path):
    """Daily value for the Lower 48 in one NOAA file. An empty cell becomes a missing day, never a zero."""
    lines = open(path).read().splitlines()
    head = next(l for l in lines if l.startswith("Region|")).split("|")[1:]
    row = next(l for l in lines if l.startswith("CONUS|")).split("|")[1:]
    days = [dt.datetime.strptime(d, "%Y%m%d") for d in head if d.strip()]
    values = [float(v) if v.strip() else np.nan for v in row]
    values = values[:len(days)] + [np.nan] * (len(days) - len(values))
    return pd.Series(values, index=pd.DatetimeIndex(days))


def weather(folder, key):
    parts = [read_degree_days(os.path.join(folder, f)) for f in sorted(os.listdir(folder)) if f.startswith(key + "_")]
    s = pd.concat(parts)
    return s.where(s >= 0)       # NOAA marks a missing day with a negative number


def week_sum(daily, friday):
    """Saturday to Friday. Returns nothing if one of the seven days is missing."""
    seven = daily.reindex(pd.date_range(friday - pd.Timedelta(days=6), friday))
    return seven.sum() if seven.notna().all() else np.nan


def storage(path):
    d = pd.read_excel(path, sheet_name="weekly_net_changes", header=None, engine="xlrd")
    d = d[[isinstance(x, (dt.datetime, pd.Timestamp)) for x in d[0]]]
    return pd.Series(d.iloc[:, -1].astype(float).values, index=pd.DatetimeIndex(d[0]))


def table(folder):
    change = storage(os.path.join(folder, "ngshistory.xls"))
    heat, cool = weather(folder, "heat"), weather(folder, "cool")
    weeks = change.index.append(pd.DatetimeIndex([change.index[-1] + pd.Timedelta(days=7)]))
    return pd.DataFrame({"change": change.reindex(weeks),
                         "heat": [week_sum(heat, w) for w in weeks],
                         "cool": [week_sum(cool, w) for w in weeks]}, index=weeks)


def fit(t):
    X = np.column_stack([np.ones(len(t)), t["heat"], t["cool"]])
    return np.linalg.lstsq(X, t["change"], rcond=None)[0]


def line(k, heat, cool):
    return k[0] + k[1] * heat + k[2] * cool


def forecast(t, i, heat=None, cool=None):
    """Forecast of row i from the rows before it. Refuses to answer when a day of weather is missing."""
    past = t.iloc[:i].dropna().iloc[-WINDOW:]
    heat = t["heat"].iloc[i] if heat is None else heat
    cool = t["cool"].iloc[i] if cool is None else cool
    if np.isnan(heat) or np.isnan(cool):
        raise ValueError(f"week {t.index[i]:%d %b %Y}: a day of weather is missing, no forecast")
    k = fit(past)
    last = past.iloc[-MEMORY:]
    miss = (last["change"] - line(k, last["heat"], last["cool"])).mean()
    return line(k, heat, cool) + miss, k


def five_year(t, i):
    """The usual reference: mean change of the nearest week in each of the last five years."""
    w, past = t.index[i], t["change"].iloc[:i].dropna()
    return float(np.mean([past.iloc[np.abs(past.index - (w - pd.DateOffset(years=y))).argmin()] for y in range(1, 6)]))
