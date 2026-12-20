"""Henter nyheter og vær til hjemmesentralen. Kjøres hver time av GitHub Actions."""
import json
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

UA = "hjemmesentral/1.0 github.com/hansfsordal/hjemmesentral"

KILDER = [
    ("VG", "https://www.vg.no/rss/feed/"),
    ("Avisa Nordland", "https://www.an.no/service/rss"),
    ("NRK", "https://www.nrk.no/toppsaker.rss"),
    ("TV 2", "https://api.tv2.no/articles/nyheter"),
    ("Fremover", "https://www.fremover.no/service/rss"),
]

# Bodø sentrum
VAER_URL = "https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=67.2804&lon=14.4049"

SYMBOL = {
    "clearsky": "Klarvær", "fair": "Lettskyet", "partlycloudy": "Delvis skyet",
    "cloudy": "Skyet", "fog": "Tåke", "rain": "Regn", "lightrain": "Lett regn",
    "heavyrain": "Kraftig regn", "rainshowers": "Regnbyger", "lightrainshowers": "Lette regnbyger",
    "heavyrainshowers": "Kraftige regnbyger", "sleet": "Sludd", "lightsleet": "Lett sludd",
    "heavysleet": "Kraftig sludd", "sleetshowers": "Sluddbyger", "lightsleetshowers": "Lette sluddbyger",
    "heavysleetshowers": "Kraftige sluddbyger", "snow": "Snø", "lightsnow": "Lett snø",
    "heavysnow": "Kraftig snø", "snowshowers": "Snøbyger", "lightsnowshowers": "Lette snøbyger",
    "heavysnowshowers": "Kraftige snøbyger",
}


def hent(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def tekst(el, *navn):
    for n in navn:
        f = el.find(n)
        if f is not None:
            if f.text and f.text.strip():
                return f.text.strip()
            if f.get("href"):
                return f.get("href")
    return ""


def tid(s):
    if not s:
        return None
    try:
        return parsedate_to_datetime(s).astimezone(timezone.utc).isoformat()
    except Exception:
        pass
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc).isoformat()
    except Exception:
        return None


def nyheter(navn, url):
    root = ET.fromstring(hent(url))
    atom = "{http://www.w3.org/2005/Atom}"
    items = root.findall(".//item") or root.findall(f".//{atom}entry")
    saker = []
    for it in items[:6]:
        tittel = tekst(it, "title", f"{atom}title")
        lenke = tekst(it, "link", f"{atom}link")
        t = tid(tekst(it, "pubDate", f"{atom}published", f"{atom}updated",
                      "{http://purl.org/dc/elements/1.1/}date"))
        if tittel:
            saker.append({"tittel": tittel, "lenke": lenke, "tid": t})
    return {"kilde": navn, "saker": saker}


def vaer():
    d = json.loads(hent(VAER_URL))
    ts = d["properties"]["timeseries"]
    naa = ts[0]
    det = naa["data"]["instant"]["details"]
    sym = (naa["data"].get("next_1_hours") or naa["data"].get("next_6_hours") or {}).get("summary", {}).get("symbol_code", "")
    base = sym.split("_")[0]
    # Dagens og neste dagers temperatur kl. 12 lokal tid (ca. 11 UTC)
    dager = []
    for p in ts:
        if p["time"].endswith("T12:00:00Z") or p["time"].endswith("T11:00:00Z"):
            s = (p["data"].get("next_6_hours") or {}).get("summary", {}).get("symbol_code", "")
            dato = p["time"][:10]
            if dato not in [x["dato"] for x in dager]:
                dager.append({"dato": dato, "temp": round(p["data"]["instant"]["details"]["air_temperature"]),
                              "symbol": s.split("_")[0], "tekst": SYMBOL.get(s.split("_")[0], "")})
    return {
        "temp": round(det["air_temperature"]),
        "vind": round(det.get("wind_speed", 0)),
        "symbol": base,
        "tekst": SYMBOL.get(base, base),
        "dager": dager[1:5],
    }


def main():
    ut = {"oppdatert": datetime.now(timezone.utc).isoformat(), "vaer": None, "nyheter": []}
    try:
        ut["vaer"] = vaer()
    except Exception as e:
        print("Vær feilet:", e)
    for navn, url in KILDER:
        try:
            ut["nyheter"].append(nyheter(navn, url))
        except Exception as e:
            print(navn, "feilet:", e)
            ut["nyheter"].append({"kilde": navn, "saker": []})
    with open("data/feed.json", "w", encoding="utf-8") as f:
        json.dump(ut, f, ensure_ascii=False, indent=1)
    print("Ferdig:", [(n["kilde"], len(n["saker"])) for n in ut["nyheter"]])


if __name__ == "__main__":
    main()
