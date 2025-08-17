#!/usr/bin/env python3
"""
ML Model Özelliklerini Test Et
Test eder: Model eğitimi, tahmin yapma, performans hesaplama
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.binance_client import BinanceClient
from src.data_processor import DataProcessor
from src.ml_model import LSTMPredictor
import logging

# Logging ayarla
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_ml_features():
    """ML model özelliklerini test et"""
    
    print("🧠 AI Trading Bot - ML Özellikleri Testi")
    print("=" * 50)
    
    try:
        # 1. Bileşenleri başlat
        print("\n1️⃣ Bileşenler başlatılıyor...")
        client = BinanceClient()
        data_processor = DataProcessor()
        ml_model = LSTMPredictor(sequence_length=60)
        
        # 2. Veri al
        print("\n2️⃣ Market verisi alınıyor...")
        symbol = "BTCUSDT"
        klines = client.get_klines(symbol, '5m', 1500)  # Yeterli veri
        print(f"   ✅ {len(klines)} adet 5m mum verisi alındı")
        
        # 3. Veriyi işle
        print("\n3️⃣ Veri işleniyor ve göstergeler hesaplanıyor...")
        df = data_processor.klines_to_dataframe(klines)
        df = data_processor.add_technical_indicators(df)
        print(f"   ✅ {len(df)} satır veri işlendi")
        print(f"   ✅ {len(df.columns)} sütun (gösterge) hesaplandı")
        
        # 4. Model bilgilerini kontrol et
        print("\n4️⃣ Model durumu kontrol ediliyor...")
        model_info = ml_model.get_model_info()
        print(f"   Model eğitilmiş mi: {model_info.get('is_trained', False)}")
        print(f"   Model dosyası var mı: {model_info.get('model_exists', False)}")
        
        # 5. Model eğitimi (eğer eğitilmemişse)
        if not (ml_model.is_trained or ml_model.load_model()):
            print("\n5️⃣ Model eğitiliyor... (Bu birkaç dakika sürebilir)")
            print("   🔄 Lütfen bekleyin...")
            
            success = ml_model.train(df, epochs=20, batch_size=32)
            
            if success:
                print("   ✅ Model başarıyla eğitildi!")
                
                # Model bilgilerini tekrar al
                model_info = ml_model.get_model_info()
                print(f"   📊 Model boyutu: {model_info.get('model_size_mb', 'N/A')} MB")
                print(f"   📈 Özellik sayısı: {model_info.get('feature_count', 'N/A')}")
            else:
                print("   ❌ Model eğitimi başarısız!")
                return False
        else:
            print("   ✅ Model zaten eğitilmiş, yüklendi")
        
        # 6. Tahmin yap
        print("\n6️⃣ Fiyat tahminleri yapılıyor...")
        predictions = ml_model.predict_next_prices(df, steps=5)
        
        if predictions is not None:
            current_price = df['close'].iloc[-1]
            print(f"   💰 Mevcut fiyat: ${current_price:,.2f}")
            print("   🔮 Tahminler:")
            
            for i, price in enumerate(predictions):
                change = (price - current_price) / current_price * 100
                print(f"   {i+1}. Periyod: ${price:,.2f} ({change:+.2f}%)")
        else:
            print("   ❌ Tahmin yapılamadı!")
            return False
        
        # 7. Yön sinyali
        print("\n7️⃣ Trend sinyali hesaplanıyor...")
        direction, confidence = ml_model.get_price_direction_signal(df)
        print(f"   🎯 Tahmin edilen yön: {direction}")
        print(f"   🎲 Güven seviyesi: {confidence:.2%}")
        
        # 8. Model performansı
        print("\n8️⃣ Model performansı hesaplanıyor...")
        accuracy = ml_model.get_prediction_accuracy(df, test_size=50)
        
        if accuracy:
            print(f"   📊 Yön doğruluğu: {accuracy['direction_accuracy']:.1%}")
            print(f"   📉 MAE (Ortalama Mutlak Hata): {accuracy['mae']:.6f}")
            print(f"   📉 RMSE (Kök Ortalama Kare Hata): {accuracy['rmse']:.6f}")
            print(f"   🔢 Test örnekleri: {accuracy['test_samples']}")
        else:
            print("   ⚠️ Performans hesaplanamadı")
        
        print("\n" + "=" * 50)
        print("🎉 ML Özellikleri Testi BAŞARILI!")
        print("✅ Tüm AI/ML fonksiyonları çalışıyor")
        print("✅ Dashboard ML sayfası kullanıma hazır")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Test hatası: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_ml_features()
    exit(0 if success else 1)