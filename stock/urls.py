from django.urls import path
from . import views

urlpatterns = [

    # ACCUEIL
    path('', views.accueil, name='accueil'),
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),                    
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),  


    # PRODUITS
    path('produits/', views.produit_list, name='produit_list'),
    path('produits/ajouter/', views.ajouter_produit, name='ajouter_produit'),
    path('produits/modifier/<int:pk>/', views.modifier_produit, name='modifier_produit'),
    path('produits/<int:pk>/', views.detail_produit, name='detail_produit'),
    path('produits/delete/<int:pk>/', views.delete_produit, name='delete_produit'),

    # CATEGORIES
    path('categories/', views.categorie_list, name='categorie_list'),
    path('categories/ajouter/', views.ajouter_categorie, name='ajouter_categorie'),
    path('categories/modifier/<int:id>/', views.modifier_categorie, name='modifier_categorie'),
    path('categories/supprimer/<int:id>/', views.supprimer_categorie, name='supprimer_categorie'),
    
    path("panier/", views.voir_panier, name="voir_panier"),
    path("panier/ajouter/<int:produit_id>/", views.ajouter_panier, name="ajouter_panier"),
    path("panier/modifier/<int:item_id>/", views.modifier_panier, name="modifier_panier"),
    path("panier/supprimer/<int:item_id>/", views.supprimer_panier_item, name="supprimer_panier_item"),


    # COMMANDES UTILISATEUR
    path("commande/passer/", views.passer_commande, name="passer_commande"),
    path("mes-commandes/", views.mes_commandes, name="mes_commandes"),
    path("commande/<int:commande_id>/", views.detail_commande, name="detail_commande"),


    # ADMIN COMMANDES
    path("admin/commandes/", views.liste_commandes, name="liste_commandes"),
    path("admin/commande/confirmer/<int:commande_id>/", views.confirmer_commande, name="confirmer_commande"),
    path('commandes/admin/', views.admin_commandes, name='admin_commandes'),
    # AUTH
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
] 


