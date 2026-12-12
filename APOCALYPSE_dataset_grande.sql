-- ============================================================
-- APOCALYPSE: DATASET SINTETICO GRANDE/OBTENIDO GRACIAS A LA IA
-- 50 usuarios, 40 refugios, 2,000 habitantes,
-- 100 recursos, 4,000 registros de inventario y 20,000 movimientos.
--

-- Los registros usan el prefijo SIM_ para identificarlos.
-- Puede ejecutarse más de una vez sin duplicar usuarios,
-- refugios ni recursos; habitantes, inventarios y movimientos
-- se generan para los registros SIM_ existentes.
-- ============================================================
ROLLBACK;
SET search_path TO apocalypse, public;


BEGIN;

-- 1. USUARIOS: 50
INSERT INTO usuario (NombreUsuario, Contraseña, rol, activo, FechaCreacion)
SELECT
    'SIM_usuario_' || LPAD(n::text, 3, '0'),
    'HASH_DE_PRUEBA_NO_USAR_EN_PRODUCCION_' || n,
    CASE
        WHEN n <= 5 THEN 'Administrador'
        WHEN n <= 20 THEN 'Gestor'
        ELSE 'Usuario'
    END,
    (n % 12 <> 0),
    CURRENT_TIMESTAMP - (n || ' days')::interval
FROM generate_series(1, 50) AS g(n)
ON CONFLICT (NombreUsuario) DO NOTHING;


-- 2. REFUGIOS: 40
INSERT INTO refugio (
    nombreRefugio, descripcion, ubicacion, CoordenadaRefugio,
    capacidad, estado, fecha_fundacion, fecha_registro
)
SELECT
    'SIM_Refugio_' || LPAD(n::text, 3, '0'),
    'Refugio de prueba numero ' || n ||
        '. Instalacion para supervivientes y almacenamiento de suministros.',
    CASE (n % 8)
        WHEN 0 THEN 'Veracruz, Mexico'
        WHEN 1 THEN 'Puebla, Mexico'
        WHEN 2 THEN 'Ciudad de Mexico'
        WHEN 3 THEN 'Oaxaca, Mexico'
        WHEN 4 THEN 'Chiapas, Mexico'
        WHEN 5 THEN 'Tabasco, Mexico'
        WHEN 6 THEN 'Hidalgo, Mexico'
        ELSE 'Tlaxcala, Mexico'
    END,
    ROW(
        14.5 + (n * 0.37),
        -117.0 + (n * 0.43)
    )::coord,
    40 + ((n * 37) % 261),
    CASE
        WHEN n % 17 = 0 THEN 'Destruido'
        WHEN n % 11 = 0 THEN 'Abandonado'
        WHEN n % 7 = 0 THEN 'Dañando'
        ELSE 'Activo'
    END,
    CURRENT_DATE - ((n * 13) % 1500),
    CURRENT_TIMESTAMP - (n || ' days')::interval
FROM generate_series(1, 40) AS g(n)
ON CONFLICT (nombreRefugio) DO NOTHING;


-- 3. HABITANTES: 2,000
-- 50 habitantes por cada refugio SIM_.
-- Cada habitante queda asociado a un usuario SIM_.

WITH usuarios AS (
    SELECT
        IdUsuario,
        ROW_NUMBER() OVER (ORDER BY IdUsuario) AS rn
    FROM usuario
    WHERE NombreUsuario LIKE 'SIM_usuario_%'
),
habitantes_generados AS (
    SELECT
        r.IdRefugio,
        u.IdUsuario,
        h.n,
        ROW(
            (ARRAY['Alex', 'Sofia', 'Mateo', 'Valeria', 'Diego',
                   'Camila', 'Daniel', 'Lucia', 'Leo', 'Elena'])[(h.n % 10) + 1],
            (ARRAY['Garcia', 'Hernandez', 'Lopez', 'Martinez', 'Perez',
                   'Sanchez', 'Ramirez', 'Torres', 'Flores', 'Rivera'])[((h.n * 3) % 10) + 1],
            (ARRAY['Cruz', 'Morales', 'Ortiz', 'Reyes', 'Castillo',
                   'Vargas', 'Jimenez', 'Mendoza', 'Ruiz', 'Aguilar'])[((h.n * 7) % 10) + 1]
        )::nombreH AS nombre,
        1 + ((h.n * 17 + r.IdRefugio) % 85) AS edad,
        (ARRAY['Medico', 'Ingeniero', 'Agricultor', 'Mecanico',
               'Docente', 'Cocinero', 'Tecnico', 'Explorador',
               'Guardia', 'Sin ocupacion'])[((h.n + r.IdRefugio) % 10) + 1] AS ocupacion,
        CASE
            WHEN h.n % 37 = 0 THEN 'Fallecido'
            WHEN h.n % 23 = 0 THEN 'Enfermo'
            WHEN h.n % 41 = 0 THEN 'Expulsado'
            ELSE 'Activo'
        END AS estado,
        CURRENT_DATE - ((h.n * 5 + r.IdRefugio) % 900) AS fecha_ingreso
    FROM refugio r
    CROSS JOIN generate_series(1, 50) AS h(n)
    JOIN usuarios u ON u.rn = h.n
    WHERE r.nombreRefugio LIKE 'SIM_Refugio_%'
)
INSERT INTO habitante (
    RefugioId,
    nombreHabitante,
    edad,
    ocupacion,
    UsuarioId,
    estado,
    fecha_ingreso
)
SELECT
    hg.IdRefugio,
    hg.nombre,
    hg.edad,
    hg.ocupacion,
    hg.IdUsuario,
    hg.estado,
    hg.fecha_ingreso
FROM habitantes_generados hg
WHERE NOT EXISTS (
    SELECT 1
    FROM habitante existente
    WHERE existente.RefugioId = hg.IdRefugio
      AND existente.UsuarioId = hg.IdUsuario
);


-- 4. RECURSOS: 100
INSERT INTO recurso (
    NombreRecurso, categoria, unidad_medida, consumo_esencial, descripcion
)
SELECT
    'SIM_Recurso_' || LPAD(n::text, 3, '0'),
    (ARRAY['Alimentos', 'Agua', 'Medicina', 'Combustible',
           'Herramientas', 'Energia', 'Higiene', 'Construccion'])[((n - 1) % 8) + 1],
    (ARRAY['kg', 'litros', 'unidades', 'cajas', 'paquetes'])[((n - 1) % 5) + 1],
    (n % 3 <> 0),
    'Recurso sintetico de prueba numero ' || n || '.'
FROM generate_series(1, 100) AS g(n)
ON CONFLICT (NombreRecurso) DO NOTHING;


-- 5. INVENTARIO: 40 refugios x 100 recursos = 4,000
INSERT INTO inventario (
    RefugioId, RecursoId, cantidad, cantidadMin, UltimaActu
)
SELECT
    r.IdRefugio,
    re.IdRecurso,
    ((r.IdRefugio * 19 + re.IdRecurso * 7) % 500)::numeric(12,2),
    (10 + ((r.IdRefugio + re.IdRecurso) % 60))::numeric(12,2),
    CURRENT_TIMESTAMP - (((r.IdRefugio + re.IdRecurso) % 30) || ' days')::interval
FROM refugio r
CROSS JOIN recurso re
WHERE r.nombreRefugio LIKE 'SIM_Refugio_%'
  AND re.NombreRecurso LIKE 'SIM_Recurso_%'
ON CONFLICT (RefugioId, RecursoId) DO NOTHING;


-- 6. MOVIMIENTOS: 20,000
-- Se distribuyen entre inventarios y usuarios SIM_.
WITH inventarios AS (
    SELECT
        IdInventario,
        ROW_NUMBER() OVER (ORDER BY IdInventario) AS rn
    FROM inventario i
    JOIN refugio r ON r.IdRefugio = i.RefugioId
    JOIN recurso re ON re.IdRecurso = i.RecursoId
    WHERE r.nombreRefugio LIKE 'SIM_Refugio_%'
      AND re.NombreRecurso LIKE 'SIM_Recurso_%'
),
usuarios AS (
    SELECT
        IdUsuario,
        ROW_NUMBER() OVER (ORDER BY IdUsuario) AS rn
    FROM usuario
    WHERE NombreUsuario LIKE 'SIM_usuario_%'
),
conteos AS (
    SELECT
        (SELECT COUNT(*) FROM inventarios) AS total_inventarios,
        (SELECT COUNT(*) FROM usuarios) AS total_usuarios
)
INSERT INTO MovInventario (
    InventarioId, UsuarioId, tipo, cantidad, motivo, fecha
)
SELECT
    i.IdInventario,
    u.IdUsuario,
    CASE WHEN g.n % 2 = 0 THEN 'Entrada' ELSE 'Salida' END,
    (1 + (g.n % 75))::numeric(12,2),
    CASE (g.n % 6)
        WHEN 0 THEN 'Reabastecimiento de suministros'
        WHEN 1 THEN 'Consumo diario del refugio'
        WHEN 2 THEN 'Intercambio entre refugios'
        WHEN 3 THEN 'Entrega de ayuda humanitaria'
        WHEN 4 THEN 'Uso durante una emergencia'
        ELSE 'Ajuste de inventario'
    END,
    CURRENT_TIMESTAMP - ((g.n % 365) || ' days')::interval
FROM generate_series(1, 20000) AS g(n)
CROSS JOIN conteos c
JOIN inventarios i
    ON i.rn = ((g.n - 1) % c.total_inventarios) + 1
JOIN usuarios u
    ON u.rn = ((g.n - 1) % c.total_usuarios) + 1;

COMMIT;

-- Comprobacion rapida de registros:
SELECT 'usuarios' AS tabla, COUNT(*) AS registros
FROM usuario WHERE NombreUsuario LIKE 'SIM_usuario_%'
UNION ALL
SELECT 'refugios', COUNT(*)
FROM refugio WHERE nombreRefugio LIKE 'SIM_Refugio_%'
UNION ALL
SELECT 'habitantes', COUNT(*)
FROM habitante h
JOIN refugio r ON r.IdRefugio = h.RefugioId
WHERE r.nombreRefugio LIKE 'SIM_Refugio_%'
UNION ALL
SELECT 'recursos', COUNT(*)
FROM recurso WHERE NombreRecurso LIKE 'SIM_Recurso_%'
UNION ALL
SELECT 'inventarios', COUNT(*)
FROM inventario i
JOIN refugio r ON r.IdRefugio = i.RefugioId
WHERE r.nombreRefugio LIKE 'SIM_Refugio_%'
UNION ALL
SELECT 'movimientos', COUNT(*)
FROM MovInventario m
JOIN inventario i ON i.IdInventario = m.InventarioId
JOIN refugio r ON r.IdRefugio = i.RefugioId
WHERE r.nombreRefugio LIKE 'SIM_Refugio_%';
