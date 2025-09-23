from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User


from django.contrib.auth.password_validation import validate_password

from django.core.exceptions import ValidationError
import re

class RegisterForm(UserCreationForm):
    identifiant = forms.CharField(label="Identifiant (unique)")
    email = forms.EmailField(required=True, label="Adresse e-mail")
    nom_complet = forms.CharField(label="Nom complet")
    role = forms.ChoiceField(
        choices=[('agent', 'Agent de vente/stock'), ('client', 'Pharmacie cliente'), ('admin', 'Administrateur')],
        label="Type de compte"
    )

    error_messages = {
        'password_mismatch': "Les mots de passe ne correspondent pas.",
    }

    class Meta:
        model = User
        fields = ("identifiant", "nom_complet", "email", "role", "password1", "password2")
        labels = {
            'identifiant': "Identifiant (unique)",
            'nom_complet': 'Nom complet',
            'email': 'Adresse e-mail',
            'role': 'Type de compte',
            'password1': 'Mot de passe',
            'password2': 'Confirmer le mot de passe',
        }

    def clean_role(self):
        role = self.cleaned_data.get('role')
        from .models import User
        if role == 'admin' and User.objects.filter(role='admin').exists():
            raise forms.ValidationError("Un seul compte administrateur est autorisé.")
        return role

    def clean_email(self):
        return self.cleaned_data.get('email')

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        # On autorise le mot de passe identique au nom ou à l'email ou à l'identifiant
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError(self.error_messages['password_mismatch'], code='password_mismatch')
        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.identifiant = self.cleaned_data['identifiant']
        user.role = self.cleaned_data['role']
        user.nom_complet = self.cleaned_data['nom_complet']
        if commit:
            user.save()
        return user

from django.contrib.auth import authenticate

class LoginForm(forms.Form):
    login = forms.CharField(label="Identifiant ou Email")
    password = forms.CharField(widget=forms.PasswordInput, label="Mot de passe")

    def clean(self):
        cleaned_data = super().clean()
        login_value = cleaned_data.get('login')
        password = cleaned_data.get('password')
        user = None
        if login_value and password:
            from .models import User
            # Recherche par identifiant (case insensitive)
            try:
                user = User.objects.get(identifiant__iexact=login_value)
            except User.DoesNotExist:
                # Recherche par email (case insensitive)
                try:
                    user = User.objects.get(email__iexact=login_value)
                except User.DoesNotExist:
                    pass
            if user is not None and user.check_password(password):
                self.user = user
            else:
                raise forms.ValidationError("Identifiant/email ou mot de passe incorrect.")
        return cleaned_data

    def get_user(self):
        return getattr(self, 'user', None)
