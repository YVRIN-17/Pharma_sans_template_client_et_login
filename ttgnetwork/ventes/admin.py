from django.contrib import admin

# Register your models here.
from .models import Client, Vente, LigneVente

class LigneVenteInline(admin.TabularInline):
    model = LigneVente
    extra = 1

@admin.register(Vente)
class VenteAdmin(admin.ModelAdmin):
    list_display = ('id', 'client', 'date_vente', 'total')
    inlines = [LigneVenteInline]

admin.site.register(Client)