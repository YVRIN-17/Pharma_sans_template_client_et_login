from django.contrib import admin
from .models import Produit
# Register your models here.
@admin.register(Produit)
class ProduitAdmin(admin.ModelAdmin):
    list_display = ('nom', 'prix', 'quantite', 'date_expiration', 'stock_faible')
    search_fields = ('nom',)
    list_filter = ('date_expiration',)