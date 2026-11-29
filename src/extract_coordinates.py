# Aim to extract latitude and longitude for some selected Indian cities. See open-meto api-documentation guideline for API specific keyword or variable names.
import time
from pathlib import Path
import pandas as pd
import requests

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT = BASE_DIR / "data" / "raw" / "city_population_category.csv"
OUT_OK = BASE_DIR / "data" / "raw" / "city_coordinates.csv"
OUT_FAIL = BASE_DIR / "data" / "raw" / "geocode_failed.csv"

URL = "https://geocoding-api.open-meteo.com/v1/search"


def normalize(text):
    return str(text).lower().replace("&", "and").strip()


def state_matches(wanted, found):
    a, b = normalize(wanted), normalize(found)
    return bool(a) and bool(b) and (a in b or b in a)


def in_india(lat, lon):
    return 6 <= lat <= 38 and 68 <= lon <= 98


def geocode(city, state):
    params = {
        "name": city,
        "count": 20,
        "language": "en",
        "format": "json",
        "countryCode": "IN",
    }
    for attempt in range(3):
        try:
            resp = requests.get(URL, params=params, timeout=15)
            resp.raise_for_status()
            break
        except requests.RequestException as err:
            print(f"  retry {attempt + 1} for {city}: {err}")
            time.sleep(5)
    else:
        return None

    for place in resp.json().get("results", []):   
        if place.get("country_code") != "IN":
            continue
        if not state_matches(state, place.get("admin1", "")):
            continue
        if not in_india(place["latitude"], place["longitude"]):
            continue
        return place
    return None


def main():
    df = pd.read_csv(INPUT)
    new_df = df[["City", "State_UT"]].copy()
    ok, failed = [], []
    for i, row in new_df.iterrows():
        city, state = row["City"].strip(), row["State_UT"].strip()
        place = geocode(city, state)
        if place:
            ok.append({
                "City": city,
                "State_UT": state,
                "Latitude": place["latitude"],
                "Longitude": place["longitude"],
                "Admin1": place.get("admin1"),
            })
        else:
            failed.append({"City": city, "State_UT": state})
        print(f"{i + 1}/{len(df)} {city}: {'ok' if place else 'FAILED'}")
        time.sleep(0.5)                                   # be polite to the API

    OUT_OK.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(ok).to_csv(OUT_OK, index=False)
    pd.DataFrame(failed).to_csv(OUT_FAIL, index=False)
    print(f"\nDone: {len(ok)} matched, {len(failed)} failed")


if __name__ == "__main__":
    main()