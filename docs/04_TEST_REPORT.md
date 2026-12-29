# Test Raporu

> Son güncelleme: 29 Aralık 2026. Aşağıdaki testlerin tamamı `main` dalındadır.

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
| API | Profil oluşturma, getirme, güncelleme, enerji planı | `tests/test_users.py` | `main`'de |
| Veri | Besin verisi ve yükleme kodu | `tests/test_seed.py` | `main`'de |
| API | Besin arama, öğün ekleme, listeleme, silme | `tests/test_foods_and_meals.py` | `main`'de |
| API | Ana sayfanın ve statik dosyaların sunulması | `tests/test_frontend.py` | `main`'de |
| API | Günlük özet | `tests/test_daily_summary.py` | `main`'de |
| API | Haftalık özet | `tests/test_weekly_summary.py` | `main`'de |
| API | Arayüzün çağırdığı yolların uygulamada kayıtlı olması | `tests/test_frontend_routes.py` | `main`'de |
| Entegrasyon | Profil → enerji planı → güncelleme, uygulama yeniden başlayınca verinin korunması | `tests/test_integration_profile.py` | `main`'de |
| Entegrasyon | Profil → besin ara → öğün ekle → günlük ve haftalık özet → sil | `tests/test_integration_meals.py` | `main`'de |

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
| [`main` CI koşusu](https://github.com/nisanurguven/kalori_takip/actions/runs/52543044535) (`7819d3e`) | 29 Aralık 2026 | 279 test geçti, `ruff` temiz | %94 |

Kapsamı %100'ün altında kalan dosyalar `src/api/errors.py` (%70, bazı hata mesajı türleri) ve
`src/database.py` (%96).

**Canlı ortam denemesi (29 Aralık 2026, sürüm `7819d3e`):** Canlı adres, Microsoft Edge'de geçici bir
betikle masaüstü (1280 px) ve telefon (375 px) genişliğinde denendi. Fiziksel telefonda denenmedi.

| Adım | Sonuç |
|---|---|
| Profil: 25 yaş, kadın, 60 kg, 165 cm, orta hareketli, kilo koruma | Hedef 2.085,1 kcal |
| "mercimek" araması, 200 g mercimek çorbası ekleme | 157,1 kcal, Bugün sekmesinde kalan 1.928 kcal |
| Haftalık sekmesi | Eklenen öğün ve günlük hedef göründü |
| Öğünü silme | Kayıt listeden kalktı |
| Kiloya `-5` yazma | Formda Türkçe uyarı, API'de 400: "kilo en az 30 olmalıdır." |
| Günlük özet API'si: kahvaltıda 200 g, akşam 100 g mercimek çorbası | Kahvaltı 157,1 kcal, akşam 78,5 kcal, toplam 235,6 kcal |

**Denemelerde bulunan ve düzeltilen hatalar**

- Sekme kapanınca profil bağlantısı kayboluyordu (#63).
- Sunucudaki veri silinince profil güncellemesi sürekli 404 dönüyordu (#63).
- Enerji planı hesaplanamayan uç profillerde öğün listesi yenilenmiyordu (#63).
- İlk canlı denemede Bugün ve Haftalık sekmeleri 404 aldı; besin ve öğün API'leri `main`'de değildi.
  API'ler eklendi ve bunu denetleyen `tests/test_frontend_routes.py` yazıldı (#72).

## Bilinen Kısıtlar

**Uygulama ve canlı ortam**

- **Kalıcı olmayan veri:** Render'ın ücretsiz planında disk kalıcı değildir. SQLite dosyası her
  deploy'da, yeniden başlatmada ve servis uykuya geçince silinir; kullanıcı ve öğün kayıtları kaybolur.
- **Uyku modu:** Ücretsiz servis 15 dakika istek almazsa uyur. Sonraki ilk istek yavaş yanıtlanır.
- **Elle yayınlama:** `main`'e gelen değişiklikler canlıya otomatik çıkmaz, Render panelinden
  Manual Deploy gerekir. Canlı sürüm `main`'in gerisinde kalabilir.
- **Kimlik doğrulama yok:** Kullanıcı girişi MVP kapsamı dışındadır, kullanıcılar `id` ile
  tanımlanır. Bu nedenle uygulamaya gerçek kişisel veri girilmemelidir.

**Test kapsamı**

- **Arayüz:** Otomatik tarayıcı testi yoktur, arayüz elle denenir.
- **Canlı ortam:** Otomatik testler canlı adrese karşı çalışmaz, canlı akış elle kontrol edilir.
- **Yük:** Performans ve eşzamanlı kullanım test edilmedi.
