import json
import os
import urllib.parse
import urllib.request
from decimal import Decimal

from functions.db import table
from functions.towns import town_from_address

OCM_URL = "https://api.openchargemap.io/v3/poi"



def fetch_chargers():
    """Downloads every charger in Serbia from Open Charge Map, as a list of dicts."""
    # TODO: the same URL you called with curl: key, countrycode, maxresults, compact, verbose.
    #       The key comes from os.environ["OCM_API_KEY"], never write it into the code.
    # TODO: download it with urllib.request and return json.load(response, parse_float=Decimal)
    params = {
        "key": os.environ["OCM_API_KEY"],
        "countrycode": "RS",
        "maxresults": 10000,
        "compact": False,
        "verbose": False,
    }
    request = urllib.request.Request(
    OCM_URL + "?" + urllib.parse.urlencode(params),
    headers={"User-Agent": "ChargingMap-MATF-2026"}
    )
    with urllib.request.urlopen(request) as response:
        return json.load(response, parse_float=Decimal)


def to_item(charger):
    """One OCM charger (see docs/ocm-primer.json) -> one item for our DynamoDB table."""
    #       keep only what the page needs ("Prikaz na mapi" in projekat.pdf):
    #       chargerId (the primary key, a string), town (town_from_address, for searching), townRaw (as OCM wrote it),
    #       title, addressLine1, postcode, latitude, longitude, numberOfPoints, isRecentlyVerified
    # Hint: boto3 refuses Python floats; DynamoDB numbers must be Decimal(str(value)).
    # Hint: DynamoDB refuses an empty string as an index key.
    address = charger.get("AddressInfo", {})

    item = {
        "chargerId": str(charger["ID"]),
        "town": town_from_address(address),
        "townRaw": address.get("Town"),
        "title": address.get("Title"),
        "addressLine1": address.get("AddressLine1"),
        "postcode": address.get("Postcode"),
        "latitude": Decimal(str(address["Latitude"])),
        "longitude": Decimal(str(address["Longitude"])),
        "numberOfPoints": charger.get("NumberOfPoints"),
        "isRecentlyVerified": charger.get("IsRecentlyVerified"),
    }

    # Additional information, returned only by the details endpoint.
    connections = []
    for connection in charger.get("Connections") or []:
        connection_type = connection.get("ConnectionType") or {}
        connections.append({
            "type": connection_type.get("Title"),
            "typeId": connection.get("ConnectionTypeID"),
            "powerKW": connection.get("PowerKW"),
            "quantity": connection.get("Quantity"),
        })

    item["details"] = {
        "usageCost": charger.get("UsageCost"),
        "operator": (charger.get("OperatorInfo") or {}).get("Title"),
        "connections": connections,
    }

    return {
        key: value for key, value in item.items()
        if value not in [None, ""]
    }

def handler(event, context):
    # TODO: fetch the chargers, turn each one into an item and write them all into the table.
    #       table.batch_writer() writes many items at once.
    # TODO: return something short to look at in the logs, for example how many chargers were written
    
    items = [to_item(charger) for charger in fetch_chargers()]
    with table.batch_writer() as batch:
        for item in items:
            batch.put_item(Item=item)
    print(f"Written {len(items)} chargers")
    return {"writen": len(items)}