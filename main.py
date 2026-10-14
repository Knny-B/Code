import models

inventaire = models.charger()


def saisir_nombre(message, type_):
    """Redemande jusqu'à obtenir un nombre valide."""
    while True:
        try:
            return type_(input(message))
        except ValueError:
            print("❌ Valeur invalide, réessayez.")


while True:
    print("\n--- MENU GESTION DE STOCK ---")
    print("1. Ajouter un produit")
    print("2. Afficher le stock")
    print("3. Quitter")
    print("4. Rechercher un produit")
    print("5. Supprimer un produit")

    choix = input("Votre choix : ").strip()

    if choix == "1":
        nom = input("Nom du produit : ")
        prix = saisir_nombre("Prix du produit : ", float)
        qte = saisir_nombre("Quantité : ", int)
        try:
            p = models.ajouter_produit(inventaire, nom, prix, qte)
            models.sauvegarder(inventaire)   # sauvegarde immédiate
            print(f"✅ {p.nom} : {p.quantite} unités en stock.")
        except ValueError as erreur:
            print(f"❌ {erreur}")

    elif choix == "2":
        print("\n--- ÉTAT DU STOCK ---")
        if not inventaire:
            print("L'inventaire est vide.")
        for p in inventaire:
            print(f"- {p.nom} : {p.quantite} unités ({p.prix} €)")
            if p.stock_faible():
                print("  ⚠️ Stock faible !")

    elif choix == "3":
        models.sauvegarder(inventaire)
        print("Au revoir !")
        break

    elif choix == "4":
        p = models.trouver(inventaire, input("Nom du produit à rechercher : "))
        if p:
            print(f"✅ {p.nom} : {p.quantite} unités ({p.prix} €)")
        else:
            print("❌ Produit non trouvé.")

    elif choix == "5":
        nom = input("Nom du produit à supprimer : ")
        p = models.trouver(inventaire, nom)
        if p is None:
            print("❌ Produit non trouvé.")
        elif input(f"Confirmer la suppression de '{p.nom}' ? (o/n) : ").strip().lower() in ("o", "oui"):
            models.supprimer_produit(inventaire, nom)
            models.sauvegarder(inventaire)   # sauvegarde immédiate
            print(f"✅ {p.nom} supprimé !")
        else:
            print("❌ Suppression annulée.")

    else:
        print("❌ Choix inconnu.")
