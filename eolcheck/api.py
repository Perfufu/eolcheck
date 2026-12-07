import logging
import time

import requests
from requests import Session, Timeout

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
        else:  ## pas d'erreur de connexion à l'API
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
