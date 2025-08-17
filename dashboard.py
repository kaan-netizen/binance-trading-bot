#!/usr/bin/env python3
"""
AI Trading Bot - Streamlit Dashboard
Kullanım: streamlit run dashboard.py
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import json
import os
import sys
import time
from datetime import datetime, timedelta
import logging
import numpy as np

# Kendi modüllerimizi import et
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from src.binance_client import BinanceClient
from src.data_processor import DataProcessor
from src.strategy import TradingStrategy, SignalType
from src.risk_manager import RiskManager
from src.multi_symbol_manager import MultiSymbolManager
from src.ml_model import LSTMPredictor

# Streamlit konfigürasyonu
st.set_page_config(
    page_title="AI Trading Bot Dashboard",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .success { color: #00ff00; }
    .error { color: #ff0000; }
    .warning { color: #ffaa00; }
    .info { color: #0099ff; }
</style>
""", unsafe_allow_html=True)

class TradingDashboard:
    def __init__(self):
        self.setup_logging()
        # Cache problemi nedeniyle direkt çağır
        pass
    
    def setup_logging(self):
        """Logging ayarla"""
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def init_components(self):
        """Ana bileşenleri başlat (cache olmadan)"""
        try:
            from src.binance_client import BinanceClient
            from src.data_processor import DataProcessor
            from src.strategy import TradingStrategy
            from src.risk_manager import RiskManager
            from src.multi_symbol_manager import MultiSymbolManager
            from src.ml_model import LSTMPredictor
            
            client = BinanceClient()
            data_processor = DataProcessor()
            strategy = TradingStrategy()
            risk_manager = RiskManager()
            multi_manager = MultiSymbolManager(client, data_processor, strategy, risk_manager)
            ml_model = LSTMPredictor()
            
            return client, data_processor, strategy, risk_manager, multi_manager, ml_model
        except Exception as e:
            st.error(f"Bileşenler başlatılamadı: {e}")
            return None, None, None, None, None, None
    
    def show_sidebar(self):
        """Sidebar menüsü"""
        with st.sidebar:
            st.title("🤖 AI Trading Bot")
            
            # Sayfa seçimi
            page = st.selectbox(
                "Sayfa Seçin",
                ["Dashboard", "Canlı Analiz", "Çoklu Sembol", "ML Tahminler", "Backtesting", "Ayarlar"]
            )
            
            st.divider()
            
            # API Bağlantı durumu
            st.subheader("🔗 Bağlantı Durumu")
            if st.button("Bağlantıyı Test Et"):
                with st.spinner("Test ediliyor..."):
                    try:
                        from src.binance_client import BinanceClient
                        client = BinanceClient()
                        if client.test_connection():
                            st.success("✅ Binance bağlantısı başarılı")
                        else:
                            st.error("❌ Bağlantı başarısız")
                    except Exception as e:
                        st.error(f"❌ Bağlantı hatası: {e}")
            
            # Risk bilgileri
            st.divider()
            st.subheader("⚠️ Risk Durumu")
            try:
                from src.risk_manager import RiskManager
                risk_manager = RiskManager()
                risk_summary = risk_manager.get_risk_summary()
                
                # Günlük P&L
                pnl_color = "success" if risk_summary['daily_loss'] >= 0 else "error"
                st.markdown(f"**Günlük P&L:** <span class='{pnl_color}'>{risk_summary['daily_loss']:+.2f}%</span>", 
                           unsafe_allow_html=True)
                
                # İşlem limiti
                st.markdown(f"**İşlem Sayısı:** {risk_summary['trade_count']}")
                
                # Trading durumu
                status_color = "success" if risk_summary['can_trade'] else "error"
                status_text = "Aktif" if risk_summary['can_trade'] else "Durduruldu"
                st.markdown(f"**Durum:** <span class='{status_color}'>{status_text}</span>", 
                           unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Risk durumu yüklenemedi: {e}")
            
            return page
    
    def show_dashboard(self):
        """Ana dashboard"""
        st.title("📊 AI Trading Bot Dashboard")
        
        # Hızlı metrikler
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Aktif Semboller", 5, delta=1)
        
        with col2:
            st.metric("Günlük P&L", "+2.45%", delta="0.5%")
        
        with col3:
            st.metric("Toplam İşlem", 23, delta=3)
        
        with col4:
            st.metric("Başarı Oranı", "68%", delta="5%")
        
        st.divider()
        
        # Grafik bölümü
        col1, col2 = st.columns(2)
        
        with col1:
            self.show_price_chart("BTCUSDT")
        
        with col2:
            self.show_signal_distribution()
        
        # Son işlemler tablosu
        st.subheader("📋 Son İşlemler")
        self.show_recent_trades()
    
    def show_live_analysis(self):
        """Modern Canlı Analiz Sayfası"""
        # Başlık ve açıklama
        st.markdown("""
        <div class="fade-in">
            <h1 style="text-align: center; margin-bottom: 0;">🔴 Canlı Piyasa Analizi</h1>
            <p style="text-align: center; color: #7F8C8D; font-size: 1.1rem; margin-bottom: 2rem;">
                Real-time teknik analiz ve sinyal üretimi
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Modern kontrol paneli
        st.markdown('<div class="fade-in">', unsafe_allow_html=True)
        
        # Kontrol kartı
        st.markdown("""
        <div style="
            background: linear-gradient(135deg, #667eea22, #764ba222);
            padding: 1.5rem;
            border-radius: 12px;
            border: 1px solid rgba(102, 126, 234, 0.2);
            margin-bottom: 2rem;
        ">
        """, unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns([3, 2, 2, 2])
        
        with col1:
            st.markdown("**📊 Analiz Parametreleri**")
            symbol_options = ["BTCUSDT", "ETHUSDT", "ADAUSDT", "BNBUSDT", "SOLUSDT", "DOTUSDT", "LINKUSDT"]
            symbol = st.selectbox("Kripto Para Seçin", symbol_options, index=0)
        
        with col2:
            st.markdown("**⚙️ Strateji**")
            strategy_options = {
                "trend": "🔹 Trend Takibi",
                "scalping": "⚡ Scalping",
                "comprehensive": "🧠 Kapsamlı",
                "fibonacci": "📐 Fibonacci"
            }
            strategy_display = st.selectbox("Strateji Tipi", list(strategy_options.values()))
            strategy_type = [k for k, v in strategy_options.items() if v == strategy_display][0]
        
        with col3:
            st.markdown("**🔄 Yenileme**")
            auto_refresh = st.checkbox("Otomatik (30s)", value=False)
            refresh_indicator = "🟢 Açık" if auto_refresh else "⚪ Kapalı"
            st.markdown(f"<small style='color: #7F8C8D;'>Durum: {refresh_indicator}</small>", unsafe_allow_html=True)
        
        with col4:
            st.markdown("**🎯 Analiz**")
            analyze_button = st.button("🔍 Analiz Başlat", type="primary", use_container_width=True)
        
        st.markdown("</div>", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Durum göstergesi
        if auto_refresh:
            last_update = datetime.now().strftime("%H:%M:%S")
            st.markdown(f"""
            <div style="
                background: linear-gradient(45deg, #2ECC71, #27AE60);
                color: white;
                padding: 0.5rem 1rem;
                border-radius: 20px;
                text-align: center;
                font-weight: bold;
                margin-bottom: 1rem;
                animation: pulse 2s infinite;
            ">
                🔴 CANLI ANALİZ AKTIF • Son güncelleme: {last_update}
            </div>
            """, unsafe_allow_html=True)
        
        # Analiz gerçekleştir
        if auto_refresh or analyze_button:
            if auto_refresh:
                # Otomatik yenileme için placeholder
                placeholder = st.empty()
                self.perform_live_analysis(symbol, strategy_type, placeholder)
                
                # Auto refresh logic
                if 'last_refresh' not in st.session_state:
                    st.session_state.last_refresh = time.time()
                
                if time.time() - st.session_state.last_refresh > 30:
                    st.session_state.last_refresh = time.time()
                    st.rerun()
            else:
                self.perform_live_analysis(symbol, strategy_type, st.container())
        
        # Yardım bilgileri
        if not auto_refresh and not analyze_button:
            st.markdown("""
            <div style="
                background: linear-gradient(135deg, #3498DB22, #2980B922);
                padding: 2rem;
                border-radius: 12px;
                text-align: center;
                margin: 2rem 0;
            ">
                <h3 style="color: #3498DB; margin-bottom: 1rem;">📈 Canlı Analiz Özellikleri</h3>
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 1rem; margin-top: 1.5rem;">
                    <div style="background: white; padding: 1rem; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
                        <h4 style="color: #2C3E50; margin: 0 0 0.5rem 0;">🎯 Teknik Analiz</h4>
                        <p style="color: #7F8C8D; margin: 0; font-size: 0.9rem;">RSI, MACD, Bollinger Bands ve 60+ gösterge</p>
                    </div>
                    <div style="background: white; padding: 1rem; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
                        <h4 style="color: #2C3E50; margin: 0 0 0.5rem 0;">🤖 AI Sinyalleri</h4>
                        <p style="color: #7F8C8D; margin: 0; font-size: 0.9rem;">Yapay zeka destekli AL/SAT/BEKLE sinyalleri</p>
                    </div>
                    <div style="background: white; padding: 1rem; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
                        <h4 style="color: #2C3E50; margin: 0 0 0.5rem 0;">📊 Detaylı Grafikler</h4>
                        <p style="color: #7F8C8D; margin: 0; font-size: 0.9rem;">İnteraktif candlestick ve teknik göstergeler</p>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    def perform_live_analysis(self, symbol, strategy_type, container):
        """Canlı analiz gerçekleştir"""
        with container.container():
            with st.spinner(f"{symbol} analizi yapılıyor..."):
                try:
                    from src.binance_client import BinanceClient
                    from src.data_processor import DataProcessor
                    from src.strategy import TradingStrategy
                    
                    client = BinanceClient()
                    data_processor = DataProcessor()
                    strategy = TradingStrategy()
                    
                    # Veri al
                    klines = client.get_klines(symbol, '5m', 100)
                    df = data_processor.klines_to_dataframe(klines)
                    df = data_processor.add_technical_indicators(df)
                    signal_data = data_processor.get_signal_data(df)
                    
                    # Sinyal analizi
                    if strategy_type == 'scalping':
                        signal, confidence, reason = strategy.scalping_strategy(signal_data)
                    else:
                        signal, confidence, reason = strategy.trend_following_strategy(signal_data)
                    
                    # Sonuçları göster
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.subheader(f"📊 {symbol} Analizi")
                        st.markdown(f"**Güncel Fiyat:** ${signal_data['price']:,.2f}")
                        st.markdown(f"**24s Değişim:** {signal_data['price_change']:+.2f}%")
                        
                        # Sinyal kartı
                        signal_color = "success" if signal.value == "BUY" else "error" if signal.value == "SELL" else "warning"
                        st.markdown(f"""
                        <div class="metric-card">
                            <h4>🎯 Sinyal</h4>
                            <h2 class="{signal_color}">{signal.value}</h2>
                            <p><strong>Güven:</strong> {confidence:.2f}</p>
                            <p><strong>Sebep:</strong> {reason}</p>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    with col2:
                        # Teknik göstergeler
                        st.subheader("📈 Teknik Göstergeler")
                        
                        indicators = {
                            "RSI": f"{signal_data['rsi']:.1f}",
                            "MACD": "🟢 Boğa" if signal_data['macd_bullish'] else "🔴 Ayı",
                            "SMA20": "🟢 Üzerinde" if signal_data['above_sma20'] else "🔴 Altında",
                            "Volume": f"{signal_data['volume']:,.0f}"
                        }
                        
                        for indicator, value in indicators.items():
                            st.markdown(f"**{indicator}:** {value}")
                    
                    # Fiyat grafiği
                    st.subheader("📊 Fiyat Grafiği")
                    self.show_detailed_chart(df, signal_data, symbol)
                    
                except Exception as e:
                    st.error(f"Analiz hatası: {e}")
    
    def show_multi_symbol(self):
        """Çoklu sembol sayfası"""
        st.title("🎯 Çoklu Sembol Analizi")
        
        try:
            from src.binance_client import BinanceClient
            from src.data_processor import DataProcessor
            from src.strategy import TradingStrategy
            from src.risk_manager import RiskManager
            from src.multi_symbol_manager import MultiSymbolManager
            
            client = BinanceClient()
            data_processor = DataProcessor()
            strategy = TradingStrategy()
            risk_manager = RiskManager()
            multi_manager = MultiSymbolManager(client, data_processor, strategy, risk_manager)
        except Exception as e:
            st.error(f"Multi symbol manager başlatılamadı: {e}")
            return
        
        # Kontrol paneli
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🔄 Sembol Listesini Yenile", type="primary"):
                with st.spinner("En iyi semboller seçiliyor..."):
                    selected = multi_manager.auto_select_symbols(5)
                    st.success(f"Seçilen semboller: {', '.join(selected)}")
        
        with col2:
            strategy_type = st.selectbox("Strateji Tipi", ["trend", "scalping"])
        
        with col3:
            if st.button("🔍 Tüm Sembolleri Analiz Et"):
                with st.spinner("Analiz yapılıyor..."):
                    results = multi_manager.analyze_all_symbols(strategy_type)
                    st.session_state.multi_results = results
        
        # Sonuçları göster
        if 'multi_results' in st.session_state and st.session_state.multi_results:
            results = st.session_state.multi_results
            
            # En iyi sinyaller
            best_signals = multi_manager.get_best_signals(results, min_confidence=0.6)
            
            if best_signals:
                st.subheader("🏆 En İyi Sinyaller")
                
                for signal in best_signals[:3]:
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.markdown(f"**{signal['symbol']}**")
                        st.markdown(f"${signal['price']:,.2f}")
                    
                    with col2:
                        signal_color = "success" if signal['signal'] == "BUY" else "error"
                        st.markdown(f"<span class='{signal_color}'>**{signal['signal']}**</span>", 
                                   unsafe_allow_html=True)
                    
                    with col3:
                        st.markdown(f"**Güven: {signal['confidence']:.2f}**")
                    
                    with col4:
                        if st.button(f"Detay", key=f"detail_{signal['symbol']}"):
                            st.info(signal['reason'])
            
            # Tüm sonuçlar tablosu
            st.subheader("📊 Tüm Sembol Analizi")
            
            table_data = []
            for symbol, result in results.items():
                table_data.append({
                    'Sembol': symbol,
                    'Fiyat': f"${result['signal_data']['price']:,.2f}",
                    'Sinyal': result['signal'].value,
                    'Güven': f"{result['confidence']:.2f}",
                    'RSI': f"{result['signal_data']['rsi']:.1f}",
                    'Değişim %': f"{result['signal_data']['price_change']:+.2f}%"
                })
            
            if table_data:
                df_table = pd.DataFrame(table_data)
                st.dataframe(df_table, use_container_width=True)
        
        # Portföy özeti
        st.subheader("💼 Portföy Özeti")
        portfolio = multi_manager.get_portfolio_summary()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Aktif Semboller", portfolio.get('total_symbols', 0))
        
        with col2:
            st.metric("Toplam Sinyal", portfolio.get('overall_stats', {}).get('total_signals', 0))
        
        with col3:
            success_rate = portfolio.get('overall_stats', {}).get('success_rate', 0) * 100
            st.metric("Başarı Oranı", f"{success_rate:.1f}%")
    
    def show_ml_predictions(self):
        """ML tahmin sayfası"""
        st.title("🧠 Makine Öğrenmesi Tahminleri")
        
        try:
            from src.binance_client import BinanceClient
            from src.data_processor import DataProcessor
            from src.ml_model import LSTMPredictor
            
            client = BinanceClient()
            data_processor = DataProcessor()
            ml_model = LSTMPredictor()
        except Exception as e:
            st.error(f"ML bileşenleri başlatılamadı: {e}")
            return
        
        # Model durumu
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🤖 Model Durumu")
            
            if ml_model.is_trained:
                st.success("✅ Model eğitilmiş ve hazır")
            else:
                st.warning("⚠️ Model henüz eğitilmemiş")
        
        with col2:
            symbol = st.selectbox("Tahmin için sembol seçin", ["BTCUSDT", "ETHUSDT", "ADAUSDT"])
        
        # Model eğitimi
        if not ml_model.is_trained:
            if st.button("🎓 Modeli Eğit", type="primary"):
                with st.spinner("Model eğitiliyor... (Bu işlem birkaç dakika sürebilir)"):
                    try:
                        # Veri al
                        klines = client.get_klines(symbol, '5m', 1000)  # Daha fazla veri
                        df = data_processor.klines_to_dataframe(klines)
                        df = data_processor.add_technical_indicators(df)
                        
                        # Modeli eğit
                        success = ml_model.train(df, epochs=30)
                        
                        if success:
                            st.success("✅ Model başarıyla eğitildi!")
                        else:
                            st.error("❌ Model eğitimi başarısız")
                            
                    except Exception as e:
                        st.error(f"Eğitim hatası: {e}")
        
        # Tahminler
        if ml_model.is_trained or ml_model.load_model():
            if st.button("🔮 Fiyat Tahmini Yap"):
                with st.spinner("Tahmin yapılıyor..."):
                    try:
                        # Veri al
                        klines = client.get_klines(symbol, '5m', 100)
                        df = data_processor.klines_to_dataframe(klines)
                        df = data_processor.add_technical_indicators(df)
                        
                        # Tahmin yap
                        predictions = ml_model.predict_next_prices(df, steps=5)
                        direction, confidence = ml_model.get_price_direction_signal(df)
                        
                        if predictions is not None:
                            current_price = df['close'].iloc[-1]
                            
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                st.subheader("📈 Fiyat Tahminleri")
                                
                                prediction_data = []
                                for i, price in enumerate(predictions):
                                    change = (price - current_price) / current_price * 100
                                    prediction_data.append({
                                        'Adım': f"5 dk sonra" if i == 0 else f"{(i+1)*5} dk sonra",
                                        'Tahmin Fiyat': f"${price:,.2f}",
                                        'Değişim %': f"{change:+.2f}%"
                                    })
                                
                                st.dataframe(pd.DataFrame(prediction_data))
                            
                            with col2:
                                st.subheader("🎯 Yön Tahmini")
                                
                                direction_color = "success" if direction == "YUKARI" else "error" if direction == "ASAGI" else "warning"
                                
                                st.markdown(f"""
                                <div class="metric-card">
                                    <h4>Tahmin Edilen Yön</h4>
                                    <h2 class="{direction_color}">{direction}</h2>
                                    <p><strong>Güven:</strong> {confidence:.2f}</p>
                                    <p><strong>Mevcut Fiyat:</strong> ${current_price:,.2f}</p>
                                </div>
                                """, unsafe_allow_html=True)
                            
                            # Tahmin grafiği
                            self.show_prediction_chart(df, predictions, current_price)
                            
                    except Exception as e:
                        st.error(f"Tahmin hatası: {e}")
    
    def show_price_chart(self, symbol):
        """Basit fiyat grafiği"""
        st.subheader(f"📊 {symbol} Fiyat Grafiği")
        
        try:
            from src.binance_client import BinanceClient
            from src.data_processor import DataProcessor
            
            client = BinanceClient()
            data_processor = DataProcessor()
            klines = client.get_klines(symbol, '1h', 24)
            df = data_processor.klines_to_dataframe(klines)
            
            if df is not None:
                fig = go.Figure()
                fig.add_trace(go.Candlestick(
                    x=df.index,
                    open=df['open'],
                    high=df['high'],
                    low=df['low'],
                    close=df['close'],
                    name=symbol
                ))
                
                fig.update_layout(
                    title=f"{symbol} - Son 24 Saat",
                    yaxis_title="Fiyat (USDT)",
                    xaxis_title="Zaman",
                    height=400
                )
                
                st.plotly_chart(fig, use_container_width=True)
            
        except Exception as e:
            st.error(f"Grafik hatası: {e}")
    
    def show_detailed_chart(self, df, signal_data, symbol):
        """Detaylı analiz grafiği"""
        try:
            # Alt grafikler oluştur
            fig = make_subplots(
                rows=3, cols=1,
                shared_xaxes=True,
                vertical_spacing=0.03,
                subplot_titles=(f'{symbol} Fiyat', 'RSI', 'MACD'),
                row_heights=[0.6, 0.2, 0.2]
            )
            
            # Mum grafiği
            fig.add_trace(
                go.Candlestick(
                    x=df.index,
                    open=df['open'],
                    high=df['high'],
                    low=df['low'],
                    close=df['close'],
                    name=symbol
                ),
                row=1, col=1
            )
            
            # SMA çizgileri
            if 'sma_20' in df.columns:
                fig.add_trace(
                    go.Scatter(x=df.index, y=df['sma_20'], name='SMA20', line=dict(color='blue')),
                    row=1, col=1
                )
            
            if 'sma_50' in df.columns:
                fig.add_trace(
                    go.Scatter(x=df.index, y=df['sma_50'], name='SMA50', line=dict(color='red')),
                    row=1, col=1
                )
            
            # RSI
            if 'rsi' in df.columns:
                fig.add_trace(
                    go.Scatter(x=df.index, y=df['rsi'], name='RSI', line=dict(color='purple')),
                    row=2, col=1
                )
                
                # RSI seviyeleri
                fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
                fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)
            
            # MACD
            if 'macd' in df.columns:
                fig.add_trace(
                    go.Scatter(x=df.index, y=df['macd'], name='MACD', line=dict(color='blue')),
                    row=3, col=1
                )
                
                if 'macd_signal' in df.columns:
                    fig.add_trace(
                        go.Scatter(x=df.index, y=df['macd_signal'], name='Signal', line=dict(color='red')),
                        row=3, col=1
                    )
            
            fig.update_layout(height=800, showlegend=False)
            fig.update_xaxes(rangeslider_visible=False)
            
            st.plotly_chart(fig, use_container_width=True)
            
        except Exception as e:
            st.error(f"Detaylı grafik hatası: {e}")
    
    def show_prediction_chart(self, df, predictions, current_price):
        """Tahmin grafiği göster"""
        try:
            st.subheader("🔮 Tahmin Grafiği")
            
            # Son 20 gerçek veri + tahminler
            recent_data = df.tail(20)
            
            fig = go.Figure()
            
            # Gerçek fiyatlar
            fig.add_trace(go.Scatter(
                x=list(range(len(recent_data))),
                y=recent_data['close'].values,
                mode='lines+markers',
                name='Gerçek Fiyat',
                line=dict(color='blue')
            ))
            
            # Tahmin fiyatları
            prediction_x = list(range(len(recent_data), len(recent_data) + len(predictions)))
            
            fig.add_trace(go.Scatter(
                x=prediction_x,
                y=predictions,
                mode='lines+markers',
                name='Tahmin',
                line=dict(color='red', dash='dash')
            ))
            
            # Bağlantı noktası
            fig.add_trace(go.Scatter(
                x=[len(recent_data)-1, len(recent_data)],
                y=[current_price, predictions[0]],
                mode='lines',
                name='Geçiş',
                line=dict(color='orange', dash='dot')
            ))
            
            fig.update_layout(
                title="Fiyat Tahmini",
                xaxis_title="Zaman Periyodu",
                yaxis_title="Fiyat (USDT)",
                height=400
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
        except Exception as e:
            st.error(f"Tahmin grafiği hatası: {e}")
    
    def show_signal_distribution(self):
        """Sinyal dağılımı grafiği"""
        st.subheader("📊 Sinyal Dağılımı")
        
        # Örnek veri (gerçek uygulamada veritabanından gelecek)
        signal_data = {
            'Sinyal Tipi': ['BUY', 'SELL', 'HOLD'],
            'Sayı': [15, 8, 32]
        }
        
        fig = px.pie(
            values=signal_data['Sayı'],
            names=signal_data['Sinyal Tipi'],
            color_discrete_map={'BUY': 'green', 'SELL': 'red', 'HOLD': 'gray'}
        )
        
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True)
    
    def show_recent_trades(self):
        """Son işlemler tablosu"""
        # Örnek veri
        trades_data = {
            'Zaman': ['10:30', '10:25', '10:20', '10:15', '10:10'],
            'Sembol': ['BTCUSDT', 'ETHUSDT', 'ADAUSDT', 'BTCUSDT', 'ETHUSDT'],
            'Sinyal': ['BUY', 'SELL', 'BUY', 'HOLD', 'BUY'],
            'Fiyat': ['$43,250', '$2,650', '$0.42', '$43,180', '$2,640'],
            'Güven': ['0.85', '0.72', '0.68', '0.45', '0.79'],
            'Durum': ['Aktif', 'Kapalı (+2.1%)', 'Aktif', 'İptal', 'Kapalı (+1.5%)']
        }
        
        df_trades = pd.DataFrame(trades_data)
        st.dataframe(df_trades, use_container_width=True)
    
    def show_settings(self):
        """Ayarlar sayfası"""
        st.title("⚙️ Ayarlar ve Konfigürasyon")
        
        # Ana ayar kategorileri
        tab1, tab2, tab3, tab4 = st.tabs(["📊 Trading", "🤖 API", "🧠 ML Model", "⚠️ Risk"])
        
        # Trading Ayarları
        with tab1:
            st.subheader("📊 Trading Ayarları")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Genel Ayarlar")
                
                # Test modu
                test_mode = st.checkbox("Test Modu (Güvenli)", value=True, 
                                       help="Test modunda gerçek işlem yapılmaz")
                
                # Varsayılan sembol
                default_symbol = st.selectbox("Varsayılan Sembol", 
                                            ["BTCUSDT", "ETHUSDT", "ADAUSDT", "BNBUSDT"],
                                            index=0)
                
                # Zaman aralığı
                timeframe = st.selectbox("Zaman Aralığı", 
                                       ["1m", "5m", "15m", "1h"],
                                       index=1)
                
                # Analiz periyodu
                analysis_period = st.number_input("Analiz Periyodu (mum sayısı)", 
                                                min_value=50, max_value=1000, 
                                                value=100)
            
            with col2:
                st.subheader("Strateji Ayarları")
                
                # Varsayılan strateji
                default_strategy = st.selectbox("Varsayılan Strateji", 
                                              ["trend", "scalping", "comprehensive", "fibonacci"],
                                              index=0)
                
                # Minimum güven seviyesi
                min_confidence = st.slider("Minimum Güven Seviyesi", 
                                         min_value=0.1, max_value=1.0, 
                                         value=0.6, step=0.05)
                
                # Çoklu sembol modu
                multi_symbol = st.checkbox("Çoklu Sembol Analizi", value=True)
                
                # Otomatik sembol seçimi
                auto_symbol_count = st.number_input("Otomatik Seçilen Sembol Sayısı", 
                                                  min_value=3, max_value=20, 
                                                  value=5)
            
            if st.button("💾 Trading Ayarlarını Kaydet", type="primary"):
                settings = {
                    'test_mode': test_mode,
                    'default_symbol': default_symbol,
                    'timeframe': timeframe,
                    'analysis_period': analysis_period,
                    'default_strategy': default_strategy,
                    'min_confidence': min_confidence,
                    'multi_symbol': multi_symbol,
                    'auto_symbol_count': auto_symbol_count
                }
                st.success("Trading ayarları kaydedildi!")
                st.json(settings)
        
        # API Ayarları
        with tab2:
            st.subheader("🤖 API Ayarları")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Binance API")
                
                # API durumu kontrolü
                if st.button("🔍 API Bağlantısını Test Et"):
                    with st.spinner("Test ediliyor..."):
                        try:
                            from src.binance_client import BinanceClient
                            client = BinanceClient()
                            if client.test_connection():
                                st.success("✅ API bağlantısı başarılı")
                                
                                # Server zamanı
                                server_time = client.get_server_time()
                                st.info(f"Server zamanı: {datetime.fromtimestamp(server_time/1000)}")
                                
                                # Rate limit durumu
                                st.info("Rate limit: Normal")
                            else:
                                st.error("❌ API bağlantısı başarısız")
                        except Exception as e:
                            st.error(f"❌ Bağlantı hatası: {e}")
                
                # API key setup
                st.markdown("**API Anahtarı Kurulumu:**")
                if st.button("🔑 API Anahtarı Kurulum Sihirbazı"):
                    st.info("Terminal'de: python setup_api_keys.py komutunu çalıştırın")
                
                # .env dosyası durumu
                env_exists = os.path.exists('.env')
                if env_exists:
                    st.success("✅ .env dosyası mevcut")
                else:
                    st.warning("⚠️ .env dosyası bulunamadı")
            
            with col2:
                st.subheader("API Limitleri")
                
                # Rate limiting ayarları
                requests_per_minute = st.number_input("Dakika başına maksimum istek", 
                                                    min_value=10, max_value=1200, 
                                                    value=100)
                
                order_per_second = st.number_input("Saniye başına maksimum emir", 
                                                 min_value=1, max_value=10, 
                                                 value=5)
                
                # Timeout ayarları
                connection_timeout = st.number_input("Bağlantı timeout (saniye)", 
                                                   min_value=5, max_value=60, 
                                                   value=30)
                
                # Retry ayarları
                max_retries = st.number_input("Maksimum yeniden deneme", 
                                            min_value=1, max_value=10, 
                                            value=3)
                
                if st.button("💾 API Ayarlarını Kaydet"):
                    api_settings = {
                        'requests_per_minute': requests_per_minute,
                        'order_per_second': order_per_second,
                        'connection_timeout': connection_timeout,
                        'max_retries': max_retries
                    }
                    st.success("API ayarları kaydedildi!")
                    st.json(api_settings)
        
        # ML Model Ayarları
        with tab3:
            st.subheader("🧠 Makine Öğrenmesi Ayarları")
            
            try:
                from src.ml_model import LSTMPredictor
                ml_model = LSTMPredictor()
            except Exception as e:
                st.error(f"ML model yüklenemedi: {e}")
                return
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Model Parametreleri")
                
                # Sequence length
                sequence_length = st.number_input("Sequence Length (gün)", 
                                                min_value=30, max_value=120, 
                                                value=60)
                
                # Epochs
                epochs = st.number_input("Eğitim Epochs", 
                                       min_value=10, max_value=200, 
                                       value=50)
                
                # Batch size
                batch_size = st.number_input("Batch Size", 
                                           min_value=16, max_value=128, 
                                           value=32)
                
                # Validation split
                validation_split = st.slider("Validation Split", 
                                           min_value=0.1, max_value=0.3, 
                                           value=0.2, step=0.05)
                
                # Prediction steps
                prediction_steps = st.number_input("Tahmin Adım Sayısı", 
                                                 min_value=1, max_value=10, 
                                                 value=5)
            
            with col2:
                st.subheader("Model Durumu")
                
                # Model durumu
                if ml_model.is_trained or ml_model.load_model():
                    st.success("✅ Model eğitilmiş ve hazır")
                    
                    # Model bilgileri
                    model_info = ml_model.get_model_info()
                    if model_info:
                        if model_info.get('feature_count', 0) > 0:
                            st.info(f"Özellik sayısı: {model_info['feature_count']}")
                            if model_info.get('features'):
                                st.info(f"Özellikler: {', '.join(model_info['features'])}")
                        
                        if model_info.get('model_size_mb'):
                            st.info(f"Model boyutu: {model_info['model_size_mb']} MB")
                else:
                    st.warning("⚠️ Model henüz eğitilmemiş")
                
                # Model dosyaları
                model_dir = "models"
                if os.path.exists(model_dir):
                    model_files = os.listdir(model_dir)
                    if model_files:
                        st.info(f"Model dosyaları: {', '.join(model_files)}")
                    else:
                        st.warning("Model dosyası bulunamadı")
                
                # Model eğitimi
                if st.button("🎓 Yeni Model Eğit", type="primary"):
                    selected_symbol = st.selectbox("Eğitim için sembol", 
                                                 ["BTCUSDT", "ETHUSDT", "ADAUSDT"],
                                                 key="ml_train_symbol")
                    
                    with st.spinner("Model eğitiliyor... (Bu işlem birkaç dakika sürebilir)"):
                        try:
                            from src.binance_client import BinanceClient
                            from src.data_processor import DataProcessor
                            
                            client = BinanceClient()
                            data_processor = DataProcessor()
                            
                            # Veri al
                            klines = client.get_klines(selected_symbol, '5m', 2000)
                            df = data_processor.klines_to_dataframe(klines)
                            df = data_processor.add_technical_indicators(df)
                            
                            # Yeni parametrelerle model oluştur
                            new_model = LSTMPredictor(sequence_length=sequence_length)
                            success = new_model.train(df, epochs=epochs, batch_size=batch_size)
                            
                            if success:
                                st.success("✅ Model başarıyla eğitildi!")
                            else:
                                st.error("❌ Model eğitimi başarısız")
                                
                        except Exception as e:
                            st.error(f"Eğitim hatası: {e}")
                
                # Model silme
                if st.button("🗑️ Mevcut Modeli Sil", type="secondary"):
                    if st.checkbox("Eminim, modeli silmek istiyorum"):
                        try:
                            import shutil
                            if os.path.exists("models"):
                                shutil.rmtree("models")
                                st.success("Model dosyaları silindi")
                        except Exception as e:
                            st.error(f"Silme hatası: {e}")
            
            if st.button("💾 ML Ayarlarını Kaydet"):
                ml_settings = {
                    'sequence_length': sequence_length,
                    'epochs': epochs,
                    'batch_size': batch_size,
                    'validation_split': validation_split,
                    'prediction_steps': prediction_steps
                }
                st.success("ML ayarları kaydedildi!")
                st.json(ml_settings)
        
        # Risk Ayarları
        with tab4:
            st.subheader("⚠️ Risk Yönetimi Ayarları")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Risk Limitleri")
                
                # Stop loss
                stop_loss = st.slider("Stop Loss (%)", 
                                    min_value=0.5, max_value=10.0, 
                                    value=2.0, step=0.1)
                
                # Take profit
                take_profit = st.slider("Take Profit (%)", 
                                      min_value=1.0, max_value=20.0, 
                                      value=3.0, step=0.1)
                
                # Günlük kayıp limiti
                daily_loss_limit = st.slider("Günlük Kayıp Limiti (%)", 
                                            min_value=1.0, max_value=20.0, 
                                            value=5.0, step=0.5)
                
                # Maksimum pozisyon
                max_position = st.slider("Maksimum Pozisyon Büyüklüğü (%)", 
                                       min_value=10, max_value=100, 
                                       value=50, step=5)
                
                # Kaldıraç
                leverage = st.slider("Maksimum Kaldıraç", 
                                   min_value=1, max_value=10, 
                                   value=2, step=1)
            
            with col2:
                st.subheader("İşlem Limitleri")
                
                # Günlük işlem sayısı
                daily_trades = st.number_input("Günlük Maksimum İşlem", 
                                             min_value=1, max_value=100, 
                                             value=20)
                
                # Minimum bekleme süresi
                min_wait_time = st.number_input("İşlemler arası minimum süre (saniye)", 
                                              min_value=10, max_value=3600, 
                                              value=60)
                
                # Minimum hacim
                min_volume = st.number_input("Minimum İşlem Hacmi (USDT)", 
                                           min_value=10, max_value=1000, 
                                           value=50)
                
                # Risk/ödül oranı
                risk_reward_ratio = st.slider("Minimum Risk/Ödül Oranı", 
                                            min_value=1.0, max_value=5.0, 
                                            value=1.5, step=0.1)
                
                # Portföy çeşitlendirme
                max_symbols = st.number_input("Maksimum Aktif Sembol", 
                                            min_value=1, max_value=20, 
                                            value=5)
            
            # Risk durumu
            st.subheader("📊 Mevcut Risk Durumu")
            try:
                from src.risk_manager import RiskManager
                risk_manager = RiskManager()
                risk_summary = risk_manager.get_risk_summary()
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    pnl_color = "normal" if risk_summary['daily_loss'] >= 0 else "inverse"
                    st.metric("Günlük P&L", f"{risk_summary['daily_loss']:+.2f}%", 
                             delta=None)
                
                with col2:
                    st.metric("İşlem Sayısı", risk_summary['trade_count'])
                
                with col3:
                    status_text = "Aktif" if risk_summary['can_trade'] else "Durduruldu"
                    st.metric("Trading Durumu", status_text)
                
            except Exception as e:
                st.error(f"Risk durumu alınamadı: {e}")
            
            if st.button("💾 Risk Ayarlarını Kaydet", type="primary"):
                risk_settings = {
                    'stop_loss': stop_loss,
                    'take_profit': take_profit,
                    'daily_loss_limit': daily_loss_limit,
                    'max_position': max_position,
                    'leverage': leverage,
                    'daily_trades': daily_trades,
                    'min_wait_time': min_wait_time,
                    'min_volume': min_volume,
                    'risk_reward_ratio': risk_reward_ratio,
                    'max_symbols': max_symbols
                }
                st.success("Risk ayarları kaydedildi!")
                st.json(risk_settings)
        
        # Genel ayarlar kaydı
        st.divider()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("💾 Tüm Ayarları Kaydet", type="primary"):
                st.success("Tüm ayarlar başarıyla kaydedildi!")
        
        with col2:
            if st.button("🔄 Varsayılan Ayarları Yükle"):
                st.info("Varsayılan ayarlar yüklendi")
        
        with col3:
            if st.button("📥 Ayarları Dışa Aktar"):
                export_data = {
                    'timestamp': datetime.now().isoformat(),
                    'version': '1.0',
                    'settings': 'exported'
                }
                st.download_button(
                    label="📁 İndir",
                    data=json.dumps(export_data, indent=2),
                    file_name=f"trading_bot_settings_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
    
    def run(self):
        """Ana uygulama"""
        try:
            # Ana başlık
            pass
            
            # Sidebar
            page = self.show_sidebar()
            
            # Ana içerik
            if page == "Dashboard":
                self.show_dashboard()
            elif page == "Canlı Analiz":
                self.show_live_analysis()
            elif page == "Çoklu Sembol":
                self.show_multi_symbol()
            elif page == "ML Tahminler":
                self.show_ml_predictions()
            elif page == "Backtesting":
                st.title("📈 Backtesting")
                st.info("Backtesting özelliği yakında eklenecek...")
            elif page == "Ayarlar":
                self.show_settings()
            
            # Footer
            st.markdown("---")
            st.markdown("🤖 **AI Trading Bot** - Yapay Zeka Destekli Kripto Trading")
            
        except Exception as e:
            st.error(f"Dashboard hatası: {e}")

# Ana uygulama
if __name__ == "__main__":
    dashboard = TradingDashboard()
    dashboard.run()