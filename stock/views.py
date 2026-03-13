from django.shortcuts import render, redirect, get_object_or_404
from .models import *
from .forms import *
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Sum, F, Q
from django.contrib.admin.views.decorators import staff_member_required
from django.db import transaction
from django.core.paginator import Paginator
from django.db.models import Count
from datetime import datetime


# ==================== PAGE ACCUEIL ====================
def accueil(request):
    # Tout pwodwi yo
    produits_recents = Produit.objects.all().order_by('-date_ajout', '-id')[:6]
    
    categories_populaires = Categorie.objects.all().order_by('nom')[:5]
        
    
    # Statistiques
    total_produits = Produit.objects.count()
    total_categories = Categorie.objects.count()
    total_users = User.objects.count()
    
    # Valeur totale du stock
    valeur_totale = 0
    for p in Produit.objects.all():
        valeur_totale += p.prix * p.stock
    
    context = {
        'produits_recents': produits_recents,
        'total_produits': total_produits,
        'total_categories': total_categories,
        'total_users': total_users,
        'valeur_totale': valeur_totale,
    }
    return render(request, 'accueil.html', context)


# ==================== DASHBOARD USER (sa ou deja genyen) ====================
@login_required(login_url='login')
def dashboard(request):
    produits = Produit.objects.count()
    categories = Categorie.objects.count()
    
    # Dènye pwodwi yo
    produits_recents = Produit.objects.all().order_by('-date_ajout')[:5]
    
    context = {
        'produits': produits,
        'categories': categories,
        'produits_recents': produits_recents
    }
    return render(request, 'dashboard.html', context)


# ==================== DASHBOARD ADMIN (nouvo) ====================
@staff_member_required(login_url='login')
def admin_dashboard(request):
    # Statistiques jeneral
    total_produits = Produit.objects.count()
    total_categories = Categorie.objects.count()
    total_users = User.objects.count()
    total_stock = Produit.objects.aggregate(total=Sum('stock'))['total'] or 0
    
    # Valeur totale stock
    valeur_totale = 0
    for produit in Produit.objects.all():
        valeur_totale += produit.prix * produit.stock
    
    # Dènye pwodwi
    produits_recents = Produit.objects.all().order_by('-date_ajout')[:5]
    
    # Dènye itilizatè
    users_recents = User.objects.all().order_by('-date_joined')[:5]
    
    # Statistiques pa kategori
    stats_categories = []
    for categorie in Categorie.objects.all():
        nb_produits = Produit.objects.filter(categorie=categorie).count()
        stats_categories.append({
            'nom': categorie.nom,
            'nb_produits': nb_produits
        })
    
    # Produits an rupture
    produits_rupture = Produit.objects.filter(stock=0).count()
    
    # Produits stock faible
    produits_faible = Produit.objects.filter(stock__lt=5, stock__gt=0).count()
    
    context = {
        'total_produits': total_produits,
        'total_categories': total_categories,
        'total_users': total_users,
        'total_stock': total_stock,
        'valeur_totale': valeur_totale,
        'produits_recents': produits_recents,
        'users_recents': users_recents,
        'stats_categories': stats_categories,
        'produits_rupture': produits_rupture,
        'produits_faible': produits_faible,
    }
    return render(request, 'dashboard.html', context)


# ==================== GESTION PRODUITS ====================
@login_required(login_url='login')
def produit_list(request):
    query = request.GET.get('q')
    produits = Produit.objects.all()

    if query:
        produits = produits.filter(nom__icontains=query)

    return render(request, 'produits/produit_list.html', {'produits': produits})

@login_required(login_url='login')
def ajouter_produit(request):
    if not request.user.is_staff:
        messages.error(request, "Accès refusé.")
        return redirect('produit_list')

    if request.method == "POST":
        form = ProduitForm(request.POST or None, request.FILES or None)
        if form.is_valid():
            form.save()
            messages.success(request, "Produit ajouté avec succès.")
            return redirect('produit_list')
    else:
        form = ProduitForm()

    return render(request, 'produits/produit_form.html', {'form': form})


@login_required(login_url='login')
def modifier_produit(request, pk=None):
    if not request.user.is_staff:
        messages.error(request, "Accès refusé.")
        return redirect('produit_list')
        
    produit = get_object_or_404(Produit, pk=pk)

    if request.method == "POST":
        form = ProduitForm(request.POST, request.FILES, instance=produit)
        if form.is_valid():
            form.save()
            messages.success(request, "Produit modifié avec succès.")
            return redirect('produit_list')
    else:
        form = ProduitForm(instance=produit)

    return render(request, 'produits/produit_form.html', {'form': form})


@login_required(login_url='login')
def delete_produit(request, pk):
    if not request.user.is_staff:
        messages.error(request, "Accès refusé.")
        return redirect('produit_list')
        
    produit = get_object_or_404(Produit, pk=pk)

    if request.method == "POST":
        produit.delete()
        messages.success(request, "Produit supprimé avec succès.")
        return redirect('produit_list')

    return render(request, 'produits/confirm_delete.html', {'object': produit})

@login_required(login_url='login')
def detail_produit(request, pk):
    produit = get_object_or_404(Produit, pk=pk)
    
    produits_similaires = Produit.objects.filter(
        categorie=produit.categorie
    ).exclude(pk=pk)[:4]
    
    context = {
        'produit': produit,
        'produits_similaires': produits_similaires
    }
    return render(request, 'produits/detail_produit.html', context)


# ==================== GESTION CATEGORIES ====================
@login_required(login_url='login')

@login_required(login_url='login')
def categorie_list(request):
    # Rechèch
    query = request.GET.get('q')
    categories = Categorie.objects.annotate(
        nb_produits=Count('produits')
    ).order_by('nom')
    
    if query:
        categories = categories.filter(nom__icontains=query)
    
    # Statistiques
    total_produits = Produit.objects.count()
    nouvelles_categories = Categorie.objects.filter(
        date_creation__month=datetime.now().month
    ).count()
    
    # Pagination
    paginator = Paginator(categories, 10)  # 10 kategori pa paj
    page_number = request.GET.get('page')
    categories_page = paginator.get_page(page_number)
    
    context = {
        'categories': categories_page,
        'total_produits': total_produits,
        'nouvelles_categories': nouvelles_categories,
    }
    return render(request, 'categories/categorie_list.html', context)

@login_required(login_url='login')
def ajouter_categorie(request):
    if not request.user.is_staff:
        messages.error(request, "Accès refusé.")
        return redirect('categorie_list')
        
    if request.method == "POST":
        form = CategorieForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Catégorie ajoutée avec succès.")
            return redirect('categorie_list')
    else:
        form = CategorieForm()

    return render(request, 'categories/categorie_form.html', {'form': form})
@login_required
def modifier_categorie(request, id):
    categorie = get_object_or_404(Categorie, id=id)
    form = CategorieForm(request.POST or None, instance=categorie)
    if form.is_valid():
        form.save()
        messages.success(request, "Catégorie modifiée avec succès")
        return redirect('categorie_list')
    return render(request, 'categories/categorie_form.html', {'form': form, 'title': 'Modifier catégorie'})

@login_required
def supprimer_categorie(request, id):
    categorie = get_object_or_404(Categorie, id=id)
    categorie.delete()
    messages.success(request, "Catégorie supprimée avec succès")
    return redirect('categorie_list')

# ==================== AUTHENTIFICATION ====================
def register(request):
    if request.user.is_authenticated:
        return redirect('accueil')

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Compte créé avec succès.")
            return redirect('accueil')
    else:
        form = RegisterForm()

    return render(request, 'authentification/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('accueil')

    form = AuthenticationForm(request, data=request.POST or None)

    if form.is_valid():
        login(request, form.get_user())
        messages.success(request, "Connexion réussie.")
        return redirect('accueil')

    return render(request, 'authentification/login.html', {'form': form})


def logout_view(request):
    if request.method == "POST":
        logout(request)
        messages.success(request, "Déconnexion réussie.")
        return redirect('login')

    return redirect('accueil')



def get_panier(request):

    if request.user.is_authenticated:
        panier, created = Panier.objects.get_or_create(
            utilisateur=request.user,
            actif=True
        )
    else:
        session_id = request.session.session_key

        if not session_id:
            request.session.create()
            session_id = request.session.session_key

        panier, created = Panier.objects.get_or_create(
            session_id=session_id,
            actif=True
        )

    return panier
def voir_panier(request):

    panier = get_panier(request)
    items = panier.items.all()

    context = {
        "panier": panier,
        "items": items,
        "total": panier.total()
    }

    return render(request, "panier/voir_panier.html", context)

@login_required
def ajouter_panier(request, produit_id):
    produit = get_object_or_404(Produit, id=produit_id)
    panier = get_panier(request)

    # rekipere la quantité ke itilizatè a antre nan POST (oswa default 1)
    quantite_ajoutee = int(request.POST.get('quantite', 1))

    # verifye si produit deja nan panier
    item, created = PanierItem.objects.get_or_create(
        panier=panier,
        produit=produit,
        defaults={
            "quantite": 0,
            "prix_unitaire": produit.prix
        }
    )

    # ajoute quantité itilizatè a
    item.quantite += quantite_ajoutee
    item.save()

    messages.success(request, f"{quantite_ajoutee} x {produit.nom} ajouté(s) au panier")

    return redirect("voir_panier")

@login_required
def modifier_panier(request, item_id):

    item = get_object_or_404(PanierItem, id=item_id)

    action = request.GET.get("action")

    if action == "plus":
        item.quantite += 1

    elif action == "moins":
        item.quantite -= 1

        if item.quantite <= 0:
            item.delete()
            return redirect("voir_panier")

    item.save()

    return redirect("voir_panier")

@login_required
def supprimer_panier_item(request, item_id):

    item = get_object_or_404(PanierItem, id=item_id)
    item.delete()

    messages.success(request, "Produit supprimé du panier")

    return redirect("voir_panier")

@login_required
@transaction.atomic
def passer_commande(request):
    panier = get_panier(request)
    items = panier.items.all()

    if not items:
        messages.error(request, "Votre panier est vide.")
        return redirect("voir_panier")

    if request.method == "POST":
        form = CommandeForm(request.POST)
        if form.is_valid():
            commande = form.save(commit=False)
            commande.utilisateur = request.user
            commande.panier = panier
            commande.sous_total = panier.total()
            commande.total = panier.total()
            commande.save()

            # Création des items de commande
            for item in items:
                CommandeItem.objects.create(
                    commande=commande,
                    produit=item.produit,
                    nom_produit=item.produit.nom,
                    quantite=item.quantite,
                    prix_unitaire=item.prix_unitaire
                )

                # diminuer stock
                item.produit.stock -= item.quantite
                item.produit.save()

            panier.actif = False
            panier.save()

            messages.success(request, "Commande passée avec succès !")
            return redirect("mes_commandes")
    else:
        form = CommandeForm()

    return render(request, "commande/commander.html", {
        "form": form,
        "panier": panier,
        "items": items
    })

@login_required
def mes_commandes(request):

    commandes = Commande.objects.filter(
        utilisateur=request.user
    ).order_by("-date_commande")

    return render(request, "commande/mes_commandes.html", {
        "commandes": commandes
    })
    
@login_required
def confirmer_commande(request, commande_id):

    if not request.user.is_staff:
        messages.error(request, "Accès refusé")
        return redirect("dashboard")

    commande = get_object_or_404(Commande, id=commande_id)

    commande.statut = "confirmee"
    commande.save()

    messages.success(request, "Commande confirmée")

    return redirect("liste_commandes")

@login_required
def liste_commandes(request):

    if not request.user.is_staff:
        return redirect("dashboard")

    commandes = Commande.objects.all().order_by("-date_commande")

    return render(request, "commande/admin_commandes.html", {
        "commandes": commandes
    })
    
@login_required
def detail_commande(request, commande_id):
    commande = get_object_or_404(Commande, id=commande_id)
    items = commande.items.all()

    return render(request, "commande/detail_comandes.html", {
        "commande": commande,
        "items": items
    })

from django.contrib.admin.views.decorators import staff_member_required

@staff_member_required
def admin_commandes(request):
    commandes = Commande.objects.all().order_by('-date_commande')

    if request.method == "POST":
        commande_id = request.POST.get('commande_id')
        statut = request.POST.get('statut')
        if commande_id and statut:
            try:
                commande = Commande.objects.get(id=commande_id)
                commande.statut = statut
                commande.save()
            except Commande.DoesNotExist:
                messages.error(request, "Commande introuvable.")
        return redirect('admin_commandes')

    return render(request, 'commande/admin_commandes.html', {'commandes': commandes})