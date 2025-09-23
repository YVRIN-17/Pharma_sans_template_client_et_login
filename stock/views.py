from gestion.models import Produit
# Vue liste des produits (pour le tableau de bord)
def liste_produits_stock(request):
	produits = Produit.objects.all()
	return render(request, "stock/liste_produits_stock.html", {"produits": produits})
from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test

def is_agent(user):
	return user.is_authenticated and user.role == 'agent'

@login_required
@user_passes_test(is_agent)
def espace_agent(request):
	# Exemple : page réservée aux agents de stock/vente
	return render(request, 'stock/espace_agent.html')
