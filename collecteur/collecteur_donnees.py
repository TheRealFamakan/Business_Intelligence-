import json
import time
import shutil
from pathlib import Path
from datetime import datetime
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, DuplicateKeyError

# Configuration
SOURCES_DIR = Path(__file__).parent.parent / "data" / "sources"
ARCHIVE_DIR = Path(__file__).parent.parent / "data" / "archive"
ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
# Configuration MongoDB Atlas (au lieu de localhost)
MONGO_URI = "mongodb+srv://famakanone_db_user:oCTpccuiQsexf7mH@cluster0.vol98i6.mongodb.net/"
DB_NAME = "multi_market"  
COLLECTION_NAME = "commandes"

# Statistiques
stats = {
    "total_traite": 0,
    "total_insere": 0,
    "total_erreurs": 0,
    "total_doublons": 0,
    "par_canal": {
        "site_web": 0,
        "application_mobile": 0,
        "boutique_physique": 0
    }
}

def verifier_connexion_mongodb():
    """Verifie la connexion a MongoDB"""
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.server_info()  # Force la connexion
        print("[OK] Connexion a MongoDB reussie")
        return client
    except ConnectionFailure as e:
        print(f"[ERREUR] Impossible de se connecter a MongoDB: {e}")
        print("Assurez-vous que MongoDB est demarre!")
        return None

def configurer_collection(db):
    """Configure la collection avec un index unique sur commande_id"""
    collection = db[COLLECTION_NAME]
    
    # Creer un index unique pour eviter les doublons
    collection.create_index("commande_id", unique=True)
    print(f"[OK] Collection '{COLLECTION_NAME}' configuree avec index unique")
    
    return collection

def valider_commande(data):
    """Valide la structure d'une commande"""
    champs_requis = ["commande_id", "canal", "date_commande", "client", 
                     "lignes_commande", "montant_total", "statut"]
    
    for champ in champs_requis:
        if champ not in data:
            return False, f"Champ manquant: {champ}"
    
    return True, "OK"

def traiter_fichier(filepath, collection):
    """Traite un fichier JSON et l'insere dans MongoDB"""
    try:
        # Lire le fichier JSON
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Valider la structure
        valide, message = valider_commande(data)
        if not valide:
            print(f"[ERREUR] Validation echouee pour {filepath.name}: {message}")
            stats["total_erreurs"] += 1
            return False
        
        # Ajouter metadata de traitement
        data["date_integration"] = datetime.now().isoformat()
        data["fichier_source"] = filepath.name
        
        # Inserer dans MongoDB
        collection.insert_one(data)
        
        # Mettre a jour les statistiques
        stats["total_insere"] += 1
        canal = data["canal"]
        if canal in stats["par_canal"]:
            stats["par_canal"][canal] += 1
        
        print(f"[OK] Insere: {data['commande_id']} | Canal: {canal} | Montant: {data['montant_total']} EUR")
        return True
        
    except DuplicateKeyError:
        # Commande deja inseree (doublon)
        stats["total_doublons"] += 1
        print(f"[INFO] Doublon ignore: {filepath.name}")
        return True  # On considere comme traite
        
    except json.JSONDecodeError as e:
        print(f"[ERREUR] Fichier JSON invalide {filepath.name}: {e}")
        stats["total_erreurs"] += 1
        return False
        
    except Exception as e:
        print(f"[ERREUR] Erreur lors du traitement de {filepath.name}: {e}")
        stats["total_erreurs"] += 1
        return False

def archiver_fichier(filepath):
    """Deplace le fichier vers le repertoire d'archive"""
    try:
        # Creer un sous-dossier par date
        date_str = datetime.now().strftime("%Y-%m-%d")
        archive_subdir = ARCHIVE_DIR / date_str
        archive_subdir.mkdir(parents=True, exist_ok=True)
        
        # Deplacer le fichier
        destination = archive_subdir / filepath.name
        shutil.move(str(filepath), str(destination))
        
    except Exception as e:
        print(f"[ERREUR] Impossible d'archiver {filepath.name}: {e}")

def scanner_repertoires(collection):
    """Scanne tous les repertoires sources et traite les fichiers JSON"""
    canaux = ["site_web", "application_mobile", "boutique_physique"]
    
    for canal in canaux:
        canal_dir = SOURCES_DIR / canal
        
        if not canal_dir.exists():
            continue
        
        # Lister tous les fichiers JSON
        fichiers_json = list(canal_dir.glob("*.json"))
        
        for filepath in fichiers_json:
            stats["total_traite"] += 1
            
            # Traiter le fichier
            succes = traiter_fichier(filepath, collection)
            
            # Archiver si traite avec succes
            if succes:
                archiver_fichier(filepath)

def afficher_statistiques():
    """Affiche les statistiques du collecteur"""
    print("\n" + "=" * 80)
    print("STATISTIQUES DU COLLECTEUR")
    print("=" * 80)
    print(f"Fichiers traites     : {stats['total_traite']}")
    print(f"Commandes inserees   : {stats['total_insere']}")
    print(f"Doublons ignores     : {stats['total_doublons']}")
    print(f"Erreurs              : {stats['total_erreurs']}")
    print("\nPar canal:")
    for canal, count in stats["par_canal"].items():
        print(f"  - {canal:20s}: {count}")
    print("=" * 80 + "\n")

def main():
    """Fonction principale du collecteur"""
    print("=" * 80)
    print("COLLECTEUR DE DONNEES - Demarre")
    print("=" * 80)
    print(f"Repertoires sources  : {SOURCES_DIR}")
    print(f"Repertoire archive   : {ARCHIVE_DIR}")
    print(f"Base de donnees      : {DB_NAME}")
    print(f"Collection           : {COLLECTION_NAME}")
    print("Intervalle de scan   : 10 secondes")
    print("Arret                : Ctrl+C")
    print("=" * 80 + "\n")
    
    # Connexion a MongoDB
    client = verifier_connexion_mongodb()
    if not client:
        print("[ERREUR] Arret du collecteur - MongoDB non disponible")
        return
    
    # Configuration de la base de donnees
    db = client[DB_NAME]
    collection = configurer_collection(db)
    
    print("[OK] Collecteur pret - Surveillance des repertoires en cours...\n")
    
    iteration = 0
    
    try:
        while True:
            iteration += 1
            print(f"[SCAN #{iteration}] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Scanner et traiter les fichiers
            scanner_repertoires(collection)
            
            # Afficher les stats toutes les 6 iterations (1 minute)
            if iteration % 6 == 0:
                afficher_statistiques()
            
            # Attendre 10 secondes
            time.sleep(10)
            
    except KeyboardInterrupt:
        print("\n" + "=" * 80)
        print("ARRET DU COLLECTEUR")
        afficher_statistiques()
        client.close()
        print("Connexion MongoDB fermee")
        print("=" * 80)

if __name__ == "__main__":
    main()