import time
from pathlib import Path

import pandas as pd
import requests

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "data" / "raw" / "city_coordinates.csv"
OUT_FILE = BASE_DIR / "data" / "raw" / "average_monthly_temperature.csv"

URL = "https://archive-api.open-meteo.com/v1/archive"


def fetch_daily_temperature(
    latitude, longitude, start_date="2018-01-01", end_date="2024-12-31", max_retries=4
):
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date,
        "end_date": end_date,
        "daily": "temperature_2m_mean",     # temperature above 2m abouve ground
        "timezone": "Asia/Kolkata",
    }

    for attempt in range(max_retries):
        try:
            resp = requests.get(URL, params=params, timeout=20)
            resp.raise_for_status()
            return resp.json().get("daily", {})
        except requests.HTTPError as err:
            status = err.response.status_code if err.response is not None else None
            if status == 429:
                wait_sec = 30 * (attempt + 1)
                print(
                    f"  429 rate limit for ({latitude}, {longitude}); "
                    f"backing off {wait_sec}s (attempt {attempt + 1}/{max_retries})"
                )
                time.sleep(wait_sec)
            else:
                print(
                    f"  HTTP {status} error on attempt {attempt + 1}/{max_retries} "
                    f"for ({latitude}, {longitude}): {err}"
                )
                time.sleep(5)
        except requests.RequestException as err:
            print(
                f"  network error on attempt {attempt + 1}/{max_retries} "
                f"for ({latitude}, {longitude}): {err}"
            )
            time.sleep(5)
    return None


def load_completed_pairs(out_file: Path) -> set[tuple[str, str]]:
    if not out_file.exists():
        return set()
    try:
        existing = pd.read_csv(out_file)
    except pd.errors.EmptyDataError:
        return set()
    if {"City", "State_UT"}.issubset(existing.columns):
        return set(
            zip(
                existing["City"].astype(str).str.strip(),
                existing["State_UT"].astype(str).str.strip(),
            )
        )
    return set()


def main():
    df = pd.read_csv(INPUT_FILE)
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    completed = load_completed_pairs(OUT_FILE)

    saved_cities = 0
    skipped_cities = 0
    failed_cities = 0

    for i, row in df.iterrows():
        city = str(row["City"]).strip()
        state = str(row["State_UT"]).strip()
        latitude = row["Latitude"]
        longitude = row["Longitude"]
        admin1 = row.get("Admin1", row.get("Matched_Admin1", ""))

        if (city, state) in completed:
            skipped_cities += 1
            print(f"{i + 1}/{len(df)} {city}: skipped (already saved)")
            continue

        daily_data = fetch_daily_temperature(latitude, longitude)
        if (
            not daily_data
            or "time" not in daily_data
            or "temperature_2m_mean" not in daily_data
        ):
            failed_cities += 1
            print(f"{i + 1}/{len(df)} {city}: FAILED")
            time.sleep(2.0)
            continue

        temperature_df = pd.DataFrame({
            "date": pd.to_datetime(daily_data["time"]),
            "temperature": daily_data["temperature_2m_mean"],
        })
        temperature_df["year_month"] = (
            temperature_df["date"].dt.to_period("M").astype(str)
        )

        monthly = (
            temperature_df.groupby("year_month", as_index=False)["temperature"]
            .mean()
            .rename(columns={"temperature": "monthly_avg_temp_c"})
        )
        monthly.insert(0, "Lat", latitude)
        monthly.insert(0, "Lon", longitude)
        monthly.insert(0, "State_UT", state)
        monthly.insert(0, "City", city)
        monthly.insert(0, "Admin1", admin1)

        write_header = not OUT_FILE.exists() or OUT_FILE.stat().st_size == 0
        monthly.to_csv(OUT_FILE, mode="a", header=write_header, index=False)
        completed.add((city, state))
        saved_cities += 1

        print(f"{i + 1}/{len(df)} {city}: ok (saved)")
        time.sleep(2.0)

    print(
        f"\nFinished: {saved_cities} newly saved, "
        f"{skipped_cities} skipped, {failed_cities} failed -> {OUT_FILE}"
    )


if __name__ == "__main__":
    main()