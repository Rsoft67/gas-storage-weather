"""Download the public data: EIA weekly storage and NOAA daily degree days."""
import os, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
NOAA = "https://ftp.cpc.ncep.noaa.gov/htdocs/degree_days/weighted/daily_data/%d/%s"
FILES = {"heat": "UtilityGas.Heating.txt", "cool": "Population.Cooling.txt"}

def get(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": "gas-storage-weather/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
        f.write(r.read())

if __name__ == "__main__":
    data = os.path.join(HERE, "data"); os.makedirs(data, exist_ok=True)
    get("https://ir.eia.gov/ngs/ngshistory.xls", os.path.join(data, "ngshistory.xls"))
    for year in range(2010, 2027):
        for key, name in FILES.items():
            try: get(NOAA % (year, name), os.path.join(data, f"{key}_{year}.txt"))
            except Exception as e: print(year, key, e)
            time.sleep(0.5)
