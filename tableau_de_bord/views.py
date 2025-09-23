from django.shortcuts import render
from stock.models import Produit
from django.db.models import F
from commandes.models import Commande
from ventes.models import Vente

def tableau_de_bord(request):
	produits = Produit.objects.all()
	produits_stock_faible = produits.filter(quantite__lte=F('seuil_alerte'))
	nb_commandes = Commande.objects.count()
	nb_ventes = Vente.objects.count()
	nb_produits = produits.count()
	nb_stock_faible = produits_stock_faible.count()
	context = {
		'nb_commandes': nb_commandes,
		'nb_ventes': nb_ventes,
		'nb_produits': nb_produits,
		'produits_stock_faible': produits_stock_faible,
		'nb_stock_faible': nb_stock_faible,
	}
	return render(request, 'tableau_de_bord.html', context)
