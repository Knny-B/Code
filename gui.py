import customtkinter as ctk
# On importe ce que tu as déjà créé dans models.py
from models import charger, Produit, sauvegarder

# Paramètres de style
ctk.set_appearance_mode("white")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Fenêtre
        self.title("SmartInventory")
        self.geometry("500x600")

        # Chargement des données via models.py
        self.inventaire = charger()

        # --- TITRE ---
        self.label_titre = ctk.CTkLabel(self, text="📦 GESTION DE STOCK", font=("Roboto", 24, "bold"))
        self.label_titre.pack(pady=30)

        # --- ZONE DE SAISIE ---
        self.frame_saisie = ctk.CTkFrame(self)
        self.frame_saisie.pack(pady=10, padx=20, fill="x")

        self.entry_nom = ctk.CTkEntry(self.frame_saisie, placeholder_text="Nom de l'article")
        self.entry_nom.pack(pady=10, padx=20)

        self.entry_prix = ctk.CTkEntry(self.frame_saisie, placeholder_text="Prix (€)")
        self.entry_prix.pack(pady=10, padx=20)

        self.btn_ajouter = ctk.CTkButton(self.frame_saisie, text="Ajouter au Stock", command=self.ajouter_article)
        self.btn_ajouter.pack(pady=20)

        # --- ZONE DE LISTE ---
        self.cadre_liste = ctk.CTkScrollableFrame(self, width=450, height=250, label_text="Inventaire actuel")
        self.cadre_liste.pack(pady=20, padx=20)

        # Affichage initial
        self.rafraichir()

    def ajouter_article(self):
        nom = self.entry_nom.get()
        prix_str = self.entry_prix.get()

        if nom and prix_str:
            try:
                prix = float(prix_str)
                # On utilise ta classe Produit
                nouveau = Produit(nom, prix, 1)
                self.inventaire.append(nouveau)
                
                # Sauvegarde via ton fichier models.py
                sauvegarder(self.inventaire)
                
                # Nettoyage
                self.entry_nom.delete(0, 'end')
                self.entry_prix.delete(0, 'end')
                self.rafraichir()
            except ValueError:
                print("Erreur de prix")

    # --- ATTENTION : J'ai ré-indenté cette fonction pour qu'elle soit dans la classe ---
    def rafraichir(self):
        # On vide la liste visuelle
        for widget in self.cadre_liste.winfo_children():
            widget.destroy()

        for p in self.inventaire:
            # Création d'une ligne pour le produit
            ligne = ctk.CTkFrame(self.cadre_liste, fg_color="transparent")
            ligne.pack(fill="x", pady=8, padx=5)

            # 1. Infos du produit (Nom : Quantité actuelle)
            info = ctk.CTkLabel(ligne, text=f"📦 {p.nom} (Stock: {p.quantite})", width=180, anchor="w")
            info.pack(side="left")

            # 2. Champ de saisie pour la quantité à ajouter/retirer
            entree_qte = ctk.CTkEntry(ligne, placeholder_text="+/-", width=60)
            entree_qte.pack(side="left", padx=10)

            # 3. Bouton de validation
            btn_valider = ctk.CTkButton(ligne, text="Valider", width=80,
                                       command=lambda prod=p, ent=entree_qte: self.valider_mouvement(prod, ent))
            btn_valider.pack(side="left")

    def valider_mouvement(self, produit, champ_saisie):
        """Récupère la valeur saisie et met à jour le stock"""
        saisie = champ_saisie.get()
        
        try:
            delta = int(saisie) # On convertit ce que l'utilisateur a tapé
            
            if produit.modifier_stock(delta):
                sauvegarder(self.inventaire) # Sauvegarde dans le JSON
                self.rafraichir() # On met à jour l'affichage
            else:
                print("❌ Erreur : Le stock ne peut pas être négatif !")
                
        except ValueError:
            print("❌ Erreur : Veuillez entrer un nombre entier (ex: 10 ou -5)")

if __name__ == "__main__":
    app = App()
    app.mainloop()