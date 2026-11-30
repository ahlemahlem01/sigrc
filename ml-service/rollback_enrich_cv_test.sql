-- Rollback of enrich_cv_test_claims.py (nothing is deleted: the analyses are archived, the ratings are restored from the backup table).
--   docker exec sigrc_sqlserver bash -c '/opt/mssql-tools*/bin/sqlcmd -S localhost -U sa -P "$MSSQL_SA_PASSWORD" -C -d coficab -f 65001 -b -i /tmp/rollback.sql'
SET NOCOUNT ON;
SET XACT_ABORT ON;
BEGIN TRAN;
UPDATE a SET IsArchived = 1
FROM actionplan.IshikawaAnalyses a JOIN actionplan.Claims c ON c.Id = a.ClaimId
WHERE c.Description LIKE N'%(dossier de test CV)%';
UPDATE a SET IsArchived = 1, ArchivedAt = SYSUTCDATETIME(), ArchivedBy = N'rollback enrich_cv_test', ArchiveReason = N'Retrait des données de test CV'
FROM actionplan.FiveWhyAnalyses a JOIN actionplan.Claims c ON c.Id = a.ClaimId
WHERE c.Description LIKE N'%(dossier de test CV)%';
UPDATE s SET IsArchived = 1
FROM actionplan.FiveWhySteps s JOIN actionplan.FiveWhyAnalyses a ON a.Id = s.AnalysisId JOIN actionplan.Claims c ON c.Id = a.ClaimId
WHERE c.Description LIKE N'%(dossier de test CV)%';
UPDATE cc SET RiskSeverity = b.RiskSeverity, RiskOccurrence = b.RiskOccurrence, RiskDetection = b.RiskDetection
FROM actionplan.IshikawaCauses cc JOIN actionplan.IshikawaCauses_avant_risques_cvtest b ON b.Id = cc.Id;
UPDATE c SET AssignedToId = b.AssignedToId, AssignedToName = b.AssignedToName, AssignedAt = b.AssignedAt, IsOnTime = b.IsOnTime
FROM actionplan.Claims c JOIN actionplan.Claims_avant_affectation_cvtest b ON b.Id = c.Id;   -- assignments of assign_cv_test_claims.py
COMMIT;
-- run with -I (QUOTED_IDENTIFIER ON): sqlcmd ... -f 65001 -I -b -i /tmp/rollback.sql
