# Modifier une commande (client)
def modifier_commande_client(request, commande_key):
    commande = get_object_or_404(Commande, secretekey=commande_key)
    produits = Produit.objects.all()
    # Préparer un dictionnaire produit_id -> quantité existante
    quantites = {ligne.produit.id: ligne.quantite for ligne in commande.lignes.all()}
    if request.method == "POST":
        commande.lignes.all().delete()
        for produit in produits:
            quantite_str = request.POST.get(f"quantite_{produit.id}", "0")
            try:
                quantite = int(quantite_str)
            except (ValueError, TypeError):
                quantite = 0
            if quantite > 0:
                LigneCommande.objects.create(
                    commande=commande,
                    produit=produit,
                    quantite=quantite,
                    prix_unitaire=produit.prix
                )
        commande.mode_paiement = request.POST.get("mode_paiement", commande.mode_paiement)
        commande.save()
        return redirect("liste_commandes", secretekey=commande.client.secretekey)
    return render(request, "client/modifier_commande.html", {"commande": commande, "produits": produits, "quantites": quantites})

# Supprimer une commande (client)
def supprimer_commande_client(request, commande_key):
    commande = get_object_or_404(Commande, secretekey=commande_key)
    secretekey = commande.client.secretekey
    if request.method == "POST":
        commande.delete()
        return redirect("liste_commandes", secretekey=secretekey)
    return render(request, "client/supprimer_commande.html", {"commande": commande})
# Liste des produits pour le client
from gestion.models import Produit
def liste_produits_client(request, secretekey):
    client = get_object_or_404(Client, secretekey=secretekey)
    produits = Produit.objects.all()
    return render(request, 'client/liste_produits.html', {'client': client, 'produits': produits})
# Liste des commandes du client
def liste_commandes(request, secretekey):
    client = get_object_or_404(Client, secretekey=secretekey)
    commandes = client.commandes.all().order_by('-date_commande')
    return render(request, 'client/liste_commandes.html', {'client': client, 'commandes': commandes})
# Télécharger la facture PDF (client)
from django.http import HttpResponse
from django.template.loader import render_to_string
import weasyprint

def telecharger_facture_client(request, vente_key):
    from ventes.models import Vente
    vente = get_object_or_404(Vente, secretekey=vente_key)
    html = render_to_string('emails/facture_message.html', {'vente': vente})
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="facture_{vente.numero_facture}.pdf"'
    weasyprint.HTML(string=html).write_pdf(response)
    return response
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Client
from gestion.models import Produit
from commandes.models import Commande, LigneCommande
from ventes.models import Vente
from emails.views import envoyer_accuse_reception  # ✅ corriger si utils est dans views

# Liste des clients
def liste_clients(request):
    clients = Client.objects.all()
    return render(request, 'client/liste_clients.html', {'clients': clients})

# Détail d’un client
def detail_client(request, secretekey):
    client = get_object_or_404(Client, secretekey=secretekey)
    return render(request, 'client/detail_client.html', {'client': client})

# Ajouter un client
def ajouter_client(request):
    if request.method == "POST":
        nom = request.POST['nom']
        email = request.POST['email']
        telephone = request.POST.get('telephone', '')
        adresse = request.POST.get('adresse', '')

        if Client.objects.filter(email=email).exists():
            messages.error(request, "Un client avec cet email existe déjà.")
            return render(request, 'client/ajouter_client.html')

        Client.objects.create(nom=nom, email=email, telephone=telephone, adresse=adresse)
        return redirect('liste_client')

    return render(request, 'client/ajouter_client.html')

# Modifier un client
def modifier_client(request, secretekey):
    client = get_object_or_404(Client, secretekey=secretekey)
    if request.method == "POST":
        client.nom = request.POST['nom']
        client.email = request.POST['email']
        client.telephone = request.POST.get('telephone', '')
        client.adresse = request.POST.get('adresse', '')
        client.save()
        return redirect('detail_client', secretekey=client.secretekey)
    return render(request, 'client/modifier_client.html', {'client': client})

# Supprimer un client
def supprimer_client(request, secretekey):
    client = get_object_or_404(Client, secretekey=secretekey)
    if request.method == "POST":
        client.delete()
        return redirect('liste_client')
    return render(request, 'client/supprimer_client.html', {'client': client})

# Espace personnel du client
def espace_client(request, secretekey):
    client = get_object_or_404(Client, secretekey=secretekey)
    commandes = client.commandes.all().order_by("-date_commande")
    ventes = client.ventes.all().order_by("-date_vente")

    return render(request, "client/espace_client.html", {
        "client": client,
        "commandes": commandes,
        "ventes": ventes
    })

# Passer une commande
def passer_commande(request, secretekey):
    client = get_object_or_404(Client, secretekey=secretekey)
    produits = Produit.objects.all()

    if request.method == "POST":
        mode_paiement = request.POST.get("mode_paiement", "ESPECES")
        commande = Commande.objects.create(client=client, mode_paiement=mode_paiement, statut="ENVOYEE")

        for produit in produits:
            quantite_str = request.POST.get(f"quantite_{produit.id}", "0")
            try:
                quantite = int(quantite_str)
            except (ValueError, TypeError):
                quantite = 0
            if quantite > 0:
                LigneCommande.objects.create(
                    commande=commande,
                    produit=produit,
                    quantite=quantite,
                    prix_unitaire=produit.prix
                )

        envoyer_accuse_reception(commande)
        return redirect("espace_client", secretekey=client.secretekey)

    return render(request, "client/passer_commande.html", {
        "client": client,
        "produits": produits
    })

# Confirmer le paiement
def confirmer_paiement(request, commande_key):
    commande = get_object_or_404(Commande, secretekey=commande_key)

    if request.method == "POST":
        commande.paiement_valide = True
        commande.statut = "VALIDEE"
        commande.save()
        return redirect("espace_client", secretekey=commande.client.secretekey)

    return render(request, "client/confirmer_paiement.html", {"commande": commande})

# Historique des mails envoyés
def historique_mails(request, secretekey):
    client = get_object_or_404(Client, secretekey=secretekey)
    commandes = client.commandes.filter(accuse_envoye=True)
    ventes = client.ventes.all().order_by('-date_vente')

    return render(request, "client/historique_mails.html", {
        "client": client,
        "commandes": commandes,
        "ventes": ventes
    })

# Liste des factures du client
def liste_factures_client(request, secretekey):
    client = get_object_or_404(Client, secretekey=secretekey)
    ventes = client.ventes.all().order_by("-date_vente")
    return render(request, "client/liste_factures.html", {"client": client, "ventes": ventes})

# Détail d'une facture
def voir_facture_client(request, vente_key):
    from ventes.models import Vente
    vente = get_object_or_404(Vente, secretekey=vente_key)
    return render(request, "client/detail_facture.html", {"vente": vente})