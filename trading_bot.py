#!/usr/bin/env python3
"""
AI Trading Bot - Binance Kripto Para Trading Botu
Kullanım: python trading_bot.py [--strategy trend|scalping] [--symbol BTCUSDT]
"""

import os
import sys
import time
import logging
import argparse
from datetime import datetime
from dotenv import load_dotenv

# Kendi modüllerimizi import et
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from src.binance_client import BinanceClient
from src.data_processor import DataProcessor
from src.strategy import TradingStrategy, SignalType
from src.risk_manager import RiskManager

class TradingBot:
    def __init__(self, strategy_name='trend', symbol='BTCUSDT', interval='5m'):
        load_dotenv()
        
        # Logging ayarla
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/trading_bot.log'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # Modülleri başlat
        self.client = BinanceClient()
        self.data_processor = DataProcessor()
        self.strategy = TradingStrategy()
        self.risk_manager = RiskManager()
        
        # Bot ayarları
        self.symbol = symbol
        self.interval = interval
        self.strategy_name = strategy_name
        self.test_mode = os.getenv('TEST_MODE', 'True').lower() == 'true'
        
        # İstatistikler
        self.stats = {
            'total_signals': 0,
            'buy_signals': 0,
            'sell_signals': 0,
            'hold_signals': 0,
            'successful_trades': 0,
            'failed_trades': 0
        }
        
        self.logger.info(f"🤖 Trading Bot başlatıldı")
        self.logger.info(f"📊 Strateji: {strategy_name}")
        self.logger.info(f"💰 Sembol: {symbol}")
        self.logger.info(f"⏰ Interval: {interval}")
        self.logger.info(f"🧪 Test Modu: {'Açık' if self.test_mode else 'KAPALI - GERÇEK İŞLEMLER!'}")
    
    def get_market_data(self):
        """Piyasa verilerini al ve işle"""
        try:
            # Son 100 mum verisini al
            klines = self.client.get_klines(self.symbol, self.interval, 100)
            if not klines:
                self.logger.error("Piyasa verisi alınamadı")
                return None
            
            # DataFrame'e çevir ve teknik göstergeleri ekle
            df = self.data_processor.klines_to_dataframe(klines)
            if df is None:
                return None
            
            df = self.data_processor.add_technical_indicators(df)
            signal_data = self.data_processor.get_signal_data(df)
            
            return signal_data
            
        except Exception as e:
            self.logger.error(f"Market data alma hatası: {e}")
            return None
    
    def analyze_signal(self, signal_data):
        """Sinyal analizi yap"""
        try:
            if self.strategy_name == 'scalping':
                signal, confidence, reason = self.strategy.scalping_strategy(signal_data)
            else:
                signal, confidence, reason = self.strategy.trend_following_strategy(signal_data)
            
            self.stats['total_signals'] += 1
            
            if signal == SignalType.BUY:
                self.stats['buy_signals'] += 1
            elif signal == SignalType.SELL:
                self.stats['sell_signals'] += 1
            else:
                self.stats['hold_signals'] += 1
            
            return signal, confidence, reason
            
        except Exception as e:
            self.logger.error(f"Sinyal analizi hatası: {e}")
            return SignalType.HOLD, 0.0, f"Hata: {e}"
    
    def execute_trade(self, signal, confidence, signal_data):
        """İşlem gerçekleştir (test modunda sadece log)"""
        try:
            current_price = signal_data['price']
            
            # Risk kontrolü
            can_trade, risk_checks = self.risk_manager.can_open_position(confidence)
            
            if not can_trade:
                self.logger.warning("❌ Risk kontrolü başarısız:")
                for check in risk_checks:
                    self.logger.warning(f"   {check}")
                return False
            
            # Pozisyon boyutunu hesapla (örnek bakiye: 1000 USDT)
            example_balance = 1000.0
            position_info = self.risk_manager.calculate_position_size(
                example_balance, current_price, confidence
            )
            
            # Stop-loss ve take-profit hesapla
            position_type = 'LONG' if signal == SignalType.BUY else 'SHORT'
            sl_tp = self.risk_manager.calculate_stop_loss_take_profit(current_price, position_type)
            
            if self.test_mode:
                self.logger.info(f"🧪 TEST MOD - İŞLEM SİMÜLE EDİLDİ:")
                self.logger.info(f"   💹 Sinyal: {signal.value}")
                self.logger.info(f"   💵 Fiyat: ${current_price:,.2f}")
                self.logger.info(f"   🎯 Güven: {confidence:.2f}")
                self.logger.info(f"   📦 Pozisyon: {position_info['percentage']:.1f}% (~${position_info['value_usdt']:.2f})")
                self.logger.info(f"   🛑 Stop Loss: ${sl_tp['stop_loss']:,.2f}")
                self.logger.info(f"   🎯 Take Profit: ${sl_tp['take_profit']:,.2f}")
                self.logger.info(f"   ⚖️ Risk/Reward: 1:{sl_tp['risk_reward_ratio']:.1f}")
                
                # Simüle başarı/başarısızlık (gerçekte piyasa sonucuna bağlı)
                import random
                if random.random() > 0.4:  # %60 başarı oranı varsayımı
                    self.stats['successful_trades'] += 1
                    fake_pnl = random.uniform(0.5, 2.0)
                    self.logger.info(f"   ✅ Simüle kar: +{fake_pnl:.2f}%")
                else:
                    self.stats['failed_trades'] += 1
                    fake_pnl = -self.risk_manager.stop_loss_percent
                    self.logger.info(f"   ❌ Simüle zarar: {fake_pnl:.2f}%")
                
                # Risk istatistiklerini güncelle
                self.risk_manager.update_daily_stats(fake_pnl)
                
            else:
                self.logger.warning("🚨 GERÇEK İŞLEM MODU - Bu kısım henüz implement edilmedi!")
                self.logger.warning("📝 Gerçek işlemler için Binance futures API entegrasyonu gerekli")
            
            return True
            
        except Exception as e:
            self.logger.error(f"İşlem gerçekleştirme hatası: {e}")
            return False
    
    def print_status(self, signal_data):
        """Anlık durum bilgisi yazdır"""
        try:
            risk_summary = self.risk_manager.get_risk_summary()
            
            print(f"\n{'='*60}")
            print(f"🤖 TRADING BOT DURUMU - {datetime.now().strftime('%H:%M:%S')}")
            print(f"{'='*60}")
            print(f"💰 Sembol: {self.symbol}")
            print(f"💵 Fiyat: ${signal_data['price']:,.2f}")
            print(f"📈 Değişim: {signal_data['price_change']:+.2f}%")
            print(f"📊 RSI: {signal_data['rsi']:.1f}")
            print(f"📉 MACD: {'🟢 Boğa' if signal_data['macd_bullish'] else '🔴 Ayı'}")
            print(f"🎯 SMA20: {'🟢 Üzerinde' if signal_data['above_sma20'] else '🔴 Altında'}")
            print(f"\n📊 İSTATİSTİKLER:")
            print(f"   Toplam Sinyal: {self.stats['total_signals']}")
            print(f"   Alım: {self.stats['buy_signals']} | Satım: {self.stats['sell_signals']} | Bekle: {self.stats['hold_signals']}")
            print(f"   Başarılı: {self.stats['successful_trades']} | Başarısız: {self.stats['failed_trades']}")
            print(f"\n⚠️ RİSK DURUMU:")
            print(f"   Günlük P&L: {risk_summary['daily_loss']:+.2f}% / {risk_summary['max_daily_loss']:.1f}%")
            print(f"   İşlem Sayısı: {risk_summary['trade_count']}")
            print(f"   Trading Durumu: {'🟢 Aktif' if risk_summary['can_trade'] else '🔴 Durduruldu'}")
            
        except Exception as e:
            self.logger.error(f"Durum yazdırma hatası: {e}")
    
    def run(self, max_iterations=None):
        """Ana bot döngüsü"""
        try:
            # Bağlantı testi
            if not self.client.test_connection():
                self.logger.error("❌ Binance bağlantısı başarısız - bot durduruluyor")
                return
            
            iteration = 0
            self.logger.info(f"🚀 Bot ana döngüsü başlatıldı...")
            
            while True:
                try:
                    iteration += 1
                    
                    # Market verilerini al
                    signal_data = self.get_market_data()
                    if not signal_data:
                        time.sleep(30)
                        continue
                    
                    # Sinyal analizi
                    signal, confidence, reason = self.analyze_signal(signal_data)
                    
                    # Durum bilgisini yazdır
                    self.print_status(signal_data)
                    
                    # Sinyal ve sebep
                    print(f"\n🔍 SİNYAL ANALİZİ:")
                    print(f"   Sinyal: {signal.value}")
                    print(f"   Güven: {confidence:.2f}")
                    print(f"   Sebep: {reason}")
                    
                    # İşlem gerçekleştir
                    if signal != SignalType.HOLD and confidence > 0.6:
                        self.execute_trade(signal, confidence, signal_data)
                    
                    # Max iteration kontrolü (test için)
                    if max_iterations and iteration >= max_iterations:
                        self.logger.info(f"✅ Test tamamlandı ({iteration} iterasyon)")
                        break
                    
                    # Bekleme süresi
                    sleep_time = 60 if self.interval == '1m' else 300  # 1 dk veya 5 dk
                    print(f"\n⏱️ {sleep_time} saniye bekleniyor...\n")
                    time.sleep(sleep_time)
                    
                except KeyboardInterrupt:
                    self.logger.info("🛑 Kullanıcı tarafından durduruldu")
                    break
                except Exception as e:
                    self.logger.error(f"Ana döngü hatası: {e}")
                    time.sleep(60)
            
        except Exception as e:
            self.logger.error(f"Bot çalıştırma hatası: {e}")
        finally:
            self.logger.info("🏁 Trading bot sonlandırıldı")

def main():
    parser = argparse.ArgumentParser(description='AI Trading Bot')
    parser.add_argument('--strategy', choices=['trend', 'scalping'], default='trend',
                       help='Trading stratejisi (default: trend)')
    parser.add_argument('--symbol', default='BTCUSDT',
                       help='Trading çifti (default: BTCUSDT)')
    parser.add_argument('--interval', default='5m',
                       help='Zaman dilimi (default: 5m)')
    parser.add_argument('--test-run', type=int,
                       help='Test için maksimum iterasyon sayısı')
    
    args = parser.parse_args()
    
    # Logs klasörünü oluştur
    os.makedirs('logs', exist_ok=True)
    os.makedirs('data', exist_ok=True)
    
    # Bot'u başlat
    bot = TradingBot(
        strategy_name=args.strategy,
        symbol=args.symbol,
        interval=args.interval
    )
    
    bot.run(max_iterations=args.test_run)

if __name__ == "__main__":
    main()