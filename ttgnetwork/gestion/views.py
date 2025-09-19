from django.shortcuts import render, redirect, get_object_or_404
from .models import Produit

# Page d'accueil
def acceuil(request):
    return render(request, 'acceuil.html')

# Liste des produits
def liste_produits(request):
    produits = Produit.objects.all()
    return render(request, 'gestion/liste_produits.html', {'produits': produits})

# Ajouter un produit
def ajouter_produit(request):
    if request.method == "POST":
        nom = request.POST['nom']
        prix = request.POST['prix']
        quantite = request.POST['quantite']
        Produit.objects.create(nom=nom, prix=prix, quantite=quantite)
        return redirect('liste_produits')
    return render(request, 'gestion/ajouter_produits.html')

# Modifier un produit (avec UUID sécurisé)
def modifier_produit(request, secretekey):
    produit = get_object_or_404(Produit, secretekey=secretekey)
    if request.method == "POST":
        produit.nom = request.POST['nom']
        produit.prix = request.POST['prix']
        produit.quantite = request.POST['quantite']
        produit.save()
        return redirect('liste_produits')
    return render(request, 'gestion/modifier_produit.html', {'produit': produit})

# Supprimer un produit (avec confirmation)
def supprimer_produit(request, secretekey):
    produit = get_object_or_404(Produit, secretekey=secretekey)
    if request.method == "POST":
        produit.delete()
        return redirect('liste_produits')
    return render(request, 'gestion/supprimer_produit.html', {'produit': produit})

def voir_produit(request, secretekey):
    produit = get_object_or_404(Produit, secretekey=secretekey)
    return render(request, 'gestion/voir_produit.html', {'produit': produit})