# Bibliothèque personnelle

Application de bureau pour gérer une petite bibliothèque : ajouter, rechercher, modifier, supprimer et afficher des livres.

Python, Tkinter et SQLite, architecture MVC.

![Fenêtre principale](docs/captures/principale.png)

## Lancer

```
python3 main.py
```

Aucune bibliothèque à installer. Sous Linux, Tkinter peut demander `sudo apt install python3-tk`.

## Fichiers

- `Model.py` : base de données
- `View.py` : interface
- `Controller.py` : lien entre les deux, vérifications et messages
- `docs/` : rapport, schémas et captures
