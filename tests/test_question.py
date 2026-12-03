import datetime
from decimal import Decimal
import pytest
import requests
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from data.question import (
    question_1_query, question_2_query, question_3_query, question_4_query, question_5_query,
    question_6_query, question_7_query, question_8_query, question_9_query, question_10_query
)


# ─────────────────────────────────────────────
# Kaizu ID'n — Profile → Settings → User ID
# Skorunun Kaizu'ya gitmesi için 0 yerine kendi ID'ni yaz.
# ─────────────────────────────────────────────
USER_ID = 0  # ← BURAYI DEĞİŞTİR


# ─────────────────────────────────────────────
# Kurulum kontrolü (skoru etkilemez, sadece uyarır):
# setup.sql yarım ya da birden fazla kez çalıştırılırsa tablolardaki satır
# sayısı değişir ve testler anlamsız hatalar verir.
# ─────────────────────────────────────────────
BEKLENEN_SATIR = {"students": 6, "courses": 5, "enrollments": 8}


def veri_kontrolu():
    from data.question import connect_db
    try:
        conn = connect_db()
        cur = conn.cursor()
        cur.execute(
            """SELECT table_schema FROM information_schema.tables
               WHERE table_type = 'BASE TABLE' AND table_name = ANY(%s)
               GROUP BY table_schema HAVING COUNT(DISTINCT table_name) = %s""",
            (list(BEKLENEN_SATIR), len(BEKLENEN_SATIR)),
        )
        semalar = [r[0] for r in cur.fetchall()]
        durum = {}
        for sema in semalar:
            sayilar = {}
            for tablo in BEKLENEN_SATIR:
                cur.execute(f'SELECT COUNT(*) FROM "{sema}"."{tablo}"')
                sayilar[tablo] = cur.fetchone()[0]
            if sayilar == BEKLENEN_SATIR:
                conn.close()
                return None
            durum[sema] = sayilar
        conn.close()
    except Exception as e:
        return f"\n⚠️  Veritabanına bağlanılamadı: {e}\n   data/question.py içindeki connect_db() bilgilerini (şifreni) kontrol et."
    if not durum:
        return "\n⚠️  Proje tabloları veritabanında bulunamadı. Önce scripts/setup.sql dosyasının tamamını çalıştır."
    satirlar = ["", "⚠️  Tablolardaki satır sayısı beklenenden farklı:"]
    for sema, sayilar in durum.items():
        farklar = [f"{t} {s} (olması gereken {BEKLENEN_SATIR[t]})" for t, s in sayilar.items() if s != BEKLENEN_SATIR[t]]
        satirlar.append(f"   [{sema}] " + ", ".join(farklar))
    satirlar.append("   Kurulum birden fazla kez ya da yarım çalıştırılmış olabilir.")
    satirlar.append("   scripts/setup.sql dosyasının TAMAMINI yeniden çalıştır (tabloları silip baştan kurar), sonra testleri tekrar çalıştır.")
    return "\n".join(satirlar)


def run_common_test(expected_data, tested_func):
    result = tested_func()
    assert result == expected_data


def _sayi(x):
    # AVG/ROUND sonucu Decimal, float ya da int gelebilir; 2 haneye yuvarlayarak karşılaştır
    return None if x is None else round(float(x), 2)


# Q1: DATE_TRUNC ay bazlı kayıt sayıları (month, count) — aya göre sıralı
def test_question_1_query():
    result = question_1_query()
    assert all(len(r) == 2 for r in result), "İki sütun bekleniyor: month, count"
    assert all(hasattr(r[0], 'year') for r in result), "month sütunu tarih olmalı: DATE_TRUNC('month', ...) kullan (metne çevirme)"
    got = [(r[0].year, r[0].month, r[1]) for r in result]
    assert got == [
        (2023, 1, 1), (2023, 2, 1), (2023, 3, 1), (2023, 4, 2),
        (2023, 5, 1), (2023, 6, 1), (2024, 1, 1),
    ]


# Q2: DATE_PART yıl bilgisi — her kayıt için bir satır, tek sütun
def test_question_2_query():
    result = question_2_query()
    assert all(len(r) == 1 for r in result), "Tek sütun bekleniyor: year"
    assert sorted(int(r[0]) for r in result) == [2023] * 7 + [2024]


# Q3: SUM yaş = 132
def test_question_3_query():
    expected = [(132,)]
    run_common_test(expected, question_3_query)


# Q4: COUNT kurs sayısı = 5 (kaydı olmayan kurs da sayılır)
def test_question_4_query():
    expected = [(5,)]
    run_common_test(expected, question_4_query)


# Q5: Yaşı ortalama yaştan (22) büyük olan öğrenciler (22 yaşındaki Zeynep dahil değil, sıra serbest)
def test_question_5_query():
    expected = [
        (2, 'Ayşe', 'Demir', 23, 'Ankara'),
        (3, 'Mehmet', 'Kaya', 25, 'İzmir'),
        (5, 'Can', 'Öztürk', 24, 'Antalya'),
    ]
    assert sorted(question_5_query()) == expected


# Q6: Her kursun en eski kayıt tarihi (course_id, first_enrollment)
# Kaydı olmayan kurs (5) hiç gelmeyebilir ya da NULL tarihle gelebilir.
def test_question_6_query():
    result = question_6_query()
    assert all(len(r) == 2 for r in result), "İki sütun bekleniyor: course_id, first_enrollment"
    expected = [
        (1, datetime.date(2023, 1, 10)),
        (2, datetime.date(2023, 3, 12)),
        (3, datetime.date(2023, 4, 15)),
        (4, datetime.date(2023, 6, 20)),
    ]
    got = sorted(result, key=lambda r: r[0])
    assert got in (expected, expected + [(5, None)])


# Q7: Kurs başına ortalama yaş (course_name, avg_age)
# Kaydı olmayan kurs hiç gelmeyebilir ya da NULL ortalamayla gelebilir.
def test_question_7_query():
    result = question_7_query()
    assert all(len(r) == 2 for r in result), "İki sütun bekleniyor: course_name, avg_age"
    got = sorted((r[0], _sayi(r[1])) for r in result if r[1] is not None)
    nulls = [r[0] for r in result if r[1] is None]
    assert got == sorted([
        ('Veritabanı Temelleri', 22.0),
        ('İleri SQL', 23.0),
        ('Python Programlama', 24.0),
        ('Web Geliştirme', 24.0),
    ])
    assert nulls in ([], ['Veri Görselleştirme'])


# Q8: En genç öğrencinin yaşı = 17 (kaydı olmayan Elif)
def test_question_8_query():
    expected = [(17,)]
    run_common_test(expected, question_8_query)


# Q9: Ders başına öğrenci sayısı (course_name, student_count)
# Kaydı olmayan kurs hiç gelmeyebilir ya da 0 ile gelebilir (1 gelirse yanlış).
def test_question_9_query():
    result = question_9_query()
    assert all(len(r) == 2 for r in result), "İki sütun bekleniyor: course_name, student_count"
    expected = sorted([
        ('Veritabanı Temelleri', 3),
        ('İleri SQL', 2),
        ('Python Programlama', 2),
        ('Web Geliştirme', 1),
    ])
    got = sorted(result)
    assert got in (expected, sorted(expected + [('Veri Görselleştirme', 0)]))


# Q10: Kayıt olunmuş ders isimleri — tekrarsız, kaydı olmayan kurs gelmez
def test_question_10_query():
    result = question_10_query()
    assert all(len(r) == 1 for r in result), "Tek sütun bekleniyor: course_name"
    assert sorted(r[0] for r in result) == sorted(
        ['Python Programlama', 'Veritabanı Temelleri', 'Web Geliştirme', 'İleri SQL']
    )


def send_post_request(url: str, data: dict, headers: dict = None):
    try:
        response = requests.post(url, json=data, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP error occurred: {http_err} - Status Code: {response.status_code}")
    except Exception as err:
        print(f"Other error occurred: {err}")


class ResultCollector:
    def __init__(self):
        self.passed = 0
        self.failed = 0

    def pytest_runtest_logreport(self, report):
        if report.when == "call":
            if report.passed:
                self.passed += 1
            elif report.failed:
                self.failed += 1


def run_tests():
    collector = ResultCollector()
    pytest.main(["tests"], plugins=[collector])
    uyari = veri_kontrolu()
    if uyari:
        print(uyari)
    total = collector.passed + collector.failed
    print(f"\nToplam Başarılı: {collector.passed}")
    print(f"Toplam Başarısız: {collector.failed}")

    if total == 0:
        print("Hiç test çalıştırılmadı.")
        return

    user_score = round((collector.passed / total) * 100, 2)
    print(f"Skor: {user_score}")

    if USER_ID == 0:
        print("\n⚠️  USER_ID=0 — tests/test_question.py dosyasının başına kendi Kaizu ID'ni yazmadın, skor gönderilmeyecek.")
        return

    url = "https://kaizu-api-8cd10af40cb3.herokuapp.com/projectLog"
    payload = {
        "user_id": USER_ID,
        "project_id": 36,
        "user_score": user_score,
        "is_auto": False
    }
    headers = {"Content-Type": "application/json"}
    send_post_request(url, payload, headers)


if __name__ == "__main__":
    run_tests()
