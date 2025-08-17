import os
import json
import logging
import threading
import time
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List

class MultiSymbolManager:
    def __init__(self, binance_client, data_processor, strategy, risk_manager):
        self.client = binance_client
        self.data_processor = data_processor
        self.strategy = strategy
        self.risk_manager = risk_manager
        self.logger = logging.getLogger(__name__)
        
        # Varsayılan sembol listesi
        self.default_symbols = [
            'BTCUSDT', 'ETHUSDT', 'ADAUSDT', 'DOTUSDT', 'LINKUSDT',
            'LTCUSDT', 'BNBUSDT', 'XRPUSDT', 'SOLUSDT', 'MATICUSDT'
        ]
        
        # Aktif semboller ve durumları
        self.active_symbols = {}
        self.symbol_stats = {}
        self.position_tracker = {}
        
        # Konfigürasyon dosyası
        self.config_file = 'config/symbols_config.json'
        self.load_symbols_config()
        
        # Thread güvenliği için lock
        self.lock = threading.Lock()
    
    def load_symbols_config(self):
        """Sembol konfigürasyonunu yükle"""
        try:
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    self.active_symbols = config.get('active_symbols', {})
                    self.symbol_stats = config.get('symbol_stats', {})
            else:
                # Varsayılan konfigürasyon oluştur
                self.active_symbols = {symbol: True for symbol in self.default_symbols[:5]}
                self.symbol_stats = {symbol: self.init_symbol_stats() for symbol in self.active_symbols}
                self.save_symbols_config()
                
        except Exception as e:
            self.logger.error(f"Sembol config yükleme hatası: {e}")
            self.active_symbols = {'BTCUSDT': True}
            self.symbol_stats = {'BTCUSDT': self.init_symbol_stats()}
    
    def save_symbols_config(self):
        """Sembol konfigürasyonunu kaydet"""
        try:
            config = {
                'active_symbols': self.active_symbols,
                'symbol_stats': self.symbol_stats,
                'last_update': datetime.now().isoformat()
            }
            
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
                
        except Exception as e:
            self.logger.error(f"Sembol config kaydetme hatası: {e}")
    
    def init_symbol_stats(self):
        """Sembol için başlangıç istatistikleri"""
        return {
            'total_signals': 0,
            'buy_signals': 0,
            'sell_signals': 0,
            'successful_trades': 0,
            'failed_trades': 0,
            'total_pnl': 0.0,
            'last_signal': None,
            'last_price': 0.0,
            'volume_24h': 0.0,
            'price_change_24h': 0.0,
            'active': True
        }
    
    def get_top_volume_symbols(self, limit=10):
        """Volume'a göre en aktif sembolleri getir"""
        try:
            ticker_24h = self.client.client.get_ticker()
            
            # Sadece USDT çiftlerini al ve volume'a göre sırala
            usdt_pairs = [
                ticker for ticker in ticker_24h 
                if ticker['symbol'].endswith('USDT') and 
                float(ticker['quoteVolume']) > 10000000  # Min 10M USDT volume
            ]
            
            # Volume'a göre sırala
            sorted_pairs = sorted(
                usdt_pairs, 
                key=lambda x: float(x['quoteVolume']), 
                reverse=True
            )
            
            return [pair['symbol'] for pair in sorted_pairs[:limit]]
            
        except Exception as e:
            self.logger.error(f"Top volume semboller alınırken hata: {e}")
            return self.default_symbols[:limit]
    
    def analyze_symbol_performance(self, symbol):
        """Sembol performansını analiz et"""
        try:
            # 24 saatlik ticker bilgisi
            ticker = self.client.client.get_ticker(symbol=symbol)
            
            performance = {
                'symbol': symbol,
                'price': float(ticker['lastPrice']),
                'price_change_24h': float(ticker['priceChangePercent']),
                'volume_24h': float(ticker['quoteVolume']),
                'high_24h': float(ticker['highPrice']),
                'low_24h': float(ticker['lowPrice']),
                'trades_count': int(ticker['count']),
                'volatility': abs(float(ticker['priceChangePercent'])),
                'score': 0.0
            }
            
            # Performans skorunu hesapla
            volume_score = min(performance['volume_24h'] / 50000000, 1.0) * 30  # Max 30 puan
            volatility_score = min(performance['volatility'] / 10, 1.0) * 25  # Max 25 puan
            trades_score = min(performance['trades_count'] / 100000, 1.0) * 20  # Max 20 puan
            
            # Bot istatistikleri
            stats = self.symbol_stats.get(symbol, self.init_symbol_stats())
            success_rate = 0
            if stats['total_signals'] > 0:
                success_rate = stats['successful_trades'] / max(stats['total_signals'], 1)
            
            bot_score = success_rate * 25  # Max 25 puan
            
            performance['score'] = volume_score + volatility_score + trades_score + bot_score
            
            return performance
            
        except Exception as e:
            self.logger.error(f"{symbol} performans analizi hatası: {e}")
            return None
    
    def auto_select_symbols(self, max_symbols=5):
        """Otomatik olarak en iyi sembolleri seç"""
        try:
            self.logger.info("Otomatik sembol seçimi başlatılıyor...")
            
            # Tüm potansiyel sembolleri al
            potential_symbols = self.get_top_volume_symbols(20)
            
            # Her sembolü analiz et
            performances = []
            for symbol in potential_symbols:
                perf = self.analyze_symbol_performance(symbol)
                if perf:
                    performances.append(perf)
                time.sleep(0.1)  # API limit koruması
            
            # Skorlara göre sırala
            performances.sort(key=lambda x: x['score'], reverse=True)
            
            # En iyi sembolleri seç
            selected_symbols = [p['symbol'] for p in performances[:max_symbols]]
            
            # Aktif sembolleri güncelle
            self.active_symbols = {symbol: True for symbol in selected_symbols}
            
            # İstatistikleri güncelle
            for symbol in selected_symbols:
                if symbol not in self.symbol_stats:
                    self.symbol_stats[symbol] = self.init_symbol_stats()
            
            self.save_symbols_config()
            
            self.logger.info(f"Seçilen semboller: {selected_symbols}")
            return selected_symbols
            
        except Exception as e:
            self.logger.error(f"Otomatik sembol seçimi hatası: {e}")
            return list(self.active_symbols.keys())
    
    def analyze_single_symbol(self, symbol, strategy_name='trend'):
        """Tek sembol için analiz yap"""
        try:
            # Market verilerini al
            klines = self.client.get_klines(symbol, '5m', 100)
            if not klines:
                return None
            
            # Veriyi işle
            df = self.data_processor.klines_to_dataframe(klines)
            if df is None:
                return None
            
            df = self.data_processor.add_technical_indicators(df)
            signal_data = self.data_processor.get_signal_data(df)
            
            if not signal_data:
                return None
            
            # Strateji analizi
            if strategy_name == 'scalping':
                signal, confidence, reason = self.strategy.scalping_strategy(signal_data)
            else:
                signal, confidence, reason = self.strategy.trend_following_strategy(signal_data)
            
            # İstatistikleri güncelle
            with self.lock:
                if symbol not in self.symbol_stats:
                    self.symbol_stats[symbol] = self.init_symbol_stats()
                
                stats = self.symbol_stats[symbol]
                stats['total_signals'] += 1
                stats['last_signal'] = signal.value
                stats['last_price'] = signal_data['price']
                
                if signal.value == 'BUY':
                    stats['buy_signals'] += 1
                elif signal.value == 'SELL':
                    stats['sell_signals'] += 1
            
            return {
                'symbol': symbol,
                'signal': signal,
                'confidence': confidence,
                'reason': reason,
                'signal_data': signal_data,
                'analysis_time': datetime.now()
            }
            
        except Exception as e:
            self.logger.error(f"{symbol} analiz hatası: {e}")
            return None
    
    def analyze_all_symbols(self, strategy_name='trend', max_workers=5):
        """Tüm aktif semboller için paralel analiz"""
        try:
            active_symbol_list = [s for s, active in self.active_symbols.items() if active]
            
            if not active_symbol_list:
                self.logger.warning("Aktif sembol bulunamadı")
                return {}
            
            results = {}
            
            # ThreadPoolExecutor ile paralel analiz
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                future_to_symbol = {
                    executor.submit(self.analyze_single_symbol, symbol, strategy_name): symbol
                    for symbol in active_symbol_list
                }
                
                for future in future_to_symbol:
                    symbol = future_to_symbol[future]
                    try:
                        result = future.result(timeout=30)
                        if result:
                            results[symbol] = result
                    except Exception as e:
                        self.logger.error(f"{symbol} analiz timeout/hatası: {e}")
            
            # Konfigürasyonu kaydet
            self.save_symbols_config()
            
            return results
            
        except Exception as e:
            self.logger.error(f"Çoklu sembol analizi hatası: {e}")
            return {}
    
    def get_best_signals(self, analysis_results, min_confidence=0.6):
        """En iyi sinyalleri filtrele"""
        try:
            best_signals = []
            
            for symbol, result in analysis_results.items():
                if (result['signal'].value != 'HOLD' and 
                    result['confidence'] >= min_confidence):
                    
                    # Risk kontrolü
                    can_trade, _ = self.risk_manager.can_open_position(result['confidence'])
                    
                    if can_trade:
                        best_signals.append({
                            'symbol': symbol,
                            'signal': result['signal'].value,
                            'confidence': result['confidence'],
                            'price': result['signal_data']['price'],
                            'reason': result['reason']
                        })
            
            # Güven seviyesine göre sırala
            best_signals.sort(key=lambda x: x['confidence'], reverse=True)
            
            return best_signals
            
        except Exception as e:
            self.logger.error(f"En iyi sinyal filtreleme hatası: {e}")
            return []
    
    def get_portfolio_summary(self):
        """Portföy özetini getir"""
        try:
            summary = {
                'active_symbols': list(self.active_symbols.keys()),
                'total_symbols': len(self.active_symbols),
                'symbol_stats': {},
                'overall_stats': {
                    'total_signals': 0,
                    'total_trades': 0,
                    'success_rate': 0.0,
                    'total_pnl': 0.0
                }
            }
            
            total_signals = 0
            total_successful = 0
            total_pnl = 0.0
            
            for symbol, stats in self.symbol_stats.items():
                if symbol in self.active_symbols:
                    success_rate = 0
                    if stats['total_signals'] > 0:
                        success_rate = stats['successful_trades'] / stats['total_signals']
                    
                    summary['symbol_stats'][symbol] = {
                        'signals': stats['total_signals'],
                        'success_rate': success_rate,
                        'pnl': stats['total_pnl'],
                        'last_signal': stats['last_signal'],
                        'last_price': stats['last_price']
                    }
                    
                    total_signals += stats['total_signals']
                    total_successful += stats['successful_trades']
                    total_pnl += stats['total_pnl']
            
            if total_signals > 0:
                summary['overall_stats']['success_rate'] = total_successful / total_signals
            
            summary['overall_stats']['total_signals'] = total_signals
            summary['overall_stats']['total_trades'] = total_successful
            summary['overall_stats']['total_pnl'] = total_pnl
            
            return summary
            
        except Exception as e:
            self.logger.error(f"Portföy özeti hatası: {e}")
            return {}