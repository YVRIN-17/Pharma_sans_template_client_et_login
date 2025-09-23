# Vue pour confirmation de commande par l'admin
from django.contrib.auth.decorators import login_required, user_passes_test

@login_required
@user_passes_test(lambda u: u.role == 'admin')
def admin_confirmer_commande(request, secretekey):
    commande = get_object_or_404(Commande, secretekey=secretekey)
    if request.method == 'POST':
        commande.paiement_valide = True
        commande.statut = "VALIDEE"
        commande.save()
        return redirect('liste_commandes')
    return redirect('liste_commandes')
from django.shortcuts import render, get_object_or_404, redirect
from .models import Commande, LigneCommande
from client.models import Client
from gestion.models import Produit
from emails.views import envoyer_accuse_reception  # ✅ ajout

# Liste des commandes
def liste_commandes(request):
    commandes = Commande.objects.all().order_by("-date_commande")
    clients = Client.objects.all()
    produits = Produit.objects.all()
    return render(request, "commandes/liste_commandes.html", {
        "commandes": commandes,
        "clients": clients,
        "produits": produits
    })

# Détail d'une commande
def detail_commande(request, secretekey):
    commande = get_object_or_404(Commande, secretekey=secretekey)
    lignes = commande.lignes.all()
    # Calcul du montant total
    montant_total = sum(ligne.quantite * float(ligne.prix_unitaire) for ligne in lignes)
    return render(request, "commandes/detail_commande.html", {
        "commande": commande,
        "lignes": lignes,
        "montant_total": montant_total
    })

# Ajouter une commande
def ajouter_commande(request, client_secretekey):
    client = get_object_or_404(Client, secretekey=client_secretekey)
    produits = Produit.objects.all()

    if request.method == "POST":
        mode_paiement = request.POST.get("mode_paiement", "ESPECES")

        commande = Commande.objects.create(
            client=client,
            statut="ENVOYEE",
            mode_paiement=mode_paiement
        )

        for produit in produits:
            quantite = int(request.POST.get(f"quantite_{produit.id}", 0))
            if quantite > 0:
                LigneCommande.objects.create(
                    commande=commande,
                    produit=produit,
                    quantite=quantite,
                    prix_unitaire=produit.prix
                )

        envoyer_accuse_reception(commande)

        return redirect("detail_commande", secretekey=commande.secretekey)

    return render(request, "commandes/ajouter_commande.html", {
        "client": client,
        "produits": produits
    })

# Vue intermédiaire pour rediriger vers ajouter_commande
def redirect_ajouter_commande(request):
    client_secretekey = request.GET.get("client_secretekey")
    if client_secretekey:
        return redirect("ajouter_commande", client_secretekey=client_secretekey)
    return redirect("liste_commandes")

# Modifier une commande
def modifier_commande(request, secretekey):
    commande = get_object_or_404(Commande, secretekey=secretekey)
    produits = Produit.objects.all()
    lignes = commande.lignes.all()

    if request.method == "POST":
        nouveau_statut = request.POST.get("statut")
        if nouveau_statut in dict(Commande.STATUTS):
            commande.statut = nouveau_statut
            commande.save()

        for produit in produits:
            try:
                quantite = int(request.POST.get(f"quantite_{produit.id}", 0))
            except (ValueError, TypeError):
                quantite = 0

            ligne, created = LigneCommande.objects.get_or_create(
                commande=commande,
                produit=produit,
                defaults={"quantite": quantite, "prix_unitaire": produit.prix}
            )

            if not created:
                if quantite > 0:
                    ligne.quantite = quantite
                    ligne.save()
                else:
                    ligne.delete()

        return redirect("detail_commande", secretekey=commande.secretekey)

    return render(request, "commandes/modifier_commande.html", {
        "commande": commande,
        "produits": produits,
        "lignes": lignes
    })

# Supprimer une commande
def supprimer_commande(request, secretekey):
    commande = get_object_or_404(Commande, secretekey=secretekey)

    if request.method == "POST":
        commande.delete()
        return redirect("liste_commandes")

    return render(request, "commandes/supprimer_commande.html", {
        "commande": commande
    })

# Voir une commande
def voir_commande(request, secretekey):
    commande = get_object_or_404(Commande, secretekey=secretekey)
    lignes = commande.lignes.all()
    return render(request, "commandes/voir_commande.html", {
        "commande": commande,
        "lignes": lignes
    })

@property
def total(self):
    return sum(ligne.sous_total for ligne in self.lignes.all())    