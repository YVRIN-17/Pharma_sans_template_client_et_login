


from django.urls import path
from . import views

urlpatterns = [
    path('', views.liste_clients, name='liste_client'),
    path('ajouter/', views.ajouter_client, name='ajouter_client'),
    path('<uuid:secretekey>/', views.detail_client, name='detail_client'),
    path('<uuid:secretekey>/modifier/', views.modifier_client, name='modifier_client'),
    path('<uuid:secretekey>/supprimer/', views.supprimer_client, name='supprimer_client'),

    path('<uuid:secretekey>/produits/', views.liste_produits_client, name='liste_produits_client'),

    path('commande/<uuid:commande_key>/modifier/', views.modifier_commande_client, name='modifier_commande_client'),
    path('commande/<uuid:commande_key>/supprimer/', views.supprimer_commande_client, name='supprimer_commande_client'),

    path('<uuid:secretekey>/espace/', views.espace_client, name='espace_client'),
    path('<uuid:secretekey>/commander/', views.passer_commande, name='passer_commande'),
    path('commande/<uuid:commande_key>/confirmer/', views.confirmer_paiement, name='confirmer_paiement'),
    path('<uuid:secretekey>/mails/', views.historique_mails, name='historique_mails'),

    path('<uuid:secretekey>/commandes/', views.liste_commandes, name='liste_commandes'),
    path('<uuid:secretekey>/factures/', views.liste_factures_client, name='liste_factures_client'),
    path('facture/<uuid:vente_key>/', views.voir_facture_client, name='voir_facture_client'),
    path('facture/<uuid:vente_key>/pdf/', views.telecharger_facture_client, name='telecharger_facture_client'),
]