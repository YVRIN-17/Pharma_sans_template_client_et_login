
# Suppression d'un mail par l'admin
from django.shortcuts import redirect, get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import EmailHistorique

@login_required
@user_passes_test(lambda u: u.role == 'admin')
def supprimer_mail(request, mail_id):
    mail = get_object_or_404(EmailHistorique, id=mail_id)
    if request.method == 'POST':
        mail.delete()
    return redirect('historique_emails')

# Vue historique des emails pour admin
@login_required
@user_passes_test(lambda u: u.role == 'admin')
def historique_emails(request):
    emails = EmailHistorique.objects.order_by('-date')
    return render(request, 'emails/historique.html', {'emails': emails})
from django.shortcuts import render

# Create your views here.
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from weasyprint import HTML
import os
from django.conf import settings

# ✅ Import des modèles utilisés
from commandes.models import Commande
from client.models import Client
from ventes.models import Vente

def envoyer_accuse_reception(commande):
    destinataire = commande.client.email
    sujet = f"Accusé de réception - Commande {commande.secretekey}"
    contenu = render_to_string('emails/accuse_reception.html', {'commande': commande})

    email = EmailMessage(sujet, contenu, settings.DEFAULT_FROM_EMAIL, [destinataire])
    email.content_subtype = "html"
    email.send()

    # ✅ Mise à jour du statut d'envoi
    commande.accuse_envoye = True
    commande.save()


def envoyer_facture_par_mail(vente):
    commande = vente.commande
    destinataire = commande.client.email

    html_string = render_to_string('ventes/facture.html', {
        'vente': vente,
        'logo_url': '/static/images/logo.png',
        'signature_url': '/static/images/signature.png'
    })

    html = HTML(string=html_string, base_url="http://127.0.0.1:8000/")
    css_path = os.path.join(settings.BASE_DIR, 'ttgnetwork', 'static', 'css', 'facture.css')
    pdf = html.write_pdf(stylesheets=[css_path])
    nom_facture = f"facture_{vente.numero_facture or vente.secretekey}.pdf"

    corps = render_to_string('emails/facture_message.html', {
        'vente': vente,
        'commande': commande
    })

    email = EmailMessage(
        subject="Votre facture TTGNetwork",
        body=corps,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[destinataire]
    )
    email.content_subtype = "html"
    email.attach(nom_facture, pdf, "application/pdf")
    email.send()

    # ✅ Mise à jour du statut d'envoi
    vente.facture_envoyee = True
    vente.save()