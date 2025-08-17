# 🤖 AI Trading Bot - Gelişmiş Binance Kripto Para Botu

Bu proje, yapay zeka, makine öğrenmesi ve gelişmiş teknik analiz kullanarak Binance üzerinde otomatik kripto para alım-satımı yapan kapsamlı bir bottur.

## ✨ YENİ ÖZELLİKLER

### 🧠 Yapay Zeka & Machine Learning
- **LSTM Neural Network** - Fiyat tahmin modeli
- **60+ Teknik Gösterge** - Kapsamlı teknik analiz
- **5 Farklı Strateji** - Trend, Scalping, Comprehensive, Fibonacci, Breakout
- **Çoklu Sembol Desteği** - Aynı anda birden fazla coin analizi

### 📊 Web Dashboard
- **Streamlit Arayüzü** - Görsel kontrol paneli
- **Canlı Grafikler** - Plotly ile interaktif charts
- **Real-time Monitoring** - Anlık durum takibi
- **ML Tahmin Ekranı** - Yapay zeka tahminleri

### 📈 Backtesting & Analysis
- **Geçmiş Veri Testi** - Stratejilerin performans analizi
- **Detaylı Metrikler** - Sharpe ratio, Drawdown, Win rate
- **Risk Analizi** - Kapsamlı risk yönetimi
- **Portföy Optimizasyonu** - Otomatik sembol seçimi

## 🚀 Hızlı Başlangıç

### 1. Kurulum
```bash
cd trading_bot

# Virtual environment oluştur (önerilen)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Paketleri kur
pip install -r requirements.txt
```

### 2. API Ayarları (Kolay Kurulum)
```bash
# Otomatik kurulum sihirbazı (Önerilen)
python setup_api_keys.py
```

**VEYA Manuel:**
```bash
# .env dosyasını oluştur
cp .env.example .env

# API anahtarlarını ekle
nano .env
```

### 3. Sistem Testi
```bash
# Tüm sistemi test et
python test_full_system.py
```

### 4. Bot'u Çalıştır

#### 🖥️ Web Dashboard (Önerilen)

**Fish Shell kullanıyorsanız:**
```fish
./run_dashboard.fish
# VEYA
venv/bin/python run_advanced_bot.py --mode dashboard
```

**Bash kullanıyorsanız:**
```bash
source venv/bin/activate
python run_advanced_bot.py --mode dashboard
```

**Tarayıcıda:** http://localhost:8501

#### 🤖 Komut Satırı
```bash
# Gelişmiş bot (interaktif)
python run_advanced_bot.py --mode cli

# Klasik bot
python trading_bot.py --strategy trend
```

#### 📈 Backtest
```bash
python run_advanced_bot.py --mode backtest
```

## 📊 Stratejiler

### 1. Trend Following (trend)
- Hareketli ortalamalar (SMA20, SMA50)
- MACD göstergesi
- RSI momentum
- Bollinger Bands
- Volume konfirmasyonu

### 2. Scalping (scalping)  
- EMA crossover (12/26)
- Hızlı RSI sinyalleri
- Kısa vadeli momentum
- Yüksek frekanslı işlemler

## ⚠️ Risk Yönetimi

Bot otomatik olarak şu güvenlik önlemlerini alır:

- **Stop-Loss:** %2 zarar limitı
- **Take-Profit:** %3 kar hedefi  
- **Günlük Kayıp Limiti:** %5
- **Maksimum Kaldıraç:** 2x
- **Pozisyon Boyutu:** Portföyün max %50'si

## 🧪 Test Modu

Bot varsayılan olarak **TEST MODUNDA** çalışır:
- Gerçek para riski yok
- Binance Testnet kullanır
- Tüm işlemler simüle edilir
- Gerçek API anahtarları gerekli değil

## 📁 Proje Yapısı

```
trading_bot/
├── src/
│   ├── binance_client.py      # Binance API bağlantısı
│   ├── data_processor.py      # Veri işleme ve teknik göstergeler
│   ├── strategy.py            # Trading stratejileri
│   └── risk_manager.py        # Risk yönetimi
├── config/                    # Konfigürasyon dosyaları
├── data/                      # Günlük istatistikler
├── logs/                      # Bot logları
├── trading_bot.py             # Ana bot
├── test_connection.py         # API test scripti
└── requirements.txt           # Python bağımlılıkları
```

## 🛠️ Özelleştirme

### .env Dosyası Ayarları
```bash
# API Anahtarları
BINANCE_API_KEY=your_key
BINANCE_SECRET_KEY=your_secret

# Risk Parametreleri  
STOP_LOSS_PERCENT=2.0
TAKE_PROFIT_PERCENT=3.0
MAX_LEVERAGE=2
MAX_DAILY_LOSS=5.0

# Test Modu (True: güvenli, False: gerçek işlemler)
TEST_MODE=True
```

### Komut Satırı Seçenekleri
```bash
python trading_bot.py --help

# Örnekler:
python trading_bot.py --strategy scalping --symbol ETHUSDT
python trading_bot.py --strategy trend --interval 1m --test-run 10
```

## 📈 Monitoring

Bot çalışırken aşağıdaki bilgileri gösterir:

- **Anlık Fiyat ve Değişim**
- **Teknik Göstergeler** (RSI, MACD, SMA)
- **Sinyal Analizi** ve güven seviyesi
- **Risk Durumu** ve günlük P&L
- **İşlem İstatistikleri**

## 🚨 Önemli Uyarılar

1. **Bu bot eğitim amaçlıdır** - Gerçek para ile kullanmadan önce kapsamlı test edin
2. **Kripto para yatırımları risklidir** - Yatırım tavsiyesi değildir
3. **TEST_MODE=False yapmadan önce** stratejinizi uzun süre test edin
4. **API anahtarlarınızı güvende tutun** - Asla paylaşmayın
5. **Düşük kaldıraç kullanın** - Yüksek kaldıraç = yüksek risk

## 🔧 Geliştirme

### Yeni Strateji Ekleme
1. `src/strategy.py` dosyasına yeni fonksiyon ekleyin
2. `trading_bot.py` içinde strateji seçimini güncelleyin

### Yeni Gösterge Ekleme  
1. `src/data_processor.py` içinde `add_technical_indicators` fonksiyonunu güncelleyin
2. `get_signal_data` fonksiyonunda yeni göstergeyi ekleyin

## 📞 Destek

Sorularınız için:
- GitHub Issues kullanın
- Kodu inceleyin ve özelleştirin
- Test modunda deneyimleyin

---
⚡ **Yapay Zeka + Kripto = Bot Trading** ⚡