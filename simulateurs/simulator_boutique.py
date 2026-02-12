import json
import random
import time
from datetime import datetime
from pathlib import Path
from faker import Faker

# Configuration
fake = Faker('fr_FR')
OUTPUT_DIR = Path(__file__).parent.parent / "data" / "sources" / "boutique_physique"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Liste de produits (identique aux autres canaux)
PRODUITS = [
    {"id": "P001", "nom": "Smartphone Samsung Galaxy S23", "prix": 899.99, "categorie": "Electronique"},
    {"id": "P002", "nom": "Ordinateur Portable Dell XPS 15", "prix": 1499.99, "categorie": "Informatique"},
    {"id": "P003", "nom": "Ecouteurs Sony WH-1000XM5", "prix": 349.99, "categorie": "Audio"},
    {"id": "P004", "nom": "Montre Connectee Apple Watch Series 9", "prix": 449.99, "categorie": "Wearables"},
    {"id": "P005", "nom": "Tablette iPad Air", "prix": 699.99, "categorie": "Electronique"},
    {"id": "P006", "nom": "Console PlayStation 5", "prix": 549.99, "categorie": "Gaming"},
    {"id": "P007", "nom": "Appareil Photo Canon EOS R6", "prix": 2499.99, "categorie": "Photo"},
    {"id": "P008", "nom": "Aspirateur Robot Roborock S8", "prix": 599.99, "categorie": "Electromenager"},
    {"id": "P009", "nom": "Televiseur LG OLED 55 pouces", "prix": 1799.99, "categorie": "TV"},
    {"id": "P010", "nom": "Clavier Mecanique Logitech MX Keys", "prix": 119.99, "categorie": "Accessoires"},
    {"id": "P011", "nom": "Souris Logitech MX Master 3", "prix": 99.99, "categorie": "Accessoires"},
    {"id": "P012", "nom": "Disque Dur Externe 2TB", "prix": 79.99, "categorie": "Stockage"},
    {"id": "P013", "nom": "Enceinte Bluetooth JBL Flip 6", "prix": 129.99, "categorie": "Audio"},
    {"id": "P014", "nom": "Cable HDMI 2.1 Premium", "prix": 19.99, "categorie": "Accessoires"},
    {"id": "P015", "nom": "Chargeur Sans Fil Anker", "prix": 29.99, "categorie": "Accessoires"}
]

STATUTS = ["confirmee", "confirmee", "confirmee", "confirmee", "confirmee", "annulee"]  # 83% confirmees
MAGASINS = [
    {"id": "MAG-001", "nom": "MultiMarket Paris Champs-Elysees", "ville": "Paris"},
    {"id": "MAG-002", "nom": "MultiMarket Lyon Part-Dieu", "ville": "Lyon"},
    {"id": "MAG-003", "nom": "MultiMarket Marseille Vieux-Port", "ville": "Marseille"},
    {"id": "MAG-004", "nom": "MultiMarket Toulouse Capitole", "ville": "Toulouse"},
    {"id": "MAG-005", "nom": "MultiMarket Nice Promenade", "ville": "Nice"}
]
VENDEURS = ["Alice Dubois", "Marc Lefebvre", "Sophie Martin", "Thomas Bernard", "Emma Petit", "Lucas Moreau"]

def generer_date_aleatoire():
    """Genere une date aleatoire sur tous les mois (1 a 12)"""
    annee = 2025
    mois = random.randint(1, 12)
    jour = random.randint(1, 28)  # Pour eviter les problemes de jours dans le mois
    heure = random.randint(0, 23)
    minute = random.randint(0, 59)
    seconde = random.randint(0, 59)

    return datetime(annee, mois, jour, heure, minute, seconde)


def generer_commande():
    """Genere une commande aleatoire pour la boutique physique"""
    
    # Selectionner 1 a 3 produits
    nb_produits = random.randint(1, 3)
    produits_commande = random.sample(PRODUITS, nb_produits)
    
    # Creer les lignes de commande
    lignes = []
    montant_total = 0
    
    for produit in produits_commande:
        quantite = random.randint(1, 2)
        prix_unitaire = produit["prix"]
        # Possibilite de remise en boutique (10% de chance)
        remise = random.choice([0, 0, 0, 0, 0, 0, 0, 0, 0, 5, 10])
        prix_final = prix_unitaire * (1 - remise / 100)
        montant_ligne = round(quantite * prix_final, 2)
        montant_total += montant_ligne
        
        ligne = {
            "produit_id": produit["id"],
            "produit_nom": produit["nom"],
            "categorie": produit["categorie"],
            "quantite": quantite,
            "prix_unitaire": prix_unitaire,
            "montant": montant_ligne
        }
        
        if remise > 0:
            ligne["remise_pourcent"] = remise
        
        lignes.append(ligne)
    
    # Selectionner un magasin
    magasin = random.choice(MAGASINS)
    
    # Generer les metadonnees (PAS d'adresse de livraison pour boutique)
    commande = {
        "commande_id": f"BOU-{generer_date_aleatoire().strftime('%Y%m%d%H%M%S')}-{random.randint(1000, 9999)}",
        "canal": "boutique_physique",
        "date_commande": datetime.now().isoformat(),
        "client": {
            "client_id": f"CLI-{random.randint(10000, 99999)}",
            "nom": fake.name(),
            "telephone": fake.phone_number()
        },
        "magasin": magasin,
        "vendeur": random.choice(VENDEURS),
        "lignes_commande": lignes,
        "montant_total": round(montant_total, 2),
        "statut": random.choice(STATUTS),
        "mode_paiement": random.choice(["especes", "carte_bancaire", "cheque"]),
        "emballage_cadeau": random.choice([True, False, False, False])
    }
    
    return commande

def sauvegarder_commande(commande):
    """Sauvegarde la commande en JSON"""
    filename = f"{commande['commande_id']}.json"
    filepath = OUTPUT_DIR / filename
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(commande, f, ensure_ascii=False, indent=2)
    
    magasin = commande['magasin']['nom']
    vendeur = commande['vendeur']
    print(f"[OK] Commande generee: {filename} | {magasin} | Vendeur: {vendeur} | Montant: {commande['montant_total']} EUR | Statut: {commande['statut']}")

def main():
    """Fonction principale - Genere des commandes en continu"""
    print("=" * 80)
    print("SIMULATEUR BOUTIQUE PHYSIQUE - Demarre")
    print("=" * 80)
    print(f"Repertoire de sortie: {OUTPUT_DIR}")
    print(f"Intervalle: 2-5 secondes entre chaque commande")
    print("Arret: Ctrl+C")
    print("=" * 80)
    
    compteur = 0
    
    try:
        while compteur < 501:
            commande = generer_commande()
            sauvegarder_commande(commande)
            compteur += 1
            
            if compteur % 10 == 0:
                print(f"\n[INFO] Total genere: {compteur} commandes\n")
            
            # Attendre 1 seconde entre chaque commande
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n" + "=" * 80)
        print(f"ARRET - Simulateur stoppe. Total: {compteur} commandes generees")
        print("=" * 80)

if __name__ == "__main__":
    main()