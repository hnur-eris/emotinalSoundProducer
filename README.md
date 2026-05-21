# 🎵 Emotional Sound Producer — Psikolojik FM Sentezleyici

Duygulara dayalı ses sentezleme uygulaması. Her duygu için özel olarak tasarlanmış, gerçek dünya seslerinden ilham alan FM sentez ve eklemeli sentez teknikleri kullanılarak ses oluşturur.

## İçindekiler

- [Kurulum](#kurulum)
- [Kullanım](#kullanım)
- [Proje Yapısı](#proje-yapısı)
- [Duygu Ses Tasarımları](#duygu-ses-tasarımları)
  - [🌿 Sakinlik — Romantik Keman](#-sakinlik--romantik-keman)
  - [☀️ Mutluluk — Neşeli Ses Manzarası](#️-mutluluk--neşeli-ses-manzarası)
  - [😨 Korku — Karanlık Ses Manzarası](#-korku--karanlık-ses-manzarası)
  - [🌧️ Üzüntü — Melankolik Piyano](#️-üzüntü--melankolik-piyano)
- [DSP Temelleri](#dsp-temelleri)
  - [FM Sentez](#fm-sentez)
  - [Eklemeli (Additive) Sentez](#eklemeli-additive-sentez)
  - [ADSR Zarf](#adsr-zarf)
  - [Reverb (Yankı)](#reverb-yankı)
  - [Tremolo](#tremolo)
  - [Pitch Glide (Perde Kayması)](#pitch-glide-perde-kayması)
- [Grafik Dışa Aktarma](#grafik-dışa-aktarma)

---

## Kurulum

### Gereksinimler

- Python 3.10+
- `tkinter` (Python ile birlikte gelir)

### Adımlar

```bash
# Depoyu klonla
git clone https://github.com/<user>/Emotinal-Sound-Producer.git
cd Emotinal-Sound-Producer

# Sanal ortam oluştur (önerilir)
python -m venv .venv
.venv\Scripts\activate    # Windows
# source .venv/bin/activate  # macOS/Linux

# Bağımlılıkları yükle
pip install -r requirements.txt
```

### Bağımlılıklar

| Paket | Amaç |
|-------|------|
| `numpy` | Tüm DSP matematiksel işlemleri — dalga formu üretimi, zarflar, dizi işlemleri |
| `sounddevice` | Gerçek zamanlı ses çalma |
| `matplotlib` | Frekans spektrumu, genlik zarfı ve spektrogram grafikleri oluşturma |
| `scipy` | Spektrogram hesaplama (`scipy.signal.spectrogram`) |

---

## Kullanım

### Uygulamayı Çalıştırma

```bash
python main.py
```

Bu komut Tkinter tabanlı GUI'yi başlatır:

1. **Duygu seçin** — 4 duygu butonundan birine tıklayın
2. **Dinleyin** — Ses oluşturulur ve otomatik olarak çalınır
3. **Grafik oluşturun** — "📊 Grafik Oluştur" butonuna tıklayarak son çalınan duygunun frekans spektrumu, genlik zarfı ve spektrogram grafiklerini PNG olarak kaydedin
4. **Durdurun** — "⏹ Durdur" butonu ile çalmayı durdurun

> 🎧 Kulaklıkla dinlemek, özellikle sub-bass frekansları (Korku) ve stereo etkiler için deneyimi önemli ölçüde artırır.

### Grafik Dışa Aktarma

"📊 Grafik Oluştur" butonuna tıkladığınızda, `exports/` klasörüne 3 PNG dosyası kaydedilir:

```
exports/
├── sakinlik_frequency_spectrum.png
├── sakinlik_amplitude_envelope.png
└── sakinlik_spectrogram.png
```

---

## Proje Yapısı

```
Emotinal-Sound-Producer/
├── main.py                                    # Giriş noktası (thin launcher)
├── requirements.txt                           # Python bağımlılıkları
├── README.md                                  # Bu belge
├── .gitignore
├── exports/                                   # Oluşturulan grafikler (gitignored)
│
└── emotional_sound_producer/                  # Ana paket
    ├── __init__.py
    ├── config.py                              # SAMPLE_RATE sabiti
    ├── gui.py                                 # Tkinter GUI + grafik dışa aktarma
    │
    ├── dsp/                                   # Dijital Sinyal İşleme alt paketi
    │   ├── __init__.py                        # Public API re-export
    │   ├── core.py                            # make_time, fm_wave, normalize
    │   ├── envelope.py                        # adsr_envelope
    │   ├── effects.py                         # reverb, tremolo, pitch_glide
    │   └── instruments.py                     # violin_tone, piano_note
    │
    ├── emotions/                              # Duygu ses üreticileri
    │   ├── __init__.py                        # EMOTION_MAP kayıt defteri
    │   ├── calmness.py                        # 🌿 Sakinlik — Keman
    │   ├── happiness.py                       # ☀️ Mutluluk — Neşeli sesler
    │   ├── fear.py                            # 😨 Korku — Karanlık sesler
    │   └── sadness.py                         # 🌧 Üzüntü — Piyano
    │
    └── analysis/                              # Ses analizi ve grafik
        ├── __init__.py
        └── graphs.py                          # FFT spektrum, genlik, spektrogram
```

### Veri Akışı

```
config.py ─── SAMPLE_RATE ──────────────────────────┐
                                                     ▼
dsp/core.py ─── make_time(), fm_wave(), normalize()  │
                        ▲                            │
dsp/effects.py ─── reverb(), tremolo(), pitch_glide()│
                        ▲                            │
dsp/envelope.py ─── adsr_envelope()                  │
                        ▲                            │
dsp/instruments.py ── violin_tone(), piano_note()    │
                        ▲                            │
emotions/*.py ──── sound_<duygu>(duration) → np.ndarray (float32)
                        ▲                            │
gui.py ──── GUI + play + export                      │
                        ▲                            │
analysis/graphs.py ── FFT, genlik, spektrogram → PNG │
```

Tüm modüller arası veri alışverişi `np.ndarray` (1-D float ses sinyalleri) ile yapılır. Tek paylaşılan durum, salt okunur `SAMPLE_RATE` sabitidir.

---

## Duygu Ses Tasarımları

### 🌿 Sakinlik — Romantik Keman

**Tonalite:** D Majör  
**Teknik:** Eklemeli (Additive) Sentez + Vibrato + Yay Gürültüsü

D majör tonalitesi seçildi çünkü:
- Tarihsel olarak "en romantik" tonalite sayılır
- Keman için en rezonant pozisyon (açık D ve A teli)
- Brahms, Tchaikovsky, Massenet hep D majörü romantizm için kullandı

#### Katmanlar

| Katman | Açıklama | İşlev |
|--------|----------|-------|
| **Melodi** | D majör, yavaş yükselen romantik melodi | Ana ses — umut ve huzur |
| **Drone** | D3 + A3 + F#3 akor, sürekli sıcak titreşim | Zemin — meditasyon hissi |
| **Harmonik** | Alçak, arka planda eşlik | Derinlik — ruhun sesi |

#### Keman Sentezi Formülü

Her keman notası 8 harmonik kullanılarak üretilir:

```
y(t) = Σ_{k=1}^{8} aₖ · sin(φₖ(t)) · envₖ(t)  +  noise(t)
```

**Vibrato modeli** — kemancının parmak titremesini simüle eder:
```
f(t) = f₀ · (1 + d · sin(2π · r · t) · onset(t))
```

Burada:
- `f₀` = temel frekans (Hz)
- `d` = vibrato derinliği (frekans sapması oranı, romantik için 0.022)
- `r` = vibrato hızı (Hz, romantik için 5.6 Hz)
- `onset(t)` = 0.15s sonra yavaşça devreye giren vibrato zarfı

**Harmonik amplitüdler:**

| Harmonik | Amplitüd | Açıklama |
|----------|----------|----------|
| 1 (temel) | 1.00 | Temel frekans |
| 2 | 0.55 | Yumuşak |
| 3 | 0.70 | Keman için güçlü (rezonans) |
| 4 | 0.30 | Orta |
| 5 | 0.45 | Keman için güçlü |
| 6 | 0.18 | Hafif |
| 7 | 0.25 | Orta-hafif |
| 8 | 0.12 | Çok hafif |

**İşleme zinciri:**
```
[3 katman karışımı] → ADSR (A=1.5s, D=0.8s, S=0.88, R=3.0s)
                    → Konser salonu reverb (decay=0.58, 75ms, 9 tap)
                    → Normalize
```

---

### ☀️ Mutluluk — Neşeli Ses Manzarası

**Teknik:** FM Sentez + Stokastik Ses Efektleri

#### Katmanlar

| Katman | Frekans Aralığı | Açıklama |
|--------|-----------------|----------|
| **Çocuk Kahkahası** | 600–1800 Hz | Yükselen frekans taramaları — kahkaha konturu |
| **Kuş Sesleri** | 1500–4000 Hz | Stokastik FM cıvıltılar |
| **Bisiklet Zili** | 2093 + 2349 Hz | Çift sinüs zil vuruşları (≈C7 + D7) |
| **FM Tabanı** | 523 Hz (C5) taşıyıcı | Ritmik darbeli FM sentez temeli |

#### Kahkaha Sentezi

Her kahkaha parçacığı bir frekans taramasıdır:
```
freq(t) = linspace(f_start, f_end, duration)
y(t) = sin(∫ 2π·freq(t) dt + 4·sin(2π·8·t))
```
- `f_start` ∈ [600, 900] Hz
- `f_end` ∈ [1200, 1800] Hz
- FM modülasyonu (8 Hz) ses kıvrımı ekler

#### FM Tabanı Formülü

```
base   = FM(f_c=523, f_m=523, I=4.5, A=0.45)
layer2 = FM(f_c=784, f_m=392, I=2.8, A=0.28)
layer3 = FM(f_c=659, f_m=330, I=3.0, A=0.22)
pulse  = 0.55 + 0.45·|sin(π·5.5·t)|
output = (base + layer2 + layer3) · pulse
```

**İşleme zinciri:**
```
[4 katman karışımı] → ADSR (A=0.05s, D=0.10s, S=0.90, R=0.40s)
                    → Hafif reverb (decay=0.22, 28ms, 3 tap)
                    → Normalize
```

---

### 😨 Korku — Karanlık Ses Manzarası

**Teknik:** Sub-Bass FM Sentez + Ağır Yankı

#### Katmanlar

| Katman | Frekans | Açıklama |
|--------|---------|----------|
| **Derin Uğultu** | 18–48 Hz | Sub-bass FM — duyulmaktan çok hissedilir |
| **Koridor Yankısı** | 150–500 Hz | Metalik darbe sesleri + ağır reverb |

#### Sub-Bass Uğultu Formülü

```
infra   = FM(f_c=18,  f_m=0.06, I=0.4,  A=0.40)
rumble1 = FM(f_c=32,  f_m=0.12, I=4.0,  A=0.42)
rumble2 = FM(f_c=48,  f_m=0.20, I=3.2,  A=0.32)
rumble3 = FM(f_c=28,  f_m=0.08, I=4.5,  A=0.28)
LFO     = 0.5 + 0.5·sin(2π·0.06·t)
output  = (infra + rumble1 + rumble2 + rumble3) · LFO
```

#### Koridor Yankısı

- 4–8 rastgele metalik darbe sesi üretilir
- Her biri 150–500 Hz frekansta FM sentez ile
- Ağır reverb: `decay=0.88`, `delay=130ms`, `14 taps`
- Sonuç: uzun, karanlık bir koridorda yankılanan sesler

**İşleme zinciri:**
```
[2 katman karışımı] → Yavaş tremolo (0.4 Hz, depth=0.30)
                    → ADSR (A=0.5s, D=0.8s, S=0.85, R=1.5s)
                    → Ağır reverb (decay=0.75, 55ms, 11 tap)
                    → Normalize
```

---

### 🌧️ Üzüntü — Melankolik Piyano

**Tonalite:** A Minör  
**Teknik:** Eklemeli Sentez + İnharmoniklik Modeli

#### Katmanlar

| Katman | Açıklama | İşlev |
|--------|----------|-------|
| **Melodi** | A minör, yavaş alçalan melodi | Ana ses — kayıp, kabullenme |
| **Bas** | Alçak akor ilerlemesi | Harmonik zemin |
| **Yankı** | Melodinin 280ms gecikmeli kopyası | Hayalet gibi — hatıra hissi |

#### Piyano Sentezi — İnharmoniklik Formülü

Gerçek piyano tellerinin sertliği nedeniyle, harmonikler tam katılarından biraz sapma gösterir:

```
f_k = k · f₀ · √(1 + B · k²)
```

Burada:
- `f₀` = temel frekans
- `k` = harmonik numarası (1, 2, 3, ...)
- `B` = inharmoniklik katsayısı (≈ 0.00015)

Bu sapma, yüksek harmoniklerin biraz tiz olmasına neden olur ve piyanonun karakteristik "parlaklık" ve vuru (beating) efektlerini üretir.

#### Harmonik Sönümleme

Her harmonik bağımsız üstel sönümle azalır:
```
envₖ(t) = e^{-dₖ · t}
```

| Harmonik | Amplitüd (aₖ) | Sönüm (dₖ) |
|----------|---------------|-------------|
| 1 | 1.00 | 0.08 |
| 2 | 0.55 | 0.15 |
| 3 | 0.70 | 0.12 |
| 4 | 0.30 | 0.25 |
| 5 | 0.45 | 0.20 |
| 6 | 0.18 | 0.40 |
| 7 | 0.25 | 0.35 |
| 8 | 0.12 | 0.55 |

#### Perde Kayması (Pitch Glide)

Tüm ses boyunca aşağı doğru bir perde kayması uygulanır:
```
ratio: 1.0 → 0.978
```
Bu, her şeyin zamanla biraz pesleşmesine neden olarak duygusal ağırlığı pekiştirir.

**İşleme zinciri:**
```
[3 katman karışımı] → Aşağı perde kayması (1.0 → 0.978)
                    → ADSR (A=0.5s, D=1.0s, S=0.65, R=4.0s)
                    → Reverb (decay=0.65, 85ms, 9 tap)
                    → Normalize
```

---

## DSP Temelleri

### FM Sentez

FM (Frekans Modülasyonu) sentezi, bir taşıyıcı osilatörün frekansını bir modülatör osilatörle değiştirerek karmaşık tınılar üretir:

```
y(t) = A · sin(2π · f_c · t + I · sin(2π · f_m · t + φ))
```

| Parametre | Sembol | Açıklama |
|-----------|--------|----------|
| Taşıyıcı frekansı | f_c | Ana frekans (Hz) |
| Modülatör frekansı | f_m | Modülasyon frekansı (Hz) |
| Modülasyon indeksi | I | Frekans sapma derinliği — yüksek = daha zengin tını |
| Amplitüd | A | Çıkış seviyesi (0.0–1.0) |
| Faz | φ | Modülatörün başlangıç fazı (radyan) |

### Eklemeli (Additive) Sentez

Harmonik olarak ilişkili sinüs dalgalarının toplamı:

```
y(t) = Σ_{k=1}^{N} aₖ · sin(2π · fₖ · t) · envₖ(t)
```

Her harmonik bağımsız amplitüd (`aₖ`) ve sönüm zarfına (`envₖ`) sahiptir. Bu, gerçek akustik enstrümanların rezonans davranışını simüle eder.

### ADSR Zarf

```
Genlik
1.0 ─────┐
         │╲  Decay (Düşüş)
Attack  ╱│  ╲___________
(Atak) ╱ │   Sustain    ╲  Release
0.0 ──╱──┼──(Devam)─────╲──(Bırakma)───
      A   D      S        R
```

| Parametre | Açıklama |
|-----------|----------|
| Attack (A) | 0'dan zirveye yükselme süresi (saniye) |
| Decay (D) | Zirveden sürdürme seviyesine düşme süresi |
| Sustain (S) | Sürdürme seviyesi (0.0–1.0) |
| Release (R) | Sürdürme seviyesinden 0'a sönme süresi |

### Reverb (Yankı)

Çoklu gecikmeli kopya (multi-tap delay) ile oda akustiğini simüle eder:

```
y(t) = x(t) + Σ_{k=1}^{N} d^k · x(t - k·Δ)
```

| Parametre | Sembol | Açıklama |
|-----------|--------|----------|
| Sönüm faktörü | d | Her yansıma kopyasının sönme oranı (0.0–1.0) |
| Gecikme | Δ | Kopya başına gecikme (örnek sayısı) |
| Kopya sayısı | N | Yansıma sayısı |

### Tremolo

Düşük frekanslı osilatör (LFO) ile amplitüd modülasyonu:

```
y(t) = x(t) · [1 - depth · (0.5 + 0.5 · sin(2π · rate · t))]
```

- `rate`: LFO frekansı (Hz, genellikle 0.1–8.0 Hz)
- `depth`: Modülasyon derinliği (0.0–1.0)

### Pitch Glide (Perde Kayması)

Kümülatif faz yeniden örneklemesi ile zamana yayılmış perde kaydırma. Çalma hızı `start_ratio`'dan `end_ratio`'ya doğrusal olarak değişir:

```
ratios = linspace(start_ratio, end_ratio, N)
cumulative = cumsum(ratios) / sum(ratios) · (N-1)
output = interp(cumulative, [0..N-1], signal)
```

---

## Grafik Dışa Aktarma

"📊 Grafik Oluştur" butonu 3 analiz grafiği oluşturur:

### 1. Frekans Spektrumu

Tek taraflı FFT büyüklüğü (dB) vs. frekans (Hz). 0–8000 Hz aralığına odaklanır. Sesin hangi frekanslarda güçlü olduğunu gösterir.

### 2. Genlik Zarfı

Ham dalga formu ve 20ms pencereli RMS zarfı zaman üzerinde. ADSR şeklini ve sesin dinamik evrimini ortaya koyar.

### 3. Spektrogram

Zaman-frekans ısı haritası. `scipy.signal.spectrogram` ile hesaplanır (Hann penceresi, nperseg=2048, %75 örtüşme). Frekans içeriğinin zamanla nasıl değiştiğini gösterir.

Tüm grafikler 150 DPI çözünürlükte PNG olarak `exports/` klasörüne kaydedilir.

---

## Lisans

Bu proje LICENSE dosyasında belirtilen lisans altında dağıtılmaktadır.