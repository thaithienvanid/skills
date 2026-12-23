import urllib.request

REPORT_URL = "https://reports.internal.example/daily.json"

def fetch_report():
    with urllib.request.urlopen(REPORT_URL, timeout=10) as resp:
        return resp.read()
