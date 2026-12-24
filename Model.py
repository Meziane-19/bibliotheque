import os
import sqlite3
import unicodedata


def simplifier(texte):
    """Enlève les majuscules et les accents : « L'Étranger » devient « l'etranger »."""
    lettres = unicodedata.normalize("NFD", str(texte).lower())
    return "".join(c for c in lettres if not unicodedata.combining(c))


class Model:
    def __init__(self):
        dossier = os.path.dirname(os.path.abspath(__file__))
        self.conn = sqlite3.connect(os.path.join(dossier, "bibliotheque.db"))
        # permet d'utiliser simplifier() dans les requêtes SQL
        self.conn.create_function("simplifier", 1, simplifier)
        self.creer_table()

    def creer_table(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS livres (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titre TEXT NOT NULL,
                auteur TEXT NOT NULL,
                annee INTEGER,
                genre TEXT
            )
        """)
        self.conn.commit()

    def ajouter_livre(self, titre, auteur, annee, genre):
        self.conn.execute("INSERT INTO livres (titre, auteur, annee, genre) VALUES (?, ?, ?, ?)",
                          (titre, auteur, annee, genre))
        self.conn.commit()

    def rechercher(self, titre, auteur, annee, genre):
        # instr() cherche un texte dans un autre ; un critère vide accepte tous les livres
        return self.conn.execute("""
            SELECT * FROM livres
            WHERE instr(simplifier(titre), ?) AND instr(simplifier(auteur), ?)
              AND instr(annee, ?) AND instr(simplifier(genre), ?)
        """, (simplifier(titre), simplifier(auteur), annee, simplifier(genre))).fetchall()

    def modifier(self, id_livre, titre, auteur, annee, genre):
        self.conn.execute("UPDATE livres SET titre=?, auteur=?, annee=?, genre=? WHERE id=?",
                          (titre, auteur, annee, genre, id_livre))
        self.conn.commit()

    def supprimer(self, id_livre):
        self.conn.execute("DELETE FROM livres WHERE id=?", (id_livre,))
        self.conn.commit()

    def tout_afficher(self):
        return self.conn.execute("SELECT * FROM livres").fetchall()

    def livre_existe(self, titre, auteur, annee, id_livre=0):
        """Cherche un autre livre avec le même titre, le même auteur et la même année."""
        livre = self.conn.execute("""
            SELECT id FROM livres
            WHERE simplifier(titre)=? AND simplifier(auteur)=? AND annee=? AND id<>?
        """, (simplifier(titre), simplifier(auteur), annee, id_livre)).fetchone()
        return livre is not None

    def fermer(self):
        self.conn.close()
