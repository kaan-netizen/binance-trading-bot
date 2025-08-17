import os
import logging
from decimal import Decimal, ROUND_DOWN
from datetime import datetime
import json

class RiskManager:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # .env dosyasından risk parametrelerini al
        self.max_leverage = float(os.getenv('MAX_LEVERAGE', '2'))
        self.stop_loss_percent = float(os.getenv('STOP_LOSS_PERCENT', '2.0'))
        self.take_profit_percent = float(os.getenv('TAKE_PROFIT_PERCENT', '3.0'))
        self.max_daily_loss = float(os.getenv('MAX_DAILY_LOSS', '5.0'))  # Günlük max kayıp %
        self.max_position_size = float(os.getenv('MAX_POSITION_SIZE', '50.0'))  # Maksimum pozisyon boyutu %
        
        # Günlük kayıp takibi için dosya
        self.daily_stats_file = 'data/daily_stats.json'
        self.load_daily_stats()
    
    def load_daily_stats(self):
        """Günlük istatistikleri yükle"""
        try:
            if os.path.exists(self.daily_stats_file):
                with open(self.daily_stats_file, 'r') as f:
                    stats = json.load(f)
                    today = datetime.now().strftime('%Y-%m-%d')
                    if stats.get('date') == today:
                        self.daily_loss = stats.get('daily_loss', 0.0)
                        self.trade_count = stats.get('trade_count', 0)
                    else:
                        self.reset_daily_stats()
            else:
                self.reset_daily_stats()
        except Exception as e:
            self.logger.error(f"Günlük stats yükleme hatası: {e}")
            self.reset_daily_stats()
    
    def reset_daily_stats(self):
        """Günlük istatistikleri sıfırla"""
        self.daily_loss = 0.0
        self.trade_count = 0
        self.save_daily_stats()
    
    def save_daily_stats(self):
        """Günlük istatistikleri kaydet"""
        try:
            os.makedirs(os.path.dirname(self.daily_stats_file), exist_ok=True)
            stats = {
                'date': datetime.now().strftime('%Y-%m-%d'),
                'daily_loss': self.daily_loss,
                'trade_count': self.trade_count
            }
            with open(self.daily_stats_file, 'w') as f:
                json.dump(stats, f, indent=2)
        except Exception as e:
            self.logger.error(f"Günlük stats kaydetme hatası: {e}")
    
    def can_open_position(self, signal_confidence):
        """Pozisyon açılıp açılamayacağını kontrol et"""
        checks = []
        
        # 1. Günlük kayıp limiti kontrolü
        if abs(self.daily_loss) >= self.max_daily_loss:
            checks.append(f"❌ Günlük kayıp limiti aşıldı: {self.daily_loss:.2f}% (limit: {self.max_daily_loss}%)")
            return False, checks
        else:
            checks.append(f"✅ Günlük kayıp: {self.daily_loss:.2f}% / {self.max_daily_loss}%")
        
        # 2. Sinyal güven seviyesi kontrolü
        min_confidence = 0.6
        if signal_confidence < min_confidence:
            checks.append(f"❌ Sinyal güveni düşük: {signal_confidence:.2f} (min: {min_confidence})")
            return False, checks
        else:
            checks.append(f"✅ Sinyal güveni: {signal_confidence:.2f}")
        
        # 3. Günlük işlem limiti (opsiyonel)
        max_daily_trades = 10
        if self.trade_count >= max_daily_trades:
            checks.append(f"❌ Günlük işlem limiti: {self.trade_count}/{max_daily_trades}")
            return False, checks
        else:
            checks.append(f"✅ Günlük işlem: {self.trade_count}/{max_daily_trades}")
        
        return True, checks
    
    def calculate_position_size(self, account_balance, current_price, confidence):
        """Pozisyon boyutunu hesapla"""
        try:
            # Temel pozisyon boyutu (portföyün %10'u)
            base_percentage = 10.0
            
            # Güven seviyesine göre ayarla (0.6-1.0 arası için 0.6-1.0 çarpanı)
            confidence_multiplier = min(confidence / 0.6, 1.0)
            
            # Günlük kayba göre azalt
            loss_factor = max(0.5, 1.0 - (abs(self.daily_loss) / self.max_daily_loss))
            
            # Final pozisyon boyutu
            position_percentage = base_percentage * confidence_multiplier * loss_factor
            position_percentage = min(position_percentage, self.max_position_size)
            
            # USDT cinsinden pozisyon boyutu
            position_value = account_balance * (position_percentage / 100)
            
            # Kaldıraçlı pozisyon boyutu
            leveraged_value = position_value * self.max_leverage
            
            # Quantity hesapla (BTC için)
            quantity = leveraged_value / current_price
            
            return {
                'percentage': position_percentage,
                'value_usdt': position_value,
                'leveraged_value': leveraged_value,
                'quantity': quantity,
                'confidence_multiplier': confidence_multiplier,
                'loss_factor': loss_factor
            }
            
        except Exception as e:
            self.logger.error(f"Pozisyon boyutu hesaplama hatası: {e}")
            return None
    
    def calculate_stop_loss_take_profit(self, entry_price, position_type):
        """Stop-loss ve take-profit seviyelerini hesapla"""
        try:
            if position_type.upper() == 'LONG':
                stop_loss = entry_price * (1 - self.stop_loss_percent / 100)
                take_profit = entry_price * (1 + self.take_profit_percent / 100)
            else:  # SHORT
                stop_loss = entry_price * (1 + self.stop_loss_percent / 100)
                take_profit = entry_price * (1 - self.take_profit_percent / 100)
            
            return {
                'stop_loss': round(stop_loss, 2),
                'take_profit': round(take_profit, 2),
                'risk_reward_ratio': self.take_profit_percent / self.stop_loss_percent
            }
            
        except Exception as e:
            self.logger.error(f"Stop-loss/take-profit hesaplama hatası: {e}")
            return None
    
    def update_daily_stats(self, pnl_percent):
        """Günlük istatistikleri güncelle"""
        try:
            self.daily_loss += pnl_percent
            self.trade_count += 1
            self.save_daily_stats()
            
            self.logger.info(f"Günlük stats güncellendi: Toplam P&L: {self.daily_loss:.2f}%, İşlem sayısı: {self.trade_count}")
            
        except Exception as e:
            self.logger.error(f"Günlük stats güncelleme hatası: {e}")
    
    def get_risk_summary(self):
        """Risk durumu özeti"""
        return {
            'daily_loss': self.daily_loss,
            'max_daily_loss': self.max_daily_loss,
            'trade_count': self.trade_count,
            'remaining_loss_capacity': self.max_daily_loss - abs(self.daily_loss),
            'can_trade': abs(self.daily_loss) < self.max_daily_loss,
            'stop_loss_percent': self.stop_loss_percent,
            'take_profit_percent': self.take_profit_percent,
            'max_leverage': self.max_leverage
        }