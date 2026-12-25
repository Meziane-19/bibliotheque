import re
from datetime import date
from tkinter import messagebox

from Model import simplifier
from View import COLONNES

AIDE = """Ajouter (F2) : remplir les champs, puis valider.
Rechercher (F3) : remplir un ou plusieurs champs.
Modifier (F4) : choisir un livre, changer les champs.
Supprimer (Suppr) : choisir un livre dans la liste.
Afficher tous (F5 ou Échap) : voir toute la collection.
Quitter (Ctrl+Q)

Un clic sur un titre de colonne trie la liste."""


class Controller:
    def __init__(self, model, view):
        self.model = model
        self.view = view
        self.tri = "Titre"
        self.inverse = False

        view.btn_ajouter.config(command=self.ajouter)
        view.btn_rechercher.config(command=self.rechercher)
        view.btn_modifier.config(command=self.modifier)
        view.btn_supprimer.config(command=self.supprimer)
        view.btn_afficher.config(command=self.afficher_tous)
        view.btn_aide.config(command=self.aide)
        view.btn_quitter.config(command=self.quitter)
        view.protocol("WM_DELETE_WINDOW", self.quitter)
        view.liste.bind("<<TreeviewSelect>>", self.choisir)
        for nom in COLONNES:
            view.liste.heading(nom, command=lambda colonne=nom: self.trier(colonne))
        self.creer_raccourcis()

        self.afficher_tous()
        view.champ_titre.focus()

    def creer_raccourcis(self):
        view = self.view
        raccourcis = {"<F1>": view.btn_aide, "<F2>": view.btn_ajouter, "<F3>": view.btn_rechercher,
                      "<F4>": view.btn_modifier, "<F5>": view.btn_afficher, "<Escape>": view.btn_afficher,
                      "<Control-q>": view.btn_quitter}
        for touche, bouton in raccourcis.items():
            view.bind(touche, lambda event, b=bouton: b.invoke())
        # seulement dans la liste : dans un champ, Suppr efface un caractère
        view.liste.bind("<Delete>", lambda event: view.btn_supprimer.invoke())

    # ----- Les six tâches et l'aide -----

    def ajouter(self):
        livre = self.view.get_inputs()
        if self.saisie_valide(livre):
            self.model.ajouter_livre(*livre)
            self.afficher_tous()
            self.informer(f"Le livre « {livre[0]} » a été ajouté.")

    def rechercher(self):
        criteres = self.view.get_inputs()
        if not any(criteres):
            self.erreur("Remplissez au moins un champ pour lancer la recherche.", self.view.champ_titre)
            return
        livres = self.model.rechercher(*criteres)
        self.afficher("Résultat de la recherche", livres)
        if livres:
            self.view.message.config(text="F5 ou « Afficher tous » pour revenir à toute la collection.")
        else:
            self.informer("Aucun livre trouvé.")

    def modifier(self):
        id_livre = self.view.get_selection()
        livre = self.view.get_inputs()
        if self.saisie_valide(livre, id_livre):
            self.model.modifier(id_livre, *livre)
            self.afficher_tous()
            self.informer(f"Le livre « {livre[0]} » a été modifié.")

    def supprimer(self):
        id_livre = self.view.get_selection()
        titre = self.view.get_livre(id_livre)[0]
        question = f"Voulez-vous vraiment supprimer « {titre} » ?\nIl ne sera plus possible de le récupérer."
        # « Non » est le choix par défaut, car l'action est sans retour
        if messagebox.askyesno("Suppression", question, icon="warning", default="no"):
            self.model.supprimer(id_livre)
            self.afficher_tous()
            self.informer(f"Le livre « {titre} » a été supprimé.")

    def afficher_tous(self):
        self.view.set_inputs()
        self.afficher("Tous les livres", self.model.tout_afficher())

    def quitter(self):
        if messagebox.askyesno("Quitter", "Voulez-vous quitter l'application ?"):
            self.model.fermer()
            self.view.destroy()

    def aide(self):
        messagebox.showinfo("Aide", AIDE)

    # ----- Vérifications et messages -----

    def saisie_valide(self, livre, id_livre=0):
        titre, auteur, annee, genre = livre
        annee_max = date.today().year
        if titre == "":
            return self.erreur("Le titre est obligatoire.", self.view.champ_titre)
        if auteur == "":
            return self.erreur("L'auteur est obligatoire.", self.view.champ_auteur)
        if annee != "" and not (re.fullmatch("[0-9]{1,4}", annee) and 1 <= int(annee) <= annee_max):
            return self.erreur(f"L'année doit être un nombre entre 1 et {annee_max}.", self.view.champ_annee)
        if self.model.livre_existe(titre, auteur, annee, id_livre):
            return self.erreur("Ce livre existe déjà.", self.view.champ_titre)
        return True

    def erreur(self, texte, champ):
        """Affiche l'erreur, puis place le curseur dans le champ à corriger."""
        messagebox.showerror("Erreur", texte)
        champ.focus()
        champ.selection_range(0, "end")
        return False

    def informer(self, texte):
        self.view.message.config(text=texte)
        messagebox.showinfo("Information", texte)

    # ----- Affichage de la liste -----

    def afficher(self, titre, livres):
        tous = self.model.tout_afficher()
        self.view.titre.config(text=titre)
        self.view.nombre.config(text=f"{len(livres)} livre(s) sur {len(tous)}")
        self.view.message.config(text="")
        self.view.champ_genre.config(values=sorted({livre[4] for livre in tous if livre[4]}))
        self.view.afficher_accueil(not tous)
        self.view.activer_selection(False)
        self.view.afficher_liste(livres)
        self.ordonner()

    def trier(self, colonne):
        # un deuxième clic sur la même colonne inverse l'ordre
        self.inverse = colonne == self.tri and not self.inverse
        self.tri = colonne
        self.ordonner()

    def ordonner(self):
        ids = sorted(self.view.liste.get_children(), key=self.cle_tri, reverse=self.inverse)
        self.view.ordonner_liste(ids, self.tri, self.inverse)

    def cle_tri(self, id_livre):
        valeur = self.view.liste.set(id_livre, self.tri)
        return int(valeur or 0) if self.tri == "Année" else simplifier(valeur)

    def choisir(self, event):
        """Recopie le livre sélectionné dans les champs."""
        id_livre = self.view.get_selection()
        self.view.activer_selection(id_livre is not None)
        if id_livre is not None:
            self.view.set_inputs(self.view.get_livre(id_livre))
