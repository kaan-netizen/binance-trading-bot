#!/usr/bin/env python3
"""
Binance API bağlantısını test eden script
Kullanım: python test_connection.py
"""

from src.binance_client import BinanceClient

def main():
    print("🔍 Binance API bağlantısı test ediliyor...")
    
    try:
        client = BinanceClient()
        success = client.test_connection()
        
        if success:
            print("\n📊 Örnek veri testi:")
            btc_price = client.get_price('BTCUSDT')
            if btc_price:
                print(f"BTC/USDT fiyatı: ${btc_price:,.2f}")
            
            print("\n📈 Mum verisi testi:")
            klines = client.get_klines('BTCUSDT', '1m', 5)
            if klines:
                print(f"Son 5 dakikalık veri alındı: {len(klines)} mum")
                latest = klines[-1]
                print(f"Son kapanış fiyatı: ${float(latest[4]):,.2f}")
        
    except Exception as e:
        print(f"❌ Test başarısız: {e}")
        print("\n💡 Çözüm önerileri:")
        print("1. .env dosyasını .env.example'dan kopyalayın")
        print("2. API anahtarlarınızı .env dosyasına girin")
        print("3. Binance hesabınızda API anahtarı oluşturun")

if __name__ == "__main__":
    main()