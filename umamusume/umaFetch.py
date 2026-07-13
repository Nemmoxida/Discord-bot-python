import json
import os
import urllib.request
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError


def load_env_file() -> None:
    base_dir = Path(__file__).resolve().parent
    for env_name in (".env", ".prod.env"):
        env_path = base_dir / env_name
        if not env_path.exists():
            continue

        try:
            with env_path.open("r", encoding="utf-8") as handle:
                lines = handle.readlines()
        except (PermissionError, OSError):
            continue

        for raw_line in lines:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def fetch_circle_data(circle_id: str | None = None, token: str | None = None) -> dict:
    load_env_file()
    circle_id = circle_id or os.getenv("CIRCLE_ID", "334336589")
    token = token or os.getenv("UMA_API", "").strip()

    url = f"https://uma.moe/api/v4/circles?circle_id={circle_id}"
    headers = {"Accept": "application/json"}

    headers["X-API-key"] = "uma_k_jaswwcRBSUGij0XKcOAMS5Wq9J7kcyZ9weuMBj6HP9KNUYn4"

    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except HTTPError as exc:
        # Try to include error body for easier debugging (may reveal rate-limit or auth details)
        body = None
        try:
            body = exc.read().decode("utf-8", errors="replace")
        except Exception:
            body = None
        if body:
            raise RuntimeError(
                f"UMA API request failed with status {exc.code}: {body}"
            ) from exc
        raise RuntimeError(f"UMA API request failed with status {exc.code}") from exc
    except URLError as exc:
        raise RuntimeError(f"UMA API request failed: {exc}") from exc


def process_payload(payload: dict, days_to_consider: int = 4) -> dict:
    today = datetime.now()
    today_date = today.strftime("%Y-%m-%d")

    members = payload.get("members", [])
    clean = {
        "date": today_date,
        "days_considered": days_to_consider,
        "today_target": 1_000_000 * days_to_consider,
        "members": [],
    }

    for value in members:
        fans = value.get("daily_fans", [])
        usable_fans = fans[:days_to_consider]

        daily_changes = []
        for index in range(1, len(usable_fans)):
            if usable_fans[index - 1] > 0 and usable_fans[index] > 0:
                daily_changes.append(usable_fans[index] - usable_fans[index - 1])
            else:
                daily_changes.append(0)

        total = usable_fans[-1] if usable_fans else 0
        if total == 0 and len(usable_fans) > 1:
            for item in reversed(usable_fans[:-1]):
                if item != 0:
                    total = item
                    break

        requirement = 1_000_000 * days_to_consider
        plus = sum(daily_changes) - requirement
        avg = sum(daily_changes) / days_to_consider if days_to_consider else 0
        total_this_month = sum(daily_changes)

        clean["members"].append(
            {
                "name": value.get("trainer_name", "Unknown"),
                "daily": daily_changes[-1] if daily_changes else 0,
                "plus": plus,
                "avg": avg,
                "totalThisMonth": total_this_month,
                "total": total,
            }
        )

    return clean


def fetch_and_save_data(circle_id: str | None = None, token: str | None = None) -> dict:
    payload = fetch_circle_data(circle_id=circle_id, token=token)
    day_date = datetime.now().day
    print(day_date)
    processed = process_payload(payload, day_date)

    output_path = Path(__file__).resolve().parent / "result.json"
    with output_path.open("w", encoding="utf-8") as file:
        json.dump(processed, file, ensure_ascii=False, indent=2)

    print(f"Saved processed UMA data to {output_path}")
    return processed
