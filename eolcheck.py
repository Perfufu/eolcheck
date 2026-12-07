import json
import logging
import sys
import time

import requests
from datetime import date, timedelta

from requests import Session, Timeout, RequestException

API = "https://endoflife.date/api/v1/products"
log = logging.getLogger("eolcheck")

def fetch_release(session: Session, product: str, version: str, timeout_s: float,
                  attempts: int = 3,
                  backoff_s: float = 0.5) -> dict | None:
    url = f"{API}/{product}/releases/{version}"

    for attempt in range(1, attempts + 1):
        try:
            r = session.get(url, timeout=timeout_s)
        except Timeout:
            error = "pas de réponse à temps"
        except ConnectionError:
            error = "connexion impossible"
        else: ## pas d'erreur de connexion à l'API
            if r.status_code == 404:
                return None
            if r.status_code < 500:
                r.raise_for_status()
                return r.json()["result"]
            error = f"HTTP {r.status_code}"
        log.warning("%s %s : essai %d/%d raté (%s)", product, version, attempt, attempts, error)
        if attempt == attempts:
            raise requests.RequestException(error)
        time.sleep(backoff_s)
        backoff_s *= 2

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
    logging.basicConfig(format="%(levelname)s %(message)s")
    with open("stack.json", encoding="utf-8") as f:
        stack = json.load(f)
    code = 0
    today = date.today()
    ## Parcourir le fichier stack.json
    session = requests.session()
    session.headers["User-Agent"] = "eoldcheck/0.1"
    for c in stack:
        try:
            release = fetch_release(session, c["product"], c["version"], 5)
        except RequestException as e:
            statut, detail = "error", str(e)
        else:
            if release is None:
                statut, detail = "unknown", "inconnu de endoflife.date"
            else:
                eol_from = date.fromisoformat(release["eolFrom"]) if release["eolFrom"] else None
                statut = status(eol_from, today, 90)
                detail = f"fin de vie le {eol_from}" if eol_from else "pas de fin de vie annoncée"
        print(f"{c['product']:<12}{c['version']:<7}{statut:<8}{detail}")
        if statut in ("eol", "unknown", "error"):
            code = 1
    sys.exit(code)

if __name__ == "__main__":
    main()