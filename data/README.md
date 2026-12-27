# Besin değerleri

Kaynak: [TürKomp, Ulusal Gıda Kompozisyon Veri Tabanı, versiyon 1.0](https://turkomp.tarimorman.gov.tr/).

`foods.json` dosyasındaki değerler yenilebilir 100 g başına ortalama enerji (kcal),
protein, karbonhidrat ve yağ (g) miktarlarıdır. `source` ilgili TürKomp kaydına gider.
Çiğ, kuru ve pişmiş ürünlerin adlarındaki nitelemeler ölçülen durumu belirtir.

`recipe_g` içeren kayıtlar örnek tariflerden hesaplanmış tahminlerdir. Her bileşenin
gramı ile aynı dosyadaki TürKomp değerinin çarpımları toplanıp hazırlanan yemeğin
gramına (`yield_g`) bölünmüş, sonuç iki ondalığa yuvarlanmıştır. Su kaybı son ağırlığa
yansıtılmıştır. Yağ veya diğer besin öğelerinin pişirme sırasında kaybolmadığı varsayılmıştır.

Uygulama açılışta eksik besinleri ada göre ekler. Mevcut kayıtların kimlikleri korunur.
Çevrimiçi gösterimde [kaynak bağlantısını](https://turkomp.tarimorman.gov.tr/) görünür
ve tıklanabilir biçimde sunun. [TürKomp veri kullanım koşulları](https://turkomp.tarimorman.gov.tr/useofdata)
ticari olmayan paylaşımı ve ticari kullanım şartlarını açıklar.
