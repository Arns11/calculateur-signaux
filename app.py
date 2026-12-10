"""Calculateur de quantités pour les abonnés aux signaux.

Le lien de l'email de signal porte les lignes du jour, par exemple :
  ?s=MR%20TSMOM&d=2026-12-09&lev=2&l=S%26P%20500%20(D5BM)~120.8~134.54|Nasdaq%20100%20(XNAS)~88.8~56.98

  s   : nom de la stratégie (sert aussi à trouver la courbe dans courbes/<NOM>.json)
  d   : date du signal (AAAA-MM-JJ)
  lev : levier du signal (1 à 5)
  l   : lignes « nom~part en %~cours en € », séparées par « | »

Sans lien valide, la page affiche un exemple et le signale.
Aucune donnée n'est enregistrée ; aucun ordre n'est passé.
"""
import json
import re
from datetime import date, timedelta
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

ICI = Path(__file__).parent
MAX_LIGNES = 12


def _nombre(texte, mini, maxi):
    try:
        x = float(str(texte).replace(",", "."))
    except ValueError:
        return None
    return x if mini <= x <= maxi else None


def lire_lien(params):
    """Lit et valide le lien. Retourne {} si le lien est absent ou invalide."""
    brut = params.get("l", "")
    if not brut:
        return {}
    lignes = []
    for morceau in brut.split("|")[:MAX_LIGNES]:
        champs = morceau.split("~")
        if len(champs) != 3:
            return {}
        nom = champs[0].strip()[:60]
        part = _nombre(champs[1], 0, 500)
        cours = _nombre(champs[2], 0, 1_000_000)
        if not nom or part is None or cours is None:
            return {}
        lignes.append({"nom": nom, "part": part, "cours": cours})
    levier = _nombre(params.get("lev", "1"), 1, 5)
    if levier is None:
        return {}
    strategie = params.get("s", "").strip()[:60]
    d = params.get("d", "")
    try:
        d = date.fromisoformat(d).isoformat()
    except ValueError:
        d = ""
    return {"strategie": strategie, "date": d, "levier": levier, "lignes": lignes}


def lire_courbe(strategie):
    """Courbe de la stratégie (courbes/<NOM>.json), ou None."""
    if not strategie:
        return None
    cle = re.sub(r"[^A-Z0-9]+", "_", strategie.upper()).strip("_")
    f = ICI / "courbes" / f"{cle}.json"
    if not f.is_file():
        return None
    try:
        c = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    pts = c.get("points") or []
    if not pts and c.get("valeurs"):
        # Format compact : date de début + pas fixe en jours + liste de valeurs.
        try:
            d0 = date.fromisoformat(c["debut"])
            pas = int(c.get("pas_jours", 7))
            pts = [[(d0 + timedelta(days=pas * i)).isoformat(), float(v)]
                   for i, v in enumerate(c["valeurs"])]
        except (KeyError, ValueError, TypeError):
            return None
    if len(pts) < 2:
        return None
    return {"strategie": c.get("strategie", strategie), "levier": c.get("levier", 1),
            "source": c.get("source", ""), "points": pts}


st.set_page_config(page_title="Calculateur de quantités", page_icon="🧮", layout="wide",
                   initial_sidebar_state="collapsed")
st.markdown(
    "<style>#MainMenu,header,footer{visibility:hidden;height:0}"
    ".block-container{padding:0!important;max-width:100%!important}"
    "iframe{border:0}</style>",
    unsafe_allow_html=True,
)

config = lire_lien(st.query_params)
if config:
    courbe = lire_courbe(config["strategie"])
    if courbe:
        config["courbe"] = courbe

page = (ICI / "calculateur.html").read_text(encoding="utf-8")
donnees = json.dumps(config, ensure_ascii=False).replace("</", "<\\/")
page = page.replace("/*__CONFIG__*/{}", donnees, 1)
components.html(page, height=2300, scrolling=True)
