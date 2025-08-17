# 🎯 AI Trading Bot - Kullanım Kılavuzu

## 🚀 Hızlı Başlangıç

### 1. Kurulumu Tamamladınız mı?
```bash
cd trading_bot
python -m venv venv

# Fish shell kullanıyorsanız:
bash
source venv/bin/activate

# Bash kullanıyorsanız:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. API Anahtarları (3 Seçenek)

#### 🧪 Test Modu (Önerilen)
- ✅ **Hiçbir risk yok**
- ✅ **API anahtarı gerekmez**
- ✅ **Hemen kullanabilirsiniz**

```bash
# Zaten aktif! Direkt çalıştırabilirsiniz
python trading_bot.py --strategy trend --test-run 3
```

#### 📊 Demo Modu (Testnet)
1. https://testnet.binance.vision/ → GitHub ile giriş
2. "Generate HMAC_SHA256 Key" tıklayın
3. API anahtarlarını .env dosyasına ekleyin

#### 🚨 Gerçek Mod (Deneyimliler İçin)
1. https://www.binance.com → API Management
2. Yeni API oluştur (sadece "Reading" yetkisi)
3. Anahtarları .env dosyasına ekle

## 🎮 Bot'u Çalıştırma

### 1. 🖥️ Web Dashboard (En Kolay)
```bash
source venv/bin/activate
python run_advanced_bot.py --mode dashboard
```
**Tarayıcıda:** http://localhost:8501

**Özellikler:**
- 📊 Canlı grafikler
- 🧠 ML tahminleri  
- 📈 Çoklu sembol analizi
- ⚙️ Risk monitoring

### 2. 🤖 Klasik Bot (Komut Satırı)
```bash
# Temel kullanım
python trading_bot.py --strategy trend

# Test çalıştırma (güvenli)
python trading_bot.py --strategy trend --test-run 5

# Farklı stratejiler
python trading_bot.py --strategy scalping --symbol ETHUSDT
```

### 3. 🧠 Gelişmiş Bot (İnteraktif)
```bash
python run_advanced_bot.py --mode cli
```
**Stratejiler:**
1. **Trend Following** - Klasik ve güvenli
2. **Scalping** - Hızlı işlemler
3. **Comprehensive** - AI destekli (YENİ)
4. **Fibonacci** - Fibonacci seviyeleri
5. **Breakout** - Kırılım analizi
6. **Multi-Symbol** - Çoklu coin

### 4. 📈 Backtest (Geçmiş Test)
```bash
python run_advanced_bot.py --mode backtest
```

## 🎯 Strateji Rehberi

### 🌊 Trend Following
- **En güvenli strateji**
- Uzun vadeli trendleri takip eder
- Yeni başlayanlar için ideal

### ⚡ Scalping
- Hızlı kar alma stratejisi
- 1-5 dakikalık işlemler
- Deneyim gerektirir

### 🧠 Comprehensive (YENİ)
- **60+ teknik gösterge**
- Yapay zeka destekli
- En kapsamlı analiz

### 📐 Fibonacci
- Fibonacci retracement seviyeleri
- Destek/direnç analizi
- Matematiksel yaklaşım

### 💥 Breakout
- Kırılım noktalarını yakalar
- Volatilite odaklı
- Yüksek potansiyel

## 📊 Dashboard Kullanımı

### Ana Ekran
- **Hızlı Metrikler:** Günlük P&L, aktif semboller
- **Canlı Grafikler:** BTC fiyat hareketi
- **Son İşlemler:** İşlem geçmişi

### Canlı Analiz
1. Sembol seçin (BTCUSDT, ETHUSDT, vs.)
2. Strateji seçin
3. "Analiz Et" tıklayın
4. Sonuçları canlı takip edin

### Çoklu Sembol
- **Otomatik Seçim:** En iyi coinleri bulur
- **Portföy Analizi:** Tüm sembolleri karşılaştırır
- **En İyi Sinyaller:** En yüksek güvenli işlemler

### ML Tahminler
1. Model eğitimi (ilk kullanımda)
2. Fiyat tahminleri (5-15-30 dk)
3. Yön analizi (Yukarı/Aşağı/Belirsiz)

## ⚙️ Ayarlar ve Optimizasyon

### Risk Parametreleri (.env dosyası)
```bash
STOP_LOSS_PERCENT=2.0        # %2 zarar durdurucu
TAKE_PROFIT_PERCENT=3.0      # %3 kar hedefi
MAX_LEVERAGE=2               # Maksimum 2x kaldıraç
MAX_DAILY_LOSS=5.0          # Günlük %5 kayıp limiti
```

### Trading Ayarları
```bash
TRADING_SYMBOL=BTCUSDT       # Ana trading çifti
TRADING_AMOUNT=10.0          # İşlem miktarı (USDT)
MAX_POSITION_SIZE=50.0       # Max portföy %50'si
```

## 🔧 Sorun Giderme

### Sık Karşılaşılan Problemler

#### 1. "No module named streamlit"
```bash
source venv/bin/activate
pip install streamlit plotly tensorflow yfinance
```

#### 2. API Key Invalid
- Test modunda çalıştırın: `TEST_MODE=True`
- API anahtarlarını kontrol edin

#### 3. "Fish shell" Sorunu
```bash
bash  # Fish'ten bash'e geç
source venv/bin/activate
python run_advanced_bot.py --mode dashboard
```

#### 4. Permission Denied
```bash
chmod +x *.py
```

#### 5. Dashboard Açılmıyor
- Tarayıcıda http://localhost:8501 açın
- Firewall kontrolü yapın
- Port 8501'in boş olduğundan emin olun

### Log Kontrolü
```bash
tail -f logs/trading_bot.log      # Bot logları
tail -f logs/system_test.log      # Test logları
```

## 📈 İlerlemiş Kullanım

### 1. Özel Strateji Geliştirme
`src/strategy.py` dosyasına yeni fonksiyon ekleyin:

```python
def my_custom_strategy(self, signal_data):
    # Kendi stratejinizi yazın
    if signal_data['rsi'] < 30:
        return SignalType.BUY, 0.8, "RSI oversold"
    return SignalType.HOLD, 0.0, "Waiting"
```

### 2. Yeni Gösterge Ekleme
`src/data_processor.py` içinde `add_technical_indicators` fonksiyonunu düzenleyin.

### 3. Backtesting Analizi
```bash
python run_advanced_bot.py --mode backtest
# Sonuçlar backtests/ klasöründe JSON olarak kaydedilir
```

### 4. ML Model Eğitimi
Dashboard → ML Tahminler → "Modeli Eğit"
- İlk eğitim 5-10 dakika sürer
- Model models/ klasöründe kaydedilir
- Otomatik tahmin yapmaya başlar

## 🚨 Güvenlik ve Risk

### ✅ Güvenli Kullanım
- Test moduyla başlayın
- Küçük miktarlarla test edin
- Stop-loss kullanın
- Günlük limitleri aşmayın
- Diversifikasyon yapın

### ❌ Kaçınılması Gerekenler
- Tüm sermayeyi tek işleme yatırmayın
- Yüksek kaldıraç kullanmayın
- API anahtarlarını paylaşmayın
- Bot'a körü körüne güvenmeyin
- Piyasa analizini ihmal etmeyin

### 🛡️ Risk Yönetimi
Bot otomatik olarak:
- Stop-loss yerleştirir
- Günlük kayıp limitini kontrol eder
- Pozisyon boyutunu hesaplar
- Risk/ödül oranını değerlendirir

## 🏆 Pro İpuçları

### 1. Strateji Kombinasyonu
Birden fazla stratejiyi birlikte kullanın:
- Trend + Fibonacci
- Scalping + Volume analizi
- Breakout + ML tahminleri

### 2. Zaman Dilimi Analizi
Farklı timeframe'leri karşılaştırın:
- 1m: Scalping için
- 5m: Günlük trading
- 15m: Orta vadeli
- 1h: Trend analizi

### 3. Çoklu Sembol Diversifikasyonu
- Sadece BTC değil, ETH, ADA, DOT de ekleyin
- Korelasyon analizi yapın
- Sektör çeşitliliği sağlayın

### 4. Piyasa Koşulları
- **Bull Market:** Trend following
- **Bear Market:** Scalping + short
- **Sideways:** Fibonacci + breakout

## 📞 Destek

### Dokümantasyon
- `README.md` - Genel bilgiler
- `SETUP_GUIDE.md` - Detaylı kurulum
- `KULLANIM_KILAVUZU.md` - Bu dosya

### Test Komutları
```bash
python test_connection.py          # API testi
python test_full_system.py         # Tam sistem testi
python trading_bot.py --help       # Yardım
```

### Topluluk
- GitHub Issues - Bug report
- GitHub Discussions - Soru & cevap
- Binance Academy - Trading eğitimi

---

🤖 **Başarılı trading yolculuğunuzda size yardımcı olmak için buradayız!**

**Not:** Bu bot eğitim amaçlıdır. Gerçek para ile kullanmadan önce kapsamlı test yapın ve risk yönetimi ilkelerini uygulayın.