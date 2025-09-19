from django.core.management.base import BaseCommand
from gestion.models import Produit
import uuid
from collections import Counter

class Command(BaseCommand):
    help = "Corrige les doublons de secretekey dans les produits"

    def handle(self, *args, **kwargs):
        self.stdout.write("🔍 Recherche des doublons de secretekey...")

        keys = list(Produit.objects.values_list('secretekey', flat=True))
        doublons = [k for k, count in Counter(keys).items() if k and count > 1]

        if not doublons:
            self.stdout.write(self.style.SUCCESS("✅ Aucun doublon trouvé."))
            return

        for key in doublons:
            produits = Produit.objects.filter(secretekey=key)
            for p in produits[1:]:  # on garde le premier, on corrige les autres
                nouveau = uuid.uuid4()
                self.stdout.write(f"🔁 Produit {p.id} → nouveau secretekey : {nouveau}")
                p.secretekey = nouveau
                p.save()

        self.stdout.write(self.style.SUCCESS("✅ Correction terminée. Tous les secretekey sont uniques."))