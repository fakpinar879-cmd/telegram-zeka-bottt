@echo off
echo Windows Servisi kurulumu baslatiliyor...

REM Gerekli paketleri yukle
pip install pywin32

REM Servisi kur
python telegram_bot_service.py install

REM Servisi baslat
python telegram_bot_service.py start

echo Servis basariyla kuruldu ve baslatildi!
echo Servis durumunu kontrol etmek icin: services.msc
pause