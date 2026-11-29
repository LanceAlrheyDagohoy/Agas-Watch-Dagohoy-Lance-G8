
from django.db import models


class Barangay(models.Model):
    name = models.CharField(max_length=100)
    municipality = models.CharField(max_length=100)
    province = models.CharField(max_length=100)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Barangays"

    def __str__(self):
        return f"{self.name}, {self.municipality}"


class Zone(models.Model):
    barangay = models.ForeignKey(
        Barangay,
        on_delete=models.PROTECT,
        related_name="zones",
    )
    zone_name = models.CharField(max_length=100)
    description = models.CharField(max_length=255, blank=True, null=True)
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        blank=True,
        null=True,
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        blank=True,
        null=True,
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["barangay__name", "zone_name"]

    def __str__(self):
        return f"{self.barangay.name} - {self.zone_name}"
