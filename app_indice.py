import os
import streamlit as st
import pandas as pd

POSITION_LABELS = {1: "Gardien", 2: "Défenseur", 3: "Milieu", 4: "Attaquant"}

CSV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mpgdata.csv")

st.set_page_config(page_title="MPG – Classement joueurs", layout="wide")
st.title("MPG – Classement par indice personnalisé")

@st.cache_data
def load_data(path):
    df = pd.read_csv(path)
    if "PLAYER NAME" not in df.columns:
        df["PLAYER NAME"] = df.apply(
            lambda r: r["firstName"] if pd.isna(r.get("lastName")) else
                      r["lastName"]  if pd.isna(r.get("firstName")) else
                      f"{r['firstName']} {r['lastName']}",
            axis=1,
        )
    df["Poste"] = df["position"].map(POSITION_LABELS).fillna(df["position"].astype(str))
    df["totalGoals"] = df["totalGoals"].fillna(0)
    df["totalAssists"] = df["totalAssists"].fillna(0)
    df["totalStartedMatches"] = df["totalStartedMatches"].fillna(0)
    return df

if not os.path.exists(CSV_PATH):
    st.error(f"Fichier introuvable : `{CSV_PATH}`")
    st.code("# Dans le notebook :\nmpgdata.to_csv('mpgdata.csv', index=False)", language="python")
    st.stop()

df = load_data(CSV_PATH)

# ── Curseurs ──────────────────────────────────────────────────────────────────
st.sidebar.header("Coefficients de l'indice")
alpha = st.sidebar.slider("α – Buts",              min_value=0.0, max_value=0.5, value=0.10, step=0.005)
beta  = st.sidebar.slider("β – Passes décisives",  min_value=0.0, max_value=0.5, value=0.05, step=0.005)
gamma = st.sidebar.slider("γ – Matchs titulaire",  min_value=0.0, max_value=0.1, value=0.03, step=0.005)

st.sidebar.markdown("---")
st.sidebar.markdown(
    f"**Formule :**  \n`note + buts×{alpha} + passes×{beta} + titulaire×{gamma}`"
)

df["indice"] = (
    df["averageRating"]
    + df["totalGoals"] * alpha
    + df["totalAssists"] * beta
    + df["totalStartedMatches"] * gamma
)

DISPLAY_COLS = ["PLAYER NAME", "Poste", "quotation", "averageRating",
                "totalGoals", "totalAssists", "totalStartedMatches", "indice"]
RENAME = {
    "PLAYER NAME": "Joueur", "quotation": "Côte",
    "averageRating": "Note moy.", "totalGoals": "Buts",
    "totalAssists": "Passes D.", "totalStartedMatches": "Titulaire", "indice": "Indice",
}

# ── 11 type 3-4-3 ─────────────────────────────────────────────────────────────
st.subheader("11 type – Formation 3-4-3")

SLOTS = [(1, "Gardien", 1), (2, "Défenseurs", 3), (3, "Milieux", 4), (4, "Attaquants", 3)]

xi_rows = []
for pos_id, label, n in SLOTS:
    best = (
        df[df["position"] == pos_id]
        .sort_values("indice", ascending=False)
        .head(n)[DISPLAY_COLS]
        .rename(columns=RENAME)
    )
    xi_rows.append(best)

xi = pd.concat(xi_rows).reset_index(drop=True)
xi.index += 1

st.dataframe(
    xi.style.format({"Note moy.": "{:.2f}", "Indice": "{:.3f}"}),
    use_container_width=True,
    height=430,
)

# ── Top 20 ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.subheader("Top 20 joueurs (toutes positions)")
top20 = (
    df[DISPLAY_COLS].sort_values("indice", ascending=False)
    .head(20).rename(columns=RENAME).reset_index(drop=True)
)
top20.index += 1
st.dataframe(
    top20.style.format({"Note moy.": "{:.2f}", "Indice": "{:.3f}"}),
    use_container_width=True,
    height=680,
)

# ── Top 10 par poste ──────────────────────────────────────────────────────────
st.markdown("---")
st.subheader("Top 10 par poste")

page_cols = st.columns(4)
for col, (pos_id, label, _) in zip(page_cols, SLOTS):
    top10_pos = (
        df[df["position"] == pos_id]
        .sort_values("indice", ascending=False)
        .head(10)[DISPLAY_COLS]
        .rename(columns=RENAME)
        .reset_index(drop=True)
    )
    top10_pos.index += 1
    col.markdown(f"**{label}**")
    col.dataframe(
        top10_pos.style.format({"Note moy.": "{:.2f}", "Indice": "{:.3f}"}),
        use_container_width=True,
        height=388,
    )