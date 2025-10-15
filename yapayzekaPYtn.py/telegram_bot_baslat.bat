@echo off
echo.
echo =======================================
echo   📱 TELEGRAM ZEKA-BOT BAŞLATILIYOR 🚀
echo =======================================
echo.

cd /d "%~dp0"

echo 🔍 Gerekli kütüphaneler kontrol ediliyor...
python -c "import telegram" 2>nul
if errorlevel 1 (
    echo ❌ python-telegram-bot kütüphanesi bulunamadı!
    echo 📦 Yükleniyor...
    pip install python-telegram-bot==20.7
    if errorlevel 1 (
        echo ❌ Kütüphane yüklenemedi! Manuel olarak yükleyin:
        echo    pip install python-telegram-bot==20.7
        pause
        exit /b 1
    )
)

echo ✅ Kütüphaneler hazır!
echo.
echo 🤖 Telegram botu başlatılıyor...
echo 💡 Bot'u durdurmak için Ctrl+C basın
echo.

python telegram_zeka_bot.py

echo.
echo 👋 Bot kapatıldı. Herhangi bir tuşa basın...
pause >nul