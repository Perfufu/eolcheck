import argparse
import json
import logging
import sys
from datetime import date

import requests
from requests import RequestException

from eolcheck.api import fetch_release
from eolcheck.rules import status


def main() -> None:
    parser = argparse.ArgumentParser(description="Signale les composants d'une stack en fin de vie.")
    parser.add_argument("stack", help="fichier JSON, une liste de {product, version}")
    parser.add_argument("--timeout", type=float, default=5, help="délai d'un appel, en secondes")
    parser.add_argument("--notice-days", type=int, default=90, help="préavis, en jours")
    args = parser.parse_args()

    logging.basicConfig(format="%(levelname)s %(message)s")

    with open(args.stack, encoding="utf-8") as f:
        stack = json.load(f)
    code = 0
    today = date.today()
    ## Parcourir le fichier stack.json
    session = requests.session()
    session.headers["User-Agent"] = "eoldcheck/0.1"
    for c in stack:
        try:
            release = fetch_release(session, c["product"], c["version"], args.timeout)
        except RequestException as e:
            statut, detail = "error", str(e)
        else:
            if release is None:
                statut, detail = "unknown", "inconnu de endoflife.date"
            else:
                eol_from = date.fromisoformat(release["eolFrom"]) if release["eolFrom"] else None
                statut = status(eol_from, today, args.notice_days)
                detail = f"fin de vie le {eol_from}" if eol_from else "pas de fin de vie annoncée"
        print(f"{c['product']:<12}{c['version']:<7}{statut:<8}{detail}")
        if statut in ("eol", "unknown", "error"):
            code = 1
    sys.exit(code)

