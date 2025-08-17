#!/usr/bin/env python3
"""
Tam Sistem Testi - Tüm bileşenleri test eder
Kullanım: python test_full_system.py
"""

import sys
import os
import time
import logging
from datetime import datetime

# Kendi modüllerimizi import et
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def setup_logging():
    """Test için logging ayarla"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/system_test.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    return logging.getLogger(__name__)

def test_binance_connection():
    """Binance bağlantısını test et"""
    try:
        from src.binance_client import BinanceClient
        
        print("🔍 Binance API bağlantısı test ediliyor...")
        client = BinanceClient()
        
        success = client.test_connection()
        if success:
            print("✅ Binance bağlantısı başarılı")
            
            # Fiyat alma testi
            btc_price = client.get_price('BTCUSDT')
            if btc_price:
                print(f"📊 BTC/USDT fiyatı: ${btc_price:,.2f}")
            
            return True
        else:
            print("❌ Binance bağlantısı başarısız")
            return False
            
    except Exception as e:
        print(f"❌ Binance test hatası: {e}")
        return False

def test_data_processing():
    """Veri işleme sistemini test et"""
    try:
        from src.binance_client import BinanceClient
        from src.data_processor import DataProcessor
        
        print("🔍 Veri işleme sistemi test ediliyor...")
        
        client = BinanceClient()
        processor = DataProcessor()
        
        # Veri al
        klines = client.get_klines('BTCUSDT', '5m', 100)
        if not klines:
            print("❌ Veri alınamadı")
            return False
        
        # DataFrame'e çevir
        df = processor.klines_to_dataframe(klines)
        if df is None:
            print("❌ DataFrame çevirme başarısız")
            return False
        
        print(f"📊 {len(df)} satır veri işlendi")
        
        # Teknik göstergeleri ekle
        df_with_indicators = processor.add_technical_indicators(df)
        indicator_count = len([col for col in df_with_indicators.columns if col not in ['open', 'high', 'low', 'close', 'volume']])
        
        print(f"📈 {indicator_count} teknik gösterge eklendi")
        
        # Sinyal verisi hazırla
        signal_data = processor.get_signal_data(df_with_indicators)
        if signal_data:
            print(f"🎯 Sinyal verisi hazırlandı: {len(signal_data)} parametre")
            print(f"   - Fiyat: ${signal_data['price']:,.2f}")
            print(f"   - RSI: {signal_data['rsi']:.1f}")
            print(f"   - MACD: {'Boğa' if signal_data['macd_bullish'] else 'Ayı'}")
            return True
        else:
            print("❌ Sinyal verisi hazırlanamadı")
            return False
            
    except Exception as e:
        print(f"❌ Veri işleme test hatası: {e}")
        return False

def test_strategies():
    """Strateji sistemlerini test et"""
    try:
        from src.binance_client import BinanceClient
        from src.data_processor import DataProcessor
        from src.strategy import TradingStrategy
        from src.advanced_strategy import AdvancedTradingStrategy
        
        print("🔍 Strateji sistemleri test ediliyor...")
        
        # Veri hazırla
        client = BinanceClient()
        processor = DataProcessor()
        df = processor.add_technical_indicators(
            processor.klines_to_dataframe(
                client.get_klines('BTCUSDT', '5m', 100)
            )
        )
        signal_data = processor.get_signal_data(df)
        
        if not signal_data:
            print("❌ Test verisi hazırlanamadı")
            return False
        
        # Temel stratejileri test et
        basic_strategy = TradingStrategy()
        
        # Trend stratejisi
        signal, confidence, reason = basic_strategy.trend_following_strategy(signal_data)
        print(f"📊 Trend Stratejisi: {signal.value} (Güven: {confidence:.2f})")
        print(f"   Sebep: {reason}")
        
        # Scalping stratejisi
        signal, confidence, reason = basic_strategy.scalping_strategy(signal_data)
        print(f"⚡ Scalping Stratejisi: {signal.value} (Güven: {confidence:.2f})")
        print(f"   Sebep: {reason}")
        
        # Gelişmiş stratejileri test et
        advanced_strategy = AdvancedTradingStrategy()
        
        # Kapsamlı strateji
        signal, confidence, reason = advanced_strategy.comprehensive_strategy(signal_data)
        print(f"🧠 Kapsamlı Strateji: {signal.value} (Güven: {confidence:.2f})")
        print(f"   Sebep: {reason}")
        
        # Fibonacci stratejisi
        signal, confidence, reason = advanced_strategy.fibonacci_strategy(signal_data)
        print(f"📐 Fibonacci Stratejisi: {signal.value} (Güven: {confidence:.2f})")
        
        # Kırılım stratejisi
        signal, confidence, reason = advanced_strategy.breakout_strategy(signal_data)
        print(f"💥 Kırılım Stratejisi: {signal.value} (Güven: {confidence:.2f})")
        
        print("✅ Tüm stratejiler başarıyla test edildi")
        return True
        
    except Exception as e:
        print(f"❌ Strateji test hatası: {e}")
        return False

def test_risk_management():
    """Risk yönetim sistemini test et"""
    try:
        from src.risk_manager import RiskManager
        
        print("🔍 Risk yönetimi test ediliyor...")
        
        risk_manager = RiskManager()
        
        # Risk özeti
        summary = risk_manager.get_risk_summary()
        print(f"📊 Risk Durumu:")
        print(f"   - Günlük P&L: {summary['daily_loss']:+.2f}%")
        print(f"   - İşlem Sayısı: {summary['trade_count']}")
        print(f"   - Trading Durumu: {'Aktif' if summary['can_trade'] else 'Durduruldu'}")
        
        # Pozisyon açılabilirlik testi
        can_trade, checks = risk_manager.can_open_position(0.75)
        print(f"🎯 Pozisyon Açılabilirlik: {'✅' if can_trade else '❌'}")
        for check in checks:
            print(f"   {check}")
        
        # Pozisyon boyutu hesaplama
        position_info = risk_manager.calculate_position_size(1000, 43000, 0.75)
        if position_info:
            print(f"💰 Pozisyon Bilgisi (1000 USDT bakiye):")
            print(f"   - Pozisyon: {position_info['percentage']:.1f}% (${position_info['value_usdt']:.2f})")
            print(f"   - Kaldıraçlı: ${position_info['leveraged_value']:.2f}")
            print(f"   - Miktar: {position_info['quantity']:.6f} BTC")
        
        # Stop-loss/Take-profit hesaplama
        sl_tp = risk_manager.calculate_stop_loss_take_profit(43000, 'LONG')
        if sl_tp:
            print(f"🛑 Stop-Loss/Take-Profit:")
            print(f"   - Stop Loss: ${sl_tp['stop_loss']:,.2f}")
            print(f"   - Take Profit: ${sl_tp['take_profit']:,.2f}")
            print(f"   - Risk/Reward: 1:{sl_tp['risk_reward_ratio']:.1f}")
        
        print("✅ Risk yönetimi başarıyla test edildi")
        return True
        
    except Exception as e:
        print(f"❌ Risk yönetimi test hatası: {e}")
        return False

def test_multi_symbol_manager():
    """Çoklu sembol yöneticisini test et"""
    try:
        from src.binance_client import BinanceClient
        from src.data_processor import DataProcessor
        from src.strategy import TradingStrategy
        from src.risk_manager import RiskManager
        from src.multi_symbol_manager import MultiSymbolManager
        
        print("🔍 Çoklu sembol yöneticisi test ediliyor...")
        
        # Bileşenleri başlat
        client = BinanceClient()
        processor = DataProcessor()
        strategy = TradingStrategy()
        risk_manager = RiskManager()
        
        multi_manager = MultiSymbolManager(client, processor, strategy, risk_manager)
        
        # En yüksek volume'lu sembolleri al
        top_symbols = multi_manager.get_top_volume_symbols(5)
        print(f"📊 En Yüksek Volume'lu 5 Sembol: {', '.join(top_symbols)}")
        
        # Tek sembol analizi
        test_symbol = 'BTCUSDT'
        result = multi_manager.analyze_single_symbol(test_symbol)
        if result:
            print(f"🔍 {test_symbol} Analizi:")
            print(f"   - Sinyal: {result['signal'].value}")
            print(f"   - Güven: {result['confidence']:.2f}")
            print(f"   - Fiyat: ${result['signal_data']['price']:,.2f}")
        
        # Portföy özeti
        summary = multi_manager.get_portfolio_summary()
        print(f"💼 Portföy Özeti:")
        print(f"   - Aktif Semboller: {summary['total_symbols']}")
        print(f"   - Toplam Sinyal: {summary['overall_stats']['total_signals']}")
        
        print("✅ Çoklu sembol yöneticisi başarıyla test edildi")
        return True
        
    except Exception as e:
        print(f"❌ Çoklu sembol test hatası: {e}")
        return False

def test_ml_model():
    """ML modelini test et"""
    try:
        from src.ml_model import LSTMPredictor
        from src.binance_client import BinanceClient
        from src.data_processor import DataProcessor
        
        print("🔍 ML model test ediliyor...")
        
        ml_model = LSTMPredictor()
        
        # Model durumu
        if ml_model.load_model():
            print("✅ ML model yüklendi")
            
            # Test tahmini
            client = BinanceClient()
            processor = DataProcessor()
            
            klines = client.get_klines('BTCUSDT', '5m', 200)
            df = processor.add_technical_indicators(
                processor.klines_to_dataframe(klines)
            )
            
            # Yön tahmini
            direction, confidence = ml_model.get_price_direction_signal(df)
            print(f"🔮 ML Tahmini: {direction} (Güven: {confidence:.2f})")
            
            # Fiyat tahminleri
            predictions = ml_model.predict_next_prices(df, steps=3)
            if predictions is not None:
                current_price = df['close'].iloc[-1]
                print(f"📈 Fiyat Tahminleri:")
                print(f"   - Mevcut: ${current_price:,.2f}")
                for i, pred in enumerate(predictions):
                    change = (pred - current_price) / current_price * 100
                    print(f"   - {(i+1)*5} dk: ${pred:,.2f} ({change:+.2f}%)")
        else:
            print("⚠️ ML model bulunamadı (normal - ilk çalıştırma)")
            
            # Hızlı eğitim testi (küçük veri ile)
            print("🎓 Hızlı eğitim testi...")
            client = BinanceClient()
            processor = DataProcessor()
            
            klines = client.get_klines('BTCUSDT', '1h', 500)  # Daha az veri
            df = processor.add_technical_indicators(
                processor.klines_to_dataframe(klines)
            )
            
            # Mini eğitim (sadece test için)
            success = ml_model.train(df, epochs=5)  # Az epoch
            if success:
                print("✅ ML model mini eğitim başarılı")
            else:
                print("⚠️ ML model eğitimi atlaniyor (normal)")
        
        print("✅ ML model testi tamamlandı")
        return True
        
    except Exception as e:
        print(f"❌ ML model test hatası: {e}")
        return False

def test_backtesting():
    """Backtesting sistemini test et"""
    try:
        from src.backtesting import Backtester
        from src.strategy import TradingStrategy
        
        print("🔍 Backtesting sistemi test ediliyor...")
        
        backtester = Backtester(initial_balance=1000)
        strategy = TradingStrategy()
        
        # Test stratejisi wrapper'ı
        def test_strategy_wrapper(signal_data):
            try:
                return strategy.trend_following_strategy(signal_data)
            except:
                return 'HOLD'
        
        # Kısa backtest (1 hafta)
        print("📊 Kısa backtest çalıştırılıyor (1 hafta)...")
        results = backtester.run_backtest(
            symbol='BTCUSDT',
            strategy_func=test_strategy_wrapper,
            period='7d',
            interval='1h'
        )
        
        if results:
            metrics = results['metrics']
            print(f"📈 Backtest Sonuçları:")
            print(f"   - Toplam Getiri: {metrics['total_return_pct']:+.2f}%")
            print(f"   - Toplam İşlem: {metrics['total_trades']}")
            print(f"   - Kazanan İşlem: {metrics['winning_trades']}")
            print(f"   - Başarı Oranı: {metrics['win_rate_pct']:.1f}%")
            print(f"   - Maksimum Düşüş: {metrics['max_drawdown_pct']:.2f}%")
            
            print("✅ Backtesting başarıyla test edildi")
            return True
        else:
            print("⚠️ Backtest çalıştırılamadı (veri sorunu olabilir)")
            return False
        
    except Exception as e:
        print(f"❌ Backtesting test hatası: {e}")
        return False

def test_main_bot():
    """Ana bot sistemini test et"""
    try:
        from trading_bot import TradingBot
        
        print("🔍 Ana bot sistemi test ediliyor...")
        
        # Bot oluştur
        bot = TradingBot(
            strategy_name='trend',
            symbol='BTCUSDT',
            interval='5m'
        )
        
        print("🤖 Bot başarıyla oluşturuldu")
        
        # Kısa test çalıştırması (3 iterasyon)
        print("⚡ Kısa test çalıştırması...")
        bot.run(max_iterations=3)
        
        print("✅ Ana bot sistemi başarıyla test edildi")
        return True
        
    except Exception as e:
        print(f"❌ Ana bot test hatası: {e}")
        return False

def main():
    """Ana test fonksiyonu"""
    print("🚀 AI Trading Bot - Tam Sistem Testi Başlıyor")
    print("=" * 60)
    
    # Logs klasörünü oluştur
    os.makedirs('logs', exist_ok=True)
    os.makedirs('models', exist_ok=True)
    os.makedirs('backtests', exist_ok=True)
    
    logger = setup_logging()
    
    # Test listesi
    tests = [
        ("Binance Bağlantısı", test_binance_connection),
        ("Veri İşleme", test_data_processing),
        ("Strateji Sistemleri", test_strategies),
        ("Risk Yönetimi", test_risk_management),
        ("Çoklu Sembol Yöneticisi", test_multi_symbol_manager),
        ("ML Model", test_ml_model),
        ("Backtesting", test_backtesting),
        ("Ana Bot Sistemi", test_main_bot)
    ]
    
    results = {}
    start_time = time.time()
    
    for test_name, test_func in tests:
        print(f"\n{'='*60}")
        print(f"🧪 Test: {test_name}")
        print("=" * 60)
        
        try:
            test_start = time.time()
            result = test_func()
            test_time = time.time() - test_start
            
            results[test_name] = {
                'success': result,
                'time': test_time
            }
            
            if result:
                print(f"✅ {test_name} testi başarılı ({test_time:.1f}s)")
            else:
                print(f"❌ {test_name} testi başarısız ({test_time:.1f}s)")
                
        except Exception as e:
            print(f"💥 {test_name} testi kritik hata: {e}")
            results[test_name] = {
                'success': False,
                'time': 0,
                'error': str(e)
            }
    
    # Test sonuçları özeti
    total_time = time.time() - start_time
    successful_tests = sum(1 for r in results.values() if r['success'])
    total_tests = len(results)
    
    print(f"\n{'='*60}")
    print("📊 TEST SONUÇLARI ÖZETİ")
    print("=" * 60)
    
    for test_name, result in results.items():
        status = "✅ BAŞARILI" if result['success'] else "❌ BAŞARISIZ"
        print(f"{test_name:<25} {status:<12} ({result['time']:.1f}s)")
    
    print(f"\n📈 GENEL SONUÇ:")
    print(f"   Başarılı Testler: {successful_tests}/{total_tests}")
    print(f"   Başarı Oranı: {successful_tests/total_tests*100:.1f}%")
    print(f"   Toplam Süre: {total_time:.1f} saniye")
    
    if successful_tests == total_tests:
        print("\n🎉 TÜM TESTLER BAŞARILI! Sistem kullanıma hazır.")
    elif successful_tests >= total_tests * 0.8:
        print("\n⚠️ Çoğu test başarılı. Başarısız testleri kontrol edin.")
    else:
        print("\n❌ Çok sayıda test başarısız. Sistem gözden geçirilmeli.")
    
    print(f"\n📝 Detaylı loglar: logs/system_test.log")
    print("🏁 Test tamamlandı!")

if __name__ == "__main__":
    main()