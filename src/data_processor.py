import pandas as pd
import numpy as np
import ta
from datetime import datetime
import logging

class DataProcessor:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def klines_to_dataframe(self, klines):
        """Binance kline verilerini pandas DataFrame'e çevir"""
        try:
            df = pd.DataFrame(klines, columns=[
                'timestamp', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_asset_volume', 'number_of_trades',
                'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
            ])
            
            # Veri tiplerini düzelt
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            numeric_columns = ['open', 'high', 'low', 'close', 'volume']
            for col in numeric_columns:
                df[col] = pd.to_numeric(df[col])
            
            df.set_index('timestamp', inplace=True)
            return df[['open', 'high', 'low', 'close', 'volume']]
        
        except Exception as e:
            self.logger.error(f"DataFrame çevirme hatası: {e}")
            return None
    
    def add_technical_indicators(self, df):
        """Teknik göstergeleri ekle"""
        try:
            df = df.copy()
            
            # Hareketli ortalamalar (Moving Averages)
            df['sma_20'] = ta.trend.sma_indicator(df['close'], window=20)
            df['sma_50'] = ta.trend.sma_indicator(df['close'], window=50)
            df['sma_200'] = ta.trend.sma_indicator(df['close'], window=200)
            df['ema_12'] = ta.trend.ema_indicator(df['close'], window=12)
            df['ema_26'] = ta.trend.ema_indicator(df['close'], window=26)
            df['ema_50'] = ta.trend.ema_indicator(df['close'], window=50)
            
            # MACD (Moving Average Convergence Divergence)
            df['macd'] = ta.trend.macd_diff(df['close'])
            df['macd_signal'] = ta.trend.macd_signal(df['close'])
            df['macd_histogram'] = ta.trend.macd(df['close']) - ta.trend.macd_signal(df['close'])
            
            # RSI (Relative Strength Index)
            df['rsi'] = ta.momentum.rsi(df['close'], window=14)
            df['rsi_6'] = ta.momentum.rsi(df['close'], window=6)  # Hızlı RSI
            
            # Stochastic Oscillator
            df['stoch_k'] = ta.momentum.stoch(df['high'], df['low'], df['close'])
            df['stoch_d'] = ta.momentum.stoch_signal(df['high'], df['low'], df['close'])
            
            # Williams %R
            df['williams_r'] = ta.momentum.williams_r(df['high'], df['low'], df['close'])
            
            # Bollinger Bands
            bollinger = ta.volatility.BollingerBands(df['close'])
            df['bb_upper'] = bollinger.bollinger_hband()
            df['bb_middle'] = bollinger.bollinger_mavg()
            df['bb_lower'] = bollinger.bollinger_lband()
            df['bb_width'] = (df['bb_upper'] - df['bb_lower']) / df['bb_middle'] * 100
            df['bb_position'] = (df['close'] - df['bb_lower']) / (df['bb_upper'] - df['bb_lower'])
            
            # Keltner Channels
            keltner = ta.volatility.KeltnerChannel(df['high'], df['low'], df['close'])
            df['kc_upper'] = keltner.keltner_channel_hband()
            df['kc_middle'] = keltner.keltner_channel_mband()
            df['kc_lower'] = keltner.keltner_channel_lband()
            
            # Average True Range (ATR)
            df['atr'] = ta.volatility.average_true_range(df['high'], df['low'], df['close'])
            df['atr_percent'] = df['atr'] / df['close'] * 100
            
            # Parabolic SAR
            df['psar'] = ta.trend.psar_down(df['high'], df['low'], df['close'])
            
            # Ichimoku Cloud
            ichimoku = ta.trend.IchimokuIndicator(df['high'], df['low'])
            df['ichimoku_a'] = ichimoku.ichimoku_a()
            df['ichimoku_b'] = ichimoku.ichimoku_b()
            df['ichimoku_base'] = ichimoku.ichimoku_base_line()
            df['ichimoku_conversion'] = ichimoku.ichimoku_conversion_line()
            
            # Volume göstergeleri
            df['volume_sma'] = df['volume'].rolling(window=20).mean()  # Manuel SMA
            df['volume_ratio'] = df['volume'] / df['volume_sma']
            
            # On Balance Volume (OBV)
            df['obv'] = ta.volume.on_balance_volume(df['close'], df['volume'])
            
            # Volume Weighted Average Price (VWAP)
            df['vwap'] = ta.volume.volume_weighted_average_price(df['high'], df['low'], df['close'], df['volume'])
            
            # Money Flow Index (MFI)
            df['mfi'] = ta.volume.money_flow_index(df['high'], df['low'], df['close'], df['volume'])
            
            # Commodity Channel Index (CCI)
            df['cci'] = ta.trend.cci(df['high'], df['low'], df['close'])
            
            # Average Directional Index (ADX)
            df['adx'] = ta.trend.adx(df['high'], df['low'], df['close'])
            df['adx_pos'] = ta.trend.adx_pos(df['high'], df['low'], df['close'])
            df['adx_neg'] = ta.trend.adx_neg(df['high'], df['low'], df['close'])
            
            # Aroon Oscillator
            aroon = ta.trend.AroonIndicator(df['high'], df['low'], df['close'])
            df['aroon_up'] = aroon.aroon_up()
            df['aroon_down'] = aroon.aroon_down()
            df['aroon_indicator'] = aroon.aroon_indicator()
            
            # Mass Index
            df['mass_index'] = ta.trend.mass_index(df['high'], df['low'])
            
            # Chaikin Oscillator
            df['chaikin_osc'] = ta.volume.chaikin_money_flow(df['high'], df['low'], df['close'], df['volume'])
            
            # Pivot Points (günlük)
            self.add_pivot_points(df)
            
            # Fibonacci Retracement Levels
            self.add_fibonacci_levels(df)
            
            # Custom göstergeler
            self.add_custom_indicators(df)
            
            return df
            
        except Exception as e:
            self.logger.error(f"Teknik gösterge ekleme hatası: {e}")
            return df
    
    def add_pivot_points(self, df):
        """Pivot noktalarını ekle"""
        try:
            # Günlük pivot hesaplaması için yeterli veri var mı kontrol et
            if len(df) < 20:
                return
            
            # Son 20 periyodun high, low, close değerleri
            recent_high = df['high'].rolling(window=20).max()
            recent_low = df['low'].rolling(window=20).min()
            recent_close = df['close'].shift(1)
            
            # Pivot Point hesaplaması
            df['pivot'] = (recent_high + recent_low + recent_close) / 3
            
            # Resistance ve Support seviyeleri
            df['r1'] = 2 * df['pivot'] - recent_low
            df['r2'] = df['pivot'] + (recent_high - recent_low)
            df['r3'] = recent_high + 2 * (df['pivot'] - recent_low)
            
            df['s1'] = 2 * df['pivot'] - recent_high
            df['s2'] = df['pivot'] - (recent_high - recent_low)
            df['s3'] = recent_low - 2 * (recent_high - df['pivot'])
            
        except Exception as e:
            self.logger.error(f"Pivot point hesaplama hatası: {e}")
    
    def add_fibonacci_levels(self, df):
        """Fibonacci retracement seviyelerini ekle"""
        try:
            if len(df) < 50:
                return
            
            # Son 50 periyodun en yüksek ve en düşük değerleri
            period = 50
            high_50 = df['high'].rolling(window=period).max()
            low_50 = df['low'].rolling(window=period).min()
            
            diff = high_50 - low_50
            
            # Fibonacci seviyeleri
            df['fib_0'] = high_50
            df['fib_236'] = high_50 - (diff * 0.236)
            df['fib_382'] = high_50 - (diff * 0.382)
            df['fib_50'] = high_50 - (diff * 0.5)
            df['fib_618'] = high_50 - (diff * 0.618)
            df['fib_100'] = low_50
            
        except Exception as e:
            self.logger.error(f"Fibonacci level hesaplama hatası: {e}")
    
    def add_custom_indicators(self, df):
        """Özel göstergeler ekle"""
        try:
            # Volatilite Skoru (0-100)
            atr_norm = df['atr'] / df['close'] * 100
            df['volatility_score'] = atr_norm.rolling(window=20).rank(pct=True) * 100
            
            # Momentum Skoru
            price_change_5 = df['close'].pct_change(5) * 100
            volume_change_5 = df['volume'].pct_change(5) * 100
            df['momentum_score'] = (price_change_5 + volume_change_5) / 2
            
            # Trend Gücü Göstergesi
            df['trend_strength'] = (
                (df['close'] > df['sma_20']).astype(int) * 25 +
                (df['sma_20'] > df['sma_50']).astype(int) * 25 +
                (df['macd'] > df['macd_signal']).astype(int) * 25 +
                (df['adx'] > 25).astype(int) * 25
            )
            
            # Hacim Basıncı Göstergesi
            df['volume_pressure'] = np.where(
                df['close'] > df['close'].shift(1),
                df['volume'],
                -df['volume']
            ).rolling(window=14).sum()
            
            # Destek/Direnç Yakınlık Skoru
            df['support_resistance_score'] = 0
            
            # Pivot seviyelerine yakınlık
            for level in ['pivot', 'r1', 'r2', 's1', 's2']:
                if level in df.columns:
                    distance = abs(df['close'] - df[level]) / df['close'] * 100
                    df['support_resistance_score'] += np.where(distance < 1, 20, 0)
            
            # Fibonacci seviyelerine yakınlık
            for level in ['fib_236', 'fib_382', 'fib_50', 'fib_618']:
                if level in df.columns:
                    distance = abs(df['close'] - df[level]) / df['close'] * 100
                    df['support_resistance_score'] += np.where(distance < 0.5, 10, 0)
            
            # Likidite Göstergesi
            df['liquidity_score'] = (
                df['volume_ratio'].rolling(window=10).mean() * 40 +
                (df['bb_width'] / df['bb_width'].rolling(window=20).mean() * 30) +
                (df['atr_percent'].rolling(window=10).rank(pct=True) * 30)
            )
            
        except Exception as e:
            self.logger.error(f"Özel gösterge hesaplama hatası: {e}")
    
    def get_signal_data(self, df):
        """Son verileri alarak sinyal üretme için hazırla"""
        try:
            if df is None or len(df) < 50:
                return None
            
            latest = df.iloc[-1]
            prev = df.iloc[-2]
            
            signal_data = {
                'price': latest['close'],
                'sma_20': latest['sma_20'],
                'sma_50': latest['sma_50'],
                'ema_12': latest['ema_12'],
                'ema_26': latest['ema_26'],
                'macd': latest['macd'],
                'macd_signal': latest['macd_signal'],
                'rsi': latest['rsi'],
                'bb_upper': latest['bb_upper'],
                'bb_middle': latest['bb_middle'],
                'bb_lower': latest['bb_lower'],
                'atr': latest['atr'],
                'volume': latest['volume'],
                'volume_avg': latest['volume_sma'],
                
                # Önceki değerlerle karşılaştırma
                'price_change': (latest['close'] - prev['close']) / prev['close'] * 100,
                'volume_change': (latest['volume'] - prev['volume']) / prev['volume'] * 100 if prev['volume'] > 0 else 0,
                
                # Trend bilgileri
                'above_sma20': latest['close'] > latest['sma_20'],
                'above_sma50': latest['close'] > latest['sma_50'],
                'sma20_above_sma50': latest['sma_20'] > latest['sma_50'],
                'macd_bullish': latest['macd'] > latest['macd_signal'],
                'rsi_oversold': latest['rsi'] < 30,
                'rsi_overbought': latest['rsi'] > 70,
                'near_bb_upper': latest['close'] > latest['bb_upper'] * 0.98,
                'near_bb_lower': latest['close'] < latest['bb_lower'] * 1.02,
            }
            
            return signal_data
            
        except Exception as e:
            self.logger.error(f"Sinyal verisi hazırlama hatası: {e}")
            return None