# gas-storage-weather

Every week the US Energy Information Administration (EIA) says how much gas went in or out of storage. A cold week
empties the tanks, a mild one does not. This project asks one simple question: **how much of the weekly number is only
the weather?** What is left is the part worth asking about: supply, exports, prices, holidays.

Real public data: EIA weekly storage (Lower 48) and NOAA daily degree days, 2010 to December 2026.

## Method

One line per week: `change = base + a x heating degree days + b x cooling degree days`, fitted on the three years before,
plus the mean miss of the last four weeks. Each week is forecast only from earlier weeks. A test checks that changing
the future does not move the forecast.

## Results, 468 weeks from January 2018 to 18 December 2026

| Mean miss, in billion cubic feet (Bcf) | Weather line | Mean of the last five years |
|---|---|---|
| All weeks | **16.9** | 30.0 |
| November to March | **20.0** | 48.3 |
| April to October | **14.7** | 17.2 |

- One more heating degree day takes about 1.8 Bcf out of storage.
- Outside winter the weather says little more than the usual average.
- The three largest misses are all the last week of a year. Holidays and sudden freezes are not in the line.

## Is the data ready?

If one winter day is missing in the weather file and is read as zero, the forecast moves by 48 Bcf on average, which
is about three times the usual miss, and nothing crashes. So a week with a missing day gives no forecast at all.

## Limits

- The weather is the one observed. A desk would use a weather forecast, which adds an error not measured here.
- The storage figures are the latest ones from EIA, after revisions, not those first published.
- Wind, power burn, LNG exports and prices are left out on purpose. They are the next columns to add.
- This is an exercise on public data, not a trading signal.

## Run

    pip install pandas numpy xlrd pytest
    python download.py
    python trial.py
    pytest

Sources: EIA, Weekly Natural Gas Storage Report history. NOAA Climate Prediction Center, degree days weighted by gas
heated homes (heating) and by population (cooling).
