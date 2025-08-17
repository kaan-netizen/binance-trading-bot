import logging
import numpy as np
from enum import Enum
from .strategy import SignalType

class AdvancedTradingStrategy:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.min_confidence = 0.65
    
    def comprehensive_strategy(self, signal_data):
        """Kapsamlı strateji - Tüm göstergeleri kullanır"""
        try:
            if not signal_data:
                return SignalType.HOLD, 0.0, "Veri yok"
            
            signals = []
            reasons = []
            
            # 1. Trend Analizi (25% ağırlık)
            trend_score = self.analyze_trend(signal_data)
            signals.append(trend_score * 0.25)
            if abs(trend_score) > 0.5:
                direction = "Yükseliş" if trend_score > 0 else "Düşüş"
                reasons.append(f"Güçlü {direction} trendi")
            
            # 2. Momentum Analizi (20% ağırlık)
            momentum_score = self.analyze_momentum(signal_data)
            signals.append(momentum_score * 0.20)
            if abs(momentum_score) > 0.6:
                direction = "Pozitif" if momentum_score > 0 else "Negatif"
                reasons.append(f"{direction} momentum")
            
            # 3. Volatilite Analizi (15% ağırlık)
            volatility_score = self.analyze_volatility(signal_data)
            signals.append(volatility_score * 0.15)
            if abs(volatility_score) > 0.5:
                reasons.append("Volatilite fırsatı")
            
            # 4. Volume Analizi (15% ağırlık)
            volume_score = self.analyze_volume(signal_data)
            signals.append(volume_score * 0.15)
            if abs(volume_score) > 0.5:
                reasons.append("Volume konfirmasyonu")
            
            # 5. Destek/Direnç Analizi (15% ağırlık)
            support_resistance_score = self.analyze_support_resistance(signal_data)
            signals.append(support_resistance_score * 0.15)
            if abs(support_resistance_score) > 0.5:
                reasons.append("Destek/Direnç sinyali")
            
            # 6. Overbought/Oversold Analizi (10% ağırlık)
            overbought_oversold_score = self.analyze_overbought_oversold(signal_data)
            signals.append(overbought_oversold_score * 0.10)
            if abs(overbought_oversold_score) > 0.5:
                state = "Aşırı satım" if overbought_oversold_score > 0 else "Aşırı alım"
                reasons.append(f"{state} bölgesi")
            
            # Toplam sinyal skoru
            total_score = sum(signals)
            confidence = abs(total_score)
            
            # Karar ver
            if total_score > self.min_confidence:
                return SignalType.BUY, confidence, " | ".join(reasons)
            elif total_score < -self.min_confidence:
                return SignalType.SELL, confidence, " | ".join(reasons)
            else:
                return SignalType.HOLD, confidence, "Karma sinyal - belirsizlik"
            
        except Exception as e:
            self.logger.error(f"Kapsamlı strateji hatası: {e}")
            return SignalType.HOLD, 0.0, f"Hata: {e}"
    
    def analyze_trend(self, data):
        """Trend analizi (-1 ile +1 arası)"""
        try:
            score = 0
            
            # Moving Average analizi
            if data.get('above_sma20') and data.get('sma20_above_sma50'):
                score += 0.3
            elif not data.get('above_sma20') and not data.get('sma20_above_sma50'):
                score -= 0.3
            
            # MACD analizi
            if data.get('macd_bullish'):
                score += 0.25
            else:
                score -= 0.25
            
            # ADX trend gücü
            adx = data.get('adx', 0)
            if adx > 25:  # Güçlü trend
                if data.get('adx_pos', 0) > data.get('adx_neg', 0):
                    score += 0.2
                else:
                    score -= 0.2
            
            # Parabolic SAR
            psar = data.get('psar', data.get('price', 0))
            price = data.get('price', 0)
            if price > psar:
                score += 0.15
            else:
                score -= 0.15
            
            # Ichimoku Cloud
            ichimoku_a = data.get('ichimoku_a', price)
            ichimoku_b = data.get('ichimoku_b', price)
            if price > max(ichimoku_a, ichimoku_b):
                score += 0.1
            elif price < min(ichimoku_a, ichimoku_b):
                score -= 0.1
            
            return max(-1, min(1, score))
            
        except Exception as e:
            self.logger.error(f"Trend analizi hatası: {e}")
            return 0
    
    def analyze_momentum(self, data):
        """Momentum analizi"""
        try:
            score = 0
            
            # RSI analizi
            rsi = data.get('rsi', 50)
            if 40 < rsi < 60:
                score += 0.1  # Nötr bölge
            elif 30 < rsi < 40:
                score += 0.3  # Toparlanma bölgesi
            elif 60 < rsi < 70:
                score -= 0.3  # Zayıflama bölgesi
            elif rsi < 30:
                score += 0.4  # Aşırı satım
            elif rsi > 70:
                score -= 0.4  # Aşırı alım
            
            # Stochastic analizi
            stoch_k = data.get('stoch_k', 50)
            stoch_d = data.get('stoch_d', 50)
            if stoch_k > stoch_d and stoch_k < 80:
                score += 0.2
            elif stoch_k < stoch_d and stoch_k > 20:
                score -= 0.2
            
            # Williams %R
            williams_r = data.get('williams_r', -50)
            if williams_r > -20:
                score -= 0.15  # Aşırı alım
            elif williams_r < -80:
                score += 0.15  # Aşırı satım
            
            # CCI
            cci = data.get('cci', 0)
            if cci > 100:
                score -= 0.15
            elif cci < -100:
                score += 0.15
            
            # Aroon Oscillator
            aroon_up = data.get('aroon_up', 50)
            aroon_down = data.get('aroon_down', 50)
            if aroon_up > 70 and aroon_down < 30:
                score += 0.1
            elif aroon_down > 70 and aroon_up < 30:
                score -= 0.1
            
            return max(-1, min(1, score))
            
        except Exception as e:
            self.logger.error(f"Momentum analizi hatası: {e}")
            return 0
    
    def analyze_volatility(self, data):
        """Volatilite analizi"""
        try:
            score = 0
            
            # Bollinger Bands
            bb_position = data.get('bb_position', 0.5)
            if bb_position > 0.8:
                score -= 0.3  # Üst banda yakın
            elif bb_position < 0.2:
                score += 0.3  # Alt banda yakın
            
            # Bollinger Band genişliği
            bb_width = data.get('bb_width', 0)
            if bb_width > 4:  # Yüksek volatilite
                score += 0.2 if bb_position < 0.5 else -0.2
            
            # ATR yüzdesi
            atr_percent = data.get('atr_percent', 0)
            if atr_percent > 3:  # Yüksek volatilite
                score += 0.15
            
            # Keltner Channel
            kc_upper = data.get('kc_upper', data.get('price', 0))
            kc_lower = data.get('kc_lower', data.get('price', 0))
            price = data.get('price', 0)
            
            if price > kc_upper:
                score -= 0.2
            elif price < kc_lower:
                score += 0.2
            
            return max(-1, min(1, score))
            
        except Exception as e:
            self.logger.error(f"Volatilite analizi hatası: {e}")
            return 0
    
    def analyze_volume(self, data):
        """Volume analizi"""
        try:
            score = 0
            
            # Volume ratio
            volume_ratio = data.get('volume_ratio', 1)
            if volume_ratio > 1.5:
                score += 0.3  # Yüksek volume
            elif volume_ratio < 0.7:
                score -= 0.2  # Düşük volume
            
            # OBV trend
            # Not: OBV trendi için geçmiş veriler gerekli, basitleştirilmiş yaklaşım
            price_change = data.get('price_change', 0)
            if volume_ratio > 1.2 and price_change > 0:
                score += 0.25  # Volume ile pozitif fiyat hareketi
            elif volume_ratio > 1.2 and price_change < 0:
                score -= 0.25  # Volume ile negatif fiyat hareketi
            
            # MFI (Money Flow Index)
            mfi = data.get('mfi', 50)
            if mfi < 20:
                score += 0.2  # Aşırı satım
            elif mfi > 80:
                score -= 0.2  # Aşırı alım
            
            # Volume pressure
            volume_pressure = data.get('volume_pressure', 0)
            if volume_pressure > 0:
                score += 0.15
            else:
                score -= 0.15
            
            # VWAP karşılaştırması
            vwap = data.get('vwap', data.get('price', 0))
            price = data.get('price', 0)
            if price > vwap:
                score += 0.1
            else:
                score -= 0.1
            
            return max(-1, min(1, score))
            
        except Exception as e:
            self.logger.error(f"Volume analizi hatası: {e}")
            return 0
    
    def analyze_support_resistance(self, data):
        """Destek/Direnç analizi"""
        try:
            score = 0
            price = data.get('price', 0)
            
            # Pivot Points
            pivot = data.get('pivot', price)
            r1 = data.get('r1', price)
            r2 = data.get('r2', price)
            s1 = data.get('s1', price)
            s2 = data.get('s2', price)
            
            # Pivot seviyelerine yakınlık
            pivot_distance = abs(price - pivot) / price * 100
            if pivot_distance < 0.5:
                score += 0.3 if price > pivot else -0.3
            
            # Resistance seviyeleri
            if abs(price - r1) / price * 100 < 0.5:
                score -= 0.2  # R1'e yakın - direnç
            elif abs(price - r2) / price * 100 < 0.5:
                score -= 0.3  # R2'ye yakın - güçlü direnç
            
            # Support seviyeleri
            if abs(price - s1) / price * 100 < 0.5:
                score += 0.2  # S1'e yakın - destek
            elif abs(price - s2) / price * 100 < 0.5:
                score += 0.3  # S2'ye yakın - güçlü destek
            
            # Fibonacci seviyeleri
            fib_levels = ['fib_236', 'fib_382', 'fib_50', 'fib_618']
            for level in fib_levels:
                fib_price = data.get(level, price)
                if abs(price - fib_price) / price * 100 < 0.3:
                    if level in ['fib_382', 'fib_618']:  # Güçlü seviyeler
                        score += 0.2 if price > fib_price else -0.2
                    else:
                        score += 0.1 if price > fib_price else -0.1
            
            return max(-1, min(1, score))
            
        except Exception as e:
            self.logger.error(f"Destek/Direnç analizi hatası: {e}")
            return 0
    
    def analyze_overbought_oversold(self, data):
        """Aşırı alım/satım analizi"""
        try:
            score = 0
            
            # RSI
            rsi = data.get('rsi', 50)
            if rsi < 30:
                score += 0.4  # Aşırı satım
            elif rsi > 70:
                score -= 0.4  # Aşırı alım
            
            # Stochastic
            stoch_k = data.get('stoch_k', 50)
            if stoch_k < 20:
                score += 0.3
            elif stoch_k > 80:
                score -= 0.3
            
            # Williams %R
            williams_r = data.get('williams_r', -50)
            if williams_r < -80:
                score += 0.2
            elif williams_r > -20:
                score -= 0.2
            
            # MFI
            mfi = data.get('mfi', 50)
            if mfi < 20:
                score += 0.1
            elif mfi > 80:
                score -= 0.1
            
            return max(-1, min(1, score))
            
        except Exception as e:
            self.logger.error(f"Aşırı alım/satım analizi hatası: {e}")
            return 0
    
    def fibonacci_strategy(self, signal_data):
        """Fibonacci temelli strateji"""
        try:
            price = signal_data.get('price', 0)
            
            # Fibonacci seviyelerine yakınlık kontrolü
            fib_signals = []
            
            # Güçlü Fibonacci seviyeleri
            strong_levels = {
                'fib_382': 0.4,
                'fib_50': 0.3,
                'fib_618': 0.5
            }
            
            for level, weight in strong_levels.items():
                fib_price = signal_data.get(level, price)
                distance = abs(price - fib_price) / price * 100
                
                if distance < 0.5:  # %0.5'ten yakın
                    # Fibonacci'den yukarı kırılım = Alım
                    if price > fib_price:
                        fib_signals.append(weight)
                    else:
                        fib_signals.append(-weight)
            
            if not fib_signals:
                return SignalType.HOLD, 0.0, "Fibonacci seviyelerinden uzak"
            
            total_score = sum(fib_signals)
            confidence = abs(total_score)
            
            # RSI konfirmasyonu
            rsi = signal_data.get('rsi', 50)
            if total_score > 0 and rsi < 50:
                confidence *= 1.2  # Alım sinyali + düşük RSI
            elif total_score < 0 and rsi > 50:
                confidence *= 1.2  # Satım sinyali + yüksek RSI
            
            confidence = min(confidence, 1.0)
            
            if total_score > 0.3:
                return SignalType.BUY, confidence, f"Fibonacci destek kırılımı (RSI: {rsi:.1f})"
            elif total_score < -0.3:
                return SignalType.SELL, confidence, f"Fibonacci direnç kırılımı (RSI: {rsi:.1f})"
            else:
                return SignalType.HOLD, confidence, "Zayıf Fibonacci sinyali"
                
        except Exception as e:
            self.logger.error(f"Fibonacci stratejisi hatası: {e}")
            return SignalType.HOLD, 0.0, f"Hata: {e}"
    
    def breakout_strategy(self, signal_data):
        """Kırılım stratejisi"""
        try:
            price = signal_data.get('price', 0)
            
            # Bollinger Bands kırılımı
            bb_upper = signal_data.get('bb_upper', price)
            bb_lower = signal_data.get('bb_lower', price)
            
            # Keltner Channel kırılımı
            kc_upper = signal_data.get('kc_upper', price)
            kc_lower = signal_data.get('kc_lower', price)
            
            breakout_signals = []
            reasons = []
            
            # Bollinger üst band kırılımı
            if price > bb_upper * 1.002:  # %0.2 buffer
                breakout_signals.append(0.4)
                reasons.append("Bollinger üst band kırılımı")
            
            # Bollinger alt band kırılımı
            elif price < bb_lower * 0.998:
                breakout_signals.append(-0.4)
                reasons.append("Bollinger alt band kırılımı")
            
            # Keltner Channel kırılımı
            if price > kc_upper:
                breakout_signals.append(0.3)
                reasons.append("Keltner üst kanal kırılımı")
            elif price < kc_lower:
                breakout_signals.append(-0.3)
                reasons.append("Keltner alt kanal kırılımı")
            
            # Volume konfirmasyonu
            volume_ratio = signal_data.get('volume_ratio', 1)
            if volume_ratio > 1.5:  # Yüksek volume
                for i in range(len(breakout_signals)):
                    breakout_signals[i] *= 1.3
                reasons.append("Yüksek volume konfirmasyonu")
            
            if not breakout_signals:
                return SignalType.HOLD, 0.0, "Kırılım bekleniyor"
            
            total_score = sum(breakout_signals)
            confidence = min(abs(total_score), 1.0)
            
            if total_score > 0.5:
                return SignalType.BUY, confidence, " | ".join(reasons)
            elif total_score < -0.5:
                return SignalType.SELL, confidence, " | ".join(reasons)
            else:
                return SignalType.HOLD, confidence, "Zayıf kırılım sinyali"
                
        except Exception as e:
            self.logger.error(f"Kırılım stratejisi hatası: {e}")
            return SignalType.HOLD, 0.0, f"Hata: {e}"