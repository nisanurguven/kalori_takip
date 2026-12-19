# Yapay Zeka Kodlama Asistanı Kuralları

Bu dosya, projede kullanılan YZ kodlama asistanları (Claude, Copilot, Cursor vb.) için kuralları
belirler. Asistan bu dosyayı her görevden önce okumalı ve kurallara uymalıdır.

## Proje Hakkında

**Kalori ve Makro Besin Takibi:** Kullanıcının bazal metabolizma hızını (BMR) ve günlük enerji
ihtiyacını (TDEE) hesaplayan, yediği besinlerin kalori ve makro (karbonhidrat, protein, yağ)
değerlerini takip eden bir web uygulaması. Ayrıntılar: `docs/01_PRD.md`.

**Teknoloji:** Python 3.12, FastAPI, SQLite (SQLAlchemy), düz HTML/CSS/JS, pytest, Ruff,
Docker, GitHub Actions, Render.

## Klasör Düzeni

| Klasör / Dosya | İçerik |
|---|---|
| `src/main.py` | FastAPI uygulaması; router'lar buraya bağlanır |
| `src/api/` | Endpoint dosyaları (router'lar) |
| `src/services/` | İş mantığı (ör. `nutrition.py`: BMR, TDEE, makro hesapları) |
| `src/static/` | Arayüz: `index.html`, `style.css`, `app.js` |
| `src/config.py` | Ayarlar; `.env` dosyasından okunur |
| `data/` | Besin verisi (`foods.json`) |
| `tests/` | Tüm testler (`test_*.py`) |
| `docs/` | Proje dokümanları (`01_PRD.md` … `04_TEST_REPORT.md`) |

- Tüm kaynak kod `src/` altında, tüm testler `tests/` altında olmalıdır.
- İş mantığı (hesaplamalar) endpoint dosyalarına değil `src/services/` altına yazılır.
- Kod `src.` ile import edilir (ör. `from src.config import get_settings`).

## Kodlama Stili

- Ruff kurallarına uyulur, satır sınırı 100 karakterdir (`pyproject.toml`).
- Fonksiyon ve değişken adları İngilizce ve `snake_case`; kullanıcıya gösterilen mesajlar Türkçe.
- Fonksiyonlara tip ipucu (type hint) eklenir.
- Gereksiz yorum yazılmaz; yorum yalnızca "neden" sorusunu açıklamak için kullanılır.
- Yeni bağımlılık, sabit sürümüyle `requirements.txt` dosyasına eklenir.

## Testler

- **Her yeni endpoint için `tests/` altında en az bir başarılı ve bir hatalı istek testi yazılır.**
- Her yeni hesaplama fonksiyonu için birim testi yazılır; biyolojik formüller bilinen bir örnekle
  doğrulanır (ör. 25 yaş, 60 kg, 165 cm, kadın → BMR 1345,25 kcal).
- Endpoint testlerinde `tests/conftest.py` içindeki `client` fixture'ı kullanılır.
- Değişiklikten sonra şu iki komut çalıştırılır ve ikisi de geçmelidir:

```bash
ruff check .
pytest
```

## API Kuralları

- Tüm endpoint'ler `/api/` ile başlar (yalnızca `/health` ve `/` hariç).
- Hata kodları:
  - Geçersiz girdi → **400**
  - Bulunamayan kaynak → **404**
  - Beklenmeyen hata → **500**
- Hata mesajları Türkçe ve kullanıcının anlayacağı şekilde olur.
- Alan adları ekipçe belirlenen adlarla aynı olur (bkz. `docs/EKIP_REHBERI.md`, 6. bölüm).

## Gizli Bilgiler

- API anahtarı, şifre veya veritabanı adresi asla koda yazılmaz; `.env` üzerinden okunur.
- `.env` dosyası commit'lenmez. Yeni bir ayar eklenirse `.env.example` dosyasına örneği yazılır.

## Git Kuralları

- `main` dalına doğrudan push yapılmaz. Her görev kendi dalında yapılır
  (`feature/...`, `docs/...`, `ci/...`) ve Pull Request ile birleştirilir.
- Birleştirmek için CI'ın yeşil olması ve 1 onay gerekir.
- Commit mesajları kısa ve anlamlı olur: `feat:`, `fix:`, `docs:`, `test:`, `ci:`, `chore:`.
- Asistan yalnızca kullanıcının rolündeki görevi yapar; başka bir ekip üyesinin dosyasını
  değiştirmesi gerekiyorsa önce kullanıcıya sorar.

## YZ Kullanım Notları

- Asistanın ürettiği kod, özellikle biyolojik formüller ve sayısal katsayılar, kaynakla
  (`docs/01_PRD.md`) karşılaştırılarak kontrol edilir.
- Asistanın yaptığı önemli hatalar ve nasıl düzeltildikleri `docs/03_AI_WORKFLOW.md`
  dosyasına not edilir.
