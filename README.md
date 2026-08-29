# Video Oyunu Satışları - İş Zekâsı ve Karar Verme

Streamlit ile hazırlanmış, **karar odaklı** bir iş zekâsı (BI) dashboard örneği. [vgsales](https://www.kaggle.com/datasets/gregorut/videogamesales) veri setini kullanarak; kısıtlı bir yayıncılık/pazarlama bütçesi altında hangi oyun kategorisine (tür, platform veya yayıncı) yatırım önceliği verilmesi gerektiği sorusuna KPI seçimi, ağırlıklandırma, normalizasyon ve toplam skor hesaplama mantığıyla cevap arar.

## Ekran Görüntüleri

**Genel görünüm, KPI ağırlıkları ve bölgesel satış kırılımı**
![Dashboard genel görünüm](screenshots/dashboard-1.png)

**Normalizasyon/skor tablosu ve formül açıklaması**
![Skor tablosu](screenshots/dashboard-2.png)

**Skor kırılımı ve karar önerisi**
![Karar önerisi](screenshots/dashboard-3.png)

## Karar Problemi

> Kısıtlı yayıncılık/pazarlama bütçesi altında hangi oyun kategorisine (tür, platform veya yayıncı) yatırım önceliği verilmelidir?

Dashboard bu soruyu, kullanıcının belirlediği KPI ağırlıklarına göre her birimi (tür/platform/yayıncı) puanlayarak ve sıralayarak yanıtlar.

### Ele Alınan Karar Soruları

1. **Hangi oyun türleri daha çok satıyor?**
   - En çok satan tür hangisi? (Action, Sports, Shooter vb.)
   - Türlerin yıllara göre popülerliği değişiyor mu?
   - **Karar:** Yeni geliştirilecek oyunların türü belirlenir; yüksek satış yapan kategorilere yatırım yapılır.
2. **Hangi bölgede hangi oyun türü daha popüler?**
   - Kuzey Amerika (NA) en çok hangi türü seviyor? Japonya (JP) hangi türü tercih ediyor?
   - **Karar:** Bölgesel pazarlama stratejisi buna göre şekillendirilir (ör. Japonya için RPG, Amerika için Shooter/Sports).

## Özellikler

- **Analiz boyutu seçimi:** Tür (Genre), Platform veya Yayıncı (Publisher) bazında karşılaştırma.
- **Yıl aralığı filtresi:** 1980-2020 arası istenen dönem seçilebilir.
- **KPI ağırlıklandırma:** Toplam global satış, oyun başına ortalama satış, pazar doygunluğu (oyun sayısı) ve satış değişkenliği (risk) ağırlıkları kaydırıcılarla ayarlanabilir; otomatik normalize edilebilir.
- **Min-Max normalizasyon ve ağırlıklı skor:** Her birim için normalize edilmiş metrikler ve toplam skor hesaplanır, sonuçlar sıralanır.
- **Bölgesel satış dağılımı:** Kuzey Amerika, Avrupa, Japonya ve diğer bölgeler için yığılmış bar grafiği.
- **Otomatik karar önerisi ve yönetici yorumu:** En güçlü ve en zayıf alternatif otomatik olarak vurgulanır.

## Kullanılan Göstergeler (KPI)

| Gösterge | Açıklama |
|---|---|
| `NA_Sales` | Kuzey Amerika (ABD, Kanada) satışları (milyon adet) |
| `EU_Sales` | Avrupa satışları (milyon adet) |
| `JP_Sales` | Japonya satışları (milyon adet) |
| `Other_Sales` | Diğer bölgeler (Avustralya, Güney Amerika, Asya'nın geri kalanı, Afrika vb.) satışları |
| `Global_Sales` | Tüm bölgelerin toplamı (NA + EU + JP + Other) |

`Global_Sales` üzerinden türetilen karar metrikleri: toplam satış, ortalama satış, oyun sayısı (pazar doygunluğu) ve satış değişkenliği (standart sapma / risk).

## Veri Seti

`vgsales.csv` dosyası, video oyunlarının dünya genelindeki satış performanslarını içerir: oyun adı, platform, çıkış yılı, tür, yayıncı firma ve bölgesel satış rakamları (NA, EU, JP, Other) ile global satış toplamı. Bu veri, en çok satan oyun/tür/platformların belirlenmesi, bölgesel oyuncu tercihlerinin karşılaştırılması ve yıllara göre sektör trendlerinin incelenmesi için kullanılır.

## Kurulum ve Çalıştırma

```bash
pip install streamlit pandas numpy plotly
streamlit run IsZekasiveKararVermeDashboard.py
```

## Kullanılan Teknolojiler

- [Streamlit](https://streamlit.io/) - Dashboard arayüzü
- [Pandas](https://pandas.pydata.org/) / [NumPy](https://numpy.org/) - Veri işleme
- [Plotly Express](https://plotly.com/python/plotly-express/) - İnteraktif grafikler

## Proje Dosyaları

- `IsZekasiveKararVermeDashboard.py` - Streamlit dashboard uygulaması
- `vgsales.csv` - Video oyunu satış veri seti
- `IsZekasiveKararVerme.docx` - Veri seti ve karar analizi dokümantasyonu
- `Video Oyunu Satışları - Karar Destek Dashboard.pdf` - Dashboard ekran görüntüleri (rapor)
