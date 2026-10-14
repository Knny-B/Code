import customtkinter as ctk
import models

ctk.set_appearance_mode("light")   # valeurs valides : "light", "dark", "system"
ctk.set_default_color_theme("blue")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("SmartInventory")
        self.geometry("560x680")

        self.inventaire = models.charger()

        ctk.CTkLabel(self, text="📦 GESTION DE STOCK",
                     font=("Roboto", 24, "bold")).pack(pady=20)

        # --- Saisie ---
        frame = ctk.CTkFrame(self)
        frame.pack(pady=10, padx=20, fill="x")
        self.entry_nom = ctk.CTkEntry(frame, placeholder_text="Nom de l'article")
        self.entry_nom.pack(pady=(10, 5), padx=20, fill="x")
        self.entry_prix = ctk.CTkEntry(frame, placeholder_text="Prix (€)")
        self.entry_prix.pack(pady=5, padx=20, fill="x")
        self.entry_qte = ctk.CTkEntry(frame, placeholder_text="Quantité")
        self.entry_qte.pack(pady=5, padx=20, fill="x")
        ctk.CTkButton(frame, text="Ajouter au stock",
                      command=self.ajouter_article).pack(pady=10)

        # --- Message visible pour l'utilisateur (erreur ou succès) ---
        self.label_message = ctk.CTkLabel(self, text="")
        self.label_message.pack()

        # --- Liste ---
        self.cadre_liste = ctk.CTkScrollableFrame(self, width=500, height=300,
                                                  label_text="Inventaire actuel")
        self.cadre_liste.pack(pady=10, padx=20, fill="both", expand=True)
        self.rafraichir()

    def message(self, texte, erreur=False):
        self.label_message.configure(text=texte,
                                     text_color="red" if erreur else "green")

    def ajouter_article(self):
        try:
            prix = float(self.entry_prix.get().replace(",", "."))
            qte = int(self.entry_qte.get() or 1)
            p = models.ajouter_produit(self.inventaire, self.entry_nom.get(), prix, qte)
        except ValueError as erreur:
            texte = str(erreur)
            # Les erreurs de conversion (float/int) ont un message technique
            if "could not convert" in texte or "invalid literal" in texte:
                texte = "Prix ou quantité invalide (nombres attendus)."
            self.message(texte, erreur=True)
            return

        models.sauvegarder(self.inventaire)
        for champ in (self.entry_nom, self.entry_prix, self.entry_qte):
            champ.delete(0, "end")
        self.message(f"✅ {p.nom} : {p.quantite} en stock.")
        self.rafraichir()

    def rafraichir(self):
        for widget in self.cadre_liste.winfo_children():
            widget.destroy()

        for p in self.inventaire:
            ligne = ctk.CTkFrame(self.cadre_liste, fg_color="transparent")
            ligne.pack(fill="x", pady=6, padx=5)

            alerte = " ⚠️" if p.stock_faible() else ""
            ctk.CTkLabel(ligne, text=f"{p.nom} (Stock: {p.quantite}){alerte}",
                         width=200, anchor="w").pack(side="left")

            entree = ctk.CTkEntry(ligne, placeholder_text="+/-", width=60)
            entree.pack(side="left", padx=5)
            ctk.CTkButton(ligne, text="Valider", width=70,
                          command=lambda prod=p, e=entree: self.valider_mouvement(prod, e)
                          ).pack(side="left")
            ctk.CTkButton(ligne, text="🗑", width=35, fg_color="firebrick",
                          command=lambda prod=p: self.supprimer(prod)
                          ).pack(side="left", padx=5)

    def valider_mouvement(self, produit, champ):
        try:
            delta = int(champ.get())
        except ValueError:
            self.message("Entrez un nombre entier (ex: 10 ou -5).", erreur=True)
            return
        if produit.modifier_stock(delta):
            models.sauvegarder(self.inventaire)
            self.message(f"✅ {produit.nom} : {produit.quantite} en stock.")
            self.rafraichir()
        else:
            self.message("Le stock ne peut pas être négatif.", erreur=True)

    def supprimer(self, produit):
        models.supprimer_produit(self.inventaire, produit.nom)
        models.sauvegarder(self.inventaire)
        self.message(f"🗑 {produit.nom} supprimé.")
        self.rafraichir()


if __name__ == "__main__":
    App().mainloop()
