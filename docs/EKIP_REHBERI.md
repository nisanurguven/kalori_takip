# Ekip Başlangıç Rehberi

**Hazırlayan:** K5 (DevOps & Test, @Yasin-Dikbas) · **Durum tarihi:** 16 Aralık 2026

Bu dosya iki okuyucu için yazıldı: ekip üyeleri ve kullandıkları YZ asistanı (Claude vb.).
Projede nelerin hazır olduğunu, herkesin neyi kullanacağını ve nereden başlayacağını anlatır.

## 1. Nasıl kullanılır?

1. Repoyu klonla ve kurulumu yap (4. bölüm).
2. Claude'u `kalori_takip` klasöründe aç, bu dosyayı ver ve kendi rolünü yaz:

   > Ben K3'üm. `docs/EKIP_REHBERI.md` dosyasını oku. Önce reponun güncel durumunu kontrol et,
   > sonra 8. bölümdeki ilk görevimden başlayalım.

### YZ asistanı için kurallar

- Bu dosya 16 Aralık 2026'daki durumu anlatır. İşe başlamadan `git pull` yap, `main`'i ve ilgili
  issue'yu kontrol et. Çelişki varsa güncel kod ve issue geçerlidir.
- Yalnızca kullanıcının rolündeki görevi yap. Başka rolün dosyasını değiştirmek gerekiyorsa önce
  kullanıcıya söyle.
- `main`'e doğrudan push yapma. Her görev kendi branch'inde yapılır ve PR ile birleşir.
- Kodu `src.` ile import et (ör. `from src.config import get_settings`).
- Yeni bağımlılığı sürümüyle birlikte `requirements.txt`'ye ekle.
- Her yeni endpoint için en az bir başarılı ve bir hata testi yaz.
- PR'dan önce `ruff check .` ve `pytest` çalıştır, ikisi de geçmeli.
- `.env`, şifre veya API anahtarı commit'leme.
- 6. bölüm bir **öneridir**. Ekip farklı karar verdiyse ekibin kararı geçerlidir.

## 2. Bağlantılar

| Ne | Adres |
|---|---|
| Repo | <https://github.com/nisanurguven/kalori_takip> |
| Görevler | <https://github.com/nisanurguven/kalori_takip/issues> |
| CI koşuları | <https://github.com/nisanurguven/kalori_takip/actions> |
| Canlı site | <https://kalori-takip-6zqy.onrender.com> |
| Health | <https://kalori-takip-6zqy.onrender.com/health> |
| Canlı API dokümanı | <https://kalori-takip-6zqy.onrender.com/docs> |

Canlı sitenin ana adresi şu an `{"detail":"Not Found"}` döner. Bu normal, henüz ana sayfa yok.

## 3. Neler hazır?

### `main`'de olanlar

| Dosya | Ne yapar | Kim, nasıl kullanır |
|---|---|---|
| `src/main.py` | FastAPI uygulaması, `GET /health`, `/static` sunumu | Endpoint yazan herkes router'ını buraya bağlar |
| `src/config.py` | Ayarları `.env`'den okur: `app_name`, `database_url`, `log_level` | K3 veritabanı adresini buradan alır |
| `src/logging_config.py` | İstekleri loglar, beklenmeyen hatada 500 döner | Kendiliğinden çalışır, ek kod gerekmez |
| `src/api/` | Boş paket | K1, K2, K3: endpoint dosyaları |
| `src/services/` | Boş paket | K2: `nutrition.py` |
| `src/static/` | Boş klasör, `/static` adresinden sunulur | K4: HTML, CSS, JS |
| `data/` | Boş klasör | K3: `foods.json` |
| `docs/` | Boş klasör | K1, K2, K3, K5: dokümanlar |
| `tests/conftest.py` | `client` fixture'ı (FastAPI test istemcisi) | Endpoint testi yazan herkes |
| `tests/test_health.py`, `tests/test_logging.py` | 5 test | Örnek olarak bakılabilir |
| `pyproject.toml` | ruff (satır sınırı 100) ve pytest ayarları | Herkes |
| `requirements.txt` | Sürümü sabit bağımlılıklar, SQLAlchemy dahil | Herkes |
| `.github/workflows/ci.yml` | Her push ve PR'da `ruff check`, `pytest` (kapsam raporuyla) ve Docker build | Kendiliğinden çalışır |
| `Dockerfile`, `.dockerignore` | Docker imajı | K1 README'de anlatır |
| `.env.example` | Örnek ayarlar | İstenirse `.env` olarak kopyalanır |

### Henüz `main`'de olmayanlar

| İş | Nerede |
|---|---|
| `docs/01_PRD.md` (K1) | `docs/prd` branch'i, PR #43, K2'nin incelemesini bekliyor |
| `docs/04_TEST_REPORT.md` (K5) | `docs/test-report` branch'i; Test Sonuçları 3. haftada dolacak |

### Henüz hiç yazılmamış olanlar

Veritabanı, modeller, besin verisi, enerji hesapları, `/health` dışındaki tüm endpoint'ler ve arayüz.

## 4. Kurulum

Gerekenler: Git ve Python 3.12. Docker isteğe bağlı.

```powershell
git clone https://github.com/nisanurguven/kalori_takip.git
cd kalori_takip
git config user.name "GitHub kullanıcı adın"
git config user.email "GitHub'daki e-postan"
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest
.venv\Scripts\python -m uvicorn src.main:app --reload
```

Son komuttan sonra <http://localhost:8000/health> `{"status":"ok"}` döndürmelidir. Yazılan
endpoint'ler <http://localhost:8000/docs> adresinde denenebilir.

macOS ve Linux'ta `.venv\Scripts\python` yerine `.venv/bin/python` kullanılır.

- E-posta GitHub'dakiyle aynı olmazsa commit'ler sana sayılmaz. Gerçek adresini göstermek
  istemezsen GitHub → Settings → Emails altındaki `...@users.noreply.github.com` adresini kullan.
- Push yapabilmek için repo davetini kabul etmiş olman gerekir.

## 5. Çalışma akışı

```bash
git checkout main
git pull
git checkout -b feature/dal-adi      # adı issue'da yazıyor
# çalış, küçük commit'ler at
ruff check .
pytest
git push -u origin feature/dal-adi
# GitHub'da PR aç, reviewer ekle
```

`ruff` veya `pytest` bulunamazsa `.venv\Scripts\python -m ruff check .` biçiminde çalıştır.

- **PR açıklamasına** `Closes #<issue no>` yaz, birleşince issue kendiliğinden kapanır.
- **İnceleme sırası:** K1'in PR'ını K2, K2'ninkini K3, K3'ünkini K4, K4'ünkini K5, K5'inkini K1 inceler.
- **Onaylama:** PR → Files changed → Review changes → Approve → Submit review.
- **Birleştirme:** CI yeşil ve 1 onay varsa.
- **Commit:** Haftada en az 3 farklı günde, küçük ve anlamlı commit'ler (`feat:`, `fix:`, `docs:`, `test:`, `ci:`).
- **YZ notu:** Herkes en az 1 başarılı prompt ve 1 YZ hatası ile çözümünü not alır. K1 bunları
  `docs/03_AI_WORKFLOW.md`'de toplayacak.

## 6. Ortak sözleşme

### Planda ve issue'larda kesinleşenler

| Endpoint | Sahibi | Issue |
|---|---|---|
| `POST /api/users`, `GET` ve `PUT /api/users/{id}`, `GET /api/users/{id}/energy-plan` | K2 | #14 |
| `GET /api/summary/daily?user_id=&date=` | K2 | #16 |
| `GET /api/foods?q=`, `GET /api/foods/{id}` | K3 | #17 |
| `POST /api/meals`, `GET /api/meals?user_id=&date=`, `DELETE /api/meals/{id}` | K3 | #18 |
| `GET /api/summary/weekly?user_id=` | K1 | #28 |

Hata kodları: geçersiz girdi **400**, bulunamayan kaynak **404**, beklenmeyen hata **500**.

### Öneri: alan adları ve değerler

Bunlar henüz ekipçe onaylanmadı. K2, K3 ve K4 kod yazmadan önce bunları onaylasın veya değiştirsin;
herkes farklı ad kullanırsa parçalar birleşmez.

| Konu | Öneri |
|---|---|
| Cinsiyet `sex` | `female`, `male` |
| Aktivite `activity_level` | `sedentary`, `light`, `moderate`, `active`, `very_active` |
| Hedef `goal` | `lose`, `maintain`, `gain` |
| Öğün `meal_type` | `breakfast`, `lunch`, `dinner`, `snack` |
| Profil alanları | `age`, `sex`, `weight_kg`, `height_cm`, `activity_level`, `goal` |
| Besin alanları (100 g için) | `id`, `name`, `kcal`, `protein_g`, `carbs_g`, `fat_g` |
| Öğün alanları | `user_id`, `food_id`, `grams`, `meal_type`, `date` |
| Enerji planı alanları | `bmr`, `tdee`, `target_kcal`, `protein_g`, `carbs_g`, `fat_g` |
| Tarih | `YYYY-MM-DD` |
| Hata yanıtı | `{"detail": "Türkçe mesaj"}` (500 yanıtı zaten böyle dönüyor) |

### Yeni endpoint ekleme örneği

```python
# src/api/foods.py
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/api/foods", tags=["foods"])


@router.get("/{food_id}")
def get_food(food_id: int):
    raise HTTPException(status_code=404, detail="Besin bulunamadı.")
```

```python
# src/main.py
from src.api import foods

app.include_router(foods.router)
```

```python
# tests/test_foods.py
def test_unknown_food_returns_404(client):
    assert client.get("/api/foods/999999").status_code == 404
```

`src/main.py`'ye birden fazla kişi satır ekleyeceği için küçük çakışmalar çıkabilir. Çözerken iki
tarafın satırlarını da koru.

## 7. Öncelik sırası

1. **K3: veritabanı modelleri (#6).** En acil iş. K2'nin profil API'si, K3'ün kendi API'leri ve
   K5'in entegrasyon testi bunu bekliyor.
2. **Aynı anda başlayabilecekler:** K2 enerji hesapları (#4), K4 arayüz iskeleti (#9), K1 `AGENTS.md`
   (#12). Bunlar veritabanını beklemez.
3. **Modeller birleşince:** K2 profil API'si (#14), K3 besin ve öğün API'leri (#17, #18), K5 test
   veritabanı fixture'ı (#25).

## 8. Kişi kişi: ne kullanacaksın, nereden başlayacaksın?

### K1: Proje Yöneticisi & Dokümantasyon (@nisanurguven)

**Hemen yapılacaklar**
- #6, #7, #8, #17, #18, #19, #34 ve #35 numaralı issue'lar kimseye atanmamış, K3'e ata. K3
  atanamıyorsa repo davetini kabul etmemiş olabilir.
- #13: Settings → Branches → `main` kuralına `test` adlı status check'i zorunlu olarak ekle. CI hazır.
- PR #43'ün (PRD) K2 tarafından incelenmesini sağla.

**Kullanacakların**
- `AGENTS.md` (#12) için bu dosyanın 1., 3. ve 5. bölümleri.
- README (#26) için 4. bölümdeki kurulum ve şu Docker komutları:
  `docker build -t kalori-takip .` ve `docker run --rm -p 8000:8000 kalori-takip`
- `SUBMISSION.json` (#30) için 2. bölümdeki canlı URL ve health adresi. Son CI linkini 3. haftada K5 verecek.

**Sonraki işler:** #27, #28 (K3'ün modellerini ve öğün verisini bekler), #29, #30, #31.

### K2: Backend, Hesaplama & Profil (@beyza4235)

**İlk görev:** #4, `feature/energy-calculations`. Veritabanı gerekmez.
- `src/services/nutrition.py` ve `tests/test_nutrition.py` (en az 5 test).
- Formüller, aktivite katsayıları ve makro oranları (%50 karbonhidrat, %25 protein, %25 yağ) PR
  #43'teki PRD'de. Oradaki örneği test olarak kullanabilirsin: 25 yaş, 60 kg, 165 cm, orta
  hareketli kadın → BMR 1345,25, TDEE yaklaşık 2085 kcal.

**Sonra:** #5 (`docs/02_ARCHITECTURE.md`), #14, #15, #16, #32, #33.

**Bil**
- 500 hataları hazır. #15'te sana 422 yerine 400 dönen handler ve Türkçe mesajlar kalıyor. Hata
  biçimi: `{"detail": "mesaj"}`
- K1'in PR'larını sen incelersin. Şu an #43 seni bekliyor.

### K3: Veritabanı & Besin Verisi (@belyan25)

**İlk görev:** #6, `feature/db-models`. Ekibin en çok beklediği iş.
- SQLAlchemy `requirements.txt`'de var, adres `get_settings().database_url` ile gelir.
- `src/database.py` içinde oturum veren bir `get_db` fonksiyonu yaz ve endpoint'lerde
  `Depends(get_db)` kullan. K5 testlerde bunu ayrı bir veritabanıyla değiştirecek.
- Bu PR'ı küçük tut ve hızlı birleştir; besin verisi ayrı PR olsun.

**Sonra:** #7, #8, #17, #18, #19, #34, #35.

**Bil**
- Seed kodunu `src/` altına koy. Docker imajına yalnızca `src/` ve `data/` giriyor.
- Render'ın ücretsiz planında veritabanı her deploy'da silinir. Bu yüzden tablolar ve besinler
  uygulama açılırken yüklenmeli, tekrar çalışınca aynı besini ikinci kez eklememeli.
- SQLite'ın `lower()` ve `LIKE` işlevleri Türkçe harflerde (İ, Ş, Ğ...) büyük-küçük harfi eşleştirmez.
  Aramada Python ile sadeleştirilmiş bir ad karşılaştırmak daha güvenli.
- `*.db` dosyaları `.gitignore`'da, commit'lenmez.
- K2'nin PR'larını sen incelersin.

### K4: Frontend & Grafikler (@Semanurkzu)

**İlk görev:** #9, `feature/frontend-layout`.
- Dosyaları `src/static/` altına koy. `index.html` ekleyince <http://localhost:8000/static/index.html>
  adresinde açılır, ek ayar gerekmez.
- CSS ve JS'i `/static/style.css` gibi tam yolla bağla.
- Ana adresin (`/`) `index.html`'i açması henüz ayarlı değil. Sayfa hazır olunca K5 ile ekleyin.

**Sonra:** #10 (API'yi beklemeden sahte veriyle), #20, #21, #22, #36, #37, #38.

**Bil**
- Sahte veride 6. bölümdeki alan adlarını kullanırsan gerçek API'ye geçiş kolay olur.
- Hata mesajlarını yanıttaki `detail` alanından göster.
- K3'ün PR'larını sen incelersin, seninkileri K5 inceler.

### K5: DevOps & Test (@Yasin-Dikbas)

**Biten:** #1 iskelet, #2 CI, #3 Docker, #23 Render, #24 loglama. #40 test raporu taslak hâlinde.

**Bekleyen:** #25 entegrasyon testi (modelleri ve API'leri bekliyor), #39 test kapsamı ve CI'da
Docker build, #40'ın sonuç bölümü, #41 son deploy.

## 9. Canlı ortam hakkında

- `main`'e giren kod canlıya **kendiliğinden çıkmaz**. K5 Render panelinden elle yayınlar; önemli bir
  özellik birleşince K5'e haber ver.
- Ücretsiz servis boşta kalınca uyur, sonraki ilk açılış yavaş olabilir.
- Canlıdaki kayıtlar deploy ve yeniden başlatmada silinir.
- Kullanıcı girişi yok. Canlıya gerçek kişisel veri girmeyin.

## 10. Takılırsan

| Sorun | Çözüm |
|---|---|
| Push reddedildi (403) | Repo davetini kabul et, doğru GitHub hesabıyla giriş yap |
| CI kırmızı | PR'daki `test` → Details ile hatayı oku; yerelde `ruff check .` ve `pytest` çalıştır |
| `No module named src` | Komutu `kalori_takip` ana klasöründe çalıştır |
| Paket bulunamadı | `git pull` sonrası `requirements.txt`'yi yeniden kur |
| PR'da çakışma var | Branch'indeyken `git fetch`, `git merge origin/main`, çakışmayı çöz, push et |
| CI, Docker veya Render sorunu | K5'e yaz |
