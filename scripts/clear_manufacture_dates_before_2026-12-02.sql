-- Quita la fecha de fabricación de los muestreos registrados ANTES del 2026-12-02.
-- Los muestreos registrados desde el 2026-12-02 en adelante conservan su fecha.
-- La fecha de corte es fija para que volver a ejecutar el script no borre fechas nuevas.
-- created_at se guarda en hora de Bogotá (now_bogota), igual que la fecha de corte.

BEGIN;

-- 1) Vista previa: cuántos registros se van a modificar
SELECT COUNT(*) AS registros_a_limpiar
FROM compliance_verifications
WHERE created_at < '2026-12-02'
  AND manufacture_date IS NOT NULL;

-- 2) Limpieza
UPDATE compliance_verifications
SET manufacture_date = NULL
WHERE created_at < '2026-12-02'
  AND manufacture_date IS NOT NULL;

-- 3) Revise el resultado y confirme con COMMIT; (o deshaga con ROLLBACK;)
-- COMMIT;
