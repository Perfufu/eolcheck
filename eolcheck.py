import json
import sys

import requests
from datetime import date, timedelta

API = "https://endoflife.date/api/v1/products"

def fetch_release(product: str, version: str, timeout_s: float) -> dict | None:
    r = requests.get(f"{API}/{product}/releases/{version}", timeout=timeout_s)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    return r.json()["result"]

def status(eol_from: date | None, today: date, notice_days: int) -> str:
    ## "ok" si aucune fin de vie n'est annoncée
    if eol_from is None:
        return "ok"
    ## "eol" si la fin de vie tombe aujourd('hui ou avant,'
    if eol_from <= today:
        return "eol"
    ## expiration dans N jours (N = notice_days, ex : 90j)
    if eol_from <= today + timedelta(days=notice_days):
        return "soon"
    ## no soucyy
    return "ok"

def main() -> None:
    with open("stack.json", encoding="utf-8") as f:
        stack = json.load(f)
    today = date.today()
    code = 0
    ## Parcourir le fichier stack.json
    for c in stack:
        release = fetch_release(c["product"], c["version"], 5)
        if release is None:
            statut, detail = "unknown", "inconnu de endoflife.date"
        else:
            eol_from = date.fromisoformat(release["eolFrom"]) if release["eolFrom"] else None
            statut = status(eol_from, today, 90)
            detail = f"fin de vie le {eol_from}" if eol_from else "pas de fin de vie annoncée"
        print(f"{c['product']:<12}{c['version']:<7}{statut:<8}{detail}")
        if statut in ("eol", "unknown"):
            code = 1
    sys.exit(code)

if __name__ == "__main__":
    main()