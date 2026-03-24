import models
    
# --- PROGRAMME PRINCIPAL ---

inventaire = models.charger()

while True:
    print("\n--- MENU GESTION DE STOCK ---")
    print("1. Ajouter un produit")
    print("2. Afficher le stock")
    print("3. Quitter")
    print("4.Rechercher un produit")
    print("5.Supprimer un produit") 

    
    choix = input("Votre choix : ")

    if choix == "1":
        nom = input("Nom du produit : ")
        
        # Sécurisation du PRIX
        while True:
            try:
                prix = float(input("Prix du produit : "))
                break # Si la conversion réussit, on sort de la petite boucle
            except ValueError:
                print("❌ Erreur : Le prix doit être un nombre (ex: 12.99)")

        # Sécurisation de la QUANTITÉ
        while True:
            try:
                qte = int(input("Quantité : "))
                break # Si la conversion réussit, on sort
            except ValueError:
                print("❌ Erreur : La quantité doit être un nombre entier (ex: 10)")
        
        nouveau_p = models.Produit(nom, prix, qte)
        inventaire.append(nouveau_p)
        print(f"✅ {nom} ajouté !")

    elif choix == "2":
        print("\n--- ÉTAT DU STOCK ---")
        if not inventaire:
            print("L'inventaire est vide.")
        else:
            for p in inventaire:
                print(f"- {p.nom} : {p.quantite} unités ({p.prix}€)")
                if p.quantite < 3:
                    print("  ⚠️ Stock faible !")

    elif choix == "3":
        models.sauvegarder(inventaire) # On enregistre avant de partir
        print("Au revoir !")
        break
    elif choix == "4":
        nom_recherche = input("Nom du produit à rechercher : ") 
        trouve = False
        for p in inventaire:
            if p.nom.lower() == nom_recherche.lower():
                print(f"✅ {p.nom} : {p.quantite} unités ({p.prix}€)")
                trouve = True
                break
        if not trouve:
            print("❌ Produit non trouvé.")
    elif choix == "5":
        nom_supprimer = input("Nom du produit à supprimer : ")
        trouve = False
        for p in inventaire:
            if p.nom.lower() == nom_supprimer.lower():
                # Demander confirmation avant suppression
                conf = input(f"Confirmer la suppression de '{p.nom}' ? (o/n) : ").strip().lower()
                if conf in ("o", "oui", "y", "yes"):
                    inventaire.remove(p)
                    print(f"✅ {p.nom} supprimé !")
                else:
                    print("❌ Suppression annulée.")
                trouve = True
                break
        if not trouve:
            print("❌ Produit non trouvé.")