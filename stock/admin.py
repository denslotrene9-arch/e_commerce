from django.contrib import admin
from .models import *

admin.site.register(Categorie)
admin.site.register(Produit)
admin.site.register(Panier)
admin.site.register(PanierItem)
admin.site.register(Commande)
admin.site.register(CommandeItem)
admin.site.register(Contact)

