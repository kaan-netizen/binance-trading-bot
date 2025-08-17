#!/usr/bin/env python3
"""
Gelişmiş AI Trading Bot - Tüm özelliklerle
Kullanım: python run_advanced_bot.py [--mode dashboard|cli|backtest]
"""

import os
import sys
import argparse
import logging
from datetime import datetime

# Kendi modüllerimizi import et
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def setup_logging():
    """Logging ayarla"""
    os.makedirs('logs', exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(f'logs/advanced_bot_{datetime.now().strftime("%Y%m%d")}.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )

def run_dashboard():
    """Streamlit dashboard çalıştır"""
    try:
        import subprocess
        print("🚀 Streamlit Dashboard başlatılıyor...")
        print("📱 Tarayıcınızda http://localhost:8501 adresini açın")
        print("🛑 Durdurmak için Ctrl+C basın")
        
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "dashboard.py",
            "--server.port", "8501",
            "--server.address", "localhost"
        ])
        
    except KeyboardInterrupt:
        print("\n🛑 Dashboard kapatıldı")
    except Exception as e:
        print(f"❌ Dashboard hatası: {e}")

def run_cli_bot():
    """Komut satırı bot çalıştır"""
    try:
        from trading_bot import TradingBot
        from src.multi_symbol_manager import MultiSymbolManager
        from src.binance_client import BinanceClient
        from src.data_processor import DataProcessor
        from src.strategy import TradingStrategy
        from src.advanced_strategy import AdvancedTradingStrategy
        from src.risk_manager import RiskManager
        
        print("🤖 Gelişmiş AI Trading Bot başlatılıyor...")
        
        # Strategi seçimi
        print("\n📊 Mevcut stratejiler:")
        print("1. Trend Following (Klasik)")
        print("2. Scalping (Hızlı)")
        print("3. Comprehensive (Kapsamlı - YENİ)")
        print("4. Fibonacci (Fibonacci seviyeleri)")
        print("5. Breakout (Kırılım stratejisi)")
        print("6. Multi-Symbol (Çoklu sembol)")
        
        choice = input("\n🎯 Strateji seçin (1-6) [3]: ").strip() or "3"
        
        if choice == "6":
            # Çoklu sembol modu
            run_multi_symbol_mode()
        else:
            # Tek sembol modu
            strategy_map = {
                "1": "trend",
                "2": "scalping", 
                "3": "comprehensive",
                "4": "fibonacci",
                "5": "breakout"
            }
            
            strategy_name = strategy_map.get(choice, "comprehensive")
            
            # Sembol seçimi
            symbols = ["BTCUSDT", "ETHUSDT", "ADAUSDT", "DOTUSDT", "LINKUSDT"]
            print(f"\n💰 Mevcut semboller: {', '.join(symbols)}")
            symbol = input("💰 Sembol seçin [BTCUSDT]: ").strip().upper() or "BTCUSDT"
            
            # Interval seçimi
            intervals = ["1m", "5m", "15m", "1h"]
            print(f"\n⏰ Mevcut intervallar: {', '.join(intervals)}")
            interval = input("⏰ Interval seçin [5m]: ").strip() or "5m"
            
            # Bot başlat
            if strategy_name in ["comprehensive", "fibonacci", "breakout"]:
                run_advanced_single_bot(symbol, strategy_name, interval)
            else:
                run_classic_bot(symbol, strategy_name, interval)
        
    except KeyboardInterrupt:
        print("\n🛑 Bot durduruldu")
    except Exception as e:
        print(f"❌ Bot hatası: {e}")

def run_classic_bot(symbol, strategy_name, interval):
    """Klasik bot çalıştır"""
    from trading_bot import TradingBot
    
    print(f"\n🚀 Klasik bot başlatılıyor...")
    print(f"📊 Strateji: {strategy_name}")
    print(f"💰 Sembol: {symbol}")
    print(f"⏰ Interval: {interval}")
    
    bot = TradingBot(
        strategy_name=strategy_name,
        symbol=symbol,
        interval=interval
    )
    
    bot.run()

def run_advanced_single_bot(symbol, strategy_name, interval):
    """Gelişmiş tek sembol bot"""
    from src.binance_client import BinanceClient
    from src.data_processor import DataProcessor
    from src.advanced_strategy import AdvancedTradingStrategy
    from src.risk_manager import RiskManager
    import time
    
    print(f"\n🚀 Gelişmiş bot başlatılıyor...")
    print(f"🧠 Strateji: {strategy_name}")
    print(f"💰 Sembol: {symbol}")
    print(f"⏰ Interval: {interval}")
    
    # Bileşenleri başlat
    client = BinanceClient()
    processor = DataProcessor()
    strategy = AdvancedTradingStrategy()
    risk_manager = RiskManager()
    
    if not client.test_connection():
        print("❌ Binance bağlantısı başarısız")
        return
    
    iteration = 0
    
    try:
        while True:
            iteration += 1
            print(f"\n{'='*60}")
            print(f"🔄 İterasyon #{iteration} - {datetime.now().strftime('%H:%M:%S')}")
            print("=" * 60)
            
            # Market verilerini al
            klines = client.get_klines(symbol, interval, 100)
            if not klines:
                print("❌ Market verisi alınamadı")
                time.sleep(30)
                continue
            
            # Veriyi işle
            df = processor.klines_to_dataframe(klines)
            df = processor.add_technical_indicators(df)
            signal_data = processor.get_signal_data(df)
            
            if not signal_data:
                print("❌ Sinyal verisi hazırlanamadı")
                time.sleep(30)
                continue
            
            # Strateji analizi
            if strategy_name == "comprehensive":
                signal, confidence, reason = strategy.comprehensive_strategy(signal_data)
            elif strategy_name == "fibonacci":
                signal, confidence, reason = strategy.fibonacci_strategy(signal_data)
            elif strategy_name == "breakout":
                signal, confidence, reason = strategy.breakout_strategy(signal_data)
            
            # Durum yazdır
            print(f"💰 {symbol}: ${signal_data['price']:,.2f} ({signal_data['price_change']:+.2f}%)")
            print(f"🎯 Sinyal: {signal.value} (Güven: {confidence:.2f})")
            print(f"💡 Sebep: {reason}")
            
            # Risk analizi
            can_trade, risk_checks = risk_manager.can_open_position(confidence)
            print(f"\n⚠️ Risk Durumu: {'✅ İşlem yapılabilir' if can_trade else '❌ İşlem engellendi'}")
            
            # Detaylı teknik analiz
            print(f"\n📊 Teknik Göstergeler:")
            print(f"   RSI: {signal_data['rsi']:.1f}")
            print(f"   MACD: {'🟢 Boğa' if signal_data['macd_bullish'] else '🔴 Ayı'}")
            print(f"   Trend Gücü: {signal_data.get('trend_strength', 0)}/100")
            print(f"   Volatilite: {signal_data.get('volatility_score', 0):.1f}")
            print(f"   Volume Oranı: {signal_data.get('volume_ratio', 1):.2f}")
            
            if signal.value != 'HOLD' and can_trade:
                print(f"\n🎯 İŞLEM ÖNERİSİ: {signal.value}")
                
                if confidence > 0.8:
                    print("💪 Yüksek güvenli sinyal!")
                elif confidence > 0.65:
                    print("⚖️ Orta güvenli sinyal")
                else:
                    print("⚠️ Düşük güvenli sinyal")
            
            # Bekleme
            sleep_time = 60 if interval == '1m' else 300
            print(f"\n⏱️ {sleep_time} saniye bekleniyor...")
            time.sleep(sleep_time)
            
    except KeyboardInterrupt:
        print("\n🛑 Bot durduruldu")

def run_multi_symbol_mode():
    """Çoklu sembol modu"""
    from src.binance_client import BinanceClient
    from src.data_processor import DataProcessor
    from src.strategy import TradingStrategy
    from src.risk_manager import RiskManager
    from src.multi_symbol_manager import MultiSymbolManager
    import time
    
    print(f"\n🚀 Çoklu sembol modu başlatılıyor...")
    
    # Bileşenleri başlat
    client = BinanceClient()
    processor = DataProcessor()
    strategy = TradingStrategy()
    risk_manager = RiskManager()
    
    multi_manager = MultiSymbolManager(client, processor, strategy, risk_manager)
    
    if not client.test_connection():
        print("❌ Binance bağlantısı başarısız")
        return
    
    # Otomatik sembol seçimi
    print("🔍 En iyi semboller seçiliyor...")
    selected_symbols = multi_manager.auto_select_symbols(5)
    print(f"✅ Seçilen semboller: {', '.join(selected_symbols)}")
    
    iteration = 0
    
    try:
        while True:
            iteration += 1
            print(f"\n{'='*80}")
            print(f"🔄 Çoklu Analiz #{iteration} - {datetime.now().strftime('%H:%M:%S')}")
            print("=" * 80)
            
            # Tüm sembolleri analiz et
            results = multi_manager.analyze_all_symbols('trend')
            
            if results:
                # En iyi sinyalleri bul
                best_signals = multi_manager.get_best_signals(results, min_confidence=0.6)
                
                if best_signals:
                    print(f"🏆 EN İYİ SİNYALLER (Toplam: {len(best_signals)}):")
                    
                    for i, signal in enumerate(best_signals[:3], 1):
                        print(f"\n{i}. {signal['symbol']}")
                        print(f"   💰 Fiyat: ${signal['price']:,.2f}")
                        print(f"   🎯 Sinyal: {signal['signal']} (Güven: {signal['confidence']:.2f})")
                        print(f"   💡 Sebep: {signal['reason']}")
                else:
                    print("📊 Güçlü sinyal bulunamadı")
                
                # Portföy özeti
                portfolio = multi_manager.get_portfolio_summary()
                print(f"\n💼 PORTFÖY ÖZETİ:")
                print(f"   Aktif Semboller: {portfolio['total_symbols']}")
                print(f"   Toplam Sinyal: {portfolio['overall_stats']['total_signals']}")
                print(f"   Başarı Oranı: {portfolio['overall_stats']['success_rate']*100:.1f}%")
                
                # Tablo formatında sonuçlar
                print(f"\n📊 TÜM SEMBOL DURUMU:")
                print(f"{'Sembol':<12} {'Fiyat':<12} {'Sinyal':<8} {'Güven':<8} {'RSI':<6}")
                print("-" * 50)
                
                for symbol, result in results.items():
                    price = result['signal_data']['price']
                    signal = result['signal'].value
                    confidence = result['confidence']
                    rsi = result['signal_data']['rsi']
                    
                    print(f"{symbol:<12} ${price:<11,.2f} {signal:<8} {confidence:<7.2f} {rsi:<6.1f}")
            
            # 5 dakika bekle
            print(f"\n⏱️ 5 dakika bekleniyor...")
            time.sleep(300)
            
    except KeyboardInterrupt:
        print("\n🛑 Çoklu sembol bot durduruldu")

def run_backtest():
    """Backtest modu"""
    try:
        from src.backtesting import Backtester
        from src.strategy import TradingStrategy
        from src.advanced_strategy import AdvancedTradingStrategy
        
        print("📈 Backtest modu başlatılıyor...")
        
        # Parametreler
        symbol = input("💰 Test sembolü [BTCUSDT]: ").strip().upper() or "BTCUSDT"
        period = input("📅 Test periyodu [1mo]: ").strip() or "1mo"
        
        print("\n📊 Mevcut stratejiler:")
        print("1. Trend Following")
        print("2. Scalping")
        print("3. Comprehensive (Kapsamlı)")
        
        choice = input("🎯 Strateji seçin (1-3) [1]: ").strip() or "1"
        
        # Strateji hazırla
        if choice == "3":
            strategy = AdvancedTradingStrategy()
            strategy_func = strategy.comprehensive_strategy
            strategy_name = "Comprehensive"
        elif choice == "2":
            strategy = TradingStrategy()
            strategy_func = strategy.scalping_strategy
            strategy_name = "Scalping"
        else:
            strategy = TradingStrategy()
            strategy_func = strategy.trend_following_strategy
            strategy_name = "Trend Following"
        
        # Strategy wrapper
        def strategy_wrapper(signal_data):
            try:
                return strategy_func(signal_data)
            except:
                from src.strategy import SignalType
                return SignalType.HOLD, 0.0, "Hata"
        
        # Backtest çalıştır
        print(f"\n🔍 {strategy_name} stratejisi ile {symbol} backtesti başlatılıyor...")
        print(f"📅 Periyod: {period}")
        
        backtester = Backtester(initial_balance=1000)
        results = backtester.run_backtest(
            symbol=symbol,
            strategy_func=strategy_wrapper,
            period=period,
            interval="1h"
        )
        
        if results:
            metrics = results['metrics']
            
            print(f"\n📊 BACKTEST SONUÇLARI:")
            print("=" * 50)
            print(f"Başlangıç Bakiyesi: ${metrics['initial_balance']:,.2f}")
            print(f"Final Bakiyesi: ${metrics['final_balance']:,.2f}")
            print(f"Toplam Getiri: {metrics['total_return_pct']:+.2f}%")
            print(f"Toplam İşlem: {metrics['total_trades']}")
            print(f"Kazanan İşlem: {metrics['winning_trades']}")
            print(f"Kaybeden İşlem: {metrics['losing_trades']}")
            print(f"Başarı Oranı: {metrics['win_rate_pct']:.1f}%")
            print(f"Ortalama Kazanç: ${metrics['average_win']:,.2f}")
            print(f"Ortalama Kayıp: ${metrics['average_loss']:,.2f}")
            print(f"Profit Factor: {metrics['profit_factor']:.2f}")
            print(f"Max Drawdown: {metrics['max_drawdown_pct']:.2f}%")
            print(f"Sharpe Ratio: {metrics['sharpe_ratio']:.2f}")
            print(f"Toplam Komisyon: ${metrics['total_commission']:,.2f}")
            
            # Sonuçları kaydet
            filename = backtester.save_results(results)
            if filename:
                print(f"\n💾 Sonuçlar kaydedildi: {filename}")
            
        else:
            print("❌ Backtest başarısız")
        
    except Exception as e:
        print(f"❌ Backtest hatası: {e}")

def main():
    """Ana fonksiyon"""
    parser = argparse.ArgumentParser(description='Gelişmiş AI Trading Bot')
    parser.add_argument('--mode', choices=['dashboard', 'cli', 'backtest'], 
                       default='cli', help='Çalışma modu')
    
    args = parser.parse_args()
    
    # Gerekli klasörleri oluştur
    for folder in ['logs', 'models', 'config', 'data', 'backtests']:
        os.makedirs(folder, exist_ok=True)
    
    setup_logging()
    
    print("🤖 AI Trading Bot - Gelişmiş Sürüm")
    print("=" * 50)
    
    if args.mode == 'dashboard':
        run_dashboard()
    elif args.mode == 'backtest':
        run_backtest()
    else:
        run_cli_bot()

if __name__ == "__main__":
    main()