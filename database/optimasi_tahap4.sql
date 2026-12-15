-- Covering index for semester-filtered aggregation on krs
USE IF_05_03;

CREATE INDEX idx_krs_sem_mk ON krs (semester, kode_mk);
ANALYZE TABLE krs;
