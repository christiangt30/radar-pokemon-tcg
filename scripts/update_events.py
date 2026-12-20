"""Descarga las League Cups y League Challenges de Pokémon TCG en España
desde pokedata.ovh y regenera events.json para el radar.

Uso: python scripts/update_events.py [ruta/events.json]
Solo usa la biblioteca estándar de Python.
"""
import datetime
import json
import sys
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

API = "https://www.pokedata.ovh/events2/events.php"
PARAMS = {
    "includePast": "false", "leagueMode": "false", "country": "ES", "stateCodes": "",
    "city": "", "shop": "", "spatialMode": "none", "polygonPoints": "", "lat": "", "lng": "",
    "radius": "", "unit": "km", "startDate": "", "endDate": "",
    "tcgTypes": "cups,challenges", "vgTypes": "", "goTypes": "",
}
OFFICIAL = "https://www.pokemon.com/us/pokemon-trainer-club/play-pokemon-tournaments/"

# Nombres de comunidad tal como vienen de la fuente -> nombre en español
REGIONS = {
    "Andalucia": "Andalucía", "Andalusia": "Andalucía", "Aragon": "Aragón",
    "Asturias / Asturies": "Asturias", "Distrito Oeste": "Asturias",
    "Autonomous Community of the Basque Country": "País Vasco", "Euskadi": "País Vasco",
    "Cantabria": "Cantabria", "Castile and Leon": "Castilla y León", "Castilla y Leon": "Castilla y León",
    "Castilla-La Mancha": "Castilla-La Mancha", "Catalonia": "Cataluña", "Catalunya": "Cataluña",
    "Community of Madrid": "Comunidad de Madrid", "Comunidad de Madrid": "Comunidad de Madrid",
    "Comunitat Valenciana": "Comunidad Valenciana", "Valencian Community": "Comunidad Valenciana",
    "Extremadura": "Extremadura", "Galicia": "Galicia", "Illes Balears": "Islas Baleares",
    "La Rioja": "La Rioja", "Las Palmas": "Canarias", "Santa Cruz de Tenerife": "Canarias",
    "Navarra - Nafarroa": "Navarra", "Region de Murcia": "Región de Murcia",
    "Region of Murcia": "Región de Murcia",
}
TYPES = {"cups": "cup", "challenges": "chal"}


def title_case(s):
    small = {"de", "del", "la", "las", "los", "y", "el"}
    upper = {"tcg", "vgc", "sl", "cb"}
    words = s.title().split()
    return " ".join(
        w.upper() if w.lower() in upper else w.lower() if i and w.lower() in small else w
        for i, w in enumerate(words)
    )


def fetch():
    url = API + "?" + urllib.parse.urlencode(PARAMS)
    req = urllib.request.Request(url, headers={
        "X-Requested-With": "XMLHttpRequest",
        "User-Agent": "radar-pokemon-tcg (actualizacion semanal)",
    })
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def build(raw):
    events, unknown = [], set()
    for e in raw:
        t = TYPES.get(e.get("type"))
        if e.get("game") != "tcg" or not t or not e.get("lat") or not e.get("lng"):
            continue
        state = e.get("state") or ""
        region = REGIONS.get(state)
        if not region:
            unknown.add(state)
            region = state
        code = (e.get("pokemon_url") or "").strip()
        events.append({
            "id": e["id"],
            "name": e["title"].strip(),
            "type": t,
            "game": "tcg",
            "start": e["when"][:16].replace(" ", "T"),
            "store": title_case(e["shopName"].strip()),
            "city": e["city"].strip(),
            "region": region,
            "lat": round(e["lat"], 5),
            "lon": round(e["lng"], 5),
            "url": OFFICIAL + code + "/" if code and code != "null" else "",
            "maps": f"https://www.google.com/maps/search/?api=1&query={e['lat']},{e['lng']}",
        })
    events.sort(key=lambda x: (x["start"], x["store"]))
    return events, unknown


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "events.json"
    raw = fetch()
    if not isinstance(raw, list):
        sys.exit("Respuesta inesperada de pokedata.ovh")
    events, unknown = build(raw)
    if len(events) < 20:
        # Protección: si la fuente falla y devuelve casi nada, no se borra el radar.
        sys.exit(f"Solo {len(events)} torneos recibidos; no se actualiza events.json")
    try:
        with open(out, encoding="utf-8") as f:
            old = json.load(f).get("events")
    except (OSError, ValueError):
        old = None
    if old == events:
        print(f"Sin cambios ({len(events)} torneos)")
        return
    now = datetime.datetime.now(ZoneInfo("Europe/Madrid")).strftime("%Y-%m-%dT%H:%M")
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"updated": now, "source": "pokedata.ovh", "events": events}, f, ensure_ascii=False, indent=0)
        f.write("\n")
    print(f"events.json actualizado: {len(events)} torneos")
    if unknown:
        print("Comunidades sin traducir:", ", ".join(sorted(unknown)))


if __name__ == "__main__":
    main()
