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
| Claude Code (Anthropic, Claude modeli) | Nisanur (K1) | PRD ve AGENTS.md taslakları, GitHub iş panosu ve issue'ların hazırlanması, Pull Request incelemelerinde içerik kontrolü, git/GitHub adımlarının açıklanması, haftalık özet endpoint'i ve testleri, README |
| Claude Code ve Claude (sohbet) | Beyza (K2) | Enerji hesaplamaları, hata yönetimi, veritabanı modelleri, profil API'si, günlük özet API'si, testler, mimari doküman |
| ChatGPT (OpenAI) | Yağız (K3) | TürKomp verilerinin hazırlanması, besin arama ve öğün API'leri, veri doğrulama testleri |
| Claude | Semanur (K4) | Arayüz ve grafikler |
| Claude Code | Yasin (K5) | Entegrasyon testleri, test raporu, Pull Request incelemeleri, birleştirme çakışmalarının çözümü, arayüz düzeltmeleri |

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

### 3. Haftalık özet endpoint'i — Nisanur (K1)

- **İstek (özet):** "`GET /api/summary/weekly?user_id=` endpoint'ini yaz: son 7 günün günlük
  kalori toplamlarını döndürsün. Önce mevcut modellere (`src/models.py`) ve Beyza'nın profil
  API'sindeki (#59) yapıya bak, aynı hata kodlarını ve Türkçe mesajları kullan. Başarılı ve
  hatalı istekler için test yaz, `ruff` ve `pytest` geçsin."
- **Sonuç:** Öğün girilmeyen günleri 0 kcal olarak dolduran, grafikteki hedef çizgisi için
  `target_kcal` değerini de veren endpoint ve 10 test (#64).
- **Neden işe yaradı:** YZ'den yazmadan önce mevcut kodu okumasını istedik. Böylece ekibin
  kullandığı kalıpları (404 mesajı, kimlik sınırı, test veritabanı) kendisi uydurmadı, koddan
  aldı. Testlerin geçmesini istemek, aşağıdaki 3. hatanın yakalanmasını sağladı.

### 4. Kuralları baştan yazılmış prompt: enerji hesaplamaları — Beyza (K2)

- **İstek (özet):** "Ben K2'yim. Ekip rehberini (`EKIP_REHBERI.md`) oku ve kurallarına uy. main'e
  asla commit/push yapma, sudo gerektiren komut çalıştırma. `nutrition.py` ve `test_nutrition.py`
  dosyalarını yaz. Hata mesajları düzgün Türkçe olsun. `build_energy_plan` rehberdeki alan
  adlarıyla düz sözlük döndürsün (`bmr`, `tdee`, `target_kcal`, `protein_g`, `carbs_g`, `fat_g`).
  PRD örneğini test olarak ekle (kadın, 25 yaş, 60 kg, 165 cm → BMR 1345,25, TDEE ≈ 2085).
  `pytest` ve `ruff` geçsin, 2 küçük commit at, push yapma."
- **Sonuç:** BMR, TDEE, hedef kalori ve makro hesapları ile 23 test yazıldı; toplam 29 testin
  hepsi ve `ruff` geçti, commit'ler istenen mesajlarla atıldı (#49).
- **Neden işe yaradı:** Yasakları (main, sudo), alan adlarını ve beklenen sayısal sonucu açıkça
  yazdım. İlk denemede hata mesajları Türkçe karakter olmadan yazılmıştı ("Gecersiz",
  "olmalidir"); bunu kodu okurken fark edip bu prompt'a kural olarak ekledim.

### 5. Canlıdaki hatanın nedenini buldurma — Yasin (K5)

- **İstek (özet):** "Canlıda Bugün ve Haftalık sekmeleri hata veriyor, `GET /api/meals` 404 dönüyor.
  Önce asıl nedeni bul: router kayıtlarını, birleşmemiş dalları ve açık PR'ları kontrol et.
  Arayüzün çağırdığı bütün API yollarını backend ile karşılaştır. Eksikleri ayrı bir dalda düzelt,
  test ekle, uygulamayı yerelde dene. Bana sormadan `main`'e push veya merge yapma."
- **Sonuç:** Besin ve öğün API'lerinin `main`'e hiç girmediği bulundu. Eksik 4 yol eklendi, arayüzün
  kullandığı 8 yolu denetleyen bir test yazıldı; toplam 254 test geçti (#72).
- **Neden işe yaradı:** Çalışan ve çalışmayan istekler, yayındaki commit ve sınırlar açıkça
  yazılmıştı. Olası nedenler "doğrulanmadı" diye belirtildiği için YZ tahmine göre kod yazmadı,
  önce nedeni kontrol etti.

### 6. Grafikler için arayüz — Semanur (K4)

- **İstek (özet):** Claude'dan grafikler için arayüz istedim.
- **Sonuç:** Günlük makro pasta grafiği, hedef / alınan / kalan kalori çubuğu ve hedef çizgili
  7 günlük kalori grafiği (#63).
- **Neden işe yaradı:** İstek tek bir işe, grafiklere odaklıydı.

### 7. Türkçe karakterlerle besin arama — Yağız (K3)

- **İstek (özet):** Besin aramasında büyük ve küçük harf farkını ve Türkçe karakterleri
  göz ardı et. Olmayan bir besinin ayrıntısı istendiğinde 404 döndür. İki endpoint'i de test et.
- **Sonuç:** #61'de `corbasi` ve `ÇORBASI` aramalarının ikisi de testteki “Mercimek çorbası”
  kaydını buldu. Besin adı sonuçta Türkçe karakterleriyle kaldı.
- **Neden işe yaradı:** Aynı besini farklı yazımlarla arayınca sonuçları doğrudan
  karşılaştırabildim. Özellikle “ı” ve “i” farkını bu örnekle kontrol ettim.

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

### 3. Yanlış elle hesap: testte hedef kaloriyi yanlış yazması — Nisanur (K1)

- **Ne oldu:** Haftalık özet testini yazarken YZ, örnek kullanıcının (25 yaş, kadın, 60 kg,
  165 cm, orta hareketli) günlük hedefini "kafadan" 2071,2 kcal olarak teste yazdı. Doğru değer
  `1345,25 × 1,55 = 2085,1` kcal; aynı örnek PRD'de de var.
- **Neden sorun:** Kod doğruydu ama test yanlış bir sayı bekliyordu. Test "düzeltilsin" diye
  kod bu yanlış sayıya uydurulsaydı hesaplama bozulacaktı.
- **Müdahale:** `pytest` testi kırmızı verdi (`2085.1 == 2071.2`). Sayıyı PRD'deki formülle
  elle hesaplayınca hatanın testte olduğu görüldü; kodu değil testi düzelttik ve testin içine
  hesabın kendisini yorum olarak yazdık.
- **Ders:** YZ'nin yazdığı beklenen değerler de kontrol edilmeli. Bir test kırıldığında önce
  "kod mu yanlış, beklenen değer mi?" diye bakıyoruz.

### 4. Dosyaya görünmeyen karakter eklemesi: README'deki Windows yolu — Nisanur (K1)

- **Ne oldu:** README'ye kurulum adımlarını eklerken YZ metni bir Python betiğiyle dosyaya yazdı.
  Betikteki `.venv\Scripts\activate` yolunda `\a` bir kaçış dizisi olarak okundu ve dosyaya
  görünmeyen bir "zil" (BEL) karakteri girdi; satır `.venv\Scriptsctivate` gibi görünüyordu.
- **Neden sorun:** Fark edilmeseydi Windows kullanan biri bu komutu kopyaladığında sanal ortamı
  açamayacaktı.
- **Müdahale:** Commit'ten önce değişen satırları `grep` ile kontrol ederken bozuk satır görüldü.
  Görünmeyen karakter temizlendi ve satır karakter karakter (`od -c`) doğrulandıktan sonra commit
  atıldı (#65).
- **Ders:** YZ'nin dosyaya yazdığı her şeyi commit'ten önce `git diff` ile okuyoruz; özellikle
  ters bölü (`\`) içeren yollar ve komutlar.

### 5. Geçersiz sayıları kabul eden hesaplama: NaN ve sonsuz — Beyza (K2)

- **Ne oldu:** Claude'un yazdığı `nutrition.py` (#49), NaN ve sonsuz değerleri geçerli girdi
  sayıyordu. Kullandığı `value <= 0` kontrolü NaN'ı yakalamıyordu.
- **Neden sorun:** Kilo NaN girildiğinde hata verilmiyor, enerji planının tüm değerleri `nan`
  çıkıyordu. İlk yazılan testlerin hepsi geçtiği için hata görünmüyordu.
- **Müdahale:** Hata, uç durum testleri yazılırken ortaya çıktı (#56). O görevde `nutrition.py`'nin
  değiştirilmemesini istediğim için Claude kodu düzeltmeden durumu bana raporladı. Ayrı bir dalda
  `math.isfinite` kontrolü ve 9 test eklendi (#57).
- **Ders:** YZ'nin yazdığı kod testleri geçse bile, uç durumlar test edilmeden güvenilir değil.

### 6. Ödev şablonuna uymayan başlıklar: mimari doküman — Beyza (K2)

- **Ne oldu:** Claude mimari dokümanı yazarken bölüm başlıklarını kendi kararıyla numaralandırdı
  ("1. Sistem Genel Bakış", "6. Mimari Kararlar").
- **Neden sorun:** Ödev, otomatik değerlendirme için başlıkları birebir istiyordu: "Sistem
  Mimarisi", "Veritabanı Şeması (ERD)", "API Özeti", "Mimari Kararlar (ADR)". Fark edilmeseydi
  bu bölümler değerlendirmede bulunamayabilirdi.
- **Müdahale:** Dokümanı ödev dosyasıyla karşılaştırınca fark ettim; başlıkları ve bölüm sırasını
  şablona göre düzelttirdim (#53).
- **Ders:** Birebir uyulması gereken bir şablon varsa çıktıyı ödev dosyasıyla karşılaştırmak
  gerekiyor.

### 7. Yanlış birleştirme sırası: API'den önce arayüz — Yasin (K5)

- **Ne oldu:** Claude önce arayüzün (#63) öğün API'sinden (#61) sonra birleşmesi gerektiğini yazdı.
  Birkaç adım sonra kendi sırasına uymadı ve #61 hazır değilken #63'ü birleştirmeyi önerdi; biz de
  onayladık.
- **Neden sorun:** `main`'deki arayüz var olmayan API'leri çağırdı. Canlıda Bugün ve Haftalık
  sekmeleri hata verdi. CI yeşildi, çünkü arayüz ile API'nin uyumunu denetleyen bir test yoktu.
- **Müdahale:** Deploy'dan sonra canlı siteyi deneyince hatayı fark ettim ve başarısız istekleri
  raporladım. API'ler eklendi, arayüzün kullandığı yolların kayıtlı olduğunu doğrulayan
  `tests/test_frontend_routes.py` yazıldı (#72).
- **Ders:** CI'ın yeşil olması parçaların birlikte çalıştığını göstermez. YZ birleştirme önerdiğinde
  PR'ların birbirine bağımlılığını kendimiz de kontrol ediyor, deploy'dan sonra canlıyı deniyoruz.

### 8. Sekme kapanınca kaybolan profil — Semanur (K4)

- **Ne oldu:** Claude'un yazdığı arayüz kodu kullanıcı kimliğini `sessionStorage`'da tuttu.
- **Neden sorun:** Sekme kapanınca profil kayboluyor, eski öğünlere ulaşılamıyordu.
- **Müdahale:** Yasin, #63'ü incelerken tarayıcıda fark etti. Ben müsait olmadığım için düzeltmeyi
  o ekledi (`localStorage`).
- **Ders:** Arayüzü yalnızca açıkken değil, sekmeyi kapatıp yeniden açarak da deniyoruz.

### 9. Enerji kontrolünde lifin atlanması — Yağız (K3)

- **Ne oldu:** YZ ilk kontrolde yalnızca protein, karbonhidrat ve yağdan gelen enerjiyi
  topladı. Kuru yeşil mercimek için 100 g başına 246,76 kcal buldu. TürKomp'taki değer 299 kcal idi.
- **Neden sorun:** Aradaki %17,5 fark, #35'teki %15 sınırını aşıyordu. Bu yüzden doğru bir
  kaydı hatalı sanabilirdik.
- **Müdahale:** TürKomp'taki toplam diyet lifi değerini de hesaba kattım. 25,99 g lifin
  katkısını ekleyince sonuç `246,76 + 25,99 × 2 = 298,74` kcal oldu. #62'deki
  `test_energy_matches_macros` testi, lif verisi bulunan kayıtlarda bu katkıyı da hesaba katıyor.
- **Ders:** Bir kayıt tolerans sınırını aştığında önce kaynakta hangi besin öğelerinin ayrı
  raporlandığını kontrol ediyorum.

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
