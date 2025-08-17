#!/usr/bin/env fish
# Fish shell için bot başlatıcısı

echo "🐟 Fish Shell için AI Trading Bot"
echo "================================"

# Virtual environment kontrolü
if not test -d venv
    echo "❌ Virtual environment bulunamadı!"
    echo "   Önce kurulum yapın: python -m venv venv"
    exit 1
end

# Seçenekleri göster
echo ""
echo "🎯 Hangi modu çalıştırmak istiyorsunuz?"
echo ""
echo "1. 🖥️  Web Dashboard (Önerilen)"
echo "2. 🤖 Klasik Bot (Trend)"
echo "3. ⚡ Klasik Bot (Scalping)"
echo "4. 🧠 Gelişmiş Bot (CLI)"
echo "5. 📈 Backtesting"
echo "6. 🧪 Sistem Testi"
echo ""

read -P "Seçiminizi yapın (1-6) [1]: " choice

# Varsayılan seçim
if test -z "$choice"
    set choice 1
end

echo ""

# Seçime göre çalıştır
switch $choice
    case 1
        echo "🚀 Web Dashboard başlatılıyor..."
        venv/bin/python run_advanced_bot.py --mode dashboard
    case 2
        echo "🤖 Trend stratejisi ile bot başlatılıyor..."
        venv/bin/python trading_bot.py --strategy trend
    case 3
        echo "⚡ Scalping stratejisi ile bot başlatılıyor..."
        venv/bin/python trading_bot.py --strategy scalping
    case 4
        echo "🧠 Gelişmiş bot başlatılıyor..."
        echo "   (Etkileşimli mod - bash gerekebilir)"
        venv/bin/python run_advanced_bot.py --mode cli
    case 5
        echo "📈 Backtesting modu başlatılıyor..."
        venv/bin/python run_advanced_bot.py --mode backtest
    case 6
        echo "🧪 Sistem testi başlatılıyor..."
        venv/bin/python test_full_system.py
    case '*'
        echo "❌ Geçersiz seçim: $choice"
        echo "   Lütfen 1-6 arası bir sayı girin"
        exit 1
end