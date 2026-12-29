# Mimari Doküman — Kalori Takip

> **Durum:** Taslak. Şu an `main` dalında `/health`, ayarlar, loglama, enerji hesapları
> (`src/services/nutrition.py`) ve 400 + Türkçe hata mesajları (`src/api/errors.py`) var. Veritabanı,
> besin/öğün/profil endpoint'leri ve arayüz geliştirme aşamasında. Gereksinimler: [01_PRD.md](01_PRD.md).

## Sistem Mimarisi

```mermaid
flowchart LR
    subgraph canli["Render (canlı ortam)"]
        subgraph docker["Docker konteyneri"]
            API["FastAPI<br/>src/main.py"]
            STATIC["Statik arayüz<br/>src/static"]
            DB[("SQLite<br/>kalori_takip.db")]
        end
    end

    USER["Tarayıcı<br/>HTML / CSS / JS"] -->|"HTTP + JSON"| API
    API -->|"/static"| STATIC
    API -->|"SQLAlchemy"| DB

    DEV["Geliştirici"] -->|"push / PR"| GH["GitHub deposu"]
    GH --> CI["GitHub Actions CI<br/>ruff + pytest"]
    GH -->|"main, elle deploy"| docker
```

- **Arayüz:** Düz HTML/CSS/JS. FastAPI, dosyaları `/static` adresinden sunar; ayrı bir arayüz sunucusu yoktur.
- **API:** İstekleri doğrular, hesapları `src/services` katmanına yaptırır, JSON döndürür.
- **Veritabanı:** Tek dosyalık SQLite. Adresi `DATABASE_URL` ayarından okunur.
- **CI:** Her push ve PR'da `ruff check .` ve `pytest` çalışır. CI deploy yapmaz.
- **Canlı ortam:** Docker imajı Render'da çalışır. Deploy, Render panelinden elle başlatılır.

### Klasör Yapısı

```text
kalori_takip/
├── .github/workflows/ci.yml   # CI: ruff + pytest
├── data/                      # Besin verisi (foods.json eklenecek)
├── docs/                      # PRD, mimari, ekip rehberi
├── src/
│   ├── main.py                # FastAPI uygulaması, /health, /static
│   ├── config.py              # Ayarlar (.env)
│   ├── logging_config.py      # İstek logları ve 500 yanıtı
│   ├── api/                   # Endpoint'ler (router'lar)
│   ├── services/              # İş mantığı (nutrition.py)
│   └── static/                # Arayüz dosyaları
├── tests/                     # pytest testleri
├── Dockerfile
├── pyproject.toml             # ruff ve pytest ayarları
└── requirements.txt           # Sürümü sabit bağımlılıklar
```

`src/services` altında enerji hesapları (`nutrition.py`), `src/api` altında hata yönetimi (`errors.py`)
bulunur. Endpoint dosyaları, `src/static` ve `data` ilgili görevlerle dolacaktır.
Temel kural: endpoint dosyaları yalnızca istek ve yanıtla ilgilenir, hesaplamalar `src/services` altında durur.

### Hesaplama Akışı

Hesaplar `src/services/nutrition.py` dosyasındadır. Fonksiyonlar veritabanından ve
FastAPI'den bağımsızdır; `build_energy_plan` hepsini sırayla çağırır.

```mermaid
flowchart LR
    P["Profil"] --> B["BMR"] --> T["TDEE"] --> H["Hedef kalori"] --> M["Makrolar (g)"]
```

| Adım | Fonksiyon | Hesap |
|---|---|---|
| 1. BMR | `calculate_bmr` | Mifflin-St Jeor: `10 × kilo + 6,25 × boy − 5 × yaş`; erkek `+5`, kadın `−161` |
| 2. TDEE | `calculate_tdee` | `BMR × katsayı`: `sedentary` 1,2 · `light` 1,375 · `moderate` 1,55 · `active` 1,725 · `very_active` 1,9 |
| 3. Hedef kalori | `calculate_target_calories` | `TDEE + ayar`: `lose` −500 · `maintain` 0 · `gain` +300 kcal |
| 4. Makrolar | `calculate_macros` | Protein `%25 / 4`, karbonhidrat `%50 / 4`, yağ `%25 / 9` (kcal/g) |

**Örnek:** 25 yaş, 60 kg, 165 cm, `moderate`, `maintain`, kadın → BMR 1345,25 → TDEE ≈ 2085,1 →
hedef ≈ 2085,1 kcal → protein 130,3 g, karbonhidrat 260,6 g, yağ 57,9 g.

- Ara değerler yuvarlanmadan aktarılır; yalnızca sonuçlar 1 ondalığa yuvarlanır.
- Geçersiz girdide `ValueError` fırlatılır; API katmanı bunu 400'e çevirecektir.

## Veritabanı Şeması (ERD)

Modeller `src/models.py`, bağlantı `src/database.py` dosyasındadır. Tablolar uygulama açılırken
`init_db()` ile oluşturulur.

```mermaid
erDiagram
    users ||--o{ meal_entries : "ekler"
    foods ||--o{ meal_entries : "kullanılır"

    users {
        int id PK
        int age
        string sex
        float weight_kg
        float height_cm
        string activity_level
        string goal
        datetime created_at
    }
    foods {
        int id PK
        string name UK
        float kcal
        float protein_g
        float carbs_g
        float fat_g
    }
    meal_entries {
        int id PK
        int user_id FK
        int food_id FK
        float grams
        string meal_type
        date date
    }
```

| Tablo | Model | Açıklama |
|---|---|---|
| `users` | `User` | Kullanıcı profili; enerji hesaplarının girdileri. `created_at` UTC olarak kendiliğinden yazılır |
| `foods` | `Food` | Besinlerin 100 g için kalori ve makro değerleri; `name` benzersizdir |
| `meal_entries` | `MealEntry` | Kullanıcının belirli bir tarih ve öğünde yediği besin ve gramajı |

- Bir kullanıcının ve bir besinin birden fazla öğün kaydı olabilir; her kayıt tek kullanıcıya ve tek besine bağlıdır.
- Tüm alanlar zorunludur. Olmayan kullanıcı veya besine bağlı kayıt reddedilir (`PRAGMA foreign_keys=ON`).

## API Özeti

"(PR #...)" işaretli endpoint'ler henüz `main` dalında değildir; ilgili PR birleşince eklenecektir.

| Metot | Yol | Açıklama | Başarı kodu | Hata kodları | Sahibi |
|---|---|---|---|---|---|
| GET | `/health` | Sağlık kontrolü | 200 | 500 | K5 |
| POST | `/api/users` | Profil oluşturur | 201 | 400, 500 | K2 |
| GET | `/api/users/{user_id}` | Profili getirir | 200 | 400, 404, 500 | K2 |
| PUT | `/api/users/{user_id}` | Profilin tamamını günceller | 200 | 400, 404, 500 | K2 |
| GET | `/api/users/{user_id}/energy-plan` | BMR, TDEE, hedef kalori ve makroları getirir | 200 | 400, 404, 500 | K2 |
| GET | `/api/summary/daily?user_id=&date=` | Günün kalori ve makro toplamları, hedef, kalan kalori (PR #69) | 200 | 400, 404, 500 | K2 |
| GET | `/api/summary/weekly?user_id=&date=` | Son 7 günün günlük kalori toplamları ve hedef (PR #64) | 200 | 400, 404, 500 | K1 |
| GET | `/api/foods?q=` | Besin arar; sonuç yoksa boş liste (PR #61) | 200 | 400, 500 | K3 |
| GET | `/api/foods/{food_id}` | Besin detayını getirir (PR #61) | 200 | 400, 404, 500 | K3 |
| POST | `/api/meals` | Öğün ekler (PR #61) | 201 | 400, 404, 500 | K3 |
| GET | `/api/meals?user_id=&date=&grouped=` | Günün öğünlerini listeler (PR #61) | 200 | 400, 404, 500 | K3 |
| DELETE | `/api/meals/{meal_id}` | Öğünü siler, gövde döndürmez (PR #61) | 204 | 400, 404, 500 | K3 |

- `date` biçimi `YYYY-MM-DD`'dir. Günlük özette verilmezse bugün, haftalık özette verilmezse bugün biten
  7 gün kullanılır; `/api/meals` için zorunludur.
- `grouped` isteğe bağlıdır; `true` ise öğünler `meal_type` değerine göre gruplanır.

**Hata kodları:** geçersiz girdi **400**, bulunamayan kaynak **404**, beklenmeyen hata **500**.
Tüm hatalar aynı biçimde döner:

```json
{"detail": "Besin bulunamadı."}
```

FastAPI doğrulama hatalarında varsayılan olarak 422 döner; `src/api/errors.py` bunu 400'e ve Türkçe mesaja çevirir.

## Mimari Kararlar (ADR)

### ADR-01: Neden FastAPI?

**Bağlam:** Beş kişilik ekip, 3 haftada JSON dönen küçük bir API yazacak. Arayüz ve backend paralel
geliştirildiği için API sözleşmesinin açık ve denenebilir olması gerekiyor. Hesaplar Python ile yazılıyor.

**Karar:** Backend FastAPI ile yazılır. Aynı uygulama statik arayüzü de sunar.

**Alternatifler:**

- **Flask:** Sade ve yaygındır; ancak doğrulama ve API dokümanı için ek paket gerekir.
- **Django (+ DRF):** Yönetim paneli ve kullanıcı sistemi hazır gelir; kullanıcı girişi kapsam dışı
  olduğu için bu proje için fazla büyüktür.

**Sonuçlar:**

- (+) Tip ipuçlarıyla girdi doğrulama yapılır, `/docs` dokümanı kendiliğinden oluşur.
- (+) `TestClient` ile endpoint'ler sunucu açmadan test edilir.
- (+) Arayüz ve API aynı adresten sunulduğu için CORS ayarı gerekmez.
- (−) Varsayılan 422 yanıtı ekip sözleşmesine uymaz; 400'e çevirmek için ek handler gerekir (#15).
- (−) Veritabanı katmanı hazır gelmez; SQLAlchemy ayrıca kurulur.

### ADR-02: Neden SQLite?

**Bağlam:** Veri küçüktür (150–200 besin, az sayıda kullanıcı ve öğün kaydı). Herkesin projeyi kendi
bilgisayarında ek kurulum yapmadan çalıştırabilmesi ve canlı ortamın ücretsiz kalması gerekiyor.

**Karar:** Veritabanı olarak SQLite, erişim için SQLAlchemy kullanılır. Adres `DATABASE_URL` ile ayarlanır.

**Alternatifler:**

- **PostgreSQL:** Eşzamanlı yazmada güçlüdür ve veriyi kalıcı tutar; ancak ayrı bir sunucu, yerel
  kurulum ve bağlantı bilgisi yönetimi gerektirir.
- **JSON dosyası:** En basit çözümdür; ancak sorgu, ilişki ve veri bütünlüğü elle yazılmalıdır.

**Sonuçlar:**

- (+) Ayrı sunucu gerekmez; yerelde, CI'da ve Docker'da aynı şekilde çalışır.
- (+) SQLAlchemy sayesinde ileride PostgreSQL'e geçiş daha kolaydır.
- (−) **Render'ın ücretsiz planında veritabanı her deploy'da ve yeniden başlatmada sıfırlanır.**
  Kullanıcı ve öğün kayıtları kaybolur. Bu yüzden tablolar ve besin verisi uygulama açılırken
  yüklenmeli, tekrar çalıştığında aynı besini ikinci kez eklememelidir.
- (−) Aynı anda tek yazma işlemi yapılabilir; bu ölçekte sorun beklenmez.
- (−) `lower()` ve `LIKE`, Türkçe harflerde (İ, Ş, Ğ) büyük-küçük harf eşleştirmez; arama için
  adın sadeleştirilmiş hâli Python ile karşılaştırılmalıdır.

### ADR-03: Neden 422 yerine 400 ve Türkçe hata mesajı?

**Bağlam:** FastAPI, geçersiz girdide varsayılan olarak 422 ve İngilizce, liste biçiminde bir `detail`
döner. PRD ise 400 ve anlaşılır bir Türkçe mesaj istiyor. Arayüzün mesajı ayrıca işlemeden kullanıcıya
gösterebilmesi ve tüm hataların aynı biçimde (`{"detail": "..."}`) dönmesi gerekiyor.

**Karar:** `src/api/errors.py` içindeki tek bir handler, `RequestValidationError` hatalarını yakalar ve
400 ile tek satırlık Türkçe `detail` döner. `src/main.py` handler'ı `register_error_handlers(app)` ile
kaydeder. Örnek: `{"detail": "kilo 0'dan büyük olmalıdır."}`

**Alternatifler:**

- **Varsayılan 422'yi korumak:** Ek kod gerektirmez; ancak PRD'ye uymaz ve İngilizce hata listesini
  Türkçeye çevirme işi arayüze kalır.
- **Her endpoint'te elle doğrulama:** Mesajlar tam denetlenir; ancak aynı kod tekrarlanır ve üç kişinin
  yazdığı endpoint'lerde mesajlar zamanla farklılaşır.

**Sonuçlar:**

- (+) Endpoint'ler yalnızca Pydantic kurallarını yazar; 400 ve Türkçe mesaj kendiliğinden gelir.
- (+) Birden fazla hata tek metinde birleşir; arayüz `detail` alanını doğrudan gösterebilir.
- (+) Davranış `tests/test_errors.py` ile korunur (negatif kilo, eksik alan, bozuk JSON vb.).
- (−) Yeni alanların Türkçe adı `FIELD_NAMES` sözlüğüne eklenmelidir; eklenmezse mesajda İngilizce alan
  adı görünür. Karşılığı yazılmamış hata türlerinde genel "geçersiz" mesajı döner.
- (−) Hatalar tek metin olduğu için arayüz, hangi alanın hatalı olduğunu ayrı bir bilgi olarak alamaz.
- (−) `/docs` sayfası varsayılan 422 yanıtını göstermeye devam eder; 400 ayrıca belirtilmelidir.
- (−) Handler yalnızca istek doğrulama hatalarını yakalar; servislerin fırlattığı `ValueError` ayrıca
  400'e çevrilmelidir.
