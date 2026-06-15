# Stations Meteo ENVCA

Download historical weather data from Environment and Climate Change Canada's
[Historical Climate Data](https://climate.weather.gc.ca/) portal for a given station.

## Setup

```bash
pip install -r requirements.txt
```

## Usage

```bash
python src/meteo_downloader.py <station_id> --start YYYY-MM-DD --end YYYY-MM-DD [--freq hourly|daily|monthly] [--output-dir DIR] [--inventory PATH]
```

### Example

```bash
python src/meteo_downloader.py 27803 --start 2022-01-01 --end 2023-01-01 --freq hourly --output-dir data
```

This downloads one CSV per month into `data/`, named `<StationName>_<StationID>_<Year>_<Month>.csv`.

The station inventory (used to resolve station names from IDs) is downloaded
automatically to `<output-dir>/inventory.csv` if it isn't already there. Pass
`--inventory` to point at an existing inventory file instead.

## Finding a station ID

Station IDs come from Environment Canada's
[station inventory](https://collaboration.cmc.ec.gc.ca/cmc/climate/Get_More_Data_Plus_de_donnees/Station%20Inventory%20EN.csv).
