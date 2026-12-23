# Test Raporu

> Taslak. Test Sonuçları 3. haftada doldurulacak, diğer bölümler proje ilerledikçe güncellenecek.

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

**Sürekli entegrasyon:** GitHub Actions her push ve PR'da iki iş çalıştırır (`.github/workflows/ci.yml`):

- `test`: `ruff check .` ve `pytest --cov` (test kapsamı `src/` için ölçülür).
- `docker`: imajı derler, konteyneri başlatır ve `/health` yanıtını kontrol eder.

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

Test kapsamını görmek için: `python -m pytest --cov` (satır ve dal kapsamı, eksik satırlarla birlikte).

Docker imajını kontrol etmek için:

```bash
docker build -t kalori-takip .
docker run --rm -p 8000:8000 kalori-takip
```

Ardından <http://localhost:8000/health> adresi `{"status":"ok"}` döndürmelidir.

## Test Sonuçları

_3. haftada son CI koşusu ve test kapsamı ile doldurulacak._

## Bilinen Kısıtlar

**Uygulama ve canlı ortam**

- **Kalıcı olmayan veri:** Render'ın ücretsiz planında disk kalıcı değildir. SQLite dosyası her
  deploy'da ve yeniden başlatmada silinir; kullanıcı ve öğün kayıtları kaybolur.
- **Uyku modu:** Ücretsiz servis bir süre istek almazsa uyur. Sonraki ilk istek yavaş yanıtlanır.
- **Elle yayınlama:** `main`'e gelen değişiklikler canlıya otomatik çıkmaz, Render panelinden
  Manual Deploy gerekir. Canlı sürüm `main`'in gerisinde kalabilir.
- **Kimlik doğrulama yok:** Kullanıcı girişi MVP kapsamı dışındadır, kullanıcılar `id` ile
  tanımlanır. Bu nedenle uygulamaya gerçek kişisel veri girilmemelidir.

**Test kapsamı**

- **Arayüz:** Otomatik tarayıcı testi yoktur, arayüz elle denenir.
- **Canlı ortam:** Otomatik testler canlı adrese karşı çalışmaz, canlı akış elle kontrol edilir.
- **Yük:** Performans ve eşzamanlı kullanım test edilmedi.
