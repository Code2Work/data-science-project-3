-- ============================================================
-- data-science-project-3 · Veritabanı kurulumu
--
-- pgAdmin: bu dosyayı Query Tool'da aç ve TAMAMINI tek seferde
-- çalıştır (F5). Komutları tek tek seçip çalıştırma.
-- Terminal: python scripts/init_db.py
--
-- Tekrar çalıştırmak güvenlidir: tablolar her seferinde silinip
-- baştan kurulur, veriler çoğalmaz.
-- ============================================================

-- Önceki çalıştırmalardan ya da diğer projelerden kalan tabloları sil
DROP TABLE IF EXISTS students, courses, enrollments CASCADE;

CREATE TABLE students (
    student_id SERIAL PRIMARY KEY,
    first_name VARCHAR(50),
    last_name VARCHAR(50),
    age INT,
    city VARCHAR(50)
);

CREATE TABLE courses (
    course_id SERIAL PRIMARY KEY,
    course_name VARCHAR(100),
    category VARCHAR(50)
);

CREATE TABLE enrollments (
    enrollment_id SERIAL PRIMARY KEY,
    student_id INT REFERENCES students(student_id),
    course_id INT REFERENCES courses(course_id),
    enrollment_date DATE
);

INSERT INTO students (first_name, last_name, age, city) VALUES
('Ali', 'Yılmaz', 21, 'İstanbul'),
('Ayşe', 'Demir', 23, 'Ankara'),
('Mehmet', 'Kaya', 25, 'İzmir'),
('Zeynep', 'Çelik', 22, 'Bursa'),
('Can', 'Öztürk', 24, 'Antalya'),
('Elif', 'Arslan', 17, 'Eskişehir');  -- henüz hiçbir derse kayıt olmadı

INSERT INTO courses (course_name, category) VALUES
('Veritabanı Temelleri', 'Veritabanı'),
('İleri SQL', 'Veritabanı'),
('Python Programlama', 'Yazılım'),
('Web Geliştirme', 'Yazılım'),
('Veri Görselleştirme', 'Veri Bilimi');  -- henüz kaydı olmayan yeni kurs

INSERT INTO enrollments (student_id, course_id, enrollment_date) VALUES
(1, 1, '2023-01-10'),
(1, 2, '2023-03-12'),
(2, 1, '2023-02-01'),
(3, 3, '2023-04-15'),
(4, 1, '2023-05-10'),
(5, 4, '2023-06-20'),
(2, 3, '2023-04-28'),
(3, 2, '2024-01-15');
