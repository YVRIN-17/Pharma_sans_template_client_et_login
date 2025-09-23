from django.db import models


class EmailHistorique(models.Model):
	date = models.DateTimeField(auto_now_add=True)
	type = models.CharField(max_length=10, choices=[('reçu', 'Reçu'), ('envoyé', 'Envoyé')])
	expediteur = models.EmailField()
	destinataire = models.EmailField()
	sujet = models.CharField(max_length=255)
	message = models.TextField()

	def __str__(self):
		return f"{self.type.capitalize()} - {self.sujet} ({self.date:%d/%m/%Y %H:%M})"
