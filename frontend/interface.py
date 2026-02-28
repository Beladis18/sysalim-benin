# -*- coding: utf-8 -*-
"""
Interface graphique — Système d'Alerte Précoce de Risque de Pénurie
Thème : Marché Tropical Raffiné — Agro-commercial Bénin
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import json
import urllib.request
import urllib.error
from datetime import datetime

# ─────────────────────────────────────────────
# CONFIGURATION
# ─────────────────────────────────────────────

API_BASE = "http://localhost:8002/api/v1"

COULEURS = {
    "bg_principal":   "#F5F0E8",
    "bg_carte":       "#FFFFFF",
    "bg_sidebar":     "#2D5016",
    "bg_sidebar2":    "#3A6B1E",
    "bg_input":       "#EDE8DC",
    "bg_header":      "#1E3A0F",
    "or":             "#C9860A",
    "or_clair":       "#F0A500",
    "or_pale":        "#FDF3DC",
    "vert":           "#2D5016",
    "vert_clair":     "#4A8025",
    "vert_pale":      "#E8F2E0",
    "terre":          "#8B4513",
    "terre_pale":     "#FDF0E8",
    "critique":       "#C0392B",
    "critique_pale":  "#FDECEA",
    "eleve":          "#D35400",
    "eleve_pale":     "#FEF0E7",
    "moyen":          "#C9860A",
    "moyen_pale":     "#FDF3DC",
    "faible":         "#27AE60",
    "faible_pale":    "#E8F8EF",
    "texte_titre":    "#1E3A0F",
    "texte_corps":    "#3D3528",
    "texte_gris":     "#7A7060",
    "texte_blanc":    "#FFFFFF",
    "texte_sidebar":  "#D4E8C2",
    "bordure":        "#D8CFBB",
    "bordure_carte":  "#E8E0D0",
}

POLICES = {
    "titre":       ("Georgia", 18, "bold"),
    "sous_titre":  ("Georgia", 13, "bold"),
    "corps":       ("Segoe UI", 11),
    "corps_bold":  ("Segoe UI", 11, "bold"),
    "petit":       ("Segoe UI", 9),
    "petit_bold":  ("Segoe UI", 9, "bold"),
    "mono":        ("Consolas", 10),
    "score":       ("Georgia", 44, "bold"),
    "badge":       ("Segoe UI", 10, "bold"),
    "grand_titre": ("Georgia", 20, "bold"),
}

PRODUITS = ["maïs", "riz", "mil", "sorgho", "haricot",
            "igname", "manioc", "arachide", "tomate", "oignon"]
ZONES    = ["Cotonou", "Parakou", "Abomey-Calavi", "Djougou",
            "Bohicon", "Kandi", "Porto-Novo", "Natitingou", "Lokossa", "Savè"]


# ─────────────────────────────────────────────
# UTILITAIRES
# ─────────────────────────────────────────────

def fetch_api(endpoint: str) -> dict:
    url = f"{API_BASE}{endpoint}"
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode())


def couleur_risque(score: float) -> tuple:
    if score >= 85:
        return COULEURS["critique"], COULEURS["critique_pale"], "CRITIQUE"
    if score >= 70:
        return COULEURS["eleve"], COULEURS["eleve_pale"], "ÉLEVÉ"
    if score >= 40:
        return COULEURS["moyen"], COULEURS["moyen_pale"], "MOYEN"
    return COULEURS["faible"], COULEURS["faible_pale"], "FAIBLE"


def icone_niveau(niveau: str) -> str:
    return {"Critique": "⚠", "Élevé": "▲", "Moyen": "◆", "Faible": "✔"}.get(niveau, "?")


def icone_stock(niveau: str) -> str:
    return {"Critique": "▼▼", "Faible": "▼", "Normal": "■", "Abondant": "▲"}.get(niveau, "?")


# ─────────────────────────────────────────────
# APPLICATION PRINCIPALE
# ─────────────────────────────────────────────

class AppAlertePenurie(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SYSALIM — Surveillance Alimentaire Bénin")
        self.geometry("1150x780")
        self.minsize(950, 650)
        self.configure(bg=COULEURS["bg_principal"])
        self.resizable(True, True)
        self._configurer_styles()
        self._construire_interface()

    # ── STYLES ───────────────────────────────────────────────────

    def _configurer_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("Agro.TCombobox",
            fieldbackground=COULEURS["bg_input"],
            background=COULEURS["bg_input"],
            foreground=COULEURS["texte_corps"],
            bordercolor=COULEURS["bordure"],
            arrowcolor=COULEURS["vert"],
            relief="flat", padding=6)
        style.map("Agro.TCombobox",
            fieldbackground=[("readonly", COULEURS["bg_input"])],
            foreground=[("readonly", COULEURS["texte_corps"])])

        style.configure("Agro.TNotebook",
            background=COULEURS["bg_principal"],
            borderwidth=0, tabmargins=[0, 0, 0, 0])
        style.configure("Agro.TNotebook.Tab",
            background=COULEURS["bordure_carte"],
            foreground=COULEURS["texte_gris"],
            padding=[18, 9],
            font=POLICES["corps_bold"],
            borderwidth=0)
        style.map("Agro.TNotebook.Tab",
            background=[("selected", COULEURS["vert"])],
            foreground=[("selected", COULEURS["texte_blanc"])],
            expand=[("selected", [0, 0, 0, 0])])

        style.configure("Agro.Vertical.TScrollbar",
            background=COULEURS["bordure"],
            troughcolor=COULEURS["bg_input"],
            bordercolor=COULEURS["bordure"],
            arrowcolor=COULEURS["vert"],
            relief="flat")

    # ── CONSTRUCTION ─────────────────────────────────────────────

    def _construire_interface(self):
        self._header()
        corps = tk.Frame(self, bg=COULEURS["bg_principal"])
        corps.pack(fill="both", expand=True)
        corps.columnconfigure(1, weight=1)
        corps.rowconfigure(0, weight=1)
        self._sidebar(corps)
        self._zone_contenu(corps)

    # ── HEADER ────────────────────────────────────────────────────

    def _header(self):
        header = tk.Frame(self, bg=COULEURS["bg_header"])
        header.pack(fill="x")
        tk.Frame(header, bg=COULEURS["or"], height=3).pack(fill="x")

        contenu = tk.Frame(header, bg=COULEURS["bg_header"], pady=12)
        contenu.pack(fill="x", padx=20)

        gauche = tk.Frame(contenu, bg=COULEURS["bg_header"])
        gauche.pack(side="left")
        tk.Label(gauche, text="🌾", font=("Segoe UI", 22),
                 bg=COULEURS["bg_header"], fg=COULEURS["or_clair"]
                 ).pack(side="left", padx=(0, 10))
        titres = tk.Frame(gauche, bg=COULEURS["bg_header"])
        titres.pack(side="left")
        tk.Label(titres, text="SYSALIM", font=POLICES["grand_titre"],
                 bg=COULEURS["bg_header"], fg=COULEURS["or_clair"]
                 ).pack(anchor="w")
        tk.Label(titres,
                 text="Système Intelligent de Surveillance Alimentaire — Bénin",
                 font=POLICES["petit"],
                 bg=COULEURS["bg_header"], fg=COULEURS["texte_sidebar"]
                 ).pack(anchor="w")

        droite = tk.Frame(contenu, bg=COULEURS["bg_header"])
        droite.pack(side="right")
        self.lbl_api_status = tk.Label(droite, text="○  API non vérifiée",
            font=POLICES["petit_bold"],
            bg=COULEURS["bg_header"], fg=COULEURS["texte_sidebar"])
        self.lbl_api_status.pack(anchor="e")
        self.lbl_heure = tk.Label(droite, text="",
            font=POLICES["petit"],
            bg=COULEURS["bg_header"], fg=COULEURS["texte_sidebar"])
        self.lbl_heure.pack(anchor="e", pady=(4, 0))
        self._maj_heure()

        tk.Frame(header, bg=COULEURS["or"], height=1).pack(fill="x")

    # ── SIDEBAR ───────────────────────────────────────────────────

    def _sidebar(self, parent):
        sidebar = tk.Frame(parent, bg=COULEURS["bg_sidebar"], width=240)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.pack_propagate(False)

        tk.Frame(sidebar, bg=COULEURS["or"], height=2).pack(fill="x")

        section = tk.Frame(sidebar, bg=COULEURS["bg_sidebar"], pady=16, padx=16)
        section.pack(fill="x")
        tk.Label(section, text="ANALYSE", font=("Segoe UI", 9, "bold"),
                 bg=COULEURS["bg_sidebar"], fg=COULEURS["or"]
                 ).pack(anchor="w")
        tk.Label(section, text="Sélectionnez un produit\net une région à analyser",
                 font=POLICES["petit"],
                 bg=COULEURS["bg_sidebar"], fg=COULEURS["texte_sidebar"],
                 justify="left"
                 ).pack(anchor="w", pady=(4, 0))

        tk.Frame(sidebar, bg=COULEURS["bg_sidebar2"], height=1).pack(fill="x", padx=16)

        champs = tk.Frame(sidebar, bg=COULEURS["bg_sidebar"], padx=16, pady=16)
        champs.pack(fill="x")

        self._label_sidebar(champs, "PRODUIT AGRICOLE")
        self.combo_produit = ttk.Combobox(champs,
            values=[p.capitalize() for p in PRODUITS],
            state="readonly", font=POLICES["corps"], style="Agro.TCombobox")
        self.combo_produit.set("Sorgho")
        self.combo_produit.pack(fill="x", pady=(0, 14))

        self._label_sidebar(champs, "ZONE / RÉGION")
        self.combo_zone = ttk.Combobox(champs,
            values=ZONES,
            state="readonly", font=POLICES["corps"], style="Agro.TCombobox")
        self.combo_zone.set("Parakou")
        self.combo_zone.pack(fill="x", pady=(0, 20))

        self.btn_analyser = tk.Button(champs,
            text="  ◉  LANCER L'ANALYSE",
            font=POLICES["corps_bold"],
            bg=COULEURS["or"], fg=COULEURS["texte_titre"],
            activebackground=COULEURS["or_clair"],
            activeforeground=COULEURS["texte_titre"],
            relief="flat", cursor="hand2", pady=11,
            command=self._lancer_analyse)
        self.btn_analyser.pack(fill="x", pady=(0, 8))

        self.btn_dashboard = tk.Button(champs,
            text="  ▤  VUE DASHBOARD",
            font=POLICES["corps"],
            bg=COULEURS["bg_sidebar2"], fg=COULEURS["texte_sidebar"],
            activebackground=COULEURS["vert_clair"],
            activeforeground=COULEURS["texte_blanc"],
            relief="flat", cursor="hand2", pady=9,
            command=self._lancer_dashboard)
        self.btn_dashboard.pack(fill="x")

        tk.Frame(sidebar, bg=COULEURS["bg_sidebar2"], height=1
                 ).pack(fill="x", padx=16, pady=16)

        info = tk.Frame(sidebar, bg=COULEURS["bg_sidebar"], padx=16)
        info.pack(fill="x")
        tk.Label(info, text="MODE DONNÉES", font=("Segoe UI", 8, "bold"),
                 bg=COULEURS["bg_sidebar"], fg=COULEURS["or"]
                 ).pack(anchor="w")
        mode_frame = tk.Frame(info, bg=COULEURS["bg_sidebar2"], padx=10, pady=8)
        mode_frame.pack(fill="x", pady=(6, 0))
        tk.Label(mode_frame, text="◉  MOCK actif",
                 font=POLICES["petit_bold"],
                 bg=COULEURS["bg_sidebar2"], fg=COULEURS["or_clair"]
                 ).pack(anchor="w")
        tk.Label(mode_frame,
                 text="Données simulées\n→ Changer DATA_MODE=api\n  dans .env pour le réel",
                 font=("Segoe UI", 8),
                 bg=COULEURS["bg_sidebar2"], fg=COULEURS["texte_sidebar"],
                 justify="left"
                 ).pack(anchor="w", pady=(4, 0))

        tk.Frame(sidebar, bg=COULEURS["bg_sidebar2"], height=1
                 ).pack(fill="x", padx=16, pady=16)

        legende = tk.Frame(sidebar, bg=COULEURS["bg_sidebar"], padx=16)
        legende.pack(fill="x")
        tk.Label(legende, text="NIVEAUX D'ALERTE", font=("Segoe UI", 8, "bold"),
                 bg=COULEURS["bg_sidebar"], fg=COULEURS["or"]
                 ).pack(anchor="w", pady=(0, 8))
        for lbl, col in [
            ("● Critique  (≥ 85)", COULEURS["critique"]),
            ("● Élevé     (≥ 70)", COULEURS["eleve"]),
            ("● Moyen     (≥ 40)", COULEURS["moyen"]),
            ("● Faible    (< 40)", COULEURS["faible"]),
        ]:
            tk.Label(legende, text=lbl, font=POLICES["petit"],
                     bg=COULEURS["bg_sidebar"], fg=col
                     ).pack(anchor="w", pady=2)

    def _label_sidebar(self, parent, texte):
        tk.Label(parent, text=texte, font=("Segoe UI", 8, "bold"),
                 bg=COULEURS["bg_sidebar"], fg=COULEURS["or"]
                 ).pack(anchor="w", pady=(0, 5))

    # ── ZONE CONTENU ──────────────────────────────────────────────

    def _zone_contenu(self, parent):
        frame = tk.Frame(parent, bg=COULEURS["bg_principal"])
        frame.grid(row=0, column=1, sticky="nsew")

        self.notebook = ttk.Notebook(frame, style="Agro.TNotebook")
        self.notebook.pack(fill="both", expand=True, padx=16, pady=16)

        self.frame_alerte = tk.Frame(self.notebook, bg=COULEURS["bg_principal"])
        self.notebook.add(self.frame_alerte, text="  Alerte & Risque  ")
        self._onglet_vide()

        self.frame_prediction = tk.Frame(self.notebook, bg=COULEURS["bg_principal"])
        self.notebook.add(self.frame_prediction, text="  Prédiction Prix  ")

        self.frame_meteo = tk.Frame(self.notebook, bg=COULEURS["bg_principal"])
        self.notebook.add(self.frame_meteo, text="  Météo  ")

        self.frame_json = tk.Frame(self.notebook, bg=COULEURS["bg_principal"])
        self.notebook.add(self.frame_json, text="  { } Données brutes  ")
        self._construire_onglet_json()

    # ── ONGLET VIDE ───────────────────────────────────────────────

    def _onglet_vide(self):
        for w in self.frame_alerte.winfo_children():
            w.destroy()
        centre = tk.Frame(self.frame_alerte, bg=COULEURS["bg_principal"])
        centre.place(relx=0.5, rely=0.45, anchor="center")
        tk.Label(centre, text="🌾", font=("Segoe UI", 56),
                 bg=COULEURS["bg_principal"], fg=COULEURS["bordure"]
                 ).pack()
        tk.Label(centre, text="Sélectionnez un produit et une région",
                 font=POLICES["sous_titre"],
                 bg=COULEURS["bg_principal"], fg=COULEURS["texte_gris"]
                 ).pack(pady=(8, 4))
        tk.Label(centre, text="puis cliquez sur  ◉  LANCER L'ANALYSE",
                 font=POLICES["corps"],
                 bg=COULEURS["bg_principal"], fg=COULEURS["texte_gris"]
                 ).pack()
        badges = tk.Frame(centre, bg=COULEURS["bg_principal"])
        badges.pack(pady=(24, 0))
        tk.Label(badges, text="Scénarios de crise prédéfinis :",
                 font=POLICES["petit"],
                 bg=COULEURS["bg_principal"], fg=COULEURS["texte_gris"]
                 ).pack()
        exemples = tk.Frame(badges, bg=COULEURS["bg_principal"])
        exemples.pack(pady=8)
        for texte in ["Sorgho → Parakou", "Riz → Natitingou", "Haricot → Kandi"]:
            tk.Label(exemples, text=texte, font=POLICES["badge"],
                     bg=COULEURS["vert_pale"], fg=COULEURS["vert"],
                     padx=12, pady=5, relief="flat"
                     ).pack(side="left", padx=4)

    # ── ONGLET ALERTE ─────────────────────────────────────────────

    def _afficher_alerte(self, data: dict):
        for w in self.frame_alerte.winfo_children():
            w.destroy()

        canvas = tk.Canvas(self.frame_alerte,
                           bg=COULEURS["bg_principal"], highlightthickness=0)
        scroll = ttk.Scrollbar(self.frame_alerte, orient="vertical",
                               command=canvas.yview,
                               style="Agro.Vertical.TScrollbar")
        canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        inner = tk.Frame(canvas, bg=COULEURS["bg_principal"])
        cw = canvas.create_window((0, 0), window=inner, anchor="nw")

        def on_conf(e):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def on_resize(e):
            canvas.itemconfig(cw, width=e.width)

        inner.bind("<Configure>", on_conf)
        canvas.bind("<Configure>", on_resize)

        pad = {"padx": 20, "pady": 8}
        score  = data.get("risk_score", 0) or 0
        niveau = data.get("niveau_risque", "Faible") or "Faible"
        col, col_pale, label = couleur_risque(score)

        # ── EN-TÊTE SCORE ─────────────────────────────────────────
        entete = tk.Frame(inner, bg=col_pale)
        entete.pack(fill="x", padx=20, pady=(16, 8))
        tk.Frame(entete, bg=col, height=4).pack(fill="x")

        contenu_e = tk.Frame(entete, bg=col_pale, pady=16, padx=20)
        contenu_e.pack(fill="x")

        gauche = tk.Frame(contenu_e, bg=col_pale)
        gauche.pack(side="left")
        tk.Label(gauche, text=f"{score:.0f}", font=POLICES["score"],
                 bg=col_pale, fg=col
                 ).pack(anchor="w")
        tk.Label(gauche, text="SCORE DE RISQUE / 100",
                 font=("Segoe UI", 8, "bold"),
                 bg=col_pale, fg=COULEURS["texte_gris"]
                 ).pack(anchor="w")

        milieu = tk.Frame(contenu_e, bg=col_pale)
        milieu.pack(side="left", fill="x", expand=True, padx=30)
        tk.Label(milieu, text=f"  {icone_niveau(niveau)}  {label}  ",
                 font=("Segoe UI", 12, "bold"),
                 bg=col, fg=COULEURS["texte_blanc"], padx=4, pady=4
                 ).pack(anchor="w", pady=(0, 10))
        barre_bg = tk.Frame(milieu, bg=COULEURS["bordure"], height=12)
        barre_bg.pack(fill="x")
        barre_bg.update_idletasks()
        tk.Frame(barre_bg, bg=col, height=12
                 ).place(relwidth=min(score / 100, 1.0), height=12)

        droite = tk.Frame(contenu_e, bg=col_pale)
        droite.pack(side="right", padx=(20, 0))
        tk.Label(droite, text=(data.get("produit") or "").upper(),
                 font=("Georgia", 16, "bold"),
                 bg=col_pale, fg=COULEURS["texte_titre"]
                 ).pack(anchor="e")
        tk.Label(droite, text=data.get("region") or "",
                 font=POLICES["corps"],
                 bg=col_pale, fg=COULEURS["texte_gris"]
                 ).pack(anchor="e")

        # ── MESSAGE ALERTE ────────────────────────────────────────
        msg_frame = tk.Frame(inner, bg=COULEURS["bg_carte"], padx=20, pady=14)
        msg_frame.pack(fill="x", **pad)
        tk.Frame(msg_frame, bg=col, width=4, height=40
                 ).pack(side="left", fill="y", padx=(0, 14))
        tk.Label(msg_frame, text=data.get("alert") or "",
                 font=POLICES["corps"],
                 bg=COULEURS["bg_carte"], fg=COULEURS["texte_corps"],
                 wraplength=580, justify="left"
                 ).pack(side="left", anchor="w")

        # ── MÉTRIQUES ─────────────────────────────────────────────
        metriques = tk.Frame(inner, bg=COULEURS["bg_principal"])
        metriques.pack(fill="x", padx=20, pady=4)
        metriques.columnconfigure(0, weight=1)
        metriques.columnconfigure(1, weight=1)
        metriques.columnconfigure(2, weight=1)

        stock_pct = data.get("stock_pct") or 0
        stock_lvl = data.get("stock_level") or "Normal"
        pred      = data.get("prediction_prix") or {}
        var30     = pred.get("variation_pct_30j") or 0
        prix_act  = pred.get("prix_actuel") or 0

        self._metrique(metriques, 0,
            icone="▣", label="NIVEAU DES STOCKS",
            valeur=f"{stock_pct:.0f}%",
            detail=f"{icone_stock(stock_lvl)}  {stock_lvl}",
            couleur=COULEURS["critique"] if stock_pct < 20 else
                    COULEURS["moyen"]    if stock_pct < 40 else COULEURS["faible"])

        self._metrique(metriques, 1,
            icone="▲", label="TENDANCE PRIX (30j)",
            valeur=f"{var30:+.1f}%",
            detail=(pred.get("tendance") or "stable").capitalize(),
            couleur=COULEURS["critique"] if var30 > 20 else
                    COULEURS["eleve"]    if var30 > 10 else
                    COULEURS["moyen"]    if var30 > 0  else COULEURS["faible"])

        self._metrique(metriques, 2,
            icone="◈", label="PRIX ACTUEL",
            valeur=f"{prix_act:.0f}",
            detail="FCFA / kg",
            couleur=COULEURS["vert"])

        # ── RECOMMANDATIONS ───────────────────────────────────────
        recs = data.get("recommandations") or []
        if recs:
            tk.Frame(inner, bg=COULEURS["bordure_carte"], height=1
                     ).pack(fill="x", padx=20, pady=(8, 4))
            rec_titre = tk.Frame(inner, bg=COULEURS["bg_principal"], padx=20, pady=4)
            rec_titre.pack(fill="x")
            tk.Label(rec_titre, text="RECOMMANDATIONS D'ACTION",
                     font=("Segoe UI", 9, "bold"),
                     bg=COULEURS["bg_principal"], fg=COULEURS["or"]
                     ).pack(anchor="w")
            for i, rec in enumerate(recs):
                bg_rec = COULEURS["bg_carte"] if i % 2 == 0 else COULEURS["vert_pale"]
                ligne = tk.Frame(inner, bg=bg_rec, padx=20, pady=10)
                ligne.pack(fill="x", padx=20, pady=1)
                tk.Label(ligne, text=f"{i+1}.", font=POLICES["corps_bold"],
                         bg=bg_rec, fg=COULEURS["vert"], width=3
                         ).pack(side="left")
                tk.Label(ligne, text=rec, font=POLICES["corps"],
                         bg=bg_rec, fg=COULEURS["texte_corps"],
                         wraplength=540, justify="left"
                         ).pack(side="left", anchor="w")

        tk.Frame(inner, height=16, bg=COULEURS["bg_principal"]).pack()
        inner.update_idletasks()

    def _metrique(self, parent, col, icone, label, valeur, detail, couleur):
        pad_l = (0, 6) if col == 0 else (6, 6) if col == 1 else (6, 0)
        carte = tk.Frame(parent, bg=COULEURS["bg_carte"])
        carte.grid(row=0, column=col, sticky="ew", padx=pad_l, pady=4)
        tk.Frame(carte, bg=couleur, height=3).pack(fill="x")
        inner = tk.Frame(carte, bg=COULEURS["bg_carte"], padx=16, pady=12)
        inner.pack(fill="x")
        haut = tk.Frame(inner, bg=COULEURS["bg_carte"])
        haut.pack(fill="x")
        tk.Label(haut, text=icone, font=("Segoe UI", 10),
                 bg=COULEURS["bg_carte"], fg=couleur
                 ).pack(side="left")
        tk.Label(haut, text=f"  {label}", font=POLICES["petit_bold"],
                 bg=COULEURS["bg_carte"], fg=COULEURS["texte_gris"]
                 ).pack(side="left")
        tk.Label(inner, text=valeur, font=("Georgia", 26, "bold"),
                 bg=COULEURS["bg_carte"], fg=couleur
                 ).pack(anchor="w", pady=(4, 0))
        tk.Label(inner, text=detail, font=POLICES["petit"],
                 bg=COULEURS["bg_carte"], fg=COULEURS["texte_gris"]
                 ).pack(anchor="w")

    # ── ONGLET PRÉDICTION ─────────────────────────────────────────

    def _afficher_prediction(self, pred: dict):
        for w in self.frame_prediction.winfo_children():
            w.destroy()
        pred = pred or {}

        outer = tk.Frame(self.frame_prediction, bg=COULEURS["bg_principal"])
        outer.pack(fill="both", expand=True, padx=20, pady=16)

        entete = tk.Frame(outer, bg=COULEURS["bg_carte"])
        entete.pack(fill="x", pady=(0, 12))
        tk.Frame(entete, bg=COULEURS["or"], height=3).pack(fill="x")
        produit_label = (pred.get("produit") or "").capitalize()
        zone_label    = pred.get("zone") or ""
        tk.Label(entete,
                 text=f"Prédiction des prix — {produit_label} · {zone_label}",
                 font=POLICES["sous_titre"],
                 bg=COULEURS["bg_carte"], fg=COULEURS["texte_titre"],
                 padx=16, pady=12
                 ).pack(anchor="w")

        p0  = pred.get("prix_actuel") or 0
        p30 = pred.get("prix_predit_30j") or 0
        p60 = pred.get("prix_predit_60j") or 0
        v30 = pred.get("variation_pct_30j") or 0
        v60 = pred.get("variation_pct_60j") or 0

        donnees = [
            ("Prix actuel",       f"{p0:.0f} FCFA/kg",  COULEURS["vert"],  "Référence"),
            ("Prix prédit (30j)", f"{p30:.0f} FCFA/kg", COULEURS["or"],    f"{v30:+.1f}% vs aujourd'hui"),
            ("Prix prédit (60j)", f"{p60:.0f} FCFA/kg", COULEURS["eleve"], f"{v60:+.1f}% vs aujourd'hui"),
        ]
        for i, (lbl, val, couleur, note) in enumerate(donnees):
            bg = COULEURS["bg_carte"] if i % 2 == 0 else COULEURS["vert_pale"]
            row = tk.Frame(outer, bg=bg, pady=12, padx=16)
            row.pack(fill="x", pady=1)
            tk.Label(row, text=lbl, font=POLICES["corps"],
                     bg=bg, fg=COULEURS["texte_gris"], width=20, anchor="w"
                     ).pack(side="left")
            tk.Label(row, text=val, font=("Georgia", 13, "bold"),
                     bg=bg, fg=couleur
                     ).pack(side="left")
            tk.Label(row, text=f"   {note}", font=POLICES["petit"],
                     bg=bg, fg=COULEURS["texte_gris"]
                     ).pack(side="left")

        tendance  = pred.get("tendance") or "stable"
        col_t = (COULEURS["critique"] if tendance == "hausse" else
                 COULEURS["faible"]   if tendance == "baisse" else COULEURS["or"])
        tf = tk.Frame(outer, bg=COULEURS["or_pale"], padx=16, pady=12)
        tf.pack(fill="x", pady=(12, 16))
        tk.Label(tf, text=f"Tendance générale :  {tendance.upper()}",
                 font=("Georgia", 13, "bold"),
                 bg=COULEURS["or_pale"], fg=col_t
                 ).pack(side="left")

        self._graphique_prix(outer, pred)

    def _graphique_prix(self, parent, pred):
        pred = pred or {}
        frame = tk.Frame(parent, bg=COULEURS["bg_carte"])
        frame.pack(fill="x")
        tk.Frame(frame, bg=COULEURS["or"], height=3).pack(fill="x")
        titre_f = tk.Frame(frame, bg=COULEURS["bg_carte"], padx=16, pady=10)
        titre_f.pack(fill="x")
        tk.Label(titre_f, text="Évolution estimée des prix",
                 font=POLICES["sous_titre"],
                 bg=COULEURS["bg_carte"], fg=COULEURS["texte_titre"]
                 ).pack(anchor="w")

        p0  = pred.get("prix_actuel") or 0
        p30 = pred.get("prix_predit_30j") or 0
        p60 = pred.get("prix_predit_60j") or 0
        max_p = max(p0, p30, p60, 1)
        BARRE = 380

        for lbl, prix, couleur in [
            ("Aujourd'hui",   p0,  COULEURS["vert"]),
            ("Dans 30 jours", p30, COULEURS["or"]),
            ("Dans 60 jours", p60,
             COULEURS["eleve"] if p60 > p0 * 1.10 else COULEURS["or_clair"]),
        ]:
            row = tk.Frame(frame, bg=COULEURS["bg_carte"], padx=16, pady=6)
            row.pack(fill="x")
            tk.Label(row, text=lbl, font=POLICES["petit"],
                     bg=COULEURS["bg_carte"], fg=COULEURS["texte_gris"],
                     width=14, anchor="w"
                     ).pack(side="left")
            barre_bg = tk.Frame(row, bg=COULEURS["bg_input"], height=20, width=BARRE)
            barre_bg.pack(side="left")
            barre_bg.pack_propagate(False)
            largeur = max(6, int((prix / max_p) * BARRE))
            tk.Frame(barre_bg, bg=couleur, height=20, width=largeur).place(x=0, y=0)
            tk.Label(row, text=f"  {prix:.0f} FCFA/kg",
                     font=POLICES["petit_bold"],
                     bg=COULEURS["bg_carte"], fg=COULEURS["texte_corps"]
                     ).pack(side="left")

        tk.Frame(frame, height=12, bg=COULEURS["bg_carte"]).pack()

    # ── ONGLET MÉTÉO ──────────────────────────────────────────────

    def _afficher_meteo(self, meteo: dict):
        for w in self.frame_meteo.winfo_children():
            w.destroy()

        if not meteo:
            tk.Label(self.frame_meteo,
                     text="Pas de données météo disponibles",
                     bg=COULEURS["bg_principal"], fg=COULEURS["texte_gris"],
                     font=POLICES["corps"]
                     ).place(relx=0.5, rely=0.5, anchor="center")
            return

        outer = tk.Frame(self.frame_meteo, bg=COULEURS["bg_principal"])
        outer.pack(fill="both", expand=True, padx=20, pady=16)

        entete = tk.Frame(outer, bg=COULEURS["bg_carte"])
        entete.pack(fill="x", pady=(0, 12))
        tk.Frame(entete, bg=COULEURS["vert"], height=3).pack(fill="x")
        tk.Label(entete,
                 text=f"Conditions météorologiques — {meteo.get('zone') or ''}",
                 font=POLICES["sous_titre"],
                 bg=COULEURS["bg_carte"], fg=COULEURS["texte_titre"],
                 padx=16, pady=12
                 ).pack(anchor="w")

        grille = tk.Frame(outer, bg=COULEURS["bg_principal"])
        grille.pack(fill="x", pady=(0, 12))
        grille.columnconfigure(0, weight=1)
        grille.columnconfigure(1, weight=1)

        temp  = meteo.get("temperature") or 0
        hum   = meteo.get("humidite") or 0
        pluie = meteo.get("precipitations") or 0
        desc  = meteo.get("description") or "—"

        for i, (icone, lbl, val, couleur) in enumerate([
            ("🌡", "Température",    f"{temp:.1f} °C",  COULEURS["eleve"]),
            ("💧", "Humidité",       f"{hum:.0f} %",    COULEURS["vert_clair"]),
            ("🌧", "Précipitations", f"{pluie:.1f} mm", COULEURS["vert"]),
            ("☁",  "Conditions",    desc,               COULEURS["texte_gris"]),
        ]):
            c = i % 2
            r = i // 2
            carte = tk.Frame(grille, bg=COULEURS["bg_carte"])
            carte.grid(row=r, column=c, sticky="ew",
                       padx=(0, 6) if c == 0 else (6, 0), pady=4)
            tk.Frame(carte, bg=couleur, height=3).pack(fill="x")
            inn = tk.Frame(carte, bg=COULEURS["bg_carte"], padx=16, pady=12)
            inn.pack(fill="x")
            tk.Label(inn, text=f"{icone}  {lbl}", font=POLICES["petit_bold"],
                     bg=COULEURS["bg_carte"], fg=COULEURS["texte_gris"]
                     ).pack(anchor="w")
            tk.Label(inn, text=val, font=("Georgia", 18, "bold"),
                     bg=COULEURS["bg_carte"], fg=couleur
                     ).pack(anchor="w", pady=(4, 0))

        tk.Label(outer, text="IMPACT SUR L'AGRICULTURE",
                 font=("Segoe UI", 9, "bold"),
                 bg=COULEURS["bg_principal"], fg=COULEURS["or"]
                 ).pack(anchor="w", pady=(8, 6))

        impacts = []
        if pluie < 20:
            impacts.append((COULEURS["critique"], "Sécheresse",
                            "Risque important pour les cultures pluviales — irrigation recommandée"))
        elif pluie > 200:
            impacts.append((COULEURS["critique"], "Excès d'eau",
                            "Risque d'inondation — vérifier drainage et voies d'accès aux marchés"))
        else:
            impacts.append((COULEURS["faible"], "Précipitations normales",
                            "Conditions hydriques favorables aux cultures"))

        if temp > 38:
            impacts.append((COULEURS["critique"], "Chaleur extrême",
                            "Stress thermique sévère — risque de pertes de récolte"))
        elif temp > 35:
            impacts.append((COULEURS["moyen"], "Températures élevées",
                            "Surveiller l'irrigation et la conservation des stocks"))
        else:
            impacts.append((COULEURS["faible"], "Températures favorables",
                            "Conditions thermiques adaptées aux cultures locales"))

        if hum > 90:
            impacts.append((COULEURS["moyen"], "Humidité excessive",
                            "Risque de maladies fongiques sur les cultures et les stocks"))

        for couleur, titre_imp, description in impacts:
            ligne = tk.Frame(outer, bg=COULEURS["bg_carte"], padx=16, pady=10)
            ligne.pack(fill="x", pady=2)
            tk.Frame(ligne, bg=couleur, width=4, height=35
                     ).pack(side="left", fill="y", padx=(0, 12))
            txt = tk.Frame(ligne, bg=COULEURS["bg_carte"])
            txt.pack(side="left")
            tk.Label(txt, text=titre_imp, font=POLICES["corps_bold"],
                     bg=COULEURS["bg_carte"], fg=couleur
                     ).pack(anchor="w")
            tk.Label(txt, text=description, font=POLICES["petit"],
                     bg=COULEURS["bg_carte"], fg=COULEURS["texte_gris"]
                     ).pack(anchor="w")

    # ── ONGLET JSON ───────────────────────────────────────────────

    def _construire_onglet_json(self):
        entete = tk.Frame(self.frame_json, bg=COULEURS["bg_carte"])
        entete.pack(fill="x")
        tk.Frame(entete, bg=COULEURS["vert"], height=3).pack(fill="x")
        tk.Label(entete, text="  Réponse brute de l'API — Format JSON",
                 font=POLICES["petit_bold"],
                 bg=COULEURS["bg_carte"], fg=COULEURS["texte_gris"], pady=8
                 ).pack(anchor="w")

        self.text_json = tk.Text(self.frame_json,
            font=POLICES["mono"],
            bg=COULEURS["bg_input"], fg=COULEURS["vert"],
            insertbackground=COULEURS["or"],
            selectbackground=COULEURS["vert_pale"],
            selectforeground=COULEURS["texte_corps"],
            relief="flat", padx=14, pady=14, wrap="none", borderwidth=0)

        sv = ttk.Scrollbar(self.frame_json, orient="vertical",
                           command=self.text_json.yview,
                           style="Agro.Vertical.TScrollbar")
        sh = ttk.Scrollbar(self.frame_json, orient="horizontal",
                           command=self.text_json.xview)
        self.text_json.configure(yscrollcommand=sv.set, xscrollcommand=sh.set)
        sv.pack(side="right", fill="y")
        sh.pack(side="bottom", fill="x")
        self.text_json.pack(fill="both", expand=True)
        self.text_json.insert("1.0",
            "// Lancez une analyse pour voir la réponse JSON complète de l'API")
        self.text_json.configure(state="disabled")

    def _maj_json(self, data: dict):
        self.text_json.configure(state="normal")
        self.text_json.delete("1.0", "end")
        self.text_json.insert("1.0", json.dumps(data, ensure_ascii=False, indent=2))
        self.text_json.configure(state="disabled")

    # ── LOGIQUE : ANALYSE ─────────────────────────────────────────

    def _lancer_analyse(self):
        produit = self.combo_produit.get().lower()
        zone    = self.combo_zone.get()

        if not produit or not zone:
            messagebox.showwarning("Champs manquants",
                                   "Veuillez sélectionner un produit et une zone.")
            return

        self.btn_analyser.configure(text="  ⏳  Analyse en cours...", state="disabled")
        self.lbl_api_status.configure(text="○  Connexion...", fg=COULEURS["or_clair"])

        def tache():
            try:
                data = fetch_api(f"/analyse/{produit}/{zone}")

                def maj_ui():
                    # Récupérer l'alerte et enrichir avec données manquantes
                    alerte = dict(data.get("alerte") or {})

                    # Injecter prediction_prix si absent ou null
                    if not alerte.get("prediction_prix") and data.get("prediction_prix"):
                        alerte["prediction_prix"] = data["prediction_prix"]

                    # Injecter stock_pct si absent
                    if not alerte.get("stock_pct") and data.get("stock"):
                        stock    = data["stock"]
                        qte      = stock.get("quantite_kg") or 0
                        capacite = stock.get("capacite_max_kg") or 1
                        alerte["stock_pct"] = round((qte / capacite) * 100, 1)

                    # Injecter score_risque si absent
                    if not alerte.get("score_risque") and data.get("score_risque"):
                        alerte["score_risque"] = data["score_risque"]

                    self._afficher_alerte(alerte)
                    self._afficher_prediction(data.get("prediction_prix") or {})
                    self._afficher_meteo(data.get("meteo") or {})
                    self._maj_json(data)
                    self.btn_analyser.configure(
                        text="  ◉  LANCER L'ANALYSE", state="normal")
                    self.lbl_api_status.configure(
                        text="●  API connectée", fg=COULEURS["faible"])
                    self.notebook.select(0)

                self.after(0, maj_ui)

            except urllib.error.URLError:
                self.after(0, self._erreur_connexion)
            except Exception as e:
                err = str(e)
                self.after(0, lambda: self._erreur_general(err))

        threading.Thread(target=tache, daemon=True).start()

    # ── LOGIQUE : DASHBOARD ───────────────────────────────────────

    def _lancer_dashboard(self):
        zone = self.combo_zone.get()
        self.btn_dashboard.configure(text="  ⏳  Chargement...", state="disabled")

        def tache():
            try:
                data = fetch_api(f"/dashboard/{zone}")

                def maj_ui():
                    self._maj_json(data)
                    self.notebook.select(3)
                    self.btn_dashboard.configure(
                        text="  ▤  VUE DASHBOARD", state="normal")
                    critiques = len(data.get("produits_critiques") or [])
                    eleves    = len(data.get("produits_risque_eleve") or [])
                    messagebox.showinfo(
                        f"Dashboard — {zone}",
                        f"Région analysée : {zone}\n"
                        f"Produits analysés : {data.get('nb_produits_analyses') or 0}\n\n"
                        f"Situations critiques : {critiques}\n"
                        f"Risques élevés       : {eleves}\n\n"
                        "Voir l'onglet  { } Données brutes  pour le détail."
                    )

                self.after(0, maj_ui)

            except urllib.error.URLError:
                self.after(0, self._erreur_connexion)
            except Exception as e:
                err = str(e)
                self.after(0, lambda: self._erreur_general(err))

        threading.Thread(target=tache, daemon=True).start()

    # ── ERREURS ───────────────────────────────────────────────────

    def _erreur_connexion(self):
        self.btn_analyser.configure(text="  ◉  LANCER L'ANALYSE", state="normal")
        self.btn_dashboard.configure(text="  ▤  VUE DASHBOARD", state="normal")
        self.lbl_api_status.configure(
            text="○  API non disponible", fg=COULEURS["critique"])
        messagebox.showerror("Connexion impossible",
            "Impossible de joindre l'API FastAPI.\n\n"
            "Vérifiez que le serveur est lancé :\n"
            "  cd Projet2\n"
            "  python run.py\n\n"
            "Puis relancez l'analyse.")

    def _erreur_general(self, msg: str):
        self.btn_analyser.configure(text="  ◉  LANCER L'ANALYSE", state="normal")
        self.btn_dashboard.configure(text="  ▤  VUE DASHBOARD", state="normal")
        messagebox.showerror("Erreur inattendue",
                             f"Une erreur est survenue :\n\n{msg}")

    # ── HORLOGE ───────────────────────────────────────────────────

    def _maj_heure(self):
        self.lbl_heure.configure(
            text=datetime.now().strftime("%d/%m/%Y  %H:%M:%S"))
        self.after(1000, self._maj_heure)


# ─────────────────────────────────────────────
# LANCEMENT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    app = AppAlertePenurie()
    app.mainloop()
