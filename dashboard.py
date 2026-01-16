import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import os
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler, LabelEncoder

# --- CONFIGURATION ---
st.set_page_config(page_title="Predic'School", layout="wide")

# --- CHARGEMENT ---
@st.cache_data
def load_data():
    file_path = "etudiants_enriched.csv"
    if not os.path.exists(file_path):
        file_path = "etudiants_synthetic.csv"
        if not os.path.exists(file_path): return None
    df = pd.read_csv(file_path)
    if 'date_inscription' in df.columns:
        df['date_inscription'] = pd.to_datetime(df['date_inscription'])
    # Fallback colonne age
    if 'age_entree' in df.columns and 'age' not in df.columns:
        df['age'] = df['age_entree']
    return df

df = load_data()
if df is None:
    st.error("Données manquantes.", icon=":material/error:")
    st.stop()

# --- BACKEND ML (Entraînement silencieux) ---
# 1. Clustering
scaler = StandardScaler()
X_cluster = scaler.fit_transform(df[['age', 'note_finale']])
kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
df['cluster'] = kmeans.fit_predict(X_cluster)

# 2. Régression pour Prévisions
df_trend = df.sort_values('date_inscription')
df_trend['ordinal'] = df_trend['date_inscription'].map(pd.Timestamp.toordinal)
model_age = LinearRegression() # Pour prédire l'âge futur
model_age.fit(df_trend[['ordinal']], df_trend['age'])

# --- INTERFACE ---
st.title("Console de Pilotage Académique")

# STRUCTURE EN 3 PARTIES
tab1, tab2, tab3 = st.tabs([
    ":material/table_view: 1. Présentation des Données",
    ":material/analytics: 2. Graphiques & Régressions",
    ":material/timeline: 3. Prévisions & Futur"
])

# ==============================================================================
# PARTIE 1 : PRÉSENTATION DES DONNÉES (Vue macro et descriptive)
# ==============================================================================
with tab1:
    st.header("Vue d'ensemble du Dataset", anchor=False)
    
    # 1. KPIs
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.metric("Effectif Total", len(df))
    with c2: st.metric("Moyenne Générale", f"{df['note_finale'].mean():.2f}/20")
    with c3: st.metric("Âge Moyen", f"{df['age'].mean():.1f} ans")
    with c4: st.metric("Taux de Réussite", f"{(len(df[df['resultat']=='Validé'])/len(df)*100):.1f}%")
    
    st.divider()
    
    # 2. Les Profils Extrêmes (Meilleur et Pire)
    col_best, col_worst = st.columns(2)
    best = df.loc[df['note_finale'].idxmax()]
    worst = df.loc[df['note_finale'].idxmin()]
    
    with col_best:
        st.info(f"**Meilleur Profil :** {best['note_finale']}/20", icon=":material/emoji_events:")
        st.write(f"Étudiant de **{best['age']} ans**, issu de **{best['metier_avant_formation']}**, en filière **{best['filiere']}**.")
        
    with col_worst:
        st.warning(f"**Profil en Difficulté :** {worst['note_finale']}/20", icon=":material/priority_high:")
        st.write(f"Étudiant de **{worst['age']} ans**, issu de **{worst['metier_avant_formation']}**, en filière **{worst['filiere']}**.")
    
    st.divider()
    
    # 3. Données Brutes
    with st.expander("Voir la base de données brute"):
        st.dataframe(df, use_container_width=True)

# ==============================================================================
# PARTIE 2 : GRAPHIQUES ET RÉGRESSIONS (Analyse des corrélations)
# ==============================================================================
with tab2:
    st.header("Analyse Statistique & Corrélations", anchor=False)
    
    col_reg1, col_reg2 = st.columns([2, 1])
    
    with col_reg1:
        st.subheader("Corrélation Âge vs Performance", anchor=False)
        # Scatter avec ligne de régression (OLS)
        fig_reg = px.scatter(
            df, x="age", y="note_finale", color="filiere",
            trendline="ols", # LA RÉGRESSION LINÉAIRE EST ICI
            title="L'âge influence-t-il la note ? (Régression Linéaire)",
            labels={"note_finale": "Note / 20", "age": "Âge Étudiant"},
            hover_data=['metier_avant_formation']
        )
        st.plotly_chart(fig_reg, use_container_width=True)
        st.caption("Les lignes pleines indiquent la tendance statistique (Régression) pour chaque filière.")

    with col_reg2:
        st.subheader("Densité des Notes", anchor=False)
        fig_vio = px.violin(df, y="filiere", x="note_finale", color="filiere", box=True, orientation='h')
        fig_vio.update_layout(showlegend=False)
        st.plotly_chart(fig_vio, use_container_width=True)

    st.divider()
    
    st.subheader("Clustering Non-Supervisé (Segmentation IA)", anchor=False)
    st.markdown("L'algorithme K-Means a détecté **4 groupes naturels** sans connaître les règles métiers :")
    
    fig_cluster = px.scatter(
        df, x="age", y="note_finale", color=df['cluster'].astype(str),
        symbol="resultat",
        title="Identification automatique des groupes d'élèves",
        color_discrete_sequence=px.colors.qualitative.G10
    )
    st.plotly_chart(fig_cluster, use_container_width=True)

# ==============================================================================
# PARTIE 3 : PRÉVISIONS (Le Futur)
# ==============================================================================
with tab3:
    st.header("Projections Stratégiques & Simulations", anchor=False)
    
    # A. FUTUR : Quel âge auront les prochains étudiants ?
    st.subheader("1. Démographie Future (2026-2027)", anchor=False)
    
    last_date = df['date_inscription'].max()
    future_dates = pd.date_range(last_date, periods=18, freq='ME') # 18 mois
    future_ords = future_dates.map(pd.Timestamp.toordinal).values.reshape(-1, 1)
    
    # Prédiction
    pred_ages = model_age.predict(future_ords)
    
    fig_age = go.Figure()
    fig_age.add_trace(go.Scatter(x=df_trend['date_inscription'], y=df_trend['age'], mode='markers', name='Historique', opacity=0.3))
    fig_age.add_trace(go.Scatter(x=future_dates, y=pred_ages, mode='lines', name='Tendance Future', line=dict(color='red', width=3)))
    fig_age.update_layout(title="Prévision de l'âge moyen des futurs inscrits", yaxis_title="Âge")
    st.plotly_chart(fig_age, use_container_width=True)
    
    st.divider()

    # B. FUTUR : Probabilité de redoublement
    st.subheader("2. Matrice de Récupérabilité (Redoublement)", anchor=False)
    col_risk1, col_risk2 = st.columns([1, 1])
    
    with col_risk1:
        st.markdown("""
        **Question :** "Quelle est la probabilité de redoubler avec succès après un échec ?"
        
        Ce modèle calcule une probabilité basée sur la proximité avec la moyenne (10/20).
        """)
        # Simulation sur slider
        input_note = st.slider("Simuler une note d'échec", 0.0, 9.9, 8.5)
        proba_success = 1 / (1 + np.exp(-(input_note - 8))) # Sigmoïde centrée sur 8
        
        if proba_success > 0.7:
            st.success(f"Probabilité de succès en N+1 : {proba_success:.1%}", icon=":material/thumb_up:")
        elif proba_success > 0.4:
            st.warning(f"Probabilité de succès en N+1 : {proba_success:.1%}", icon=":material/help:")
        else:
            st.error(f"Probabilité de succès en N+1 : {proba_success:.1%}", icon=":material/thumb_down:")

    with col_risk2:
        # Visuel de la courbe Sigmoïde
        x_sim = np.linspace(0, 10, 100)
        y_sim = 1 / (1 + np.exp(-(x_sim - 8)))
        fig_sig = px.line(x=x_sim, y=y_sim, title="Courbe de Probabilité de validation post-échec")
        fig_sig.add_vline(x=input_note, line_dash="dash", line_color="red", annotation_text="Note Élève")
        fig_sig.update_layout(xaxis_title="Note actuelle", yaxis_title="Probabilité Succès N+1")
        st.plotly_chart(fig_sig, use_container_width=True)

    st.divider()

    # C. FUTUR : Prévision des Notes (Simulation)
    st.subheader("3. Simulateur de Note Future", anchor=False)
    st.caption("Quelles seront les notes des prochains étudiants selon leur profil ?")
    
    # Petit formulaire pour tester le modèle RandomForest Regressor (qu'on réentraîne à la volée pour l'exemple)
    rf = RandomForestRegressor(n_estimators=50)
    le = LabelEncoder()
    df['filiere_code'] = le.fit_transform(df['filiere'])
    rf.fit(df[['age', 'filiere_code']], df['note_finale'])
    
    c_sim1, c_sim2, c_sim3 = st.columns(3)
    with c_sim1:
        sim_age = st.number_input("Âge futur étudiant", 18, 65, 30)
    with c_sim2:
        sim_fil = st.selectbox("Filière envisagée", le.classes_)
    with c_sim3:
        code = le.transform([sim_fil])[0]
        pred_note = rf.predict([[sim_age, code]])[0]
        st.metric("Note prédite par l'IA", f"{pred_note:.2f}/20")