# 📱 TELEGRAM ZEKA-BOT KURULUM REHBERİ

## 🚀 Adım 1: Telegram Bot Oluşturma

### BotFather ile Bot Oluşturma:
1. Telegram'da **@BotFather**'ı arayın ve sohbet başlatın
2. `/newbot` komutunu gönderin
3. Botunuz için bir isim seçin (örn: "Zeka Bot")
4. Botunuz için benzersiz bir kullanıcı adı seçin (örn: "zeka_ai_bot")
5. BotFather size bir **TOKEN** verecek - bunu saklayın!

### Token Örneği:
```
123456789:ABCdefGHIjklMNOpqrsTUVwxyz
```

## 🔧 Adım 2: Gerekli Kütüphaneleri Yükleme

PowerShell'de şu komutları çalıştırın:

```powershell
# Sanal ortam oluştur (opsiyonel ama önerilen)
python -m venv telegram_bot_env
telegram_bot_env\Scripts\activate

# Gerekli kütüphaneleri yükle
pip install python-telegram-bot==20.7
pip install asyncio
```

## ⚙️ Adım 3: Bot Token'ını Ayarlama

`telegram_zeka_bot.py` dosyasında şu satırı bulun:
```python
TOKEN = "YOUR_BOT_TOKEN_HERE"
```

Bunu BotFather'dan aldığınız token ile değiştirin:
```python
TOKEN = "123456789:ABCdefGHIjklMNOpqrsTUVwxyz"
```

## 🚀 Adım 4: Botu Başlatma

PowerShell'de bot klasörüne gidin ve çalıştırın:

```powershell
cd "c:\Users\muratnet\Desktop\yapayzekaPYtn.py"
python telegram_zeka_bot.py
```

## 📱 Adım 5: Bot ile Sohbet Etme

1. Telegram'da botunuzu arayın (kullanıcı adınızla)
2. `/start` komutunu gönderin
3. Botunuzla sohbet etmeye başlayın!

## 🎮 Mevcut Komutlar

### Temel Komutlar:
- `/start` - Botu başlat
- `/help` - Yardım menüsü
- `/profil` - Profilinizi görüntüle

### Oyun Komutları:
- `/oyun_sayi` - Sayı tahmin oyunu
- `/matematik` - Matematik soruları
- `/bilgi` - Bilgi yarışması
- `/espri` - Rastgele espri

### Bot Bilgileri:
- Normal mesajlarla sohbet edebilirsiniz
- Inline klavye ile kolay navigasyon
- Otomatik puan sistemi

## 🔒 Güvenlik Notları

1. **Token'ınızı asla paylaşmayın!**
2. Token'ı kodda hardcode etmek yerine environment variable kullanabilirsiniz
3. Bot'u public repository'e yüklerken token'ı gizleyin

## 🌟 Gelişmiş Özellikler

- ✅ Inline klavye menüleri
- ✅ Kullanıcı profil sistemi
- ✅ Puan ve seviye sistemi
- ✅ Oyun sistemi
- ✅ Akıllı yanıt sistemi

## 🆘 Sorun Giderme

### Bot yanıt vermiyor?
- Token'ın doğru olduğundan emin olun
- İnternet bağlantınızı kontrol edin
- Console'da hata mesajlarını inceleyin

### Kütüphane hataları?
```powershell
pip install --upgrade python-telegram-bot
```

### Permission hataları?
```powershell
# Admin olarak PowerShell açın veya:
pip install --user python-telegram-bot
```

## 🚀 Bot'u Sürekli Çalıştırma

### Windows'ta Sürekli Çalıştırma:
1. `bot_baslat.bat` dosyası oluşturun:
```batch
@echo off
cd /d "c:\Users\muratnet\Desktop\yapayzekaPYtn.py"
python telegram_zeka_bot.py
pause
```

2. Bu dosyayı çift tıklayarak botu başlatın

### Cloud'da Çalıştırma:
- **Heroku**: Ücretsiz hosting
- **Railway**: Kolay deployment
- **DigitalOcean**: VPS seçeneği

## 📞 Destek

Herhangi bir sorun yaşarsanız:
1. Console loglarını kontrol edin
2. Token'ın geçerli olduğundan emin olun
3. Kütüphanelerin güncel olduğunu kontrol edin

---
**🤖 ZEKA-BOT Telegram Edition - GitHub Copilot ile geliştirildi! ✨**