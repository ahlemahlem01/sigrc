"""Sets IsOnTime of the 48 test claims from the REAL punctuality rate of the employee each one is assigned to (the rate computed on that
employee's other closed claims), instead of a rule on the duration. Generated test data. Backup / rollback: see rollback_enrich_cv_test.sql
(the table actionplan.Claims_avant_affectation_cvtest holds the previous values).

    python ontime_by_employee_cv_test.py rates.txt assignees.txt > ontime.sql      (both exported by sqlcmd, lines RATE|id|n|rate and A|claim|employee)
"""
import random
import sys

rnd = random.Random(30112026)
rates = {}
for line in open(sys.argv[1], encoding="utf-8"):
    f = line.strip().split("|")
    if f[0] == "RATE":
        rates[f[1].lower()] = float(f[3])
rows = [l.strip().split("|") for l in open(sys.argv[2], encoding="utf-8") if l.startswith("A|")]
per = {}
for _, cid, emp in rows:
    per.setdefault(emp.lower(), []).append(cid)
out = ["SET NOCOUNT ON;", "SET XACT_ABORT ON;", "BEGIN TRAN;"]
total = 0
for emp, ids in per.items():
    rate = rates[emp]
    k = round(rate * len(ids))                 # as many on-time claims as the employee's real rate gives (no random drift on 4 claims)
    rnd.shuffle(ids)
    for j, cid in enumerate(ids):
        ok = j < k
        total += ok
        out.append(f"UPDATE actionplan.Claims SET IsOnTime = {int(ok)} WHERE Id = '{cid}';")
out.append("COMMIT;")
out.append(f"PRINT 'à temps: {total}/{len(rows)}';")
print("\n".join(out))
