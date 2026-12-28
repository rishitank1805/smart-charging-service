import math
from typing import Any

from rest_framework import serializers

from .constants import SLOT_MINUTES, SLOT_SECONDS
from .models import Session


class ChargingSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Session
        fields = "__all__"

    def validate(self, data: dict[str, Any]) -> dict[str, Any]:
        if any(isinstance(x, float) and not math.isfinite(x) for x in data.values()):
            raise serializers.ValidationError("Finite values required")
        timestamp = data["timestamp"]
        if timestamp.minute % SLOT_MINUTES or timestamp.second or timestamp.microsecond:
            raise serializers.ValidationError("Use quarter-hour intervals")
        end = data["departure"]
        if end <= timestamp or (end - timestamp).total_seconds() % SLOT_SECONDS:
            raise serializers.ValidationError("Invalid departure")
        if Session.objects.filter(
            site=data["site"],
            charger=data["charger"],
            timestamp__lt=end,
            departure__gt=timestamp,
        ).exists():
            raise serializers.ValidationError("Charger is occupied")

        return data
