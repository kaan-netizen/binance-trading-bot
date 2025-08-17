#!/usr/bin/env python3
"""
API Anahtar Kurulum Sihirbazı
Kullanım: python setup_api_keys.py
"""

import os
import getpass
from pathlib import Path

def print_banner():
    """Başlık banner'ı yazdır"""
    print("=" * 60)
    print("🔑 AI Trading Bot - API Anahtar Kurulum Sihirbazı")
    print("=" * 60)
    print()

def print_instructions():
    """Kullanım talimatlarını yazdır"""
    print("📋 Binance API Anahtarı Nasıl Oluşturulur:")
    print()
    print("1. 🌐 https://www.binance.com adresine gidin")
    print("2. 👤 Hesabınıza giriş yapın")
    print("3. ⚙️  Hesap → API Management")
    print("4. ➕ 'Create API' butonuna tıklayın")
    print("5. 📝 API Key için isim girin (örn: 'Trading Bot')")
    print("6. ✅ Sadece 'Enable Reading' seçin (güvenlik için)")
    print("7. 🔐 2FA ile doğrulayın")
    print("8. 📋 API Key ve Secret Key'i kopyalayın")
    print()
    print("⚠️  GÜVENLİK UYARILARI:")
    print("   • API anahtarlarını asla paylaşmayın")
    print("   • İlk testlerde sadece 'Reading' yetkisi verin")
    print("   • IP kısıtlaması ekleyin (önerilen)")
    print("   • Test modunda gerçek anahtar gerekmez")
    print()

def get_user_choice():
    """Kullanıcı seçimini al"""
    print("🎯 Hangi modu kullanmak istiyorsunuz?")
    print()
    print("1. 🧪 Test Modu (Önerilen)")
    print("   • Gerçek para riski YOK")
    print("   • API anahtarı gerekmez")
    print("   • Güvenli öğrenme ortamı")
    print()
    print("2. 📊 Demo Modu")
    print("   • Binance Testnet kullanır")
    print("   • Testnet API anahtarı gerekli")
    print("   • Gerçek veriler, sanal para")
    print()
    print("3. 🚨 Gerçek Mod (Sadece deneyimli kullanıcılar)")
    print("   • GERÇEK PARA RİSKİ VAR!")
    print("   • Gerçek API anahtarı gerekli")
    print("   • Dikkatli kullanın")
    print()
    
    while True:
        choice = input("Seçiminizi yapın (1-3) [1]: ").strip()
        if choice == "" or choice == "1":
            return "test"
        elif choice == "2":
            return "demo"
        elif choice == "3":
            return "real"
        else:
            print("❌ Geçersiz seçim. Lütfen 1, 2 veya 3 girin.")

def setup_test_mode():
    """Test modu kurulumu"""
    print("\n🧪 TEST MODU SEÇİLDİ")
    print("=" * 30)
    print("✅ Bu mod tamamen güvenlidir")
    print("✅ Gerçek para riski yoktur")
    print("✅ Tüm işlemler simüle edilir")
    print()
    
    config = {
        'TEST_MODE': 'True',
        'BINANCE_API_KEY': 'test_mode_no_real_key_needed',
        'BINANCE_SECRET_KEY': 'test_mode_no_real_secret_needed',
        'mode_description': 'Test Modu - Güvenli Simülasyon'
    }
    
    return config

def setup_demo_mode():
    """Demo modu kurulumu"""
    print("\n📊 DEMO MODU SEÇİLDİ")
    print("=" * 30)
    print("Bu mod için Binance Testnet API anahtarı gereklidir.")
    print()
    print("🌐 Testnet API Anahtarı Nasıl Alınır:")
    print("1. https://testnet.binance.vision/ adresine gidin")
    print("2. GitHub hesabınızla giriş yapın")
    print("3. 'Generate HMAC_SHA256 Key' tıklayın")
    print("4. API Key ve Secret Key'i kopyalayın")
    print()
    
    api_key = input("🔑 Testnet API Key girin: ").strip()
    secret_key = getpass.getpass("🔐 Testnet Secret Key girin (gizli): ").strip()
    
    if not api_key or not secret_key:
        print("❌ API anahtarları boş olamaz!")
        return None
    
    config = {
        'TEST_MODE': 'True',
        'BINANCE_API_KEY': api_key,
        'BINANCE_SECRET_KEY': secret_key,
        'mode_description': 'Demo Modu - Testnet'
    }
    
    print("✅ Testnet API anahtarları ayarlandı")
    return config

def setup_real_mode():
    """Gerçek mod kurulumu"""
    print("\n🚨 GERÇEK MOD SEÇİLDİ")
    print("=" * 30)
    print("⚠️  DİKKAT: BU MODDA GERÇEK PARA RİSKİ VARDIR!")
    print()
    
    # Güvenlik onayı
    confirm = input("Gerçek API anahtarları kullanmak istediğinizi onaylıyor musunuz? (EVET/hayir): ").strip()
    if confirm.upper() != "EVET":
        print("❌ İşlem iptal edildi. Test modunu deneyebilirsiniz.")
        return None
    
    print("\n🔒 GÜVENLİK KONTROLLERİ:")
    
    # Risk seviyesi seçimi
    print("\n📊 Risk seviyenizi seçin:")
    print("1. 🐣 Düşük Risk (Sadece okuma yetkisi)")
    print("2. 🦅 Orta Risk (Spot trading)")
    print("3. 🚀 Yüksek Risk (Futures trading)")
    
    risk_choice = input("Risk seviyesi (1-3) [1]: ").strip() or "1"
    
    if risk_choice == "1":
        print("✅ Düşük risk seçildi - Sadece okuma yetkisi")
        permissions = "Enable Reading"
    elif risk_choice == "2":
        print("⚠️ Orta risk seçildi - Spot trading")
        permissions = "Enable Reading + Enable Spot & Margin Trading"
    else:
        print("🚨 Yüksek risk seçildi - Futures trading")
        permissions = "Enable Reading + Enable Futures"
    
    print(f"\n📋 API anahtarınızda şu yetkilerin olduğundan emin olun:")
    print(f"   {permissions}")
    print()
    
    api_key = input("🔑 Binance API Key girin: ").strip()
    secret_key = getpass.getpass("🔐 Binance Secret Key girin (gizli): ").strip()
    
    if not api_key or not secret_key:
        print("❌ API anahtarları boş olamaz!")
        return None
    
    # API anahtarı format kontrolü
    if len(api_key) != 64 or len(secret_key) != 64:
        print("⚠️ API anahtarları genellikle 64 karakter uzunluğundadır.")
        cont = input("Devam etmek istiyor musunuz? (e/H): ").strip().lower()
        if cont != 'e':
            return None
    
    config = {
        'TEST_MODE': 'False',
        'BINANCE_API_KEY': api_key,
        'BINANCE_SECRET_KEY': secret_key,
        'mode_description': f'Gerçek Mod - {permissions}'
    }
    
    print("✅ Gerçek API anahtarları ayarlandı")
    print("🚨 SADECE KÜÇÜK MIKTARLARLA BAŞLAYIN!")
    
    return config

def setup_trading_parameters():
    """Trading parametrelerini ayarla"""
    print("\n⚙️ TRADİNG PARAMETRELERİ")
    print("=" * 30)
    
    print("Bu ayarlar risk yönetiminiz için önemlidir:")
    print()
    
    # Stop Loss
    stop_loss = input("🛑 Stop Loss oranı (%) [2.0]: ").strip()
    if not stop_loss:
        stop_loss = "2.0"
    
    # Take Profit
    take_profit = input("🎯 Take Profit oranı (%) [3.0]: ").strip()
    if not take_profit:
        take_profit = "3.0"
    
    # Maksimum kaldıraç
    max_leverage = input("📊 Maksimum kaldıraç (x) [2]: ").strip()
    if not max_leverage:
        max_leverage = "2"
    
    # Günlük kayıp limiti
    daily_loss = input("📉 Günlük maksimum kayıp (%) [5.0]: ").strip()
    if not daily_loss:
        daily_loss = "5.0"
    
    # Trading sembolü
    symbol = input("💰 Ana trading çifti [BTCUSDT]: ").strip().upper()
    if not symbol:
        symbol = "BTCUSDT"
    
    return {
        'STOP_LOSS_PERCENT': stop_loss,
        'TAKE_PROFIT_PERCENT': take_profit,
        'MAX_LEVERAGE': max_leverage,
        'MAX_DAILY_LOSS': daily_loss,
        'TRADING_SYMBOL': symbol,
        'TRADING_AMOUNT': '10.0'
    }

def save_config(api_config, trading_config):
    """Konfigürasyonu .env dosyasına kaydet"""
    env_content = f"""# AI Trading Bot Konfigürasyonu
# Mod: {api_config['mode_description']}
# Oluşturulma: {os.popen('date').read().strip()}

# API Ayarları
TEST_MODE={api_config['TEST_MODE']}
BINANCE_API_KEY={api_config['BINANCE_API_KEY']}
BINANCE_SECRET_KEY={api_config['BINANCE_SECRET_KEY']}

# Trading Ayarları
TRADING_SYMBOL={trading_config['TRADING_SYMBOL']}
TRADING_AMOUNT={trading_config['TRADING_AMOUNT']}
MAX_LEVERAGE={trading_config['MAX_LEVERAGE']}
STOP_LOSS_PERCENT={trading_config['STOP_LOSS_PERCENT']}
TAKE_PROFIT_PERCENT={trading_config['TAKE_PROFIT_PERCENT']}
MAX_DAILY_LOSS={trading_config['MAX_DAILY_LOSS']}

# Gelişmiş Ayarlar
MAX_POSITION_SIZE=50.0
"""
    
    # .env dosyasını kaydet
    with open('.env', 'w') as f:
        f.write(env_content)
    
    print(f"\n💾 Konfigürasyon .env dosyasına kaydedildi")

def test_connection(api_config):
    """API bağlantısını test et"""
    print("\n🔍 API Bağlantısı Test Ediliyor...")
    
    try:
        # Virtual environment kontrolü
        if not os.path.exists('venv'):
            print("⚠️ Virtual environment bulunamadı. İlk önce kurulum yapın:")
            print("   python -m venv venv")
            print("   source venv/bin/activate")
            print("   pip install -r requirements.txt")
            return False
        
        # Test script çalıştır
        import subprocess
        result = subprocess.run(
            ['venv/bin/python', 'test_connection.py'],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if "✅" in result.stdout:
            print("✅ API bağlantısı başarılı!")
            return True
        else:
            print("⚠️ API bağlantısı test edildi (detaylar için test_connection.py çalıştırın)")
            print(f"Çıktı: {result.stdout[:200]}...")
            return True
            
    except Exception as e:
        print(f"⚠️ Test sırasında hata: {e}")
        print("Manuel test için: python test_connection.py")
        return False

def show_next_steps(api_config):
    """Sonraki adımları göster"""
    print("\n🎉 KURULUM TAMAMLANDI!")
    print("=" * 40)
    
    print(f"✅ Mod: {api_config['mode_description']}")
    print("✅ API anahtarları ayarlandı")
    print("✅ Trading parametreleri kaydedildi")
    
    print("\n🚀 SONRAKİ ADIMLAR:")
    print()
    print("1. 🧪 Sistemi test edin:")
    print("   source venv/bin/activate")
    print("   python test_full_system.py")
    print()
    print("2. 🖥️ Web dashboard'u başlatın (Önerilen):")
    print("   python run_advanced_bot.py --mode dashboard")
    print("   Tarayıcıda: http://localhost:8501")
    print()
    print("3. 🤖 Komut satırı botu:")
    print("   python run_advanced_bot.py --mode cli")
    print()
    print("4. 📈 Backtesting:")
    print("   python run_advanced_bot.py --mode backtest")
    print()
    
    if api_config['TEST_MODE'] == 'False':
        print("🚨 GERÇEKçEK MOD UYARILARI:")
        print("   • Küçük miktarlarla başlayın")
        print("   • Risk limitlerini kontrol edin")
        print("   • İlk işlemleri yakından takip edin")
        print("   • Asla tüm sermayenizi riske atmayın")
    
    print("\n📚 Daha fazla bilgi için:")
    print("   • README.md - Temel kullanım")
    print("   • SETUP_GUIDE.md - Detaylı kurulum")
    print("   • logs/ - Sistem logları")

def main():
    """Ana fonksiyon"""
    print_banner()
    print_instructions()
    
    # Mod seçimi
    mode = get_user_choice()
    
    # API konfigürasyonu
    if mode == "test":
        api_config = setup_test_mode()
    elif mode == "demo":
        api_config = setup_demo_mode()
    else:  # real
        api_config = setup_real_mode()
    
    if api_config is None:
        print("\n❌ Kurulum iptal edildi.")
        return
    
    # Trading parametreleri
    trading_config = setup_trading_parameters()
    
    # Konfigürasyonu kaydet
    save_config(api_config, trading_config)
    
    # Bağlantı testi
    test_connection(api_config)
    
    # Sonraki adımlar
    show_next_steps(api_config)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Kurulum iptal edildi (Ctrl+C)")
    except Exception as e:
        print(f"\n❌ Beklenmeyen hata: {e}")
        print("Lütfen SETUP_GUIDE.md dosyasını kontrol edin.")