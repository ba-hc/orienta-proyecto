import uuid
from django.conf import settings
from django.db import models


class Process(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    encrypted_payload = models.BinaryField()
    updated_at = models.DateTimeField(auto_now=True)


class Offer(models.Model):
    code = models.CharField(primary_key=True, max_length=20)
    title = models.CharField(max_length=120)
    cycle = models.PositiveIntegerField()
    source_url = models.URLField()
    source_label = models.CharField(max_length=100)
    source_date = models.DateField()
    # Fixture técnica; no pretende ser el modelo lógico 3FN del MVP de Mauro.
    attributes = models.JSONField()

    def __str__(self):
        return self.title
