"""Stock rules shared by manual receipt, purchasing and inter-store distribution.

Call receive_lot inside an atomic transaction while holding the medicine row
lock. That serializes batch registration with recall and other receivers.
"""
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import BatchRecall, PharmacyLot


def usable(lot):
    if lot.held or lot.recalled or lot.expiry < timezone.localdate() or BatchRecall.objects.filter(
            location_id=lot.location_id, medicine_id=lot.medicine_id, lot=lot.lot).exists():
        raise ValidationError("Restricted or expired stock cannot be received or moved.")


def increase(lot, quantity):
    if lot.balance + quantity > 2_147_483_647:
        raise ValidationError("The resulting balance exceeds the inventory limit.")
    lot.balance += quantity


def receive_lot(campus_id, store_id, medicine_id, batch, expiry, quantity):
    if expiry < timezone.localdate():
        raise ValidationError("Expiry has passed.")
    identity = dict(location_id=campus_id, medicine_id=medicine_id, lot=batch)
    if PharmacyLot.objects.filter(**identity).exclude(expiry=expiry).exists():
        raise ValidationError("The expiry conflicts with the batch at this campus.")
    lot, _ = PharmacyLot.objects.select_for_update().get_or_create(
        **identity, store_id=store_id, defaults={"expiry": expiry})
    usable(lot)
    increase(lot, quantity)
    lot.save(update_fields=["balance"])
    return lot
