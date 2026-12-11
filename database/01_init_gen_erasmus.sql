-- ============================================================================
-- PROJET GEN ERASMUS - SCRIPT SQL COMPLET (MPD MYSQL 8.0.16+)
-- ENSA Kénitra - Module Bases de données (2026-2027) - Groupe G1, Équipe 1
-- ============================================================================

DROP DATABASE IF EXISTS gen_erasmus;
CREATE DATABASE gen_erasmus
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE gen_erasmus;

-- ============================================================================
-- 1. CRÉATION DES 14 TABLES (ORDRE TOPOLOGIQUE + CONTRAINTES LOCALES)
-- ============================================================================

-- 1.1 UTILISATEUR (sur-type des profils)
CREATE TABLE UTILISATEUR (
    id_utilisateur      INT             NOT NULL AUTO_INCREMENT,
    nom                 VARCHAR(80)     NOT NULL,
    prenom              VARCHAR(80)     NOT NULL,
    email               VARCHAR(150)    NOT NULL,
    mot_de_passe_hache  VARCHAR(255)    NOT NULL,
    actif               BOOLEAN         NOT NULL DEFAULT TRUE,
    PRIMARY KEY (id_utilisateur),
    CONSTRAINT uq_utilisateur_email UNIQUE (email) -- RG19 (insensible à la casse via utf8mb4_unicode_ci)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 1.2 ETABLISSEMENT (sur-type des établissements)
CREATE TABLE ETABLISSEMENT (
    id_etablissement    INT             NOT NULL AUTO_INCREMENT,
    nom_etablissement   VARCHAR(150)    NOT NULL,
    ville               VARCHAR(100)    NOT NULL,
    pays                VARCHAR(100)    NOT NULL,
    PRIMARY KEY (id_etablissement),
    CONSTRAINT uq_etablissement_triplet UNIQUE (nom_etablissement, ville, pays) -- RG19
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 1.3 ETABLISSEMENT_ORIGINE (sous-type exclusif d'ETABLISSEMENT)
CREATE TABLE ETABLISSEMENT_ORIGINE (
    id_etablissement    INT             NOT NULL,
    PRIMARY KEY (id_etablissement),
    CONSTRAINT fk_etab_orig_etab
        FOREIGN KEY (id_etablissement) REFERENCES ETABLISSEMENT (id_etablissement)
        ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 1.4 RESPONSABLE (sous-type exclusif d'UTILISATEUR)
CREATE TABLE RESPONSABLE (
    id_utilisateur      INT             NOT NULL,
    fonction            VARCHAR(100)    NOT NULL,
    PRIMARY KEY (id_utilisateur),
    CONSTRAINT fk_resp_utilisateur
        FOREIGN KEY (id_utilisateur) REFERENCES UTILISATEUR (id_utilisateur)
        ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 1.5 ETABLISSEMENT_PARTENAIRE (sous-type exclusif + association GERE 0,1 - 0,1)
CREATE TABLE ETABLISSEMENT_PARTENAIRE (
    id_etablissement    INT             NOT NULL,
    id_responsable      INT             NULL,
    PRIMARY KEY (id_etablissement),
    CONSTRAINT uq_partenaire_responsable UNIQUE (id_responsable), -- RG11
    CONSTRAINT fk_etab_part_etab
        FOREIGN KEY (id_etablissement) REFERENCES ETABLISSEMENT (id_etablissement)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    CONSTRAINT fk_etab_part_resp
        FOREIGN KEY (id_responsable) REFERENCES RESPONSABLE (id_utilisateur)
        ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 1.6 ETUDIANT (sous-type exclusif d'UTILISATEUR)
CREATE TABLE ETUDIANT (
    id_utilisateur              INT             NOT NULL,
    filiere                     VARCHAR(100)    NOT NULL,
    niveau                      VARCHAR(30)     NOT NULL,
    id_etablissement_origine    INT             NOT NULL,
    PRIMARY KEY (id_utilisateur),
    CONSTRAINT fk_etud_utilisateur
        FOREIGN KEY (id_utilisateur) REFERENCES UTILISATEUR (id_utilisateur)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    CONSTRAINT fk_etud_etab_origine
        FOREIGN KEY (id_etablissement_origine) REFERENCES ETABLISSEMENT_ORIGINE (id_etablissement)
        ON DELETE RESTRICT ON UPDATE RESTRICT -- RG4
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 1.7 ADMINISTRATEUR (sous-type exclusif d'UTILISATEUR)
CREATE TABLE ADMINISTRATEUR (
    id_utilisateur      INT             NOT NULL,
    PRIMARY KEY (id_utilisateur),
    CONSTRAINT fk_admin_utilisateur
        FOREIGN KEY (id_utilisateur) REFERENCES UTILISATEUR (id_utilisateur)
        ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 1.8 OFFRE_MOBILITE
CREATE TABLE OFFRE_MOBILITE (
    id_offre                    INT             NOT NULL AUTO_INCREMENT,
    titre                       VARCHAR(150)    NOT NULL,
    description                 VARCHAR(1000)   NOT NULL,
    domaine                     VARCHAR(100)    NOT NULL,
    date_debut                  DATE            NOT NULL,
    date_fin                    DATE            NOT NULL,
    date_limite                 DATE            NOT NULL,
    places                      INT             NOT NULL,
    id_etablissement_accueil    INT             NOT NULL,
    PRIMARY KEY (id_offre),
    CONSTRAINT chk_offre_dates      CHECK (date_fin > date_debut),   -- RG8
    CONSTRAINT chk_offre_limite     CHECK (date_limite < date_debut), -- RG14
    CONSTRAINT chk_offre_places     CHECK (places > 0),               -- RG3
    CONSTRAINT fk_offre_etab_partenaire
        FOREIGN KEY (id_etablissement_accueil) REFERENCES ETABLISSEMENT_PARTENAIRE (id_etablissement)
        ON DELETE RESTRICT ON UPDATE RESTRICT -- RG3
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 1.9 CANDIDATURE
CREATE TABLE CANDIDATURE (
    id_candidature      INT             NOT NULL AUTO_INCREMENT,
    date_depot          DATE            NOT NULL DEFAULT (CURRENT_DATE),
    statut_candidature  VARCHAR(15)     NOT NULL DEFAULT 'EN_ATTENTE',
    id_etudiant         INT             NOT NULL,
    id_offre            INT             NOT NULL,
    PRIMARY KEY (id_candidature),
    CONSTRAINT chk_cand_statut
        CHECK (statut_candidature IN ('EN_ATTENTE', 'EN_COURS', 'ACCEPTEE', 'REFUSEE')),
    CONSTRAINT uq_cand_etudiant_offre UNIQUE (id_etudiant, id_offre), -- RG1
    CONSTRAINT fk_cand_etudiant
        FOREIGN KEY (id_etudiant) REFERENCES ETUDIANT (id_utilisateur)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    CONSTRAINT fk_cand_offre
        FOREIGN KEY (id_offre) REFERENCES OFFRE_MOBILITE (id_offre)
        ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 1.10 DOCUMENT
CREATE TABLE DOCUMENT (
    id_document         INT             NOT NULL AUTO_INCREMENT,
    type_document       VARCHAR(50)     NOT NULL,
    chemin              VARCHAR(255)    NOT NULL,
    date_depot_document DATE            NOT NULL DEFAULT (CURRENT_DATE),
    statut_verification VARCHAR(20)     NOT NULL DEFAULT 'EN_ATTENTE',
    id_candidature      INT             NOT NULL,
    PRIMARY KEY (id_document),
    CONSTRAINT uq_document_chemin UNIQUE (chemin), -- RG19
    CONSTRAINT chk_doc_statut
        CHECK (statut_verification IN ('EN_ATTENTE', 'VALIDE', 'REFUSE', 'REMPLACE')), -- RG5
    CONSTRAINT fk_doc_candidature
        FOREIGN KEY (id_candidature) REFERENCES CANDIDATURE (id_candidature)
        ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 1.11 DECISION
CREATE TABLE DECISION (
    id_decision         INT             NOT NULL AUTO_INCREMENT,
    date_decision       DATE            NOT NULL DEFAULT (CURRENT_DATE),
    resultat            VARCHAR(10)     NOT NULL,
    commentaire         VARCHAR(255)    NULL,
    id_candidature      INT             NOT NULL,
    id_responsable      INT             NOT NULL,
    PRIMARY KEY (id_decision),
    CONSTRAINT chk_dec_resultat     CHECK (resultat IN ('ACCEPTEE', 'REFUSEE')), -- RG6
    CONSTRAINT uq_dec_candidature   UNIQUE (id_candidature),                      -- RG6
    CONSTRAINT fk_dec_candidature
        FOREIGN KEY (id_candidature) REFERENCES CANDIDATURE (id_candidature)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    CONSTRAINT fk_dec_responsable
        FOREIGN KEY (id_responsable) REFERENCES RESPONSABLE (id_utilisateur)
        ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 1.12 MOBILITE
CREATE TABLE MOBILITE (
    id_mobilite         INT             NOT NULL AUTO_INCREMENT,
    date_depart         DATE            NOT NULL,
    date_retour         DATE            NOT NULL,
    statut_mobilite     VARCHAR(15)     NOT NULL DEFAULT 'PLANIFIEE',
    id_candidature      INT             NOT NULL,
    PRIMARY KEY (id_mobilite),
    CONSTRAINT chk_mob_dates        CHECK (date_retour > date_depart), -- RG8
    CONSTRAINT chk_mob_statut
        CHECK (statut_mobilite IN ('PLANIFIEE', 'EN_COURS', 'TERMINEE', 'ANNULEE')), -- RG7
    CONSTRAINT uq_mob_candidature   UNIQUE (id_candidature),            -- RG7
    CONSTRAINT fk_mob_candidature
        FOREIGN KEY (id_candidature) REFERENCES CANDIDATURE (id_candidature)
        ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 1.13 HISTORIQUE_STATUT (insertion seule)
CREATE TABLE HISTORIQUE_STATUT (
    id_historique       INT             NOT NULL AUTO_INCREMENT,
    ancien_statut       VARCHAR(15)     NULL,
    nouveau_statut      VARCHAR(15)     NOT NULL,
    date_changement     DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_candidature      INT             NOT NULL,
    PRIMARY KEY (id_historique),
    CONSTRAINT chk_hist_ancien
        CHECK (ancien_statut IS NULL OR ancien_statut IN ('EN_ATTENTE', 'EN_COURS')),
    CONSTRAINT chk_hist_nouveau
        CHECK (nouveau_statut IN ('EN_ATTENTE', 'EN_COURS', 'ACCEPTEE', 'REFUSEE')),
    CONSTRAINT uq_hist_cand_statut UNIQUE (id_candidature, nouveau_statut),
    CONSTRAINT fk_hist_candidature
        FOREIGN KEY (id_candidature) REFERENCES CANDIDATURE (id_candidature)
        ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 1.14 MODIFIE (auteur responsable d'un changement de statut)
CREATE TABLE MODIFIE (
    id_historique       INT             NOT NULL,
    id_responsable      INT             NOT NULL,
    PRIMARY KEY (id_historique),
    CONSTRAINT fk_mod_historique
        FOREIGN KEY (id_historique) REFERENCES HISTORIQUE_STATUT (id_historique)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    CONSTRAINT fk_mod_responsable
        FOREIGN KEY (id_responsable) REFERENCES RESPONSABLE (id_utilisateur)
        ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- ============================================================================
-- 2. DÉCLENCHEURS (RÈGLES MULTI-TABLES, IMMUTABILITÉ ET EXCLUSIVITÉ)
-- ============================================================================

DELIMITER //

-- ----------------------------------------------------------------------------
-- 2.1 EXCLUSIVITÉ DES PROFILS ET NON-SUPPRESSION DES COMPTES (RG17)
-- ----------------------------------------------------------------------------
CREATE TRIGGER trg_utilisateur_bd
BEFORE DELETE ON UTILISATEUR
FOR EACH ROW
BEGIN
    SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'RG17: Suppression de compte interdite (desactiver actif = 0).';
END//

CREATE TRIGGER trg_etudiant_bi
BEFORE INSERT ON ETUDIANT
FOR EACH ROW
BEGIN
    IF EXISTS (SELECT 1 FROM RESPONSABLE WHERE id_utilisateur = NEW.id_utilisateur)
       OR EXISTS (SELECT 1 FROM ADMINISTRATEUR WHERE id_utilisateur = NEW.id_utilisateur) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'RG17: Un compte ne peut posseder qu un seul profil exclusif.';
    END IF;
END//

CREATE TRIGGER trg_responsable_bi
BEFORE INSERT ON RESPONSABLE
FOR EACH ROW
BEGIN
    IF EXISTS (SELECT 1 FROM ETUDIANT WHERE id_utilisateur = NEW.id_utilisateur)
       OR EXISTS (SELECT 1 FROM ADMINISTRATEUR WHERE id_utilisateur = NEW.id_utilisateur) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'RG17: Un compte ne peut posseder qu un seul profil exclusif.';
    END IF;
END//

CREATE TRIGGER trg_administrateur_bi
BEFORE INSERT ON ADMINISTRATEUR
FOR EACH ROW
BEGIN
    IF EXISTS (SELECT 1 FROM ETUDIANT WHERE id_utilisateur = NEW.id_utilisateur)
       OR EXISTS (SELECT 1 FROM RESPONSABLE WHERE id_utilisateur = NEW.id_utilisateur) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'RG17: Un compte ne peut posseder qu un seul profil exclusif.';
    END IF;
END//

-- ----------------------------------------------------------------------------
-- 2.2 EXCLUSIVITÉ DES ÉTABLISSEMENTS (RG4) ET COMPTE RESPONSABLE ACTIF (RG11)
-- ----------------------------------------------------------------------------
CREATE TRIGGER trg_etab_origine_bi
BEFORE INSERT ON ETABLISSEMENT_ORIGINE
FOR EACH ROW
BEGIN
    IF EXISTS (SELECT 1 FROM ETABLISSEMENT_PARTENAIRE WHERE id_etablissement = NEW.id_etablissement) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'RG4: Cet etablissement est deja de type PARTENAIRE.';
    END IF;
END//

CREATE TRIGGER trg_etab_partenaire_bi
BEFORE INSERT ON ETABLISSEMENT_PARTENAIRE
FOR EACH ROW
BEGIN
    DECLARE v_actif BOOLEAN;
    IF EXISTS (SELECT 1 FROM ETABLISSEMENT_ORIGINE WHERE id_etablissement = NEW.id_etablissement) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'RG4: Cet etablissement est deja de type ORIGINE.';
    END IF;
    IF NEW.id_responsable IS NOT NULL THEN
        SELECT actif INTO v_actif FROM UTILISATEUR WHERE id_utilisateur = NEW.id_responsable;
        IF v_actif = FALSE THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'RG11: Le responsable affecte doit avoir un compte actif.';
        END IF;
    END IF;
END//

CREATE TRIGGER trg_etab_partenaire_bu
BEFORE UPDATE ON ETABLISSEMENT_PARTENAIRE
FOR EACH ROW
BEGIN
    DECLARE v_actif BOOLEAN;
    IF NEW.id_responsable IS NOT NULL THEN
        SELECT actif INTO v_actif FROM UTILISATEUR WHERE id_utilisateur = NEW.id_responsable;
        IF v_actif = FALSE THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'RG11: Le responsable affecte doit avoir un compte actif.';
        END IF;
    END IF;
END//

-- ----------------------------------------------------------------------------
-- 2.3 OFFRE DE MOBILITÉ : CAPACITÉ >= PLACES OCCUPÉES (RG16)
-- ----------------------------------------------------------------------------
CREATE TRIGGER trg_offre_bu
BEFORE UPDATE ON OFFRE_MOBILITE
FOR EACH ROW
BEGIN
    DECLARE v_occupees INT;
    SELECT COUNT(*) INTO v_occupees
    FROM CANDIDATURE c
    LEFT JOIN MOBILITE m ON m.id_candidature = c.id_candidature
    WHERE c.id_offre = NEW.id_offre
      AND c.statut_candidature = 'ACCEPTEE'
      AND (m.statut_mobilite IS NULL OR m.statut_mobilite <> 'ANNULEE');

    IF NEW.places < v_occupees THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'RG16: La capacite ne peut etre inferieure aux places occupees.';
    END IF;
END//

-- ----------------------------------------------------------------------------
-- 2.4 CANDIDATURE : DÉPÔT, CYCLE DE VIE ET HISTORISATION INITIALE (RG10, RG12, RG14)
-- ----------------------------------------------------------------------------
CREATE TRIGGER trg_candidature_bi
BEFORE INSERT ON CANDIDATURE
FOR EACH ROW
BEGIN
    DECLARE v_date_limite DATE;
    DECLARE v_actif BOOLEAN;

    SELECT date_limite INTO v_date_limite FROM OFFRE_MOBILITE WHERE id_offre = NEW.id_offre;
    IF NEW.date_depot > v_date_limite THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'RG14: Date limite de depot depassee pour cette offre.';
    END IF;

    SELECT actif INTO v_actif FROM UTILISATEUR WHERE id_utilisateur = NEW.id_etudiant;
    IF v_actif = FALSE THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'RG17: Un compte etudiant desactive ne peut pas candidater.';
    END IF;

    SET NEW.statut_candidature = 'EN_ATTENTE';
END//

CREATE TRIGGER trg_candidature_ai
AFTER INSERT ON CANDIDATURE
FOR EACH ROW
BEGIN
    -- Ligne initiale automatique sans responsable (RG10)
    INSERT INTO HISTORIQUE_STATUT (ancien_statut, nouveau_statut, id_candidature)
    VALUES (NULL, 'EN_ATTENTE', NEW.id_candidature);
END//

CREATE TRIGGER trg_candidature_bu
BEFORE UPDATE ON CANDIDATURE
FOR EACH ROW
BEGIN
    IF OLD.statut_candidature <> NEW.statut_candidature THEN
        IF NOT (
            (OLD.statut_candidature = 'EN_ATTENTE' AND NEW.statut_candidature = 'EN_COURS') OR
            (OLD.statut_candidature = 'EN_COURS'   AND NEW.statut_candidature IN ('ACCEPTEE', 'REFUSEE'))
        ) THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'RG12: Transition de statut de candidature invalide.';
        END IF;
    END IF;
END//

-- ----------------------------------------------------------------------------
-- 2.5 DOCUMENT : DATES ET VÉRIFICATION (RG5, RG13, RG14)
-- ----------------------------------------------------------------------------
CREATE TRIGGER trg_document_bi
BEFORE INSERT ON DOCUMENT
FOR EACH ROW
BEGIN
    DECLARE v_date_depot DATE;
    DECLARE v_statut VARCHAR(15);

    SELECT date_depot, statut_candidature
      INTO v_date_depot, v_statut
      FROM CANDIDATURE
     WHERE id_candidature = NEW.id_candidature;

    IF NEW.date_depot_document < v_date_depot THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'RG14: Le document ne peut etre date avant la candidature.';
    END IF;

    IF v_statut IN ('ACCEPTEE', 'REFUSEE') THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'RG13: Ajout de document impossible apres decision finale.';
    END IF;
END//

CREATE TRIGGER trg_document_bu
BEFORE UPDATE ON DOCUMENT
FOR EACH ROW
BEGIN
    DECLARE v_statut VARCHAR(15);
    SELECT statut_candidature INTO v_statut FROM CANDIDATURE WHERE id_candidature = NEW.id_candidature;

    IF v_statut IN ('ACCEPTEE', 'REFUSEE') THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'RG13: Modification de document interdite apres decision finale.';
    END IF;

    IF OLD.statut_verification <> NEW.statut_verification THEN
        IF NOT (
            (OLD.statut_verification = 'EN_ATTENTE' AND NEW.statut_verification IN ('VALIDE', 'REFUSE')) OR
            (OLD.statut_verification = 'REFUSE'     AND NEW.statut_verification = 'REMPLACE')
        ) THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'RG13: Transition de statut du document invalide.';
        END IF;
    END IF;
END//

-- ----------------------------------------------------------------------------
-- 2.6 DÉCISION : COMPÉTENCE, PIÈCES, CAPACITÉ, DATES ET IMMUTABILITÉ
-- ----------------------------------------------------------------------------
CREATE TRIGGER trg_decision_bi
BEFORE INSERT ON DECISION
FOR EACH ROW
BEGIN
    DECLARE v_statut        VARCHAR(15);
    DECLARE v_date_depot    DATE;
    DECLARE v_id_offre      INT;
    DECLARE v_date_fin      DATE;
    DECLARE v_places        INT;
    DECLARE v_id_partenaire INT;
    DECLARE v_resp_part     INT;
    DECLARE v_resp_actif    BOOLEAN;
    DECLARE v_nb_valides    INT;
    DECLARE v_nb_bloquant   INT;
    DECLARE v_occupees      INT;

    SELECT c.statut_candidature, c.date_depot, c.id_offre,
           o.date_fin, o.places, o.id_etablissement_accueil
      INTO v_statut, v_date_depot, v_id_offre,
           v_date_fin, v_places, v_id_partenaire
      FROM CANDIDATURE c
      JOIN OFFRE_MOBILITE o ON o.id_offre = c.id_offre
     WHERE c.id_candidature = NEW.id_candidature;

    IF v_statut <> 'EN_COURS' THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'RG12: La candidature doit etre EN_COURS avant decision.';
    END IF;

    IF NEW.date_decision < v_date_depot THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'RG14: La decision ne peut preceder la date de depot.';
    END IF;

    -- Vérification responsable actif et affecté au bon partenaire (RG11)
    SELECT actif INTO v_resp_actif FROM UTILISATEUR WHERE id_utilisateur = NEW.id_responsable;
    SELECT id_etablissement INTO v_resp_part
      FROM ETABLISSEMENT_PARTENAIRE
     WHERE id_responsable = NEW.id_responsable;

    IF v_resp_actif = FALSE OR v_resp_part IS NULL OR v_resp_part <> v_id_partenaire THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'RG11: Responsable inactif ou non affecte a cet etablissement.';
    END IF;

    -- Règles spécifiques en cas d'acceptation
    IF NEW.resultat = 'ACCEPTEE' THEN
        IF NEW.date_decision >= v_date_fin THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'RG14: L acceptation doit preceder la fin de l offre.';
        END IF;

        -- Vérification des documents (RG13)
        SELECT COUNT(*) INTO v_nb_valides
          FROM DOCUMENT
         WHERE id_candidature = NEW.id_candidature
           AND statut_verification = 'VALIDE';

        SELECT COUNT(*) INTO v_nb_bloquant
          FROM DOCUMENT
         WHERE id_candidature = NEW.id_candidature
           AND statut_verification IN ('EN_ATTENTE', 'REFUSE');

        IF v_nb_valides < 1 OR v_nb_bloquant > 0 THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'RG13: Au moins 1 document VALIDE et aucun EN_ATTENTE/REFUSE requis.';
        END IF;

        -- Contrôle des places disponibles (RG9)
        SELECT COUNT(*) INTO v_occupees
          FROM CANDIDATURE c
          LEFT JOIN MOBILITE m ON m.id_candidature = c.id_candidature
         WHERE c.id_offre = v_id_offre
           AND c.statut_candidature = 'ACCEPTEE'
           AND (m.statut_mobilite IS NULL OR m.statut_mobilite <> 'ANNULEE');

        IF v_occupees >= v_places THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'RG9: Capacite maximale de l offre atteinte.';
        END IF;
    END IF;
END//

CREATE TRIGGER trg_decision_bu
BEFORE UPDATE ON DECISION
FOR EACH ROW
BEGIN
    SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'RG6: Une decision finale ne peut pas etre modifiee.';
END//

CREATE TRIGGER trg_decision_bd
BEFORE DELETE ON DECISION
FOR EACH ROW
BEGIN
    SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'RG6: Une decision finale ne peut pas etre supprimee.';
END//

-- ----------------------------------------------------------------------------
-- 2.7 HISTORIQUE_STATUT ET MODIFIE : INSERTION SEULE ET COMPÉTENCE (RG10, RG11)
-- ----------------------------------------------------------------------------
CREATE TRIGGER trg_historique_bi
BEFORE INSERT ON HISTORIQUE_STATUT
FOR EACH ROW
BEGIN
    IF NEW.ancien_statut IS NULL AND NEW.nouveau_statut <> 'EN_ATTENTE' THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'RG10: La ligne initiale doit avoir nouveau_statut = EN_ATTENTE.';
    END IF;

    IF NEW.ancien_statut IS NOT NULL THEN
        IF NOT (
            (NEW.ancien_statut = 'EN_ATTENTE' AND NEW.nouveau_statut = 'EN_COURS') OR
            (NEW.ancien_statut = 'EN_COURS'   AND NEW.nouveau_statut IN ('ACCEPTEE', 'REFUSEE'))
        ) THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'RG12: Transition historique invalide.';
        END IF;
    END IF;
END//

CREATE TRIGGER trg_historique_bu
BEFORE UPDATE ON HISTORIQUE_STATUT
FOR EACH ROW
BEGIN
    SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'RG10: L historique des statuts est non modifiable.';
END//

CREATE TRIGGER trg_historique_bd
BEFORE DELETE ON HISTORIQUE_STATUT
FOR EACH ROW
BEGIN
    SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'RG10: L historique des statuts ne peut pas etre supprime.';
END//

CREATE TRIGGER trg_modifie_bi
BEFORE INSERT ON MODIFIE
FOR EACH ROW
BEGIN
    DECLARE v_ancien VARCHAR(15);
    DECLARE v_id_partenaire INT;
    DECLARE v_resp_part INT;
    DECLARE v_resp_actif BOOLEAN;

    SELECT h.ancien_statut, o.id_etablissement_accueil
      INTO v_ancien, v_id_partenaire
      FROM HISTORIQUE_STATUT h
      JOIN CANDIDATURE c ON c.id_candidature = h.id_candidature
      JOIN OFFRE_MOBILITE o ON o.id_offre = c.id_offre
     WHERE h.id_historique = NEW.id_historique;

    IF v_ancien IS NULL THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'RG10: La ligne initiale EN_ATTENTE ne doit pas avoir de responsable.';
    END IF;

    SELECT actif INTO v_resp_actif FROM UTILISATEUR WHERE id_utilisateur = NEW.id_responsable;
    SELECT id_etablissement INTO v_resp_part
      FROM ETABLISSEMENT_PARTENAIRE
     WHERE id_responsable = NEW.id_responsable;

    IF v_resp_actif = FALSE OR v_resp_part IS NULL OR v_resp_part <> v_id_partenaire THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'RG11: Responsable inactif ou non competent pour ce dossier.';
    END IF;
END//

CREATE TRIGGER trg_modifie_bu
BEFORE UPDATE ON MODIFIE
FOR EACH ROW
BEGIN
    SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'RG10: La table MODIFIE est en insertion seule.';
END//

CREATE TRIGGER trg_modifie_bd
BEFORE DELETE ON MODIFIE
FOR EACH ROW
BEGIN
    SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'RG10: La table MODIFIE est en insertion seule.';
END//

-- ----------------------------------------------------------------------------
-- 2.8 MOBILITÉ : CONDITION D'ACCEPTATION, DATES ET CYCLE DE VIE (RG7, RG12, RG14, RG15)
-- ----------------------------------------------------------------------------
CREATE TRIGGER trg_mobilite_bi
BEFORE INSERT ON MOBILITE
FOR EACH ROW
BEGIN
    DECLARE v_statut        VARCHAR(15);
    DECLARE v_date_decision DATE;
    DECLARE v_date_debut    DATE;
    DECLARE v_date_fin      DATE;

    SELECT c.statut_candidature, d.date_decision, o.date_debut, o.date_fin
      INTO v_statut, v_date_decision, v_date_debut, v_date_fin
      FROM CANDIDATURE c
      JOIN OFFRE_MOBILITE o ON o.id_offre = c.id_offre
      LEFT JOIN DECISION d ON d.id_candidature = c.id_candidature
     WHERE c.id_candidature = NEW.id_candidature;

    IF v_statut <> 'ACCEPTEE' THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'RG7: Seule une candidature ACCEPTEE peut creer une mobilite.';
    END IF;

    IF NEW.date_depart < v_date_decision OR NEW.date_depart < v_date_debut OR NEW.date_retour > v_date_fin THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'RG14: Dates de mobilite hors periode de l offre ou avant decision.';
    END IF;
END//

CREATE TRIGGER trg_mobilite_bu
BEFORE UPDATE ON MOBILITE
FOR EACH ROW
BEGIN
    DECLARE v_date_decision DATE;
    DECLARE v_date_debut    DATE;
    DECLARE v_date_fin      DATE;

    IF OLD.statut_mobilite <> NEW.statut_mobilite THEN
        IF NOT (
            (OLD.statut_mobilite = 'PLANIFIEE' AND NEW.statut_mobilite IN ('EN_COURS', 'ANNULEE')) OR
            (OLD.statut_mobilite = 'EN_COURS'  AND NEW.statut_mobilite = 'TERMINEE')
        ) THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'RG12/RG15: Transition de statut de mobilite invalide.';
        END IF;
    END IF;

    SELECT d.date_decision, o.date_debut, o.date_fin
      INTO v_date_decision, v_date_debut, v_date_fin
      FROM CANDIDATURE c
      JOIN OFFRE_MOBILITE o ON o.id_offre = c.id_offre
      JOIN DECISION d ON d.id_candidature = c.id_candidature
     WHERE c.id_candidature = NEW.id_candidature;

    IF NEW.date_depart < v_date_decision OR NEW.date_depart < v_date_debut OR NEW.date_retour > v_date_fin THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'RG14: Dates de mobilite hors periode de l offre ou avant decision.';
    END IF;
END//

-- ============================================================================
-- 3. PROCÉDURES TRANSACTIONNELLES ATOMIQUES (VERROU DE L'OFFRE - RG9 & RG12)
-- ============================================================================

-- 3.1 Prise en charge d'une candidature (EN_ATTENTE -> EN_COURS)
CREATE PROCEDURE sp_prendre_en_charge_candidature (
    IN p_id_candidature INT,
    IN p_id_responsable INT
)
BEGIN
    DECLARE v_id_hist INT;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    UPDATE CANDIDATURE
       SET statut_candidature = 'EN_COURS'
     WHERE id_candidature = p_id_candidature;

    INSERT INTO HISTORIQUE_STATUT (ancien_statut, nouveau_statut, id_candidature)
    VALUES ('EN_ATTENTE', 'EN_COURS', p_id_candidature);

    SET v_id_hist = LAST_INSERT_ID();

    INSERT INTO MODIFIE (id_historique, id_responsable)
    VALUES (v_id_hist, p_id_responsable);

    COMMIT;
END//

-- 3.2 Décision finale atomique avec verrouillage de l'offre (RG6, RG9, RG12)
CREATE PROCEDURE sp_statuer_candidature (
    IN p_id_candidature INT,
    IN p_id_responsable INT,
    IN p_resultat       VARCHAR(10),
    IN p_commentaire    VARCHAR(255)
)
BEGIN
    DECLARE v_id_offre INT;
    DECLARE v_id_hist  INT;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    -- Verrouillage exclusif de l'offre pour empêcher tout dépassement concurrent (RG9)
    SELECT id_offre INTO v_id_offre
      FROM CANDIDATURE
     WHERE id_candidature = p_id_candidature
       FOR UPDATE;

    SELECT id_offre INTO v_id_offre
      FROM OFFRE_MOBILITE
     WHERE id_offre = v_id_offre
       FOR UPDATE;

    INSERT INTO DECISION (date_decision, resultat, commentaire, id_candidature, id_responsable)
    VALUES (CURRENT_DATE, p_resultat, p_commentaire, p_id_candidature, p_id_responsable);

    UPDATE CANDIDATURE
       SET statut_candidature = p_resultat
     WHERE id_candidature = p_id_candidature;

    INSERT INTO HISTORIQUE_STATUT (ancien_statut, nouveau_statut, id_candidature)
    VALUES ('EN_COURS', p_resultat, p_id_candidature);

    SET v_id_hist = LAST_INSERT_ID();

    INSERT INTO MODIFIE (id_historique, id_responsable)
    VALUES (v_id_hist, p_id_responsable);

    COMMIT;
END//

-- 3.3 Remplacement transactionnel d'un document (RG5, RG13)
CREATE PROCEDURE sp_remplacer_document (
    IN p_id_ancien_doc    INT,
    IN p_nouveau_chemin   VARCHAR(255)
)
BEGIN
    DECLARE v_id_candidature INT;
    DECLARE v_type_document  VARCHAR(50);
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    -- Verrouillage du document remplacé et récupération de son contexte
    SELECT id_candidature, type_document
      INTO v_id_candidature, v_type_document
      FROM DOCUMENT
     WHERE id_document = p_id_ancien_doc
       FOR UPDATE;

    -- L'ancien document ne doit plus être considéré comme actif
    UPDATE DOCUMENT
       SET statut_verification = 'REMPLACE'
     WHERE id_document = p_id_ancien_doc;

    -- Nouveau document déposé avec le même type et la même candidature
    INSERT INTO DOCUMENT (
        type_document,
        chemin,
        date_depot_document,
        statut_verification,
        id_candidature
    ) VALUES (
        v_type_document,
        p_nouveau_chemin,
        CURRENT_DATE,
        'EN_ATTENTE',
        v_id_candidature
    );

    COMMIT;
END//

DELIMITER ;

-- ============================================================================
-- 4. VUE D'ANALYSE DES OFFRES DE MOBILITÉ
-- ============================================================================

CREATE OR REPLACE VIEW v_statistiques_offres AS
SELECT
    o.id_offre,
    o.titre,
    o.description,
    o.domaine,
    o.date_debut,
    o.date_fin,
    o.date_limite,
    o.places AS capacite_totale,
    o.id_etablissement_accueil,
    e.nom_etablissement AS etablissement_accueil,
    e.ville,
    e.pays,
    COUNT(DISTINCT CASE
        WHEN c.statut_candidature = 'ACCEPTEE'
         AND (m.statut_mobilite IS NULL OR m.statut_mobilite <> 'ANNULEE')
        THEN c.id_candidature
    END) AS places_occupees,
    o.places - COUNT(DISTINCT CASE
        WHEN c.statut_candidature = 'ACCEPTEE'
         AND (m.statut_mobilite IS NULL OR m.statut_mobilite <> 'ANNULEE')
        THEN c.id_candidature
    END) AS places_restantes,
    COUNT(DISTINCT c.id_candidature) AS total_candidatures
FROM OFFRE_MOBILITE o
JOIN ETABLISSEMENT_PARTENAIRE ep
    ON ep.id_etablissement = o.id_etablissement_accueil
JOIN ETABLISSEMENT e
    ON e.id_etablissement = ep.id_etablissement
LEFT JOIN CANDIDATURE c
    ON c.id_offre = o.id_offre
LEFT JOIN MOBILITE m
    ON m.id_candidature = c.id_candidature
GROUP BY
    o.id_offre,
    o.titre,
    o.description,
    o.domaine,
    o.date_debut,
    o.date_fin,
    o.date_limite,
    o.places,
    o.id_etablissement_accueil,
    e.nom_etablissement,
    e.ville,
    e.pays;