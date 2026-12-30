from functions.db import table
from functions.responses import json_response


def handler(event, context):
    charger_id = (event.get("pathParameters") or {}).get("id")
    if not charger_id:
        return json_response(400, {"error": "Nedostaje ID punjača."})

    result = table.get_item(Key={"chargerId": charger_id})
    charger = result.get("Item")
    if not charger:
        return json_response(404, {"error": "Punjač nije pronađen."})

    return json_response(200, {
        "chargerId": charger["chargerId"],
        "title": charger.get("title"),
        "details": charger.get("details", {}),
    })