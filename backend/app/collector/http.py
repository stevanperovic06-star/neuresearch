"""Zajednički HTTP klijent sa timeout-om i ponovnim pokušajima."""
import logging
import time
import requests

log = logging.getLogger("neuresearch.http")

TIMEOUT = 30
MAX_RETRIES = 3
BACKOFF = (1, 2, 4)


def get(url: str, params: dict | None = None, headers: dict | None = None) -> requests.Response:
    """GET sa ponavljanjem za 429 i 5xx. Baca na kraju ako ne uspije."""
    last_exc: Exception | None = None
    for attempt in range(MAX_RETRIES):
        try:
            r = requests.get(url, params=params, headers=headers, timeout=TIMEOUT)
            if r.status_code == 429 or r.status_code >= 500:
                log.warning("HTTP %s za %s (pokušaj %d)", r.status_code, url, attempt + 1)
                time.sleep(BACKOFF[attempt])
                continue
            r.raise_for_status()
            return r
        except requests.RequestException as e:
            last_exc = e
            log.warning("Greška pri %s: %s (pokušaj %d)", url, e, attempt + 1)
            time.sleep(BACKOFF[attempt])
    if last_exc:
        raise last_exc
    raise RuntimeError(f"Nije uspjelo nakon {MAX_RETRIES} pokušaja: {url}")
