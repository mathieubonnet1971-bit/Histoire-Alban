#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Génère etymologie_alban.tex depuis etymologie_alban.yaml.
Installation : python3 -m pip install pyyaml
Exécution : python3 generer_etymologie.py
"""
from pathlib import Path
import unicodedata
import yaml

DOSSIER = Path(__file__).resolve().parent
SOURCE = DOSSIER / "etymologie_alban.yaml"
SORTIE = DOSSIER / "etymologie_alban.tex"

def cle_tri(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")

def echapper(s):
    remplacements = {
        "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$",
        "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
        "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"
    }
    return "".join(remplacements.get(c, c) for c in str(s)).replace("’", "'")

def generer():
    donnees = yaml.safe_load(SOURCE.read_text(encoding="utf-8"))
    entrees = sorted(donnees["entrees"], key=lambda e: cle_tri(e["terme"]))
    lignes = [
        "% Généré automatiquement depuis etymologie_alban.yaml.",
        r"\clearpage",
        r"\section*{Glossaire étymologique et toponymique}",
        r"\addcontentsline{toc}{section}{Glossaire étymologique et toponymique}",
        r"\noindent\textit{Les propositions ont des niveaux de certitude variables. "
        r"Les hypothèses et les formes à vérifier sont explicitement signalées.}",
        ""
    ]
    lettre_courante = None
    for e in entrees:
        terme = e["terme"]
        lettre = cle_tri(terme)[0].upper()
        if lettre != lettre_courante:
            lignes += [rf"\subsection*{{{lettre}}}", ""]
            lettre_courante = lettre
        lignes.append(r"\noindent\textbf{" + echapper(terme) + "}")
        origine = e.get("origine_proposee", "").strip()
        lignes.append(" — " + (echapper(origine) if origine else "Étymologie non établie à ce stade."))
        remarque = e.get("remarque", "").strip()
        if remarque:
            lignes.append(r"\\\textit{Remarque :} " + echapper(remarque))
        chaps = e.get("chapitres") or []
        if chaps:
            lignes.append(r"\\\textit{Chapitre(s) :} " + ", ".join(map(str, chaps)) + ".")
        lignes.append(r"\\\textit{État :} " + echapper(e.get("statut","").replace("_"," ")) +
                      rf" ; niveau de confiance : {e.get('niveau_confiance',0)}/5.\par")
        lignes.append("")
    SORTIE.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(f"{len(entrees)} entrées générées dans {SORTIE.name}")

if __name__ == "__main__":
    generer()
