"""Builds a TEST import for the image model: claims whose defect is one of the 4 classes of the Roboflow dataset anomaly-detection-cable
(bent wires, cut inner insulation, cut outer insulation, missing cable), with one photo per claim.

    python make_cv_test_import.py

Output (ml-service/cv_test_import/):
  import-historique-cv-test.xlsx  workbook in the format of the history import (sheets Reclamations + Causes)
  photos/<Reference>.jpg           one photo per claim, to attach when testing the detection in the claim form
  correspondance.csv               reference, expected class, expected defect code, photo, original photo number

The photos come from the original photos 003, 004, 007 and 008 of the dataset, which are NOT in the training split of the model
(see build_training_set.py --dataset4): the detection test is therefore honest. Claims are marked "(dossier de test CV)" and form one
import batch: it can be archived from the import page. Every row is generated test data, not Coficab history."""
from __future__ import annotations

import csv
import json
import random
import re
import shutil
from datetime import date, timedelta
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
DS4 = HERE / "dataset4"
OUT = HERE / "cv_test_import"
HELD_OUT = {"003", "004", "007", "008"}        # original photos kept out of the training split
PER_CLASS = 12
rnd = random.Random(2026)

# class id of dataset4 -> (name, defect code, wording, lines, severity pool)
CLASSES = {
    0: ("bent-wires", "COPPER_BENT", "Brins de cuivre tordus", ["WR-01", "WR-02", "WR-03", "ASM-01"], ["Moyenne", "Haute", "Haute"]),
    1: ("cut-inner-insulation", "CUT_INSULATION", "Isolant intérieur coupé", ["EXT-01", "EXT-02", "CUT-01"], ["Haute", "Critique", "Haute"]),
    2: ("cut-outer-insulation", "CUT_INSULATION", "Gaine extérieure coupée", ["EXT-01", "EXT-02", "CUT-02"], ["Moyenne", "Haute", "Faible"]),
    3: ("missing-cable", "CABLE_MISSING", "Conducteur manquant", ["WR-04", "WR-05", "ASM-03"], ["Critique", "Haute", "Critique"]),
}
CLIENTS = ["RENAULT-SAN", "VW-WOL-2044", "BMW-REG-3301", "LEONI-MATEUR", "YAZAKI-GAFSA", "APTIV-MONASTIR", "DRAXLMAIER-SOUSSE", "COFAT-TUNIS",
           "STELLANTIS-MUL", "VALEO-TUNIS", "SUMITOMO-TN", "KROMBERG-BEJA"]
SHIFTS = ["Matin", "Après-midi", "Nuit", "Équipe A", "Équipe B"]
ZONES = ["la sortie de ligne", "la zone de câblage", "le contrôle final", "la bobine de sortie"]
TITLES = {
    0: ["Brins tordus visibles en {zone}, {line}", "Torsion irrégulière des brins sur {line}"],
    1: ["Isolant intérieur entaillé en {zone}, {line}", "Coupure de l'isolant d'un conducteur sur {line}"],
    2: ["Gaine extérieure coupée en {zone}, {line}", "Entaille de la gaine extérieure sur {line}"],
    3: ["Conducteur manquant en {zone}, {line}", "Câble incomplet : un conducteur absent sur {line}"],
}
DESCR = {
    0: "Coupe du câble : brins de cuivre tordus ou pliés, visibles sur le conducteur.",
    1: "Coupe du câble : l'isolant d'un des conducteurs est coupé, le cuivre est apparent.",
    2: "Coupe du câble : la gaine extérieure présente une coupure sur une partie de la circonférence.",
    3: "Coupe du câble : un conducteur est absent par rapport à la spécification du câble.",
}
CAT_FR = {"Machine": "Machine", "Method": "Méthode", "Material": "Matière", "Manpower": "Main-d'œuvre", "Milieu": "Milieu", "Measurement": "Mesure"}


def candidates() -> dict[int, list[tuple[Path, str]]]:
    """Single-class images of the held-out photos, per class (a photo with several defects would make the expected class ambiguous)."""
    out: dict[int, list[tuple[Path, str]]] = {c: [] for c in CLASSES}
    for split in ("train", "valid", "test"):
        for lab in sorted((DS4 / split / "labels").glob("*.txt")):
            photo = re.match(r"(\d+)", lab.name).group(1)
            cls = {int(line.split()[0]) for line in lab.read_text().splitlines() if line.strip()}
            if photo not in HELD_OUT or len(cls) != 1:
                continue
            img = next((DS4 / split / "images").glob(lab.stem + ".*"), None)
            if img is not None:
                out[cls.pop()].append((img, photo))
    return out


def main() -> None:
    nar = json.loads((HERE / "reference-dataset" / "cable_narratives.json").read_text(encoding="utf-8"))["defects"]
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "photos").mkdir(parents=True)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Reclamations"
    ws.append(["Reference", "Titre", "Client", "Type de defaut", "Gravite", "Numero de lot", "Description", "Date de detection", "Date de cloture",
               "Ligne de production", "Equipe", "Quantite produite", "Quantite defectueuse"])
    wc = wb.create_sheet("Causes")
    wc.append(["Reference", "Categorie 6M", "Description de la cause", "Cause racine (oui/non)"])
    mapping = []
    pool = candidates()
    n = 0
    for cid, (name, code, wording, lines, severities) in CLASSES.items():
        imgs = pool[cid]
        rnd.shuffle(imgs)
        if len(imgs) < PER_CLASS:
            raise SystemExit(f"{name}: only {len(imgs)} held-out single-class images")
        for k, (img, photo) in enumerate(imgs[:PER_CLASS], 1):
            n += 1
            ref = f"CVT-{name.upper().replace('-', '')[:6]}-{k:02d}"
            line = rnd.choice(lines)
            detected = date(2026, 6, 1) + timedelta(days=rnd.randint(0, 160))
            closed = detected + timedelta(days=rnd.randint(3, 21))
            title = rnd.choice(TITLES[cid]).format(zone=rnd.choice(ZONES), line=line)
            produced = rnd.choice([4000, 6000, 8000, 12000])
            ws.append([ref, title, rnd.choice(CLIENTS), code, rnd.choice(severities), f"L26{rnd.randint(1000, 9999)}",
                       f"{DESCR[cid]} Ligne {line}. (dossier de test CV)", detected.isoformat(), closed.isoformat(), line,
                       rnd.choice(SHIFTS), produced, rnd.randint(5, 60)])
            causes = nar[code]["causes"]
            for j, (cat, text, root) in enumerate(rnd.sample(causes, min(3, len(causes)))):
                wc.append([ref, CAT_FR[cat], text, "oui" if root and j == 0 else "non"])
            shutil.copyfile(img, OUT / "photos" / f"{ref}{img.suffix}")
            mapping.append([ref, name, code, f"photos/{ref}{img.suffix}", photo])
    for sheet in (ws, wc):
        for col in sheet.columns:
            sheet.column_dimensions[col[0].column_letter].width = min(60, max(len(str(c.value or "")) for c in col) + 2)
    wb.save(OUT / "import-historique-cv-test.xlsx")
    with open(OUT / "correspondance.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["reference", "classe_attendue", "code_defaut_attendu", "photo", "photo_origine"])
        w.writerows(mapping)
    print(n, "claims,", len(list((OUT / "photos").glob("*"))), "photos ->", OUT)


if __name__ == "__main__":
    main()
