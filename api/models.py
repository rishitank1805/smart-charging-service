import uuid

from django.core.validators import MinValueValidator
from django.db import models

from . import constants


def nonnegative_float_field(minimum: float = 0) -> models.FloatField:
    return models.FloatField(validators=[MinValueValidator(minimum)])


class Session(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    site = models.UUIDField()
    timestamp = models.DateTimeField()
    charger = models.CharField(max_length=constants.DEVICE_NAME_LENGTH)
    departure = models.DateTimeField()
    required_kwh = nonnegative_float_field()
    max_kw = nonnegative_float_field(constants.MIN_POSITIVE_VALUE)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["site", "timestamp", "charger"], name="unique_record"
            )
        ]
