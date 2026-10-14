import json
import os

# Chemin absolu : le fichier est toujours à côté du code,
# quel que soit le dossier depuis lequel on lance le programme.
CHEMIN_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")

SEUIL_STOCK_FAIBLE = 3   # en dessous de ce seuil, on affiche une alerte
PRIX_MAX = 100_000       # garde-fou contre les fautes de frappe (ex: 10 000 000)


class Produit:
    def __init__(self, nom, prix, quantite):
        nom = str(nom).strip()
        if not nom:
            raise ValueError("Le nom ne peut pas être vide.")
        if not 0 < prix <= PRIX_MAX:
            raise ValueError(f"Le prix doit être compris entre 0 et {PRIX_MAX}.")
        if quantite < 0:
            raise ValueError("La quantité ne peut pas être négative.")
        self.nom = nom
        self.prix = float(prix)
        self.quantite = int(quantite)

    def modifier_stock(self, delta):
        """Ajoute ou retire une quantité. Refuse si le stock devient négatif."""
        if self.quantite + delta >= 0:
            self.quantite += delta
            return True
        return False

    def stock_faible(self):
        return self.quantite < SEUIL_STOCK_FAIBLE


# --- GESTION DE L'INVENTAIRE ---

def trouver(inventaire, nom):
    """Cherche un produit par son nom (sans tenir compte des majuscules)."""
    nom = nom.strip().lower()
    for p in inventaire:
        if p.nom.lower() == nom:
            return p
    return None


def ajouter_produit(inventaire, nom, prix, quantite):
    """Ajoute un produit. S'il existe déjà, on additionne les quantités
    (le prix existant est conservé) au lieu de créer un doublon."""
    existant = trouver(inventaire, nom)
    if existant:
        if quantite < 0:
            raise ValueError("La quantité ne peut pas être négative.")
        existant.quantite += int(quantite)
        return existant
    nouveau = Produit(nom, prix, quantite)  # lève ValueError si invalide
    inventaire.append(nouveau)
    return nouveau


def supprimer_produit(inventaire, nom):
    """Supprime un produit. Renvoie True si trouvé, False sinon."""
    p = trouver(inventaire, nom)
    if p is None:
        return False
    inventaire.remove(p)
    return True


# --- PERSISTANCE ---

def sauvegarder(inventaire):
    """Écrit l'inventaire en JSON. On écrit d'abord dans un fichier temporaire
    puis on le renomme : si le programme plante en cours d'écriture,
    l'ancien fichier reste intact."""
    donnees = [{"nom": p.nom, "prix": p.prix, "quantite": p.quantite} for p in inventaire]
    temporaire = CHEMIN_DATA + ".tmp"
    with open(temporaire, "w", encoding="utf-8") as f:
        json.dump(donnees, f, indent=4, ensure_ascii=False)
    os.replace(temporaire, CHEMIN_DATA)


def charger():
    """Relit le JSON. Les lignes invalides sont ignorées et les doublons
    fusionnés : le fichier est « fiabilisé » à chaque chargement."""
    if not os.path.exists(CHEMIN_DATA):
        return []
    try:
        with open(CHEMIN_DATA, "r", encoding="utf-8") as f:
            donnees = json.load(f)
    except (json.JSONDecodeError, OSError):
        return []

    inventaire = []
    for item in donnees:
        try:
            ajouter_produit(inventaire, item["nom"], item["prix"], item["quantite"])
        except (KeyError, TypeError, ValueError):
            continue  # ligne corrompue : on l'ignore
    return inventaire
