#!/usr/bin/env fish
# Fish shell için dashboard başlatıcısı

echo "🐟 Fish Shell için AI Trading Bot Dashboard"
echo "=========================================="

# Virtual environment kontrolü
if not test -d venv
    echo "❌ Virtual environment bulunamadı!"
    echo "   Önce kurulum yapın: python -m venv venv"
    exit 1
end

# Streamlit kontrolü
if not test -f venv/bin/python
    echo "❌ Python interpreter bulunamadı!"
    exit 1
end

# Dashboard başlat
echo "🚀 Dashboard başlatılıyor..."
echo "📱 Tarayıcınızda http://localhost:8501 açın"
echo "🛑 Durdurmak için Ctrl+C basın"
echo ""

venv/bin/python run_advanced_bot.py --mode dashboard