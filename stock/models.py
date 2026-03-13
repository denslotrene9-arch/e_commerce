from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import random
import string

class Categorie(models.Model):
    nom = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.nom
    
    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"

class Produit(models.Model):
    image = models.ImageField(upload_to='images/', blank=True, null=True)
    nom = models.CharField(max_length=200)
    description = models.TextField()
    prix = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField()
    categorie = models.ForeignKey(Categorie, on_delete=models.CASCADE, related_name='produits')
    date_ajout = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.nom
    
    def stock_faible(self):
        return self.stock < 5
    
    class Meta:
        verbose_name = "Produit"
        verbose_name_plural = "Produits"
        ordering = ['-date_ajout']

class Panier(models.Model):
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    session_id = models.CharField(max_length=255, null=True, blank=True)

    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    actif = models.BooleanField(default=True)

    def __str__(self):
        if self.utilisateur:
            return f"Panier de {self.utilisateur.username}"
        return f"Panier session {self.session_id}"

    def total(self):
        return sum(item.total() for item in self.items.all())

    def nombre_articles(self):
        return sum(item.quantite for item in self.items.all())

    def peut_commander(self):
        for item in self.items.all():
            if item.quantite > item.produit.quantite:
                return False, f"{item.produit.nom} : stock insuffisant"
        return True, "OK"

    class Meta:
        verbose_name = "Panier"
        verbose_name_plural = "Paniers"
class PanierItem(models.Model):

    panier = models.ForeignKey(
        Panier,
        on_delete=models.CASCADE,
        related_name="items"
    )

    produit = models.ForeignKey(
        Produit,
        on_delete=models.CASCADE
    )

    quantite = models.PositiveIntegerField(default=1)

    prix_unitaire = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    date_ajout = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.quantite} x {self.produit.nom}"

    def total(self):
        return self.quantite * self.prix_unitaire

    def save(self, *args, **kwargs):

        if not self.prix_unitaire:
            self.prix_unitaire = self.produit.prix

        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Article du panier"
        verbose_name_plural = "Articles du panier"

class Commande(models.Model):

    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('confirmee', 'Confirmée'),
        ('expediee', 'Expédiée'),
        ('livree', 'Livrée'),
        ('annulee', 'Annulée'),
    ]

    numero_commande = models.CharField(
        max_length=30,
        unique=True,
        blank=True
    )

    utilisateur = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    panier = models.OneToOneField(
        Panier,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    date_commande = models.DateTimeField(auto_now_add=True)

    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default='en_attente'
    )

    nom_complet = models.CharField(max_length=200)
    adresse = models.TextField()
    telephone = models.CharField(max_length=20)

    paye = models.BooleanField(default=False)

    sous_total = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)

    notes = models.TextField(blank=True)

    def __str__(self):
        return f"Commande {self.numero_commande}"

    def generer_numero(self):

        timestamp = timezone.now().strftime("%Y%m%d%H%M%S")
        aleatoire = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))

        return f"CMD-{timestamp}-{aleatoire}"

    def save(self, *args, **kwargs):

        if not self.numero_commande:
            self.numero_commande = self.generer_numero()

        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Commande"
        verbose_name_plural = "Commandes"
        ordering = ["-date_commande"]
        
class CommandeItem(models.Model):

    commande = models.ForeignKey(
        Commande,
        on_delete=models.CASCADE,
        related_name="items"
    )

    produit = models.ForeignKey(
        Produit,
        on_delete=models.SET_NULL,
        null=True
    )

    nom_produit = models.CharField(max_length=200)

    quantite = models.PositiveIntegerField()

    prix_unitaire = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    def __str__(self):
        return f"{self.quantite} x {self.nom_produit}"

    def total(self):
        return self.quantite * self.prix_unitaire

    class Meta:
        verbose_name = "Article de commande"
        verbose_name_plural = "Articles de commande"

class Contact(models.Model):
  
    # Enfòmasyon moun nan
    nom = models.CharField(max_length=200)
    email = models.EmailField()
    telephone = models.CharField(max_length=20, blank=True, null=True)
    
    # Mesaj la
    sujet = models.CharField(max_length=200)
    message = models.TextField()
    
    # Dat
    date_envoi = models.DateTimeField(auto_now_add=True)
   
    
    def __str__(self):
        return f"{self.sujet} - {self.nom}"

    
    class Meta:
        verbose_name = "Message de contact"
        verbose_name_plural = "Messages de contact"
        ordering = ['-date_envoi']  # Dènye mesaj an premye