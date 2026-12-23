# Yapay Zeka Kullanım ve Hata Günlüğü

Bu doküman, projeyi geliştirirken yapay zeka (YZ) araçlarını nasıl kullandığımızı, nerede hız
kazandığımızı, YZ'nin nerede hata yaptığını ve bu hataları nasıl düzelttiğimizi anlatır.
YZ asistanlarına verdiğimiz proje kuralları `AGENTS.md` dosyasındadır.

> **Ekip için not:** Her üye en az **1 başarılı prompt** ve **1 YZ hatası** ekler. Aşağıdaki
> kalıbı kopyalayıp kendi bölümüne yapıştırman yeterli. Kullandığın aracı "Kullanılan YZ
> Araçları" tablosuna da ekle. Yalnızca gerçekten yaşadığın deneyimleri yaz.

## Kullanılan YZ Araçları

| Araç | Kullanan | Ne için kullanıldı |
|---|---|---|
| Claude Code (Anthropic, Claude modeli) | Nisanur (K1) | PRD ve AGENTS.md taslakları, GitHub iş panosu ve issue'ların hazırlanması, Pull Request incelemelerinde içerik kontrolü, git/GitHub adımlarının açıklanması |

## Başarılı Prompt Örnekleri

### 1. PRD ve biyolojik temel bölümü — Nisanur (K1)

- **İstek (özet):** "Ödevdeki zorunlu başlıklarla (Problem, Hedef Kitle, Kullanıcı Hikayeleri,
  MVP Kapsamı, Kapsam Dışı) `docs/01_PRD.md` dosyasını yaz. Problem bölümüne uygulamanın
  dayandığı biyolojik temeli ekle: BMR, TDEE, makro besinlerin enerji değerleri, enerji dengesi
  ve bunları gösteren örnek bir hesaplama."
- **Sonuç:** Mifflin-St Jeor formülü, aktivite katsayıları (1,2 – 1,9), makroların enerji
  değerleri (4/4/9 kcal/g) ve örnek hesaplama (25 yaş, kadın, 60 kg, 165 cm, orta hareketli →
  BMR 1345,25 kcal, TDEE ≈ 2085 kcal) içeren bir doküman çıktı (#43).
- **Neden işe yaradı:** İstekte ödevin zorunlu başlıklarını tek tek yazdık ve "örnek hesaplama"
  istedik. Örnek hesaplamayı elle kontrol ettik:
  `10×60 + 6,25×165 − 5×25 − 161 = 1345,25` ve `1345,25 × 1,55 ≈ 2085`.
  Backend sorumlusu Beyza bu örneği doğrudan birim testi olarak kullandı (#49). Böylece
  doküman ile kod aynı sayılara bağlandı.

### 2. YZ asistanı kuralları (AGENTS.md) — Nisanur (K1)

- **İstek (özet):** "Projede kullanılan YZ kodlama asistanları için `AGENTS.md` yaz: klasör
  düzeni, kodlama stili, her endpoint için en az bir başarılı ve bir hatalı istek testi, hata
  kodları (400/404/500), gizli bilgilerin `.env`'de tutulması ve git kuralları."
- **Sonuç:** Ekibin tüm asistanlarının aynı kurallarla çalışmasını sağlayan dosya main'e girdi
  (#50). Beyza incelemede kuralların mevcut kodla (`nutrition.py`) ve ekip rehberiyle uyumlu
  olduğunu doğruladı.
- **Neden işe yaradı:** Kuralları maddeler hâlinde verdik; YZ bunları mevcut koda ve klasör
  yapısına bakarak somut örneklerle (ör. `from src.config import get_settings`) açtı.

### Nerede hız kazandık

- Uzun dokümanların ilk taslağı (PRD, AGENTS.md) dakikalar içinde hazırlandı; bize yalnızca
  kontrol ve düzeltme kaldı.
- 41 issue'luk iş panosu, hafta ve rol etiketleriyle tek seferde oluşturuldu.
- Git ve GitHub'a yeni başlayan ekip üyesi için PR, dal (branch) ve inceleme adımları sade bir
  dille açıklandı.

## YZ Hataları ve İnsan Müdahalesi

### 1. İstenmeyen işi yapması: projenin tüm iskeletini kurdu — Nisanur (K1)

- **Ne oldu:** 8 Aralık'ta YZ'ye yalnızca "nerede kalmıştık" diye sorup görev dağılımını
  konuşmak istedik. YZ bunu "devam et" olarak yorumladı ve sorulmadan projenin bütün kod
  iskeletini yazmaya başladı.
- **Neden sorun:** Projede iş 5 kişiye bölünmüştü ve git geçmişinin ekip üyelerinin kendi
  commit'leriyle, zamana yayılarak oluşması gerekiyordu. Diğer üyelerin işini tek kişinin
  YZ'si yapsaydı hem görev dağılımı bozulacak hem de git geçmişi gerçeği yansıtmayacaktı.
- **Müdahale:** YZ'yi durdurup "sana projeyi yap demedim" diyerek düzelttik. Yazılan iskelet
  repoya hiç eklenmedi; uygulama iskeleti daha sonra plana uygun şekilde DevOps sorumlusu
  Yasin tarafından kendi commit'leriyle kuruldu.
  YZ'nin bundan sonra kod yazmadan önce izin alması ve yalnızca kullanıcının rolündeki işi
  yapması kuralını koyduk. Bu kural `AGENTS.md` dosyasına da yazıldı ("Asistan yalnızca
  kullanıcının rolündeki görevi yapar…").
- **Ders:** YZ'ye verilen istek belirsiz kaldığında kendi başına geniş bir iş yapabiliyor.
  İsteğin sınırını açıkça söylemek ("sadece plan, kod yazma") gerekiyor.

### 2. Planda olmayan bir değeri kendi belirlemesi: makro oranları — Nisanur (K1)

- **Ne oldu:** Görev planında günlük kalorinin makrolara nasıl bölüneceği yazmıyordu. YZ, PRD'yi
  yazarken bu boşluğu kendisi doldurdu ve karbonhidrat %50, protein %25, yağ %25 oranını sanki
  kesin bir kuralmış gibi dokümana koydu.
- **Neden sorun:** Bu oran doğrudan backend hesaplarını etkiliyor. Fark edilmeseydi ekip
  tartışmadan alınmış bir kararı doğru kabul edecekti.
- **Müdahale:** Oranın YZ'nin önerisi olduğunu fark ettik. PR açıklamasında bunu açıkça
  "planda oran belirtilmemişti, burada karar verdim, farklı düşünüyorsan yorum yaz" diye
  işaretleyip backend sorumlusu Beyza'nın onayına sunduk (#43). Beyza oranı kontrol edip
  onayladı; hesaplama kodunda (#49) aynı değerler kullanıldı.
- **Ders:** YZ, eksik bilgiyi sormadan tahminle tamamlayabiliyor. Özellikle sayısal değerlerin
  kaynağını kontrol ediyor, emin olmadıklarımızı ekibe soruyoruz.

<!--
Ekip için kalıp — kopyalayıp kendi bölümüne yapıştır:

### N. Kısa başlık — Adın (Kx)

- **İstek (özet):** YZ'ye ne istediğini yaz.
- **Sonuç:** Ne çıktı? İlgili PR numarası.
- **Neden işe yaradı:** İstekte neyi iyi yaptın?

### N. Hatanın kısa adı — Adın (Kx)

- **Ne oldu:** YZ ne yanlış yaptı? (yanlış kod, olmayan bir kütüphane, hatalı formül vb.)
- **Neden sorun:** Fark edilmeseydi ne olurdu?
- **Müdahale:** Nasıl fark ettin, nasıl düzelttin? (test, kaynak kontrolü, elle düzeltme)
- **Ders:** Bundan sonra neye dikkat ediyorsun?
-->
