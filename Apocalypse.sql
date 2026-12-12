CREATE SCHEMA IF NOT EXISTS apocalypse;

SET search_path TO apocalypse, public;
SELECT current_database(), current_schema();


DROP TABLE IF EXISTS
    MovInventario,
    inventario,
    habitante,
    recurso,
    refugio,
    usuario
CASCADE;

DROP TYPE IF EXISTS nombreU CASCADE;
DROP TYPE IF EXISTS nombreH CASCADE;
DROP TYPE IF EXISTS coord CASCADE;


SELECT current_database(), current_schema();

create type coord as (
	latitud NUMERIC(9,6),
	longitud NUMERIC(9,6)
);

CREATE TYPE nombreH AS (
    nombre VARCHAR,
    appat VARCHAR,
    apmat VARCHAR
);

-- 1. USUARIOS Y ROLES

CREATE TABLE usuario (
	IdUsuario SERIAL PRIMARY KEY,
	NombreUsuario VARCHAR(50) NOT NULL UNIQUE,
	Contraseña TEXT NOT NULL,
	rol VARCHAR(20) NOT NULL
		CHECK (rol IN ('Administrador', 'Gestor', 'Usuario')),
	activo BOOLEAN NOT NULL,
	FechaCreacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);


 -- 2. REFUGIOS

CREATE TABLE refugio (
	IdRefugio SERIAL PRIMARY KEY,
	nombreRefugio VARCHAR(100) NOT NULL UNIQUE,
	descripcion TEXT,
	ubicacion VARCHAR(150) NOT NULL,
	CoordenadaRefugio coord,
	capacidad INTEGER NOT NULL CHECK (capacidad > 0),
	estado VARCHAR(20) NOT NULL DEFAULT 'Activo'
		CHECK (estado IN ('Activo', 'Dañando', 'Abandonado', 'Destruido')),
	fecha_fundacion DATE,
	fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

	CHECK ((CoordenadaRefugio).latitud IS NULL OR (CoordenadaRefugio).latitud BETWEEN -90 AND 90),
	CHECK ((CoordenadaRefugio).longitud IS NULL OR (CoordenadaRefugio).longitud BETWEEN -180 AND 180)
);


-- 3. HABITANTES

CREATE TABLE habitante (
	IdHabitante SERIAL PRIMARY KEY,
	RefugioId INTEGER NOT NULL REFERENCES refugio(IdRefugio),
	nombreHabitante nombreH,
	edad INTEGER CHECK (edad BETWEEN 0 AND 120),
	ocupacion VARCHAR(80),
	UsuarioId INTEGER NOT NULL REFERENCES usuario(IdUsuario),
	estado VARCHAR(20) NOT NULL DEFAULT 'Activo'
		CHECK (estado IN ('Activo', 'Enfermo', 'Fallecido', 'Expulsado')),
	fecha_ingreso DATE NOT NULL DEFAULT CURRENT_DATE
);

CREATE INDEX idx_habitante_refugio
ON habitante(RefugioId);


-- 4. RECURSOS

CREATE TABLE recurso (
	IdRecurso SERIAL PRIMARY KEY,
	NombreRecurso VARCHAR(80) NOT NULL UNIQUE,
	categoria VARCHAR(50) NOT NULL,
	unidad_medida VARCHAR(30) NOT NULL,
	consumo_esencial BOOLEAN DEFAULT FALSE,
	descripcion TEXT
);


-- 5. INVENTARIO

CREATE TABLE inventario (
	IdInventario SERIAL PRIMARY KEY,
	RefugioId INTEGER NOT NULL REFERENCES refugio(IdRefugio),
	RecursoId INTEGER NOT NULL REFERENCES recurso(IdRecurso),
	cantidad INTEGER  NOT NULL DEFAULT 0 CHECK (cantidad >= 0),
	cantidadMin INTEGER  NOT NULL DEFAULT 0
		CHECK (cantidadMin >= 0),
	UltimaActu TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

	UNIQUE (RefugioId, RecursoId)
);

CREATE INDEX idx_inventario_refugio
ON inventario(RefugioId);


-- 6. MOVIMIENTOS DE INVENTARIO

CREATE TABLE MovInventario (
	IdMovimiento SERIAL PRIMARY KEY,
	InventarioId INTEGER NOT NULL REFERENCES inventario(IdInventario),
	UsuarioId INTEGER REFERENCES usuario(IdUsuario),
	tipo VARCHAR(10) NOT NULL CHECK (tipo IN ('Entrada', 'Salida')),
	cantidad integer NOT NULL CHECK (cantidad > 0),
	motivo TEXT NOT NULL,
	fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_movimiento_inventario_fecha
ON MovInventario(Fecha);


