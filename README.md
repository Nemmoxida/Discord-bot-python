# Simple Python Utilities

## What the project is about

A small collection of Python scripts for fetching, processing and managing data related to the `umamusume` utility found in the `umamusume/` folder. It includes an entrypoint `app.py`, server helper `serverManage.py`, and `val.py` for data related to valorant.

## Main files

- `app.py` — main entrypoint for the project.
- `serverManage.py` — server management utilities.
- `val.py` — validation utilities.
- `umamusume/umaFetch.py` — data fetcher for uma data.
- `umamusume/uma.py` — uma models/helpers.
- `data.json`, `result.json` — sample input/output data files.
- `val_user.json` - for storing discord member valorant id

## Requirements

- Python 3.8+ recommended.

## Commands

- Create a virtual environment (Windows PowerShell):

```powershell
python -m venv .env
.\.env\Scripts\Activate.ps1
```

- Install dependencies:

```powershell
pip install -r requirements.txt
```

- Run the main app:

```powershell
python app.py
```

## How to start it up

1. Create and activate a virtual environment (see commands above).
2. Install dependencies.
3. Run `python app.py` to start the main application, or run individual scripts as needed.

## Notes

Presentation and Showcase Link: https://youtu.be/wo-2aeg2VOs?si=cDp58KVmIHpv2_iO
