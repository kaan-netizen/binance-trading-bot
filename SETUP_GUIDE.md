# 🚀 AI Trading Bot - Kurulum Kılavuzu

## 📋 Sistem Gereksinimleri

- Python 3.8+ (Tercihen 3.10+)
- 4+ GB RAM
- İnternet bağlantısı
- Binance hesabı (gerçek kullanım için)

## 🔧 Adım Adım Kurulum

### 1. Proje Klonlama
```bash
git clone <repository-url>
cd trading_bot
```

### 2. Virtual Environment Oluşturma
```bash
# Virtual environment oluştur
python -m venv venv

# Aktifleştir (Linux/Mac)
source venv/bin/activate

# Aktifleştir (Windows)
venv\Scripts\activate
```

### 3. Paket Kurulumu
```bash
# Pip güncelle
pip install --upgrade pip setuptools wheel

# Ana paketleri kur
pip install python-binance pandas numpy scikit-learn matplotlib ta python-dotenv requests

# Ek özellikler için (isteğe bağlı)
pip install streamlit plotly tensorflow yfinance websocket-client
```

### 4. Yapılandırma
```bash
# Örnek .env dosyasını kopyala
cp .env.example .env

# .env dosyasını düzenle
nano .env
```

#### .env Dosyası Ayarları

**Test Modu (Güvenli Başlangıç):**
```bash
# Test modu - gerçek para riski yok
TEST_MODE=True
BINANCE_API_KEY=dummy_key_for_testing
BINANCE_SECRET_KEY=dummy_secret_for_testing

# Risk parametreleri
STOP_LOSS_PERCENT=2.0
TAKE_PROFIT_PERCENT=3.0
MAX_LEVERAGE=2
```

**Gerçek Kullanım (DİKKAT!):**
```bash
# SADECE deneyimli kullanıcılar için
TEST_MODE=False
BINANCE_API_KEY=your_real_api_key
BINANCE_SECRET_KEY=your_real_secret_key
```

### 5. Binance API Anahtarı Oluşturma (Gerçek kullanım için)

1. [Binance](https://www.binance.com) hesabına giriş yapın
2. Hesap → API Management
3. "Create API" butonuna tıklayın
4. API Key Name girin
5. **ÖNEMLİ:** Sadece "Enable Reading" seçin (ilk test için)
6. 2FA ile doğrulayın
7. API Key ve Secret Key'i kopyalayın
8. `.env` dosyasına yapıştırın

**Güvenlik Uyarıları:**
- API anahtarlarını asla paylaşmayın
- İlk testlerde sadece "Reading" yetkisi verin
- Futures trading için ayrı API key oluşturun
- IP kısıtlaması ekleyin

## 🧪 Test ve Doğrulama

### 1. Bağlantı Testi
```bash
source venv/bin/activate
python test_connection.py
```

### 2. Tam Sistem Testi
```bash
python test_full_system.py
```

Bu test şunları kontrol eder:
- ✅ Binance API bağlantısı
- ✅ Veri işleme sistemi
- ✅ Strateji motorları
- ✅ Risk yönetimi
- ✅ Çoklu sembol desteği
- ✅ ML model (isteğe bağlı)
- ✅ Backtesting sistemi

### 3. Demo Çalıştırma
```bash
# Güvenli demo (3 iterasyon)
python trading_bot.py --strategy trend --test-run 3

# Gelişmiş demo
python run_advanced_bot.py --mode cli
```

## 🎛️ Kullanım Seçenekleri

### 1. 🖥️ Web Dashboard (Önerilen)
```bash
python run_advanced_bot.py --mode dashboard
```
- Tarayıcıda: http://localhost:8501
- Görsel arayüz
- Canlı grafikler
- ML tahminleri
- Risk monitoring

### 2. 🤖 Komut Satırı Botu
```bash
# İnteraktif mod
python run_advanced_bot.py --mode cli

# Klasik mod
python trading_bot.py --strategy trend
```

### 3. 📈 Backtesting
```bash
python run_advanced_bot.py --mode backtest
```

## 🔧 Sorun Giderme

### Sık Karşılaşılan Hatalar

#### 1. ModuleNotFoundError
```bash
# Çözüm: Virtual environment aktif değil
source venv/bin/activate
pip install -r requirements.txt
```

#### 2. API Key Invalid
```bash
# Test modunda çalıştırın
TEST_MODE=True
```

#### 3. Permission Denied
```bash
chmod +x *.py
```

#### 4. TensorFlow Hataları
```bash
# CPU-only sürüm
pip install tensorflow-cpu
```

### Log Dosyaları

Bot çalışırken logları kontrol edin:
```bash
tail -f logs/trading_bot.log
tail -f logs/system_test.log
```

## 📁 Proje Yapısı

```
trading_bot/
├── 📁 src/                    # Ana kaynak kodlar
│   ├── binance_client.py      # Binance API
│   ├── data_processor.py      # Veri işleme + 60+ gösterge
│   ├── strategy.py            # Temel stratejiler
│   ├── advanced_strategy.py   # Gelişmiş stratejiler
│   ├── ml_model.py           # LSTM tahmin modeli
│   ├── multi_symbol_manager.py # Çoklu sembol
│   ├── risk_manager.py       # Risk yönetimi
│   └── backtesting.py        # Backtest sistemi
├── 📁 config/                # Konfigürasyon
├── 📁 data/                  # Günlük veriler
├── 📁 logs/                  # Log dosyaları
├── 📁 models/                # ML modelleri
├── 📁 backtests/             # Backtest sonuçları
├── 🖥️ dashboard.py          # Streamlit web arayüzü
├── 🤖 trading_bot.py         # Ana bot (klasik)
├── 🚀 run_advanced_bot.py    # Gelişmiş bot
├── 🧪 test_full_system.py    # Sistem testi
└── 📋 requirements.txt       # Python bağımlılıkları
```

## ⚡ Hızlı Başlama Komutları

```bash
# 1. Kurulum (bir kez)
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# 2. Test
python test_full_system.py

# 3. Çalıştır
python run_advanced_bot.py --mode dashboard
```

## 🚨 Güvenlik ve Risk Uyarıları

### ⚠️ ÖNEMLİ UYARILAR

1. **Bu bot eğitim amaçlıdır** - Gerçek para kaybı riski vardır
2. **İlk kullanımda TEST_MODE=True** bırakın
3. **Küçük miktarlarla başlayın** - Asla tüm sermayenizi riske atmayın
4. **Stratejileri test edin** - Backtesting ile performansı analiz edin
5. **API güvenliği** - Anahtarları kimseyle paylaşmayın
6. **Risk limitlerini ayarlayın** - Stop-loss mutlaka kullanın
7. **Piyasayı öğrenin** - Bot bir araçtır, yatırım tavsiyesi değildir

### 🛡️ Güvenli Kullanım

- ✅ Demo hesap ile başlayın
- ✅ Küçük pozisyonlarla test edin
- ✅ Risk yönetimi parametrelerini ayarlayın
- ✅ Düzenli olarak performansı kontrol edin
- ✅ Piyasa koşullarını takip edin
- ❌ Tüm sermayenizi tek işleme yatırmayın
- ❌ Bot'a körü körüne güvenmeyin
- ❌ API anahtarlarını paylaşmayın

## 📞 Destek ve Topluluk

- 📚 Dokümantasyon: README.md
- 🐛 Bug report: GitHub Issues
- 💡 Özellik önerileri: GitHub Discussions
- 📈 Trading eğitimi: Binance Academy

---

🤖 **AI Trading Bot** - Başarılı trading yolculuğunuzda size yardımcı olmak için tasarlandı!