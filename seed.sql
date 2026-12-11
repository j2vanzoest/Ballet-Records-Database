-- seed us companies and dancers from official company rosters
-- production dates and casting here are examples, not official announcements
-- this script replaces domain records but leaves administrator accounts untouched
-- roster sources: sfballet.org/the-company/dancers, abt.org/the-company/dancers
-- bostonballet.org/home/the-company/full-company, nycballet.com/discover/meet-our-dancers
-- pnb.org/dancers, checked 2026-12-07

BEGIN;

TRUNCATE TABLE
    casting,
    production_performance,
    production,
    dancer,
    "character",
    company,
    ballet
RESTART IDENTITY CASCADE;

INSERT INTO ballet
    (title, premiere_year, number_of_acts, composer, original_choreographer, synopsis)
VALUES
    ('The Nutcracker', 1892, 2, 'Pyotr Ilyich Tchaikovsky', 'Marius Petipa and Lev Ivanov',
     'A young girl enters a magical world of mice, toys, and the Land of Sweets.'),
    ('Swan Lake', 1877, 4, 'Pyotr Ilyich Tchaikovsky', 'Julius Reisinger',
     'A prince falls in love with a princess who has been transformed into a swan.'),
    ('The Sleeping Beauty', 1890, 3, 'Pyotr Ilyich Tchaikovsky', 'Marius Petipa',
     'A princess placed under an enchanted sleep is awakened by a prince.'),
    ('Giselle', 1841, 2, 'Adolphe Adam', 'Jean Coralli and Jules Perrot',
     'A village girl dies of heartbreak and later protects the man who betrayed her.'),
    ('Cinderella', 1945, 3, 'Sergei Prokofiev', 'Rostislav Zakharov',
     'A mistreated young woman receives magical help to attend a royal ball.'),
    ('Don Quixote', 1869, 3, 'Ludwig Minkus', 'Marius Petipa',
     'The adventures of Don Quixote unfold alongside the romance of Kitri and Basilio.'),
    ('Romeo and Juliet', 1938, 3, 'Sergei Prokofiev', 'Ivo Vana-Psota',
     'Two young people from rival families fall in love with tragic consequences.'),
    ('La Bayadere', 1877, 4, 'Ludwig Minkus', 'Marius Petipa',
     'A temple dancer and a warrior struggle to preserve their love amid betrayal.'),
    ('Coppelia', 1870, 3, 'Leo Delibes', 'Arthur Saint-Leon',
     'A young woman investigates the mysterious girl seen in an inventor''s window.'),
    ('The Firebird', 1910, 1, 'Igor Stravinsky', 'Michel Fokine',
     'A magical bird helps a prince defeat an immortal ruler and free his captives.');

INSERT INTO "character"
    (ballet_id, character_name, role_type, description)
SELECT b.ballet_id, v.character_name, v.role_type, v.description
FROM (VALUES
    ('The Nutcracker', 'Clara', 'Principal', 'The young heroine of the ballet.'),
    ('The Nutcracker', 'Nutcracker Prince', 'Principal', 'A toy nutcracker transformed into a prince.'),
    ('The Nutcracker', 'Sugar Plum Fairy', 'Principal', 'The ruler of the Land of Sweets.'),
    ('The Nutcracker', 'Drosselmeyer', 'Supporting', 'Clara''s mysterious godfather and magician.'),
    ('The Nutcracker', 'Mouse King', 'Supporting', 'The leader of the mouse army.'),

    ('Swan Lake', 'Odette', 'Principal', 'A princess transformed into a white swan.'),
    ('Swan Lake', 'Odile', 'Principal', 'Rothbart''s daughter, disguised to resemble Odette.'),
    ('Swan Lake', 'Prince Siegfried', 'Principal', 'A prince who promises his love to Odette.'),
    ('Swan Lake', 'Baron von Rothbart', 'Supporting', 'The sorcerer responsible for Odette''s curse.'),
    ('Swan Lake', 'Queen Mother', 'Supporting', 'Siegfried''s mother.'),

    ('The Sleeping Beauty', 'Princess Aurora', 'Principal', 'The princess cursed to fall into an enchanted sleep.'),
    ('The Sleeping Beauty', 'Prince Desire', 'Principal', 'The prince who awakens Aurora.'),
    ('The Sleeping Beauty', 'Carabosse', 'Principal', 'The fairy who curses Aurora.'),
    ('The Sleeping Beauty', 'Lilac Fairy', 'Principal', 'The protective fairy who softens Carabosse''s curse.'),
    ('The Sleeping Beauty', 'King Florestan', 'Supporting', 'Aurora''s father.'),

    ('Giselle', 'Giselle', 'Principal', 'A village girl with a love of dancing.'),
    ('Giselle', 'Albrecht', 'Principal', 'A nobleman who disguises himself as a villager.'),
    ('Giselle', 'Hilarion', 'Supporting', 'A villager who loves Giselle.'),
    ('Giselle', 'Myrtha', 'Principal', 'The queen of the Wilis.'),
    ('Giselle', 'Berthe', 'Supporting', 'Giselle''s mother.'),

    ('Cinderella', 'Cinderella', 'Principal', 'A kind young woman mistreated by her family.'),
    ('Cinderella', 'The Prince', 'Principal', 'The prince who searches for Cinderella.'),
    ('Cinderella', 'Fairy Godmother', 'Principal', 'The magical figure who helps Cinderella attend the ball.'),
    ('Cinderella', 'Stepmother', 'Supporting', 'Cinderella''s demanding stepmother.'),
    ('Cinderella', 'Spring Fairy', 'Supporting', 'One of the seasonal fairies who assists Cinderella.'),

    ('Don Quixote', 'Kitri', 'Principal', 'The spirited daughter of an innkeeper.'),
    ('Don Quixote', 'Basilio', 'Principal', 'A barber who is in love with Kitri.'),
    ('Don Quixote', 'Don Quixote', 'Principal', 'An idealistic traveler seeking adventure.'),
    ('Don Quixote', 'Sancho Panza', 'Supporting', 'Don Quixote''s loyal companion.'),
    ('Don Quixote', 'Gamache', 'Supporting', 'A wealthy suitor chosen for Kitri by her father.'),

    ('Romeo and Juliet', 'Juliet', 'Principal', 'A young member of the Capulet family.'),
    ('Romeo and Juliet', 'Romeo', 'Principal', 'A young member of the Montague family.'),
    ('Romeo and Juliet', 'Mercutio', 'Supporting', 'Romeo''s close friend.'),
    ('Romeo and Juliet', 'Tybalt', 'Supporting', 'Juliet''s hot-tempered cousin.'),
    ('Romeo and Juliet', 'Lord Capulet', 'Supporting', 'Juliet''s father.'),

    ('La Bayadere', 'Nikiya', 'Principal', 'A temple dancer in love with Solor.'),
    ('La Bayadere', 'Solor', 'Principal', 'A warrior who promises his love to Nikiya.'),
    ('La Bayadere', 'Gamzatti', 'Principal', 'The Rajah''s daughter and Solor''s intended bride.'),
    ('La Bayadere', 'High Brahmin', 'Supporting', 'A powerful priest who desires Nikiya.'),
    ('La Bayadere', 'The Rajah', 'Supporting', 'Gamzatti''s father.'),

    ('Coppelia', 'Swanhilda', 'Principal', 'A curious young woman engaged to Franz.'),
    ('Coppelia', 'Franz', 'Principal', 'Swanhilda''s fiance.'),
    ('Coppelia', 'Doctor Coppelius', 'Principal', 'An inventor who creates a lifelike doll.'),
    ('Coppelia', 'Coppelia', 'Supporting', 'A mechanical doll created by Doctor Coppelius.'),
    ('Coppelia', 'The Mayor', 'Supporting', 'The village official who announces the celebration.'),

    ('The Firebird', 'The Firebird', 'Principal', 'A magical bird with powerful feathers.'),
    ('The Firebird', 'Prince Ivan', 'Principal', 'The prince who captures and later frees the Firebird.'),
    ('The Firebird', 'Koschei', 'Principal', 'An immortal ruler who holds others captive.'),
    ('The Firebird', 'Tsarevna', 'Principal', 'A princess imprisoned by Koschei.'),
    ('The Firebird', 'Enchanted Princess', 'Ensemble', 'One of the princesses held in Koschei''s garden.')
) AS v(ballet_title, character_name, role_type, description)
JOIN ballet b ON b.title = v.ballet_title;

INSERT INTO company
    (company_name, city, country, founded_year)
VALUES
    ('San Francisco Ballet', 'San Francisco', 'United States', 1933),
    ('American Ballet Theatre', 'New York', 'United States', 1939),
    ('Boston Ballet', 'Boston', 'United States', 1963),
    ('New York City Ballet', 'New York', 'United States', 1948),
    ('Pacific Northwest Ballet', 'Seattle', 'United States', 1974);

INSERT INTO dancer
    (company_id, first_name, last_name, dancer_rank)
SELECT c.company_id, v.first_name, v.last_name, v.dancer_rank
FROM (VALUES
    ('San Francisco Ballet', 'Dores', 'André', 'Principal'),
    ('San Francisco Ballet', 'Katherine', 'Barkman', 'Principal'),
    ('San Francisco Ballet', 'Kamryn', 'Baldwin', 'Soloist'),
    ('San Francisco Ballet', 'Sofia', 'Albers', 'Corps de Ballet'),
    ('San Francisco Ballet', 'Rebecca', 'Blenkinsop', 'Corps de Ballet'),

    ('American Ballet Theatre', 'Joo Won', 'Ahn', 'Principal'),
    ('American Ballet Theatre', 'Aran', 'Bell', 'Principal'),
    ('American Ballet Theatre', 'Sierra', 'Armstrong', 'Soloist'),
    ('American Ballet Theatre', 'Zimmi', 'Coker', 'Soloist'),
    ('American Ballet Theatre', 'Alexei', 'Agoudine', 'Corps de Ballet'),

    ('Boston Ballet', 'Ji Young', 'Chae', 'Principal'),
    ('Boston Ballet', 'Lia', 'Cirio', 'Principal'),
    ('Boston Ballet', 'María', 'Álvarez', 'Soloist'),
    ('Boston Ballet', 'Tyson Ali', 'Clark', 'Soloist'),
    ('Boston Ballet', 'Emily', 'Aston', 'Corps de Ballet'),

    ('New York City Ballet', 'Tyler', 'Angle', 'Principal'),
    ('New York City Ballet', 'Gilbert', 'Bolden III', 'Principal'),
    ('New York City Ballet', 'Victor', 'Abreu', 'Soloist'),
    ('New York City Ballet', 'Sara', 'Adams', 'Soloist'),
    ('New York City Ballet', 'Devin', 'Alberda', 'Corps de Ballet'),

    ('Pacific Northwest Ballet', 'Jonathan', 'Batista', 'Principal'),
    ('Pacific Northwest Ballet', 'Leta', 'Biasucci', 'Principal'),
    ('Pacific Northwest Ballet', 'Madison Rayn', 'Abeo', 'Soloist'),
    ('Pacific Northwest Ballet', 'Dammiel', 'Cruz-Garrido', 'Soloist'),
    ('Pacific Northwest Ballet', 'Luca', 'Anaya', 'Corps de Ballet')
) AS v(company_name, first_name, last_name, dancer_rank)
JOIN company c ON c.company_name = v.company_name;

INSERT INTO production
    (ballet_id, company_id, production_name, venue, start_date, end_date)
SELECT b.ballet_id, c.company_id, v.production_name, v.venue,
       v.start_date::date, v.end_date::date
FROM (VALUES
    ('The Nutcracker', 'San Francisco Ballet', 'The Nutcracker: Holiday 2027', 'War Memorial Opera House', '2027-12-10', '2027-12-23'),
    ('Cinderella', 'San Francisco Ballet', 'Cinderella: Spring 2028', 'War Memorial Opera House', '2028-03-08', '2028-03-17'),
    ('Don Quixote', 'San Francisco Ballet', 'Don Quixote: Summer 2028', 'War Memorial Opera House', '2028-06-14', '2028-06-23'),
    ('Swan Lake', 'Boston Ballet', 'Swan Lake: Winter 2028', 'Citizens Opera House', '2028-01-19', '2028-01-28'),
    ('The Firebird', 'Boston Ballet', 'Firebird Festival 2028', 'Citizens Opera House', '2028-05-03', '2028-05-12'),
    ('The Sleeping Beauty', 'American Ballet Theatre', 'The Sleeping Beauty: 2028', 'Metropolitan Opera House', '2028-02-09', '2028-02-18'),
    ('Romeo and Juliet', 'American Ballet Theatre', 'Romeo and Juliet: Fall 2028', 'Metropolitan Opera House', '2028-10-05', '2028-10-14'),
    ('Giselle', 'New York City Ballet', 'Giselle: Autumn 2027', 'David H. Koch Theater', '2027-10-13', '2027-10-22'),
    ('Coppelia', 'New York City Ballet', 'Coppelia: Family Series 2028', 'David H. Koch Theater', '2028-04-12', '2028-04-21'),
    ('La Bayadere', 'Pacific Northwest Ballet', 'La Bayadere: 2028', 'McCaw Hall', '2028-03-22', '2028-03-31')
) AS v(ballet_title, company_name, production_name, venue, start_date, end_date)
JOIN ballet b ON b.title = v.ballet_title
JOIN company c ON c.company_name = v.company_name;

INSERT INTO production_performance
    (production_id, performance_date, status)
SELECT p.production_id, v.performance_date::date, 'finalized'
FROM (VALUES
    ('The Nutcracker: Holiday 2027', '2027-12-15'),
    ('Cinderella: Spring 2028', '2028-03-10'),
    ('Don Quixote: Summer 2028', '2028-06-16'),
    ('Swan Lake: Winter 2028', '2028-01-21'),
    ('Firebird Festival 2028', '2028-05-05'),
    ('The Sleeping Beauty: 2028', '2028-02-11'),
    ('Romeo and Juliet: Fall 2028', '2028-10-07'),
    ('Giselle: Autumn 2027', '2027-10-15'),
    ('Coppelia: Family Series 2028', '2028-04-14'),
    ('La Bayadere: 2028', '2028-03-24')
) AS v(production_name, performance_date)
JOIN production p ON p.production_name = v.production_name;

INSERT INTO casting
    (production_id, character_id, dancer_id, performance_date, cast_type)
SELECT p.production_id, bc.character_id, d.dancer_id,
       v.performance_date::date, v.cast_type
FROM (VALUES
    ('The Nutcracker: Holiday 2027', 'Clara', 'Dores', 'André', '2027-12-15', 'Primary'),
    ('The Nutcracker: Holiday 2027', 'Nutcracker Prince', 'Katherine', 'Barkman', '2027-12-15', 'Primary'),
    ('The Nutcracker: Holiday 2027', 'Sugar Plum Fairy', 'Kamryn', 'Baldwin', '2027-12-15', 'Primary'),
    ('The Nutcracker: Holiday 2027', 'Drosselmeyer', 'Sofia', 'Albers', '2027-12-15', 'Primary'),
    ('The Nutcracker: Holiday 2027', 'Mouse King', 'Rebecca', 'Blenkinsop', '2027-12-15', 'Primary'),

    ('Cinderella: Spring 2028', 'Cinderella', 'Dores', 'André', '2028-03-10', 'Primary'),
    ('Cinderella: Spring 2028', 'The Prince', 'Katherine', 'Barkman', '2028-03-10', 'Primary'),
    ('Cinderella: Spring 2028', 'Fairy Godmother', 'Kamryn', 'Baldwin', '2028-03-10', 'Primary'),
    ('Cinderella: Spring 2028', 'Stepmother', 'Sofia', 'Albers', '2028-03-10', 'Primary'),
    ('Cinderella: Spring 2028', 'Spring Fairy', 'Rebecca', 'Blenkinsop', '2028-03-10', 'Primary'),

    ('Don Quixote: Summer 2028', 'Kitri', 'Dores', 'André', '2028-06-16', 'Primary'),
    ('Don Quixote: Summer 2028', 'Basilio', 'Katherine', 'Barkman', '2028-06-16', 'Primary'),
    ('Don Quixote: Summer 2028', 'Don Quixote', 'Sofia', 'Albers', '2028-06-16', 'Primary'),
    ('Don Quixote: Summer 2028', 'Sancho Panza', 'Rebecca', 'Blenkinsop', '2028-06-16', 'Primary'),
    ('Don Quixote: Summer 2028', 'Gamache', 'Kamryn', 'Baldwin', '2028-06-16', 'Primary'),

    ('Swan Lake: Winter 2028', 'Odette', 'Ji Young', 'Chae', '2028-01-21', 'Primary'),
    ('Swan Lake: Winter 2028', 'Odile', 'María', 'Álvarez', '2028-01-21', 'Primary'),
    ('Swan Lake: Winter 2028', 'Prince Siegfried', 'Lia', 'Cirio', '2028-01-21', 'Primary'),
    ('Swan Lake: Winter 2028', 'Baron von Rothbart', 'Tyson Ali', 'Clark', '2028-01-21', 'Primary'),
    ('Swan Lake: Winter 2028', 'Queen Mother', 'Emily', 'Aston', '2028-01-21', 'Primary'),

    ('Firebird Festival 2028', 'The Firebird', 'Ji Young', 'Chae', '2028-05-05', 'Primary'),
    ('Firebird Festival 2028', 'Prince Ivan', 'Lia', 'Cirio', '2028-05-05', 'Primary'),
    ('Firebird Festival 2028', 'Koschei', 'Tyson Ali', 'Clark', '2028-05-05', 'Primary'),
    ('Firebird Festival 2028', 'Tsarevna', 'María', 'Álvarez', '2028-05-05', 'Primary'),
    ('Firebird Festival 2028', 'Enchanted Princess', 'Emily', 'Aston', '2028-05-05', 'Primary'),

    ('The Sleeping Beauty: 2028', 'Princess Aurora', 'Sierra', 'Armstrong', '2028-02-11', 'Primary'),
    ('The Sleeping Beauty: 2028', 'Prince Desire', 'Joo Won', 'Ahn', '2028-02-11', 'Primary'),
    ('The Sleeping Beauty: 2028', 'Carabosse', 'Alexei', 'Agoudine', '2028-02-11', 'Primary'),
    ('The Sleeping Beauty: 2028', 'Lilac Fairy', 'Zimmi', 'Coker', '2028-02-11', 'Primary'),
    ('The Sleeping Beauty: 2028', 'King Florestan', 'Aran', 'Bell', '2028-02-11', 'Primary'),

    ('Romeo and Juliet: Fall 2028', 'Juliet', 'Joo Won', 'Ahn', '2028-10-07', 'Primary'),
    ('Romeo and Juliet: Fall 2028', 'Romeo', 'Aran', 'Bell', '2028-10-07', 'Primary'),
    ('Romeo and Juliet: Fall 2028', 'Mercutio', 'Zimmi', 'Coker', '2028-10-07', 'Primary'),
    ('Romeo and Juliet: Fall 2028', 'Tybalt', 'Sierra', 'Armstrong', '2028-10-07', 'Primary'),
    ('Romeo and Juliet: Fall 2028', 'Lord Capulet', 'Alexei', 'Agoudine', '2028-10-07', 'Primary'),

    ('Giselle: Autumn 2027', 'Giselle', 'Tyler', 'Angle', '2027-10-15', 'Primary'),
    ('Giselle: Autumn 2027', 'Albrecht', 'Gilbert', 'Bolden III', '2027-10-15', 'Primary'),
    ('Giselle: Autumn 2027', 'Hilarion', 'Sara', 'Adams', '2027-10-15', 'Primary'),
    ('Giselle: Autumn 2027', 'Myrtha', 'Victor', 'Abreu', '2027-10-15', 'Primary'),
    ('Giselle: Autumn 2027', 'Berthe', 'Devin', 'Alberda', '2027-10-15', 'Primary'),

    ('Coppelia: Family Series 2028', 'Swanhilda', 'Tyler', 'Angle', '2028-04-14', 'Primary'),
    ('Coppelia: Family Series 2028', 'Franz', 'Gilbert', 'Bolden III', '2028-04-14', 'Primary'),
    ('Coppelia: Family Series 2028', 'Doctor Coppelius', 'Sara', 'Adams', '2028-04-14', 'Primary'),
    ('Coppelia: Family Series 2028', 'Coppelia', 'Victor', 'Abreu', '2028-04-14', 'Primary'),
    ('Coppelia: Family Series 2028', 'The Mayor', 'Devin', 'Alberda', '2028-04-14', 'Primary'),

    ('La Bayadere: 2028', 'Nikiya', 'Jonathan', 'Batista', '2028-03-24', 'Primary'),
    ('La Bayadere: 2028', 'Solor', 'Leta', 'Biasucci', '2028-03-24', 'Primary'),
    ('La Bayadere: 2028', 'Gamzatti', 'Madison Rayn', 'Abeo', '2028-03-24', 'Primary'),
    ('La Bayadere: 2028', 'High Brahmin', 'Dammiel', 'Cruz-Garrido', '2028-03-24', 'Primary'),
    ('La Bayadere: 2028', 'The Rajah', 'Luca', 'Anaya', '2028-03-24', 'Primary')
) AS v(production_name, character_name, first_name, last_name, performance_date, cast_type)
JOIN production p ON p.production_name = v.production_name
JOIN "character" bc
    ON bc.ballet_id = p.ballet_id
   AND bc.character_name = v.character_name
JOIN dancer d
    ON d.company_id = p.company_id
   AND d.first_name = v.first_name
   AND d.last_name = v.last_name;

COMMIT;

-- verify expected seed row counts after loading the sample data
-- ballet: 10, character: 50, company: 5,
-- dancer: 25, production: 10, production performance: 10, casting: 50.
SELECT 'ballet' AS table_name, COUNT(*) AS row_count FROM ballet
UNION ALL
SELECT 'character', COUNT(*) FROM "character"
UNION ALL
SELECT 'company', COUNT(*) FROM company
UNION ALL
SELECT 'dancer', COUNT(*) FROM dancer
UNION ALL
SELECT 'production', COUNT(*) FROM production
UNION ALL
SELECT 'production_performance', COUNT(*) FROM production_performance
UNION ALL
SELECT 'casting', COUNT(*) FROM casting
ORDER BY table_name;
