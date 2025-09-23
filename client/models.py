from django.db import models
from django.contrib.auth import get_user_model
import uuid

User = get_user_model()

class Client(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    secretekey = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    nom = models.CharField(max_length=150)
    email = models.EmailField(unique=False)
    telephone = models.CharField(max_length=20, blank=True)
    adresse = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"{self.nom}"