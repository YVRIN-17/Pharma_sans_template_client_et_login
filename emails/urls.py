from django.urls import path
from . import views

urlpatterns = [
    path('historique/', views.historique_emails, name='historique_emails'),
    path('supprimer/<int:mail_id>/', views.supprimer_mail, name='supprimer_mail'),
]
