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


def generer(source: Path, destination: Path) -> None:
    with source.open("r", encoding="utf-8") as fichier:
        donnees = yaml.safe_load(fichier)

    entrees = donnees.get("entrees", [])
    if not isinstance(entrees, list):
        raise ValueError("La clé 'entrees' doit contenir une liste.")

    termes_vus = set()
    valides = []
    for entree in entrees:
        if not isinstance(entree, dict) or not entree.get("terme") or not entree.get("definition"):
            raise ValueError(f"Entrée incomplète : {entree!r}")
        terme = entree["terme"].strip()
        cle = cle_tri(terme)
        if cle in termes_vus:
            raise ValueError(f"Terme présent plusieurs fois : {terme}")
        termes_vus.add(cle)
        valides.append(entree)

    valides.sort(key=lambda e: cle_tri(e["terme"]))

    lignes = [
        "% Fichier généré automatiquement depuis le YAML.",
        "% Ne pas modifier ici : modifier glossaire_alban.yaml puis relancer le générateur.",
        r"\chapter*{Glossaire}",
        r"\addcontentsline{toc}{chapter}{Glossaire}",
        "",
    ]

    lettre_courante = None
    statuts_a_verifier = []

    for entree in valides:
        terme = entree["terme"].strip()
        definition = entree["definition"].strip()
        lettre = lettre_initiale(terme)

        if lettre != lettre_courante:
            lignes.extend([rf"\section*{{{latex_echapper(lettre)}}}", ""])
            lettre_courante = lettre

        lignes.append(
            rf"\noindent\textbf{{{latex_echapper(terme)}}} — "
            rf"{latex_echapper(definition)}\par"
        )
        lignes.append("")

        if entree.get("statut") == "a_verifier":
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
