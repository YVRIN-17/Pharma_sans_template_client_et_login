from django.urls import path
from . import views

urlpatterns = [
    path('espace-agent/', views.espace_agent, name='espace_agent'),
    path('', views.liste_produits_stock, name='liste_produits_stock'),
]
