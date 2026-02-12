import time
import streamlit as st
import pandas as pd
from pymongo import MongoClient
import plotly.express as px
import plotly.graph_objects as go

# =====================================================
# CONFIGURATION
# =====================================================
MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "multi_market"
REFRESH_INTERVAL = 20  # secondes

VUES = {
    "ca_moyen": "vue_ca_moyen_par_canal",
    "ca_mois": "vue_ca_par_canal_mois",
    "annulation": "vue_taux_annulation",
    "top_quantite": "vue_top10_produits",
    "top_ca": "vue_top_produits_ca",
    "par_ville": "vue_ca_par_ville",
    "clients": "vue_clients_actifs",
    "heure": "vue_commandes_par_heure",
    "plage": "vue_commandes_par_plage_horaire",
    "panier": "vue_panier_moyen_par_canal_mois",
    "top_categories": "vue_top_categories_ca",       # nouvelle vue
    "commandes_canal": "vue_commandes_par_canal"     # nouvelle vue
}


# =====================================================
# CONNEXION MONGODB
# =====================================================
@st.cache_resource
def get_db():
    return MongoClient(MONGO_URI)[DB_NAME]

db = get_db()

def charger_vue(vue):
    try:
        return pd.DataFrame(list(db[vue].find({}, {"_id": 0})))
    except:
        return pd.DataFrame()

# =====================================================
# INTERFACE
# =====================================================
st.set_page_config(
    page_title="Dashboard Multi-Market",
    layout="wide",
    page_icon="📊"
)

st.title("📊 Dashboard Multi-Market – Analyse Temps Réel")
st.caption("🟢 Données mises à jour automatiquement depuis MongoDB")

# =====================================================
# CHARGEMENT DES DONNÉES
# =====================================================
df_ca_moyen = charger_vue(VUES["ca_moyen"])
df_ca_mois = charger_vue(VUES["ca_mois"])
df_annulation = charger_vue(VUES["annulation"])
df_top_qte = charger_vue(VUES["top_quantite"])
df_top_ca = charger_vue(VUES["top_ca"])
df_ville = charger_vue(VUES["par_ville"])
df_clients = charger_vue(VUES["clients"])
df_heure = charger_vue(VUES["heure"])
df_plage = charger_vue(VUES["plage"])
df_panier = charger_vue(VUES["panier"])
df_top_categories = charger_vue(VUES["top_categories"])
df_commandes_canal = charger_vue(VUES["commandes_canal"])

# =====================================================
# KPI
# =====================================================
st.subheader("📌 Indicateurs clés")

c1, c2, c3, c4 = st.columns(4)

if not df_ca_moyen.empty:
    c1.metric("💰 CA Total (€)", f"{df_ca_moyen['chiffre_affaires_total'].sum():,.0f}")
    c2.metric("🧾 Commandes", int(df_ca_moyen['nombre_commandes'].sum()))
    c3.metric("📊 CA Moyen (€)", f"{df_ca_moyen['chiffre_affaires_moyen'].mean():,.0f}")

if not df_top_qte.empty:
    c4.metric("🏆 Produit Top", df_top_qte.iloc[0]["produit"])

st.divider()

# =====================================================
# CA PAR CANAL
# =====================================================
st.subheader("💰 Analyse du chiffre d'affaires par canal")

a1, a2 = st.columns(2)

a1.plotly_chart(
    px.bar(
        df_ca_moyen,
        x="canal",
        y="chiffre_affaires_moyen",
        color="canal",
        title="CA moyen par canal"
    ),
    use_container_width=True
)

a2.plotly_chart(
    px.pie(
        df_ca_moyen,
        names="canal",
        values="chiffre_affaires_total",
        title="Répartition du CA total"
    ),
    use_container_width=True
)

# =====================================================
# ÉVOLUTION TEMPORELLE
# =====================================================
st.subheader("📊 CA mensuel par canal (barres groupées)")

st.plotly_chart(
    px.bar(
        df_ca_mois,
        x="mois",
        y="chiffre_affaires",
        color="canal",
        barmode="group",  # barres côte à côte
        text="chiffre_affaires",  # affiche les valeurs sur les barres
        title="Chiffre d'affaires mensuel par canal"
    ),
    use_container_width=True
)


st.subheader("🏷️ Top catégories produits (CA)")

f1, f2 = st.columns(2)

# Bar chart horizontal
f1.plotly_chart(
    px.bar(
        df_top_categories,
        x="chiffre_affaires",
        y="categorie",
        orientation="h",
        color="chiffre_affaires",
        title="Top 10 catégories par chiffre d'affaires",
        text="quantite"  # affiche la quantité vendue
    ),
    use_container_width=True
)

# Pie chart pour la répartition du CA par catégorie
f2.plotly_chart(
    px.pie(
        df_top_categories,
        names="categorie",
        values="chiffre_affaires",
        title="Répartition du chiffre d'affaires par catégorie"
    ),
    use_container_width=True
)
st.subheader("📊 Commandes et chiffre d'affaires par canal")

g1, g2 = st.columns(2)

# Bar chart du nombre de commandes
g1.plotly_chart(
    px.bar(
        df_commandes_canal,
        x="canal",
        y="total_commandes",
        color="canal",
        title="Nombre de commandes par canal"
    ),
    use_container_width=True
)



# =====================================================
# ANNULATIONS
# =====================================================
st.subheader("❌ Analyse des annulations")

b1, b2 = st.columns(2)

b1.plotly_chart(
    px.bar(
        df_annulation,
        x="canal",
        y="taux_annulation",
        color="canal",
        title="Taux d'annulation (%)"
    ),
    use_container_width=True
)

if not df_annulation.empty:
    taux_global = df_annulation["taux_annulation"].mean()
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=taux_global,
        title={"text": "Taux global d'annulation"},
        gauge={"axis": {"range": [0, 100]}}
    ))
    b2.plotly_chart(fig, use_container_width=True)

# =====================================================
# TOP PRODUITS
# =====================================================
st.subheader("🏆 Produits performants")

c5, c6 = st.columns(2)

c5.plotly_chart(
    px.bar(
        df_top_qte,
        x="quantite_totale",
        y="produit",
        orientation="h",
        title="Top 10 produits (quantité)"
    ),
    use_container_width=True
)

c6.plotly_chart(
    px.bar(
        df_top_ca,
        x="chiffre_affaires_total",
        y="produit",
        orientation="h",
        title="Top 10 produits (chiffre d'affaires)"
    ),
    use_container_width=True
)

# =====================================================
# TEMPS & COMPORTEMENT
# =====================================================
st.subheader("⏰ Analyse temporelle des commandes")

d1, d2 = st.columns(2)

d1.plotly_chart(
    px.bar(
        df_heure,
        x="heure",
        y="total_commandes",
        title="Commandes par heure"
    ),
    use_container_width=True
)

d2.plotly_chart(
    px.bar(
        df_plage,
        x="plage_horaire",
        y="total_commandes",
        color="canal",
        title="Commandes par plage horaire et canal"
    ),
    use_container_width=True
)

# =====================================================
# CLIENTS & VILLES
# =====================================================
st.subheader("👥 Clients et zones géographiques")

e1, e2 = st.columns(2)

e1.plotly_chart(
    px.bar(
        df_clients,
        x="montant_total",
        y="client_id",
        orientation="h",
        title="Top 10 clients"
    ),
    use_container_width=True
)

e2.plotly_chart(
    px.bar(
        df_ville,
        x="chiffre_affaires",
        y="ville",
        orientation="h",
        title="CA par ville (web & mobile)"
    ),
    use_container_width=True
)
top_villes = df_ville.sort_values(by="chiffre_affaires", ascending=False).head(20)

px.bar(
    top_villes,
    x="chiffre_affaires",
    y="ville",
    orientation="h",
    color="chiffre_affaires",
    title="Top 20 villes par chiffre d'affaires",
)

# =====================================================
# PANIER MOYEN
# =====================================================
st.subheader("🛒 Panier moyen")

st.plotly_chart(
    px.line(
        df_panier,
        x="mois",
        y="panier_moyen",
        color="canal",
        markers=True,
        title="Panier moyen par canal et par mois"
    ),
    use_container_width=True
)# =====================================================
# RAFRAÎCHISSEMENT
# =====================================================
time.sleep(REFRESH_INTERVAL)
st.rerun()