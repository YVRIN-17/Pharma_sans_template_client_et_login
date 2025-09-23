

from django.contrib.auth.decorators import login_required, user_passes_test

# Vue pour création d'utilisateur par l'admin
@login_required
@user_passes_test(lambda u: u.role == 'admin')
def admin_create_user(request):
    from .forms import RegisterForm
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Utilisateur créé avec succès.")
            return redirect('user_list')
    else:
        form = RegisterForm()
    return render(request, 'accounts/admin_create_user.html', {'form': form})
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .forms import RegisterForm, LoginForm
from .models import User
from client.models import Client # ✅ Import du modèle Client

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            if User.objects.filter(role='admin').exists() and user.role == 'admin':
                messages.error(request, "Un seul compte administrateur est autorisé.")
                return render(request, 'accounts/register.html', {'form': form})
            user.save()
            # Création automatique du Client si rôle client
            if user.role == 'client':
                from client.models import Client
                if not Client.objects.filter(email=user.email).exists():
                    Client.objects.create(
                        nom=user.nom_complet or user.identifiant,
                        email=user.email
                    )
            messages.success(request, "Compte créé avec succès. Connectez-vous.")
            return redirect('login')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = form.get_user()
            if user is not None:
                if user.is_blocked:
                    messages.error(request, "Votre compte est bloqué.")
                    return render(request, 'accounts/login.html', {'form': form})
                
                login(request, user)

                # Redirection selon le rôle
                if user.role == 'admin':
                    return redirect('tableau_de_bord')
                elif user.role == 'agent':
                    return redirect('espace_agent')
                elif user.role == 'client':
                    client = Client.objects.filter(email=user.email).first()
                    if client:
                        return redirect('liste_produits_client', secretekey=client.secretekey)
                    else:
                        messages.error(request, "Aucun espace client associé à ce compte.")
                        return redirect('acceuil')
                else:
                    return redirect('liste_produits')
            else:
                messages.error(request, "Identifiant/email ou mot de passe incorrect.")
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})
    

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
@user_passes_test(lambda u: u.role == 'admin')
def user_list(request):
    users = User.objects.exclude(pk=request.user.pk)

    # Ajouter le client associé à chaque user
    for user in users:
        user.client = Client.objects.filter(email=user.email).first()

    return render(request, 'accounts/user_list.html', {'users': users})

@login_required
@user_passes_test(lambda u: u.role == 'admin')
def block_user(request, user_id):
    user = User.objects.get(pk=user_id)
    user.is_blocked = True
    user.save()
    return redirect('user_list')

@login_required
@user_passes_test(lambda u: u.role == 'admin')
def unblock_user(request, user_id):
    user = User.objects.get(pk=user_id)
    user.is_blocked = False
    user.save()
    return redirect('user_list')

@login_required
@user_passes_test(lambda u: u.role == 'admin')
def delete_user(request, user_id):
    user = User.objects.get(pk=user_id)
    user.delete()
    return redirect('user_list')
