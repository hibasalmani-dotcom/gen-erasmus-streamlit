-- ============================================================================
-- PROJET GEN ERASMUS - JEU DE DONNÉES DE DÉMONSTRATION (ANNÉE 2026-2027)
-- ============================================================================
-- Comptes de démonstration (mot de passe commun : Passer123!)
--
--   Administrateur :
--     - admin@erasmus.ma
--
--   Responsables :
--     - resp.lyon@erasmus.eu        (affecté à l'INSA Lyon)
--     - resp.barcelone@erasmus.eu   (affecté à l'UPC Barcelone)
--     - resp.munich@erasmus.eu      (volontairement NON affecté - test RG11)
--
--   Étudiants :
--     - sara.benali@uit.ac.ma       (ENSA Kénitra)
--     - youssef.alami@uit.ac.ma     (ENSA Kénitra)
--     - aya.mansouri@uit.ac.ma      (ENSA Tanger)
--     - omar.tazi@uit.ac.ma         (ENSA Tanger, compte désactivé)
--
-- Le hash bcrypt ci-dessous a été généré et vérifié avec
-- bcrypt.checkpw(b'Passer123!', hash) => TRUE.
-- ============================================================================

USE gen_erasmus;

SET NAMES utf8mb4;

-- ============================================================================
-- 1. UTILISATEURS ET PROFILS
-- ============================================================================

-- Mot de passe commun : Passer123!
INSERT INTO UTILISATEUR (id_utilisateur, nom, prenom, email, mot_de_passe_hache, actif) VALUES
    (1, 'El Idrissi', 'Amine',  'admin@erasmus.ma',         '$2b$12$x18RS7908L3vLS9ChKiXmOinZNmnHxK215VtKouYai.hXBEt.gaiK', TRUE),
    (2, 'Martin',     'Claire', 'resp.lyon@erasmus.eu',     '$2b$12$x18RS7908L3vLS9ChKiXmOinZNmnHxK215VtKouYai.hXBEt.gaiK', TRUE),
    (3, 'Puig',       'Jordi',  'resp.barcelone@erasmus.eu','$2b$12$x18RS7908L3vLS9ChKiXmOinZNmnHxK215VtKouYai.hXBEt.gaiK', TRUE),
    (4, 'Weber',      'Hans',   'resp.munich@erasmus.eu',   '$2b$12$x18RS7908L3vLS9ChKiXmOinZNmnHxK215VtKouYai.hXBEt.gaiK', TRUE),
    (5, 'Benali',     'Sara',   'sara.benali@uit.ac.ma',    '$2b$12$x18RS7908L3vLS9ChKiXmOinZNmnHxK215VtKouYai.hXBEt.gaiK', TRUE),
    (6, 'Alami',      'Youssef','youssef.alami@uit.ac.ma',  '$2b$12$x18RS7908L3vLS9ChKiXmOinZNmnHxK215VtKouYai.hXBEt.gaiK', TRUE),
    (7, 'Mansouri',   'Aya',    'aya.mansouri@uit.ac.ma',   '$2b$12$x18RS7908L3vLS9ChKiXmOinZNmnHxK215VtKouYai.hXBEt.gaiK', TRUE),
    (8, 'Tazi',       'Omar',   'omar.tazi@uit.ac.ma',      '$2b$12$x18RS7908L3vLS9ChKiXmOinZNmnHxK215VtKouYai.hXBEt.gaiK', FALSE);

INSERT INTO ADMINISTRATEUR (id_utilisateur) VALUES
    (1);

INSERT INTO RESPONSABLE (id_utilisateur, fonction) VALUES
    (2, 'Responsable des relations internationales - INSA Lyon'),
    (3, 'Responsable des relations internationales - UPC Barcelone'),
    (4, 'Responsable des relations internationales - TU Munich');

-- ============================================================================
-- 2. ÉTABLISSEMENTS
-- ============================================================================

-- 2.1 Établissements d'origine
INSERT INTO ETABLISSEMENT (id_etablissement, nom_etablissement, ville, pays) VALUES
    (1, 'ENSA Kénitra', 'Kénitra', 'Maroc'),
    (2, 'ENSA Tanger',  'Tanger',  'Maroc');

INSERT INTO ETABLISSEMENT_ORIGINE (id_etablissement) VALUES
    (1),
    (2);

-- 2.2 Établissements partenaires étrangers
INSERT INTO ETABLISSEMENT (id_etablissement, nom_etablissement, ville, pays) VALUES
    (3, 'INSA Lyon',    'Lyon',      'France'),
    (4, 'UPC Barcelone','Barcelone', 'Espagne'),
    (5, 'TU Munich',    'Munich',    'Allemagne');

INSERT INTO ETABLISSEMENT_PARTENAIRE (id_etablissement, id_responsable) VALUES
    (3, NULL),
    (4, NULL),
    (5, NULL);

-- Affectation de 2 responsables sur 3 : le responsable de Munich reste
-- volontairement non affecté afin de tester RG11.
UPDATE ETABLISSEMENT_PARTENAIRE
   SET id_responsable = 2
 WHERE id_etablissement = 3;

UPDATE ETABLISSEMENT_PARTENAIRE
   SET id_responsable = 3
 WHERE id_etablissement = 4;

-- ============================================================================
-- 3. ÉTUDIANTS
-- ============================================================================

INSERT INTO ETUDIANT (id_utilisateur, filiere, niveau, id_etablissement_origine) VALUES
    (5, 'Génie Informatique', '2ème année', 1),
    (6, 'Génie Informatique', '3ème année', 1),
    (7, 'Génie Réseaux et Télécommunications', '2ème année', 2),
    (8, 'Génie Industriel',   '1ère année', 2);

-- ============================================================================
-- 4. OFFRES DE MOBILITÉ (date_limite < date_debut < date_fin, en 2027)
-- ============================================================================

INSERT INTO OFFRE_MOBILITE (
    id_offre, titre, description, domaine,
    date_debut, date_fin, date_limite, places, id_etablissement_accueil
) VALUES
    (1,
     'Semestre d''ingénierie informatique à l''INSA Lyon',
     'Mobilité d''un semestre en génie logiciel et intelligence artificielle au sein du département informatique de l''INSA Lyon.',
     'Informatique',
     '2027-02-01', '2027-06-30', '2027-01-15', 3, 3),
    (2,
     'Projet européen en génie logiciel à l''UPC',
     'Participation à un projet européen de développement logiciel et de transformation digitale à l''Universitat Politècnica de Catalunya.',
     'Génie logiciel',
     '2027-02-15', '2027-06-15', '2027-01-20', 2, 4),
    (3,
     'Recherche en systèmes embarqués à la TU Munich',
     'Travaux de recherche appliquée en systèmes embarqués et Internet des objets dans les laboratoires de la TU Munich.',
     'Systèmes embarqués',
     '2027-03-01', '2027-07-31', '2027-02-01', 2, 5),
    (4,
     'Mobilité d''automne en data science à l''INSA Lyon',
     'Mobilité orientée science des données, apprentissage automatique et visualisation au département informatique de l''INSA Lyon.',
     'Science des données',
     '2027-03-15', '2027-08-15', '2027-02-10', 2, 3);

-- ============================================================================
-- 5. CANDIDATURE 1 : EN_ATTENTE + 2 DOCUMENTS EN_ATTENTE
-- ============================================================================

INSERT INTO CANDIDATURE (id_candidature, date_depot, id_etudiant, id_offre) VALUES
    (1, '2026-11-10', 5, 1);

INSERT INTO DOCUMENT (id_document, type_document, chemin, date_depot_document, statut_verification, id_candidature) VALUES
    (1, 'CV', 'secure_uploads/cand1_sara_cv.pdf', '2026-11-12', 'EN_ATTENTE', 1),
    (2, 'Lettre de motivation', 'secure_uploads/cand1_sara_lm.pdf', '2026-11-12', 'EN_ATTENTE', 1);

-- ============================================================================
-- 6. CANDIDATURE 2 : EN_COURS VIA sp_prendre_en_charge_candidature
--    (1 pièce VALIDE, 1 pièce REFUSE)
-- ============================================================================

INSERT INTO CANDIDATURE (id_candidature, date_depot, id_etudiant, id_offre) VALUES
    (2, '2026-11-12', 6, 2);

-- Responsable de Barcelone (id 3), compétent pour le partenaire UPC (id 4)
CALL sp_prendre_en_charge_candidature(2, 3);

INSERT INTO DOCUMENT (id_document, type_document, chemin, date_depot_document, statut_verification, id_candidature) VALUES
    (3, 'CV', 'secure_uploads/cand2_youssef_cv.pdf', '2026-11-14', 'EN_ATTENTE', 2),
    (4, 'Lettre de motivation', 'secure_uploads/cand2_youssef_lm.pdf', '2026-11-14', 'EN_ATTENTE', 2);

UPDATE DOCUMENT SET statut_verification = 'VALIDE' WHERE id_document = 3;
UPDATE DOCUMENT SET statut_verification = 'REFUSE' WHERE id_document = 4;

-- ============================================================================
-- 7. CANDIDATURE 3 : ACCEPTÉE VIA sp_statuer_candidature + MOBILITÉ PLANIFIÉE
-- ============================================================================

INSERT INTO CANDIDATURE (id_candidature, date_depot, id_etudiant, id_offre) VALUES
    (3, '2026-11-15', 7, 1);

-- Responsable de Lyon (id 2), compétent pour le partenaire INSA Lyon (id 3)
CALL sp_prendre_en_charge_candidature(3, 2);

INSERT INTO DOCUMENT (id_document, type_document, chemin, date_depot_document, statut_verification, id_candidature) VALUES
    (5, 'Relevé de notes', 'secure_uploads/cand3_aya_releve.pdf', '2026-11-18', 'EN_ATTENTE', 3);

-- Validation des pièces avant décision finale (RG13)
UPDATE DOCUMENT SET statut_verification = 'VALIDE' WHERE id_document = 5;

CALL sp_statuer_candidature(3, 2, 'ACCEPTEE', 'Dossier académique excellent et projet de mobilité cohérent.');

-- Fiche de mobilité créée après acceptation (RG7)
INSERT INTO MOBILITE (id_mobilite, date_depart, date_retour, statut_mobilite, id_candidature) VALUES
    (1, '2027-02-01', '2027-06-15', 'PLANIFIEE', 3);

-- ============================================================================
-- 8. CONTRÔLES RAPIDES DU JEU DE DONNÉES
-- ============================================================================

SELECT 'utilisateurs' AS table_controlee, COUNT(*) AS nb_lignes FROM UTILISATEUR
UNION ALL SELECT 'etablissements', COUNT(*) FROM ETABLISSEMENT
UNION ALL SELECT 'offres', COUNT(*) FROM OFFRE_MOBILITE
UNION ALL SELECT 'candidatures', COUNT(*) FROM CANDIDATURE
UNION ALL SELECT 'documents', COUNT(*) FROM DOCUMENT
UNION ALL SELECT 'decisions', COUNT(*) FROM DECISION
UNION ALL SELECT 'mobilites', COUNT(*) FROM MOBILITE;

SELECT * FROM v_statistiques_offres ORDER BY id_offre;
