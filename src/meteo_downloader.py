import argparse
from pathlib import Path
import requests
from pandas import read_csv, date_range, DataFrame
from datetime import date
from functools import lru_cache


TIMEFRAME_MAPPING = {"hourly": "1", "daily": "2", "monthly": "3"}


def file_downloader(path : str | Path, url : str) -> None:
    response = requests.get(url)
    response.raise_for_status()
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        f.write(response.content)


def download_meteo_data(path_to_folder : str | Path, station_id : str, freq : str, date_begin : tuple[int, int, int], date_end : tuple[int, int, int], path_to_inventory : str | Path, context : dict) -> dict:
    station_name = _get_station_name(path_to_inventory, station_id)
    for _date in date_range(start=date(*date_begin), end=date(*date_end), freq='MS'):
        url = rf"https://climate.weather.gc.ca/climate_data/bulk_data_e.html?format=csv&stationID={station_id}&Year={_date.year}&Month={_date.month}&Day=14&timeframe={TIMEFRAME_MAPPING[freq]}&submit=Download+Data"
        filename = f"{station_name}_{station_id}_{_date.year}_{_date.month}.csv"
        path = Path(path_to_folder) / filename
        file_downloader(path, url)
        context[f"{station_id}_{_date.year}_{_date.month}"] = read_csv(path)
    return context
    

def _download_latest_inventory(output_path : str | Path, url : str = r"https://collaboration.cmc.ec.gc.ca/cmc/climate/Get_More_Data_Plus_de_donnees/Station%20Inventory%20EN.csv") -> None:
    file_downloader(output_path, url)


@lru_cache(maxsize=None)
def _load_inventory(path : str | Path) -> DataFrame:
    return read_csv(path, skiprows=3)


def _get_station_name(path : str | Path, station_id : str) -> str:
    inventory = _load_inventory(path)
    return inventory[inventory["Station ID"] == int(station_id)]["Name"].values[0]


def main(argv : list[str] | None = None) -> dict:
    parser = argparse.ArgumentParser(description="Download historical weather data from Environment and Climate Change Canada.")
    parser.add_argument("station_id", help="Climate station ID, e.g. 27803")
    parser.add_argument("--start", required=True, type=date.fromisoformat, help="Start date (YYYY-MM-DD)")
    parser.add_argument("--end", required=True, type=date.fromisoformat, help="End date (YYYY-MM-DD)")
    parser.add_argument("--freq", choices=sorted(TIMEFRAME_MAPPING), default="hourly", help="Data frequency (default: hourly)")
    parser.add_argument("--output-dir", default="data", help="Folder to save downloaded CSVs (default: data)")
    parser.add_argument("--inventory", help="Path to station inventory CSV (default: <output-dir>/inventory.csv, downloaded automatically if missing)")
    args = parser.parse_args(argv)

    output_dir = Path(args.output_dir)
    inventory_path = Path(args.inventory) if args.inventory else output_dir / "inventory.csv"
    if not inventory_path.exists():
        _download_latest_inventory(inventory_path)

    context = {}
    download_meteo_data(
        output_dir,
        args.station_id,
        args.freq,
        (args.start.year, args.start.month, args.start.day),
        (args.end.year, args.end.month, args.end.day),
        inventory_path,
        context,
    )
    print(f"Downloaded {len(context)} file(s) to {output_dir}")
    return context


if __name__ == "__main__":
    main()

