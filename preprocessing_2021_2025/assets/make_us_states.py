"""Build assets/us_states_albers.json: US state outlines, projected for plotting, used by notebook 03 (B4).

Source: US Census Bureau cartographic boundary file cb_2023_us_state_20m (public domain),
https://www2.census.gov/geo/tiger/GENZ2023/shp/cb_2023_us_state_20m.zip

Projection: Albers equal-area conic. The lower 48 + DC use the standard US parameters; Alaska and Hawaii get their own
Albers parameters and are scaled and moved below the southwest, as on most US maps.

Usage: python make_us_states.py <path to cb_2023_us_state_20m.shp>   (needs: pip install pyshp)
"""
import json
import math
import sys

import shapefile   # pyshp

ALBERS = {   # (lon0, lat0, lat1, lat2)
    "lower48": (-96.0, 37.5, 29.5, 45.5),
    "AK": (-154.0, 50.0, 55.0, 65.0),
    "HI": (-157.0, 13.0, 8.0, 18.0),
}
INSET = {"AK": (0.35, -0.30, -0.33), "HI": (1.0, -0.13, -0.33)}   # scale, x shift, y shift (Earth radii)
KEEP_FIPS = {f"{i:02d}" for i in range(1, 57)} - {"03", "07", "14", "43", "52"}   # 50 states + DC


def albers(lon, lat, lon0, lat0, lat1, lat2):
    lon, lat, lon0, lat0, lat1, lat2 = map(math.radians, (lon, lat, lon0, lat0, lat1, lat2))
    n = (math.sin(lat1) + math.sin(lat2)) / 2
    c = math.cos(lat1) ** 2 + 2 * n * math.sin(lat1)
    rho0 = math.sqrt(c - 2 * n * math.sin(lat0)) / n
    rho = math.sqrt(c - 2 * n * math.sin(lat)) / n
    theta = n * (lon - lon0)
    return rho * math.sin(theta), rho0 - rho * math.cos(theta)


def main(path):
    reader = shapefile.Reader(path)
    fields = [f[0] for f in reader.fields[1:]]
    states = {}
    for rec, shp in zip(reader.records(), reader.shapes()):
        r = dict(zip(fields, rec))
        fips, abbr = r["STATEFP"], r["STUSPS"]
        if fips not in KEEP_FIPS:
            continue
        key = abbr if abbr in INSET else "lower48"
        parts = list(shp.parts) + [len(shp.points)]
        rings = []
        for a, b in zip(parts[:-1], parts[1:]):
            pts = shp.points[a:b]
            if abbr == "AK" and any(lon > 0 for lon, _ in pts):   # Aleutians across the date line
                continue
            ring = []
            for lon, lat in pts:
                x, y = albers(lon, lat, *ALBERS[key])
                if abbr in INSET:
                    s, dx, dy = INSET[abbr]
                    x, y = x * s + dx, y * s + dy
                ring.append([round(x, 4), round(y, 4)])
            if len(ring) >= 4:
                rings.append(ring)
        states[str(int(fips))] = {"abbr": abbr, "name": r["NAME"], "rings": rings}
    out = "us_states_albers.json"
    with open(out, "w") as f:
        json.dump({"source": "US Census Bureau, cb_2023_us_state_20m; Albers equal-area projection",
                   "states": states}, f, separators=(",", ":"))
    print(f"{len(states)} states -> {out}")


if __name__ == "__main__":
    main(sys.argv[1])
