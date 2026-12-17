"""Téléchargement sécurisé des pièces justificatives (module technique partagé).

Ce module regroupe tout ce qu'il faut pour qu'un bouton `st.download_button` serve
un vrai fichier PDF, quel que soit l'environnement (Streamlit en local ou Docker) :

1. Emplacement du stockage : `UPLOAD_DIR` (variable déjà déclarée dans
   docker-compose.yml) ou, à défaut, `secure_uploads/` à la racine du projet.
   Le dossier est créé s'il manque.
2. Chemins : la base stocke des chemins relatifs (`secure_uploads/cand_3/xxx.pdf`).
   `chemin_physique` les traduit en chemin réel et refuse tout chemin absolu ou
   toute sortie du dossier sécurisé (`../`).
3. Autorisations : `preparer_telechargement` relit en base, à chaque appel, que
   le demandeur est actif ET qu'il a le droit de voir la pièce :
      - étudiant : uniquement les pièces de ses propres candidatures ;
      - responsable : uniquement les pièces des offres du partenaire qui lui est
        affecté (RG11) ;
      - administrateur : aucun accès aux pièces (RG18, consultation seulement).
4. Validité : seul un fichier commençant par la signature `%PDF-` est servi.
5. Pièces de démonstration : les 5 documents cités par
   `database/02_donnees_et_tests.sql` sont livrés dans `secure_uploads/`. S'ils
   manquent (volume vidé, image lancée sans le dossier, etc.), ils sont régénérés
   à partir des données de la base. Ils sont marqués « pièce de démonstration,
   sans valeur officielle » et ne contiennent que des informations déjà présentes
   dans la base (aucune note, expérience ou coordonnée inventée).
   Une pièce déposée par un étudiant n'est JAMAIS fabriquée : si son fichier
   manque, le bouton affiche « Document indisponible ».

Usage depuis une page :
    from telechargements import preparer_telechargement
    fichier = preparer_telechargement(user, id_document)
    if fichier:
        contenu, nom = fichier
        st.download_button("PDF", data=contenu, file_name=nom, mime="application/pdf", ...)
"""
from __future__ import annotations

import io
import os
import re
import tempfile
import unicodedata
from datetime import date, datetime
from pathlib import Path, PurePosixPath

from db import fetch_one

# ============================================================================
# 1. EMPLACEMENTS
# ============================================================================
RACINE_PROJET = Path(__file__).resolve().parents[1]          # /app dans le conteneur
PREFIXE_BD = "secure_uploads"                                 # préfixe des chemins stockés en base
SIGNATURE_PDF = b"%PDF-"


def _dossier_uploads() -> Path:
    """UPLOAD_DIR si défini (Docker), sinon <racine>/secure_uploads ; créé au besoin."""
    valeur = (os.getenv("UPLOAD_DIR") or "").strip()
    dossier = Path(valeur) if valeur else RACINE_PROJET / PREFIXE_BD
    if not dossier.is_absolute():
        dossier = RACINE_PROJET / dossier
    try:
        dossier.mkdir(parents=True, exist_ok=True)
    except OSError:
        pass  # dossier en lecture seule : les lectures restent possibles
    return dossier.resolve()


DOSSIER_UPLOADS = _dossier_uploads()

# Pièces du jeu de démonstration (database/02_donnees_et_tests.sql), seules pièces
# que l'application a le droit de régénérer.
DOCUMENTS_DEMONSTRATION = frozenset({
    "secure_uploads/cand1_sara_cv.pdf",
    "secure_uploads/cand1_sara_lm.pdf",
    "secure_uploads/cand2_youssef_cv.pdf",
    "secure_uploads/cand2_youssef_lm.pdf",
    "secure_uploads/cand3_aya_releve.pdf",
})


def chemin_physique(chemin_bd: str | None) -> Path | None:
    """Chemin réel d'une pièce à partir de la valeur stockée en base, ou None si refusé.

    Accepte « secure_uploads/… » (format de la base) ; refuse les chemins absolus,
    les lecteurs Windows et toute sortie du dossier sécurisé.
    """
    if not chemin_bd or not str(chemin_bd).strip():
        return None
    brut = str(chemin_bd).strip().replace("\\", "/")
    if brut.startswith("/") or re.match(r"^[A-Za-z]:", brut):
        return None
    parties = list(PurePosixPath(brut).parts)
    if parties and parties[0] == PREFIXE_BD:
        parties = parties[1:]
    if not parties:
        return None
    complet = DOSSIER_UPLOADS.joinpath(*parties).resolve()
    try:
        complet.relative_to(DOSSIER_UPLOADS)
    except ValueError:
        return None
    return complet


def _lire_pdf(chemin: Path) -> bytes | None:
    """Contenu du fichier s'il existe et porte la signature PDF, sinon None."""
    try:
        if not chemin.is_file():
            return None
        contenu = chemin.read_bytes()
    except OSError:
        return None
    return contenu if contenu.startswith(SIGNATURE_PDF) else None


def _ecrire_atomique(chemin: Path, contenu: bytes) -> None:
    """Écrit via un fichier temporaire puis renomme : jamais de PDF à moitié écrit."""
    chemin.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=chemin.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(contenu)
        os.chmod(tmp, 0o644)                          # mkstemp crée en 600 : droits usuels d'un PDF
        os.replace(tmp, chemin)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


# ============================================================================
# 2. AUTORISATIONS ET CONTEXTE DU DOCUMENT (relus en base à chaque appel)
# ============================================================================
_SQL_DOCUMENT_AUTORISE = """
    SELECT d.id_document, d.type_document, d.chemin, d.date_depot_document, d.statut_verification,
           c.id_candidature, c.date_depot, c.statut_candidature,
           u.prenom, u.nom, u.email, et.filiere, et.niveau,
           eo.nom_etablissement AS etablissement_origine,
           o.titre, o.date_debut, o.date_fin,
           ea.nom_etablissement AS etablissement_accueil, ea.ville, ea.pays
    FROM DOCUMENT d
    JOIN CANDIDATURE c              ON c.id_candidature = d.id_candidature
    JOIN ETUDIANT et                ON et.id_utilisateur = c.id_etudiant
    JOIN UTILISATEUR u              ON u.id_utilisateur = c.id_etudiant
    JOIN ETABLISSEMENT eo           ON eo.id_etablissement = et.id_etablissement_origine
    JOIN OFFRE_MOBILITE o           ON o.id_offre = c.id_offre
    JOIN ETABLISSEMENT ea           ON ea.id_etablissement = o.id_etablissement_accueil
    JOIN ETABLISSEMENT_PARTENAIRE ep ON ep.id_etablissement = o.id_etablissement_accueil
    JOIN UTILISATEUR demandeur      ON demandeur.id_utilisateur = %s AND demandeur.actif = TRUE
    WHERE d.id_document = %s
      AND (c.id_etudiant = demandeur.id_utilisateur          -- étudiant : ses propres dossiers
           OR ep.id_responsable = demandeur.id_utilisateur)  -- responsable : son partenaire (RG11)
"""


def document_autorise(user: dict | None, id_document: int) -> dict | None:
    """Ligne DOCUMENT + contexte si `user` peut la télécharger, sinon None (RG11, RG18)."""
    if not user or user.get("role") not in ("ETUDIANT", "RESPONSABLE"):
        return None
    try:
        return fetch_one(_SQL_DOCUMENT_AUTORISE, (int(user["id_utilisateur"]), int(id_document)))
    except Exception:
        return None


# ============================================================================
# 3. NOM DU FICHIER TÉLÉCHARGÉ
# ============================================================================
def _ascii(texte) -> str:
    t = unicodedata.normalize("NFKD", str(texte or "")).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "-", t).strip("-") or "document"


def nom_telechargement(doc: dict) -> str:
    """Ex. : GEN-Erasmus_dossier-2_CV_Youssef-Alami_piece-3.pdf (ASCII, sans espace)."""
    return (f"GEN-Erasmus_dossier-{doc['id_candidature']}_{_ascii(doc['type_document'])}_"
            f"{_ascii(doc['prenom'])}-{_ascii(doc['nom'])}_piece-{doc['id_document']}.pdf")


# ============================================================================
# 4. PIÈCES DE DÉMONSTRATION GÉNÉRÉES DEPUIS LA BASE (aucune donnée inventée)
# ============================================================================
TITRES_PIECE = {
    "CV": "Curriculum vitae",
    "LETTRE": "Lettre de motivation", "Lettre de motivation": "Lettre de motivation",
    "RELEVE": "Relevé de notes", "Relevé de notes": "Relevé de notes",
}
CONTENU_ABSENT = {
    "Curriculum vitae": "Aucune expérience, compétence, coordonnée ni information personnelle "
                        "n'a été inventée : seul l'étudiant(e) peut fournir son CV.",
    "Lettre de motivation": "Aucun texte de motivation n'a été rédigé au nom de l'étudiant(e) : "
                            "seul l'étudiant(e) peut fournir sa lettre.",
    "Relevé de notes": "Aucune note, moyenne ni mention n'est indiquée : un relevé de notes officiel "
                       "est délivré, signé et cacheté par l'établissement d'origine.",
}
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]


def _date_fr(v) -> str:
    if isinstance(v, datetime):
        v = v.date()
    if isinstance(v, date):
        return f"{v.day} {MOIS[v.month - 1]} {v.year}"
    return "—"


def generer_piece_demonstration(doc: dict) -> bytes:
    """PDF « pièce de démonstration » construit uniquement avec les données de la base."""
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    from xml.sax.saxutils import escape

    saphir, royal = colors.HexColor("#011245"), colors.HexColor("#254BCF")
    pastel, filet = colors.HexColor("#E8EEFF"), colors.HexColor("#E3E8F3")
    texte2, texte3 = colors.HexColor("#4A5368"), colors.HexColor("#6B7389")
    ambre, ambre_pale = colors.HexColor("#93580A"), colors.HexColor("#FFF3DC")

    titre_piece = TITRES_PIECE.get(doc["type_document"], str(doc["type_document"]))
    genere_le = _date_fr(date.today())
    largeur, hauteur = A4

    def fond(canvas, _doc):
        canvas.saveState()
        canvas.setFillColor(saphir)                                   # bandeau de la charte
        canvas.rect(0, hauteur - 2.4 * cm, largeur, 2.4 * cm, stroke=0, fill=1)
        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica-Bold", 17)
        canvas.drawString(2 * cm, hauteur - 1.45 * cm, "GEN")
        canvas.setFillColor(colors.HexColor("#8EA2DA"))
        canvas.setFont("Helvetica", 17)
        canvas.drawString(2 * cm + canvas.stringWidth("GEN ", "Helvetica-Bold", 17), hauteur - 1.45 * cm, "Erasmus")
        canvas.setFont("Helvetica", 9)
        canvas.setFillColor(colors.HexColor("#C3CDEB"))
        canvas.drawRightString(largeur - 2 * cm, hauteur - 1.3 * cm, "Prototype académique · ENSA Kénitra")
        canvas.drawRightString(largeur - 2 * cm, hauteur - 1.75 * cm, "Gestion des mobilités internationales")
        canvas.setFillColor(colors.HexColor("#EEF1F7"))                # filigrane
        canvas.setFont("Helvetica-Bold", 64)
        canvas.translate(largeur / 2, hauteur / 2 - 2 * cm)
        canvas.rotate(35)
        canvas.drawCentredString(0, 0, "DÉMONSTRATION")
        canvas.restoreState()
        canvas.saveState()                                             # pied de page
        canvas.setStrokeColor(filet)
        canvas.line(2 * cm, 2.1 * cm, largeur - 2 * cm, 2.1 * cm)
        canvas.setFont("Helvetica", 7.8)
        canvas.setFillColor(texte3)
        canvas.drawString(2 * cm, 1.6 * cm, f"Document généré automatiquement par GEN Erasmus le {genere_le}, "
                                            "à partir de la base de démonstration.")
        canvas.drawString(2 * cm, 1.2 * cm, "Sans cachet ni signature : ce document n'atteste rien et n'a aucune "
                                            "valeur officielle.")
        canvas.drawRightString(largeur - 2 * cm, 1.2 * cm, f"Page {_doc.page}")
        canvas.restoreState()

    st_titre = ParagraphStyle("titre", fontName="Helvetica-Bold", fontSize=22, leading=27, textColor=saphir)
    st_sous = ParagraphStyle("sous", fontName="Helvetica", fontSize=10.5, leading=15, textColor=texte2)
    st_h = ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=12, leading=16, textColor=saphir,
                          spaceBefore=6, spaceAfter=6)
    st_corps = ParagraphStyle("corps", fontName="Helvetica", fontSize=10, leading=15, textColor=texte2)
    st_lib = ParagraphStyle("lib", fontName="Helvetica", fontSize=9, leading=12, textColor=texte3)
    st_val = ParagraphStyle("val", fontName="Helvetica-Bold", fontSize=9.6, leading=13, textColor=saphir)
    st_alerte = ParagraphStyle("alerte", fontName="Helvetica-Bold", fontSize=10.5, leading=14,
                               textColor=ambre, alignment=TA_CENTER)
    st_alerte_txt = ParagraphStyle("alerte_txt", parent=st_corps, fontSize=9, leading=13,
                                   textColor=colors.HexColor("#774706"), alignment=TA_CENTER)

    def p(texte, style):
        return Paragraph(escape(str(texte if texte is not None else "—")), style)

    alerte = Table([[p("PIÈCE DE DÉMONSTRATION — SANS VALEUR OFFICIELLE", st_alerte)],
                    [p("Ce fichier tient lieu de la pièce citée par le jeu de données de test du projet. "
                       "Il permet de vérifier le téléchargement ; il ne remplace pas le document réel.",
                       st_alerte_txt)]],
                   colWidths=[largeur - 4 * cm])
    alerte.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), ambre_pale),
        ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#F1D7A6")),
        ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))

    lignes = [
        ("Candidat(e)", f"{doc['prenom']} {doc['nom']}"),
        ("Adresse e-mail du compte", doc["email"]),
        ("Établissement d'origine", doc["etablissement_origine"]),
        ("Filière et niveau", f"{doc['filiere']}, {doc['niveau']}"),
        ("Offre visée", doc["titre"]),
        ("Établissement d'accueil", f"{doc['etablissement_accueil']} ({doc['ville']}, {doc['pays']})"),
        ("Période de l'offre", f"du {_date_fr(doc['date_debut'])} au {_date_fr(doc['date_fin'])}"),
        ("Dossier de candidature", f"n° {doc['id_candidature']}, déposé le {_date_fr(doc['date_depot'])}"),
        ("Pièce", f"n° {doc['id_document']} : {titre_piece}, déposée le {_date_fr(doc['date_depot_document'])}"),
        ("Chemin de stockage", doc["chemin"]),
    ]
    tableau = Table([[p(l, st_lib), p(v, st_val)] for l, v in lignes], colWidths=[4.6 * cm, largeur - 8.6 * cm])
    tableau.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F7F9FE")),
        ("BOX", (0, 0), (-1, -1), 0.6, filet), ("INNERGRID", (0, 0), (-1, -1), 0.6, filet),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]))

    note = Table([[p("Contenu volontairement absent. " + CONTENU_ABSENT.get(
        titre_piece, "Aucune information n'a été inventée."), st_corps)]], colWidths=[largeur - 4 * cm])
    note.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), pastel), ("LINEBEFORE", (0, 0), (0, -1), 3, royal),
        ("TOPPADDING", (0, 0), (-1, -1), 9), ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
    ]))

    histoire = [
        p(titre_piece, st_titre),
        p(f"Pièce justificative n° {doc['id_document']} du dossier de candidature n° {doc['id_candidature']}",
          st_sous),
        Spacer(1, 14), alerte, Spacer(1, 18),
        p("Rattachement au dossier", st_h),
        p("Informations reprises telles quelles de la base GEN Erasmus (tables UTILISATEUR, ETUDIANT, "
          "CANDIDATURE, OFFRE_MOBILITE, DOCUMENT) à la date de génération. Le statut de vérification "
          "à jour figure dans l'application.", st_corps),
        Spacer(1, 8), tableau, Spacer(1, 18),
        p("Contenu de la pièce", st_h), note, Spacer(1, 12),
        p("Pour un dossier réel, l'étudiant(e) dépose son propre PDF depuis « Mes dossiers », onglet "
          "« Pièces justificatives » ; le responsable du partenaire le télécharge depuis la page « Candidatures ».",
          st_corps),
    ]

    tampon = io.BytesIO()
    SimpleDocTemplate(
        tampon, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=3.4 * cm, bottomMargin=2.8 * cm,
        title=f"{titre_piece} (démonstration) - dossier {doc['id_candidature']}",
        author="GEN Erasmus - prototype académique", subject="Pièce de démonstration sans valeur officielle",
        creator="GEN Erasmus",
    ).build(histoire, onFirstPage=fond, onLaterPages=fond)
    return tampon.getvalue()


def _contenu(doc: dict) -> bytes | None:
    """Fichier stocké s'il est valide ; pièce de démonstration régénérée si elle manque."""
    chemin = chemin_physique(doc.get("chemin"))
    if chemin is None:
        return None
    contenu = _lire_pdf(chemin)
    if contenu is not None:
        return contenu
    if str(doc.get("chemin", "")).replace("\\", "/") not in DOCUMENTS_DEMONSTRATION:
        return None                                   # pièce d'étudiant : jamais fabriquée
    try:
        contenu = generer_piece_demonstration(doc)
    except Exception:                                 # ex. reportlab absent : image à reconstruire
        return None
    try:
        _ecrire_atomique(chemin, contenu)             # conservée pour les téléchargements suivants
    except OSError:
        pass
    return contenu


# ============================================================================
# 5. POINT D'ENTRÉE POUR LES PAGES
# ============================================================================
def preparer_telechargement(user: dict | None, id_document: int) -> tuple[bytes, str] | None:
    """(contenu PDF, nom de fichier) si l'utilisateur y a droit et que le fichier est valide, sinon None."""
    doc = document_autorise(user, id_document)
    if doc is None:
        return None
    contenu = _contenu(doc)
    if contenu is None:
        return None
    return contenu, nom_telechargement(doc)
