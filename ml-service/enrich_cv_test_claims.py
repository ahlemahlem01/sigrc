"""Enriches the 48 test claims of cv_test_import/ (already imported, marker "(dossier de test CV)") with what the history import cannot carry:
an Ishikawa analysis, a 5 Why analysis (occurrence and detection branches) and the S / O / D ratings of the causes (prospective Pareto).

    python enrich_cv_test_claims.py export.txt  > enrich_cv_test.sql      # export.txt: rows exported by the query in the README below

Insert-only: nothing existing is changed except the three rating columns of the 144 imported causes (a backup table is made first).
Rollback: rollback_enrich_cv_test.sql archives the analyses (IsArchived = 1) and restores the ratings from the backup table.
Most dossiers get validated analyses (about 85 %), the rest stay in progress / pending validation / draft, as in real life.
Every text is generated test data for the test claims, not Coficab history."""
from __future__ import annotations

import random
import sys
import uuid
from datetime import datetime, timedelta

rnd = random.Random(30112026)
ISH_AUTHORS = ["Karim Mansour", "Leila Trabelsi", "Admin Coficab"]
FW_AUTHORS = ["Hichem Saidi", "Meriem Zouari", "Omar Belhaj", "Karim Jebali"]
VALIDATORS = ["Leila Trabelsi", "Karim Mansour", "Admin Coficab"]

# per class: (occurrence chain of 5 answers, detection chain of 5 answers); question = "Pourquoi ?" with the previous answer
CHAINS = {
    "bent": (
        ["Les brins sont tordus à la sortie de la ligne de câblage.",
         "La tension de câblage varie pendant la marche de la ligne.",
         "Le guide de la filière est usé et accroche les brins.",
         "Son remplacement n'est pas planifié.",
         "Le plan de maintenance ne fixe aucun seuil d'usure pour ce guide."],
        ["Le défaut n'a pas été vu avant l'expédition.",
         "Le contrôle visuel de la coupe n'est fait qu'en début d'ordre.",
         "Aucun contrôle de la coupe n'est prévu en fin de bobine.",
         "Le plan de contrôle ne couvre que le diamètre et la résistance.",
         "La torsion des brins n'est pas un critère du plan de contrôle."]),
    "inner": (
        ["L'isolant d'un conducteur est entaillé à l'intérieur du câble.",
         "Le conducteur frotte contre un bord vif pendant le câblage.",
         "Un guide de câblage présente une arête abîmée.",
         "L'état des guides n'est pas contrôlé au changement de bobine.",
         "La check-list de changement de bobine ne contient pas ce point."],
        ["L'entaille n'a pas été détectée en sortie de ligne.",
         "L'essai d'étincelage ne voit pas une coupure qui ne traverse pas l'isolant.",
         "Aucun contrôle de la coupe n'est fait à l'intérieur du câble.",
         "Le plan de contrôle ne prévoit pas de découpe d'échantillon par ordre.",
         "La fréquence des coupes de contrôle n'a jamais été définie."]),
    "outer": (
        ["La gaine extérieure est coupée sur une partie de sa circonférence.",
         "La gaine est entaillée au passage dans l'équipement de sortie.",
         "Un galet de guidage est mal réglé et appuie sur la gaine.",
         "Le réglage n'est pas vérifié après chaque changement de produit.",
         "La gamme de réglage ne précise pas la pression maximale du galet."],
        ["La coupure n'a pas été détectée avant l'emballage.",
         "L'inspection visuelle de la gaine n'est pas systématique.",
         "Aucun poste ne contrôle la gaine sur toute la longueur du touret.",
         "Le contrôle se fait par sondage sur les premiers mètres seulement.",
         "Le plan de contrôle ne définit pas de critère d'acceptation pour les coupures de gaine."]),
    "missing": (
        ["Un conducteur est absent du câble livré.",
         "Un conducteur s'est rompu pendant le câblage sans arrêt de la ligne.",
         "La rupture n'a pas déclenché l'alarme de la ligne.",
         "Le capteur de présence des conducteurs n'est pas réglé sur cette référence.",
         "La liste de contrôle de démarrage ne prévoit pas de vérifier le capteur."],
        ["Le câble incomplet n'a pas été arrêté avant l'expédition.",
         "Le comptage des conducteurs n'est pas fait en fin de ligne.",
         "L'opérateur ne coupe pas d'échantillon pour contrôler la coupe.",
         "Le plan de contrôle ne contient pas de comptage des conducteurs.",
         "Le défaut n'avait jamais été rencontré, donc aucun contrôle n'a été conçu."]),
}
SEV = {"LOW": (3, 4), "MEDIUM": (5, 6), "HIGH": (7, 8), "CRITICAL": (9, 10)}


def q(s: str) -> str:
    return "N'" + s.replace("'", "''") + "'"


def kind(title: str, defect: str) -> str:
    t = title.lower()
    if defect == "COPPER_BENT":
        return "bent"
    if defect == "CABLE_MISSING":
        return "missing"
    return "inner" if ("intérieur" in t or "isolant" in t) and "extérieur" not in t else "outer"


def dt(s: str) -> datetime:
    return datetime.fromisoformat(s)


def main(path: str) -> None:
    claims, causes = [], {}
    for line in open(path, encoding="utf-8", errors="replace"):
        f = line.rstrip("\n").split("|")
        if f[0] == "CLAIM":
            claims.append(dict(id=f[1], title=f[2], sev=f[3], line=f[4], client=f[5], lot=f[6], det=dt(f[7]), closed=dt(f[8]), defect=f[9]))
        elif f[0] == "CAUSE":
            causes.setdefault(f[2], []).append(dict(id=f[1], cat=f[3], root=f[4] == "1"))
    assert len(claims) == 48, len(claims)

    out = ["SET NOCOUNT ON;", "SET XACT_ABORT ON;", "BEGIN TRAN;",
           "IF OBJECT_ID('actionplan.IshikawaCauses_avant_risques_cvtest') IS NULL",
           "  SELECT c.Id, c.RiskSeverity, c.RiskOccurrence, c.RiskDetection INTO actionplan.IshikawaCauses_avant_risques_cvtest",
           "  FROM actionplan.IshikawaCauses c JOIN actionplan.Claims cl ON cl.Id = c.ClaimId WHERE cl.Description LIKE N'%(dossier de test CV)%';"]
    n_ish_val = n_fw_val = 0
    for i, c in enumerate(claims):
        k = kind(c["title"], c["defect"])
        occ, det = CHAINS[k]
        span = max(1, (c["closed"] - c["det"]).days)
        ish_created = c["det"] + timedelta(days=min(span, rnd.randint(1, 3)), hours=rnd.randint(8, 16))
        fw_created = ish_created + timedelta(days=min(span, rnd.randint(1, 4)))
        validated_at = c["closed"] - timedelta(days=rnd.randint(0, 1)) + timedelta(hours=rnd.randint(9, 17))
        ish_ok = i % 7 != 3                   # about 85 % validated
        fw_state = "VALIDATED" if i % 9 not in (4, 8) else ("PENDING_VALIDATION" if i % 2 == 0 else "DRAFT")
        problem = f"{c['title']}. Lot {c['lot']}, client {c['client']}."
        author = rnd.choice(ISH_AUTHORS)
        validator = rnd.choice(VALIDATORS)
        cid = c["id"]
        out.append(f"IF NOT EXISTS (SELECT 1 FROM actionplan.IshikawaAnalyses WHERE ClaimId = '{cid}')")
        out.append("INSERT INTO actionplan.IshikawaAnalyses (Id, ClaimId, ProblemStatement, StatusCode, IsValidated, ValidatedBy, ValidatedAt, IsArchived, CreatedAt, CreatedBy, Categories) "
                   f"VALUES (NEWID(), '{cid}', {q(problem)}, '{'VALIDATED' if ish_ok else 'IN_PROGRESS'}', {int(ish_ok)}, "
                   f"{q(validator) if ish_ok else 'NULL'}, {q(validated_at.isoformat(sep=' ')) if ish_ok else 'NULL'}, 0, {q(ish_created.isoformat(sep=' '))}, {q(author)}, N'[]');")
        n_ish_val += ish_ok
        # ratings of the causes (prospective Pareto): severity follows the claim, occurrence / detection vary, the root cause is the worst one
        lo, hi = SEV[c["sev"]] if c["sev"] in SEV else (6, 8)
        for cause in causes.get(cid, []):
            s = rnd.randint(lo, hi)
            o = rnd.randint(6, 9) if cause["root"] else rnd.randint(2, 6)
            d = rnd.randint(5, 9) if cause["root"] else rnd.randint(2, 7)
            out.append(f"UPDATE actionplan.IshikawaCauses SET RiskSeverity = {s}, RiskOccurrence = {o}, RiskDetection = {d} "
                       f"WHERE Id = '{cause['id']}' AND RiskSeverity IS NULL;")
        # 5 Why
        fw_id = str(uuid.UUID(int=rnd.getrandbits(128), version=4)).upper()
        valid = fw_state == "VALIDATED"
        out.append(f"IF NOT EXISTS (SELECT 1 FROM actionplan.FiveWhyAnalyses WHERE ClaimId = '{cid}')")
        out.append("BEGIN")
        out.append("INSERT INTO actionplan.FiveWhyAnalyses (Id, ClaimId, ProblemStatement, RootCause, RootCauseOccurrence, RootCauseDetection, StatusCode, IsValidated, "
                   "ValidatedBy, ValidatedAt, CreatedAt, CreatedBy, LastModifiedAt, LastModifiedBy, IsArchived) "
                   f"VALUES ('{fw_id}', '{cid}', {q(problem)}, {q(occ[4]) if valid else 'NULL'}, {q(occ[4]) if valid else 'NULL'}, {q(det[4]) if valid else 'NULL'}, "
                   f"'{fw_state}', {int(valid)}, {q(validator) if valid else 'NULL'}, {q(validated_at.isoformat(sep=' ')) if valid else 'NULL'}, "
                   f"{q(fw_created.isoformat(sep=' '))}, {q(rnd.choice(FW_AUTHORS))}, {q(fw_created.isoformat(sep=' '))}, {q(author)}, 0);")
        n_steps = 5 if fw_state != "DRAFT" else rnd.randint(2, 3)
        for branch, chain in (("OCCURRENCE", occ), ("DETECTION", det)):
            for s_no in range(1, n_steps + 1):
                question = "Pourquoi le problème est-il apparu ?" if s_no == 1 and branch == "OCCURRENCE" else \
                    "Pourquoi n'a-t-il pas été détecté ?" if s_no == 1 else f"Pourquoi : {chain[s_no - 2].rstrip('.')} ?"
                out.append("INSERT INTO actionplan.FiveWhySteps (Id, AnalysisId, StepNumber, Question, Answer, IsArchived, BranchType) "
                           f"VALUES (NEWID(), '{fw_id}', {s_no}, {q(question)}, {q(chain[s_no - 1])}, 0, '{branch}');")
        out.append("END")
        n_fw_val += valid
    out.append("COMMIT;")
    out.append(f"PRINT 'ishikawa validées: {n_ish_val}/48, 5 pourquoi validés: {n_fw_val}/48';")
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
