
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

class Produit(models.Model):
	nom = models.CharField(max_length=255)
	description = models.TextField(blank=True)
	quantite = models.PositiveIntegerField(default=0)
	seuil_alerte = models.PositiveIntegerField(default=10, help_text="Seuil pour alerte stock bas")
	date_ajout = models.DateTimeField(auto_now_add=True)

	def stock_faible(self):
		return self.quantite <= self.seuil_alerte

	def __str__(self):
		return self.nom

class MouvementStock(models.Model):
	ENTREE = 'ENTREE'
	SORTIE = 'SORTIE'
	TYPE_CHOICES = [
		(ENTREE, 'Entrée'),
		(SORTIE, 'Sortie'),
	]
	produit = models.ForeignKey(Produit, on_delete=models.CASCADE, related_name='mouvements')
	type_mouvement = models.CharField(max_length=10, choices=TYPE_CHOICES)
	quantite = models.PositiveIntegerField()
	date = models.DateTimeField(default=timezone.now)
	utilisateur = models.ForeignKey(get_user_model(), on_delete=models.SET_NULL, null=True, blank=True)
	commentaire = models.TextField(blank=True)

	def __str__(self):
		return f"{self.type_mouvement} - {self.produit.nom} ({self.quantite}) le {self.date.strftime('%d/%m/%Y %H:%M')}"
