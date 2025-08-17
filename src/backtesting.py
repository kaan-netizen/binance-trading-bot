import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta
import json
import os
from typing import Dict, List, Optional
import yfinance as yf

class Backtester:
    def __init__(self, initial_balance=1000.0, commission=0.001):
        self.initial_balance = initial_balance
        self.commission = commission  # %0.1 komisyon
        self.logger = logging.getLogger(__name__)
        
        # Test sonuçları
        self.reset_results()
    
    def reset_results(self):
        """Test sonuçlarını sıfırla"""
        self.balance = self.initial_balance
        self.positions = []
        self.trades = []
        self.equity_curve = []
        self.current_position = None
        self.total_trades = 0
        self.winning_trades = 0
        self.losing_trades = 0
        self.total_commission = 0.0
    
    def get_historical_data(self, symbol, period="3mo", interval="5m"):
        """Geçmiş veri al (yfinance kullanarak)"""
        try:
            # Binance sembolünü Yahoo Finance formatına çevir
            if symbol.endswith('USDT'):
                yf_symbol = symbol.replace('USDT', '-USD')
            else:
                yf_symbol = symbol
            
            self.logger.info(f"Geçmiş veri alınıyor: {yf_symbol} ({period}, {interval})")
            
            ticker = yf.Ticker(yf_symbol)
            data = ticker.history(period=period, interval=interval)
            
            if data.empty:
                self.logger.error(f"Veri bulunamadı: {yf_symbol}")
                return None
            
            # Sütun adlarını düzenle
            data.columns = data.columns.str.lower()
            data['volume'] = data['volume'].fillna(0)
            
            self.logger.info(f"Veri alındı: {len(data)} satır")
            return data
            
        except Exception as e:
            self.logger.error(f"Geçmiş veri alma hatası: {e}")
            return None
    
    def calculate_technical_indicators(self, data):
        """Teknik göstergeleri hesapla"""
        try:
            df = data.copy()
            
            # Hareketli ortalamalar
            df['sma_20'] = df['close'].rolling(window=20).mean()
            df['sma_50'] = df['close'].rolling(window=50).mean()
            df['ema_12'] = df['close'].ewm(span=12).mean()
            df['ema_26'] = df['close'].ewm(span=26).mean()
            
            # MACD
            df['macd'] = df['ema_12'] - df['ema_26']
            df['macd_signal'] = df['macd'].ewm(span=9).mean()
            df['macd_histogram'] = df['macd'] - df['macd_signal']
            
            # RSI
            delta = df['close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            df['rsi'] = 100 - (100 / (1 + rs))
            
            # Bollinger Bands
            bb_period = 20
            bb_std = 2
            df['bb_middle'] = df['close'].rolling(window=bb_period).mean()
            bb_std_dev = df['close'].rolling(window=bb_period).std()
            df['bb_upper'] = df['bb_middle'] + (bb_std_dev * bb_std)
            df['bb_lower'] = df['bb_middle'] - (bb_std_dev * bb_std)
            
            # ATR
            high_low = df['high'] - df['low']
            high_close = np.abs(df['high'] - df['close'].shift())
            low_close = np.abs(df['low'] - df['close'].shift())
            ranges = pd.concat([high_low, high_close, low_close], axis=1)
            true_range = ranges.max(axis=1)
            df['atr'] = true_range.rolling(window=14).mean()
            
            return df
            
        except Exception as e:
            self.logger.error(f"Teknik gösterge hesaplama hatası: {e}")
            return data
    
    def apply_strategy(self, data, strategy_func, strategy_params=None):
        """Stratejiyi geçmiş verilere uygula"""
        try:
            signals = []
            
            for i in range(len(data)):
                row = data.iloc[i]
                
                # Yeterli veri var mı kontrol et
                if i < 50:  # İlk 50 veri için sinyal üretme
                    signals.append('HOLD')
                    continue
                
                # Son verileri al
                recent_data = data.iloc[:i+1]
                
                # Sinyal data hazırla
                signal_data = self.prepare_signal_data(row, recent_data)
                
                # Strateji fonksiyonunu çağır
                if strategy_params:
                    signal = strategy_func(signal_data, **strategy_params)
                else:
                    signal = strategy_func(signal_data)
                
                signals.append(signal[0].value if hasattr(signal[0], 'value') else signal)
            
            data['signal'] = signals
            return data
            
        except Exception as e:
            self.logger.error(f"Strateji uygulama hatası: {e}")
            return data
    
    def prepare_signal_data(self, row, recent_data):
        """Sinyal verisi hazırla"""
        try:
            latest = recent_data.iloc[-1]
            prev = recent_data.iloc[-2] if len(recent_data) > 1 else latest
            
            signal_data = {
                'price': latest['close'],
                'sma_20': latest.get('sma_20', latest['close']),
                'sma_50': latest.get('sma_50', latest['close']),
                'ema_12': latest.get('ema_12', latest['close']),
                'ema_26': latest.get('ema_26', latest['close']),
                'macd': latest.get('macd', 0),
                'macd_signal': latest.get('macd_signal', 0),
                'rsi': latest.get('rsi', 50),
                'bb_upper': latest.get('bb_upper', latest['close']),
                'bb_middle': latest.get('bb_middle', latest['close']),
                'bb_lower': latest.get('bb_lower', latest['close']),
                'atr': latest.get('atr', 0),
                'volume': latest['volume'],
                'volume_avg': recent_data['volume'].tail(20).mean(),
                
                # Hesaplanan değerler
                'price_change': (latest['close'] - prev['close']) / prev['close'] * 100 if prev['close'] > 0 else 0,
                'volume_change': (latest['volume'] - prev['volume']) / prev['volume'] * 100 if prev['volume'] > 0 else 0,
                
                # Boolean değerler
                'above_sma20': latest['close'] > latest.get('sma_20', latest['close']),
                'above_sma50': latest['close'] > latest.get('sma_50', latest['close']),
                'sma20_above_sma50': latest.get('sma_20', 0) > latest.get('sma_50', 0),
                'macd_bullish': latest.get('macd', 0) > latest.get('macd_signal', 0),
                'rsi_oversold': latest.get('rsi', 50) < 30,
                'rsi_overbought': latest.get('rsi', 50) > 70,
                'near_bb_upper': latest['close'] > latest.get('bb_upper', latest['close']) * 0.98,
                'near_bb_lower': latest['close'] < latest.get('bb_lower', latest['close']) * 1.02,
            }
            
            return signal_data
            
        except Exception as e:
            self.logger.error(f"Signal data hazırlama hatası: {e}")
            return {}
    
    def simulate_trading(self, data, stop_loss_pct=2.0, take_profit_pct=3.0):
        """Trading simülasyonu"""
        try:
            for i, row in data.iterrows():
                timestamp = i
                price = row['close']
                signal = row['signal']
                
                # Mevcut pozisyonu kontrol et
                if self.current_position:
                    self.check_position_exit(timestamp, price, stop_loss_pct, take_profit_pct)
                
                # Yeni pozisyon aç
                if signal in ['BUY', 'SELL'] and not self.current_position:
                    self.open_position(timestamp, price, signal)
                
                # Equity curve güncelle
                current_value = self.calculate_portfolio_value(price)
                self.equity_curve.append({
                    'timestamp': timestamp,
                    'balance': self.balance,
                    'position_value': self.get_position_value(price),
                    'total_value': current_value
                })
            
            # Açık pozisyonu kapat
            if self.current_position:
                final_price = data['close'].iloc[-1]
                self.close_position(data.index[-1], final_price, "Test sonu")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Trading simülasyon hatası: {e}")
            return False
    
    def open_position(self, timestamp, price, signal_type):
        """Pozisyon aç"""
        try:
            position_size = self.balance * 0.1  # Bakiyenin %10'u
            commission_cost = position_size * self.commission
            
            if position_size + commission_cost > self.balance:
                return False
            
            quantity = (position_size - commission_cost) / price
            
            self.current_position = {
                'type': signal_type,
                'entry_price': price,
                'entry_time': timestamp,
                'quantity': quantity,
                'position_size': position_size,
                'commission': commission_cost
            }
            
            self.balance -= position_size
            self.total_commission += commission_cost
            
            self.logger.debug(f"Pozisyon açıldı: {signal_type} @ {price:.2f}")
            return True
            
        except Exception as e:
            self.logger.error(f"Pozisyon açma hatası: {e}")
            return False
    
    def close_position(self, timestamp, price, reason):
        """Pozisyon kapat"""
        try:
            if not self.current_position:
                return False
            
            position = self.current_position
            
            # P&L hesapla
            if position['type'] == 'BUY':
                pnl_ratio = (price - position['entry_price']) / position['entry_price']
            else:  # SELL
                pnl_ratio = (position['entry_price'] - price) / position['entry_price']
            
            gross_pnl = position['position_size'] * pnl_ratio
            commission_cost = position['position_size'] * self.commission
            net_pnl = gross_pnl - commission_cost
            
            # Bakiyeyi güncelle
            self.balance += position['position_size'] + net_pnl
            self.total_commission += commission_cost
            
            # Trade kaydı
            trade = {
                'entry_time': position['entry_time'],
                'exit_time': timestamp,
                'type': position['type'],
                'entry_price': position['entry_price'],
                'exit_price': price,
                'quantity': position['quantity'],
                'gross_pnl': gross_pnl,
                'net_pnl': net_pnl,
                'pnl_pct': pnl_ratio * 100,
                'commission': commission_cost,
                'reason': reason
            }
            
            self.trades.append(trade)
            self.total_trades += 1
            
            if net_pnl > 0:
                self.winning_trades += 1
            else:
                self.losing_trades += 1
            
            self.current_position = None
            
            self.logger.debug(f"Pozisyon kapatıldı: {net_pnl:.2f} ({reason})")
            return True
            
        except Exception as e:
            self.logger.error(f"Pozisyon kapatma hatası: {e}")
            return False
    
    def check_position_exit(self, timestamp, current_price, stop_loss_pct, take_profit_pct):
        """Stop-loss ve take-profit kontrolü"""
        try:
            if not self.current_position:
                return
            
            position = self.current_position
            entry_price = position['entry_price']
            
            if position['type'] == 'BUY':
                # Long pozisyon
                stop_loss_price = entry_price * (1 - stop_loss_pct / 100)
                take_profit_price = entry_price * (1 + take_profit_pct / 100)
                
                if current_price <= stop_loss_price:
                    self.close_position(timestamp, current_price, "Stop Loss")
                elif current_price >= take_profit_price:
                    self.close_position(timestamp, current_price, "Take Profit")
            
            else:  # SELL
                # Short pozisyon
                stop_loss_price = entry_price * (1 + stop_loss_pct / 100)
                take_profit_price = entry_price * (1 - take_profit_pct / 100)
                
                if current_price >= stop_loss_price:
                    self.close_position(timestamp, current_price, "Stop Loss")
                elif current_price <= take_profit_price:
                    self.close_position(timestamp, current_price, "Take Profit")
            
        except Exception as e:
            self.logger.error(f"Position exit kontrol hatası: {e}")
    
    def calculate_portfolio_value(self, current_price):
        """Portföy değerini hesapla"""
        position_value = self.get_position_value(current_price)
        return self.balance + position_value
    
    def get_position_value(self, current_price):
        """Mevcut pozisyon değeri"""
        if not self.current_position:
            return 0.0
        
        position = self.current_position
        
        if position['type'] == 'BUY':
            current_value = position['quantity'] * current_price
        else:  # SELL (short)
            # Short pozisyon için değer hesabı
            pnl_ratio = (position['entry_price'] - current_price) / position['entry_price']
            current_value = position['position_size'] * (1 + pnl_ratio)
        
        return current_value
    
    def calculate_metrics(self):
        """Performans metriklerini hesapla"""
        try:
            if not self.trades:
                return {}
            
            # Temel metrikler
            final_balance = self.balance
            total_return = (final_balance - self.initial_balance) / self.initial_balance * 100
            
            # Trade istatistikleri
            win_rate = (self.winning_trades / self.total_trades * 100) if self.total_trades > 0 else 0
            
            pnl_list = [trade['net_pnl'] for trade in self.trades]
            pnl_pct_list = [trade['pnl_pct'] for trade in self.trades]
            
            avg_win = np.mean([pnl for pnl in pnl_list if pnl > 0]) if self.winning_trades > 0 else 0
            avg_loss = np.mean([pnl for pnl in pnl_list if pnl < 0]) if self.losing_trades > 0 else 0
            
            profit_factor = abs(avg_win * self.winning_trades / (avg_loss * self.losing_trades)) if avg_loss != 0 and self.losing_trades > 0 else 0
            
            # Sharpe ratio (basit hesaplama)
            if len(pnl_pct_list) > 1:
                sharpe_ratio = np.mean(pnl_pct_list) / np.std(pnl_pct_list) if np.std(pnl_pct_list) > 0 else 0
            else:
                sharpe_ratio = 0
            
            # Maximum drawdown
            equity_values = [eq['total_value'] for eq in self.equity_curve]
            if equity_values:
                peak = equity_values[0]
                max_drawdown = 0
                
                for value in equity_values:
                    if value > peak:
                        peak = value
                    drawdown = (peak - value) / peak * 100
                    if drawdown > max_drawdown:
                        max_drawdown = drawdown
            else:
                max_drawdown = 0
            
            metrics = {
                'initial_balance': self.initial_balance,
                'final_balance': final_balance,
                'total_return_pct': total_return,
                'total_trades': self.total_trades,
                'winning_trades': self.winning_trades,
                'losing_trades': self.losing_trades,
                'win_rate_pct': win_rate,
                'average_win': avg_win,
                'average_loss': avg_loss,
                'profit_factor': profit_factor,
                'total_commission': self.total_commission,
                'sharpe_ratio': sharpe_ratio,
                'max_drawdown_pct': max_drawdown,
                'total_pnl': sum(pnl_list),
                'best_trade': max(pnl_list) if pnl_list else 0,
                'worst_trade': min(pnl_list) if pnl_list else 0
            }
            
            return metrics
            
        except Exception as e:
            self.logger.error(f"Metrik hesaplama hatası: {e}")
            return {}
    
    def run_backtest(self, symbol, strategy_func, period="3mo", interval="5m", 
                     strategy_params=None, stop_loss_pct=2.0, take_profit_pct=3.0):
        """Tam backtest çalıştır"""
        try:
            self.logger.info(f"Backtest başlatılıyor: {symbol} ({period})")
            
            # Sonuçları sıfırla
            self.reset_results()
            
            # Geçmiş veriyi al
            data = self.get_historical_data(symbol, period, interval)
            if data is None:
                return None
            
            # Teknik göstergeleri hesapla
            data = self.calculate_technical_indicators(data)
            
            # Stratejiyi uygula
            data = self.apply_strategy(data, strategy_func, strategy_params)
            
            # Trading simülasyonu
            success = self.simulate_trading(data, stop_loss_pct, take_profit_pct)
            if not success:
                return None
            
            # Metrikleri hesapla
            metrics = self.calculate_metrics()
            
            # Sonuçları kaydet
            results = {
                'symbol': symbol,
                'period': period,
                'interval': interval,
                'strategy_params': strategy_params,
                'metrics': metrics,
                'trades': self.trades,
                'equity_curve': self.equity_curve,
                'data_points': len(data),
                'test_date': datetime.now().isoformat()
            }
            
            self.logger.info(f"Backtest tamamlandı: {self.total_trades} işlem, %{metrics.get('total_return_pct', 0):.2f} getiri")
            
            return results
            
        except Exception as e:
            self.logger.error(f"Backtest hatası: {e}")
            return None
    
    def save_results(self, results, filename=None):
        """Sonuçları dosyaya kaydet"""
        try:
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"backtests/backtest_{results['symbol']}_{timestamp}.json"
            
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            
            # JSON serializable hale getir
            results_copy = results.copy()
            
            # Datetime objelerini string'e çevir
            for trade in results_copy.get('trades', []):
                if 'entry_time' in trade:
                    trade['entry_time'] = str(trade['entry_time'])
                if 'exit_time' in trade:
                    trade['exit_time'] = str(trade['exit_time'])
            
            for eq in results_copy.get('equity_curve', []):
                if 'timestamp' in eq:
                    eq['timestamp'] = str(eq['timestamp'])
            
            with open(filename, 'w') as f:
                json.dump(results_copy, f, indent=2, default=str)
            
            self.logger.info(f"Sonuçlar kaydedildi: {filename}")
            return filename
            
        except Exception as e:
            self.logger.error(f"Sonuç kaydetme hatası: {e}")
            return None