"""
Passerelle sécurisée entre l'application Streamlit et la base MySQL `gen_erasmus`.

Ce module centralise :
- la création des connexions à partir des variables d'environnement ;
- les lectures paramétrées (`fetch_all`, `fetch_one`) ;
- les écritures transactionnelles (`execute_query`) ;
- l'appel des procédures stockées (`call_procedure`).

Toutes les requêtes utilisent des paramètres (`%s`) : aucune valeur fournie par
l'utilisateur n'est concaténée directement dans le SQL.
"""

from __future__ import annotations

import os
from typing import Any

import mysql.connector
from dotenv import load_dotenv
from mysql.connector import Error
from mysql.connector.connection import MySQLConnection


def get_connection() -> MySQLConnection:
    """
    Crée et retourne une nouvelle connexion MySQL.

    Les paramètres sont lus depuis les variables d'environnement (fichier `.env`
    en secours local) avec des valeurs par défaut adaptées à Docker Compose.

    Returns:
        MySQLConnection: Connexion MySQL ouverte, en mode transactionnel
        (`autocommit=False`).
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


def fetch_all(
    query: str,
    params: tuple | list | None = None,
) -> list[dict]:
    """
    Exécute une requête SELECT et retourne toutes les lignes trouvées.

    Args:
        query: Requête SQL paramétrée avec des marqueurs `%s`.
        params: Valeurs associées aux marqueurs de la requête.

    Returns:
        list[dict]: Liste de dictionnaires, vide si aucune ligne n'est trouvée.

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


def fetch_one(
    query: str,
    params: tuple | list | None = None,
) -> dict | None:
    """
    Exécute une requête SELECT et retourne au plus une ligne.

    Args:
        query: Requête SQL paramétrée avec des marqueurs `%s`.
        params: Valeurs associées aux marqueurs de la requête.

    Returns:
        dict | None: Le premier résultat sous forme de dictionnaire, ou `None`
        si aucun résultat n'est trouvé.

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


def execute_query(
    query: str,
    params: tuple | list | None = None,
) -> tuple[bool, int | str]:
    """
    Exécute une requête d'écriture (INSERT, UPDATE) dans une transaction.

    En cas de succès, la transaction est validée avec `commit()`. Si l'erreur
    est levée par un trigger MySQL (RG1, RG11, RG13, RG14, RG15, RG16, RG17,
    etc.), son message est retourné tel quel pour affichage dans Streamlit.

    Args:
        query: Requête SQL d'écriture paramétrée avec des marqueurs `%s`.
        params: Valeurs associées aux marqueurs de la requête.

    Returns:
        tuple[bool, int | str]:
        - `(True, lastrowid)` si un identifiant a été généré ;
        - `(True, message)` sinon ;
        - `(False, message_erreur)` en cas d'échec.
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


def call_procedure(
    proc_name: str,
    args: tuple | list = (),
) -> tuple[bool, list[dict] | str]:
    """
    Appelle une procédure stockée MySQL et valide la transaction.

    Les procédures transactionnelles de `gen_erasmus` gèrent elles-mêmes leur
    `START TRANSACTION` / `COMMIT` / `ROLLBACK`. Le `commit()` effectué ici
    finalise l'appel côté client.

    Args:
        proc_name: Nom de la procédure stockée.
        args: Arguments d'entrée de la procédure.

    Returns:
        tuple[bool, list[dict] | str]:
        - `(True, resultats)` si la procédure retourne des lignes ;
        - `(True, message)` si elle n'en retourne aucune ;
        - `(False, message_erreur)` en cas d'échec.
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
