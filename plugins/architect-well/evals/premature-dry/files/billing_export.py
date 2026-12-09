import csv
from pathlib import Path


def export_invoices_csv(invoices: list[dict], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["invoice_id", "customer_id", "amount_cents", "currency"])
        for inv in invoices:
            writer.writerow([inv["id"], inv["customer_id"], inv["amount_cents"], inv["currency"]])
