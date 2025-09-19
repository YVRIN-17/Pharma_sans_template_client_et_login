from django.db import models
from client.models import Client
from gestion.models import Produit
from commandes.models import Commande  # 👈 si tu veux relier une vente à une commande

import uuid

STATUTS = [
    ("EN_ATTENTE", "En attente"),
    ("PAYEE", "Payée"),
    ("ANNULEE", "Annulée"),
]

class Vente(models.Model):
    secretekey = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    numero_facture = models.CharField(max_length=50, unique=True, blank=True)
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name="ventes")
    commande = models.OneToOneField(Commande, on_delete=models.SET_NULL, null=True, blank=True)  # 👈 lien optionnel
    date_vente = models.DateTimeField(auto_now_add=True)
    statut = models.CharField(max_length=20, choices=STATUTS, default="EN_ATTENTE")
    remise = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f"Facture {self.numero_facture or self.secretekey} - {self.client.nom}"

    def save(self, *args, **kwargs):
        if not self.numero_facture:
            self.numero_facture = f"FAC-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def calculer_total(self):
        total = sum(ligne.sous_total() for ligne in self.lignes.all())
        total -= self.remise
        self.total = total
        self.save()


class LigneVente(models.Model):
    secretekey = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    vente = models.ForeignKey(Vente, on_delete=models.CASCADE, related_name="lignes")
    produit = models.ForeignKey(Produit, on_delete=models.CASCADE)
    quantite = models.PositiveIntegerField()
    prix_unitaire = models.DecimalField(max_digits=10, decimal_places=2)

    def sous_total(self):
        return self.quantite * self.prix_unitaire
    @property
    def __str__(self):
        return f"{self.produit.nom} x {self.quantite}"