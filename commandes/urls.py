from django.urls import path

from . import views
urlpatterns = [
    path('', views.liste_commandes, name='liste_commandes'),
    path('detail/<uuid:secretekey>/', views.detail_commande, name='detail_commande'),
    path('ajouter/<uuid:client_secretekey>/', views.ajouter_commande, name='ajouter_commande'),
    path('modifier/<uuid:secretekey>/', views.modifier_commande, name='modifier_commande'),
    path('supprimer/<uuid:secretekey>/', views.supprimer_commande, name='supprimer_commande'),
    path('redirect_ajouter/', views.redirect_ajouter_commande, name='redirect_ajouter_commande'),
    path('voir/<uuid:secretekey>/', views.voir_commande, name='voir_commande'),
    path('confirmer/<uuid:secretekey>/', views.admin_confirmer_commande, name='admin_confirmer_commande'),
]