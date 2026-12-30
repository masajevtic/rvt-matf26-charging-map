from math import radians, sin, cos, asin, sqrt, isfinite

from functions.db import table
from functions.responses import json_response


def distance_km(lat1, lon1, lat2, lon2):
    # Haversine formula: distance on the surface of the Earth.
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2))
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 6371 * 2 * asin(sqrt(min(1, max(0, a))))


def handler(event, context):
    params = event.get("queryStringParameters") or {}
    try:
        lat = float(params.get("lat"))
        lon = float(params.get("lon"))
        radius = int(params.get("radius"))
    except (TypeError, ValueError):
        return json_response(400, {"error": "Neispravni parametri lat, lon ili radius."})

    if not (-90 <= lat <= 90 and -180 <= lon <= 180 and radius in (10, 20, 30, 50)):
        return json_response(400, {"error": "Neispravne koordinate ili poluprečnik."})

    result = table.scan()
    nearby = []
    for charger in result["Items"]:
        try:
            charger_lat = float(charger["latitude"])
            charger_lon = float(charger["longitude"])
        except (KeyError, TypeError, ValueError):
            continue
        if not (isfinite(charger_lat) and isfinite(charger_lon)
                and -90 <= charger_lat <= 90 and -180 <= charger_lon <= 180):
            continue

        distance = distance_km(lat, lon, charger_lat, charger_lon)
        if distance <= radius:
            charger.pop("details", None)
            charger["distanceKm"] = distance
            nearby.append(charger)

    nearby.sort(key=lambda charger: charger["distanceKm"])
    return json_response(200, {"count": len(nearby), "chargers": nearby})