# Terra Brusgiata — banc d'essai

Python 3.12 ou plus récent est requis.

## Installation et lancement avec uv

Le dépôt est déjà configuré pour `uv`. À la racine du projet :

```powershell
uv sync
uv run terra-brusgiata-banc <strategie_file>
```

Les stratégies individuelles et leurs jetons ne sont pas inclus dans ce dépôt.
Indiquez le chemin vers votre fichier de stratégie Python, par exemple :
`uv run terra-brusgiata-banc <chemin_vers_votre_strategie.py>`.

## Alternative avec pip et venv

À la racine du projet, créer puis activer un environnement virtuel :

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
```

Sur macOS ou Linux, activer plutôt l’environnement avec `source .venv/bin/activate`. Lancer ensuite :

```powershell
terra-brusgiata-banc <strategie_file>
```
