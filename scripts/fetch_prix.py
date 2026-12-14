"""Collecte les séries de congestion pour le tableau de bord (dépôt Tableau-de-bord-Congestion).

Sources (gratuites, sans token) :
  - prix day-ahead 15 min, zones FR et DE-LU : https://api.energy-charts.info/price?bzn=...&start=...&end=...
  - production par filière + consommation, France : https://api.energy-charts.info/public_power?country=FR&start=...&end=...
  Données SMARD / Bundesnetzagentur, licence CC BY 4.0 (attribution requise, faite dans le pied de page du dépôt).

Stratégie (même esprit que fetch_tb.py du dépôt TBx) :
  - fenêtre récente (~400 j) re-téléchargée en 15 min à chaque run (révisions de prix) ;
  - backfill progressif vers 2023-01-01, par chunk d'environ 1 an, agrégé en HORAIRE pour alléger le JSON ;
  - public_power : fenêtre récente 60 j + backfill horaire par chunk d'1 an ;
  - fusion sans jamais écraser des données existantes par un fetch vide ;
  - écrit data/prix_da.json et data/source_status.json (diagnostic sans secret).

Variables d'env :
  OUT (défaut data/prix_da.json), STATUS_OUT (défaut data/source_status.json),
  RECENT_DAYS (400), BACKFILL_START (2023-01-01), BACKFILL_CHUNK_DAYS (366), POWER_RECENT_DAYS (60).
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone

try:
    from zoneinfo import ZoneInfo
    PARIS = ZoneInfo("Europe/Paris")
except Exception:
    PARIS = timezone(timedelta(hours=1))

RECENT_DAYS = int(os.getenv("RECENT_DAYS", "400"))
POWER_RECENT_DAYS = int(os.getenv("POWER_RECENT_DAYS", "60"))
BACKFILL_START = os.getenv("BACKFILL_START", "2023-01-01")
BACKFILL_CHUNK_DAYS = int(os.getenv("BACKFILL_CHUNK_DAYS", "366"))
OUT = os.getenv("OUT", "data/prix_da.json")
STATUS_OUT = os.getenv("STATUS_OUT", "data/source_status.json")
EC_PRICE = "https://api.energy-charts.info/price?bzn={bzn}&start={s}&end={e}"
EC_POWER = "https://api.energy-charts.info/public_power?country=FR&start={s}&end={e}"
ZONES = ["FR", "DE-LU"]


def write_status(st):
    try:
        os.makedirs(os.path.dirname(STATUS_OUT), exist_ok=True)
        st["at"] = datetime.now(PARIS).isoformat()
        with open(STATUS_OUT, "w", encoding="utf-8") as f:
            json.dump(st, f, ensure_ascii=False)
    except Exception as e:
        print(f"écriture du statut KO: {e}", file=sys.stderr)


def http_json(url, retries=5):
    """GET JSON avec retry + backoff sur 429 et 5xx (limite ~2 req/min côté energy-charts)."""
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            last = e
            if e.code == 429 or e.code >= 500:
                wait = min(90, 20 * (attempt + 1))
                print(f"HTTP {e.code} sur {url[:90]}, retry dans {wait}s ({attempt+1}/{retries})", file=sys.stderr)
                time.sleep(wait)
                continue
            raise RuntimeError(f"HTTP {e.code} sur {url[:110]}")
    raise RuntimeError(f"échec après {retries} tentatives: {url[:90]} ({last})")


def fetch_price(bzn, start, end):
    j = http_json(EC_PRICE.format(bzn=bzn, s=start.isoformat(), e=end.isoformat()))
    return [[t, p] for t, p in zip(j["unix_seconds"], j["price"]) if p is not None]


def hourly(points):
    """Agrège des points 15 min en moyenne horaire (clé = heure UTC)."""
    m = {}
    for t, p in points:
        k = t // 3600 * 3600
        s = m.get(k)
        if s is None:
            m[k] = [p, 1]
        else:
            s[0] += p
            s[1] += 1
    return [[k, round(s[0] / s[1], 4)] for k, s in sorted(m.items())]


def fetch_power(start, end):
    """Retourne des points horaires [t, solar_GW, wind_GW, load_GW] depuis /public_power."""
    j = http_json(EC_POWER.format(s=start.isoformat(), e=end.isoformat()))
    idx = {}
    for i, pt in enumerate(j.get("production_types", [])):
        idx[pt["name"]] = i
    i_sol = idx.get("Solar")
    i_wind = idx.get("Wind onshore", idx.get("Wind"))
    load = j.get("load")
    ts = j["unix_seconds"]
    out = []
    for i, t in enumerate(ts):
        k = t // 3600 * 3600
        sol = j["production_types"][i_sol]["data"][i] / 1000 if i_sol is not None and j["production_types"][i_sol]["data"][i] is not None else None
        wind = j["production_types"][i_wind]["data"][i] / 1000 if i_wind is not None and j["production_types"][i_wind]["data"][i] is not None else None
        ld = load[i] / 1000 if load and load[i] is not None else None
        out.append([k, sol, wind, ld])
    # moyenne horaire
    m = {}
    for k, sol, wind, ld in out:
        s = m.get(k)
        if s is None:
            m[k] = [sol, wind, ld, 1]
        else:
            for j in range(3):
                if s[j] is not None and (sol, wind, ld)[j] is not None:
                    s[j] = (s[j] * s[3] + (sol, wind, ld)[j]) / (s[3] + 1)
                elif (sol, wind, ld)[j] is not None:
                    s[j] = (sol, wind, ld)[j]
            s[3] += 1
    return [[k, *([round(x, 3) if x is not None else None for x in s[:3]])] for k, s in sorted(m.items())]


def merge_hourly(old, new):
    m = {t: p for t, p in old}
    for t, p in new:
        m[t] = p
    return [[t, m[t]] for t in sorted(m)]


def merge_enr(old, new):
    m = {p[0]: p for p in old}
    for p in new:
        m[p[0]] = p
    return [m[t] for t in sorted(m)]


def main():
    status = {}
    try:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        old = {}
        if os.path.exists(OUT):
            with open(OUT, encoding="utf-8") as f:
                old = json.load(f)
    except Exception as e:
        print(f"lecture de l'ancien JSON KO: {e}", file=sys.stderr)
        old = {}

    end = datetime.now(PARIS).date() + timedelta(days=1)
    out = {
        "generated_at": datetime.now(PARIS).isoformat(),
        "fr_h": old.get("fr_h", []), "de_h": old.get("de_h", []),
        "fr_15": old.get("fr_15", []), "de_15": old.get("de_15", []),
        "enr_h": old.get("enr_h", []),
        "backfill_to": old.get("backfill_to"),
    }

    # --- prix : fenêtre récente en 15 min ---
    recent_start = end - timedelta(days=RECENT_DAYS)
    for bzn, key15, keyh in (("FR", "fr_15", "fr_h"), ("DE-LU", "de_15", "de_h")):
        try:
            pts = fetch_price(bzn, recent_start, end)
            if pts:
                out[key15] = [[t, round(p, 4)] for t, p in pts]
                out[keyh] = merge_hourly(out[keyh], hourly(pts))
                status["price_" + bzn] = {"ok": True, "points": len(pts), "mode": "recent 15min"}
            else:
                status["price_" + bzn] = {"ok": False, "error": "fetch vide", "points": 0}
        except Exception as e:
            status["price_" + bzn] = {"ok": False, "error": str(e)[:200]}
        time.sleep(3)

    # --- backfill horaire progressif vers BACKFILL_START ---
    floor = date.fromisoformat(BACKFILL_START)
    all_h = out["fr_h"] + out["de_h"]
    if all_h:
        oldest = datetime.fromtimestamp(min(p[0] for p in all_h), timezone.utc).date()
    else:
        oldest = end
    cursor = date.fromisoformat(out["backfill_to"]) if out.get("backfill_to") else oldest
    chunk_end = min(cursor, oldest)
    chunk_start = max(chunk_end - timedelta(days=BACKFILL_CHUNK_DAYS), floor)
    if chunk_start < chunk_end:
        for bzn, keyh in (("FR", "fr_h"), ("DE-LU", "de_h")):
            try:
                pts = fetch_price(bzn, chunk_start, chunk_end)
                if pts:
                    out[keyh] = merge_hourly(out[keyh], hourly(pts))
                    status["backfill_" + bzn] = {"ok": True, "points": len(pts), "chunk": f"{chunk_start} -> {chunk_end}"}
                else:
                    status["backfill_" + bzn] = {"ok": False, "error": "fetch vide"}
            except Exception as e:
                status["backfill_" + bzn] = {"ok": False, "error": str(e)[:200]}
            time.sleep(3)
        out["backfill_to"] = chunk_start.isoformat()

    # --- production EnR / conso : fenêtre récente + backfill horaire ---
    try:
        pts = fetch_power(end - timedelta(days=POWER_RECENT_DAYS), end)
        if pts:
            out["enr_h"] = merge_enr(out["enr_h"], pts)
            status["power_recent"] = {"ok": True, "points": len(pts)}
        else:
            status["power_recent"] = {"ok": False, "error": "fetch vide"}
    except Exception as e:
        status["power_recent"] = {"ok": False, "error": str(e)[:200]}
    time.sleep(3)
    enr_oldest = datetime.fromtimestamp(min((p[0] for p in out["enr_h"]), default=time.time()), timezone.utc).date() if out["enr_h"] else end
    p_end = min(cursor, enr_oldest)
    p_start = max(p_end - timedelta(days=BACKFILL_CHUNK_DAYS), floor)
    if p_start < p_end:
        try:
            pts = fetch_power(p_start, p_end)
            if pts:
                out["enr_h"] = merge_enr(out["enr_h"], pts)
                status["power_backfill"] = {"ok": True, "points": len(pts), "chunk": f"{p_start} -> {p_end}"}
            else:
                status["power_backfill"] = {"ok": False, "error": "fetch vide"}
        except Exception as e:
            status["power_backfill"] = {"ok": False, "error": str(e)[:200]}

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    write_status(status)
    sizes = {k: len(v) for k, v in out.items() if isinstance(v, list)}
    print("OK ->", OUT, sizes)


if __name__ == "__main__":
    main()
