# Test Raporu

> Taslak. Test Sonuçları ve Bilinen Kısıtlar proje ilerledikçe doldurulacak.

## Test Stratejisi

Testler `pytest` ile yazılır. Kod kalitesi `ruff` ile denetlenir. Her yeni endpoint için en az bir
başarılı ve bir hata senaryosu test edilir.

| Seviye | Neyi doğrular | Dosya | Durum |
|---|---|---|---|
| API | `/health` yanıtı, bilinmeyen adreste 404 | `tests/test_health.py` | Hazır |
| API | İstek logları, 4xx yanıtların korunması, beklenmeyen hatada 500 | `tests/test_logging.py` | Hazır |
| Birim | BMR, TDEE, hedef kalori ve makro hesapları | `tests/test_nutrition.py` | Planlandı |
| API | Profil, besin arama, öğün ve özet endpoint'leri | Endpoint'lerle birlikte | Planlandı |
| Entegrasyon | Profil oluştur → besin ara → öğün ekle → günlük özeti kontrol et | `test/meal-flow` dalında | Planlandı |

**Hata senaryoları:** Geçersiz girdi 400, bulunamayan kaynak 404, beklenmeyen hata 500 döner.
500 yanıtında hata ayrıntısı kullanıcıya gösterilmez, yalnızca loga yazılır.

**Test verisi:** Veritabanı kullanan testler, geliştirme verisinden ayrı bir veritabanında
çalışacak (pytest fixture).

**Sürekli entegrasyon:** GitHub Actions her push ve PR'da `ruff check` ve `pytest` çalıştırır
(`.github/workflows/ci.yml`).

## Çalıştırma Komutları

Komutlar projenin ana klasöründe çalıştırılır. Python 3.12 gerekir.

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest
.venv\Scripts\python -m ruff check .
```

Linux / macOS:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest
.venv/bin/python -m ruff check .
```

Tek bir test dosyası için komutun sonuna dosya yolu eklenir: `python -m pytest tests/test_health.py -v`

Docker imajını kontrol etmek için:

```bash
docker build -t kalori-takip .
docker run --rm -p 8000:8000 kalori-takip
```

Ardından <http://localhost:8000/health> adresi `{"status":"ok"}` döndürmelidir.

## Test Sonuçları

_3. haftada son CI koşusu ve test kapsamı ile doldurulacak._

## Bilinen Kısıtlar

_Doldurulacak._
