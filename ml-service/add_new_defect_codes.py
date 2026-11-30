"""One-off (safe to run twice): adds the defect codes COPPER_BENT and CABLE_MISSING (classes bent-wires and missing-cable of the Roboflow
dataset anomaly-detection-cable) to every place that must repeat the catalogue: catalogue, narratives, reference list, translations,
label helper, class map and the test that counts the codes. Run from ml-service/."""
import json
import re
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NEW = [
    ("COPPER_BENT", "Brins de cuivre tordus / pliés", "Bent / twisted copper strands", "Fili di rame piegati / attorcigliati"),
    ("CABLE_MISSING", "Conducteur / câble manquant", "Missing conductor / cable", "Conduttore / cavo mancante"),
]


def rw(path, fn):
    raw = path.read_bytes()
    text = raw.decode("utf-8-sig")
    bom = raw.startswith(b"\xef\xbb\xbf")
    crlf = "\r\n" in text
    out = fn(text.replace("\r\n", "\n"))
    if crlf:
        out = out.replace("\n", "\r\n")
    path.write_bytes((b"\xef\xbb\xbf" if bom else b"") + out.encode("utf-8"))


# 1. catalogue
cat_path = ROOT / "ml-service" / "defect_catalog.json"
cat = json.loads(cat_path.read_text(encoding="utf-8"), object_pairs_hook=OrderedDict)
codes = [d["code"] for d in cat["defects"]]
if "COPPER_BENT" not in codes:
    i = codes.index("CABLE_CRUSHED") + 1
    for code, fr, en, it in NEW:
        cat["defects"].insert(i, OrderedDict([("code", code), ("kind", "cable"), ("fr", fr), ("en", en), ("it", it), ("count", 0),
                                              ("difficulty", 0.0), ("lines", OrderedDict([("WR", 1.0)]))]))
        i += 1
    cat_path.write_text(json.dumps(cat, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

# 2. narratives (same structure as the other defects)
nar_path = ROOT / "ml-service" / "reference-dataset" / "cable_narratives.json"
nar = json.loads(nar_path.read_text(encoding="utf-8"), object_pairs_hook=OrderedDict)
if "COPPER_BENT" not in nar["defects"]:
    nar["defects"]["COPPER_BENT"] = OrderedDict([
        ("scenarios", [
            ["Brins tordus à {zone}, {line}", "Brins de cuivre tordus ou pliés relevés sur {zone}, visibles sur la coupe du câble. Ligne {line}, lot {lot}, client {client}."],
            ["Brins pliés en sortie de {line}", "Brins déformés à la coupe, torsion irrégulière du toron. Lot {lot}, client {client}."]]),
        ("causes", [
            ["Machine", "Tension de bobinage ou de câblage mal réglée sur la ligne", True],
            ["Machine", "Guide ou filière usé qui déforme les brins", True],
            ["Method", "Réglage du pas de câblage non vérifié au changement de bobine", False],
            ["Material", "Brins trop souples sur la bobine d'origine", False]]),
        ("action", "Contrôler la tension et le pas de câblage, remplacer le guide ou la filière usés avant de relancer la ligne"),
        ("note", "Analyse en cours : tension de câblage et état des guides sur {line}."),
    ])
    nar["defects"]["CABLE_MISSING"] = OrderedDict([
        ("scenarios", [
            ["Conducteur manquant à {zone}, {line}", "Un conducteur est absent de la coupe du câble relevée sur {zone}. Ligne {line}, lot {lot}, client {client}."],
            ["Câble incomplet détecté sur {line}", "Câble multiconducteur livré avec un conducteur en moins par rapport à la spécification. Lot {lot}, client {client}."]]),
        ("causes", [
            ["Machine", "Rupture d'un conducteur non détectée sur la ligne de câblage", True],
            ["Method", "Comptage des conducteurs non vérifié au démarrage de l'ordre", True],
            ["Manpower", "Bobine de conducteur non chargée par l'opérateur", False],
            ["Measurement", "Contrôle visuel de la coupe absent en fin de ligne", False]]),
        ("action", "Vérifier la présence de tous les conducteurs au démarrage et ajouter un contrôle de la coupe en fin de ligne"),
        ("note", "Analyse en cours : présence des conducteurs et contrôle de la coupe sur {line}."),
    ])
    nar_path.write_text(json.dumps(nar, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

# 3. reference list of the application (C#)
cs = ROOT / "Coficab.Auth/Coficab.ActionPlan.Application/ReferenceLists/ProductionReferenceData.cs"


def cs_fn(t):
    if '"COPPER_BENT"' in t:
        return t
    m = re.search(r'^( *)new Entry\(ReferenceListKeys\.DefectType, "CABLE_CRUSHED", "[^"]+"\),\n', t, re.M)
    add = "".join('%snew Entry(ReferenceListKeys.DefectType, "%s", "%s"),\n' % (m.group(1), c, fr) for c, fr, _, _ in NEW)
    return t[:m.end()] + add + t[m.end():]


rw(cs, cs_fn)

# 4. translations (CABLE_CRUSHED may be the last key of the block: no trailing comma)
for lang, idx in (("fr", 1), ("en", 2), ("it", 3)):
    p = ROOT / f"coficab-auth-frontend/src/i18n/locales/{lang}.json"

    def loc_fn(t, idx=idx):
        if '"COPPER_BENT"' in t:
            return t
        m = re.search(r'^( *)"CABLE_CRUSHED": "([^"]*)"(,?)\n', t, re.M)
        ind, val, comma = m.group(1), m.group(2), m.group(3)
        lines = ['%s"CABLE_CRUSHED": "%s",\n' % (ind, val)]
        for k, n in enumerate(NEW):
            last = k == len(NEW) - 1
            lines.append('%s"%s": "%s"%s\n' % (ind, n[0], n[idx], comma if last else ","))
        return t[:m.start()] + "".join(lines) + t[m.end():]

    rw(p, loc_fn)

# 5. label helper
helper = ROOT / "coficab-auth-frontend/src/utils/defectLabel.ts"
rw(helper, lambda t: t if "COPPER_BENT" in t else t.replace("'CABLE_CRUSHED',", "'CABLE_CRUSHED', 'COPPER_BENT', 'CABLE_MISSING',", 1))

# 6. class map of the image model
cm_path = ROOT / "ml-service" / "cv_class_map.json"
cm = json.loads(cm_path.read_text(encoding="utf-8"), object_pairs_hook=OrderedDict)
cm["bent-wires"] = "COPPER_BENT"
cm["missing-cable"] = "CABLE_MISSING"
cm["_comment"] = cm["_comment"].replace(
    "bent-wires and missing-cable have no code in the catalogue yet: they are left unmapped (no proposal) until codes are created.",
    "bent-wires = bent / twisted strands -> COPPER_BENT, missing-cable = missing conductor -> CABLE_MISSING (codes created for this dataset).")
cm_path.write_text(json.dumps(cm, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

# 7. test that counts the codes
tp = ROOT / "ml-service/tests/test_defect_catalog.py"


def test_fn(t):
    t = t.replace("has_26_types", "has_28_types")
    t = t.replace("len(counts) == 26 and len(CABLE) == 21", "len(counts) == 28 and len(CABLE) == 23")
    t = t.replace('assert counts["COPPER_BURNT"] == 0 ', 'assert counts["COPPER_BURNT"] == counts["COPPER_BENT"] == counts["CABLE_MISSING"] == 0 ', 1)
    t = t.replace('if code != "COPPER_BURNT" and code not in', 'if code not in ("COPPER_BURNT", "COPPER_BENT", "CABLE_MISSING") and code not in', 1)
    return t


rw(tp, test_fn)
print("done")
