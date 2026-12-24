import os
import tkinter as tk
from tkinter import ttk

VERT, VERT_CLAIR = "#1F3D36", "#2C544B"
LAITON, LAITON_FONCE = "#B07D2B", "#8F6420"
FOND, BLANC, BORDURE, ENTETE = "#F7F6F2", "#FFFFFF", "#D5D8D3", "#E9EBE6"
TEXTE, GRIS, ROUGE = "#22302C", "#66736F", "#A32A2A"
POLICE = ("Segoe UI", 11)
POLICE_GRAS = ("Segoe UI", 11, "bold")

COLONNES = ("Titre", "Auteur", "Année", "Genre")


class View(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bibliothèque personnelle")
        self.geometry("1200x700")
        self.minsize(960, 560)
        # boîtes de dialogue plus larges, avec des boutons en français (Oui, Non)
        self.option_add("*Dialog.msg.wrapLength", "6i")
        self.tk.eval("::msgcat::mclocale fr; ::msgcat::mcload [file join $::tk_library msgs]")

        self.creer_styles()
        self.creer_menu()
        self.page = tk.Frame(self, bg=FOND, padx=30, pady=15)
        self.page.pack(side="right", fill="both", expand=True)
        self.creer_titre()
        self.creer_saisie()
        self.creer_actions()
        self.creer_message()
        self.creer_liste()

    # ----- Création des widgets -----

    def creer_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(".", font=POLICE, background=FOND, foreground=TEXTE, bordercolor=BORDURE)
        style.configure("TLabelframe.Label", font=POLICE_GRAS)
        style.configure("Aide.TLabel", foreground=GRIS)
        for champ in ("TEntry", "TCombobox"):
            style.configure(champ, padding=5)
            style.map(champ, bordercolor=[("focus", LAITON)], lightcolor=[("focus", LAITON)],
                      selectbackground=[("focus", LAITON)])

        style.configure("TButton", font=POLICE_GRAS, padding=(16, 7), background=BLANC, focuscolor=LAITON)
        style.map("TButton", background=[("disabled", FOND), ("active", ENTETE)],
                  foreground=[("disabled", "#A9B0AD")])
        style.configure("Principal.TButton", background=LAITON, foreground=BLANC, focuscolor=BLANC)
        style.map("Principal.TButton", background=[("active", LAITON_FONCE)])
        style.configure("Danger.TButton", foreground=ROUGE)

        style.configure("Treeview", rowheight=34, background=BLANC, fieldbackground=BLANC)
        style.map("Treeview", background=[("selected", LAITON)], foreground=[("selected", BLANC)])
        style.configure("Treeview.Heading", font=POLICE_GRAS, background=ENTETE, padding=7)
        style.configure("TScrollbar", troughcolor=FOND, background=BORDURE)

    def creer_menu(self):
        menu = tk.Frame(self, bg=VERT, width=220)
        menu.pack(side="left", fill="y")
        menu.pack_propagate(False)
        tk.Label(menu, text="Bibliothèque\npersonnelle", bg=VERT, fg=BLANC, justify="left",
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=20, pady=(25, 30))

        self.btn_afficher = self.bouton_menu(menu, "Afficher tous")
        self.btn_aide = self.bouton_menu(menu, "Aide")
        self.btn_quitter = self.bouton_menu(menu, "Quitter")
        self.btn_afficher.pack(fill="x")
        self.btn_aide.pack(fill="x")
        self.btn_quitter.pack(side="bottom", fill="x", pady=15)

    def bouton_menu(self, menu, texte):
        return tk.Button(menu, text=texte, font=POLICE, bg=VERT, fg=BLANC, activebackground=VERT_CLAIR,
                         activeforeground=BLANC, anchor="w", padx=18, pady=9, bd=0,
                         highlightthickness=2, highlightbackground=VERT, highlightcolor=LAITON)

    def creer_titre(self):
        cadre = tk.Frame(self.page, bg=FOND)
        cadre.pack(fill="x")
        self.titre = ttk.Label(cadre, font=("Segoe UI", 18, "bold"))
        self.titre.pack(side="left")
        self.nombre = ttk.Label(cadre, style="Aide.TLabel")
        self.nombre.pack(side="right", anchor="s")

    def creer_saisie(self):
        cadre = ttk.LabelFrame(self.page, text="Informations du livre (* obligatoire)", padding=10)
        cadre.pack(fill="x", pady=12)
        cadre.columnconfigure(1, weight=1)

        self.champ_titre = ttk.Entry(cadre, font=POLICE)
        self.champ_auteur = ttk.Entry(cadre, font=POLICE)
        self.champ_annee = ttk.Entry(cadre, font=POLICE, width=8)
        self.champ_genre = ttk.Combobox(cadre, font=POLICE, width=20)
        self.champs = (self.champ_titre, self.champ_auteur, self.champ_annee, self.champ_genre)

        places = (("Titre* :", 0, 0), ("Auteur* :", 1, 0), ("Année :", 0, 2), ("Genre :", 1, 2))
        for champ, (texte, ligne, colonne) in zip(self.champs, places):
            ttk.Label(cadre, text=texte).grid(row=ligne, column=colonne, sticky="e", padx=(12, 6), pady=5)
            champ.grid(row=ligne, column=colonne + 1, sticky="ew", pady=5)
        ttk.Label(cadre, text="ex : 1952", style="Aide.TLabel").grid(row=0, column=4, padx=8)
        self.champ_genre.grid(columnspan=2)

    def creer_actions(self):
        cadre = tk.Frame(self.page, bg=FOND)
        cadre.pack(fill="x")
        self.btn_ajouter = ttk.Button(cadre, text="Ajouter", style="Principal.TButton")
        self.btn_rechercher = ttk.Button(cadre, text="Rechercher")
        self.btn_modifier = ttk.Button(cadre, text="Modifier")
        self.btn_supprimer = ttk.Button(cadre, text="Supprimer", style="Danger.TButton")
        for bouton in (self.btn_ajouter, self.btn_rechercher, self.btn_modifier, self.btn_supprimer):
            bouton.pack(side="left", padx=(0, 10))

    def creer_message(self):
        cadre = tk.Frame(self.page, bg=FOND)
        cadre.pack(side="bottom", fill="x")
        self.message = ttk.Label(cadre)
        self.message.pack(side="left")
        ttk.Label(cadre, text="F1 : aide", style="Aide.TLabel").pack(side="right")

    def creer_liste(self):
        cadre = tk.Frame(self.page, bg=FOND)
        cadre.pack(fill="both", expand=True, pady=12)
        self.liste = ttk.Treeview(cadre, columns=COLONNES, show="headings", selectmode="browse")
        for nom, largeur in zip(COLONNES, (260, 190, 90, 130)):
            self.liste.column(nom, width=largeur, stretch=(nom != "Année"))
        barre = ttk.Scrollbar(cadre, orient="vertical", command=self.liste.yview)
        self.liste.configure(yscrollcommand=barre.set)
        self.liste.bind("<Down>", self.choisir_premier)
        barre.pack(side="right", fill="y")
        self.liste.pack(side="left", fill="both", expand=True)

        # accueil affiché par-dessus la liste quand la bibliothèque est vide
        dossier = os.path.dirname(os.path.abspath(__file__))
        self.logo = tk.PhotoImage(file=os.path.join(dossier, "logo_accueil.png")).subsample(2)
        self.accueil = tk.Label(cadre, image=self.logo, compound="top", bg=FOND, fg=GRIS, font=POLICE,
                                text="Votre bibliothèque est vide. Ajoutez votre premier livre.")

    # ----- Fonctions utilisées par le contrôleur -----

    def get_inputs(self):
        return [champ.get().strip() for champ in self.champs]

    def set_inputs(self, valeurs=("", "", "", "")):
        for champ, valeur in zip(self.champs, valeurs):
            champ.delete(0, "end")
            champ.insert(0, valeur)

    def afficher_liste(self, livres):
        self.liste.delete(*self.liste.get_children())
        for livre in livres:
            # l'id du livre sert d'identifiant de ligne, il n'est pas affiché
            self.liste.insert("", "end", iid=livre[0], values=livre[1:])

    def ordonner_liste(self, ids, colonne, inverse):
        """Range les lignes dans l'ordre des ids et met une flèche sur la colonne triée."""
        for position, id_livre in enumerate(ids):
            self.liste.move(id_livre, "", position)
        for nom in COLONNES:
            fleche = (" ▼" if inverse else " ▲") if nom == colonne else ""
            self.liste.heading(nom, text=nom + fleche, anchor="w")

    def afficher_accueil(self, visible):
        if visible:
            self.accueil.place(relwidth=1, relheight=1)
        else:
            self.accueil.place_forget()

    def activer_selection(self, actif):
        """Modifier et Supprimer sont grisés tant qu'aucun livre n'est sélectionné."""
        for bouton in (self.btn_modifier, self.btn_supprimer):
            bouton.config(state="normal" if actif else "disabled")

    def choisir_premier(self, event):
        """Au clavier, la flèche bas choisit le premier livre si aucun n'est sélectionné."""
        lignes = self.liste.get_children()
        if lignes and not self.liste.selection():
            self.liste.focus(lignes[0])
            self.liste.selection_set(lignes[0])
            return "break"  # évite de passer aussitôt au livre suivant

    def get_selection(self):
        """Retourne l'id du livre sélectionné, ou None."""
        selection = self.liste.selection()
        return selection[0] if selection else None

    def get_livre(self, id_livre):
        return [self.liste.set(id_livre, nom) for nom in COLONNES]
