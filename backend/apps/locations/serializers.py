from rest_framework import serializers

from .models import Municipality, Ward, Zone


class MunicipalitySerializer(serializers.ModelSerializer):
    ward_count = serializers.IntegerField(source="wards.count", read_only=True)

    class Meta:
        model = Municipality
        fields = [
            "id",
            "name",
            "code",
            "state",
            "country",
            "contact_email",
            "contact_phone",
            "address",
            "latitude",
            "longitude",
            "is_active",
            "ward_count",
            "created_at",
        ]


class ZoneSerializer(serializers.ModelSerializer):
    municipality_name = serializers.CharField(source="municipality.name", read_only=True)

    class Meta:
        model = Zone
        fields = [
            "id",
            "municipality",
            "municipality_name",
            "name",
            "code",
            "description",
            "is_active",
        ]


class WardSerializer(serializers.ModelSerializer):
    municipality_name = serializers.CharField(source="municipality.name", read_only=True)
    zone_name = serializers.CharField(source="zone.name", read_only=True)

    class Meta:
        model = Ward
        fields = [
            "id",
            "municipality",
            "municipality_name",
            "zone",
            "zone_name",
            "name",
            "ward_number",
            "postal_code",
            "population_estimate",
            "center_latitude",
            "center_longitude",
            "is_active",
        ]
