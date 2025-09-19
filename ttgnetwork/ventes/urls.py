from django.urls import path
from . import views

urlpatterns = [
    path('', views.liste_ventes, name='liste_ventes'),  # page d'accueil des ventes
    path('ajouter/', views.ajouter_vente, name='ajouter_vente'),
    path('<uuid:secretekey>/modifier/', views.modifier_vente, name='modifier_vente'),
    path('<uuid:secretekey>/supprimer/', views.supprimer_vente, name='supprimer_vente'),
    path('facture/<uuid:secretekey>/', views.facture_detail, name='facture_detail'),
    path('facture/pdf/<uuid:secretekey>/', views.facture_pdf, name='facture_pdf'),
    path('confirmer-paiement/<uuid:secretekey>/', views.confirmer_paiement, name='confirmer_paiement'),  # ✅ nouvelle vue
]