# Ürün Gereksinim Dokümanı (PRD) — Kalori Takip

## Problem

Sağlıklı kilo yönetiminin temeli **enerji dengesidir**: vücudun gün içinde harcadığı enerji ile besinlerden aldığı enerji arasındaki fark. Ancak çoğu insan:

- Günlük ne kadar enerjiye ihtiyaç duyduğunu bilmez; ihtiyacın yaş, cinsiyet, kilo, boy ve hareket düzeyine göre değiştiğinin farkında değildir.
- Yediği yemeğin kaç kalori ve ne kadar protein, karbonhidrat ve yağ içerdiğini tahmin edemez. Özellikle mercimek çorbası, menemen, simit gibi **Türk mutfağına özgü** yemekler yabancı kaynaklı uygulamalarda ya hiç bulunmaz ya da yanlış değerlerle yer alır.
- Gün sonunda hedefinin ne kadar altında ya da üstünde kaldığını göremez, bu yüzden davranışını düzeltemez.

**Kalori Takip**, kullanıcının bazal metabolizma hızını ve günlük enerji ihtiyacını bilimsel bir formülle hesaplayan, yediği yerel besinleri gram bazında kaydeden ve günlük/haftalık enerji ile makro besin dengesini grafiklerle gösteren bir web uygulamasıdır.

### Biyolojik Temel

Uygulamadaki tüm hesaplamalar aşağıdaki biyolojik kavramlara dayanır.

#### 1. Bazal Metabolizma Hızı (BMR)

BMR, vücudun **tam dinlenme hâlinde** yalnızca yaşamsal işlevleri sürdürmek için harcadığı enerjidir: kalbin atması, solunum kaslarının çalışması, beyin ve sinir hücrelerinin iletimi, hücre zarındaki Na⁺/K⁺ pompalarının iyon dengesini koruması, vücut ısısının korunması ve sürekli devam eden protein sentezi. Bu süreçlerin hepsi hücre solunumuyla üretilen **ATP**'yi tüketir. Hareketsiz bir yetişkinde günlük enerji harcamasının yaklaşık **%60–70'i** BMR'dir.

BMR'yi etkileyen başlıca faktörler:

| Faktör | Etkisi |
|---|---|
| Kas kütlesi | Kas dokusu dinlenmede bile yağ dokusundan daha fazla enerji harcar; kas oranı yüksek kişide BMR yüksektir. |
| Cinsiyet | Erkeklerde ortalama kas oranı daha yüksek olduğundan BMR genelde daha yüksektir. |
| Yaş | Yaşla birlikte kas kütlesi azalır, BMR düşer. |
| Vücut büyüklüğü | Kilo ve boy arttıkça metabolik olarak aktif doku miktarı artar. |
| Hormonlar | Tiroid hormonları (T3/T4) metabolizma hızını doğrudan düzenler. |

Uygulama BMR'yi, günümüzde en doğru tahmin veren formüllerden biri kabul edilen **Mifflin-St Jeor denklemi** ile hesaplar (W: kilo [kg], H: boy [cm], A: yaş [yıl]):

```
Erkek: BMR = 10·W + 6,25·H − 5·A + 5
Kadın: BMR = 10·W + 6,25·H − 5·A − 161
```

#### 2. Toplam Günlük Enerji Harcaması (TDEE)

BMR'ye ek olarak vücut, **fiziksel aktivite** ve besinlerin sindirimi (**besinlerin termik etkisi**, alınan enerjinin yaklaşık %10'u) için de enerji harcar. Bu toplam, BMR'nin bir aktivite katsayısıyla çarpılmasıyla tahmin edilir:

| Aktivite düzeyi | Açıklama | Katsayı |
|---|---|---|
| Hareketsiz | Masa başı iş, egzersiz yok | 1,2 |
| Az hareketli | Haftada 1–3 gün hafif egzersiz | 1,375 |
| Orta hareketli | Haftada 3–5 gün orta egzersiz | 1,55 |
| Çok hareketli | Haftada 6–7 gün yoğun egzersiz | 1,725 |
| Aşırı hareketli | Günde iki antrenman veya bedensel iş | 1,9 |

```
TDEE = BMR × aktivite katsayısı
```

#### 3. Makro Besinlerin Enerji Değerleri

Besinlerdeki enerji, hücrede oksitlenerek ATP üretiminde kullanılan üç makro besinden gelir. Hesaplamalarda **Atwater faktörleri** kullanılır:

| Makro besin | Enerji | Vücuttaki temel görevi |
|---|---|---|
| Karbonhidrat | **4 kcal/g** | Hızlı enerji kaynağı; glikoza parçalanır, beyin ve kasların ana yakıtıdır. Fazlası glikojen olarak karaciğer ve kasta depolanır. |
| Protein | **4 kcal/g** | Amino asitlere parçalanır; kas, enzim, hormon ve antikor yapımında kullanılır. Enerji kaynağı olarak ancak ikincil kullanılır. |
| Yağ | **9 kcal/g** | En yoğun enerji deposudur; yağ asitleri ve gliserole parçalanır. Hücre zarı yapısı ve A, D, E, K vitaminlerinin emilimi için gereklidir. |

Bir besinin enerjisi makrolarından yaklaşık olarak hesaplanabilir:

```
kcal ≈ 4·karbonhidrat(g) + 4·protein(g) + 9·yağ(g)
```

Uygulama bu ilişkiyi besin verisinin tutarlılığını denetlemek için de kullanır (hesaplanan ve kayıtlı kalori arasındaki fark %15'i aşmamalıdır).

#### 4. Enerji Dengesi ve Kilo Hedefi

- **Alınan enerji = harcanan enerji** → kilo korunur.
- **Alınan < harcanan (enerji açığı)** → vücut depolanmış glikojen ve yağı kullanır, kilo verilir.
- **Alınan > harcanan (enerji fazlası)** → fazla enerji yağ dokusunda trigliserit olarak depolanır, kilo alınır.

1 kg vücut yağı yaklaşık **7700 kcal** enerji depolar. Bu nedenle uygulama hedefe göre günlük kaloriyi şu şekilde ayarlar:

| Hedef | Günlük kalori | Beklenen değişim |
|---|---|---|
| Kilo vermek | TDEE − 500 kcal | Haftada yaklaşık 0,45 kg kayıp (7 × 500 = 3500 kcal) |
| Kiloyu korumak | TDEE | Değişim yok |
| Kilo almak | TDEE + 300 kcal | Yavaş ve kontrollü artış |

#### 5. Günlük Makro Hedefleri

Hedef kalori, makro besinlere aşağıdaki oranlarla dağıtılır. Bu oranlar sağlıklı yetişkinler için önerilen aralıkların (karbonhidrat %45–65, yağ %20–35, protein %10–35) içindedir:

| Makro | Kalorideki payı | Gram hesabı |
|---|---|---|
| Karbonhidrat | %50 | (hedef kcal × 0,50) / 4 |
| Protein | %25 | (hedef kcal × 0,25) / 4 |
| Yağ | %25 | (hedef kcal × 0,25) / 9 |

#### Örnek Hesaplama

25 yaşında, 60 kg, 165 cm, orta hareketli ve kilosunu korumak isteyen bir kadın:

```
BMR  = 10·60 + 6,25·165 − 5·25 − 161 = 600 + 1031,25 − 125 − 161 = 1345,25 kcal
TDEE = 1345,25 × 1,55 ≈ 2085 kcal  (hedef: koruma → 2085 kcal)

Karbonhidrat = 2085 × 0,50 / 4 ≈ 261 g
Protein      = 2085 × 0,25 / 4 ≈ 130 g
Yağ          = 2085 × 0,25 / 9 ≈ 58 g
```

> ⚠️ Uygulama genel bilgilendirme amaçlıdır; tıbbi tavsiye veya diyetisyen yerine geçmez.

## Hedef Kitle

- **Kilosunu yönetmek isteyen üniversite öğrencileri ve genç yetişkinler**: Kilo vermek, korumak veya almak isteyen, yemeklerinin enerji değerini öğrenmek isteyen kişiler.
- **Spor yapanlar**: Özellikle protein alımını ve günlük enerji dengesini takip etmek isteyenler.
- **Beslenme ve biyoloji öğrenenler**: BMR, TDEE ve makro besin kavramlarını kendi verileri üzerinde somut olarak görmek isteyenler.

Ortak özellikleri: Türk mutfağından yemekler tüketirler, karmaşık uygulamalar yerine hızlı kayıt ve sade bir özet ekranı isterler.

## Kullanıcı Hikayeleri

1. **Profil oluşturma** — Bir kullanıcı olarak yaşımı, cinsiyetimi, kilomu, boyumu, aktivite düzeyimi ve hedefimi girmek istiyorum; böylece bana özel günlük kalori ihtiyacımı öğrenirim.
   - *Kabul kriteri:* Geçerli bilgilerle profil oluşturulur ve BMR, TDEE, hedef kalori ve makro gramları gösterilir.
   - *Kabul kriteri:* Negatif veya gerçek dışı değerler (örn. kilo −5) ya da bilinmeyen aktivite düzeyi girilirse **400** ve anlaşılır bir Türkçe hata mesajı döner.

2. **Profil güncelleme** — Bir kullanıcı olarak kilom veya hedefim değiştiğinde profilimi güncellemek istiyorum; böylece hedeflerim yeniden hesaplanır.
   - *Kabul kriteri:* Var olmayan bir kullanıcı istendiğinde **404** döner.

3. **Besin arama** — Bir kullanıcı olarak "mercimek" yazarak besin aramak istiyorum; böylece yediğim yemeği listeden hızlıca bulurum.
   - *Kabul kriteri:* Arama büyük/küçük harfe ve Türkçe karakterlere duyarsızdır ("MERCİMEK", "mercimek" aynı sonucu verir).
   - *Kabul kriteri:* Her sonuçta 100 g başına kalori, protein, karbonhidrat ve yağ gösterilir.

4. **Öğün ekleme** — Bir kullanıcı olarak yediğim besini gramıyla ve öğün tipiyle (kahvaltı, öğle, akşam, ara öğün) kaydetmek istiyorum; böylece gün içinde ne yediğimi takip ederim.
   - *Kabul kriteri:* Olmayan bir besin seçilirse **404**; gram 0 veya altı ya da 2000'den fazla ise **400** döner.

5. **Öğün silme** — Bir kullanıcı olarak yanlış girdiğim öğünü silmek istiyorum; böylece günlük toplamım doğru kalır.

6. **Günlük özet** — Bir kullanıcı olarak bugün aldığım toplam kaloriyi, protein/karbonhidrat/yağ miktarlarını ve hedefime göre kalan kaloriyi görmek istiyorum; böylece akşam yemeğimi buna göre planlarım.
   - *Kabul kriteri:* Makro dağılımı pasta grafiğiyle, "hedef / alınan / kalan" kalori çubukla gösterilir.

7. **Haftalık özet** — Bir kullanıcı olarak son 7 günün kalori grafiğini hedef çizgisiyle birlikte görmek istiyorum; böylece hangi günler hedefimi aştığımı fark ederim.

## MVP Kapsamı

3 haftada canlıya alınacak özellikler:

| # | Özellik | Uç nokta / ekran |
|---|---|---|
| 1 | Sağlık kontrolü | `GET /health` |
| 2 | Enerji hesapları (BMR, TDEE, hedef kalori, makrolar) | `src/services/nutrition.py` |
| 3 | Profil oluşturma, görüntüleme, güncelleme | `POST /api/users`, `GET` / `PUT /api/users/{id}`, `GET /api/users/{id}/energy-plan` |
| 4 | 150–200 yaygın Türk besini (100 g başına değerler, kaynak: TÜRKOMP) | `data/foods.json` + seed script |
| 5 | Besin arama ve detay | `GET /api/foods?q=`, `GET /api/foods/{id}` |
| 6 | Öğün ekleme, listeleme, silme (öğün tipleriyle) | `POST /api/meals`, `GET /api/meals`, `DELETE /api/meals/{id}` |
| 7 | Günlük özet (toplamlar ve kalan kalori, öğün bazında döküm) | `GET /api/summary/daily` |
| 8 | Haftalık özet | `GET /api/summary/weekly` |
| 9 | Web arayüzü: Profil / Bugün / Haftalık sekmeleri, Chart.js grafikleri, anlaşılır hata mesajları | `src/static/` |
| 10 | Tutarlı hata yönetimi: geçersiz girdi **400**, bulunamayan kaynak **404**, beklenmeyen hata **500** + loglama | Tüm API |
| 11 | Docker ile tek komutla çalıştırma, CI (ruff + pytest), Render üzerinde canlı yayın | `Dockerfile`, `.github/workflows/ci.yml` |

## Kapsam Dışı

Bu sürümde bilinçli olarak **yapılmayacak** özellikler:

- Kullanıcı girişi, şifre ve oturum yönetimi (kullanıcılar `id` ile tanımlanır)
- Mobil uygulama (web arayüzü mobil tarayıcıda çalışacak şekilde duyarlı yapılır)
- Barkod okuma veya yemek fotoğrafından besin tanıma
- Kullanıcının kendi besinini veya tarifini ekleyebilmesi
- Mikro besin takibi (vitamin, mineral, lif), su ve alkol takibi
- Akıllı saat / adım sayar entegrasyonu ile otomatik aktivite hesabı
- Kişiye özel diyet listesi, öneri sistemi veya diyetisyen paneli
- Bildirim ve hatırlatmalar (e-posta, SMS, push)
- Çok dilli arayüz (yalnızca Türkçe)
