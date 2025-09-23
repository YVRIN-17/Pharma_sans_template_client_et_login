from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.contrib import messages
from django.conf import settings
from django.core.mail import EmailMessage
from .models import Vente, LigneVente
from decimal import Decimal
from weasyprint import HTML
from decimal import Decimal
import os
import uuid

from .models import Vente
from client.models import Client
from commandes.models import Commande

from django.shortcuts import get_object_or_404
def modifier_vente(request, secretekey):
    vente = get_object_or_404(Vente, secretekey=secretekey)
    clients = Client.objects.all()
    commandes = Commande.objects.filter(statut='EN_ATTENTE')

    if request.method == "POST":
        client_id = request.POST.get('client')
        commande_id = request.POST.get('commande')
        remise = request.POST.get('remise') or 0
       
        remise = Decimal(remise)
        statut = request.POST.get('statut', 'EN_ATTENTE')

        vente.client = get_object_or_404(Client, id=client_id)
        vente.commande = Commande.objects.get(id=commande_id) if commande_id else None
        vente.remise = remise
        vente.statut = statut
        vente.save()
        return redirect('facture_detail', secretekey=vente.secretekey)

    return render(request, 'ventes/modifier_vente.html', {
        'vente': vente,
        'clients': clients,
        'commandes': commandes
    })

#  Liste des ventes
def liste_ventes(request):
    ventes = Vente.objects.select_related('client').order_by('-date_vente')
    return render(request, 'ventes/liste_ventes.html', {'ventes': ventes})

#  Ajouter une vente

def ajouter_vente(request):
    clients = Client.objects.all()
    client_id = request.GET.get('client') or request.POST.get('client')
    client = Client.objects.filter(id=client_id).first() if client_id else None

    commandes = Commande.objects.filter(
        client=client,
        vente__isnull=True
    ).exclude(statut='ANNULEE') if client else Commande.objects.none()

    vente = None
    commande = None
    lignes_commande = []

    if request.method == "POST":
        commande_id = request.POST.get('commande')
        commande = Commande.objects.get(id=commande_id) if commande_id else None

        remise = Decimal(request.POST.get('remise') or 0)
        statut = request.POST.get('statut', 'EN_ATTENTE')

        # Générer une clé secrète si absente
        if client and not getattr(client, 'secretekey', None):
            client.secretekey = uuid.uuid4()
            client.save()

        # Vérification du paiement
        if commande and commande.mode_paiement != "ESPECES" and not commande.paiement_valide:
            messages.error(request, "Le paiement n'a pas encore été validé pour cette commande.")
            return redirect('ajouter_vente')

        # Empêcher la création d'une vente si une vente existe déjà pour cette commande
        if commande and hasattr(commande, 'vente') and commande.vente is not None:
            messages.error(request, "Une vente existe déjà pour cette commande. Impossible de créer une nouvelle facture.")
            return redirect('ajouter_vente')

        # ✅ Création de la vente
        vente = Vente.objects.create(
            client=client,
            commande=commande,
            remise=remise,
            statut=statut
        )

        # ✅ Création des lignes de vente à partir de la commande
        if commande:
            for ligne_commande in commande.lignes.all():
                LigneVente.objects.create(
                    vente=vente,
                    produit=ligne_commande.produit,
                    quantite=ligne_commande.quantite,
                    prix_unitaire=ligne_commande.prix_unitaire
                )

        # ✅ Calcul du total
        vente.calculer_total()

        # ✅ Mise à jour du statut de la commande
        if commande:
            commande.statut = "FACTUREE"
            commande.save()

        # ✅ Envoi de la facture par mail
        try:
            subject = f"Votre facture - {vente.numero_facture}"
            message = render_to_string('ventes/facture_email.html', {'vente': vente})
            email = EmailMessage(subject, message, to=[vente.client.email])
            email.content_subtype = 'html'
            email.send(fail_silently=True)
        except Exception as e:
            print("Erreur envoi facture mail:", e)

        return redirect('facture_detail', secretekey=vente.secretekey)

    # Affichage des lignes de commande dans le formulaire
    if client and commandes.count() == 1:
        commande = commandes.first()
        lignes_commande = commande.lignes.all()

    return render(request, 'ventes/modifier_vente.html', {
        'vente': vente,
        'clients': clients,
        'commandes': commandes,
        'commande_selectionnee': commande,
        'lignes_commande': lignes_commande
    })

#  Supprimer une vente
def supprimer_vente(request, secretekey):
    vente = get_object_or_404(Vente, secretekey=secretekey)

    if request.method == "POST":
        vente.delete()
        return redirect('liste_ventes')

    return render(request, 'ventes/supprimer_vente.html', {'vente': vente})

#  Voir la facture HTML
def facture_detail(request, secretekey):
    vente = get_object_or_404(Vente, secretekey=secretekey)
    vente.calculer_total()

    # Déterminer la couleur du badge
    statut_classes = {
        "PAYEE": "success",
        "EN_ATTENTE": "warning",
        "ANNULEE": "danger"
    }
    badge_class = statut_classes.get(vente.statut.upper(), "secondary")

    return render(request, 'ventes/facture.html', {
        'vente': vente,
        'badge_class': badge_class,
        'logo_url': '/static/images/logo.png',
        'signature_url': '/static/images/signature.png'
    })

# 🧾 Générer la facture PDF
def facture_pdf(request, secretekey):
    vente = get_object_or_404(Vente, secretekey=secretekey)

    logo_url = request.build_absolute_uri('/static/images/logo.png')
    signature_url = request.build_absolute_uri('/static/images/signature.png')

    html_string = render_to_string('ventes/facture.html', {
        'vente': vente,
        'logo_url': logo_url,
        'signature_url': signature_url
    })

    html = HTML(string=html_string, base_url=request.build_absolute_uri())
    css_path = os.path.join(settings.BASE_DIR, 'ttgnetwork', 'static', 'css', 'facture.css')

    if os.path.exists(css_path):
        pdf = html.write_pdf(stylesheets=[css_path])
    else:
        pdf = html.write_pdf()

    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename=facture_{vente.numero_facture}.pdf'
    return response

# ✅ Confirmer le paiement d'une commande
def confirmer_paiement(request, secretekey):
    commande = get_object_or_404(Commande, secretekey=secretekey)

    if request.method == "POST":
        commande.paiement_valide = True
        commande.statut = "VALIDEE"
        commande.save()
        messages.success(request, "✅ Paiement confirmé avec succès.")
        return redirect('liste_commandes')

    return render(request, 'ventes/confirmer_paiement.html', {'commande': commande})

def calculer_total(self):
    total = sum(ligne.sous_total for ligne in self.lignes.all())
    self.total = total - self.remise
    self.save()