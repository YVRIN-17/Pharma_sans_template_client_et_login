from django.urls import path
from . import views

urlpatterns = [
    path('', views.liste_clients, name='liste_client'),
    path('ajouter/', views.ajouter_client, name='ajouter_client'),
    path('<uuid:secretekey>/', views.detail_client, name='detail_client'),
    path('<uuid:secretekey>/modifier/', views.modifier_client, name='modifier_client'),
    path('<uuid:secretekey>/supprimer/', views.supprimer_client, name='supprimer_client'),

    path('<uuid:secretekey>/espace/', views.espace_client, name='espace_client'),
    path('<uuid:secretekey>/commander/', views.passer_commande, name='passer_commande'),
    path('commande/<uuid:commande_key>/confirmer/', views.confirmer_paiement, name='confirmer_paiement'),
    path('<uuid:secretekey>/mails/', views.historique_mails, name='historique_mails'),
]