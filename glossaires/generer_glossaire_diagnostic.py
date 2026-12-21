#!/usr/bin/env python3
"""Génère un glossaire LaTeX à partir de glossaire_alban.yaml.

Dépendance : PyYAML (pip install pyyaml)
Usage :
    python3 generer_glossaire.py
    python3 generer_glossaire.py mon_glossaire.yaml sortie.tex
"""

from pathlib import Path
import sys
import unicodedata
import yaml


def cle_tri(texte: str) -> str:
    """Tri alphabétique simple, insensible aux accents et à la casse."""
    normalise = unicodedata.normalize("NFD", texte.casefold())
    return "".join(c for c in normalise if unicodedata.category(c) != "Mn")


def cle_doublon(texte: str) -> str:
    """Clé de détection : ignore la casse, mais conserve les accents."""
    normalise = unicodedata.normalize("NFC", texte)
    return " ".join(normalise.casefold().split())


def lettre_initiale(terme: str) -> str:
    """Renvoie l'initiale en majuscule, en conservant les accents."""
    return terme.strip()[0].upper()


def latex_echapper(texte: str) -> str:
    """Échappe les caractères réservés de LaTeX dans une chaîne ordinaire."""
    remplacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(remplacements.get(car, car) for car in texte)


def normaliser_entree(entree: dict, numero: int) -> dict:
    """Accepte les deux conventions de clés rencontrées dans les YAML."""
    terme = entree.get("terme") or entree.get("entree")
    definition = entree.get("definition") or entree.get("traduction")
    commentaire = entree.get("commentaire")

    if not terme or not definition:
        raise ValueError(f"Entrée incomplète (position {numero}) : {entree!r}")

    return {
        "terme": str(terme).strip(),
        "definition": str(definition).strip(),
        "commentaire": str(commentaire).strip() if commentaire else "",
        "statut": entree.get("statut", ""),
    }


def generer(source: Path, destination: Path) -> None:
    with source.open("r", encoding="utf-8") as fichier:
        donnees = yaml.safe_load(fichier)

    if not isinstance(donnees, dict):
        raise ValueError("Le fichier YAML doit contenir un dictionnaire à la racine.")

    entrees = donnees.get("entrees", [])
    if not isinstance(entrees, list):
        raise ValueError("La clé 'entrees' doit contenir une liste.")

    occurrences = {}
    valides = []

    for numero, entree_brute in enumerate(entrees, start=1):
        if not isinstance(entree_brute, dict):
            raise ValueError(f"Entrée n° {numero} : un dictionnaire était attendu, reçu {type(entree_brute).__name__}.")
        entree = normaliser_entree(entree_brute, numero)
        # Pour les doublons, les accents sont significatifs : Vicomte et
        # Vicomté sont deux mots différents. Seule la casse est ignorée.
        cle = cle_doublon(entree["terme"])
        occurrences.setdefault(cle, []).append((numero, entree))
        valides.append(entree)

    doublons = {cle: elements for cle, elements in occurrences.items() if len(elements) > 1}

    if doublons:
        print("Doublons détectés dans le glossaire :")
        for elements in doublons.values():
            noms = ", ".join(entree["terme"] for _, entree in elements)
            print(f"\nTerme(s) concerné(s) : {noms}")
            for numero, entree in elements:
                print(f"  - Entrée n° {numero} : {entree['definition']}")
                if entree["commentaire"]:
                    print(f"      Commentaire : {entree['commentaire']}")
        raise SystemExit(
            f"\nArrêt : {len(doublons)} terme(s) en double. "
            "Corrige le YAML puis relance le générateur."
        )

    valides.sort(key=lambda e: cle_tri(e["terme"]))

    lignes = [
        "% Fichier généré automatiquement depuis le YAML.",
        "% Ne pas modifier ici : modifier le YAML puis relancer le générateur.",
        r"\clearpage",
        r"\section*{Glossaire}",
        r"\addcontentsline{toc}{section}{Glossaire}",
        "",
    ]

    lettre_courante = None
    statuts_a_verifier = []

    for entree in valides:
        terme = entree["terme"]
        definition = entree["definition"]
        commentaire = entree["commentaire"]
        lettre = lettre_initiale(terme)

        if lettre != lettre_courante:
            lignes.extend([rf"\section*{{{latex_echapper(lettre)}}}", ""])
            lettre_courante = lettre

        texte = definition
        if commentaire:
            texte += f" ({commentaire})"

        lignes.append(
            rf"\noindent\textbf{{{latex_echapper(terme)}}} — "
            rf"{latex_echapper(texte)}\par"
        )
        lignes.append("")

        if entree["statut"] == "a_verifier":
            statuts_a_verifier.append(terme)

    destination.write_text("\n".join(lignes).rstrip() + "\n", encoding="utf-8")

    print(f"Glossaire créé : {destination}")
    print(f"{len(valides)} entrées générées.")
    if statuts_a_verifier:
        print("Entrées à vérifier : " + ", ".join(statuts_a_verifier))


if __name__ == "__main__":
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("glossaire_alban.yaml")
    destination = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("glossaire.tex")
    generer(source, destination)
