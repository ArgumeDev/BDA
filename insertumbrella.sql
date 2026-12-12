INSERT INTO laboratorio
(id_lab, num, nombre_clave, profundidad, canal_emergency)
VALUES
('LAB01', 1, 'Arklay', 120.50, ARRAY['555-1001', '555-1002']),
('LAB02', 1, 'NEST', 250.75, ARRAY['555-2001']),
('LAB03', 1, 'Raccoon', 80.30, ARRAY['555-3001', '555-3002']),
('LAB04', 1, 'Hive', 310.20, ARRAY['555-4001']),
('LAB05', 1, 'Europa', 450.00, ARRAY['555-5001']),
('LAB06', 1, 'Africa', 175.40, ARRAY['555-6001']),
('LAB07', 1, 'Pacific', 90.80, ARRAY['555-7001']),
('LAB08', 1, 'Antartica', 520.60, ARRAY['555-8001']),
('LAB09', 1, 'Nevada', 210.90, ARRAY['555-9001']),
('LAB10', 1, 'Underground', 600.00, ARRAY['555-1010']);

INSERT INTO proto_auto
(lab_id, numlab, num_secu, cuenta_reg, cod_alfa)
VALUES
('LAB01', 1, 1, 25, 'PA001'),
('LAB01', 1, 2, 40, 'PA002'),
('LAB02', 1, 1, 15, 'PA003'),
('LAB03', 1, 1, 30, 'PA004'),
('LAB04', 1, 1, 50, 'PA005'),
('LAB05', 1, 1, 20, 'PA006'),
('LAB06', 1, 1, 35, 'PA007'),
('LAB07', 1, 1, 18, 'PA008'),
('LAB08', 1, 1, 45, 'PA009'),
('LAB09', 1, 1, 28, 'PA010'),
('LAB10', 1, 1, 60, 'PA011');

INSERT INTO cientifico
(nombre_cientifico, sec_level, id_sup)
VALUES
(ROW('Albert', 'Wesker', 'Marcus')::nombre, 10, NULL),
(ROW('William', 'Birkin', 'Smith')::nombre, 9, 1),
(ROW('Annette', 'Birkin', 'Green')::nombre, 8, 2),
(ROW('Alexia', 'Ashford', 'Red')::nombre, 10, 1),
(ROW('Lisa', 'Trevor', 'Black')::nombre, 7, 3),
(ROW('James', 'Cooper', 'White')::nombre, 6, 2),
(ROW('Emily', 'Stone', 'Gray')::nombre, 5, 3),
(ROW('Robert', 'Kane', 'Brown')::nombre, 8, 4),
(ROW('Sarah', 'Morgan', 'Blue')::nombre, 6, 4),
(ROW('Daniel', 'Cross', 'Young')::nombre, 7, 5);

INSERT INTO CepaViral (nombreCepa)
VALUES
('T-Virus'),
('G-Virus'),
('T-Veronica'),
('Uroboros'),
('C-Virus'),
('T-Abyss'),
('Progenitor'),
('Plaga-X'),
('T-Phobos'),
('NE-T Virus');

INSERT INTO RazaAnimal (Raza)
VALUES
('Perro'),
('Cuervo'),
('Tigre'),
('Serpiente'),
('Cocodrilo'),
('Murcielago'),
('Araña'),
('Escorpión'),
('Lobo'),
('Oso');

INSERT INTO bow
(cod_lote, nombre_clave, fecha_mutacion, cepaviral_fk, lab_id, numlab)
VALUES
('BOW001', 'Tyrant', '2025-01-15', 1, 'LAB01', 1),
('BOW002', 'Nemesis', '2025-02-20', 2, 'LAB02', 1),
('BOW003', 'Hunter Alpha', '2025-03-10', 1, 'LAB03', 1),
('BOW004', 'Mr X', '2025-04-05', 3, 'LAB04', 1),
('BOW005', 'Regenerator', '2025-05-18', 5, 'LAB05', 1),

('BOW006', 'Cerberus', '2025-06-12', 1, 'LAB06', 1),
('BOW007', 'Eliminator', '2025-07-22', 2, 'LAB07', 1),
('BOW008', 'Albinoid', '2025-08-14', 3, 'LAB08', 1),
('BOW009', 'Anubis', '2025-09-30', 4, 'LAB09', 1),
('BOW010', 'Giant Crocodile', '2025-10-25', 5, 'LAB10', 1);

INSERT INTO bow_humanoide
(int_level, resist_level, lote_cod)
VALUES
(9, 10, 'BOW001'),
(10, 10, 'BOW002'),
(8, 9, 'BOW003'),
(9, 9, 'BOW004'),
(7, 8, 'BOW005');

INSERT INTO bow_zoologicas
(animal_base, angry_level, lote_cod)
VALUES
(1, 9, 'BOW006'),
(2, 7, 'BOW007'),
(3, 10, 'BOW008'),
(4, 8, 'BOW009'),
(5, 10, 'BOW010');

INSERT INTO zona_brote
(id_geo, nombre, est_cuarentena)
VALUES
('ZONE001', 'Raccoon City', 'Activa'),
('ZONE002', 'Arklay Forest', 'Activa'),
('ZONE003', 'NEST Facility', 'Inactiva'),
('ZONE004', 'Rockfort Island', 'Activa'),
('ZONE005', 'Umbrella Europe', 'Inactiva'),
('ZONE006', 'African Facility', 'Activa'),
('ZONE007', 'Antarctic Base', 'Activa'),
('ZONE008', 'Nevada Facility', 'Inactiva'),
('ZONE009', 'Underground Sector', 'Activa'),	
('ZONE010', 'Pacific Research Area', 'Inactiva');
ROLLBACK;
INSERT INTO equipo_contencion
(cod_squad, armamento)
VALUES
('SQUAD001', 'Rifles'),
('SQUAD002', 'Escopetas'),
('SQUAD003', 'Explosivos'),
('SQUAD004', 'Armas pesadas'),
('SQUAD005', 'Francotirador'),
('SQUAD006', 'Armas quimicas'),
('SQUAD007', 'Armas automaticas'),
('SQUAD008', 'Armas ligeras'),
('SQUAD009', 'Equipo tactico'),
('SQUAD010', 'Experimental');

INSERT INTO despliegue
(id_cientifico, codigo_lote_bow, id_zona, codigo_escuadron,
 fecha_despliegue, cantidad_especimenes)
VALUES
(1, 'BOW001', 'ZONE001', 'SQUAD001',
 '2026-01-10 08:30:00', 2),

(2, 'BOW002', 'ZONE002', 'SQUAD002',
 '2026-01-15 10:00:00', 1),

(3, 'BOW003', 'ZONE003', 'SQUAD003',
 '2026-02-05 12:45:00', 4),

(4, 'BOW004', 'ZONE004', 'SQUAD004',
 '2026-02-20 14:30:00', 2),

(5, 'BOW005', 'ZONE005', 'SQUAD005',
 '2026-03-01 09:15:00', 3),

(6, 'BOW006', 'ZONE006', 'SQUAD006',
 '2026-03-12 16:00:00', 5),

(7, 'BOW007', 'ZONE007', 'SQUAD007',
 '2026-04-10 11:30:00', 2),

(8, 'BOW008', 'ZONE008', 'SQUAD008',
 '2026-04-25 13:20:00', 6),

(9, 'BOW009', 'ZONE009', 'SQUAD009',
 '2026-05-05 15:45:00', 1),

 (10, 'BOW010', 'ZONE010', 'SQUAD010',
 '2026-05-20 18:00:00', 3);



