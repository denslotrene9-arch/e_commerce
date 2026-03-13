from django import forms
from .models import Contact, Produit, Categorie
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class ProduitForm(forms.ModelForm):
    class Meta:
        model = Produit
        fields = '__all__'


class CategorieForm(forms.ModelForm):
    class Meta:
        model = Categorie
        fields = '__all__'


class RegisterForm(UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

from django import forms
from .models import PanierItem, Commande


class AjouterAuPanierForm(forms.ModelForm):

    quantite = forms.IntegerField(
        min_value=1,
        label="Quantité",
        widget=forms.NumberInput(attrs={
            "class": "form-control",
            "style": "width:100px"
        })
    )

    class Meta:
        model = PanierItem
        fields = ["quantite"]


class ModifierQuantiteForm(forms.ModelForm):

    quantite = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(attrs={
            "class": "form-control",
            "style": "width:80px"
        })
    )

    class Meta:
        model = PanierItem
        fields = ["quantite"]


class CommandeForm(forms.ModelForm):
    class Meta:
        model = Commande
        fields = ['nom_complet', 'adresse', 'telephone', 'notes']
        widgets = {
            'nom_complet': forms.TextInput(attrs={'class': 'form-control'}),
            'adresse': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'telephone': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    class Meta:
        model = Commande
        fields = [
            "nom_complet",
            "adresse",
            "telephone",
            "notes"
        ]





class ContactForm(forms.ModelForm):
    
    class Meta:
        model = Contact
        fields = ['nom', 'email', 'telephone', 'sujet', 'message']
        widgets = {
            'nom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Jean Dupont'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'jean@exemple.com'
            }),
            'telephone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+509 1234 5678 (optionnel)'
            }),
            'sujet': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Sujet de votre message'
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Votre message...'
            }),
        }
        labels = {
            'nom': 'Nom complet',
            'email': 'Adresse email',
            'telephone': 'Téléphone',
            'sujet': 'Sujet',
            'message': 'Message',
        }