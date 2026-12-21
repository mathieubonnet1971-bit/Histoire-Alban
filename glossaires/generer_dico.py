
from pathlib import Path
import yaml


# --------------------------------------------------
# Fichiers
# --------------------------------------------------

DOSSIER = Path(__file__).parent

FICHIER_YAML = DOSSIER / "glossaire_occitan_francais.yaml"
FICHIER_TEX = DOSSIER / "glossaire_occitan_francais.tex"


# --------------------------------------------------
# Échappement LaTeX
# --------------------------------------------------

def latex_escape(texte):
    if texte is None:
        return ""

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

    return "".join(remplacements.get(c, c) for c in str(texte))


# --------------------------------------------------
# Lecture du YAML
# --------------------------------------------------

def charger_glossaire():
    with FICHIER_YAML.open("r", encoding="utf-8") as fichier:
        donnees = yaml.safe_load(fichier)

    if not isinstance(donnees, dict):
        raise ValueError("La structure YAML doit être un dictionnaire.")

    entrees = donnees.get("entrees", [])

    if not isinstance(entrees, list):
        raise ValueError("La rubrique 'entrees' doit être une liste.")

    return entrees


# --------------------------------------------------
# Génération du fichier LaTeX
# --------------------------------------------------

def generer_tex(entrees):

    lignes = [
    "% Dictionnaire occitan-français",
    "% Fichier généré automatiquement depuis le YAML",
    "",
    r"\clearpage",
    r"\section*{Dictionnaire occitan -- français}",
    r"\addcontentsline{toc}{section}{Dictionnaire occitan -- français}",
    "",
    r"\begin{description}",
    ""
]

    # Tri alphabétique
    entrees = sorted(
        entrees,
        key=lambda e: str(e.get("terme", "")).casefold()
    )

    nombre = 0

    for entree in entrees:

        terme = str(entree.get("terme", "")).strip()
        traduction = str(entree.get("traduction", "")).strip()
        expression = str(entree.get("expression", "")).strip()
        commentaire = str(entree.get("commentaire", "")).strip()

        if not terme or not traduction:
            print(f"Entrée ignorée : {terme or entree}")
            continue

        # Terme et traduction
        ligne = (
            rf"\item[\textbf{{{latex_escape(terme)}}}] "
            f"{latex_escape(traduction)}"
        )
        lignes.append(ligne)

        # Expression ou exemple d'emploi
        if expression:
            lignes.append(
                r"\par\smallskip\textit{Expression : }"
                + latex_escape(expression)
            )

        # Commentaire
        if commentaire:
            lignes.append(
                r"\par\smallskip\textit{"
                + latex_escape(commentaire)
                + "}"
            )

        lignes.append("")
        nombre += 1

    lignes.extend([
        r"\end{description}",
        ""
    ])

    return "\n".join(lignes), nombre


# --------------------------------------------------
# Programme principal
# --------------------------------------------------

def main():

    if not FICHIER_YAML.exists():
        raise FileNotFoundError(
            f"Fichier YAML introuvable : {FICHIER_YAML}"
        )

    entrees = charger_glossaire()
    contenu, nombre = generer_tex(entrees)

    FICHIER_TEX.write_text(contenu, encoding="utf-8")

    print("-----------------------------------")
    print("Génération du glossaire terminée")
    print("-----------------------------------")
    print(f"Entrées dans le YAML : {len(entrees)}")
    print(f"Entrées générées     : {nombre}")
    print(f"Fichier créé         : {FICHIER_TEX}")


if __name__ == "__main__":
    main()
