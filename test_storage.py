import os
import numpy as np, pandas as pd, pytest
import storage as s


def made_up(n=220):
    rng = np.random.default_rng(1)
    w = pd.date_range("2020-01-03", periods=n, freq="7D")
    heat = 100 + 90 * np.cos(np.arange(n) * 2 * np.pi / 52) + rng.normal(0, 10, n)
    cool = np.maximum(0, 60 - heat / 2)
    return pd.DataFrame({"change": 90 - 1.5 * heat - 0.5 * cool, "heat": heat, "cool": cool}, index=w)


def test_finds_a_line_that_is_really_there():
    t = made_up(); f, k = s.forecast(t, 200)
    assert f == pytest.approx(t["change"].iloc[200], abs=1e-6)
    assert k[1] == pytest.approx(-1.5)


def test_the_future_does_not_change_a_forecast():
    t = made_up(); before, _ = s.forecast(t, 200)
    t.iloc[200:, 0] = 9999
    assert s.forecast(t, 200)[0] == pytest.approx(before)


def test_a_missing_day_stops_the_forecast():
    days = pd.Series(20.0, index=pd.date_range("2026-01-01", periods=20))
    friday = pd.Timestamp("2026-01-16")
    assert s.week_sum(days, friday) == 140
    days[pd.Timestamp("2026-01-14")] = np.nan
    assert np.isnan(s.week_sum(days, friday))
    t = made_up(); t.iloc[200, 1] = np.nan
    with pytest.raises(ValueError): s.forecast(t, 200)


def test_reads_a_noaa_file(tmp_path):
    p = tmp_path / "heat_2026.txt"
    p.write_text("Product: x\nRegion|20260101|20260102|20260103\n1|1|2|3\nCONUS|32||30\n")
    r = s.read_degree_days(p)
    assert r.iloc[0] == 32 and np.isnan(r.iloc[1]) and r.iloc[2] == 30
