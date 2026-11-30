"""Assigns the 48 imported test claims to existing employees (Ahlem Alaya included) and records whether each one was closed on time, so that
the recommendation model (which learns from claims assigned to an employee) can use them.

    python assign_cv_test_claims.py export_cv.txt > assign_cv_test.sql

Updates only AssignedToId, AssignedToName, AssignedAt and IsOnTime of the test claims (marker "(dossier de test CV)"); a backup table keeps
the previous values and rollback_enrich_cv_test.sql restores them. The employees are the ones of the application (UserProfiles).
Test data: who works on which claim and whether it was on time are generated, not Coficab history."""
from __future__ import annotations

import random
import sys
from datetime import datetime, timedelta

rnd = random.Random(30112026)
AHLEM = ("73be56bb-e980-4f22-bd1b-a9b0b59bbd58", "Ahlem Alaya")
# existing active employees (role user) per production-line family
EMPLOYEES = {
    "WR": [("453e16e4-497f-4a0e-b202-6d87c45d99bc", "Ines Gharbi"), ("1e1b26c4-4943-48ef-90d3-a419fa3163c5", "Mehdi Chaabane"),
           ("0ab874be-e5f9-455c-a4a3-478c1b51cf9b", "Salma Ayari"), ("3afb03b1-796e-484a-bd14-85c29f713007", "Omar Belhaj"),
           ("1dc3d779-9a6b-4b7d-b109-f11c99a54fcf", "Amine Ben Youssef"), ("00ac142e-5661-4602-96bc-07a4f90d5ac3", "Karim Jebali")],
    "EXT": [("5eb20282-13f1-4486-8f4e-8b273b28ce52", "Rania Bouazizi"), ("24249efd-1355-44da-8794-4a2449d95d7e", "Sami Hammami")],
    "CUT": [("a2938c23-075e-4354-9b1d-5207b36e3a9b", "Hichem Saidi"), ("9421d461-11ae-468d-bace-63f580a4dfc0", "Meriem Zouari")],
    "ASM": [("ac3de2e9-1eed-4424-b54a-c2aa4bf8c31a", "Lina Khelifi"), ("166f1b38-490b-444c-a4f9-e881d2e09c61", "Anis Kadri")],
}
TARGET_DAYS = {"LOW": 21, "MEDIUM": 14, "HIGH": 10, "CRITICAL": 7}


def q(s: str) -> str:
    return "N'" + s.replace("'", "''") + "'"


def kind(title: str, defect: str) -> str:
    t = title.lower()
    if defect == "COPPER_BENT":
        return "bent"
    if defect == "CABLE_MISSING":
        return "missing"
    return "inner" if ("intérieur" in t or "isolant" in t) and "extérieur" not in t else "outer"


def main(path: str) -> None:
    claims = []
    for line in open(path, encoding="utf-8", errors="replace"):
        f = line.rstrip("\n").split("|")
        if f[0] == "CLAIM":
            claims.append(dict(id=f[1], title=f[2], sev=f[3], line=f[4], det=datetime.fromisoformat(f[7]), closed=datetime.fromisoformat(f[8]), defect=f[9]))
    assert len(claims) == 48
    by_kind: dict[str, list] = {}
    for c in claims:
        by_kind.setdefault(kind(c["title"], c["defect"]), []).append(c)
    ahlem_ids = set()
    for items in by_kind.values():
        rnd.shuffle(items)
        ahlem_ids.update(c["id"] for c in items[:3])          # 3 per class = 12 claims for Ahlem Alaya

    out = ["SET NOCOUNT ON;", "SET XACT_ABORT ON;", "BEGIN TRAN;",
           "IF OBJECT_ID('actionplan.Claims_avant_affectation_cvtest') IS NULL",
           "  SELECT Id, AssignedToId, AssignedToName, AssignedAt, IsOnTime INTO actionplan.Claims_avant_affectation_cvtest",
           "  FROM actionplan.Claims WHERE Description LIKE N'%(dossier de test CV)%';"]
    on_time = 0
    for c in claims:
        fam = c["line"].split("-")[0]
        who = AHLEM if c["id"] in ahlem_ids else rnd.choice(EMPLOYEES.get(fam) or EMPLOYEES["WR"])
        days = (c["closed"] - c["det"]).days
        ok = days <= TARGET_DAYS.get(c["sev"], 10)
        if who == AHLEM and not ok and rnd.random() < 0.6:   # Ahlem is a reliable assignee: most of her late claims are on time here
            ok = True
        on_time += ok
        assigned_at = c["det"] + timedelta(hours=rnd.randint(7, 16))
        out.append(f"UPDATE actionplan.Claims SET AssignedToId = '{who[0]}', AssignedToName = {q(who[1])}, AssignedAt = {q(assigned_at.isoformat(sep=' '))}, "
                   f"IsOnTime = {int(ok)} WHERE Id = '{c['id']}' AND AssignedToId IS NULL;")
    out.append("COMMIT;")
    out.append(f"PRINT 'affectées: 48, à temps: {on_time}/48, Ahlem Alaya: {len(ahlem_ids)}';")
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
