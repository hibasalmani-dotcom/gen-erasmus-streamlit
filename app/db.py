"""
Passerelle sécurisée entre l'application Streamlit et la base MySQL `gen_erasmus`.

Ce module centralise :
- la création des connexions à partir des variables d'environnement ;
- les lectures paramétrées (`fetch_all`, `fetch_one`) ;
- les écritures transactionnelles (`execute_query`) ;
- l'appel des procédures stockées (`call_procedure`).

Toutes les requêtes utilisent des paramètres (`%s`) : aucune valeur fournie par
l'utilisateur n'est concaténée directement dans le SQL.

============================================================================
RÉCAPITULATIF DES IMPORTS ET DES APPELS
============================================================================

Depuis n'importe quelle page Streamlit (`app/pages/...`) :

    from db import fetch_all, fetch_one, execute_query, call_procedure

1) get_connection() — usage interne uniquement

    conn = get_connection()
    try:
        ...
    finally:
        conn.close()

    Ne jamais l'appeler directement depuis une page Streamlit : utiliser les
    fonctions publiques ci-dessous, qui ferment automatiquement la connexion.

2) fetch_all(query, params) — plusieurs lignes

    offres = fetch_all(
        "SELECT * FROM OFFRE_MOBILITE WHERE places >= %s ORDER BY date_debut",
        (2,),
    )

3) fetch_one(query, params) — une seule ligne

    utilisateur = fetch_one(
        "SELECT * FROM UTILISATEUR WHERE email = %s",
        (email,),
    )

4) execute_query(query, params) — INSERT / UPDATE simple

    ok, resultat = execute_query(
        "INSERT INTO CANDIDATURE (id_etudiant, id_offre) VALUES (%s, %s)",
        (id_etudiant, id_offre),
    )
    if not ok:
        st.error(resultat)  # ex. message RG1, RG14 ou RG17

5) call_procedure(proc_name, args) — procédure transactionnelle

    ok, resultat = call_procedure(
        "sp_statuer_candidature",
        (id_candidature, id_responsable, "ACCEPTEE", "Dossier validé"),
    )
    if not ok:
        st.error(resultat)

============================================================================
RÉPARTITION DES USAGES PAR MEMBRE
============================================================================
- Membre 2 (Sécurité)   : `fetch_one` pour l'authentification et le rôle.
- Membre 3 (Étudiant)   : `fetch_all`, `fetch_one`, `execute_query` et
                          `call_procedure` (`sp_remplacer_document`).
- Membre 4 (Responsable): `fetch_all`, `fetch_one`, `execute_query` et
                          `call_procedure` (`sp_prendre_en_charge_candidature`,
                          `sp_statuer_candidature`).
- Membre 5 (Admin)      : `fetch_all`, `fetch_one` et `execute_query` pour les
                          tableaux de bord, statistiques et gestions.
- `get_connection`      : interne au module, pour tous les membres indirectement.
"""

from __future__ import annotations

import os
from typing import Any

import mysql.connector
from dotenv import load_dotenv
from mysql.connector import Error
from mysql.connector.connection import MySQLConnection


# ============================================================================
# SECTION 1 — CONNEXION MYSQL
# ============================================================================

# ----------------------------------------------------------------------------
# get_connection — ouverture d'une connexion brute
# ----------------------------------------------------------------------------
def get_connection() -> MySQLConnection:
    """
    Ouvre une connexion brute à MySQL 8.0 (`utf8mb4`, `autocommit=False`).

    Rôle exact :
        - charge le fichier `.env` local via `load_dotenv()` (en secours) ;
        - lit `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` et `DB_PASSWORD` avec
          `os.getenv` et des valeurs par défaut adaptées à Docker Compose ;
        - ouvre une connexion MySQL encodée en `utf8mb4` et non auto-commit.

    Retourne :
        MySQLConnection: une connexion ouverte. L'appelant doit la fermer dans
        un bloc `finally` après usage.

    Usage équipe :
        Fonction strictement interne à `db.py`. Elle est utilisée uniquement
        par `fetch_all`, `fetch_one`, `execute_query` et `call_procedure`.
        Aucun membre ne doit l'appeler directement depuis une page Streamlit :
        les fonctions publiques ferment elles-mêmes le curseur et la connexion.
    """
    load_dotenv()

    host = os.getenv("DB_HOST", "db")
    port = int(os.getenv("DB_PORT", "3306"))
    database = os.getenv("DB_NAME", "gen_erasmus")
    user = os.getenv("DB_USER", "erasmus_user")
    password = os.getenv("DB_PASSWORD", "erasmus_pass_2026")

    return mysql.connector.connect(
        host=host,
        port=port,
        database=database,
        user=user,
        password=password,
        charset="utf8mb4",
        collation="utf8mb4_unicode_ci",
        autocommit=False,
    )


# ============================================================================
# SECTION 2 — LECTURES PARAMÉTRÉES (SELECT)
# ============================================================================

# ----------------------------------------------------------------------------
# fetch_all — lecture de plusieurs lignes
# ----------------------------------------------------------------------------
def fetch_all(
    query: str,
    params: tuple | list | None = None,
) -> list[dict]:
    """
    Exécute un `SELECT` retournant plusieurs lignes (`list[dict]`).

    Rôle exact :
        - exécute la requête avec un curseur `dictionary=True` ;
        - utilise uniquement des marqueurs `%s` (aucune concaténation SQL) ;
        - ferme systématiquement le curseur et la connexion dans `finally`.

    Args:
        query: Requête SQL `SELECT` paramétrée avec des marqueurs `%s`.
        params: Valeurs associées aux marqueurs de la requête.

    Retourne :
        list[dict]: liste de dictionnaires, vide (`[]`) si aucun résultat.

    Usage équipe :
        - Membre 3 : listes des offres et des candidatures ;
        - Membre 4 : dossiers du partenaire et mobilités ;
        - Membre 5 : tableaux de bord, statistiques, listes des utilisateurs
          et des établissements.

    Raises:
        mysql.connector.Error: En cas d'erreur SQL, l'exception est propagée.
    """
    conn: MySQLConnection | None = None
    cursor: Any = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        rows = cursor.fetchall()
        return list(rows) if rows else []
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()


# ----------------------------------------------------------------------------
# fetch_one — lecture d'une seule ligne
# ----------------------------------------------------------------------------
def fetch_one(
    query: str,
    params: tuple | list | None = None,
) -> dict | None:
    """
    Exécute un `SELECT` retournant au plus une ligne (`dict | None`).

    Rôle exact :
        - exécute la requête avec un curseur `dictionary=True` ;
        - lit une seule ligne via `fetchone()` ;
        - ferme proprement le curseur et la connexion dans `finally`.

    Args:
        query: Requête SQL `SELECT` paramétrée avec des marqueurs `%s`.
        params: Valeurs associées aux marqueurs de la requête.

    Retourne :
        dict | None: le premier résultat sous forme de dictionnaire, ou `None`
        si aucun résultat n'est trouvé.

    Usage équipe :
        - Membre 2 : vérification des identifiants et détection du rôle à la
          connexion ;
        - Membre 3 : récupération des détails d'une offre ou d'un profil ;
        - Membre 4 : récupération d'un dossier ou d'un profil partenaire ;
        - Membre 5 : récupération d'un utilisateur, d'un établissement ou d'une
          offre à modifier.

    Raises:
        mysql.connector.Error: En cas d'erreur SQL, l'exception est propagée.
    """
    conn: MySQLConnection | None = None
    cursor: Any = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        return cursor.fetchone()
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()


# ============================================================================
# SECTION 3 — ÉCRITURES SIMPLES (INSERT / UPDATE)
# ============================================================================

# ----------------------------------------------------------------------------
# execute_query — écriture atomique et remontée des erreurs métier
# ----------------------------------------------------------------------------
def execute_query(
    query: str,
    params: tuple | list | None = None,
) -> tuple[bool, int | str]:
    """
    Exécute un `INSERT` ou `UPDATE` simple avec `commit()` automatique.

    Rôle exact :
        - exécute une requête d'écriture paramétrée (`%s`) ;
        - valide la transaction avec `conn.commit()` en cas de succès ;
        - intercepte `mysql.connector.Error`, effectue un `conn.rollback()` et
          retourne le message métier des 24 triggers (`RG1`–`RG19`) afin que
          Streamlit puisse l'afficher proprement (ex. RG1, RG11, RG13, RG14,
          RG15, RG16, RG17) ;
        - ferme le curseur et la connexion dans `finally`.

    Args:
        query: Requête SQL d'écriture paramétrée avec des marqueurs `%s`.
        params: Valeurs associées aux marqueurs de la requête.

    Retourne :
        tuple[bool, int | str]:
        - `(True, lastrowid)` si un identifiant a été généré (`lastrowid > 0`) ;
        - `(True, "Opération effectuée avec succès.")` sinon ;
        - `(False, message_erreur)` en cas d'échec ou de rejet par un trigger.

    Usage équipe :
        - Membre 3 : dépôt d'une candidature ou d'un premier document, mise à
          jour du profil étudiant ;
        - Membre 4 : validation/refus d'un document, création ou mise à jour
          d'une mobilité ;
        - Membre 5 : gestion des établissements, des offres, des comptes et des
          affectations.

        Pour les opérations multi-étapes verrouillées (décision finale,
        remplacement de document, prise en charge), utiliser `call_procedure`.
    """
    conn: MySQLConnection | None = None
    cursor: Any = None

    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        conn.commit()

        lastrowid = cursor.lastrowid
        if lastrowid is not None and lastrowid > 0:
            return True, int(lastrowid)

        return True, "Opération effectuée avec succès."

    except Error as err:
        if conn is not None:
            conn.rollback()
        return False, err.msg

    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()


# ============================================================================
# SECTION 4 — PROCÉDURES STOCKÉES TRANSACTIONNELLES
# ============================================================================

# ----------------------------------------------------------------------------
# call_procedure — exécution d'une procédure atomique
# ----------------------------------------------------------------------------
def call_procedure(
    proc_name: str,
    args: tuple | list = (),
) -> tuple[bool, list[dict] | str]:
    """
    Exécute une procédure stockée transactionnelle atomique.

    Rôle exact :
        - appelle la procédure via `cursor.callproc(proc_name, args)` ;
        - valide l'appel avec `conn.commit()` (le `START TRANSACTION`,
          `COMMIT` et `ROLLBACK` métier sont gérés côté SGBD) ;
        - récupère les éventuels jeux de résultats avec `stored_results()` et
          les convertit en liste de dictionnaires ;
        - intercepte `mysql.connector.Error`, effectue un `conn.rollback()` et
          retourne le message d'erreur du SGBD ou du trigger ;
        - ferme le curseur et la connexion dans `finally`.

    Args:
        proc_name: Nom de la procédure stockée MySQL.
        args: Arguments d'entrée de la procédure.

    Retourne :
        tuple[bool, list[dict] | str]:
        - `(True, resultats)` si la procédure retourne des lignes ;
        - `(True, "Procédure exécutée avec succès.")` sinon ;
        - `(False, message_erreur)` en cas d'échec.

    Usage équipe :
        - Membre 3 : remplacement atomique d'un document refusé via
          `sp_remplacer_document` ;
        - Membre 4 : prise en charge d'une candidature via
          `sp_prendre_en_charge_candidature` et décision finale verrouillée via
          `sp_statuer_candidature`.
    """
    conn: MySQLConnection | None = None
    cursor: Any = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.callproc(proc_name, args)
        conn.commit()

        results: list[dict] = []
        for result_cursor in cursor.stored_results():
            if result_cursor.description:
                rows = result_cursor.fetchall()
                if rows:
                    results.extend(rows)
            result_cursor.close()

        if results:
            return True, results

        return True, "Procédure exécutée avec succès."

    except Error as err:
        if conn is not None:
            conn.rollback()
        return False, err.msg

    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()
