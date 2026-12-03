# Data Science SQL Project 3 - GROUP BY ve Aggregate Fonksiyonlar

## Proje Kurulumu

1. Projeyi **fork** edin ve kendi hesabınıza **clone** edin.
2. Terminal'de proje klasörüne girin.

### Mac / Linux
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Windows
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Veritabanı Kurulumu

Tablolar ve veriler `scripts/setup.sql` dosyasında.

1. PostgreSQL'in bilgisayarınızda kurulu ve çalışır durumda olduğundan emin olun.
2. Tabloları kurun (iki yoldan biri):
   - **pgAdmin ile:** Sol menüde **`postgres`** veritabanına sağ tıklayıp **Query Tool**'u açın (testler bu veritabanına bağlanır). `scripts/setup.sql` dosyasını burada açın ve **tamamını tek seferde** çalıştırın (F5). Komutları tek tek seçip çalıştırmayın.
   - **Terminalden:** `data/question.py` içindeki şifreyi kendi şifrenizle değiştirin, sonra `python scripts/init_db.py` çalıştırın.
3. Tabloların doğru oluştuğundan emin olmak için her tabloya birer `SELECT *` sorgusu atın.

> **Not:** `data/question.py` içindeki `connect_db()` fonksiyonunda veritabanı bağlantı bilgileri var.
> Localinizde test ederken kendi bilgilerinizle değiştirin.
> **Pushlarken bu bilgileri varsayılan haliyle bırakın.**

> **Not:** `setup.sql` her çalıştığında tabloları silip baştan kurar; tekrar çalıştırmak güvenlidir. Testler beklenmedik şekilde kalıyorsa, aynı satırlar iki kez görünüyorsa ya da başka projenin tabloları karıştıysa `setup.sql`'in **tamamını** yeniden çalıştırman yeterli. Testi çalıştırdığında tablolardaki satır sayısı yanlışsa çıktı da seni uyarır.

## Başlangıç Ayarları

1. **`tests/test_question.py`** — Dosyanın başındaki `USER_ID = 0` satırına **kendi Kaizu ID'ni** yaz (Profile → Settings → User ID). Yazmazsan skorun gönderilmez.
2. **`data/question.py`** — `connect_db()` fonksiyonundaki veritabanı şifresini kendi local PostgreSQL şifrenizle değiştirin. **Pushlarken varsayılan haliyle bırakın.**

## Çalışma Şekli

- Sadece `data/question.py` dosyasında çalışın.
- Her fonksiyon içindeki boş `cursor.execute('')` satırına SQL sorgunuzu yazın.
- Diğer dosyaları değiştirmeyin (`tests/test_question.py` içindeki `USER_ID` satırı hariç).

## Testleri Çalıştırma

```bash
python watch.py
```

Bu komut dosya değişikliklerini izler ve her kaydettiğinizde testleri otomatik çalıştırır. **Skorunu Kaizu'ya da gönderir.**

Tek seferlik çalıştırmak için:
```bash
python tests/test_question.py
```

> ⚠️ **Skorun Kaizu'ya gitmesi için** testleri yukarıdaki iki komuttan biriyle çalıştır.
> `pytest` komutu ya da VS Code'un test butonu sadece testleri çalıştırır, **skoru göndermez.**
> Göndermeden önce `tests/test_question.py` dosyasının başındaki `USER_ID`'nin kendi ID'n olduğundan emin ol.

## Tablolar

### students
| Sütun | Tip |
|-------|-----|
| student_id | SERIAL (PK) |
| first_name | VARCHAR(50) |
| last_name | VARCHAR(50) |
| age | INT |
| city | VARCHAR(50) |

### courses
| Sütun | Tip |
|-------|-----|
| course_id | SERIAL (PK) |
| course_name | VARCHAR(100) |
| category | VARCHAR(50) |

### enrollments
| Sütun | Tip |
|-------|-----|
| enrollment_id | SERIAL (PK) |
| student_id | INT (FK -> students) |
| course_id | INT (FK -> courses) |
| enrollment_date | DATE |

## Sorular

### Bölüm 1: Tarih Fonksiyonları

1. `DATE_TRUNC` ile ay bazlı kayıt sayılarını listele. (`month`, `count` — aya göre sıralı)

2. `DATE_PART` ile kayıtların sadece **yıl bilgisini** al. (Tek sütun: `year` — her kayıt için bir satır, tekrar eden yıllar dahil)

### Bölüm 2: Aggregate Fonksiyonlar

3. Tüm öğrencilerin yaşlarının **toplamını** döndür. (Tek değer: `SUM`)

4. **courses** tablosundaki toplam **kurs sayısını** bul. (`SELECT COUNT(course_id) FROM courses ...` — tek satır döner)

5. Yaşı **ortalama yaştan büyük** olan öğrencileri getir. (Tüm sütunlar)

   > **İpucu:** Ortalamayı elle yazma; sorgunun içinde ayrı bir `SELECT` ile hesapla (alt sorgu): `WHERE age > (SELECT ... FROM students)`

6. Her kursun **en eski kayıt tarihini** bul. (`course_id`, `first_enrollment`)

### Bölüm 3: GROUP BY + JOIN

7. Her kurs için öğrencilerin **ortalama yaşlarını** bul. (`course_name`, `avg_age`)

8. **students** tablosundaki **en genç** öğrencinin yaşını getir. Hiçbir kursa kaydı olmayanlar dahil tüm öğrencilere bak (JOIN gerekmez). (Tek değer: `MIN`)

9. Her derse kayıt olmuş **öğrenci sayısını** bul. (`course_name`, `student_count`)

10. Kayıt olunmuş derslerin sadece **isimlerini** getir. (Tek sütun: `course_name` — tekrarsız)

---

## İpucu: Ayrı Schema Kullanmak

Localinizdeki PostgreSQL'de başka projelerin tablolarıyla karışmasın istiyorsanız (aynı tablo adları başka projelerde de var), bu projenin tablolarını ayrı bir schema'da tutabilirsiniz:

1. `data/question.py` dosyasının başındaki `schema = 'public'` satırını `schema = 'data3'` yapın.
2. Tabloları kurun (iki yoldan biri):
   - **Terminalden:** `python scripts/init_db.py` — `data3` schema'sını kendisi oluşturur ve tabloları oraya kurar.
   - **pgAdmin ile:** `scripts/setup.sql`'i Query Tool'da açın, en başına şu iki satırı ekleyip tamamını çalıştırın. Bu iki satırı dosyaya **kaydetmeyin** (kaydettiyseniz pushlamadan önce silin):

     ```sql
     CREATE SCHEMA IF NOT EXISTS data3;
     SET search_path TO data3;
     ```
3. Sorgularınızı **schema öneki olmadan** yazın (`data3.` yazmayın). Testler `connect_db()` ile bağlanır ve önce `data3` schema'sına bakar.

pgAdmin'de kendi sorgularınızı denerken Query Tool'un başında bir kez `SET search_path TO data3;` çalıştırın, sonra yine öneksiz yazın.

> Pushlarken `schema = 'data3'` satırını değiştirmenize gerek yok: GitHub'daki otomatik test (CI) `init_db.py` ile tabloları bu schema'da kurar ve testler aynı şekilde çalışır.
