# ⚡ AI Trading Bot - Hızlı Başlangıç

## 🚀 5 Dakikada Başlayın

### 1. Kurulum (Tek Seferlik)
```bash
cd trading_bot

# Virtual environment
python -m venv venv

# Fish shell kullanıyorsanız:
bash  # Önce bash'e geçin

# Paketleri kur
source venv/bin/activate
pip install -r requirements.txt
```

### 2. API Kurulumu (İsteğe Bağlı)
```bash
# Otomatik sihirbaz
python setup_api_keys.py

# 3 seçenek:
# 1. Test Modu (güvenli - önerilen)
# 2. Demo Modu (testnet)  
# 3. Gerçek Mod (riskli)
```

### 3. Hemen Çalıştır! 🎮

#### 🐟 Fish Shell (Sizin Durumunuz)
```fish
# En kolay yol - Tüm seçenekler
./run_bot.fish

# Sadece dashboard
./run_dashboard.fish

# Manuel komutlar
venv/bin/python trading_bot.py --strategy trend --test-run 3
venv/bin/python run_advanced_bot.py --mode dashboard
```

#### 🖥️ Bash Shell
```bash
source venv/bin/activate

# Dashboard (önerilen)
python run_advanced_bot.py --mode dashboard
# Tarayıcıda: http://localhost:8501

# Klasik bot
python trading_bot.py --strategy trend --test-run 3

# Sistem testi
python test_full_system.py
```

## 🎯 En Popüler Komutlar

| Komut | Açıklama | Fish | Bash |
|-------|----------|------|------|
| **Dashboard** | Web arayüzü | `./run_dashboard.fish` | `python run_advanced_bot.py --mode dashboard` |
| **Güvenli Test** | 3 test işlemi | `venv/bin/python trading_bot.py --strategy trend --test-run 3` | `python trading_bot.py --strategy trend --test-run 3` |
| **Bot Menüsü** | Tüm seçenekler | `./run_bot.fish` | - |
| **Sistem Test** | Tam kontrol | `venv/bin/python test_full_system.py` | `python test_full_system.py` |

## 🛡️ Güvenlik

**✅ GÜVENLİ (Başlangıç):**
- Test modu aktif (TEST_MODE=True)
- API anahtarı gerekmez
- Gerçek para riski YOK
- Tüm işlemler simüle

**⚠️ DİKKAT (İleri Düzey):**
- Gerçek mod (TEST_MODE=False)
- Gerçek API anahtarı gerekli
- Gerçek para riski VAR
- Küçük miktarlarla başlayın

## 🎮 Dashboard Özellikleri

Web arayüzünde (http://localhost:8501):

- **📊 Canlı Grafikler** - BTC, ETH fiyat takibi
- **🧠 AI Tahminler** - LSTM fiyat tahmini
- **🎯 Çoklu Analiz** - 5+ coin aynı anda
- **📈 Stratejiler** - Trend, Scalping, AI, Fibonacci
- **⚠️ Risk Monitor** - Günlük P&L, limitler
- **📋 İşlem Geçmişi** - Tüm sinyaller

## 🚨 Sorun Giderme

### Fish Shell Sorunu
```fish
bash  # Bash'e geç
source venv/bin/activate
python run_advanced_bot.py --mode dashboard
```

### Streamlit Hatası
```bash
venv/bin/python -m pip install streamlit plotly
```

### API Key Invalid
- Test modunda çalışıyor musunuz? (Güvenli)
- .env dosyasında TEST_MODE=True var mı?

### Port 8501 Kullanımda
```bash
# Mevcut dashboard'u kapat
pkill -f streamlit
```

## 💡 Pro İpuçları

1. **İlk Kez:** Test modu + Dashboard
2. **Öğrenme:** Farklı stratejileri dene
3. **Analiz:** Backtesting ile performans ölç
4. **İleri:** ML model eğit
5. **Gerçek:** Küçük miktarlarla başla

## 📞 Yardım

- `python trading_bot.py --help` - Komut yardımı
- `python test_full_system.py` - Sistem durumu
- `logs/` klasörü - Detaylı loglar
- `README.md` - Tam dokümantasyon

---

🎉 **Bot hazır! Dashboard açın ve keşfetmeye başlayın!**

**En hızlı başlangıç:** `./run_dashboard.fish` → http://localhost:8501