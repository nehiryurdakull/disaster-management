INSERT INTO roles (role_name, description) VALUES
('admin', 'Manages users, roles and the whole system'),
('coordinator', 'Full access to disaster, team and stock operations'),
('rescue_team', 'Views assigned tasks and updates status'),
('citizen', 'Reports incidents and requests help');
 
INSERT INTO users (username, password_hash, full_name, email, role_id) VALUES
('admin',    'admin123',  'System Administrator', 'admin@disaster.org',   1),
('coord1',   'coord123',  'Ayse Demir',           'ayse@disaster.org',    2),
('coord2',   'coord123',  'Mehmet Kaya',          'mehmet@disaster.org',  2),
('rescue1',  'rescue123', 'Can Yilmaz',           'can@disaster.org',     3),
('rescue2',  'rescue123', 'Elif Sahin',           'elif@disaster.org',    3),
('citizen1', 'citizen123','Zeynep Arslan',        'zeynep@mail.com',      4);
 
INSERT INTO regions (city, district, population) VALUES
('Hatay',   'Antakya',    390000),
('Hatay',   'Iskenderun', 250000),
('Izmir',   'Bornova',    440000),
('Mersin',  'Anamur',      66000),
('Rize',    'Ardesen',     40000),
('Ankara',  'Cankaya',    920000);
 
INSERT INTO disasters (name, type, severity, start_date, status, region_id) VALUES
('Antakya Earthquake', 'Earthquake', 5, '2026-11-10', 'Active',        1),
('Iskenderun Flood',   'Flood',      3, '2026-12-01', 'Under Control', 2),
('Bornova Fire',       'Fire',       2, '2026-12-05', 'Closed',        3),
('Ardesen Landslide',  'Landslide',  4, '2026-12-12', 'Active',        5),
('Anamur Storm',       'Storm',      2, '2026-12-15', 'Under Control', 4);
 
INSERT INTO shelters (name, capacity, current_occupancy, region_id) VALUES
('Antakya Sports Hall',       500,  0, 1),
('Antakya Tent City',        1000,  0, 1),
('Iskenderun School Shelter', 300,  0, 2),
('Ardesen Community Center',  200,  0, 5),
('Anamur Gym Shelter',        150,  0, 4);
 
INSERT INTO resources (name, category, stock_quantity, critical_level) VALUES
('Bottled Water (case)', 'Water',    2000, 300),
('Canned Food (box)',    'Food',     1500, 250),
('Tent',                 'Shelter',   400,  50),
('Blanket',              'Clothing', 1200, 200),
('First Aid Kit',        'Medicine',  250,  60),
('Winter Coat',          'Clothing',   80, 100);
 
INSERT INTO rescue_teams (team_name, team_type, status, leader_user_id) VALUES
('Alpha Search Team',  'Search and Rescue', 'Available', 4),
('Bravo Medical Team', 'Medical',           'Available', 5),
('Charlie Logistics',  'Logistics',         'Available', 4),
('Delta Fire Brigade', 'Fire Brigade',      'Available', 5);
 
INSERT INTO team_assignments (team_id, disaster_id, start_time, end_time) VALUES
(1, 1, '2026-11-10 08:00', '2026-11-20 18:00'),
(2, 1, '2026-11-10 09:00', NULL),
(3, 2, '2026-12-01 10:00', '2026-12-04 16:00'),
(4, 3, '2026-12-05 14:00', '2026-12-06 09:00'),
(1, 4, '2026-12-12 12:00', NULL);
 
INSERT INTO victims (full_name, age, health_status, shelter_id, disaster_id) VALUES
('Ali Veli',     45, 'Healthy',           NULL, 1),
('Fatma Ozkan',  67, 'Injured',           NULL, 1),
('Hasan Celik',  12, 'Healthy',           NULL, 1),
('Ayten Koc',    34, 'Seriously Injured', NULL, 1),
('Murat Aydin',  50, 'Missing',           NULL, 1),
('Selin Tas',    28, 'Healthy',           NULL, 2),
('Burak Polat',  41, 'Injured',           NULL, 2),
('Derya Eren',    8, 'Healthy',           NULL, 4),
('Kemal Yildiz', 73, 'Injured',           NULL, 4),
('Nur Aksoy',    30, 'Healthy',           NULL, 5);
 
INSERT INTO distributions (resource_id, shelter_id, user_id, quantity, dist_date) VALUES
(1, 1, 2, 200, '2026-11-12'),
(2, 1, 2, 150, '2026-11-12'),
(3, 2, 3, 100, '2026-11-13'),
(4, 2, 3, 300, '2026-11-14'),
(1, 3, 2,  80, '2026-12-02'),
(5, 4, 3,  40, '2026-12-13');
 
UPDATE disasters SET severity = 4, status = 'Under Control' WHERE disaster_id = 2;
UPDATE resources SET stock_quantity = 500 WHERE resource_id = 3;
DELETE FROM victims WHERE victim_id = 10;
