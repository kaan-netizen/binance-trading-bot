import logging
from enum import Enum

class SignalType(Enum):
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"

class TradingStrategy:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.min_confidence = 0.6  # Minimum güven seviyesi
    
    def trend_following_strategy(self, signal_data):
        """Trend takip stratejisi - Hareketli ortalama ve MACD kullanır"""
        try:
            if not signal_data:
                return SignalType.HOLD, 0.0, "Veri yok"
            
            signals = []
            reasons = []
            
            # 1. Hareketli Ortalama Sinyali (ağırlık: 30%)
            if signal_data['above_sma20'] and signal_data['sma20_above_sma50']:
                signals.append(0.3)
                reasons.append("SMA20 > SMA50 ve fiyat SMA20 üzerinde")
            elif not signal_data['above_sma20'] and not signal_data['sma20_above_sma50']:
                signals.append(-0.3)
                reasons.append("SMA20 < SMA50 ve fiyat SMA20 altında")
            else:
                signals.append(0)
            
            # 2. MACD Sinyali (ağırlık: 25%)
            if signal_data['macd_bullish']:
                signals.append(0.25)
                reasons.append("MACD boğa sinyali")
            else:
                signals.append(-0.25)
                reasons.append("MACD ayı sinyali")
            
            # 3. RSI Sinyali (ağırlık: 20%)
            if signal_data['rsi_oversold']:
                signals.append(0.2)
                reasons.append("RSI aşırı satım (< 30)")
            elif signal_data['rsi_overbought']:
                signals.append(-0.2)
                reasons.append("RSI aşırı alım (> 70)")
            else:
                signals.append(0)
            
            # 4. Bollinger Bands (ağırlık: 15%)
            if signal_data['near_bb_lower']:
                signals.append(0.15)
                reasons.append("Fiyat Bollinger alt bandına yakın")
            elif signal_data['near_bb_upper']:
                signals.append(-0.15)
                reasons.append("Fiyat Bollinger üst bandına yakın")
            else:
                signals.append(0)
            
            # 5. Volume Konfirmasyonu (ağırlık: 10%)
            if signal_data['volume_change'] > 20:  # %20'den fazla volume artışı
                signals.append(0.1)
                reasons.append("Yüksek volume konfirmasyonu")
            elif signal_data['volume_change'] < -20:
                signals.append(-0.1)
                reasons.append("Düşük volume")
            else:
                signals.append(0)
            
            # Toplam sinyal skoru hesapla
            total_score = sum(signals)
            confidence = abs(total_score)
            
            # Karar ver
            if total_score > self.min_confidence:
                return SignalType.BUY, confidence, " | ".join(reasons)
            elif total_score < -self.min_confidence:
                return SignalType.SELL, confidence, " | ".join(reasons)
            else:
                return SignalType.HOLD, confidence, "Zayıf sinyal - bekle"
            
        except Exception as e:
            self.logger.error(f"Strateji hesaplama hatası: {e}")
            return SignalType.HOLD, 0.0, f"Hata: {e}"
    
    def scalping_strategy(self, signal_data):
        """Hızlı scalping stratejisi - Kısa vadeli fırsatları yakalar"""
        try:
            if not signal_data:
                return SignalType.HOLD, 0.0, "Veri yok"
            
            # EMA crossover için hızlı sinyal
            ema_diff = (signal_data['ema_12'] - signal_data['ema_26']) / signal_data['ema_26'] * 100
            
            # RSI momentum
            rsi = signal_data['rsi']
            
            # Fiyat değişimi
            price_change = signal_data['price_change']
            
            reasons = []
            score = 0
            
            # EMA momentum (ağırlık: 40%)
            if ema_diff > 0.1:  # EMA12 > EMA26 + %0.1 fark
                score += 0.4
                reasons.append(f"EMA12 > EMA26 ({ema_diff:.2f}%)")
            elif ema_diff < -0.1:
                score -= 0.4
                reasons.append(f"EMA12 < EMA26 ({ema_diff:.2f}%)")
            
            # RSI seviyesi (ağırlık: 30%)
            if 30 < rsi < 50:  # RSI yükselişe geçiyor
                score += 0.3
                reasons.append(f"RSI yükseliş bölgesi ({rsi:.1f})")
            elif 50 < rsi < 70:  # RSI düşüşe geçiyor
                score -= 0.3
                reasons.append(f"RSI düşüş bölgesi ({rsi:.1f})")
            
            # Fiyat momentum (ağırlık: 30%)
            if price_change > 0.2:  # %0.2'den fazla artış
                score += 0.3
                reasons.append(f"Pozitif momentum ({price_change:.2f}%)")
            elif price_change < -0.2:
                score -= 0.3
                reasons.append(f"Negatif momentum ({price_change:.2f}%)")
            
            confidence = abs(score)
            
            # Scalping için daha düşük eşik
            if score > 0.5:
                return SignalType.BUY, confidence, " | ".join(reasons)
            elif score < -0.5:
                return SignalType.SELL, confidence, " | ".join(reasons)
            else:
                return SignalType.HOLD, confidence, "Scalping fırsatı yok"
                
        except Exception as e:
            self.logger.error(f"Scalping stratejisi hatası: {e}")
            return SignalType.HOLD, 0.0, f"Hata: {e}"