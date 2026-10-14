import pytest
import models


@pytest.fixture(autouse=True)
def fichier_temporaire(tmp_path, monkeypatch):
    """Chaque test utilise un data.json temporaire : le vrai n'est jamais touché."""
    monkeypatch.setattr(models, "CHEMIN_DATA", str(tmp_path / "data.json"))


# --- Produit ---

def test_creation_valide():
    p = models.Produit("Clavier", 25.0, 10)
    assert (p.nom, p.prix, p.quantite) == ("Clavier", 25.0, 10)

@pytest.mark.parametrize("nom, prix, qte", [
    ("", 10, 1),          # nom vide
    ("   ", 10, 1),       # nom d'espaces
    ("A", 0, 1),          # prix nul
    ("A", -5, 1),         # prix négatif
    ("A", 10_000_000, 1), # prix aberrant
    ("A", 10, -1),        # quantité négative
])
def test_creation_invalide(nom, prix, qte):
    with pytest.raises(ValueError):
        models.Produit(nom, prix, qte)

def test_modifier_stock_ajout():
    p = models.Produit("A", 1, 5)
    assert p.modifier_stock(3) is True
    assert p.quantite == 8

def test_modifier_stock_refuse_negatif():
    p = models.Produit("A", 1, 5)
    assert p.modifier_stock(-6) is False
    assert p.quantite == 5          # inchangé

def test_modifier_stock_jusqu_a_zero():
    p = models.Produit("A", 1, 5)
    assert p.modifier_stock(-5) is True
    assert p.quantite == 0

def test_stock_faible():
    assert models.Produit("A", 1, 2).stock_faible() is True
    assert models.Produit("A", 1, 3).stock_faible() is False


# --- Inventaire ---

def test_doublon_fusionne_les_quantites():
    inv = []
    models.ajouter_produit(inv, "ps5", 23, 2)
    models.ajouter_produit(inv, "PS5 ", 23, 3)   # casse et espace différents
    assert len(inv) == 1
    assert inv[0].quantite == 5

def test_trouver_insensible_a_la_casse():
    inv = []
    models.ajouter_produit(inv, "Souris", 10, 1)
    assert models.trouver(inv, "souris") is not None
    assert models.trouver(inv, "inconnu") is None

def test_supprimer():
    inv = []
    models.ajouter_produit(inv, "A", 1, 1)
    assert models.supprimer_produit(inv, "a") is True
    assert models.supprimer_produit(inv, "a") is False
    assert inv == []


# --- Persistance ---

def test_sauvegarde_puis_chargement():
    inv = []
    models.ajouter_produit(inv, "Café", 3.5, 12)   # accent testé
    models.sauvegarder(inv)
    recharge = models.charger()
    assert [(p.nom, p.prix, p.quantite) for p in recharge] == [("Café", 3.5, 12)]

def test_charger_sans_fichier():
    assert models.charger() == []

def test_charger_fichier_corrompu():
    with open(models.CHEMIN_DATA, "w") as f:
        f.write("{pas du json")
    assert models.charger() == []

def test_charger_ignore_lignes_invalides_et_fusionne_doublons():
    with open(models.CHEMIN_DATA, "w", encoding="utf-8") as f:
        f.write('[{"nom":"ps5","prix":23,"quantite":2},'
                '{"nom":"ps5","prix":23,"quantite":1},'
                '{"nom":"KIKI","prix":10000000,"quantite":5},'
                '{"nom":"","prix":1,"quantite":1},'
                '{"prix":1}]')
    inv = models.charger()
    assert len(inv) == 1
    assert inv[0].nom == "ps5" and inv[0].quantite == 3
