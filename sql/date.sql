INSERT INTO Depouri (nume_depou, adresa, capacitate_maxima) VALUES
('Depoul Nord', 'Str. Industriei nr. 12', 40),
('Depoul Sud', 'Bd. Unirii nr. 45', 30),
('Depoul Est', 'Str. Garii nr. 8', 25);

INSERT INTO Angajati (nume, functie, telefon) VALUES
('Popescu Ion', 'Sofer', '0741112233'),
('Ionescu Mihai', 'Sofer', '0742223344'),
('Vasile Andrei', 'Sofer', '0743334455'),
('Marin Elena', 'Dispecer', '0744445566'),
('Dumitru Vlad', 'Sofer', '0745556677');

INSERT INTO Vehicule (id_depou, nr_inmatriculare, capacitate, status) VALUES
(1, 'MM-01-TRP', 80, 'Activ'),
(1, 'MM-02-TRP', 80, 'Activ'),
(2, 'MM-03-TRP', 60, 'In service'),
(2, 'MM-04-TRP', 100, 'Activ'),
(3, 'MM-05-TRP', 50, 'Activ');

INSERT INTO Revizii (id_vehicul, data_revizie, tip_revizie, cost) VALUES
(1, '2026-09-10', 'ITP', 450.00),
(1, '2026-10-15', 'Schimb ulei', 800.00),
(2, '2026-08-20', 'ITP', 450.00),
(3, '2026-11-01', 'Reparatie frane', 2300.00),
(4, '2026-09-25', 'ITP', 500.00);

INSERT INTO Incidente (id_vehicul, tip_incident, descriere) VALUES
(3, 'Defectiune tehnica', 'Pierdere presiune sistem franare pe traseu'),
(1, 'Blocaj trafic', 'Intarziere 15 minute din cauza lucrarilor rutiere'),
(3, 'Defectiune electrica', 'Afisaj electronic frontal nefunctional');

INSERT INTO Rute (indicativ_linie, denumire) VALUES
('Linia 1', 'Gara - Centru - Spital'),
('Linia 4', 'Cartier Nord - Centru - Universitate'),
('Linia 8', 'Depou Sud - Piata - Gara');

INSERT INTO Statii (nume_statie, locatie) VALUES
('Gara CFR', 'Piata Garii'),
('Centru Vechi', 'Bd. Bucuresti'),
('Spital Judetean', 'Str. George Cosbuc'),
('Cartier Nord', 'Str. Victoriei'),
('Universitate', 'Str. Dr. Victor Babes'),
('Piata Izvoare', 'Str. Closca');

INSERT INTO Rute_Statii (id_ruta, id_statie, ordine_oprire) VALUES
(1, 1, 1),
(1, 2, 2),
(1, 3, 3),
(2, 4, 1),
(2, 2, 2),
(2, 5, 3),
(3, 6, 1),
(3, 1, 2);

INSERT INTO Curse (id_ruta, id_vehicul, id_angajat, data_ora_plecare) VALUES
(1, 1, 1, '2026-11-20 07:30:00'),
(1, 2, 2, '2026-11-20 08:30:00'),
(2, 4, 3, '2026-11-20 09:00:00'),
(3, 5, 1, '2026-11-20 10:15:00'),
(2, 1, 2, '2026-11-20 12:00:00');

INSERT INTO Bilete (id_cursa, pret, tip_bilet) VALUES
(1, 4.00, 'Standard'),
(1, 4.00, 'Standard'),
(1, 2.00, 'Elev'),
(2, 4.00, 'Standard'),
(3, 2.00, 'Student'),
(3, 4.00, 'Standard'),
(4, 4.00, 'Standard'),
(5, 2.00, 'Pensionar');

INSERT INTO Clienti (nume_complet, cnp, email) VALUES
('Rusu Andrei', '5050818245011', 'andrei.rusu@email.com'),
('Muresan Ana', '6040312245022', 'ana.muresan@email.com'),
('Kovacs David', '5031120245033', 'david.kovacs@email.com'),
('Stan Maria', '6020515245044', 'maria.stan@email.com');

INSERT INTO Abonamente (id_client, id_ruta, tip_abonament, pret, data_emitere, data_expirare) VALUES
(1, 2, 'Student Lunar', 45.00, '2026-11-01', '2026-12-01'),
(2, 1, 'Standard Lunar', 90.00, '2026-11-05', '2026-12-05'),
(3, 2, 'Elev Lunar', 0.00, '2026-10-01', '2026-11-01'),
(4, 3, 'Standard Lunar', 90.00, '2026-11-10', '2026-12-10');