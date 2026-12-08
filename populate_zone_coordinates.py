
from decimal import Decimal

from monitoring.models import Zone


# Approximate Barangay reference coordinates.
# These are demonstration locations, not surveyed Zone coordinates.
barangay_coordinates = {
    "Biasong": (10.242000, 123.827000),
    "Bulacao": (10.269300, 123.844700),
    "Cadulawan": (10.278000, 123.838800),
    "Camp IV": (10.333330, 123.800000),
    "Cansojong": (10.251240, 123.853160),
    "Dumlog": (10.238780, 123.842400),
    "Jaclupan": (10.301380, 123.816500),
    "Lagtang": (10.271680, 123.836160),
    "Lawaan I": (10.259180, 123.830900),
    "Lawaan II": (10.258700, 123.834500),
    "Lawaan III": (10.265100, 123.831500),
    "Linao": (10.256200, 123.819000),
    "Maghaway": (10.277300, 123.816400),
    "Manipis": (10.321200, 123.786200),
    "Mohon": (10.249500, 123.825600),
    "Poblacion": (10.242800, 123.847700),
    "Pooc": (10.238300, 123.824200),
    "San Isidro": (10.259200, 123.840300),
    "San Roque": (10.253600, 123.861000),
    "Tabunoc": (10.263300, 123.841100),
    "Tangke": (10.250900, 123.861000),
    "Tapul": (10.300400, 123.799400),
}


# Small offsets for demonstration markers.
zone_offsets = {
    "Zone 1": (-0.00012, -0.00012),
    "Zone 2": (0.00000, 0.00000),
    "Zone 3": (0.00012, 0.00012),
}


zones = Zone.objects.filter(
    is_active=True
).select_related("barangay")

updated_count = 0
unmatched_barangays = []

for zone in zones:
    barangay_name = zone.barangay.name

    if barangay_name not in barangay_coordinates:
        unmatched_barangays.append(barangay_name)
        continue

    latitude, longitude = barangay_coordinates[barangay_name]

    offset_lat, offset_lng = zone_offsets.get(
        zone.zone_name,
        (0.0, 0.0)
    )

    zone.latitude = Decimal(
        str(round(latitude + offset_lat, 6))
    )

    zone.longitude = Decimal(
        str(round(longitude + offset_lng, 6))
    )

    zone.save(
        update_fields=["latitude", "longitude"]
    )

    updated_count += 1


print("--------------------------------")
print("ZONE COORDINATE UPDATE COMPLETE")
print("--------------------------------")
print(f"Updated Zones: {updated_count}")
print(f"Unmatched Barangays: {sorted(set(unmatched_barangays))}")
