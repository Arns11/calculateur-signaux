# Calculateur de quantités (abonnés aux signaux)

Page Streamlit publique. L'email de signal ouvre le calculateur avec les lignes du jour dans le lien :

    https://<adresse>.streamlit.app/?s=MR%20TSMOM&d=2026-12-09&lev=2&l=S%26P%20500%20(D5BM)~120.8~134.54|Nasdaq%20100%20(XNAS)~88.8~56.98

- s : stratégie ; d : date du signal ; lev : levier du signal ; l : lignes « nom~part %~cours € » séparées par « | ».
- Courbe : courbes/<STRATEGIE>.json (ex. MR_TSMOM.json). Sans fichier, la courbe n'est pas affichée.
- Aucune donnée enregistrée, aucun ordre passé, aucun secret dans ce dépôt.
