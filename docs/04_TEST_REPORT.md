# Test Raporu

> Son güncelleme: 28 Aralık 2026. Birleşmeyi bekleyen PR'ların testleri "PR'da" olarak işaretlidir.
> Tüm PR'lar `main`'e girince sonuçlar son CI koşusuyla güncellenecek.

## Test Stratejisi

Testler `pytest` ile yazılır. Kod kalitesi `ruff` ile denetlenir. Her yeni endpoint için en az bir
başarılı ve bir hata senaryosu test edilir.

| Seviye | Neyi doğrular | Dosya | Durum |
|---|---|---|---|
| API | `/health` yanıtı, bilinmeyen adreste 404 | `tests/test_health.py` | `main`'de |
| API | İstek logları, 4xx yanıtların korunması, beklenmeyen hatada 500 | `tests/test_logging.py` | `main`'de |
| API | Geçersiz girdide 400 ve Türkçe hata mesajları | `tests/test_errors.py` | `main`'de |
| Birim | BMR, TDEE, hedef kalori ve makro hesapları | `tests/test_nutrition.py` | `main`'de |
| Birim | Hesaplarda uç durumlar, NaN ve sonsuz değerler | `tests/test_nutrition_edge_cases.py` | `main`'de |
| Veritabanı | User, Food ve MealEntry modelleri | `tests/test_models.py` | `main`'de |
| API | Profil oluşturma, getirme, güncelleme, enerji planı | `tests/test_users.py` | PR'da (#59) |
| Veri | Besin verisi ve yükleme kodu | `tests/test_seed.py` | PR'da (#60, #62) |
| API | Besin arama, öğün ekleme, listeleme, silme | `tests/test_foods_and_meals.py` | PR'da (#61) |
| API | Ana sayfanın ve statik dosyaların sunulması | `tests/test_frontend.py` | PR'da (#48) |
| API | Haftalık özet | `tests/test_weekly_summary.py` | PR'da (#64) |
| Entegrasyon | Profil → enerji planı → güncelleme, uygulama yeniden başlayınca verinin korunması | `tests/test_integration_profile.py` | `test/meal-flow` dalında |
| Entegrasyon | Profil → besin ara → öğün ekle → haftalık özet → sil | `tests/test_integration_meals.py` | Yazıldı, #59, #60, #61 ve #64'ü bekliyor |

**Hata senaryoları:** Geçersiz girdi 400, bulunamayan kaynak 404, beklenmeyen hata 500 döner.
500 yanıtında hata ayrıntısı kullanıcıya gösterilmez, yalnızca loga yazılır.

**Test verisi:** Entegrasyon testleri, geliştirme verisinden ayrı ve her test için yeniden oluşturulan
geçici bir SQLite dosyasında çalışır (`tests/conftest.py`, `integration_client` fixture'ı).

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

| Koşu | Tarih | Sonuç | Kapsam |
|---|---|---|---|
| [`main` CI koşusu](https://github.com/nisanurguven/kalori_takip/actions/runs/52101811253) (`220c311`) | 27 Aralık 2026 | 163 test geçti, `ruff` temiz | %83 |
| Yerel ön kontrol: `main` ile #48, #59, #60, #61, #62, #63 ve #64 geçici olarak birleştirildi | 28 Aralık 2026 | 254 test geçti | %93 |

İkinci satır resmî CI sonucu değildir; açık PR'ların birlikte çalıştığını önceden görmek için yapıldı.
Bu koşuda kapsamı %100'ün altında kalan dosyalar `src/api/errors.py` (%70, bazı hata mesajı türleri)
ve `src/database.py` (%96) oldu.

**Tarayıcı denemesi (28 Aralık 2026, yerel, Microsoft Edge, geçici betikle):** Profil kaydetme, besin arama, öğün
ekleme, günlük özet ve haftalık özet çalıştı. PR #63'te üç sorun bulundu:

- Sekme kapanınca profil bağlantısı kayboluyor (`sessionStorage`).
- Sunucudaki veri silinirse açık sayfada profil güncellemesi sürekli 404 dönüyor.
- Enerji planı hesaplanamayan uç profillerde öğün listesi yenilenmiyor.

**Henüz yapılmayanlar:** Günlük özet API'sinin (#16) entegrasyon testi ve canlı ortam denemesi (#41).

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
