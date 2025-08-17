import os
from binance.client import Client
from binance.exceptions import BinanceAPIException
from dotenv import load_dotenv
import logging

class BinanceClient:
    def __init__(self):
        load_dotenv()
        self.api_key = os.getenv('BINANCE_API_KEY')
        self.secret_key = os.getenv('BINANCE_SECRET_KEY')
        self.test_mode = os.getenv('TEST_MODE', 'True').lower() == 'true'
        
        if not self.api_key or not self.secret_key:
            raise ValueError("API anahtarları .env dosyasında tanımlanmalı!")
        
        # Test modunda Binance Testnet kullan
        if self.test_mode:
            self.client = Client(
                self.api_key, 
                self.secret_key,
                testnet=True
            )
        else:
            self.client = Client(self.api_key, self.secret_key)
    
    def test_connection(self):
        """API bağlantısını test et"""
        try:
            account_info = self.client.get_account()
            print(f"✅ Binance API bağlantısı başarılı!")
            print(f"Test Modu: {'Açık' if self.test_mode else 'Kapalı'}")
            print(f"Hesap durumu: {account_info['accountType']}")
            return True
        except BinanceAPIException as e:
            print(f"❌ API bağlantı hatası: {e}")
            return False
        except Exception as e:
            print(f"❌ Beklenmeyen hata: {e}")
            return False
    
    def get_price(self, symbol):
        """Belirtilen sembolün güncel fiyatını getir"""
        try:
            ticker = self.client.get_symbol_ticker(symbol=symbol)
            return float(ticker['price'])
        except Exception as e:
            logging.error(f"Fiyat alma hatası: {e}")
            return None
    
    def get_klines(self, symbol, interval, limit=100):
        """Mum verileri (candlestick) al"""
        try:
            klines = self.client.get_klines(
                symbol=symbol,
                interval=interval,
                limit=limit
            )
            return klines
        except Exception as e:
            logging.error(f"Kline verisi alma hatası: {e}")
            return None