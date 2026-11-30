"""Génère « Dossier_demonstration_reclamations_8D.docx » : 4 réclamations de démonstration (une par classe du modèle d'image) avec,
pour chacune, tous les textes à copier-coller de l'étape D0 à l'étape D8 du dossier 8D.

    python generer_dossier_demo.py [dossier_de_sortie]

Les textes sont de la donnée de test : ce ne sont pas des faits de l'usine Coficab. Les photos sont dans ml-service/cv_test_import/photos/."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PHOTOS = ROOT / "ml-service" / "cv_test_import" / "photos"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
NAVY = RGBColor(0x1E, 0x50, 0x96)

CLAIMS = [
    dict(
        n=1, titre_court="Conducteur manquant", classe="missing-cable", code="CABLE_MISSING", code_fr="Conducteur / câble manquant",
        photo="CVT-MISSIN-06.jpg", attendu="Le modèle d'image propose « Conducteur / câble manquant » (environ 95 %). Gemini est d'accord.",
        titre="Conducteur manquant sur câble 3 conducteurs, ligne WR-05", client="BMW-REG-3301", sev="Critique", lot="L26-5521", serie="SN-26-005521",
        prod="8000", defect="120", ligne="WR-05",
        desc="Le client signale un câble 3 conducteurs livré avec un conducteur en moins. La coupe réalisée à réception du lot L26-5521 montre deux conducteurs au lieu de trois. 120 pièces sur 8 000 concernées. Photo de la coupe jointe.",
        d1=["Production : Ines Gharbi", "Méthodes : Hichem Saidi", "Qualité : Aya Mabrouk"],
        pilote_confinement="Ines Gharbi",
        d3=[("Bloquer les expéditions", "Karim Jebali (expédition)", "Quai d'expédition", "Palettes du lot L26-5521 bloquées au quai, étiquette « bloqué qualité » posée."),
            ("Quarantaine du lot / stock / WIP", "Salma Ayari (magasin)", "Magasin B, allée 4", "Stock et en-cours du lot L26-5521 déplacés en zone de quarantaine, 3 tourets."),
            ("Tri 100 % des pièces à risque", "Aya Mabrouk (qualité)", "Poste de contrôle WR-05", "Coupe de contrôle sur chaque bout de touret : 120 pièces défectueuses isolées sur 8 000 triées."),
            ("Informer le client", "Aya Mabrouk (qualité)", "Qualité client", "Message envoyé à BMW-REG-3301 avec la photo de la coupe et les lots concernés."),
            ("Contrôler les lots en transit", "Karim Jebali (expédition)", "Transit", "Aucun autre lot de cette référence en transit.")],
        ishikawa=[("Machine", "Rupture d'un conducteur non détectée sur la ligne de câblage", True),
                  ("Machine", "Capteur de présence des conducteurs non réglé sur cette référence", False),
                  ("Méthode", "Comptage des conducteurs non vérifié au démarrage de l'ordre", False),
                  ("Main-d'œuvre", "Bobine de conducteur non chargée par l'opérateur au changement de poste", False),
                  ("Mesure", "Contrôle visuel de la coupe absent en fin de ligne", False),
                  ("Milieu", "Éclairage insuffisant au poste de chargement des bobines", False)],
        pareto=[("Rupture non détectée", 9, 7, 7), ("Capteur non réglé", 9, 6, 6), ("Comptage non vérifié", 9, 5, 6),
                ("Bobine non chargée", 9, 3, 5), ("Pas de contrôle de la coupe", 9, 4, 8), ("Éclairage insuffisant", 9, 2, 4)],
        why_occ=["Un conducteur est absent du câble livré.", "Un conducteur s'est rompu pendant le câblage sans arrêt de la ligne.",
                 "La rupture n'a pas déclenché l'alarme de la ligne.", "Le capteur de présence des conducteurs n'est pas réglé sur cette référence.",
                 "La liste de contrôle de démarrage ne prévoit pas de vérifier le capteur."],
        why_det=["Le câble incomplet n'a pas été arrêté avant l'expédition.", "Le comptage des conducteurs n'est pas fait en fin de ligne.",
                 "L'opérateur ne coupe pas d'échantillon pour contrôler la coupe.", "Le plan de contrôle ne contient pas de comptage des conducteurs.",
                 "Le défaut n'avait jamais été rencontré, donc aucun contrôle n'a été conçu."],
        root_occ="La liste de contrôle de démarrage ne prévoit pas de vérifier le capteur de présence des conducteurs.",
        root_det="Le plan de contrôle ne prévoit aucun comptage des conducteurs en fin de ligne.",
        capa_titre="Vérifier la présence de tous les conducteurs à chaque ordre",
        capa_desc="Ajouter la vérification du capteur de présence au démarrage et un comptage des conducteurs en fin de ligne, sur toutes les lignes WR.",
        capa=[("Régler et tester le capteur de présence sur la référence", "Méthodes (Hichem Saidi) règle le capteur et fait un essai avec un conducteur retiré : l'alarme doit arrêter la ligne. Preuve : photo de l'essai.", "Occurrence"),
              ("Ajouter le contrôle du capteur à la liste de démarrage", "Méthodes met à jour la check-list de démarrage de la ligne WR-05. Critère : le point est coché à chaque ordre. Preuve : PDF de la check-list.", "Occurrence"),
              ("Introduire le comptage des conducteurs en fin de ligne", "Qualité (Aya Mabrouk) ajoute au plan de contrôle une coupe d'échantillon par touret avec comptage. Preuve : plan de contrôle révisé.", "Détection"),
              ("Former les opérateurs au nouveau contrôle", "Production (Ines Gharbi) forme les 3 équipes. Critère : 100 % des opérateurs signent la feuille de présence. Preuve : feuille signée.", "Détection")],
        d6_lots="LOT-26-5530, LOT-26-5534, LOT-26-5541", d6_note="3 lots suivants contrôlés par coupe sur chaque touret : 3 conducteurs présents, 0 défaut.",
        d7="Check-list de démarrage et comptage des conducteurs étendus aux lignes WR-01 à WR-06 ; plan de contrôle recopié sur les postes n°2 et n°4.",
        d8="Merci à production et méthodes. Capteur réglé, comptage en place sur toutes les lignes WR. Dossier prêt pour envoi à BMW-REG-3301.",
    ),
    dict(
        n=2, titre_court="Fils tordus", classe="bent-wires", code="COPPER_BENT", code_fr="Brins de cuivre tordus / pliés",
        photo="CVT-BENTWI-05.jpg", attendu="Le modèle d'image propose « Brins de cuivre tordus / pliés » (environ 93 %). C'est la classe la plus fragile du modèle : voir l'annexe.",
        titre="Brins de cuivre tordus visibles à la coupe, ligne WR-02", client="VW-WOL-2044", sev="Élevée", lot="L26-6102", serie="SN-26-006102",
        prod="6000", defect="45", ligne="WR-02",
        desc="Le client constate des brins de cuivre tordus et dressés sur la coupe d'un câble 3 conducteurs du lot L26-6102. 45 pièces sur 6 000. Photo de la coupe jointe.",
        d1=["Production : Ines Gharbi", "Méthodes : Mehdi Chaabane", "Qualité : Aya Mabrouk"],
        pilote_confinement="Ines Gharbi",
        d3=[("Bloquer les expéditions", "Karim Jebali (expédition)", "Quai d'expédition", "Lot L26-6102 bloqué, aucune palette ne part."),
            ("Quarantaine du lot / stock / WIP", "Salma Ayari (magasin)", "Magasin B", "Stock et en-cours du lot déplacés en quarantaine, 2 tourets."),
            ("Tri 100 % des pièces à risque", "Aya Mabrouk (qualité)", "Poste de contrôle WR-02", "Contrôle visuel de la coupe à chaque bout de touret : 45 pièces écartées sur 6 000."),
            ("Informer le client", "Aya Mabrouk (qualité)", "Qualité client", "Client VW-WOL-2044 informé, photo et lots concernés transmis."),
            ("Contrôler les lots en transit", "Karim Jebali (expédition)", "Transit", "Un lot de la même référence en transit : contrôlé, conforme.")],
        ishikawa=[("Machine", "Guide ou filière usé qui déforme les brins au câblage", True),
                  ("Machine", "Tension de câblage variable pendant la marche de la ligne", False),
                  ("Méthode", "Pas de câblage non vérifié au changement de bobine", False),
                  ("Matière", "Brins trop souples sur la bobine d'origine", False),
                  ("Mesure", "Aucun contrôle de la coupe en fin de bobine", False),
                  ("Main-d'œuvre", "Réglage de la tension fait à l'œil par l'opérateur", False)],
        pareto=[("Guide / filière usé", 8, 7, 6), ("Tension variable", 8, 6, 6), ("Pas de câblage non vérifié", 8, 5, 6),
                ("Brins trop souples", 8, 3, 5), ("Pas de contrôle de la coupe", 8, 4, 8), ("Réglage à l'œil", 8, 4, 5)],
        why_occ=["Des brins de cuivre sont tordus à la sortie de la ligne de câblage.", "La tension de câblage varie pendant la marche de la ligne.",
                 "Le guide de la filière est usé et accroche les brins.", "Son remplacement n'est pas planifié.",
                 "Le plan de maintenance ne fixe aucun seuil d'usure pour ce guide."],
        why_det=["Le défaut n'a pas été vu avant l'expédition.", "Le contrôle visuel de la coupe n'est fait qu'en début d'ordre.",
                 "Aucun contrôle de la coupe n'est prévu en fin de bobine.", "Le plan de contrôle ne couvre que le diamètre et la résistance.",
                 "La torsion des brins n'est pas un critère du plan de contrôle."],
        root_occ="Le plan de maintenance ne fixe aucun seuil d'usure ni remplacement préventif pour le guide de filière.",
        root_det="La torsion des brins n'est pas un critère du plan de contrôle et la coupe n'est pas contrôlée en fin de bobine.",
        capa_titre="Maîtriser l'usure des guides et contrôler la coupe",
        capa_desc="Fixer un seuil d'usure des guides de filière avec remplacement préventif, et contrôler la coupe en fin de bobine.",
        capa=[("Remplacer le guide de filière de la ligne WR-02", "Méthodes remplace le guide usé et note le relevé de cotes. Critère : cotes dans la tolérance. Preuve : fiche de relevé signée.", "Occurrence"),
              ("Fixer un seuil d'usure et un remplacement préventif", "Maintenance ajoute le seuil au plan de maintenance de toutes les lignes WR. Preuve : plan de maintenance révisé.", "Occurrence"),
              ("Ajouter la coupe de contrôle en fin de bobine", "Qualité ajoute un critère « brins tordus » et une coupe de contrôle par bobine. Preuve : plan de contrôle révisé.", "Détection"),
              ("Former les opérateurs au critère « brins tordus »", "Production forme les équipes avec des photos de référence. Critère : feuille de présence complète. Preuve : feuille signée.", "Détection")],
        d6_lots="LOT-26-6110, LOT-26-6115, LOT-26-6121", d6_note="3 lots suivants contrôlés avec coupe de contrôle par bobine : aucun brin tordu, 0 défaut.",
        d7="Seuil d'usure et remplacement préventif étendus aux guides des lignes WR-01 à WR-06 ; critère « brins tordus » ajouté au plan de contrôle des postes n°2 et n°4.",
        d8="Merci à production et maintenance. Guide remplacé, seuil d'usure défini, coupe contrôlée en fin de bobine. Dossier prêt pour VW-WOL-2044.",
    ),
    dict(
        n=3, titre_court="Isolant intérieur coupé", classe="cut-inner-insulation", code="CUT_INSULATION", code_fr="Coupure / Entaille sur gaine",
        photo="CVT-CUTINN-12.jpg", attendu="Le modèle d'image propose « Coupure / Entaille sur gaine » (environ 93 %). Attention : le code existe déjà, la distinction intérieur / extérieur se fait dans le texte.",
        titre="Isolant d'un conducteur entaillé à l'intérieur du câble, ligne EXT-01", client="RENAULT-SAN", sev="Élevée", lot="L26-7240", serie="SN-26-007240",
        prod="10000", defect="60", ligne="EXT-01",
        desc="Le client trouve l'isolant d'un des conducteurs entaillé à l'intérieur du câble, cuivre apparent, sur le lot L26-7240. 60 pièces sur 10 000. Photo de la coupe jointe.",
        d1=["Production : Amine Ben Youssef", "Méthodes : Hichem Saidi", "Qualité : Aya Mabrouk"],
        pilote_confinement="Amine Ben Youssef",
        d3=[("Bloquer les expéditions", "Karim Jebali (expédition)", "Quai d'expédition", "Lot L26-7240 bloqué au quai."),
            ("Quarantaine du lot / stock / WIP", "Salma Ayari (magasin)", "Magasin B", "Stock et en-cours du lot mis en quarantaine, 4 tourets."),
            ("Tri 100 % des pièces à risque", "Aya Mabrouk (qualité)", "Poste de contrôle EXT-01", "Découpe de contrôle de chaque touret : 60 pièces entaillées écartées sur 10 000."),
            ("Informer le client", "Aya Mabrouk (qualité)", "Qualité client", "RENAULT-SAN informé avec la photo de la coupe."),
            ("Contrôler les lots en transit", "Karim Jebali (expédition)", "Transit", "Aucun lot en transit pour cette référence.")],
        ishikawa=[("Machine", "Un guide de câblage présente une arête vive qui entaille l'isolant", True),
                  ("Méthode", "L'état des guides n'est pas contrôlé au changement de bobine", False),
                  ("Matière", "Isolant trop mince sur une partie de la bobine", False),
                  ("Mesure", "L'essai d'étincelage ne voit pas une entaille qui ne traverse pas l'isolant", False),
                  ("Main-d'œuvre", "Manipulation du conducteur sans protection lors du changement de bobine", False),
                  ("Milieu", "Présence de copeaux métalliques près du poste de câblage", False)],
        pareto=[("Guide à arête vive", 8, 7, 6), ("Guides non contrôlés", 8, 6, 6), ("Isolant trop mince", 8, 3, 5),
                ("Étincelage aveugle à l'entaille", 8, 4, 8), ("Manipulation sans protection", 8, 3, 4), ("Copeaux métalliques", 8, 2, 4)],
        why_occ=["L'isolant d'un conducteur est entaillé à l'intérieur du câble.", "Le conducteur frotte contre un bord vif pendant le câblage.",
                 "Un guide de câblage présente une arête abîmée.", "L'état des guides n'est pas contrôlé au changement de bobine.",
                 "La check-list de changement de bobine ne contient pas ce point."],
        why_det=["L'entaille n'a pas été détectée en sortie de ligne.", "L'essai d'étincelage ne voit pas une coupure qui ne traverse pas l'isolant.",
                 "Aucun contrôle de la coupe n'est fait à l'intérieur du câble.", "Le plan de contrôle ne prévoit pas de découpe d'échantillon par ordre.",
                 "La fréquence des coupes de contrôle n'a jamais été définie."],
        root_occ="La check-list de changement de bobine ne prévoit pas de contrôler l'état des guides de câblage.",
        root_det="Le plan de contrôle ne prévoit pas de découpe d'échantillon par ordre pour voir l'intérieur du câble.",
        capa_titre="Contrôler les guides et couper un échantillon par ordre",
        capa_desc="Ajouter le contrôle des guides au changement de bobine et une découpe d'échantillon par ordre de fabrication.",
        capa=[("Remplacer le guide à arête vive", "Méthodes remplace le guide et contrôle l'état de surface. Critère : aucune arête au contrôle visuel et au toucher. Preuve : photo avant / après.", "Occurrence"),
              ("Ajouter le contrôle des guides à la check-list", "Méthodes ajoute ce point à la check-list de changement de bobine. Preuve : check-list révisée.", "Occurrence"),
              ("Définir la découpe d'échantillon par ordre", "Qualité définit une coupe par ordre et sa fréquence dans le plan de contrôle. Preuve : plan de contrôle révisé.", "Détection"),
              ("Former les opérateurs de coupe", "Production forme les équipes à la lecture d'une coupe. Critère : feuille de présence complète. Preuve : feuille signée.", "Détection")],
        d6_lots="LOT-26-7251, LOT-26-7255, LOT-26-7262", d6_note="3 lots suivants avec découpe d'échantillon par ordre : aucune entaille, 0 défaut.",
        d7="Contrôle des guides et découpe d'échantillon étendus aux lignes EXT-01 et EXT-02 ; check-list de changement de bobine recopiée sur les postes n°2 et n°4.",
        d8="Merci à production et méthodes. Guides contrôlés, découpe d'échantillon en place sur les lignes EXT. Dossier prêt pour RENAULT-SAN.",
    ),
    dict(
        n=4, titre_court="Gaine extérieure coupée", classe="cut-outer-insulation", code="CUT_INSULATION", code_fr="Coupure / Entaille sur gaine",
        photo="CVT-CUTOUT-11.jpg", attendu="Le modèle d'image propose « Coupure / Entaille sur gaine » (environ 73 %, confiance moyenne : l'application demande de vérifier le code).",
        titre="Gaine extérieure coupée sur une partie de la circonférence, ligne CUT-02", client="YAZAKI-GAFSA", sev="Moyenne", lot="L26-8315", serie="SN-26-008315",
        prod="5000", defect="30", ligne="CUT-02",
        desc="Le client relève une coupure de la gaine extérieure sur une partie de la circonférence du câble, lot L26-8315. 30 pièces sur 5 000. Photo de la coupe jointe.",
        d1=["Production : Hichem Saidi", "Méthodes : Mehdi Chaabane", "Qualité : Aya Mabrouk"],
        pilote_confinement="Hichem Saidi",
        d3=[("Bloquer les expéditions", "Karim Jebali (expédition)", "Quai d'expédition", "Lot L26-8315 bloqué au quai."),
            ("Quarantaine du lot / stock / WIP", "Salma Ayari (magasin)", "Magasin A", "Stock et en-cours du lot en quarantaine, 2 tourets."),
            ("Tri 100 % des pièces à risque", "Aya Mabrouk (qualité)", "Poste de contrôle CUT-02", "Inspection visuelle de la gaine sur toute la longueur : 30 pièces coupées écartées sur 5 000."),
            ("Informer le client", "Aya Mabrouk (qualité)", "Qualité client", "YAZAKI-GAFSA informé avec la photo."),
            ("Contrôler les lots en transit", "Karim Jebali (expédition)", "Transit", "Aucun autre lot en transit.")],
        ishikawa=[("Machine", "Un galet de guidage appuie trop sur la gaine à la sortie de l'équipement", True),
                  ("Méthode", "Le réglage du galet n'est pas vérifié après chaque changement de produit", False),
                  ("Matière", "Gaine plus rigide que d'habitude sur cette coulée", False),
                  ("Mesure", "L'inspection visuelle de la gaine n'est pas systématique", False),
                  ("Main-d'œuvre", "Réglage du galet fait de mémoire, sans gamme", False),
                  ("Milieu", "Température d'atelier basse qui durcit la gaine", False)],
        pareto=[("Galet trop serré", 6, 7, 6), ("Réglage non vérifié", 6, 6, 6), ("Gaine plus rigide", 6, 3, 5),
                ("Inspection non systématique", 6, 5, 8), ("Réglage de mémoire", 6, 4, 5), ("Atelier trop froid", 6, 2, 4)],
        why_occ=["La gaine extérieure est coupée sur une partie de sa circonférence.", "La gaine est entaillée au passage dans l'équipement de sortie.",
                 "Un galet de guidage est mal réglé et appuie sur la gaine.", "Le réglage n'est pas vérifié après chaque changement de produit.",
                 "La gamme de réglage ne précise pas la pression maximale du galet."],
        why_det=["La coupure n'a pas été détectée avant l'emballage.", "L'inspection visuelle de la gaine n'est pas systématique.",
                 "Aucun poste ne contrôle la gaine sur toute la longueur du touret.", "Le contrôle se fait par sondage sur les premiers mètres seulement.",
                 "Le plan de contrôle ne définit pas de critère d'acceptation pour les coupures de gaine."],
        root_occ="La gamme de réglage ne précise pas la pression maximale du galet de guidage.",
        root_det="Le plan de contrôle ne définit pas de critère d'acceptation ni de contrôle sur toute la longueur pour les coupures de gaine.",
        capa_titre="Fixer la pression du galet et contrôler toute la longueur",
        capa_desc="Préciser la pression maximale du galet dans la gamme de réglage et contrôler la gaine sur toute la longueur du touret.",
        capa=[("Régler le galet et mesurer la pression", "Méthodes règle le galet de la ligne CUT-02 et relève la pression. Critère : pression sous le maximum défini. Preuve : relevé signé.", "Occurrence"),
              ("Ajouter la pression maximale à la gamme de réglage", "Méthodes met à jour la gamme de réglage. Preuve : gamme révisée.", "Occurrence"),
              ("Définir le critère d'acceptation des coupures de gaine", "Qualité ajoute le critère et la fréquence de contrôle au plan de contrôle. Preuve : plan de contrôle révisé.", "Détection"),
              ("Mettre en place l'inspection sur toute la longueur", "Production inspecte la gaine à l'enroulement. Critère : 100 % des tourets inspectés. Preuve : fiche d'inspection.", "Détection")],
        d6_lots="LOT-26-8320, LOT-26-8326, LOT-26-8333", d6_note="3 lots suivants inspectés sur toute la longueur : aucune coupure, 0 défaut.",
        d7="Pression maximale du galet et inspection sur toute la longueur étendues aux lignes CUT-01 et CUT-02 ; gamme recopiée sur les postes n°2 et n°4.",
        d8="Merci à production et méthodes. Galet réglé, gamme et plan de contrôle mis à jour. Dossier prêt pour YAZAKI-GAFSA.",
    ),
]


def shade(par, color="F1F5F9"):
    ppr = par._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    ppr.append(shd)


def block(doc, lines, color="F1F5F9"):
    """Bloc à copier-coller : police à chasse fixe, fond gris."""
    for ln in (lines if isinstance(lines, list) else [lines]):
        p = doc.add_paragraph()
        r = p.add_run(ln)
        r.font.name = "Consolas"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        r.font.size = Pt(9.5)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.left_indent = Cm(0.3)
        shade(p, color)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def table(doc, header, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(9.5)
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:fill"), "DCE6F2")
        c._tc.get_or_add_tcPr().append(shd)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(str(v))
            r.font.size = Pt(9.5)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def h(doc, text, level):
    p = doc.add_heading(text, level)
    for r in p.runs:
        r.font.color.rgb = NAVY
    return p


def para(doc, text, bold=False, italic=False, size=10.5):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold, r.italic = bold, italic
    r.font.size = Pt(size)
    return p


def bullets(doc, items):
    for it in items:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(it).font.size = Pt(10.5)


def claim(doc, c):
    doc.add_page_break()
    h(doc, f"Réclamation {c['n']} : {c['titre_court']}", 1)
    table(doc, ["Point", "Contenu"], [("Classe du modèle d'image", c["classe"]), ("Code de défaut attendu", f"{c['code']} ({c['code_fr']})"),
                                      ("Photo à joindre", c["photo"] + "  (dans photos-test-cv.zip)"), ("Résultat attendu de l'analyse d'image", c["attendu"])], [5, 11])
    if (PHOTOS / c["photo"]).exists():
        doc.add_picture(str(PHOTOS / c["photo"]), width=Cm(5.2))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.LEFT

    h(doc, "D0 : Fiche de la réclamation (formulaire « Nouvelle réclamation »)", 2)
    para(doc, "Étape 1 : choisir « Réclamation client », joindre la photo, attendre la suggestion de l'analyse d'image puis « Confirmer ce code ».")
    table(doc, ["Champ", "À saisir"], [("Titre de la réclamation", c["titre"]), ("ID client", c["client"]), ("Type de défaut", c["code_fr"] + f"  (code {c['code']})"),
                                      ("Niveau de sévérité", c["sev"]), ("Étape 2 : N° de lot", c["lot"]), ("N° de série", c["serie"]),
                                      ("Quantité produite", c["prod"]), ("Quantité défectueuse", c["defect"]), ("Date de détection", "date du jour")], [5, 11])
    para(doc, "Étape 3 : description détaillée (copier-coller) :", bold=True)
    block(doc, c["desc"])
    para(doc, "Ne pas assigner à un employé pendant la démonstration, sauf si vous voulez montrer la recommandation : l'assignation notifie la personne choisie.", italic=True, size=9.5)
    para(doc, "Ensuite : « Valider la fiche et la date estimée », puis « Démarrer l'analyse » avec :", bold=True)
    block(doc, [f"Poste / ligne de production : {c['ligne']}", "Équipe / shift : Matin", "Remarques : Réclamation de démonstration."])

    h(doc, "D1 : Qui s'occupe ?", 2)
    para(doc, "Champ « Qui vous aide ? » (le pilote est déjà rempli) :")
    block(doc, c["d1"])

    h(doc, "D2 : Quel est le problème ?", 2)
    para(doc, "Rien à saisir : l'étape reprend la fiche de la réclamation. Cliquer sur « Continuer ».")

    h(doc, "D3 : Protéger le client maintenant (outil « Confinement »)", 2)
    para(doc, "Qui pilote le confinement sur la ligne ?  →  " + c["pilote_confinement"])
    table(doc, ["Action", "Qui l'a exécutée", "Où", "Bref compte-rendu"], [(a, w, o, r) for a, w, o, r in c["d3"]], [3.6, 3.4, 3.2, 6])
    para(doc, "Pour chaque action : renseigner qui / où / compte-rendu, puis passer le statut à « Fait ». Pour le tri 100 %, saisir la quantité triée. Phrase de confirmation à cocher :")
    block(doc, "Je confirme : plus aucune pièce non-conforme ne peut partir.")

    h(doc, "D4 : Trouver la vraie cause", 2)
    para(doc, "a) Ishikawa : ajouter chaque cause dans sa famille 6M, marquer « Prioritaire » la cause racine, puis « Enregistrer le diagramme ».", bold=True)
    table(doc, ["Famille", "Cause à ajouter", "Prioritaire"], [(f, t, "oui" if r else "") for f, t, r in c["ishikawa"]], [3, 11.5, 2])
    para(doc, "b) Pareto : le Pareto rétrospectif se calcule seul à partir de l'historique. Pour le Pareto prospectif, noter chaque cause de 1 à 10 :", bold=True)
    table(doc, ["Cause", "Gravité", "Fréquence", "Détection", "Criticité"], [(n, s, o, d, s * o * d) for n, s, o, d in c["pareto"]], [6.5, 2.4, 2.6, 2.6, 2.4])
    para(doc, "Une cause de gravité 9 ou 10 est signalée en priorité haute même si sa criticité est faible. Cliquer « Retenir » pour garder la cause prioritaire.", italic=True, size=9.5)
    para(doc, "c) 5 Pourquoi (le coach IA évalue chaque réponse : répondre par des faits, jamais « erreur humaine »).", bold=True)
    para(doc, "Branche Occurrence, réponses dans l'ordre :")
    block(doc, [f"{i}. {t}" for i, t in enumerate(c["why_occ"], 1)])
    para(doc, "Branche Détection, réponses dans l'ordre :")
    block(doc, [f"{i}. {t}" for i, t in enumerate(c["why_det"], 1)])
    para(doc, "Cause racine Occurrence :")
    block(doc, c["root_occ"])
    para(doc, "Cause racine Détection :")
    block(doc, c["root_det"])
    para(doc, "Puis « Terminer & soumettre ». Un administrateur valide l'analyse (compte administrateur : Validations).", italic=True, size=9.5)

    h(doc, "D5 : Corriger et prouver (plan CAPA)", 2)
    para(doc, "Titre du plan CAPA :")
    block(doc, c["capa_titre"])
    para(doc, "Description du plan :")
    block(doc, c["capa_desc"])
    table(doc, ["Titre de l'action", "Description (qui, critère, preuve)", "Cause visée"], [(a, d, k) for a, d, k in c["capa"]], [4.6, 9, 2.4])
    para(doc, "Terminer chaque action, joindre une preuve (une photo ou un PDF quelconque convient pour la démonstration), puis soumettre. Un administrateur valide le plan : le D6 s'ouvre ensuite.", italic=True, size=9.5)

    h(doc, "D6 : Vérifier que ça tient", 2)
    block(doc, [f"Lots contrôlés : {c['d6_lots']}", "Défauts du même type : 0", f"Notes : {c['d6_note']}"])

    h(doc, "D7 : Éviter que ça revienne ailleurs", 2)
    para(doc, "Champ « Qu'avez-vous étendu aux autres postes ? » :")
    block(doc, c["d7"])

    h(doc, "D8 : Clôturer et envoyer au client", 2)
    para(doc, "Mot de clôture pour l'équipe :")
    block(doc, c["d8"])
    para(doc, "Puis : « Générer le PDF » (rapport 8D client), relire l'aperçu, « Soumettre » à l'administrateur. L'administrateur clôture.")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    doc = Document()
    sec = doc.sections[0]
    sec.left_margin = sec.right_margin = Cm(2)
    sec.top_margin = sec.bottom_margin = Cm(1.8)
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(10.5)

    t = doc.add_heading("SIGRC : réclamations de démonstration et textes 8D à copier-coller", 0)
    for r in t.runs:
        r.font.color.rgb = NAVY
    para(doc, "Démonstration devant le Quality Manager. Quatre réclamations, une par classe du modèle d'image, avec tous les textes de l'étape D0 à l'étape D8.", bold=True)
    para(doc, "Les textes sont des données de test inventées pour la démonstration : ce ne sont pas des faits de l'usine Coficab.", italic=True)

    h(doc, "1. Avant la démonstration (à faire la veille)", 1)
    bullets(doc, [
        "Lancer l'application et vérifier : interface http://localhost:3001, API plans http://localhost:5129/health, service ML http://localhost:8002/health, service d'image http://localhost:5000/health (tous en « ok »).",
        "Décompresser photos-test-cv.zip dans un dossier facile à trouver (48 photos et correspondance.csv).",
        "Avoir deux comptes : un super-administrateur pour créer et un administrateur pour valider (analyse D4, plan CAPA D5, clôture D8). Je n'ai pas vérifié si l'application refuse qu'un même compte valide son propre dossier : essayer à l'avance.",
        "Vérifier la clé Gemini et le quota (le second avis de l'image et le coach des 5 Pourquoi en dépendent). Sans clé, l'application garde le modèle d'image seul.",
        "Faire un essai complet avec la réclamation 1 la veille, puis archiver les dossiers d'essai (bouton « Archiver »), rien n'est supprimé.",
    ])
    h(doc, "2. Déroulé conseillé (environ 20 minutes)", 1)
    table(doc, ["Minutes", "Quoi", "Ce qu'on montre"], [
        ("0 à 3", "Réclamation 1 : photo, suggestion, formulaire", "Le modèle d'image et le second avis proposent le même code ; recommandations IA, délai estimé, Pareto en direct."),
        ("3 à 8", "Réclamation 1 : D1 à D4", "Confinement, Ishikawa, Pareto prospectif, 5 Pourquoi avec le coach."),
        ("8 à 12", "Réclamation 1 : D5 à D8", "Plan CAPA avec preuves, vérification, PDF client."),
        ("12 à 17", "Réclamations 2 à 4 : fiche seulement", "La détection sur les trois autres classes ; montrer une photo moins bien reconnue pour expliquer la validation par l'ingénieur."),
        ("17 à 20", "Pilotage", "Tableau de bord, Pareto, alertes, assistant qualité."),
    ], [2.2, 5.5, 8.5])
    para(doc, "Si le temps manque : ne faire que les réclamations 1 et 3 de bout en bout ; les autres servent à montrer la détection d'image.", italic=True)

    h(doc, "3. Ce qu'il faut dire honnêtement", 1)
    bullets(doc, [
        "Les modèles sont entraînés sur des données de référence et sur des jeux publics d'images, pas sur l'historique réel de Coficab. Les performances sont à mesurer avec les vraies données.",
        "Le modèle d'image reconnaît les bons codes dans 41 cas sur 48 sur les photos de test (voir l'annexe) ; la classe « fils tordus » est la plus fragile (7 sur 12).",
        "Le jeu d'images vient de seulement 14 photos d'origine, augmentées : le score est un indice, pas une garantie.",
        "Le modèle de délai gagne environ 5 % sur le calcul de base ; la recommandation du responsable a une AUC d'environ 0,78. Ce sont des aides à la décision : la personne décide.",
        "Les vrais chiffres de Coficab seront importés ensuite ; les modèles se réentraînent en une commande.",
    ])

    for c in CLAIMS:
        claim(doc, c)

    doc.add_page_break()
    h(doc, "Annexe : résultat du modèle d'image sur les 48 photos de test", 1)
    para(doc, "Photos tirées de quatre photos d'origine (003, 004, 007, 008) que le modèle n'a pas vues à l'entraînement. Le code de défaut proposé est comparé au code attendu.")
    table(doc, ["Classe", "Photos", "Bon code", "Autre code", "Sans proposition"], [
        ("Conducteur manquant (missing-cable)", 12, 11, 1, 0), ("Isolant intérieur coupé (cut-inner)", 12, 12, 0, 0),
        ("Gaine extérieure coupée (cut-outer)", 12, 11, 0, 1), ("Fils tordus (bent-wires)", 12, 7, 4, 1), ("Total", 48, 41, 5, 2)], [7, 2, 2.4, 2.4, 3])
    para(doc, "Cas à connaître : la photo CVT-CUTINN-02 montre à la fois un isolant déchiré et des brins pliés. Le modèle propose la coupure, Gemini propose les brins pliés : les deux réponses sont défendables, c'est à l'ingénieur de trancher. Les fils tordus sont parfois pris pour une coupure (CVT-BENTWI-01, 06, 07, 08).", size=10)
    h(doc, "Fichiers de la démonstration", 2)
    bullets(doc, ["photos-test-cv.zip : les 48 photos et correspondance.csv (classe et code attendus).",
                  "import-historique-cv-test.xlsx : 48 dossiers clôturés au format de l'import d'historique (page « Importer l'historique », administrateur).",
                  "Retrait des données de test : archiver le lot d'import ; scripts de retour en arrière dans ml-service/ (rollback_enrich_cv_test.sql)."])

    out = OUT / "Dossier_demonstration_reclamations_8D.docx"
    doc.save(out)
    print("écrit", out)


if __name__ == "__main__":
    main()
