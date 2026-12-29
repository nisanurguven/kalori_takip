# Kalori Takip

Günlük kalori ve makro besin (protein, karbonhidrat, yağ) takibi yapan web uygulaması.
Kullanıcının bazal metabolizma hızını (BMR) ve günlük enerji ihtiyacını (TDEE) hesaplar,
yediği besinleri kaydeder ve hedefine göre ne kadar kaldığını gösterir.

**Teknolojiler:** Python · FastAPI · SQLite · Docker · GitHub Actions · Render

[![CI](https://github.com/nisanurguven/kalori_takip/actions/workflows/ci.yml/badge.svg)](https://github.com/nisanurguven/kalori_takip/actions/workflows/ci.yml)

## Canlı Uygulama

| Ne | Adres |
|---|---|
| Uygulama | <https://kalori-takip-6zqy.onrender.com> |
| Sağlık kontrolü | <https://kalori-takip-6zqy.onrender.com/health> → `{"status": "ok"}` |
| API dokümanı (Swagger) | <https://kalori-takip-6zqy.onrender.com/docs> |

> Render ücretsiz planda uygulama bir süre istek almazsa uyur; ilk açılış 30–60 saniye sürebilir.

## Ekip

| Rol | GitHub |
|---|---|
| Proje Yöneticisi & Dokümantasyon | [@nisanurguven](https://github.com/nisanurguven) |
| Backend – Hesaplama & Profil | [@beyza4235](https://github.com/beyza4235) |
| Veritabanı & Besin Verisi | [@belyan25](https://github.com/belyan25) |
| Frontend & Grafikler | [@Semanurkzu](https://github.com/Semanurkzu) |
| DevOps & Test | [@Yasin-Dikbas](https://github.com/Yasin-Dikbas) |

## Çalışma Kuralları

- `main` dalına doğrudan push yapılmaz; her iş kendi dalında yapılır ve Pull Request ile birleştirilir.
- Dal adları: `feature/...`, `fix/...`, `docs/...`, `test/...`, `ci/...`
- Her PR en az bir ekip arkadaşı tarafından incelenir.

## Kurulum

Gereksinim: Python 3.12+ ve Git.

```bash
git clone https://github.com/nisanurguven/kalori_takip.git
cd kalori_takip
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # isteğe bağlı; varsayılan ayarlar da çalışır
```

Ayarlar (`.env`):

| Değişken | Varsayılan | Açıklama |
|---|---|---|
| `APP_NAME` | `Kalori Takip` | Uygulama adı |
| `DATABASE_URL` | `sqlite:///./kalori_takip.db` | Veritabanı adresi |
| `LOG_LEVEL` | `INFO` | Log seviyesi |

## Çalıştırma

```bash
uvicorn src.main:app --reload
```

Uygulama <http://localhost:8000> adresinde açılır. Tablolar ilk açılışta otomatik oluşturulur.
Kontrol: <http://localhost:8000/health> · API dokümanı: <http://localhost:8000/docs>

## Docker ile Çalıştırma

```bash
docker build -t kalori-takip .
docker run --rm -p 8000:8000 kalori-takip
```

Ardından <http://localhost:8000/health> adresi `{"status": "ok"}` döndürmelidir.

## Testler ve Kod Kontrolü

```bash
ruff check .     # kod stili ve hata kontrolü
pytest           # tüm testler
pytest --cov     # testler + kapsam raporu
```

CI (GitHub Actions) her push ve PR'da `ruff`, `pytest --cov` ve Docker imajı + `/health`
kontrolünü çalıştırır. `main`'e birleştirmek için CI'ın yeşil olması gerekir.

## Proje Yapısı

```text
src/            uygulama kodu (main.py, api/, services/, models.py, static/)
tests/          pytest testleri
data/           besin verisi
docs/           PRD, mimari, YZ iş akışı ve test raporu
Dockerfile      konteyner tanımı
AGENTS.md       YZ asistanı kuralları
```

## Dokümanlar

- [01_PRD.md](docs/01_PRD.md) — ürün gereksinimleri ve biyolojik temel
- [02_ARCHITECTURE.md](docs/02_ARCHITECTURE.md) — mimari, ERD, API tablosu, ADR'ler
- [03_AI_WORKFLOW.md](docs/03_AI_WORKFLOW.md) — YZ ile geliştirme süreci
- [04_TEST_REPORT.md](docs/04_TEST_REPORT.md) — test sonuçları ve kapsam
- [EKIP_REHBERI.md](docs/EKIP_REHBERI.md) — ekip başlangıç rehberi
