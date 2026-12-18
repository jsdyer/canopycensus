"""Derive aggregate walk counts from separately retrieved Township responses."""
from collections import Counter
from datetime import date
import json
from math import cos, dist, hypot, radians
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
SERVICE = "https://services5.arcgis.com/frpHL0Fv8koQRVWY/arcgis/rest/services/"
TREES = SERVICE + "Tree_Inventory/FeatureServer/0"
TRAILS = SERVICE + "Trails/FeatureServer/0"
BOX = [-122.605, 49.163, -122.54, 49.21]
ROUTE = "Fort to Fort Trail"
BANDS = (10, 20, 30)


def urls():
    count = dict(returnCountOnly="true", f="json")
    area = dict(where="1=1", geometry=",".join(map(str, BOX)), geometryType="esriGeometryEnvelope",
                inSR=4326, spatialRel="esriSpatialRelIntersects")
    trees = TREES + "/query?"
    return {
        "total": trees + urlencode(dict(where="1=1", **count)),
        "heritage": trees + urlencode(dict(where="TreeType='Heritage Tree'", **count)),
        "count": trees + urlencode(dict(**area, **count)),
        "trees": trees + urlencode(dict(**area, returnGeometry="true", outFields="OBJECTID,TreeName,TreeType",
                                        outSR=4326, f="geojson")),
        "trail": TRAILS + "/query?" + urlencode(dict(where=f"TrailName='{ROUTE}'", returnGeometry="true",
                                                      outFields="OBJECTID,TrailName", outSR=4326, f="geojson")),
    }


def xy(point):
    lon, lat = point
    if not (BOX[0] <= lon <= BOX[2] and BOX[1] <= lat <= BOX[3]):
        raise ValueError("Coordinate outside query envelope")
    return 6371008.8 * radians(lon + 122.58) * cos(radians(49.1726)), 6371008.8 * radians(lat - 49.1726)


def distance(point, start, end):
    dx, dy = end[0] - start[0], end[1] - start[1]
    x, y = point[0] - start[0], point[1] - start[1]
    fraction = ((x*dx + y*dy) / (dx*dx + dy*dy)) if dx or dy else 0
    fraction = min(1, max(0, fraction))
    return hypot(x - fraction*dx, y - fraction*dy)


def aggregate(data, checked):
    total, heritage, expected = (data[key]["count"] for key in ("total", "heritage", "count"))
    if not (0 <= heritage <= total and 0 < expected <= total):
        raise ValueError("Unexpected source counts")
    for key in ("trail", "trees"):
        if data[key].get("properties", {}).get("exceededTransferLimit") or data[key].get("exceededTransferLimit"):
            raise ValueError("Incomplete service response")
    matches = [f for f in data["trail"]["features"] if f["properties"]["OBJECTID"] == 362]
    if len(matches) != 1 or matches[0]["properties"]["TrailName"] != ROUTE:
        raise ValueError("Review the trail record")
    geometry = matches[0]["geometry"]
    if geometry["type"] != "LineString":
        raise ValueError("Review the trail shape")
    line = [xy(p) for p in geometry["coordinates"]]
    ends = sorted([line[0], line[-1]])
    reviewed = [xy(p) for p in [[-122.581334, 49.173423], [-122.578167, 49.171789]]]
    length = sum(dist(a, b) for a, b in zip(line, line[1:]))
    if any(dist(a, b) > 7 for a, b in zip(ends, reviewed)) or not 295 <= length <= 305:
        raise ValueError("Review the route and access before publishing")
    counts = {band: Counter() for band in BANDS}
    seen = set()
    for row in data["trees"]["features"]:
        properties = row["properties"]
        key = properties["OBJECTID"]
        if not isinstance(key, int) or key in seen or row["geometry"]["type"] != "Point":
            raise ValueError("Repeated ID or unexpected feature")
        seen.add(key)
        point = xy(row["geometry"]["coordinates"])
        metres = min(distance(point, a, b) for a, b in zip(line, line[1:]))
        for band in BANDS:
            if metres <= band:
                counts[band][properties.get("TreeName") or "Name unreported"] += 1
    if len(seen) != expected or not counts[max(BANDS)]:
        raise ValueError("Incomplete or empty extract")
    groups = [{"label": name, "counts": [counts[b][name] for b in BANDS]}
              for name in sorted(counts[max(BANDS)], key=lambda k: (-counts[max(BANDS)][k], k))]
    return dict(checked=date.fromisoformat(checked).isoformat(), total=total, heritage=heritage,
                metres=round(length), bands=list(BANDS), groups=groups)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--date")
    args = parser.parse_args()
    if args.input and args.date:
        inputs = {name: json.loads((args.input / (name + ".json")).read_text()) for name in urls()}
        print(json.dumps(aggregate(inputs, args.date), ensure_ascii=False, indent=2))
    else:
        for key, url in urls().items():
            print(key + ".json", url)
