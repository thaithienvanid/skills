import csv
from pathlib import Path


def export_audit_log_csv(events: list[dict], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "actor", "action", "resource"])
        for ev in events:
            writer.writerow([ev["ts"], ev["actor"], ev["action"], ev["resource"]])
