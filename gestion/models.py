from django.db import models

import uuid

class Produit(models.Model):
    secretekey = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    nom = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    prix = models.DecimalField(max_digits=10, decimal_places=2)
    quantite = models.PositiveIntegerField(default=0)
    date_expiration = models.DateField(blank=True, null=True)
    date_ajout = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nom

    @property
    def est_en_rupture(self):
        return self.quantite <= 0

    @property
    def stock_faible(self):
        return self.quantite < 10
    @property
    def stock_actuel(self):
        return self.quantite


class MouvementStock(models.Model):
    ENTREE = "ENTREE"
    SORTIE = "SORTIE"
    TYPE_CHOICES = [
        (ENTREE, "Entrée"),
        (SORTIE, "Sortie"),
    ]

    produit = models.ForeignKey(Produit, on_delete=models.CASCADE, related_name="mouvements")
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    quantite = models.PositiveIntegerField()
    date = models.DateTimeField(auto_now_add=True)
    commentaire = models.TextField(blank=True)

    def appliquer(self):
        if self.type == self.ENTREE:
            self.produit.quantite += self.quantite
        elif self.type == self.SORTIE:
            if self.quantite > self.produit.quantite:
                raise ValueError("Stock insuffisant")
            self.produit.quantite -= self.quantite
        self.produit.save()

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.appliquer()

    def __str__(self):
        return f"{self.type} - {self.produit.nom} ({self.quantite})"