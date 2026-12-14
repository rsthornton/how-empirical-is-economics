"""Shared helpers: paths, keys from the macOS Keychain, the OpenAlex client."""
import getpass, json, subprocess, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA, RESULTS, LOCAL = ROOT / "data", ROOT / "results", ROOT / "local"
OPENALEX = "https://api.openalex.org"


def keychain(name: str) -> str:
    """Read a secret from the Keychain. Elsewhere, set it as an environment variable of the same name."""
    import os
    if os.environ.get(name):
        return os.environ[name]
    out = subprocess.run(["security", "find-generic-password", "-s", name, "-a", getpass.getuser(), "-w"],
                         capture_output=True, text=True).stdout.strip()
    if not out:
        raise SystemExit(f"missing secret {name}: store it in the Keychain or set it in the environment")
    return out


class OpenAlex:
    def __init__(self):
        self.key, self.cost, self.calls = keychain("OPENALEX_API_KEY"), 0.0, 0

    def get(self, path: str, **params) -> dict:
        params["api_key"] = self.key
        url = f"{OPENALEX}/{path}?{urllib.parse.urlencode(params)}"
        for attempt in range(6):
            try:
                with urllib.request.urlopen(url, timeout=90) as r:
                    d = json.load(r)
                self.calls += 1
                self.cost += (d.get("meta") or {}).get("cost_usd") or 0
                return d
            except (urllib.error.URLError, TimeoutError) as e:
                time.sleep(2 ** attempt)
        raise RuntimeError(f"OpenAlex failed: {path} {params.get('filter', '')}")


def abstract_text(inverted: dict | None) -> str:
    """OpenAlex stores abstracts as an inverted index; rebuild the text."""
    if not inverted:
        return ""
    pos = [(p, w) for w, ps in inverted.items() for p in ps]
    return " ".join(w for _, w in sorted(pos))


def page_count(biblio: dict | None) -> int | None:
    """Pages from first and last page. Equal values are article numbers (Elsevier since about 2016), not one page."""
    try:
        first, last = int(biblio["first_page"]), int(biblio["last_page"])
    except (TypeError, KeyError, ValueError):
        return None
    n = last - first + 1
    return n if 2 <= n < 400 else None
