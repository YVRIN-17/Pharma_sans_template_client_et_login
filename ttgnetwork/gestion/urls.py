from django.urls import path
from . import views

urlpatterns = [
    path('', views.acceuil, name='acceuil'),
    path('produits/', views.liste_produits, name='liste_produits'),
    path('produits/ajouter/', views.ajouter_produit, name='ajouter_produit'),
    path('produits/<uuid:secretekey>/modifier/', views.modifier_produit, name='modifier_produit'),
    path('produits/<uuid:secretekey>/supprimer/', views.supprimer_produit, name='supprimer_produit'),
    path('produits/<uuid:secretekey>/voir/', views.voir_produit, name='voir_produit'),
]