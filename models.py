import json # On importe l'outil magique
import os   # Pour vérifier si le fichier existe déjà

class Produit:
    def __init__(self, nom, prix, quantite):
        self.nom = nom
        self.prix = prix
        self.quantite = quantite
    def modifier_stock(self, delta):
        """Ajoute ou retire une quantité (delta peut être positif ou négatif)"""
        if self.quantite + delta >= 0:
            self.quantite += delta
            return True
        return False

# --- FONCTIONS DE PERSISTENCE ---

def sauvegarder(inventaire):
    """Transforme la liste d'objets en fichier JSON"""
    # On transforme chaque objet en dictionnaire (comme une struct en JSON)
    liste_dict =[]
    for p in inventaire:
        liste_dict.append({"nom": p.nom, "prix": p.prix, "quantite": p.quantite})
    
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(liste_dict, f, indent=4)
    print("💾 Données sauvegardées !")

def charger():
    """Récupère les données du fichier JSON pour recréer les objets"""
    if not os.path.exists("data.json"):
        return [] # Si le fichier n'existe pas, on renvoie une liste vide
    
    with open("data.json", "r", encoding="utf-8") as f:
        donnees = json.load(f)
        inventaire_charge = []
        for item in donnees:
            # On recrée les objets Produit à partir des infos du fichier
            nouveau_p = Produit(item['nom'], item['prix'], item['quantite'])
            inventaire_charge.append(nouveau_p)
        return inventaire_charge