from django.db import models
from client.models import Client
from gestion.models import Produit
import uuid

class Commande(models.Model):
    secretekey = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    STATUTS = [
        ("ENVOYEE", "Envoyée"),
        ("RECUE", "Reçue"),
        ("VALIDEE", "Validée"),
        ("TRAITEE", "Traitée"),
        ("ANNULEE", "Annulée"),
    ]

    MODES_PAIEMENT = [
        ("ESPECES", "Espèces"),
        ("MOBILE_MONEY", "Mobile Money"),
        ("CARTE", "Carte Bancaire"),
    ]

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name="commandes")
    date_commande = models.DateTimeField(auto_now_add=True)
    statut = models.CharField(max_length=20, choices=STATUTS, default="ENVOYEE")
    mode_paiement = models.CharField(max_length=20, choices=MODES_PAIEMENT, default="ESPECES")
    paiement_valide = models.BooleanField(default=False)
    accuse_envoye = models.BooleanField(default=False)

    def __str__(self):
        return f"Commande #{self.secretekey} - {self.client.nom}"

class LigneCommande(models.Model):
    secretekey = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    commande = models.ForeignKey(Commande, on_delete=models.CASCADE, related_name="lignes")
    produit = models.ForeignKey(Produit, on_delete=models.CASCADE)
    quantite = models.PositiveIntegerField()
    prix_unitaire = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.produit.nom} x {self.quantite}"

    @property
    def sous_total(self):
        return self.quantite * self.prix_unitaire