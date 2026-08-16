# BERZAH SERVİSİ v2.0 — Mercü'l-Bahreyn

Astro Pro v9.2.4'ten ayrıştırılmış, **bağımsız hesap mikroservisi**.
FastAPI tabanlı; Render.com Web Service olarak dağıtılır. HTML/JS/AI katmanı
yoktur — bu servis yalnız **sayı ve yorum matrisi** üretir; mevcut Astro Pro
arayüzü ve AI sohbeti bunu JSON olarak tüketir (`/api/v1/ai-context`).

---

## İçerik envanteri

| Katman | Kaynak | Dosya |
|---|---|---|
| **BERZAH v2 kütle motoru** — m(P), barisentr, Φ alanı, KD/AD/Berzah (kararsız denge), mercekleme, 137.508° kurtarıcı, heksagram Hamming ikizleri, öz-modül spektrumu (surrogate p + BH-FDR), yorum matrisi | bu oturumun icadı | `app/engine_mass.py` |
| **Modül 66–74** — Kabz/Bast alanı+ekseni, Einstein–Rosen köprüleri, Olay Ufku/Boğaz, Kuramoto C, 528 Hz imza, LQC ρ/ρc, Kuantum Sıçrama takvimi, Tayy-i Mekân geçit pencereleri (S=0.45·bounce+0.30·C+0.25·ρ/ρc) | v9.2.4 `berzah.py` **AYNEN** | `app/kabzbast_v1.py` + adaptör `app/engine_kabzbast.py` |
| **16 deneme modülü** — KRN/Anti-KRN · Vahdet+H1-12 · Mizan/Sekîne/Berzah · Asabiyye (λ₂ Fiedler) · Arş Ekseni · Felek Saati · Ayna Ekseni · Devr-i Daim · Nokta-i Süveyda · Mizâc Pusulası · Vuslat Kapıları · İkbal Merdiveni · Sahib-Kırân · Nokta-i İcâbet · Nokta-i Noksan · Sevk-i Felek v2 | v9.2.4 CELL 2.8–2.30 matematiği | `app/modules_deneme.py` |
| **Kadim katman** — İsim Tecellîsi (ebced köprüsü + 1°/yıl progresyon) · Kadim Lab (Hyleg-etik, Tasyîr, Kırân-ı Ekber *gerçek efemerisle*, Mısır hudûdu, Dorotheus mütellet, İhtiyârât) · Hüviyet Mührü sentezi | CELL 2.13 / 2.28 / 2.18 | `app/modules_kadim.py` |
| **Human Design** — 64 kapı çarkı, design=88° güneş yayı, kanal-tabanlı Tip/Otorite/Tanım (v9.2 düzeltmesi korunur), profil, not-self tuzakları | v9.2.4 HD bloğu | `app/module_hd.py` |

## Web arayüzü

`/` adresinde tek dosyalık bir arayüz sunulur (`app/static/index.html`) — derleme
adımı, npm veya framework yok. Doğum verisi formu, ardından sonuçların tam dökümü.
İmza öğesi **Φ alan halkası**: zodyak üzerine potansiyel alan çizilir, yüksek alan
içeri çöker (Kara Delik kuyusu), itici (retro) kütleler dışarı sivrilir, Berzah
altın eşik olarak işaretlenir. 390px'e kadar yatay taşmasız test edildi.

## API

| Uç | İçerik |
|---|---|
| `GET /` | **web arayüzü** |
| `GET /api` | servis kartviziti (JSON) |
| `GET /healthz` | sağlık (Render health check) |
| `POST /api/v1/full` | **her şey** tek yanıtta |
| `POST /api/v1/berzah2` | yalnız v2 kütle motoru |
| `POST /api/v1/kabzbast` | yalnız 66–74 |
| `POST /api/v1/deneme` | 16 deneme modülü |
| `POST /api/v1/kadim` | İsim + Lab + Hüviyet |
| `POST /api/v1/hd` | Human Design |
| `POST /api/v1/ai-context` | AI sohbetine kompakt kanıt kartları |
| `GET /docs` | otomatik OpenAPI arayüzü |

**Örnek istek gövdesi:**
```json
{
  "name": "Danışan", "year": 1990, "month": 6, "day": 21,
  "hour": 14, "minute": 30, "lat": 40.80, "lng": 29.43,
  "tz_offset": 3, "sr_year": 2026,
  "isim": "İsa", "anne": "Fatma", "months": 18, "days": 365
}
```
`tz_offset` verilmezse `tz_name` (IANA) kullanılır; o da yoksa
timezonefinder lat/lng'den çözer.

## Render.com dağıtımı

**KRİTİK:** Repo kökündeki `.python-version` dosyası (`3.11.11`) silinmemeli.
Yoksa Render varsayılan Python 3.14'ü seçer, pydantic-core hazır wheel bulamaz,
Rust'tan derlemeye çalışır ve Render'ın salt-okunur cargo dizini yüzünden
build **başarısız olur**.

Blueprint ile: *New → Blueprint → repoyu seç* (render.yaml otomatik okunur).

Elle Web Service kurulumu:

| Alan | Değer |
|---|---|
| Language / Runtime | `Python 3` |
| Branch | `main` |
| Root Directory | *(boş bırak)* |
| Build Command | `bash build.sh` |
| Start Command | `bash start.sh` |
| Health Check Path | `/healthz` |
| Environment Variable | `PYTHON_VERSION` = `3.11.11` |

## Saat dilimi

`timezonefinder` bilinçli olarak **opsiyonel**dir (numpy+h3 çeker, build'i uzatır).
Öncelik sırası: `tz_offset` → `tz_name` (IANA, stdlib zoneinfo) → timezonefinder
(kuruluysa) → boylamdan kaba tahmin. Kullanılan yol her yanıtta `tz_kaynak`
alanında görünür; sessiz yanlış saat dilimi imkânsızdır.

`ephe/` klasöründeki üç `.se1` dosyası repoda kalırsa **SWIEPH** hassasiyeti
otomatik açılır; silinirse motor **MOSEPH**'e (dosyasız) düşer ve Chiron
dışında her şey çalışmaya devam eder.

## Kütüphane kararları

**Tutulanlar (6):** fastapi, uvicorn, pydantic, pyswisseph, timezonefinder, tzdata.

**Bilinçli ATILANLAR ve sebepleri:**
- `numpy/pandas/scipy` → tüm matematik stdlib ile yazıldı (Fiedler λ₂ için
  Jacobi özdeğer çözücü dahil). Render free-tier build 3-4 dk kısalır,
  bellek yarıya iner.
- `matplotlib/seaborn/plotly/sklearn/IPython/tqdm/tabulate/openpyxl` →
  notebook bagajı; API servisi görsel üretmez.
- `Flask/gunicorn` → FastAPI+uvicorn'a geçildi: pydantic doğrulama + otomatik
  `/docs` + async hazır.
- `requests/httpx/python-dotenv` → bu servis DIŞARIYI ARAMAZ (AI anahtarı yok,
  gateway yok); mevcut Astro Pro AI katmanı bu servisi çağırır, tersi değil.
- `geopy/reportlab/pytz` → geokodlama ve PDF mevcut uygulamanın işi;
  pytz yerine stdlib `zoneinfo`+tzdata.

## Test

```bash
python smoke_test.py     # 7 aşamalı uçtan uca duman testi (~0.4 sn)
```

## v2.1 — doğruluk denetimi ve düzeltmeler

Çekirdek astronomi bağımsız olarak doğrulandı:
- Yükselen, küresel trigonometriyle elle türetilen değerle **0.003° içinde** uyuşuyor
- Efemeris, bilinen güneş boylamıyla 0.02° içinde
- Astro Pro v9.2.4 boru hattıyla altı zorlu tarihte (1962, 1978, **1983 UTC+4**, 1990, 2005)
  fark **0.000 saniye / 0.00 yay saniyesi**

Bulunan ve giderilen altı hata:

| # | Hata | Etki | Çözüm |
|---|---|---|---|
| 1 | **Berzah sahte kök** — tam alanın kuvvet taraması 1/r² tekilliklerinde işaret değiştiriyor, denge noktası bir gezegenin tam üstüne (0.00°) oturabiliyordu | Ana modül anlamsız sonuç veriyordu | Analitik iki-deniz dengesi + tekillik yasağı (≥2.5°) + doğrulanamayınca dürüst "alan bozucu" bildirimi |
| 2 | **Gauquelin ekliptik boylamla** ölçülüyordu; artı bölgeler mundan konumda tanımlıdır | Enlemi yüksek cisimlerde kütle hatası, tüm katmanlara yayılıyordu | `swe.house_pos` ile gerçek mundan konum |
| 3 | **Yaz saati tuzakları sessizdi** — var olmayan / belirsiz saatler uyarısız 1 saat kaydırıyordu | Yılda iki saatlik pencerede sessiz hata | Her iki tuzak yakalanıp bildiriliyor (Astro Pro'nun pytz yaklaşımıyla aynı) |
| 4 | **Kutup dairesinde çöküyordu** — Placidus tanımsız, servis 422 dönüyordu | 66.5° üstü doğumlar hiç hesaplanamıyordu | Whole Sign'a otomatik düşüş |
| 5 | **Felek Saati ↔ Kadim Lab çelişkisi** — biri ortalama hareket, diğeri gerçek efemeris kullanıyordu | Jüpiter–Satürn kavuşumu iki modülde farklı çıkıyordu | Her ikisi de efemeris taraması; ikisi de 2040-10-31 |
| 6 | **Asabiyye λ₂ dejenere** — kopuk grafta λ₂ daima 0, Fiedler "kampları" rastgele | Anlamsız fay hattı bildiriliyordu | Bağlı bileşenler gerçek yapı olarak bildiriliyor, iç bağlılık en büyük blokta ölçülüyor |

Ayrıca `cusps` 12/13 elemanlı iki pyswisseph davranışına karşı savunma eklendi.

## Girdi doğrulama

`POST /api/v1/tz-check` haritayı kurmadan saat dilimini ve koordinatı denetler;
arayüz bunu yazarken canlı çağırır. Ekranda UTC karşılığı, yaz saati durumu ve
şu uyarılar görünür: var olmayan/belirsiz saat, kutup dairesi, **boylam ile saat
diliminin çelişmesi** (doğu/batı işareti hatası). Form 81 il listesi sunar ama
koordinatlar her zaman görünür ve düzenlenebilir — ilçe doğumlarında elle
ince ayar yapılabilir.

## Mimari notlar

- `ensure_ephe()`: tüm swisseph çağrıları yol-garantili tek kanaldan geçer
  (FastAPI thread havuzunda efemeris yolu kaybolması sorununa karşı).
- Kırân-ı Ekber gerçek efemeris taramasıyla bulunur (2040-10-31 · 17°56' Terazi
  doğrulandı); ortalama-hareket projeksiyonu değil.
- v1.0 motoru (`kabzbast_v1.py`) TEK SATIR değiştirilmeden taşındı — icat
  bütünlüğü korunur; tüm uyarlama adaptörde yapılır.
- Model dili semboliktir: "kara delik / LQC / 528 Hz" fiziksel nedensellik
  iddiası değildir (kaynak v9.2 notu aynen korunur).

### v2.2 — Asabiyye Matrisi

Jacobi özdeğer çözücüsü bilinen spektrumlara (P3, C4, K5) karşı **tam** doğrulandı;
10×10'da iz 7e-15 hassasiyetle korunuyor — hata çözücüde değildi. Dört kusur bulundu:

| Hata | Etki | Çözüm |
|---|---|---|
| Açı orbları 2.5/2.0/1.5° yazılmıştı; Astro Pro v9.2.4 tablosu **8/8/7/7/5** | Graf açlıktan kopuyordu (45 çiftin yalnız 6'sı bağlıydı), λ₂ hep 0, her harita "kopuk" | Orb tablosu referansla birebir hizalandı, minör açılar eklendi → 16 kenar |
| Kenar gücü sabit σ=1° Gauss'tu, orbtan bağımsız | 2°'nin ötesindeki her açı fiilen siliniyordu | Astro Pro'nun kendi eğrisi: (1−sapma/orb)^1.35 |
| Yorum eşikleri (λ₂>1.2 güçlü, >0.4 orta) yanlış ölçekteydi | 400 haritanın **397'si** "zayıf" çıkıyordu; sınıflandırma hiçbir şeyi ayırt etmiyordu | 400 haritalık referans dağılımdan yüzdelik ölçeği |
| Menteşe, kopuk grafta global Fiedler vektöründen seçiliyordu | Anlamsız cisim bildiriliyordu | En büyük blok içinden seçiliyor |

Kart artık bağlılık dilimini, bağ sayısını, en güçlü üç bağı ve yalnız kalan
cisimleri de gösteriyor. Not: orb tablosu `_aspects_to` üzerinden KRN ve
İsim Tecellîsi modüllerini de besler; onlar da bu düzeltmeden yararlandı.

### v2.3 — modül denetimi + arayüz yeniden tasarımı

`audit.py` tüm boru hattını çeşitli haritalar üzerinde koşturur (Türkiye, güney
yarımküre, kutup dairesi) ve eksik / istisna atan / boş dönen / ölü modülleri
işaretler. 40 haritalık denetim: **29/29 modül üretiliyor, ölü modül yok.**
Bulunan iki kusur giderildi:

| Hata | Çözüm |
|---|---|
| Vendor edilmiş `kabzbast_v1.py` kutup dairesinde çöküyordu (`swe.houses` korumasızdı) | Whole Sign düşüşü eklendi — artık 0 istisna |
| Kurtarıcı orbu 1.5° idi: 40 haritanın 37'sinde liste boş, "tek somut talimat" vaadi karşılanmıyordu | Orb 3°; orb dışında kalsa bile en yakın aday sapmasıyla ve kapı durumuyla her zaman bildiriliyor |

Arayüz Bauhaus/geometrik dile taşındı: kâğıt zemin + ızgara, kalın siyah kontur
ve ofset gölge, birincil renk üçlüsü. Zodyak halkası artık **unsur kodlu**
(ateş kırmızı, toprak turkuaz, hava sarı, su mavi) — süs değil bilgi taşır.
Okuma protokolü (şikâyet → sebep → karar → talimat) numaralandırıldı; numaralar
gerçek bir sıra kodladığı için gerekçelidir. Önceki krem/serif tasarım
`app/static/index_klasik.html` olarak duruyor; iki dosyayı takas ederek geri
dönülebilir.

### v2.4 — minimalist Bauhaus/Memphis

Aynı geometrik dil, sesi kısılmış hâli. Kalın konturlar, sert ofset gölgeler ve
dolu renk blokları kaldırıldı; yerini saç teli çizgiler, boşluk ve seyrek renk
vurguları aldı. Cesaret tek yere — **alan halkasına** — saklandı, çevresindeki
her şey sessiz tutuldu.

- Zemin ızgarası ve gölgeler kaldırıldı; ayırıcı olarak 1px saç teli çizgi
- Girdi alanları kutu değil, alt çizgi; odakta kırmızıya döner
- Bölüm başlıkları dolu renk bandı değil: 11px geometrik im + mono numara + ince kural
- Kart ızgarası arka planı sızdıran 2px boşlukla ayrılıyor, kenarlık yok
- Zodyak hücreleri dolu renk yerine unsur **tinti** (%12–20 opaklık); kodlama korunur
- Archivo Black yalnız iki yerde: sayfa başlığı ve çatalın sorusu

Üç tasarım da pakette; `app/static/` içinde dosyaları takas ederek geçilebilir:
`index.html` (minimalist · aktif) · `index_bauhaus_kalin.html` (kalın Bauhaus) ·
`index_klasik.html` (krem/serif).
