#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ZEKA-BOT Telegram Edition
GitHub Copilot ile geliştirilmiş akıllı Telegram botu
"""

import os
import sys
import json
import random
import datetime
import pickle
from collections import defaultdict
import asyncio
import schedule
import time
import threading
import logging

print("🔄 Kütüphaneler yükleniyor...")

# Telegram import'ları - gelişmiş hata kontrolü ve IDE uyumluluğu
try:
    import telegram
    print(f"🔍 Telegram kütüphanesi bulundu: {telegram.__file__}")
    
    # Ana import'lar
    from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
    from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ChatMemberHandler, filters, ContextTypes
    
    print(f"✅ Telegram Bot API {telegram.__version__} yüklendi!")
    
    # Import test et
    test_app = Application
    test_update = Update
    print("✅ Tüm Telegram sınıfları erişilebilir!")
    
except ImportError as e:
    print("❌ HATA: Telegram kütüphanesi import edilemiyor!")
    print("🔧 Çözüm adımları:")
    print("1. pip install python-telegram-bot==21.5")
    print("2. Python versiyonunu kontrol edin (3.8+)")
    print("3. Virtual environment kullanıyorsanız aktif edin")
    print("4. VS Code Python interpreter'ını kontrol edin")
    print(f"📋 Detaylı hata: {e}")
    print(f"🐍 Python versiyonu: {sys.version}")
    print("⏹️ Program sonlandırılıyor...")
    input("Devam etmek için Enter'a basın...")
    sys.exit(1)
except Exception as e:
    print(f"❌ Beklenmeyen hata: {e}")
    print("🔧 Kütüphane yüklü ama erişilemiyor. IDE'yi yeniden başlatın.")
    sys.exit(1)

# Ana bot sınıfından kalıtım al
try:
    from yapay_zeka_bot import YapayZekaBot
    print("✅ Ana bot sınıfı yüklendi!")
except ImportError as e:
    print("❌ HATA: yapay_zeka_bot.py dosyası bulunamadı!")
    print("🔧 Lütfen yapay_zeka_bot.py dosyasının aynı klasörde olduğundan emin olun.")
    print(f"📂 Mevcut dizin: {os.getcwd()}")
    print(f"📋 Detaylı hata: {e}")
    sys.exit(1)

print("🚀 Tüm kütüphaneler başarıyla yüklendi!")

class TelegramZekaBot(YapayZekaBot):
    def __init__(self, token):
        super().__init__("TELEGRAM-ZEKA-BOT")
        self.token = token
        self.application = None
        self.kullanici_verileri = defaultdict(dict)
        
        # Grup yönetimi için veriler
        self.grup_listesi = defaultdict(dict)  # Botun bulunduğu gruplar
        self.grup_mesaj_ayarlari = defaultdict(dict)  # Grup mesaj ayarları
        self.aktif_grup_broadcasts = []  # Aktif grup yayınları
        
        # Otomatik aktiflik paylaşım ayarları
        self.otomatik_aktiflik_aktif = True
        self.aktiflik_paylasim_saati = "20:00"
        self.scheduler_thread = None
        self.scheduler_running = False
        self.application = None  # Application referansı için
        
        # Grup çağırma ayarları
        self.grup_cagirma_aktif = True
        self.cagirma_komutlari = ["zeka", "bot", "zekabot", "@zekabot"]
        self.cagirma_yanitlari = [
            "🤖 Evet, buradayım! Nasıl yardımcı olabilirim?",
            "👋 Merhaba! Ben ZEKA-BOT, size nasıl yardım edebilirim?",
            "⚡ Çağırınca geliyorum! Ne yapabilirim sizin için?",
            "🎯 Hazırım! Hangi konuda yardıma ihtiyacınız var?",
            "🚀 ZEKA-BOT aktif! Komutlarım için /help yazın!"
        ]
        
        # Oyun timer'ları için storage
        self.game_timers = {}  # user_id -> asyncio.Task
        self.GAME_TIMEOUT = 20  # 20 saniye - kullanıcıların rahat cevap verebilmesi için
        
        # Telegram özel mesajları
        self.telegram_mesajlari = {
            "hosgeldin": """
🤖 **ZEKA-BOT TELEGRAM EDİTİON** 🚀

Merhaba {isim}! Ben senin akıllı Telegram arkadaşın!
GitHub Copilot ile geliştirilmiş gelişmiş AI botuyum! ✨

🎯 **Özelliklerim:**
• 🎮 Eğlenceli interaktif oyunlar  
• 📚 Bilgi yarışması ve test
•  Başarı ve seviye sistemi
• � İstatistik takibi

🎮 **Hızlı Oyun:** Aşağıdaki butonlardan direkt oyun başlat!
🎯 Sayı Tahmin • 🧮 Matematik • 🤔 Bilgi Yarışması

⚠️ **Not:** Sadece komutlara ve oyun butonlarına yanıt veriyorum.
Serbest sohbet özelliği şu anda kapalı.
            """,
            
            "yardim": """
🆘 **KAPSAMLI YARDIM MENÜSÜ** 

🔥 **Temel Komutlar:**
/start - Ana menüyü aç
/help - Bu yardım kılavuzu
/profil - Kişisel profilin ve istatistiklerin
/istatistik - Detaylı bot performans verileri

🎮 **Oyun Komutları:**
/oyun_sayi - 🎯 Sayı tahmin oyunu (1-100)
/matematik - 🧮 Matematik soruları (4 işlem)
/bilgi - 🤔 Genel kültür bilgi yarışması
/espri - 😄 Rastgele programlama esprileri

🎵 **Müzik Komutları:**
/muzik_oneri - 🎼 Rastgele müzik önerisi
/muzik_bilgi - 📚 Müzik türleri hakkında bilgi
/muzik_oyun - 🎯 Müzik bilgi yarışması
/playlist - 🎧 Temaya göre çalma listesi
/muzik_trivia - 📻 İlginç müzik bilgileri
/muzik_dinle - 🎶 Müzik dinleme menüsü

🏢 **Grup Yönetim Komutları:**
/grup_listesi - 📋 Bağlı grupları listele
/grup_mesaj - 📢 Belirli gruba mesaj gönder
/grup_broadcast - 📡 Tüm gruplara toplu mesaj
/grup_istatistik - 📊 Grup istatistikleri
/grup_yonetim - 🏢 Grup yönetim menüsü
/aktif_uyeler - 👥 Grup aktif üyeler raporu (sadece grupta)

🤖 **Bot Bilgi Komutları:**
/hakkimda - Bot özellikleri ve sürüm bilgisi
/copilot - GitHub Copilot geliştirme hikayesi
/ortaklik - İnsan-AI işbirliği detayları

⚙️ **Gelişmiş Özellikler:**
/hatirlatma - Zamanlı hatırlatma sistemi
/tema - Görsel tema değiştirme
/gercek - İlginç bilimsel gerçekler
/gunun_sozu - Günlük motivasyon sözleri

🏆 **Başarı Sistemi:**
Oyunları oynayarak deneyim puan kazan!
- Matematik: +10 puan
- Sayı Tahmin: +15-50 puan (performansa göre)
- Bilgi Yarışması: +15 puan
- Sohbet: Her mesaj +1 puan

📊 **Seviye Sistemi:**
• 0-99 puan: 🌱 Başlangıç
• 100-499 puan: 📚 Orta
• 500-999 puan: 🎓 İleri  
• 1000+ puan: 👑 Uzman

💬 **Sohbet İpuçları:**
- Benimle doğal dilde konuş
- Sorular sorabilirsin
- Fikirlerini paylaşabilirsin
- Yardım isteyebilirsin

🔧 **Sorun mu var?** Bana "yardım" yaz!
            """
        }
        
        # Oyun durumları (kullanıcı bazlı)
        self.kullanici_oyunlari = defaultdict(lambda: {
            "sayi_tahmin": {"aktif": False, "sayi": 0, "deneme": 0},
            "matematik": {"aktif": False, "soru": "", "cevap": 0}
        })
        
        # Veri dosya yolları
        self.kullanici_veri_dosyasi = "kullanici_verileri.pkl"
        self.grup_veri_dosyasi = "grup_verileri.pkl"
        
        # Verileri yükle
        self.verileri_yukle()

    def verileri_yukle(self):
        """Tüm verileri dosyalardan yükle"""
        try:
            # Kullanıcı verilerini yükle
            try:
                with open(self.kullanici_veri_dosyasi, 'rb') as f:
                    self.kullanici_verileri = pickle.load(f)
                print("✅ Kullanıcı verileri başarıyla yüklendi!")
            except FileNotFoundError:
                print("📝 Kullanıcı veri dosyası bulunamadı, yeni dosya oluşturulacak.")
            except Exception as e:
                print(f"⚠️ Kullanıcı verileri yükleme hatası: {e}")
                
            # Grup verilerini yükle
            try:
                with open(self.grup_veri_dosyasi, 'rb') as f:
                    self.grup_listesi = pickle.load(f)
                print("✅ Grup verileri başarıyla yüklendi!")
            except FileNotFoundError:
                print("📝 Grup veri dosyası bulunamadı, yeni dosya oluşturulacak.")
            except Exception as e:
                print(f"⚠️ Grup verileri yükleme hatası: {e}")
                
        except Exception as e:
            print(f"❌ Genel veri yükleme hatası: {e}")

    def verileri_kaydet(self):
        """Tüm verileri dosyalara kaydet"""
        try:
            # Kullanıcı verilerini kaydet
            try:
                with open(self.kullanici_veri_dosyasi, 'wb') as f:
                    pickle.dump(dict(self.kullanici_verileri), f)
                print("💾 Kullanıcı verileri kaydedildi!")
            except Exception as e:
                print(f"⚠️ Kullanıcı verileri kaydetme hatası: {e}")
                
            # Grup verilerini kaydet
            try:
                with open(self.grup_veri_dosyasi, 'wb') as f:
                    pickle.dump(dict(self.grup_listesi), f)
                print("💾 Grup verileri kaydedildi!")
            except Exception as e:
                print(f"⚠️ Grup verileri kaydetme hatası: {e}")
                
        except Exception as e:
            print(f"❌ Genel veri kaydetme hatası: {e}")

    async def start_game_timer(self, user_id, chat_id, context, game_type):
        """Oyun için 3 saniye timer başlat"""
        try:
            # Önceki timer'ı iptal et
            if user_id in self.game_timers:
                self.game_timers[user_id].cancel()
            
            # Yeni timer başlat
            self.game_timers[user_id] = asyncio.create_task(
                self._game_timeout_handler(user_id, chat_id, context, game_type)
            )
        except Exception as e:
            print(f"⚠️ Timer başlatma hatası: {e}")
    
    async def cancel_game_timer(self, user_id):
        """Oyun timer'ını iptal et"""
        try:
            if user_id in self.game_timers:
                self.game_timers[user_id].cancel()
                del self.game_timers[user_id]
        except Exception as e:
            print(f"⚠️ Timer iptal hatası: {e}")
    
    async def _game_timeout_handler(self, user_id, chat_id, context, game_type):
        """3 saniye sonra oyunu sonlandır"""
        try:
            await asyncio.sleep(self.GAME_TIMEOUT)
            
            # Oyunu sonlandır
            await self._end_game_timeout(user_id, chat_id, context, game_type)
            
            # Timer'ı temizle
            if user_id in self.game_timers:
                del self.game_timers[user_id]
                
        except asyncio.CancelledError:
            # Timer iptal edildi (normal durum - kullanıcı cevap verdi)
            pass
        except Exception as e:
            print(f"⚠️ Timer handler hatası: {e}")
    
    async def _end_game_timeout(self, user_id, chat_id, context, game_type):
        """Zaman aşımı nedeniyle oyunu sonlandır"""
        try:
            # Aktif oyun verilerini temizle
            if game_type == "matematik":
                if "aktif_matematik_oyunu" in self.kullanici_verileri[user_id]:
                    del self.kullanici_verileri[user_id]["aktif_matematik_oyunu"]
            elif game_type == "sayi":
                if "aktif_sayi_oyunu" in self.kullanici_verileri[user_id]:
                    del self.kullanici_verileri[user_id]["aktif_sayi_oyunu"]
            elif game_type == "bilgi":
                if "aktif_bilgi_sorusu" in self.kullanici_verileri[user_id]:
                    del self.kullanici_verileri[user_id]["aktif_bilgi_sorusu"]
            
            # Kullanıcıya bilgilendirme mesajı gönder
            timeout_message = f"⏰ **Süre Doldu!**\n\n🎮 {game_type.title()} oyunu {self.GAME_TIMEOUT} saniye içinde cevap verilmediği için sonlandı.\n\n✨ Yeni bir oyun başlatmak için komutları kullanabilirsin!"
            
            await context.bot.send_message(
                chat_id=chat_id,
                text=timeout_message,
                parse_mode='Markdown'
            )
            
        except Exception as e:
            print(f"⚠️ Timeout sonlandırma hatası: {e}")

    def olustur_klavye(self, butonlar):
        """Inline klavye oluştur"""
        keyboard = []
        for satir in butonlar:
            klavye_satiri = []
            for buton in satir:
                klavye_satiri.append(InlineKeyboardButton(buton["text"], callback_data=buton["callback"]))
            keyboard.append(klavye_satiri)
        return InlineKeyboardMarkup(keyboard)

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Start komutu - Gelişmiş karşılama"""
        # CallbackQuery veya Update objesi olabilir
        if hasattr(update, 'callback_query') and update.callback_query:
            user_id = update.callback_query.from_user.id
            user_name = update.callback_query.from_user.first_name or "Arkadaş"
            callback_query = update.callback_query
        elif hasattr(update, 'from_user'):
            user_id = update.from_user.id
            user_name = update.from_user.first_name or "Arkadaş"
            callback_query = update
        else:
            user_id = update.effective_user.id
            user_name = update.effective_user.first_name or "Arkadaş"
            callback_query = None
        
        # Kullanıcı profilini oluştur veya güncelle
        if user_id not in self.kullanici_verileri:
            self.kullanici_verileri[user_id] = {
                "isim": user_name,
                "kayit_tarihi": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                "mesaj_sayisi": 0,
                "deneyim_puani": 0,
                "seviye": "Başlangıç",
                "basarilar": [],
                "son_giris": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                "toplam_giris": 1
            }
            # Yeni kullanıcı karşılama mesajı
            welcome_msg = self.telegram_mesajlari["hosgeldin"].format(isim=user_name)
        else:
            # Mevcut kullanıcı geri dönüş mesajı
            self.kullanici_verileri[user_id]["son_giris"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
            
            # Güvenli erişim - eksik anahtarları ekle
            if "toplam_giris" not in self.kullanici_verileri[user_id]:
                self.kullanici_verileri[user_id]["toplam_giris"] = 1
            else:
                self.kullanici_verileri[user_id]["toplam_giris"] += 1
            
            seviye = self.kullanici_verileri[user_id].get("seviye", "Başlangıç")
            puan = self.kullanici_verileri[user_id].get("deneyim_puani", 0)
            
            welcome_msg = f"""
🎉 **Tekrar Hoş Geldin {user_name}!** 

📊 **Durumun:**
• Seviye: {seviye} ({puan} puan)
• Giriş Sayısı: {self.kullanici_verileri[user_id]["toplam_giris"]}
• Son Giriş: {self.kullanici_verileri[user_id]["son_giris"]}

� **Hızlı Oyun:** Aşağıdaki butonlardan direkt oyun başlat!
            """
        
        # Dinamik ana menü klavyesi - Direkt oyunlar görünür
        keyboard = self.olustur_klavye([
            [{"text": "� Sayı Tahmin", "callback": "oyun_sayi"}, {"text": "🧮 Matematik", "callback": "oyun_matematik"}],
            [{"text": "� Bilgi Yarışması", "callback": "oyun_bilgi"}, {"text": "😄 Espri", "callback": "oyun_espri"}],
            [{"text": "🎵 Müzik Menüsü", "callback": "muzik_menu"}, {"text": "🤖 AI Sohbet", "callback": "sohbet_baslat"}],
            [{"text": "👤 Profilim", "callback": "profil"}, {"text": "📈 İstatistikler", "callback": "istatistik"}],
            [{"text": "🏆 Başarılarım", "callback": "basarilar"}, {"text": "🎯 Günlük Hedef", "callback": "gunluk_hedef"}],
            [{"text": "⚙️ Ayarlar", "callback": "ayarlar"}, {"text": "🆘 Yardım", "callback": "yardim"}]
        ])
        
        # Mesaj gönderme - callback query veya message
        if callback_query and hasattr(callback_query, 'edit_message_text'):
            await callback_query.edit_message_text(
                welcome_msg,
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(
                welcome_msg,
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
        
        # İlk kullanım için bonus puan
        if self.kullanici_verileri[user_id]["mesaj_sayisi"] == 0:
            self.kullanici_verileri[user_id]["deneyim_puani"] += 5
            bonus_msg = "🎁 **Hoş Geldin Bonusu!** +5 deneyim puanı kazandın! 🌟"
            
            if callback_query and hasattr(callback_query, 'from_user'):
                # CallbackQuery için mesaj gönder
                await context.bot.send_message(
                    chat_id=callback_query.from_user.id,
                    text=bonus_msg,
                    parse_mode='Markdown'
                )
            else:
                await update.message.reply_text(
                    bonus_msg,
                    parse_mode='Markdown'
                )

    async def test_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Test komutu - Komutların çalışıp çalışmadığını test eder"""
        user_name = update.effective_user.first_name or "Kullanıcı"
        await update.message.reply_text(
            f"✅ **TEST BAŞARILI!** 🎉\n\n"
            f"Merhaba {user_name}! Bot komutlarına yanıt veriyor.\n\n"
            f"📝 **Kullanılabilir komutlar:**\n"
            f"• /start - Ana menü\n"
            f"• /help - Yardım\n" 
            f"• /test - Bu test komutu\n\n"
            f"🎮 **Oyunlar için:** /start komutunu kullanın ve butonlara tıklayın!",
            parse_mode='Markdown'
        )

    async def test_gunaydin_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Günaydın mesajını test et - hemen tüm gruplara gönderir"""
        try:
            await update.message.reply_text("🌅 Günaydın mesajı gönderiliyor...")
            await self.gunaydin_mesaji_gonder()
            await update.message.reply_text("✅ Günaydın mesajı tüm gruplara gönderildi!")
        except Exception as e:
            await update.message.reply_text(f"❌ Hata: {e}")

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Yardım komutu"""
        await update.message.reply_text(
            self.telegram_mesajlari["yardim"],
            parse_mode='Markdown'
        )

    async def profil_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Profil komutu"""
        # CallbackQuery veya Update objesi kontrolü
        if hasattr(update, 'from_user'):
            user_id = update.from_user.id
        else:
            user_id = update.effective_user.id
            
        profil = self.kullanici_verileri.get(user_id, {})
        
        profil_text = f"""
👤 **PROFİLİN**

📛 İsim: {profil.get('isim', 'Bilinmiyor')}
📅 Kayıt: {profil.get('kayit_tarihi', 'Bilinmiyor')}
💬 Mesaj: {profil.get('mesaj_sayisi', 0)}
⭐ Puan: {profil.get('deneyim_puani', 0)}
📊 Seviye: {profil.get('seviye', 'Başlangıç')}
🏆 Başarı: {len(profil.get('basarilar', []))}
        """
        
        # Mesaj gönderme yöntemi
        if hasattr(update, 'from_user'):
            # CallbackQuery için
            await context.bot.send_message(
                chat_id=update.from_user.id,
                text=profil_text,
                parse_mode='Markdown'
            )
        else:
            # Normal Update için
            await update.message.reply_text(profil_text, parse_mode='Markdown')

    async def espri_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Espri komutu"""
        espri = self.espri_anlat()
        await update.message.reply_text(f"😄 {espri}")

    async def matematik_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Matematik komutu - Grup ve özel sohbet desteği"""
        # CallbackQuery veya Update objesi kontrolü
        if hasattr(update, 'from_user'):
            user_id = update.from_user.id
            chat_id = update.from_user.id
            user_name = update.from_user.first_name or "Oyuncu"
        else:
            user_id = update.effective_user.id
            chat_id = update.effective_chat.id
            user_name = update.effective_user.first_name or "Oyuncu"
        
        # Grup kontrolü
        is_group = hasattr(update, 'effective_chat') and update.effective_chat.type in ['group', 'supergroup']
        
        # Kullanıcı verilerini kontrol et ve oluştur
        if user_id not in self.kullanici_verileri:
            self.kullanici_verileri[user_id] = {
                "isim": user_name,
                "katilim_tarihi": datetime.datetime.now().isoformat(),
                "mesaj_sayisi": 0,
                "deneyim_puani": 0,
                "seviye": "Başlangıç",
                "basarilar": []
            }
        
        # Matematik sorusu oluştur
        islem_tipi = random.choice(['+', '-', '*'])
        if islem_tipi == '+':
            a, b = random.randint(1, 50), random.randint(1, 50)
            cevap = a + b
            soru = f"{a} + {b} = ?"
        elif islem_tipi == '-':
            a, b = random.randint(10, 50), random.randint(1, 10)
            cevap = a - b
            soru = f"{a} - {b} = ?"
        else:
            a, b = random.randint(1, 12), random.randint(1, 12)
            cevap = a * b
            soru = f"{a} × {b} = ?"
        
        self.kullanici_oyunlari[user_id]["matematik"]["aktif"] = True
        self.kullanici_oyunlari[user_id]["matematik"]["soru"] = soru
        self.kullanici_oyunlari[user_id]["matematik"]["cevap"] = cevap
        
        # Oyunu Bitir butonu ekle
        keyboard = self.olustur_klavye([
            [{"text": "❌ Oyunu Bitir", "callback": f"bitir_matematik_{user_id}"}]
        ])
        
        if is_group:
            mesaj_text = f"🧮 **Matematik Yarışması - {user_name}**\n\n📊 {user_name} için soru:\n`{soru}`\n\n🏆 Cevabını yaz! Diğer üyeler de yarışabilir!\n\n❌ Oyunu bitirmek için butona tıkla!"
        else:
            mesaj_text = f"🧮 **Matematik Sorusu:**\n\n`{soru}`\n\nCevabını yaz!\n\n❌ Oyunu bitirmek istersen butona tıkla!"
        
        # Mesaj gönderme yöntemi
        if hasattr(update, 'from_user'):
            # CallbackQuery için - message.chat.id kullan
            target_chat_id = update.message.chat.id
            
            await context.bot.send_message(
                chat_id=target_chat_id,
                text=mesaj_text,
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
            
            # 3 saniye timer başlat
            await self.start_game_timer(user_id, target_chat_id, context, "matematik")
        else:
            # Normal Update için
            await update.message.reply_text(mesaj_text, reply_markup=keyboard, parse_mode='Markdown')
            
            # 3 saniye timer başlat
            await self.start_game_timer(user_id, update.effective_chat.id, context, "matematik")

    async def sayi_tahmin_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Sayı tahmin oyunu - Grup ve özel sohbet desteği"""
        # CallbackQuery veya Update objesi kontrolü
        if hasattr(update, 'from_user'):
            user_id = update.from_user.id
            chat_id = update.from_user.id
            user_name = update.from_user.first_name or "Oyuncu"
        else:
            user_id = update.effective_user.id
            chat_id = update.effective_chat.id
            user_name = update.effective_user.first_name or "Oyuncu"
        
        # Grup kontrolü
        is_group = hasattr(update, 'effective_chat') and update.effective_chat.type in ['group', 'supergroup']
        
        # Kullanıcı verilerini kontrol et ve oluştur
        if user_id not in self.kullanici_verileri:
            self.kullanici_verileri[user_id] = {
                "isim": user_name,
                "katilim_tarihi": datetime.datetime.now().isoformat(),
                "mesaj_sayisi": 0,
                "deneyim_puani": 0,
                "seviye": "Başlangıç",
                "basarilar": []
            }
        
        sayi = random.randint(1, 100)
        self.kullanici_oyunlari[user_id]["sayi_tahmin"]["aktif"] = True
        self.kullanici_oyunlari[user_id]["sayi_tahmin"]["sayi"] = sayi
        self.kullanici_oyunlari[user_id]["sayi_tahmin"]["deneme"] = 0
        
        # Oyunu Bitir butonu ekle
        keyboard = self.olustur_klavye([
            [{"text": "❌ Oyunu Bitir", "callback": f"bitir_sayi_tahmin_{user_id}"}]
        ])
        
        if is_group:
            mesaj_text = f"🎮 **Sayı Tahmin Oyunu - {user_name}**\n\n🎯 {user_name}, 1-100 arası bir sayı tuttum!\n📝 Tahminini bu grupta yaz! Diğer üyeler de takip edebilir!\n\n🏆 Hadi bakalım kaç denemede bulacaksın?\n\n❌ Oyunu bitirmek için butona tıkla!"
        else:
            mesaj_text = "🎮 **Sayı Tahmin Oyunu Başladı!**\n\n1-100 arası bir sayı tuttum!\nHadi tahmin et! 🎯\n\n❌ Oyunu bitirmek istersen butona tıkla!"
        
        # Mesaj gönderme yöntemi
        if hasattr(update, 'from_user'):
            # CallbackQuery için - message.chat.id kullan
            target_chat_id = update.message.chat.id
            
            await context.bot.send_message(
                chat_id=target_chat_id,
                text=mesaj_text,
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
            
            # 3 saniye timer başlat
            await self.start_game_timer(user_id, target_chat_id, context, "sayi")
        else:
            # Normal Update için
            await update.message.reply_text(mesaj_text, reply_markup=keyboard, parse_mode='Markdown')
            
            # 3 saniye timer başlat
            await self.start_game_timer(user_id, update.effective_chat.id, context, "sayi")

    async def muzik_oneri_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Müzik önerisi komutu"""
        muzik_onerisi = self.muzik_onerisi()
        
        # CallbackQuery veya Update objesi kontrolü
        if hasattr(update, 'from_user'):
            await context.bot.send_message(
                chat_id=update.from_user.id,
                text=muzik_onerisi,
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(muzik_onerisi, parse_mode='Markdown')

    async def muzik_bilgi_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Müzik bilgisi komutu"""
        muzik_bilgisi = self.muzik_bilgisi()
        
        # CallbackQuery veya Update objesi kontrolü
        if hasattr(update, 'from_user'):
            await context.bot.send_message(
                chat_id=update.from_user.id,
                text=muzik_bilgisi,
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(muzik_bilgisi, parse_mode='Markdown')

    async def muzik_oyun_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Müzik oyunu komutu"""
        # CallbackQuery veya Update objesi kontrolü
        if hasattr(update, 'from_user'):
            user_id = update.from_user.id
            chat_id = update.from_user.id
        else:
            user_id = update.effective_user.id
            chat_id = update.effective_chat.id
        
        oyun_mesaji = self.muzik_oyunu_baslat()
        
        # Kullanıcı oyun durumunu sakla
        if user_id not in self.kullanici_verileri:
            self.kullanici_verileri[user_id] = {"isim": "Kullanıcı"}
        
        self.kullanici_verileri[user_id]["aktif_muzik_oyunu"] = True
        
        # Mesaj gönderme yöntemi
        if hasattr(update, 'from_user'):
            await context.bot.send_message(
                chat_id=chat_id,
                text=oyun_mesaji,
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(oyun_mesaji, parse_mode='Markdown')

    async def playlist_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Playlist komutu"""
        playlist = self.muzik_playlist_olustur()
        
        # CallbackQuery veya Update objesi kontrolü
        if hasattr(update, 'from_user'):
            await context.bot.send_message(
                chat_id=update.from_user.id,
                text=playlist,
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(playlist, parse_mode='Markdown')

    async def muzik_trivia_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Müzik trivia komutu"""
        trivia = self.muzik_trivia()
        
        # CallbackQuery veya Update objesi kontrolü
        if hasattr(update, 'from_user'):
            await context.bot.send_message(
                chat_id=update.from_user.id,
                text=trivia
            )
        else:
            await update.message.reply_text(trivia)

    async def muzik_dinle_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Müzik dinleme komutu"""
        fake_query = type('CallbackQuery', (), {
            'from_user': update.effective_user,
            'message': update.message,
            'edit_message_text': update.message.reply_text
        })()
        await self.muzik_dinle_menu(fake_query, context)

    async def muzik_dinle_menu(self, query, context):
        """Müzik dinleme menüsü"""
        keyboard = self.olustur_klavye([
            [{"text": "🎵 Pop Müzik", "callback": "dinle_pop"}, {"text": "🎸 Rock Müzik", "callback": "dinle_rock"}],
            [{"text": "🎺 Jazz Müzik", "callback": "dinle_jazz"}, {"text": "🎻 Klasik Müzik", "callback": "dinle_klasik"}],
            [{"text": "🎤 Türkçe Müzik", "callback": "dinle_turkce"}, {"text": "🌍 Dünya Müziği", "callback": "dinle_dunya"}],
            [{"text": "🎧 Lofi/Chill", "callback": "dinle_lofi"}, {"text": "🎊 Dans Müziği", "callback": "dinle_dans"}],
            [{"text": "🔙 Müzik Menüsü", "callback": "muzik_menu"}]
        ])
        
        await query.edit_message_text(
            "🎶 **MÜZİK DİNLE** 🎶\n\n🎵 Hangi tür müzik dinlemek istiyorsun?\n\n✨ Seçtiğin türe göre sana özel şarkılar önereceğim!",
            reply_markup=keyboard,
            parse_mode='Markdown'
        )

    async def youtube_link_gonder(self, query, context):
        """YouTube müzik linkleri gönder"""
        youtube_linkler = {
            "pop": [
                "🎵 **Ed Sheeran - Shape of You**\nhttps://youtu.be/JGwWNGJdvx8",
                "🎵 **Dua Lipa - Levitating**\nhttps://youtu.be/TUVcZfQe-Kw",
                "🎵 **The Weeknd - Blinding Lights**\nhttps://youtu.be/4NRXx6U8ABQ"
            ],
            "rock": [
                "🎸 **Queen - Bohemian Rhapsody**\nhttps://youtu.be/fJ9rUzIMcZQ",
                "🎸 **AC/DC - Thunderstruck**\nhttps://youtu.be/v2AC41dglnM",
                "🎸 **Imagine Dragons - Believer**\nhttps://youtu.be/7wtfhZwyrcc"
            ],
            "turkce": [
                "🎤 **Tarkan - Şımarık**\nhttps://youtu.be/r6p1oO4La4k",
                "🎤 **Sezen Aksu - Şarkı Söylemek Lazım**\nhttps://youtu.be/jw6nFsxMr4Q",
                "🎤 **Mor ve Ötesi - Deli**\nhttps://youtu.be/vIcggAm3WrE"
            ]
        }
        
        import random
        kategori = random.choice(list(youtube_linkler.keys()))
        sarki = random.choice(youtube_linkler[kategori])
        
        keyboard = self.olustur_klavye([
            [{"text": "🔄 Başka Şarkı", "callback": "youtube_link"}],
            [{"text": "🔙 Müzik Menüsü", "callback": "muzik_menu"}]
        ])
        
        await query.edit_message_text(
            f"🎬 **YOUTUBE MÜZİK** 🎬\n\n{sarki}\n\n📱 Linke tıklayarak YouTube'da dinleyebilirsin!\n\n🎵 Başka bir şarkı istersen 'Başka Şarkı' butonuna bas!",
            reply_markup=keyboard,
            parse_mode='Markdown'
        )

    async def muzik_dinle_gonder(self, query, context, data):
        """Seçilen türe göre müzik gönder"""
        tur = data.replace("dinle_", "")
        
        # Müzik önerileri ve YouTube linkleri
        muzik_veritabani = {
            "pop": {
                "baslik": "🎵 **POP MÜZİK**",
                "sarkilar": [
                    "🎤 **Dua Lipa - Levitating**\n🎵 Enerjik pop ritmi ile dans etmeye hazır mısın?\n🔗 https://youtu.be/TUVcZfQe-Kw",
                    "🎤 **Ed Sheeran - Perfect**\n🎵 Romantik ve duygusal bir pop şarkısı\n🔗 https://youtu.be/2Vv-BfVoq4g",
                    "🎤 **The Weeknd - Blinding Lights**\n🎵 Modern pop'un en iyi örneklerinden\n🔗 https://youtu.be/4NRXx6U8ABQ",
                    "🎤 **Ariana Grande - 7 rings**\n🎵 Güçlü vokal performansı ile büyüleyen şarkı\n🔗 https://youtu.be/QYh6mYIJG2Y"
                ]
            },
            "rock": {
                "baslik": "🎸 **ROCK MÜZİK**",
                "sarkilar": [
                    "🎸 **Queen - Bohemian Rhapsody**\n🎵 Rock müziğin efsanevi şaheseri\n🔗 https://youtu.be/fJ9rUzIMcZQ",
                    "🎸 **AC/DC - Thunderstruck**\n🎵 Güçlü gitar riffleri ile enerji dolu\n🔗 https://youtu.be/v2AC41dglnM",
                    "🎸 **Imagine Dragons - Believer**\n🎵 Modern rock'ın en güçlü şarkılarından\n🔗 https://youtu.be/7wtfhZwyrcc",
                    "🎸 **Linkin Park - In The End**\n🎵 Nu-metal'in unutulmaz klasiği\n🔗 https://youtu.be/eVTXPUF4Oz4"
                ]
            },
            "jazz": {
                "baslik": "🎺 **JAZZ MÜZİK**",
                "sarkilar": [
                    "🎺 **Miles Davis - Kind of Blue**\n🎵 Jazz'ın en önemli albümünden\n🔗 https://youtu.be/ylXk1LBvIqU",
                    "🎺 **Billie Holiday - Strange Fruit**\n🎵 Derin anlamı olan jazz klasiği\n🔗 https://youtu.be/Web007rzSOI",
                    "🎺 **John Coltrane - A Love Supreme**\n🎵 Spiritüel jazz deneyimi\n🔗 https://youtu.be/ll3CMgiUPuU",
                    "🎺 **Ella Fitzgerald - Summertime**\n🎵 Jazz vokalinin en güzel örneği\n🔗 https://youtu.be/MIDOmSQJqLU"
                ]
            },
            "klasik": {
                "baslik": "🎻 **KLASİK MÜZİK**",
                "sarkilar": [
                    "🎻 **Beethoven - 9. Senfoni**\n🎵 Klasik müziğin en büyük eseri\n🔗 https://youtu.be/t3217H8JppI",
                    "🎻 **Mozart - Eine kleine Nachtmusik**\n🎵 Zarafet ve güzelliğin simgesi\n🔗 https://youtu.be/hHkKJfcBXcw",
                    "🎻 **Chopin - Nocturne Op.9 No.2**\n🎵 Romantik dönemin incisi\n🔗 https://youtu.be/9E6b3swbnWg",
                    "🎻 **Vivaldi - Four Seasons**\n🎵 Doğanın müzikteki yansıması\n🔗 https://youtu.be/GRxofEmo3HA"
                ]
            },
            "turkce": {
                "baslik": "🎤 **TÜRKÇE MÜZİK**",
                "sarkilar": [
                    "🎤 **Tarkan - Şımarık**\n🎵 Türk pop'unun dünyaca ünlü şarkısı\n🔗 https://youtu.be/r6p1oO4La4k",
                    "🎤 **Sezen Aksu - Şarkı Söylemek Lazım**\n🎵 Türk müziğinin kraliçesinden\n🔗 https://youtu.be/jw6nFsxMr4Q",
                    "🎤 **Mor ve Ötesi - Deli**\n🎵 Türk rock'ının en sevilen şarkısı\n🔗 https://youtu.be/vIcggAm3WrE",
                    "🎤 **Nilüfer - Show Yapma**\n🎵 80'lerin unutulmaz klasiği\n🔗 https://youtu.be/1iJg4-rmb0c"
                ]
            },
            "dunya": {
                "baslik": "🌍 **DÜNYA MÜZİĞİ**",
                "sarkilar": [
                    "🌍 **Luis Fonsi - Despacito**\n🎵 Latin müziğinin global fenomeni\n🔗 https://youtu.be/kJQP7kiw5Fk",
                    "🌍 **BTS - Dynamite**\n🎵 K-Pop'un dünya çapındaki başarısı\n🔗 https://youtu.be/gdZLi9oWNZg",
                    "🌍 **Shakira - Waka Waka**\n🎵 Dünya Kupası'nın unutulmaz şarkısı\n🔗 https://youtu.be/pRpeEdMmmQ0",
                    "🌍 **Andrea Bocelli - Con te partirò**\n🎵 İtalyan operasının modern klasiği\n🔗 https://youtu.be/4L_yCwFD6Jo"
                ]
            },
            "lofi": {
                "baslik": "🎧 **LOFI/CHILL MÜZİK**",
                "sarkilar": [
                    "🎧 **Lofi Hip Hop Study Mix**\n🎵 Çalışma ve rahatlama için mükemmel\n🔗 https://youtu.be/5qap5aO4i9A",
                    "🎧 **ChilledCow - Lofi Stream**\n🎵 24/7 chill müzik akışı\n🔗 https://youtu.be/5qap5aO4i9A",
                    "🎧 **Nujabes - Aruarian Dance**\n🎵 Lofi hip hop'un öncüsü\n🔗 https://youtu.be/TUwRGPxCG_Y",
                    "🎧 **J Dilla - Donuts**\n🎵 Beat making'in sanat eseri\n🔗 https://youtu.be/fC3Cthm0HFU"
                ]
            },
            "dans": {
                "baslik": "🎊 **DANS MÜZİĞİ**",
                "sarkilar": [
                    "🎊 **David Guetta - Titanium**\n🎵 Dans pistlerinin vazgeçilmezi\n🔗 https://youtu.be/JRfuAukYTKg",
                    "🎊 **Calvin Harris - Feel So Close**\n🎵 EDM'nin en sevilen parçası\n🔗 https://youtu.be/dGghkjpNCQ8",
                    "🎊 **Swedish House Mafia - Don't You Worry Child**\n🎵 Progressive house'un şaheseri\n🔗 https://youtu.be/1y6smkh6c-0",
                    "🎊 **Avicii - Wake Me Up**\n🎵 Electronic müziğin duygusal yüzü\n🔗 https://youtu.be/IcrbM1l_BoI"
                ]
            }
        }
        
        if tur in muzik_veritabani:
            import random
            muzik_info = muzik_veritabani[tur]
            secilen_sarki = random.choice(muzik_info["sarkilar"])
            
            keyboard = self.olustur_klavye([
                [{"text": "🔄 Başka Şarkı", "callback": f"dinle_{tur}"}],
                [{"text": "🎶 Müzik Dinle", "callback": "muzik_dinle"}, {"text": "🔗 YouTube Link", "callback": "youtube_link"}],
                [{"text": "🔙 Müzik Menüsü", "callback": "muzik_menu"}]
            ])
            
            await query.edit_message_text(
                f"{muzik_info['baslik']} 🎶\n\n{secilen_sarki}\n\n📱 **Nasıl dinlerim?**\n🔗 Linke tıkla → YouTube'da aç\n🎧 Kulaklığını tak ve keyif al!\n\n🎵 Başka şarkı istersen 'Başka Şarkı' butonuna bas!",
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
        else:
            await query.edit_message_text(
                "❌ Üzgünüm, bu müzik türü henüz mevcut değil.",
                parse_mode='Markdown'
            )

    async def bilgi_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Bilgi yarışması - Grup ve özel sohbet desteği"""
        soru_data = random.choice(self.bilgi_sorulari)
        
        # CallbackQuery veya Update objesi kontrolü
        if hasattr(update, 'from_user'):
            user_id = update.from_user.id
            chat_id = update.from_user.id
            user_name = update.from_user.first_name or "Oyuncu"
        else:
            user_id = update.effective_user.id
            chat_id = update.effective_chat.id
            user_name = update.effective_user.first_name or "Oyuncu"
        
        # Grup kontrolü
        is_group = hasattr(update, 'effective_chat') and update.effective_chat.type in ['group', 'supergroup']
        
        # Kullanıcı verilerini kontrol et ve oluştur
        if user_id not in self.kullanici_verileri:
            self.kullanici_verileri[user_id] = {
                "isim": user_name,
                "katilim_tarihi": datetime.datetime.now().isoformat(),
                "mesaj_sayisi": 0,
                "deneyim_puani": 0,
                "seviye": "Başlangıç",
                "basarilar": []
            }
        
        # Kullanıcıya özel bilgi sorusu sakla
        self.kullanici_verileri[user_id]["aktif_bilgi_sorusu"] = soru_data
        
        # Oyunu Bitir butonu ekle
        keyboard = self.olustur_klavye([
            [{"text": "❌ Oyunu Bitir", "callback": f"bitir_bilgi_{user_id}"}]
        ])
        
        if is_group:
            mesaj_text = f"🤔 **Bilgi Yarışması - {user_name}**\n\n📚 {user_name} için soru:\n{soru_data['soru']}\n\n🏆 Cevabını yaz! Kim daha hızlı?\n\n❌ Oyunu bitirmek için butona tıkla!"
        else:
            mesaj_text = f"🤔 **Bilgi Sorusu:**\n\n{soru_data['soru']}\n\nCevabını yaz!\n\n❌ Oyunu bitirmek istersen butona tıkla!"
        
        # Mesaj gönderme yöntemi
        if hasattr(update, 'from_user'):
            # CallbackQuery için - message.chat.id kullan
            target_chat_id = update.message.chat.id
            
            await context.bot.send_message(
                chat_id=target_chat_id,
                text=mesaj_text,
                parse_mode='Markdown',
                reply_markup=keyboard
            )
            
            # 3 saniye timer başlat
            await self.start_game_timer(user_id, target_chat_id, context, "bilgi")
        else:
            # Normal Update için
            await update.message.reply_text(mesaj_text, parse_mode='Markdown', reply_markup=keyboard)
            
            # 3 saniye timer başlat
            await self.start_game_timer(user_id, update.effective_chat.id, context, "bilgi")

    async def callback_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Callback query handler - Gelişmiş menü sistemi"""
        query = update.callback_query
        await query.answer()
        
        user_id = query.from_user.id
        data = query.data
        
        # Oyunu Bitir butonları için kontrol
        if data.startswith("bitir_"):
            game_type = data.split("_")[1]  # matematik, sayi_tahmin, bilgi
            game_user_id = int(data.split("_")[2])
            
            # Sadece oyunu başlatan kullanıcı bitirebilir
            if user_id == game_user_id:
                # Timer'ı iptal et
                await self.cancel_game_timer(user_id)
                
                # Aktif oyun verilerini temizle
                if game_type == "matematik":
                    if "aktif_matematik_oyunu" in self.kullanici_verileri[user_id]:
                        del self.kullanici_verileri[user_id]["aktif_matematik_oyunu"]
                elif game_type == "sayi" and len(data.split("_")) > 3:  # bitir_sayi_tahmin_userid
                    if "aktif_sayi_oyunu" in self.kullanici_verileri[user_id]:
                        del self.kullanici_verileri[user_id]["aktif_sayi_oyunu"]
                elif game_type == "bilgi":
                    if "aktif_bilgi_sorusu" in self.kullanici_verileri[user_id]:
                        del self.kullanici_verileri[user_id]["aktif_bilgi_sorusu"]
                
                # Kullanıcıya bilgi ver
                await query.edit_message_text(
                    f"❌ **Oyun Bitti!**\n\n🎮 {game_type.title()} oyununu bitirdin.\n\n✨ İstediğin zaman yeni bir oyun başlatabilirsin!",
                    parse_mode='Markdown'
                )
            else:
                await query.answer("❌ Bu oyunu sadece başlatan kişi bitirebilir!", show_alert=True)
            return
        
        if data == "oyun_menu":
            keyboard = self.olustur_klavye([
                [{"text": "🎯 Sayı Tahmin", "callback": "oyun_sayi"}, {"text": "🧮 Matematik", "callback": "oyun_matematik"}],
                [{"text": "🤔 Bilgi Yarışması", "callback": "oyun_bilgi"}, {"text": "😄 Espri", "callback": "oyun_espri"}],
                [{"text": "🏆 Turnuva Modu", "callback": "turnuva"}, {"text": "📊 Oyun İstatistikleri", "callback": "oyun_stats"}],
                [{"text": "🔙 Ana Menü", "callback": "ana_menu"}]
            ])
            
            await query.edit_message_text(
                "🎮 **OYUN MERKEZİ**\n\nHangi oyunu oynamak istiyorsun?\n\n🏆 Her oyun deneyim puanı kazandırır!",
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
            
        elif data == "muzik_menu":
            keyboard = self.olustur_klavye([
                [{"text": "🎵 Müzik Önerisi", "callback": "muzik_oneri"}, {"text": "🎼 Müzik Bilgisi", "callback": "muzik_bilgi"}],
                [{"text": "🎯 Müzik Oyunu", "callback": "muzik_oyun"}, {"text": "📻 Müzik Trivia", "callback": "muzik_trivia"}],
                [{"text": "🎧 Playlist Oluştur", "callback": "playlist"}, {"text": "🎤 Şarkı Analizi", "callback": "sarki_analiz"}],
                [{"text": "� Müzik Dinle", "callback": "muzik_dinle"}, {"text": "🔗 YouTube Link", "callback": "youtube_link"}],
                [{"text": "�🎪 Rastgele Tür", "callback": "rastgele_tur"}, {"text": "🏆 Müzik Başarıları", "callback": "muzik_basari"}],
                [{"text": "🔙 Ana Menü", "callback": "ana_menu"}]
            ])
            
            await query.edit_message_text(
                "🎵 **MÜZİK MERKEZİ** 🎵\n\nMüzik dünyasına hoş geldin!\n\n🎼 Hangi müzik aktivitesini seçiyorsun?\n\n✨ Her aktivite müzik bilgini artırır!",
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
            
        elif data == "sohbet_baslat":
            await query.edit_message_text(
                "🚫 **AI SOHBET DEVRE DIŞI**\n\n🤖 Şu anda sadece komutlara ve oyunlara yanıt veriyorum.\n\n🎮 **Mevcut Özellikler:**\n• Sayı tahmin oyunu\n• Matematik yarışması\n• Bilgi yarışması\n• Espri\n\n📝 **Kullanım:** Sadece komutları ve oyun butonlarını kullanın.",
                parse_mode='Markdown'
            )
            
        elif data == "basarilar":
            profil = self.kullanici_verileri.get(user_id, {})
            basarilar = profil.get('basarilar', [])
            
            if basarilar:
                basari_text = "🏆 **BAŞARILARIM**\n\n"
                for basari in basarilar:
                    basari_text += f"🏅 {basari}\n"
            else:
                basari_text = "🏆 **BAŞARILAR**\n\n🎯 Henüz başarı kazanmadın!\n\n📝 **Nasıl başarı kazanırım?**\n• Oyunları oyna\n• Soruları doğru cevapla\n• Aktif ol ve sohbet et"
            
            keyboard = self.olustur_klavye([
                [{"text": "🎮 Oyun Oyna", "callback": "oyun_menu"}],
                [{"text": "🔙 Ana Menü", "callback": "ana_menu"}]
            ])
            
            await query.edit_message_text(basari_text, reply_markup=keyboard, parse_mode='Markdown')
            
        elif data == "gunluk_hedef":
            profil = self.kullanici_verileri.get(user_id, {})
            puan = profil.get('deneyim_puani', 0)
            
            # Günlük hedef hesapla
            gunluk_hedef = ((puan // 50) + 1) * 10
            gunun_puani = puan % gunluk_hedef
            
            hedef_text = f"""
🎯 **GÜNLÜK HEDEFİN**

📊 **Mevcut Durum:**
• Toplam Puan: {puan}
• Günlük Hedef: {gunluk_hedef} puan
• Kalan: {gunluk_hedef - gunun_puani} puan

🏆 **Puan Kazanma Yolları:**
• Matematik sorusu: +10 puan
• Sayı tahmin: +15-50 puan
• Bilgi yarışması: +15 puan
• Sohbet: +1 puan/mesaj

⚡ **Hızlı Puan:** Oyun oyna!
            """
            
            keyboard = self.olustur_klavye([
                [{"text": "🎮 Hızlı Oyun", "callback": "oyun_menu"}],
                [{"text": "🔙 Ana Menü", "callback": "ana_menu"}]
            ])
            
            await query.edit_message_text(hedef_text, reply_markup=keyboard, parse_mode='Markdown')
            
        elif data == "hizli_baslat":
            hizli_aktiviteler = ["matematik", "oyun_sayi", "bilgi", "muzik_oyun", "muzik_oneri"]
            secilen = random.choice(hizli_aktiviteler)
            
            # Fake update objesi oluştur
            fake_update = type('CallbackQuery', (), {
                'from_user': query.from_user,
                'message': query.message
            })()
            
            if secilen == "matematik":
                await self.matematik_command(fake_update, context)
            elif secilen == "oyun_sayi":
                await self.sayi_tahmin_command(fake_update, context)
            elif secilen == "bilgi":
                await self.bilgi_command(fake_update, context)
            elif secilen == "muzik_oyun":
                await self.muzik_oyun_command(fake_update, context)
            elif secilen == "muzik_oneri":
                await self.muzik_oneri_command(fake_update, context)
                
        elif data == "ayarlar":
            ayarlar_text = """
⚙️ **AYARLAR**

🔔 **Bildirimler:** Açık
🎨 **Tema:** Varsayılan
🌍 **Dil:** Türkçe
📊 **İstatistik Paylaşımı:** Açık

🔧 **Diğer Ayarlar:**
• Otomatik kaydetme: Aktif
• Öğrenme modu: Aktif
• Gelişmiş özellikler: Açık
            """
            
            keyboard = self.olustur_klavye([
                [{"text": "🔄 Verileri Sıfırla", "callback": "reset_data"}],
                [{"text": "🔙 Ana Menü", "callback": "ana_menu"}]
            ])
            
            await query.edit_message_text(ayarlar_text, reply_markup=keyboard, parse_mode='Markdown')
            
        elif data == "ana_menu":
            # Ana menü için start_command fonksiyonunu doğru şekilde çağır
            # Yeni Update objesi oluştur
            fake_update = type('Update', (), {
                'effective_user': query.from_user,
                'effective_chat': query.message.chat,
                'message': query.message,
                'callback_query': query
            })()
            await self.start_command(fake_update, context)
            
        elif data == "oyun_sayi":
            # Sayı tahmin oyunu başlat
            fake_update = type('CallbackQuery', (), {
                'from_user': query.from_user,
                'message': query.message,
                'effective_chat': query.message.chat,
                'effective_user': query.from_user
            })()
            await self.sayi_tahmin_command(fake_update, context)
            
        elif data == "oyun_matematik":
            # Matematik oyunu başlat
            fake_update = type('CallbackQuery', (), {
                'from_user': query.from_user,
                'message': query.message,
                'effective_chat': query.message.chat,
                'effective_user': query.from_user
            })()
            await self.matematik_command(fake_update, context)
            
        elif data == "oyun_bilgi":
            # Bilgi yarışması başlat
            fake_update = type('CallbackQuery', (), {
                'from_user': query.from_user,
                'message': query.message,
                'effective_chat': query.message.chat,
                'effective_user': query.from_user
            })()
            await self.bilgi_command(fake_update, context)
            
        elif data == "oyun_espri":
            espri = self.espri_anlat()
            await query.edit_message_text(f"😄 **ESPRİ ZAMANİ!**\n\n{espri}")
            
        # Müzik callback'leri
        elif data == "muzik_oneri":
            fake_update = type('CallbackQuery', (), {
                'from_user': query.from_user,
                'message': query.message,
                'effective_chat': query.message.chat,
                'effective_user': query.from_user
            })()
            await self.muzik_oneri_command(fake_update, context)
            
        elif data == "muzik_bilgi":
            fake_update = type('CallbackQuery', (), {
                'from_user': query.from_user,
                'message': query.message,
                'effective_chat': query.message.chat,
                'effective_user': query.from_user
            })()
            await self.muzik_bilgi_command(fake_update, context)
            
        elif data == "muzik_oyun":
            fake_update = type('CallbackQuery', (), {
                'from_user': query.from_user,
                'message': query.message,
                'effective_chat': query.message.chat,
                'effective_user': query.from_user
            })()
            await self.muzik_oyun_command(fake_update, context)
            
        elif data == "muzik_trivia":
            fake_update = type('CallbackQuery', (), {
                'from_user': query.from_user,
                'message': query.message,
                'effective_chat': query.message.chat,
                'effective_user': query.from_user
            })()
            await self.muzik_trivia_command(fake_update, context)
            
        elif data == "playlist":
            fake_update = type('CallbackQuery', (), {
                'from_user': query.from_user,
                'message': query.message,
                'effective_chat': query.message.chat,
                'effective_user': query.from_user
            })()
            await self.playlist_command(fake_update, context)
            
        elif data == "sarki_analiz":
            await query.edit_message_text(
                "🎤 **ŞARKI ANALİZİ** 🎤\n\n📝 Bir şarkı sözü yazmaya başla!\n\nÖrnek: 'Sevgili gözlerin güneş gibi parlıyor'\n\n✨ Sözlerini analiz edip hangi müzik türüne uygun olduğunu söyleyeceğim!",
                parse_mode='Markdown'
            )
            
        elif data == "rastgele_tur":
            turler = ["pop", "rock", "jazz", "klasik"]
            secilen_tur = random.choice(turler)
            bilgi = self.muzik_bilgisi(secilen_tur)
            await query.edit_message_text(bilgi, parse_mode='Markdown')
            
        elif data == "muzik_basari":
            profil = self.kullanici_verileri.get(user_id, {})
            basarilar = profil.get('basarilar', [])
            muzik_basarilari = [b for b in basarilar if 'muzik' in b.lower()]
            
            if muzik_basarilari:
                basari_text = "🏆 **MÜZİK BAŞARILARIM** 🏆\n\n"
                for basari in muzik_basarilari:
                    basari_text += f"🎵 {basari}\n"
            else:
                basari_text = "🎵 **MÜZİK BAŞARILARI** 🎵\n\n🎯 Henüz müzik başarısı kazanmadın!\n\n📝 **Nasıl kazanırım?**\n• Müzik oyunları oyna\n• Müzik sorularını doğru cevapla\n• Müzik etkinliklerine katıl"
            
            keyboard = self.olustur_klavye([
                [{"text": "🎮 Müzik Oyunu", "callback": "muzik_oyun"}],
                [{"text": "🔙 Müzik Menüsü", "callback": "muzik_menu"}]
            ])
            
            await query.edit_message_text(basari_text, reply_markup=keyboard, parse_mode='Markdown')

        elif data == "muzik_dinle":
            await self.muzik_dinle_menu(query, context)

        elif data == "youtube_link":
            await self.youtube_link_gonder(query, context)

        # Müzik dinleme callback'leri
        elif data.startswith("dinle_"):
            await self.muzik_dinle_gonder(query, context, data)
            
        # Grup yönetim callback'leri
        elif data == "grup_yonetim":
            keyboard = self.olustur_klavye([
                [{"text": "📋 Grup Listesi", "callback": "grup_listesi"}, {"text": "📊 Grup İstatistikleri", "callback": "grup_stats"}],
                [{"text": "📢 Mesaj Gönder", "callback": "grup_mesaj_menu"}, {"text": "📡 Toplu Mesaj", "callback": "grup_broadcast_menu"}],
                [{"text": "🔙 Ana Menü", "callback": "ana_menu"}]
            ])
            
            await query.edit_message_text(
                "🏢 **GRUP YÖNETİM MERKEZİ** 🏢\n\nGrup yönetimi için hangi işlemi seçiyorsun?\n\n💡 Bot yöneticisi olarak tüm gruplara mesaj gönderebilirsin!",
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
            
        elif data == "istatistik":
            # İstatistik için fake update oluştur
            fake_update = type('CallbackQuery', (), {
                'from_user': query.from_user,
                'message': query.message
            })()
            await self.istatistik_command(fake_update, context)
            
        elif data == "profil":
            # Profil için fake update oluştur
            fake_update = type('CallbackQuery', (), {
                'from_user': query.from_user,
                'message': query.message
            })()
            await self.profil_command(fake_update, context)
            
        elif data == "hakkimda":
            hakkimda_text = f"""
🤖 **ZEKA-BOT HAKKINDA**

📛 İsim: {self.bot_bilgileri['isim']}
📊 Versiyon: {self.bot_bilgileri['versiyon']}
📅 Tarih: {self.bot_bilgileri['gelistirme_tarihi']}
👨‍💻 Geliştirici: {self.bot_bilgileri['gelistirici']}

✨ **Gelişmiş Özellikler:**
• Doğal dil işleme ve öğrenme
• Interaktif oyun sistemi
• Kişiselleştirilmiş deneyim
• Başarı ve seviye sistemi
• Gerçek zamanlı istatistikler

🚀 **Teknoloji Stack:**
• Python 3.13 + AsyncIO
• Telegram Bot API 21.5
• GitHub Copilot AI Assistant
• Pickle Data Persistence

🎯 **Misyon:** İnsan-AI işbirliği ile
mükemmel sohbet deneyimi!
            """
            await query.edit_message_text(hakkimda_text, parse_mode='Markdown')
            
        elif data == "yardim":
            await query.edit_message_text(
                self.telegram_mesajlari["yardim"],
                parse_mode='Markdown'
            )
            
        # Grup yönetim callback'leri
        elif data == "grup_listesi":
            fake_update = type('CallbackQuery', (), {
                'from_user': query.from_user,
                'message': query.message
            })()
            await self.grup_listesi_command(fake_update, context)
            
        elif data == "grup_stats":
            fake_update = type('CallbackQuery', (), {
                'from_user': query.from_user,
                'message': query.message
            })()
            await self.grup_istatistik_command(fake_update, context)
            
        elif data == "grup_mesaj_menu":
            await query.edit_message_text(
                "📢 **GRUP MESAJ GÖNDERME** 📢\n\n📝 **Kullanım:**\n`/grup_mesaj <grup_id> <mesaj>`\n\n💡 **Örnek:**\n`/grup_mesaj -1001234567890 Merhaba grup!`\n\n📋 Grup ID'lerini görmek için grup listesini kontrol et!",
                parse_mode='Markdown'
            )
            
        elif data == "grup_broadcast_menu":
            await query.edit_message_text(
                "📡 **TOPLU MESAJ GÖNDERME** 📡\n\n📝 **Kullanım:**\n`/grup_broadcast <mesaj>`\n\n💡 **Örnek:**\n`/grup_broadcast Herkese merhaba!`\n\n⚠️ **Uyarı:** Bu mesaj tüm gruplara gönderilir!",
                parse_mode='Markdown'
            )
            
        elif data == "aktiflik_ayarlar":
            durum = "✅ Aktif" if self.otomatik_aktiflik_aktif else "❌ Pasif"
            await query.edit_message_text(
                f"🕒 **OTOMATİK AKTİFLİK AYARLARI** 🕒\n\n📊 **Durum:** {durum}\n🕐 **Paylaşım Saati:** {self.aktiflik_paylasim_saati}\n🏢 **Hedef Grup Sayısı:** {len(self.grup_listesi)}\n\n📝 **Komutlar:**\n• `/aktiflik_ayar ac` - Paylaşımı aç\n• `/aktiflik_ayar kapat` - Paylaşımı kapat\n• `/aktiflik_ayar saat 21:30` - Saati değiştir\n• `/aktiflik_ayar test` - Test raporu gönder\n\nℹ️ **Bilgi:** Her akşam belirlenen saatte tüm gruplara günlük aktiflik raporu gönderilir.",
                parse_mode='Markdown'
            )
            
        elif data == "grup_aktiflik":
            fake_update = type('CallbackQuery', (), {
                'from_user': query.from_user,
                'message': query.message
            })()
            await self.grup_aktiflik_siralamasi_command(fake_update, context)
            
        elif data == "grup_rapor_menu":
            await query.edit_message_text(
                "📈 **DETAYLI GRUP RAPORU** 📈\n\n📝 **Kullanım:**\n`/grup_rapor <grup_id>`\n\n💡 **Örnek:**\n`/grup_rapor -1001234567890`\n\n📋 Grup ID'lerini görmek için `/grup_listesi` kullan!\n\n📊 **Rapor İçeriği:**\n• Detaylı aktivite analizi\n• Günlük ortalama hesaplama\n• Performans değerlendirmesi\n• Öneriler ve trendler",
                parse_mode='Markdown'
            )
            
        elif data == "aktiflik_ayarlar":
            durum = "✅ Aktif" if self.otomatik_aktiflik_aktif else "❌ Pasif"
            await query.edit_message_text(
                f"🕒 **OTOMATİK AKTİFLİK AYARLARI** 🕒\n\n📊 **Durum:** {durum}\n🕐 **Paylaşım Saati:** {self.aktiflik_paylasim_saati}\n🏢 **Hedef Grup Sayısı:** {len(self.grup_listesi)}\n\n📝 **Komutlar:**\n• `/aktiflik_ayar ac` - Paylaşımı aç\n• `/aktiflik_ayar kapat` - Paylaşımı kapat\n• `/aktiflik_ayar saat 21:30` - Saati değiştir\n• `/aktiflik_ayar test` - Test raporu gönder\n\nℹ️ **Bilgi:** Her akşam belirlenen saatte tüm gruplara günlük aktiflik raporu gönderilir.",
                parse_mode='Markdown'
            )
            
        elif data == "aktiflik_test":
            await query.edit_message_text("🧪 **Test aktiflik raporu gönderiliyor...**")
            await self.otomatik_aktiflik_paylasimi()
            await query.edit_message_text("✅ **Test raporu başarıyla gönderildi!**\n\n💡 Tüm gruplara örnek aktiflik raporu gönderildi.")
            
        # Grup hızlı komut callback'leri
        elif data == "grup_oyun_menu":
            keyboard = self.olustur_klavye([
                [{"text": "🎯 Sayı Tahmin", "callback": "oyun_sayi"}, {"text": "🧮 Matematik", "callback": "oyun_matematik"}],
                [{"text": "🤔 Bilgi Yarışması", "callback": "oyun_bilgi"}, {"text": "😄 Espri", "callback": "oyun_espri"}],
                [{"text": "🔙 Grup Menü", "callback": "grup_ana_menu"}]
            ])
            await query.edit_message_text(
                "🎮 **GRUP OYUN MERKEZİ** 🎮\n\nHangi oyunu oynamak istiyorsun?",
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
            
        elif data == "grup_muzik_menu":
            keyboard = self.olustur_klavye([
                [{"text": "🎵 Müzik Önerisi", "callback": "muzik_oneri"}, {"text": "🎼 Müzik Bilgisi", "callback": "muzik_bilgi"}],
                [{"text": "🎯 Müzik Oyunu", "callback": "muzik_oyun"}, {"text": "🎧 Playlist", "callback": "playlist"}],
                [{"text": "🎶 Müzik Dinle", "callback": "muzik_dinle"}, {"text": "🔗 YouTube Link", "callback": "youtube_link"}],
                [{"text": "🔙 Grup Menü", "callback": "grup_ana_menu"}]
            ])
            await query.edit_message_text(
                "🎵 **GRUP MÜZİK MERKEZİ** 🎵\n\nHangi müzik aktivitesini seçiyorsun?",
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
            
        elif data == "grup_soru":
            fake_update = type('CallbackQuery', (), {
                'from_user': query.from_user,
                'message': query.message
            })()
            await self.bilgi_command(fake_update, context)
            
        elif data == "grup_espri":
            espri = self.espri_anlat()
            await query.edit_message_text(f"😄 **GRUP ESPRİSİ** 😄\n\n{espri}")
            
        elif data == "grup_istatistik_hizli":
            if query.message.chat.type in ['group', 'supergroup']:
                grup_id = query.message.chat.id
                grup_info = self.grup_listesi.get(grup_id, {})
                
                istatistik_text = f"""
📊 **GRUP İSTATİSTİKLERİ** 📊

🏢 **Grup:** {query.message.chat.title}
💬 **Toplam Mesaj:** {grup_info.get('mesaj_sayisi', 0)}
👥 **Üye Sayısı:** {grup_info.get('uye_sayisi', 'Bilinmiyor')}
📅 **Son Aktivite:** {grup_info.get('son_aktivite', 'Hiç')}
🤖 **Bot Durumu:** {grup_info.get('bot_durumu', 'member')}

📈 **Aktivite Seviyesi:** {'🔥 Çok Aktif' if grup_info.get('mesaj_sayisi', 0) >= 100 else 
                         '⚡ Aktif' if grup_info.get('mesaj_sayisi', 0) >= 50 else
                         '💫 Orta' if grup_info.get('mesaj_sayisi', 0) >= 10 else
                         '🌟 Düşük' if grup_info.get('mesaj_sayisi', 0) > 0 else '😴 İnaktif'}
                """
                
                keyboard = self.olustur_klavye([
                    [{"text": "🔙 Grup Menü", "callback": "grup_ana_menu"}]
                ])
                
                await query.edit_message_text(istatistik_text, reply_markup=keyboard, parse_mode='Markdown')
            else:
                await query.edit_message_text("❌ Bu özellik sadece gruplarda kullanılabilir!")
                
        elif data == "grup_aktiflik_hizli":
            fake_update = type('CallbackQuery', (), {
                'from_user': query.from_user,
                'message': query.message
            })()
            await self.grup_aktiflik_siralamasi_command(fake_update, context)
            
        elif data == "grup_yardim":
            yardim_text = """
🆘 **GRUP YARDIM MERKEZİ** 🆘

🗣️ **Beni Çağırma Yolları:**
• `zeka` - Beni çağır
• `bot` - Bot çağırma
• `zekabot` - Tam isimle çağır
• `@zekabot` - Mention ile çağır

📝 **Grup Komutları:**
• `/grup_komutlar` - Bu menü
• `/grup_aktiflik` - Aktiflik sıralaması
• `/grup_yanitlar` - Otomatik yanıtlar
• `/cagirma_ayar` - Çağırma ayarları

🎮 **Aktiviteler:**
• Oyunlar: Sayı tahmin, matematik, bilgi yarışması
• Müzik: Öneriler, bilgiler, oyunlar
• Sohbet: AI sohbet, espriler, gerçekler

💡 **İpucu:** Grup içinde sadece `zeka` yazarak beni çağırabilirsiniz!
            """
            await query.edit_message_text(yardim_text, parse_mode='Markdown')
            
        # /bot komutu için hızlı komut callback'leri
        elif data == "muzik_oneri_hizli":
            fake_update = type('CallbackQuery', (), {
                'from_user': query.from_user,
                'message': query.message
            })()
            await self.muzik_oneri_command(fake_update, context)
            
        elif data == "espri_hizli":
            espri = self.espri_anlat()
            keyboard = self.olustur_klavye([
                [{"text": "🔄 Başka Espri", "callback": "espri_hizli"}],
                [{"text": "🔙 Bot Menü", "callback": "bot_menu_geri"}]
            ])
            await query.edit_message_text(
                f"😂 **ESPRİ ZAMANİ** 😂\n\n{espri}",
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
            
        elif data == "sayi_tahmin_hizli":
            fake_update = type('CallbackQuery', (), {
                'from_user': query.from_user,
                'message': query.message
            })()
            await self.sayi_tahmin_command(fake_update, context)
            
        elif data == "matematik_hizli":
            fake_update = type('CallbackQuery', (), {
                'from_user': query.from_user,
                'message': query.message
            })()
            await self.matematik_command(fake_update, context)
            
        elif data == "gunun_sozu_hizli":
            fake_update = type('CallbackQuery', (), {
                'from_user': query.from_user,
                'message': query.message
            })()
            await self.gunun_sozu_command(fake_update, context)
            
        elif data == "bot_hakkinda_hizli":
            hakkimda_text = f"""
🤖 **ZEKA-BOT HAKKINDA**

📛 **İsim:** {self.bot_bilgileri['isim']}
📊 **Versiyon:** {self.bot_bilgileri['versiyon']}
📅 **Tarih:** {self.bot_bilgileri['gelistirme_tarihi']}
👨‍💻 **Geliştirici:** {self.bot_bilgileri['gelistirici']}

✨ **Özellikler:**
• Grup yönetimi ve aktiflik takibi
• Oyunlar ve müzik sistemi
• AI tabanlı sohbet
• Otomatik günlük raporlar

🚀 **Teknoloji:**
• Python 3.13 + AsyncIO
• Telegram Bot API 21.5
• GitHub Copilot AI

🎯 **Grup için özel yapıldım!**
            """
            
            keyboard = self.olustur_klavye([
                [{"text": "🔙 Bot Menü", "callback": "bot_menu_geri"}]
            ])
            
            await query.edit_message_text(
                hakkimda_text,
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
            
        elif data == "bilgi_hizli":
            fake_update = type('CallbackQuery', (), {
                'from_user': query.from_user,
                'message': query.message,
                'effective_user': query.from_user,
                'effective_chat': query.message.chat
            })()
            await self.bilgi_command(fake_update, context)
            
        elif data == "grup_oyun_menu":
            keyboard = self.olustur_klavye([
                [{"text": "🎲 Sayı Tahmin", "callback": "sayi_tahmin_hizli"}, {"text": "🧮 Matematik", "callback": "matematik_hizli"}],
                [{"text": "🤔 Bilgi Yarışması", "callback": "bilgi_hizli"}, {"text": "🎯 Rastgele Oyun", "callback": "rastgele_oyun"}],
                [{"text": "🏆 Oyun İstatistikleri", "callback": "oyun_istatistik"}, {"text": "🔙 Bot Menü", "callback": "bot_menu_geri"}]
            ])
            
            await query.edit_message_text(
                f"🎮 **GRUP OYUN MERKEZİ** 🎮\n\n🏆 Hangi oyunu oynamak istiyorsun?\n\n🎯 **Mevcut Oyunlar:**\n• Sayı Tahmin (1-100)\n• Matematik Soruları\n• Bilgi Yarışması\n\n💡 Oyun skorların kaydediliyor!",
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
            
        elif data == "rastgele_oyun":
            import random
            oyunlar = ["sayi_tahmin_hizli", "matematik_hizli", "bilgi_hizli"]
            secilen = random.choice(oyunlar)
            
            # Seçilen oyunu başlat
            if secilen == "sayi_tahmin_hizli":
                fake_update = type('CallbackQuery', (), {
                    'from_user': query.from_user,
                    'message': query.message,
                    'effective_user': query.from_user,
                    'effective_chat': query.message.chat
                })()
                await self.sayi_tahmin_command(fake_update, context)
            elif secilen == "matematik_hizli":
                fake_update = type('CallbackQuery', (), {
                    'from_user': query.from_user,
                    'message': query.message,
                    'effective_user': query.from_user,
                    'effective_chat': query.message.chat
                })()
                await self.matematik_command(fake_update, context)
            elif secilen == "bilgi_hizli":
                fake_update = type('CallbackQuery', (), {
                    'from_user': query.from_user,
                    'message': query.message,
                    'effective_user': query.from_user,
                    'effective_chat': query.message.chat
                })()
                await self.bilgi_command(fake_update, context)
                
        elif data == "oyun_istatistik":
            user = query.from_user
            user_id = user.id
            
            if user_id in self.kullanici_verileri:
                puan = self.kullanici_verileri[user_id].get("deneyim_puani", 0)
                seviye = self.kullanici_verileri[user_id].get("seviye", "Başlangıç")
                
                istatistik_text = f"""📊 **{user.first_name} Oyun İstatistikleri** 📊

⭐ **Toplam Puan:** {puan}
🏆 **Seviye:** {seviye}
🎮 **Oyun Durumu:** {'Aktif' if any(self.kullanici_oyunlari[user_id][oyun]['aktif'] for oyun in ['sayi_tahmin', 'matematik']) else 'Pasif'}

🎯 **Puan Dağılımı:**
• Matematik: +10 puan/doğru
• Sayı Tahmin: +15-50 puan
• Bilgi Yarışması: +15 puan/doğru

🏅 **Seviye Sistemi:**
• 0-99: 🌱 Başlangıç
• 100-499: 📚 Orta  
• 500-999: 🎓 İleri
• 1000+: 👑 Uzman"""
            else:
                istatistik_text = f"📊 **{user.first_name} İstatistikleri** 📊\n\n🆕 Henüz oyun oynamadın!\n🎮 Bir oyun başlatarak puan kazanmaya başla!"
            
            keyboard = self.olustur_klavye([
                [{"text": "🎮 Oyun Oyna", "callback": "grup_oyun_menu"}],
                [{"text": "🔙 Bot Menü", "callback": "bot_menu_geri"}]
            ])
            
            await query.edit_message_text(
                istatistik_text,
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
            
        elif data == "bot_menu_geri":
            # Bot menüsüne geri dön
            chat = query.message.chat
            user = query.from_user
            
            if chat.type in ['group', 'supergroup']:
                grup_id = str(chat.id)
                grup_bilgi = self.grup_listesi.get(grup_id, {})
                
                keyboard = self.olustur_klavye([
                    [{"text": "📊 Grup İstatistikleri", "callback": "grup_istatistik_hizli"}, {"text": "🏆 Aktiflik Sıralaması", "callback": "grup_aktiflik_hizli"}],
                    [{"text": "🎵 Müzik Önerisi", "callback": "muzik_oneri_hizli"}, {"text": "😂 Espri", "callback": "espri_hizli"}],
                    [{"text": "🎲 Sayı Tahmin", "callback": "sayi_tahmin_hizli"}, {"text": "🧮 Matematik", "callback": "matematik_hizli"}],
                    [{"text": "💬 Günün Sözü", "callback": "gunun_sozu_hizli"}, {"text": "ℹ️ Bot Hakkında", "callback": "bot_hakkinda_hizli"}]
                ])
                
                mesaj = f"""🤖 **ZEKA-BOT GRUP MENÜSÜ** 🤖

👋 Merhaba {user.first_name}!

📊 **Grup Bilgileri:**
🏢 **Grup:** {chat.title}
📈 **Mesaj Sayısı:** {grup_bilgi.get('mesaj_sayisi', 0)}
👥 **Üye Sayısı:** {grup_bilgi.get('uye_sayisi', 'Bilinmiyor')}

🎯 **Hızlı Komutlar:**
Aşağıdaki butonları kullanarak bot özelliklerini kullanabilirsin!

💡 **İpucu:** Beni "zeka", "bot" veya "@zekabot" yazarak da çağırabilirsin!"""

                await query.edit_message_text(
                    mesaj,
                    reply_markup=keyboard,
                    parse_mode='Markdown'
                )
            else:
                await query.edit_message_text("❌ Bu özellik sadece gruplarda kullanılabilir!")
            
        elif data == "grup_ana_menu":
            keyboard = self.olustur_klavye([
                [{"text": "🎮 Oyun Oyna", "callback": "grup_oyun_menu"}, {"text": "🎵 Müzik", "callback": "grup_muzik_menu"}],
                [{"text": "🧠 Soru Sor", "callback": "grup_soru"}, {"text": "😄 Espri", "callback": "grup_espri"}],
                [{"text": "📊 Grup İstatistik", "callback": "grup_istatistik_hizli"}, {"text": "🏆 Aktiflik", "callback": "grup_aktiflik_hizli"}],
                [{"text": "❓ Yardım", "callback": "grup_yardim"}]
            ])
            await query.edit_message_text(
                f"🎯 **GRUP KOMUT MERKEZİ** 🎯\n\n👥 **Grup:** {query.message.chat.title}\n🤖 **Bot:** ZEKA-BOT\n\n🚀 Hangi aktiviteyi seçiyorsunuz?",
                reply_markup=keyboard,
                parse_mode='Markdown'
            )

    async def mesaj_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Normal mesaj handler - Sadece oyun cevapları için"""
        user_id = update.effective_user.id
        mesaj = update.message.text.lower().strip()
        chat = update.effective_chat
        is_group = chat.type in ['group', 'supergroup']
        
        # Grup mesajı takibi (sadece istatistik için)
        await self.grup_mesaj_takip(update, context)
        
        # GRUP YAZIŞMALARI: Sadece aktif oyunlara yanıt ver, normal mesajları görmezden gel
        # ÖZEİL SOHBET: Normal sohbet de kapalı, sadece komutlar ve oyunlar
        
        # Sadece aktif oyunlara yanıt ver - diğer mesajları görmezden gel
        
        # Oyun kontrolleri
        if self.kullanici_oyunlari[user_id]["sayi_tahmin"]["aktif"]:
            await self.sayi_tahmin_kontrol(update, context, mesaj)
            return
            
        if self.kullanici_oyunlari[user_id]["matematik"]["aktif"]:
            await self.matematik_kontrol(update, context, mesaj)
            return
            
        if "aktif_bilgi_sorusu" in self.kullanici_verileri[user_id]:
            await self.bilgi_kontrol(update, context, mesaj)
            return
            
        # Müzik oyunu kontrolü
        if "aktif_muzik_oyunu" in self.kullanici_verileri[user_id] and self.kullanici_verileri[user_id]["aktif_muzik_oyunu"]:
            await self.muzik_oyunu_kontrol_telegram(update, context, mesaj)
            return
        
        # GRUP VE ÖZEL SOHBET: Oyun aktif değilse hiçbir şey yapma - sessizce geç
        # Bot sadece komutlara ve aktif oyunlara yanıt verir
        return

    async def sayi_tahmin_kontrol(self, update: Update, context: ContextTypes.DEFAULT_TYPE, mesaj: str):
        """Sayı tahmin oyunu kontrolü - Grup desteği"""
        user_id = update.effective_user.id
        user_name = update.effective_user.first_name or "Oyuncu"
        chat = update.effective_chat
        is_group = chat.type in ['group', 'supergroup']
        
        # Kullanıcı verilerini kontrol et
        if user_id not in self.kullanici_verileri:
            self.kullanici_verileri[user_id] = {
                "isim": user_name,
                "katilim_tarihi": datetime.datetime.now().isoformat(),
                "mesaj_sayisi": 0,
                "deneyim_puani": 0,
                "seviye": "Başlangıç",
                "basarilar": []
            }
        
        try:
            tahmin = int(mesaj)
            oyun = self.kullanici_oyunlari[user_id]["sayi_tahmin"]
            oyun["deneme"] += 1
            
            # Timer'ı iptal et - kullanıcı cevap verdi
            await self.cancel_game_timer(user_id)
            
            if tahmin == oyun["sayi"]:
                oyun["aktif"] = False
                puan = max(50 - oyun["deneme"] * 5, 10)
                self.kullanici_verileri[user_id]["deneyim_puani"] += puan
                
                # Doğru tahmin mesajları
                tahmin_dogru = [
                    "🎯 **BULDUN!** Mükemmel tahmin! 🏆",
                    "🔮 **TELEPAT!** Tam isabetle! ✨", 
                    "🧠 **ZEKA USTASI!** Süper tahmin! 🌟",
                    "🎊 **TEBRİKLER!** Harika sezgi! 🎉",
                    "⚡ **ŞANSLISN!** Doğru sayı! 🚀"
                ]
                
                rastgele_dogru = random.choice(tahmin_dogru)
                
                if is_group:
                    await update.message.reply_text(
                        f"{rastgele_dogru}\n\n👤 **{user_name}** kazandı!\n� **{oyun['deneme']} denemede** doğru sayıyı (**{oyun['sayi']}**) buldu!\n⭐ **+{puan} puan** kazandı!\n\n🎮 Yeni oyun için: /oyun_sayi",
                        parse_mode='Markdown'
                    )
                else:
                    await update.message.reply_text(
                        f"{rastgele_dogru}\n\n🎯 **{oyun['deneme']} denemede** doğru buldun!\n✅ **Sayı:** {oyun['sayi']}\n⭐ **+{puan} puan** kazandın!",
                        parse_mode='Markdown'
                    )
            elif tahmin < oyun["sayi"]:
                # Oyunu sonlandır - artık her cevap sonrası bitiriyoruz
                oyun["aktif"] = False
                
                # Küçük sayı ipucu mesajları
                kucuk_mesajlar = [
                    "📈 **DAHA BÜYÜK!** Cevap daha yüksekti! ⬆️",
                    "⬆️ **YUKARI!** Doğru cevap daha büyüktü! 📊",
                    "🔼 **ARTIR!** Hedef sayı daha yüksekti! 💭",
                    "📈 **ÇIKAR!** Aradığımız sayı daha büyüktü! 🎯"
                ]
                
                rastgele_kucuk = random.choice(kucuk_mesajlar)
                
                # Tekrar oyna butonları
                keyboard_yanlis = self.olustur_klavye([
                    [{"text": "🎯 Yeni Sayı Tahmin", "callback": "oyun_sayi"}, {"text": "🧮 Matematik", "callback": "oyun_matematik"}],
                    [{"text": "🤔 Bilgi Yarışması", "callback": "oyun_bilgi"}, {"text": "🎵 Müzik Dinle", "callback": "muzik_dinle"}],
                    [{"text": "🔙 Ana Menü", "callback": "ana_menu"}]
                ])
                
                if is_group:
                    await update.message.reply_text(
                        f"{rastgele_kucuk}\n\n👤 **{user_name}** - **{oyun['deneme']}. deneme**\n❌ **Tahminin:** {tahmin}\n✅ **Doğru cevap:** {oyun['sayi']}\n🎯 **Sonuç:** Daha büyük sayıydı!\n\n🎮 **Yeni oyun için aşağıdaki butonları kullan!**",
                        reply_markup=keyboard_yanlis,
                        parse_mode='Markdown'
                    )
                else:
                    await update.message.reply_text(
                        f"{rastgele_kucuk}\n\n❌ **Tahminin:** {tahmin}\n✅ **Doğru cevap:** {oyun['sayi']}\n🔢 **Deneme:** {oyun['deneme']}\n💡 **Sonuç:** Hedef sayı daha yüksekti!\n\n🎮 **Yeni oyun için aşağıdaki butonları kullan!**",
                        reply_markup=keyboard_yanlis,
                        parse_mode='Markdown'
                    )
            else:
                # Büyük sayı ipucu mesajları - oyunu sonlandır
                oyun["aktif"] = False
                
                buyuk_mesajlar = [
                    "📉 **DAHA KÜÇÜK!** Cevap daha düşüktü! ⬇️",
                    "⬇️ **AŞAĞI!** Doğru cevap daha küçüktü! 📊",
                    "🔽 **AZALT!** Hedef sayı daha düşüktü! 💭",
                    "📉 **İNDİR!** Aradığımız sayı daha küçüktü! 🎯"
                ]
                
                rastgele_buyuk = random.choice(buyuk_mesajlar)
                
                # Tekrar oyna butonları
                keyboard_yanlis = self.olustur_klavye([
                    [{"text": "🎯 Yeni Sayı Tahmin", "callback": "oyun_sayi"}, {"text": "🧮 Matematik", "callback": "oyun_matematik"}],
                    [{"text": "🤔 Bilgi Yarışması", "callback": "oyun_bilgi"}, {"text": "🎵 Müzik Dinle", "callback": "muzik_dinle"}],
                    [{"text": "🔙 Ana Menü", "callback": "ana_menu"}]
                ])
                
                if is_group:
                    await update.message.reply_text(
                        f"{rastgele_buyuk}\n\n👤 **{user_name}** - **{oyun['deneme']}. deneme**\n❌ **Tahminin:** {tahmin}\n✅ **Doğru cevap:** {oyun['sayi']}\n🎯 **Sonuç:** Daha küçük sayıydı!\n\n🎮 **Yeni oyun için aşağıdaki butonları kullan!**",
                        reply_markup=keyboard_yanlis,
                        parse_mode='Markdown'
                    )
                else:
                    await update.message.reply_text(
                        f"{rastgele_buyuk}\n\n❌ **Tahminin:** {tahmin}\n✅ **Doğru cevap:** {oyun['sayi']}\n🔢 **Deneme:** {oyun['deneme']}\n💡 **Sonuç:** Hedef sayı daha düşüktü!\n\n🎮 **Yeni oyun için aşağıdaki butonları kullan!**",
                        reply_markup=keyboard_yanlis,
                        parse_mode='Markdown'
                    )
                
        except ValueError:
            if is_group:
                await update.message.reply_text(f"❌🔢 {user_name}, lütfen geçerli bir sayı gir!")
            else:
                await update.message.reply_text("❌🔢 Lütfen geçerli bir sayı gir!")

    async def matematik_kontrol(self, update: Update, context: ContextTypes.DEFAULT_TYPE, mesaj: str):
        """Matematik sorusu kontrolü - Grup desteği"""
        user_id = update.effective_user.id
        user_name = update.effective_user.first_name or "Oyuncu"
        chat = update.effective_chat
        is_group = chat.type in ['group', 'supergroup']
        
        # Kullanıcı verilerini kontrol et
        if user_id not in self.kullanici_verileri:
            self.kullanici_verileri[user_id] = {
                "isim": user_name,
                "katilim_tarihi": datetime.datetime.now().isoformat(),
                "mesaj_sayisi": 0,
                "deneyim_puani": 0,
                "seviye": "Başlangıç",
                "basarilar": []
            }
        
        try:
            cevap = int(mesaj)
            oyun = self.kullanici_oyunlari[user_id]["matematik"]
            
            # Timer'ı iptal et - kullanıcı cevap verdi
            await self.cancel_game_timer(user_id)
            
            if cevap == oyun["cevap"]:
                oyun["aktif"] = False
                self.kullanici_verileri[user_id]["deneyim_puani"] += 10
                
                # Doğru matematik cevap mesajları
                matematik_dogru = [
                    "🧮 **MUHTEŞEM HESAPLAMA!** Doğru cevap! 🎯",
                    "📊 **MATEMATIK USTASI!** Tam isabet! ✨", 
                    "🔢 **SÜPER!** Hesabın doğru! 🏆",
                    "📐 **TEBRİKLER!** Mükemmel işlem! 🎉",
                    "⚡ **BRAVO!** Hızlı ve doğru! 🚀"
                ]
                
                rastgele_dogru = random.choice(matematik_dogru)
                
                # Tekrar oyna butonları
                keyboard = self.olustur_klavye([
                    [{"text": "🧮 Yeni Matematik", "callback": "oyun_matematik"}, {"text": "🎲 Sayı Tahmin", "callback": "oyun_sayi"}],
                    [{"text": "🤔 Bilgi Yarışması", "callback": "oyun_bilgi"}, {"text": "🎵 Müzik Dinle", "callback": "muzik_dinle"}],
                    [{"text": "🔙 Ana Menü", "callback": "ana_menu"}]
                ])
                
                if is_group:
                    await update.message.reply_text(
                        f"{rastgele_dogru}\n\n👤 **{user_name}** kazandı!\n🧮 **Soru:** {oyun['soru']}\n✅ **Cevap:** {oyun['cevap']}\n⭐ **+10 puan** kazandı!\n\n🎮 **Başka oyun oynamak için aşağıdaki butonları kullan!**",
                        reply_markup=keyboard,
                        parse_mode='Markdown'
                    )
                else:
                    await update.message.reply_text(
                        f"{rastgele_dogru}\n\n✅ **Doğru cevap:** {oyun['cevap']}\n⭐ **+10 puan** kazandın!\n\n🎮 **Başka oyun oynamak için aşağıdaki butonları kullan!**",
                        reply_markup=keyboard,
                        parse_mode='Markdown'
                    )
            else:
                oyun["aktif"] = False
                
                # Tekrar oyna butonları (yanlış cevap için)
                keyboard_yanlis = self.olustur_klavye([
                    [{"text": "🧮 Tekrar Dene", "callback": "oyun_matematik"}, {"text": "🎲 Sayı Tahmin", "callback": "oyun_sayi"}],
                    [{"text": "🤔 Bilgi Yarışması", "callback": "oyun_bilgi"}, {"text": "🎵 Müzik Dinle", "callback": "muzik_dinle"}],
                    [{"text": "🔙 Ana Menü", "callback": "ana_menu"}]
                ])
                
                # Yanlış matematik cevap mesajları
                matematik_yanlis = [
                    "🤔 **Hesapta hata var!** Tekrar dene! 📝",
                    "😅 **Küçük bir yanlışlık!** Bir dahaki sefere! 🔄",
                    "📚 **Pratik yapma zamanı!** Çalış gel! 💪",
                    "🎯 **Yaklaştın!** Biraz daha dikkat! 🧠",
                    "⚡ **Hızlı ol ama dikkatli!** Tekrar dene! 🔍"
                ]
                
                rastgele_yanlis = random.choice(matematik_yanlis)
                
                if is_group:
                    await update.message.reply_text(
                        f"{rastgele_yanlis}\n\n👤 **{user_name}** yanlış hesap yaptı!\n🧮 **Soru:** {oyun['soru']}\n❌ **Senin cevabın:** {cevap}\n✅ **Doğru cevap:** {oyun['cevap']}\n\n🎮 **Başka oyun oynamak için aşağıdaki butonları kullan!**",
                        reply_markup=keyboard_yanlis,
                        parse_mode='Markdown'
                    )
                else:
                    await update.message.reply_text(
                        f"{rastgele_yanlis}\n\n❌ **Senin cevabın:** {cevap}\n✅ **Doğru cevap:** {oyun['cevap']}\n\n🎮 **Başka oyun oynamak için aşağıdaki butonları kullan!**",
                        reply_markup=keyboard_yanlis,
                        parse_mode='Markdown'
                    )
                
        except ValueError:
            if is_group:
                await update.message.reply_text(f"❌🔢 {user_name}, lütfen geçerli bir sayı gir!")
            else:
                await update.message.reply_text("❌🔢 Lütfen geçerli bir sayı gir!")

    async def hakkimda_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Bot hakkında detaylı bilgi"""
        hakkimda_text = self.bot_hakkinda_detay()
        await update.message.reply_text(hakkimda_text, parse_mode='Markdown')

    async def copilot_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """GitHub Copilot hakkında bilgi"""
        copilot_text = self.copilot_hakkinda()
        await update.message.reply_text(copilot_text, parse_mode='Markdown')

    async def gercek_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """İlginç gerçek"""
        gercek = self.rastgele_gercek()
        await update.message.reply_text(gercek)

    async def gunun_sozu_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Günün sözü"""
        soz = self.gunun_sozu()
        await update.message.reply_text(soz)

    async def istatistik_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Bot istatistikleri"""
        # CallbackQuery veya Update objesi kontrolü
        if hasattr(update, 'from_user'):
            user_id = update.from_user.id
        else:
            user_id = update.effective_user.id
            
        profil = self.kullanici_verileri.get(user_id, {})
        
        istatistik_text = f"""
📊 **BOT İSTATİSTİKLERİ**

👥 **Kullanıcı:**
• Mesaj Sayısı: {profil.get('mesaj_sayisi', 0)}
• Deneyim Puanı: {profil.get('deneyim_puani', 0)}
• Seviye: {profil.get('seviye', 'Başlangıç')}
• Başarı Sayısı: {len(profil.get('basarilar', []))}

🤖 **Bot:**
• Aktif Kullanıcı: {len(self.kullanici_verileri)}
• Öğrenme Verisi: {len(self.ogrenme_verisi)}
• Versiyon: {self.bot_bilgileri['versiyon']}
• Platform: Telegram

🚀 **Sistem:**
• Python: Aktif
• Copilot: Entegre
• Durum: ✅ Çalışıyor
        """
        
        # Mesaj gönderme yöntemi
        if hasattr(update, 'from_user'):
            # CallbackQuery için
            await context.bot.send_message(
                chat_id=update.from_user.id,
                text=istatistik_text,
                parse_mode='Markdown'
            )
        else:
            # Normal Update için
            await update.message.reply_text(istatistik_text, parse_mode='Markdown')

    async def bilgi_kontrol(self, update: Update, context: ContextTypes.DEFAULT_TYPE, mesaj: str):
        """Bilgi sorusu kontrolü - Grup desteği"""
        user_id = update.effective_user.id
        user_name = update.effective_user.first_name or "Oyuncu"
        chat = update.effective_chat
        is_group = chat.type in ['group', 'supergroup']
        
        # Kullanıcı verilerini kontrol et
        if user_id not in self.kullanici_verileri:
            self.kullanici_verileri[user_id] = {
                "isim": user_name,
                "katilim_tarihi": datetime.datetime.now().isoformat(),
                "mesaj_sayisi": 0,
                "deneyim_puani": 0,
                "seviye": "Başlangıç",
                "basarilar": []
            }
        
        # Bilgi sorusu var mı kontrol et
        if "aktif_bilgi_sorusu" not in self.kullanici_verileri[user_id]:
            return
        soru_data = self.kullanici_verileri[user_id]["aktif_bilgi_sorusu"]
        
        # Timer'ı iptal et - kullanıcı cevap verdi
        await self.cancel_game_timer(user_id)
        
        # Çoklu cevap kontrolü için
        mesaj_temiz = self.metni_temizle(mesaj)
        dogru_cevap = soru_data['cevap'].lower().strip()
        
        # Çoklu kontrol yöntemleri
        cevap_dogru = False
        
        # Özel cevap kontrolü için alternatifler
        alternatif_cevaplar = {
            "ankara": ["ankara", "başkent"],
            "pasifik": ["pasifik", "büyük okyanus", "pacific"],
            "yüksek seviye": ["yüksek seviye", "high level", "yuksek seviye"],
            "300000": ["300000", "300 bin", "üçyüzbin"],
            "206": ["206", "iki yüz altı", "ikiyuzalti"],
            "e=mc2": ["emc2", "e mc2", "e=mc2", "e mc kare", "einstein formülü"],
            "8": ["8", "sekiz", "8 gezegen"],
            "hypertext markup language": ["html", "hypertext markup language", "hyper text markup language"],
            "everest": ["everest", "mount everest", "dağ everest"],
            "fortran": ["fortran", "formula translator"],
            "istanbul": ["istanbul", "büyük şehir", "en büyük şehir"],
            "365": ["365", "üçyüzaltmışbeş", "365 gün"],
            "100": ["100", "yüz", "100 derece"],
            "nil": ["nil", "nil nehri", "nile"],
            "merkür": ["merkür", "mercury", "en yakın gezegen"],
            "guido van rossum": ["guido", "guido van rossum", "van rossum"],
            "javascript object notation": ["json", "javascript object notation"],
            "artificial intelligence": ["ai", "artificial intelligence", "yapay zeka"],
            "central processing unit": ["cpu", "central processing unit", "işlemci"],
            "random access memory": ["ram", "random access memory", "bellek"]
        }
        
        # Alternatif cevapları kontrol et
        dogru_cevap_lower = dogru_cevap.lower()
        mesaj_lower = mesaj_temiz.lower()
        
        if dogru_cevap_lower in alternatif_cevaplar:
            for alternatif in alternatif_cevaplar[dogru_cevap_lower]:
                if alternatif.lower() in mesaj_lower or mesaj_lower in alternatif.lower():
                    cevap_dogru = True
                    break
        
        # 1. Tam eşleşme
        if not cevap_dogru and mesaj_temiz == dogru_cevap:
            cevap_dogru = True
        
        # 2. İçerik kontrolü
        elif not cevap_dogru and dogru_cevap in mesaj_temiz:
            cevap_dogru = True
        
        # 3. Kelime kelime kontrol
        elif not cevap_dogru and any(kelime in dogru_cevap.split() for kelime in mesaj_temiz.split() if len(kelime) > 2):
            cevap_dogru = True
        
        if cevap_dogru:
            self.kullanici_verileri[user_id]["deneyim_puani"] += 15
            del self.kullanici_verileri[user_id]["aktif_bilgi_sorusu"]
            
            # Doğru cevap mesajları
            dogru_mesajlar = [
                "🎉 **MUHTEŞEM!** Doğru cevap! 🏆",
                "✨ **BRAVO!** Tam isabet! 🎯", 
                "🌟 **SÜPER!** Çok iyi biliyorsun! 📚",
                "🎊 **TEBRİKLER!** Harika bir cevap! 🧠",
                "🔥 **MÜKEMMEL!** Bilgi dolusu cevap! 💡"
            ]
            
            rastgele_dogru = random.choice(dogru_mesajlar)
            
            # Tekrar oyna butonları
            keyboard = self.olustur_klavye([
                [{"text": "🤔 Yeni Soru", "callback": "oyun_bilgi"}, {"text": "🧮 Matematik", "callback": "oyun_matematik"}],
                [{"text": "🎲 Sayı Tahmin", "callback": "oyun_sayi"}, {"text": "🎵 Müzik Dinle", "callback": "muzik_dinle"}],
                [{"text": "🔙 Ana Menü", "callback": "ana_menu"}]
            ])
            
            if is_group:
                await update.message.reply_text(
                    f"{rastgele_dogru}\n\n👤 **{user_name}** kazandı!\n📚 **Soru:** {soru_data['soru']}\n✅ **Cevap:** {dogru_cevap}\n⭐ **+15 puan** kazandı!\n\n🎮 **Başka oyun oynamak için aşağıdaki butonları kullan!**",
                    reply_markup=keyboard,
                    parse_mode='Markdown'
                )
            else:
                await update.message.reply_text(
                    f"{rastgele_dogru}\n\n✅ **Doğru cevap:** {dogru_cevap}\n⭐ **+15 puan** kazandın!\n\n🎮 **Başka oyun oynamak için aşağıdaki butonları kullan!**",
                    reply_markup=keyboard,
                    parse_mode='Markdown'
                )
        else:
            del self.kullanici_verileri[user_id]["aktif_bilgi_sorusu"]
            
            # Yanlış cevap mesajları
            yanlis_mesajlar = [
                "😅 **Üzgünüm!** Bu sefer olmadı! 🔄",
                "🤔 **Yaklaştın ama...** Tekrar dene! 💭",
                "📖 **Öğrenme fırsatı!** Doğru cevabı öğren! 🎓",
                "💪 **Pes etme!** Bir sonrakinde başarırsın! 🚀",
                "🎯 **Neredeyse!** Biraz daha araştır! 🔍"
            ]
            
            rastgele_yanlis = random.choice(yanlis_mesajlar)
            
            # Tekrar oyna butonları (yanlış cevap için)
            keyboard_yanlis = self.olustur_klavye([
                [{"text": "🤔 Tekrar Dene", "callback": "oyun_bilgi"}, {"text": "🧮 Matematik", "callback": "oyun_matematik"}],
                [{"text": "🎲 Sayı Tahmin", "callback": "oyun_sayi"}, {"text": "🎵 Müzik Dinle", "callback": "muzik_dinle"}],
                [{"text": "🔙 Ana Menü", "callback": "ana_menu"}]
            ])
            
            if is_group:
                await update.message.reply_text(
                    f"{rastgele_yanlis}\n\n👤 **{user_name}** yanlış cevap verdi!\n📚 **Soru:** {soru_data['soru']}\n❌ **Senin cevabın:** {mesaj}\n✅ **Doğru cevap:** {dogru_cevap}\n\n🎮 **Başka oyun oynamak için aşağıdaki butonları kullan!**",
                    reply_markup=keyboard_yanlis,
                    parse_mode='Markdown'
                )
            else:
                await update.message.reply_text(
                    f"{rastgele_yanlis}\n\n❌ **Senin cevabın:** {mesaj}\n✅ **Doğru cevap:** {dogru_cevap}\n\n🎮 **Başka oyun oynamak için aşağıdaki butonları kullan!**",
                    reply_markup=keyboard_yanlis,
                    parse_mode='Markdown'
                )

    async def muzik_oyunu_kontrol_telegram(self, update: Update, context: ContextTypes.DEFAULT_TYPE, mesaj: str):
        """Telegram için müzik oyunu kontrolü"""
        user_id = update.effective_user.id
        
        # Ana bot sınıfından müzik oyunu kontrolü
        sonuc = self.muzik_oyunu_kontrol(mesaj)
        
        # Oyun bitmiş mi kontrol et
        if not self.oyunlar["muzik_bilgi"]["aktif"]:
            self.kullanici_verileri[user_id]["aktif_muzik_oyunu"] = False
        
        await update.message.reply_text(sonuc, parse_mode='Markdown')

    async def grup_listesi_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Botun bulunduğu grupları listele"""
        user_id = update.effective_user.id
        
        # Sadece bot yöneticileri kullanabilir (güvenlik için)
        if len(self.grup_listesi) == 0:
            await update.message.reply_text(
                "📋 **GRUP LİSTESİ**\n\n🔍 Henüz hiçbir gruba eklenmemişim!\n\n💡 **Nasıl grup eklerim?**\n1. Beni bir gruba ekle\n2. /start komutunu grupta kullan\n3. Grup otomatik olarak kaydedilir!",
                parse_mode='Markdown'
            )
            return
        
        grup_text = "📋 **BAĞLI GRUPLAR** 📋\n\n"
        for grup_id, grup_info in self.grup_listesi.items():
            grup_text += f"🏢 **{grup_info.get('isim', 'Bilinmeyen Grup')}**\n"
            grup_text += f"🆔 ID: `{grup_id}`\n"
            grup_text += f"👥 Üye: {grup_info.get('uye_sayisi', 'Bilinmiyor')}\n"
            grup_text += f"📅 Kayıt: {grup_info.get('kayit_tarihi', 'Bilinmiyor')}\n\n"
        
        grup_text += "💬 **Grup mesajı göndermek için:**\n`/grup_mesaj <grup_id> <mesaj>`"
        
        await update.message.reply_text(grup_text, parse_mode='Markdown')

    async def grup_mesaj_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Belirli bir gruba mesaj gönder"""
        user_id = update.effective_user.id
        
        if not context.args or len(context.args) < 2:
            await update.message.reply_text(
                "❌ **Kullanım Hatası!**\n\n📝 **Doğru kullanım:**\n`/grup_mesaj <grup_id> <mesaj>`\n\n💡 **Örnek:**\n`/grup_mesaj -1001234567890 Merhaba grup!`\n\n📋 Grup ID'lerini görmek için: `/grup_listesi`",
                parse_mode='Markdown'
            )
            return
        
        try:
            grup_id = int(context.args[0])
            mesaj = ' '.join(context.args[1:])
            
            if not mesaj:
                await update.message.reply_text("❌ Mesaj boş olamaz!")
                return
            
            # Gruba mesaj gönder
            try:
                await context.bot.send_message(
                    chat_id=grup_id,
                    text=f"📢 **BOT MESAJI** 📢\n\n{mesaj}\n\n🤖 Bu mesaj bot yöneticisi tarafından gönderildi.",
                    parse_mode='Markdown'
                )
                
                await update.message.reply_text(
                    f"✅ **Mesaj Gönderildi!**\n\n📍 **Grup:** {grup_id}\n💬 **Mesaj:** {mesaj[:50]}{'...' if len(mesaj) > 50 else ''}",
                    parse_mode='Markdown'
                )
                
            except Exception as e:
                await update.message.reply_text(
                    f"❌ **Mesaj gönderilemedi!**\n\n🔧 **Olası nedenler:**\n• Bot gruptan çıkarılmış\n• Grup ID'si yanlış\n• Mesaj gönderme izni yok\n\n📋 **Hata:** {str(e)[:100]}",
                    parse_mode='Markdown'
                )
                
        except ValueError:
            await update.message.reply_text("❌ Geçersiz grup ID! Sayı olmalı.")

    async def grup_broadcast_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Tüm gruplara toplu mesaj gönder"""
        user_id = update.effective_user.id
        
        if not context.args:
            await update.message.reply_text(
                "❌ **Kullanım Hatası!**\n\n📝 **Doğru kullanım:**\n`/grup_broadcast <mesaj>`\n\n💡 **Örnek:**\n`/grup_broadcast Herkese merhaba!`\n\n⚠️ **Uyarı:** Bu mesaj tüm gruplara gönderilir!",
                parse_mode='Markdown'
            )
            return
        
        mesaj = ' '.join(context.args)
        
        if len(self.grup_listesi) == 0:
            await update.message.reply_text("❌ Hiçbir gruba bağlı değilim!")
            return
        
        # Tüm gruplara mesaj gönder
        basarili = 0
        basarisiz = 0
        
        for grup_id in self.grup_listesi.keys():
            try:
                await context.bot.send_message(
                    chat_id=grup_id,
                    text=f"📢 **TOPLU DUYURU** 📢\n\n{mesaj}\n\n🤖 Bu mesaj bot yöneticisi tarafından gönderildi.",
                    parse_mode='Markdown'
                )
                basarili += 1
            except:
                basarisiz += 1
        
        await update.message.reply_text(
            f"✅ **TOPLU MESAJ GÖNDERİLDİ!**\n\n📊 **Sonuçlar:**\n• Başarılı: {basarili} grup\n• Başarısız: {basarisiz} grup\n\n💬 **Mesaj:** {mesaj[:50]}{'...' if len(mesaj) > 50 else ''}",
            parse_mode='Markdown'
        )

    async def grup_istatistik_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Grup istatistikleri göster"""
        if len(self.grup_listesi) == 0:
            await update.message.reply_text("📊 Henüz hiçbir gruba bağlı değilim!")
            return
        
        toplam_grup = len(self.grup_listesi)
        aktif_gruplar = 0
        toplam_mesaj = 0
        
        # Basit istatistik hesaplama
        for grup_id, grup_info in self.grup_listesi.items():
            if grup_info.get('son_aktivite', ''):
                aktif_gruplar += 1
            toplam_mesaj += grup_info.get('mesaj_sayisi', 0)
        
        istatistik_text = f"""
📊 **GRUP İSTATİSTİKLERİ** 📊

🏢 **Toplam Grup:** {toplam_grup}
✅ **Aktif Grup:** {aktif_gruplar}
💬 **Toplam Mesaj:** {toplam_mesaj}
📈 **Ortalama Mesaj:** {toplam_mesaj // toplam_grup if toplam_grup > 0 else 0}

🔥 **En Aktif Gruplar:**
        """
        
        # En aktif grupları listele (mesaj sayısına göre)
        sorted_gruplar = sorted(
            self.grup_listesi.items(), 
            key=lambda x: x[1].get('mesaj_sayisi', 0), 
            reverse=True
        )[:3]
        
        for i, (grup_id, grup_info) in enumerate(sorted_gruplar, 1):
            istatistik_text += f"\n{i}. {grup_info.get('isim', 'Bilinmeyen')} ({grup_info.get('mesaj_sayisi', 0)} mesaj)"
        
        await update.message.reply_text(istatistik_text, parse_mode='Markdown')

    async def bot_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Grup içinde /bot komutu ile bot menüsünü göster"""
        chat = update.effective_chat
        user = update.effective_user
        
        # Sadece grup ve supergrupta çalış
        if chat.type not in ['group', 'supergroup']:
            await update.message.reply_text(
                "🤖 **BOT KOMUTU**\n\n❌ Bu komut sadece gruplarda kullanılabilir!\n\n💡 Beni bir gruba ekleyip tekrar deneyin.",
                parse_mode='Markdown'
            )
            return
        
        # Grup bilgilerini güncelle
        grup_id = str(chat.id)
        if grup_id not in self.grup_listesi:
            self.grup_listesi[grup_id] = {
                'isim': chat.title,
                'ekleme_tarihi': datetime.datetime.now().isoformat(),
                'mesaj_sayisi': 0,
                'uye_sayisi': 0,
                'son_mesaj': datetime.datetime.now().isoformat()
            }
        
        # Mesaj sayısını artır
        self.grup_listesi[grup_id]['mesaj_sayisi'] += 1
        self.grup_listesi[grup_id]['son_mesaj'] = datetime.datetime.now().isoformat()
        self.verileri_kaydet()
        
        # Bot menüsünü göster
        keyboard = self.olustur_klavye([
            [{"text": "📊 Grup İstatistikleri", "callback": "grup_istatistik_hizli"}, {"text": "🏆 Aktiflik Sıralaması", "callback": "grup_aktiflik_hizli"}],
            [{"text": "� Oyun Menüsü", "callback": "grup_oyun_menu"}, {"text": "🎵 Müzik Önerisi", "callback": "muzik_oneri_hizli"}],
            [{"text": "🎲 Sayı Tahmin", "callback": "sayi_tahmin_hizli"}, {"text": "🧮 Matematik", "callback": "matematik_hizli"}],
            [{"text": "🤔 Bilgi Yarışması", "callback": "bilgi_hizli"}, {"text": "😂 Espri", "callback": "espri_hizli"}],
            [{"text": "💬 Günün Sözü", "callback": "gunun_sozu_hizli"}, {"text": "ℹ️ Bot Hakkında", "callback": "bot_hakkinda_hizli"}]
        ])
        
        grup_bilgi = self.grup_listesi[grup_id]
        mesaj = f"""🤖 **ZEKA-BOT GRUP MENÜSÜ** 🤖

👋 Merhaba {user.first_name}!

📊 **Grup Bilgileri:**
🏢 **Grup:** {chat.title}
📈 **Mesaj Sayısı:** {grup_bilgi.get('mesaj_sayisi', 0)}
👥 **Üye Sayısı:** {grup_bilgi.get('uye_sayisi', 'Bilinmiyor')}

🎯 **Hızlı Komutlar:**
Aşağıdaki butonları kullanarak bot özelliklerini kullanabilirsin!

� **Sessiz Mod:** Bot normal grup sohbetine karışmaz, sadece komutlara yanıt verir.
💡 **İpucu:** Beni "/bot" komutu ile çağırabilirsin!"""

        await update.message.reply_text(
            mesaj,
            reply_markup=keyboard,
            parse_mode='Markdown'
        )

    async def grup_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Grup yönetim menüsünü aç"""
        chat = update.effective_chat
        user = update.effective_user
        
        # Hem özel hem grup sohbetlerde çalış
        keyboard = self.olustur_klavye([
            [{"text": "📋 Grup Listesi", "callback": "grup_listesi"}, {"text": "📊 İstatistikler", "callback": "grup_stats"}],
            [{"text": "🏆 Aktiflik Sıralaması", "callback": "grup_aktiflik"}, {"text": "📈 Detaylı Rapor", "callback": "grup_rapor_menu"}],
            [{"text": "📢 Mesaj Gönder", "callback": "grup_mesaj_menu"}, {"text": "📡 Toplu Mesaj", "callback": "grup_broadcast_menu"}],
            [{"text": "⚙️ Aktiflik Ayarları", "callback": "aktiflik_ayarlar"}, {"text": "🔔 Çağırma Ayarları", "callback": "cagirma_ayarlar"}],
            [{"text": "🔙 Ana Menü", "callback": "ana_menu"}]
        ])
        
        # Grup tipi kontrolü
        if chat.type in ['group', 'supergroup']:
            # Grup içindeyiz
            grup_id = str(chat.id)
            
            # Grup bilgilerini güncelle
            if grup_id not in self.grup_listesi:
                self.grup_listesi[grup_id] = {
                    'isim': chat.title,
                    'ekleme_tarihi': datetime.datetime.now().isoformat(),
                    'mesaj_sayisi': 0,
                    'uye_sayisi': 0,
                    'son_mesaj': datetime.datetime.now().isoformat()
                }
            
            self.grup_listesi[grup_id]['mesaj_sayisi'] += 1
            self.grup_listesi[grup_id]['son_mesaj'] = datetime.datetime.now().isoformat()
            self.verileri_kaydet()
            
            grup_bilgi = self.grup_listesi[grup_id]
            mesaj = f"""🏢 **GRUP YÖNETİM MERKEZİ** 🏢

👋 Merhaba {user.first_name}!

📊 **Bu Grup:**
🏢 **Grup:** {chat.title}
📈 **Mesaj Sayısı:** {grup_bilgi.get('mesaj_sayisi', 0)}
👥 **Üye Sayısı:** {grup_bilgi.get('uye_sayisi', 'Bilinmiyor')}

🎯 **Grup Yönetimi:**
Aşağıdaki menülerden grup yönetim özelliklerini kullanabilirsin!"""
        else:
            # Özel sohbetteyiz
            mesaj = f"""🏢 **GRUP YÖNETİM MERKEZİ** 🏢

👋 Merhaba {user.first_name}!

📊 **Toplam Grup Sayısı:** {len(self.grup_listesi)}

🎯 **Yönetim Paneli:**
Bot yöneticisi olarak tüm grup özelliklerini yönetebilirsin!

💡 **İpucu:** Bu menüyü grup içinde de kullanabilirsin!"""

        await update.message.reply_text(
            mesaj,
            reply_markup=keyboard,
            parse_mode='Markdown'
        )

    async def grup_yonetim_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Grup yönetim menüsü"""
        keyboard = self.olustur_klavye([
            [{"text": "📋 Grup Listesi", "callback": "grup_listesi"}, {"text": "📊 İstatistikler", "callback": "grup_stats"}],
            [{"text": "📢 Mesaj Gönder", "callback": "grup_mesaj_menu"}, {"text": "📡 Toplu Mesaj", "callback": "grup_broadcast_menu"}],
            [{"text": "🔙 Ana Menü", "callback": "ana_menu"}]
        ])
        
        await update.message.reply_text(
            "🏢 **GRUP YÖNETİM MERKEZİ** 🏢\n\nGrup yönetimi için hangi işlemi seçiyorsun?\n\n💡 Bot yöneticisi olarak tüm gruplara mesaj gönderebilirsin!",
            reply_markup=keyboard,
            parse_mode='Markdown'
        )

    async def grup_uyelik_takip(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Bot bir grupa eklendiğinde çalışır"""
        if update.my_chat_member:
            chat = update.effective_chat
            new_status = update.my_chat_member.new_chat_member.status
            
            if new_status in ['member', 'administrator']:
                # Bot gruba eklendi
                grup_id = chat.id
                grup_ismi = chat.title or "Bilinmeyen Grup"
                
                self.grup_listesi[grup_id] = {
                    'isim': grup_ismi,
                    'tür': chat.type,
                    'kayit_tarihi': datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                    'uye_sayisi': await self.grup_uye_sayisi_al(context, grup_id),
                    'mesaj_sayisi': 0,
                    'son_aktivite': datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                    'bot_durumu': new_status
                }
                
                # Gruba hoş geldin mesajı gönder
                await context.bot.send_message(
                    chat_id=grup_id,
                    text=f"""
🎉 **GRUBA HOŞ GELDİM!** 🎉

Merhaba {grup_ismi}! 🏢
Ben ZEKA-BOT, sizin yeni AI arkadaşınızım! 🤖

🎯 **Grup içinde yapabileceklerim:**
• 🎮 Interaktif oyunlar ve yarışmalar
• 🎵 Müzik önerileri ve dinleme menüsü
• 📊 Grup istatistikleri ve aktiflik takibi
• 🔔 Otomatik günlük raporlar

📝 **Komutlar:** `/bot` - Bot menüsü, `/start` - Ana menü
🔇 **Sessiz Mod:** Normal sohbete karışmam, sadece komutlara yanıt veririm!

✨ Grup oyunlarınızı renklendireceğim!
                    """,
                    parse_mode='Markdown'
                )
                
            elif new_status in ['left', 'kicked']:
                # Bot gruptan çıkarıldı
                if grup_id in self.grup_listesi:
                    del self.grup_listesi[grup_id]

    async def grup_uye_sayisi_al(self, context, grup_id):
        """Grup üye sayısını al"""
        try:
            chat_member_count = await context.bot.get_chat_member_count(grup_id)
            return chat_member_count
        except:
            return "Bilinmiyor"

    async def grup_mesaj_takip(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Grup mesajlarını takip et"""
        if update.effective_chat.type in ['group', 'supergroup']:
            grup_id = update.effective_chat.id
            user_id = update.effective_user.id
            user_name = update.effective_user.first_name or "Bilinmeyen"
            
            # Grup bilgilerini güncelle
            if grup_id in self.grup_listesi:
                self.grup_listesi[grup_id]['mesaj_sayisi'] += 1
                self.grup_listesi[grup_id]['son_aktivite'] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
                
                # Aktif üye takibi ekle
                if 'aktif_uyeler' not in self.grup_listesi[grup_id]:
                    self.grup_listesi[grup_id]['aktif_uyeler'] = {}
                    
                if user_id not in self.grup_listesi[grup_id]['aktif_uyeler']:
                    self.grup_listesi[grup_id]['aktif_uyeler'][user_id] = {
                        'isim': user_name,
                        'mesaj_sayisi': 0,
                        'ilk_mesaj': datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                        'son_mesaj': datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
                    }
                
                # Kullanıcı istatistiklerini güncelle
                self.grup_listesi[grup_id]['aktif_uyeler'][user_id]['mesaj_sayisi'] += 1
                self.grup_listesi[grup_id]['aktif_uyeler'][user_id]['son_mesaj'] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
                self.grup_listesi[grup_id]['aktif_uyeler'][user_id]['isim'] = user_name  # İsim güncellemesi
                
                # Günlük mesaj takibi
                if 'gunluk_mesaj' not in self.grup_listesi[grup_id]['aktif_uyeler'][user_id]:
                    self.grup_listesi[grup_id]['aktif_uyeler'][user_id]['gunluk_mesaj'] = 0
                self.grup_listesi[grup_id]['aktif_uyeler'][user_id]['gunluk_mesaj'] += 1
                
                # Grup günlük mesaj sayısı
                if 'gunluk_mesaj_sayisi' not in self.grup_listesi[grup_id]:
                    self.grup_listesi[grup_id]['gunluk_mesaj_sayisi'] = 0
                self.grup_listesi[grup_id]['gunluk_mesaj_sayisi'] += 1
                
            else:
                # Yeni grup kaydet
                self.grup_listesi[grup_id] = {
                    'isim': update.effective_chat.title or "Bilinmeyen Grup",
                    'tür': update.effective_chat.type,
                    'kayit_tarihi': datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                    'uye_sayisi': await self.grup_uye_sayisi_al(context, grup_id),
                    'mesaj_sayisi': 1,
                    'son_aktivite': datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                    'bot_durumu': 'member',
                    'aktif_uyeler': {
                        user_id: {
                            'isim': user_name,
                            'mesaj_sayisi': 1,
                            'ilk_mesaj': datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                            'son_mesaj': datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
                        }
                    }
                }

    async def grup_listesi_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Botun bulunduğu grupları listele"""
        user_id = update.effective_user.id
        
        # Sadece bot yöneticileri kullanabilir (güvenlik için)
        if len(self.grup_listesi) == 0:
            await update.message.reply_text(
                "📋 **GRUP LİSTESİ**\n\n🔍 Henüz hiçbir gruba eklenmemişim!\n\n💡 **Nasıl grup eklerim?**\n1. Beni bir gruba ekle\n2. /start komutunu grupta kullan\n3. Grup otomatik olarak kaydedilir!",
                parse_mode='Markdown'
            )
            return
        
        grup_text = "📋 **BAĞLI GRUPLAR** 📋\n\n"
        for grup_id, grup_info in self.grup_listesi.items():
            grup_text += f"🏢 **{grup_info.get('isim', 'Bilinmeyen Grup')}**\n"
            grup_text += f"🆔 ID: `{grup_id}`\n"
            grup_text += f"👥 Üye: {grup_info.get('uye_sayisi', 'Bilinmiyor')}\n"
            grup_text += f"📅 Kayıt: {grup_info.get('kayit_tarihi', 'Bilinmiyor')}\n\n"
        
        grup_text += "💬 **Grup mesajı göndermek için:**\n`/grup_mesaj <grup_id> <mesaj>`"
        
        await update.message.reply_text(grup_text, parse_mode='Markdown')

    async def grup_mesaj_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Belirli bir gruba mesaj gönder"""
        user_id = update.effective_user.id
        
        if not context.args or len(context.args) < 2:
            await update.message.reply_text(
                "❌ **Kullanım Hatası!**\n\n📝 **Doğru kullanım:**\n`/grup_mesaj <grup_id> <mesaj>`\n\n💡 **Örnek:**\n`/grup_mesaj -1001234567890 Merhaba grup!`\n\n📋 Grup ID'lerini görmek için: `/grup_listesi`",
                parse_mode='Markdown'
            )
            return
        
        try:
            grup_id = int(context.args[0])
            mesaj = ' '.join(context.args[1:])
            
            if not mesaj:
                await update.message.reply_text("❌ Mesaj boş olamaz!")
                return
            
            # Gruba mesaj gönder
            try:
                await context.bot.send_message(
                    chat_id=grup_id,
                    text=f"📢 **BOT MESAJI** 📢\n\n{mesaj}\n\n🤖 Bu mesaj bot yöneticisi tarafından gönderildi.",
                    parse_mode='Markdown'
                )
                
                await update.message.reply_text(
                    f"✅ **Mesaj Gönderildi!**\n\n📍 **Grup:** {grup_id}\n💬 **Mesaj:** {mesaj[:50]}{'...' if len(mesaj) > 50 else ''}",
                    parse_mode='Markdown'
                )
                
            except Exception as e:
                await update.message.reply_text(
                    f"❌ **Mesaj gönderilemedi!**\n\n🔧 **Olası nedenler:**\n• Bot gruptan çıkarılmış\n• Grup ID'si yanlış\n• Mesaj gönderme izni yok\n\n📋 **Hata:** {str(e)[:100]}",
                    parse_mode='Markdown'
                )
                
        except ValueError:
            await update.message.reply_text("❌ Geçersiz grup ID! Sayı olmalı.")

    async def grup_broadcast_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Tüm gruplara toplu mesaj gönder"""
        user_id = update.effective_user.id
        
        if not context.args:
            await update.message.reply_text(
                "❌ **Kullanım Hatası!**\n\n📝 **Doğru kullanım:**\n`/grup_broadcast <mesaj>`\n\n💡 **Örnek:**\n`/grup_broadcast Herkese merhaba!`\n\n⚠️ **Uyarı:** Bu mesaj tüm gruplara gönderilir!",
                parse_mode='Markdown'
            )
            return
        
        mesaj = ' '.join(context.args)
        
        if len(self.grup_listesi) == 0:
            await update.message.reply_text("❌ Hiçbir gruba bağlı değilim!")
            return
        
        # Onay iste
        keyboard = self.olustur_klavye([
            [{"text": "✅ Evet, Gönder", "callback": f"broadcast_confirm_{user_id}"}, {"text": "❌ İptal", "callback": "broadcast_cancel"}]
        ])
        
        # Mesajı geçici olarak sakla
        self.kullanici_verileri[user_id]["bekleyen_broadcast"] = mesaj
        
        await update.message.reply_text(
            f"⚠️ **TOPLU MESAJ ONAY** ⚠️\n\n📢 **Gönderilecek mesaj:**\n{mesaj}\n\n🎯 **Hedef:** {len(self.grup_listesi)} grup\n\n❓ **Emin misin?**",
            reply_markup=keyboard,
            parse_mode='Markdown'
        )

    async def grup_istatistik_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Grup istatistikleri göster"""
        if len(self.grup_listesi) == 0:
            await update.message.reply_text("📊 Henüz hiçbir gruba bağlı değilim!")
            return
        
        toplam_grup = len(self.grup_listesi)
        aktif_gruplar = 0
        toplam_mesaj = 0
        
        # Basit istatistik hesaplama
        for grup_id, grup_info in self.grup_listesi.items():
            if grup_info.get('son_aktivite', ''):
                aktif_gruplar += 1
            toplam_mesaj += grup_info.get('mesaj_sayisi', 0)
        
        istatistik_text = f"""
📊 **GRUP İSTATİSTİKLERİ** 📊

🏢 **Toplam Grup:** {toplam_grup}
✅ **Aktif Grup:** {aktif_gruplar}
💬 **Toplam Mesaj:** {toplam_mesaj}
📈 **Ortalama Mesaj:** {toplam_mesaj // toplam_grup if toplam_grup > 0 else 0}

🔥 **En Aktif Gruplar:**
        """
        
        # En aktif grupları listele (mesaj sayısına göre)
        sorted_gruplar = sorted(
            self.grup_listesi.items(), 
            key=lambda x: x[1].get('mesaj_sayisi', 0), 
            reverse=True
        )[:3]
        
        for i, (grup_id, grup_info) in enumerate(sorted_gruplar, 1):
            istatistik_text += f"\n{i}. {grup_info.get('isim', 'Bilinmeyen')} ({grup_info.get('mesaj_sayisi', 0)} mesaj)"
        
        await update.message.reply_text(istatistik_text, parse_mode='Markdown')

    async def grup_yonetim_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Grup yönetim menüsü"""
        keyboard = self.olustur_klavye([
            [{"text": "📋 Grup Listesi", "callback": "grup_listesi"}, {"text": "📊 İstatistikler", "callback": "grup_stats"}],
            [{"text": "🏆 Aktiflik Sıralaması", "callback": "grup_aktiflik"}, {"text": "� Detaylı Rapor", "callback": "grup_rapor_menu"}],
            [{"text": "📢 Mesaj Gönder", "callback": "grup_mesaj_menu"}, {"text": "� Toplu Mesaj", "callback": "grup_broadcast_menu"}],
            [{"text": "🔙 Ana Menü", "callback": "ana_menu"}]
        ])
        
        # CallbackQuery veya Update objesi kontrolü
        if hasattr(update, 'edit_message_text'):
            await update.edit_message_text(
                "🏢 **GRUP YÖNETİM MERKEZİ** 🏢\n\nGrup yönetimi için hangi işlemi seçiyorsun?\n\n💡 Bot yöneticisi olarak tüm gruplara mesaj gönderebilirsin!",
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(
                "🏢 **GRUP YÖNETİM MERKEZİ** 🏢\n\nGrup yönetimi için hangi işlemi seçiyorsun?\n\n💡 Bot yöneticisi olarak tüm gruplara mesaj gönderebilirsin!",
                reply_markup=keyboard,
                parse_mode='Markdown'
            )

    async def grup_aktiflik_siralamasi_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Grupların aktiflik sıralamasını göster"""
        if len(self.grup_listesi) == 0:
            await update.message.reply_text(
                "📊 **AKTİFLİK SIRALAMASI**\n\n❌ Henüz hiçbir gruba bağlı değilim!\n\n💡 Beni gruplara ekleyerek aktiflik takibini başlatabilirsin!",
                parse_mode='Markdown'
            )
            return
        
        # Grupları aktiflik kriterlerine göre sırala
        sorted_gruplar = sorted(
            self.grup_listesi.items(),
            key=lambda x: (
                x[1].get('mesaj_sayisi', 0),  # Ana kriter: mesaj sayısı
                x[1].get('uye_sayisi', 0) if isinstance(x[1].get('uye_sayisi', 0), int) else 0,  # İkinci kriter: üye sayısı
                x[1].get('son_aktivite', '0000-00-00')  # Üçüncü kriter: son aktivite
            ),
            reverse=True
        )
        
        aktiflik_text = "🏆 **GRUP AKTİFLİK SIRALAMASI** 🏆\n\n"
        
        for i, (grup_id, grup_info) in enumerate(sorted_gruplar, 1):
            grup_ismi = grup_info.get('isim', 'Bilinmeyen Grup')
            mesaj_sayisi = grup_info.get('mesaj_sayisi', 0)
            uye_sayisi = grup_info.get('uye_sayisi', 'Bilinmiyor')
            son_aktivite = grup_info.get('son_aktivite', 'Hiç')
            
            # Aktiflik seviyesi belirleme
            if mesaj_sayisi >= 100:
                aktiflik_emoji = "🔥"  # Çok aktif
                aktiflik_text_str = "Çok Aktif"
            elif mesaj_sayisi >= 50:
                aktiflik_emoji = "⚡"  # Aktif
                aktiflik_text_str = "Aktif"
            elif mesaj_sayisi >= 10:
                aktiflik_emoji = "💫"  # Orta
                aktiflik_text_str = "Orta"
            elif mesaj_sayisi > 0:
                aktiflik_emoji = "🌟"  # Düşük
                aktiflik_text_str = "Düşük"
            else:
                aktiflik_emoji = "😴"  # İnaktif
                aktiflik_text_str = "İnaktif"
            
            # Sıralama emoji'si
            if i == 1:
                sira_emoji = "🥇"
            elif i == 2:
                sira_emoji = "🥈"
            elif i == 3:
                sira_emoji = "🥉"
            else:
                sira_emoji = f"{i}."
            
            aktiflik_text += f"""
{sira_emoji} **{grup_ismi}** {aktiflik_emoji}
💬 **Mesaj:** {mesaj_sayisi}
👥 **Üye:** {uye_sayisi}
📅 **Son Aktivite:** {son_aktivite.split(' ')[0] if son_aktivite != 'Hiç' else 'Hiç'}
📊 **Durum:** {aktiflik_text_str}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        
        # Özet istatistikler
        toplam_mesaj = sum(grup_info.get('mesaj_sayisi', 0) for grup_info in self.grup_listesi.values())
        en_aktif_grup = sorted_gruplar[0] if sorted_gruplar else None
        
        aktiflik_text += f"""
📈 **ÖZET İSTATİSTİKLER:**
• Toplam Grup: {len(self.grup_listesi)}
• Toplam Mesaj: {toplam_mesaj}
• En Aktif: {en_aktif_grup[1].get('isim', 'Bilinmiyor') if en_aktif_grup else 'Yok'}
• Ortalama Mesaj: {toplam_mesaj // len(self.grup_listesi)}

📊 **Aktiflik Hesaplama:**
🔥 100+ mesaj: Çok Aktif
⚡ 50+ mesaj: Aktif  
💫 10+ mesaj: Orta
🌟 1+ mesaj: Düşük
😴 0 mesaj: İnaktif
        """
        
        await update.message.reply_text(aktiflik_text, parse_mode='Markdown')

    async def grup_detayli_rapor_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Detaylı grup analiz raporu"""
        if not context.args:
            await update.message.reply_text(
                "❌ **Kullanım Hatası!**\n\n📝 **Doğru kullanım:**\n`/grup_rapor <grup_id>`\n\n💡 **Örnek:**\n`/grup_rapor -1001234567890`\n\n📋 Grup ID'lerini görmek için: `/grup_listesi`",
                parse_mode='Markdown'
            )
            return
        
        try:
            grup_id = int(context.args[0])
            
            if grup_id not in self.grup_listesi:
                await update.message.reply_text(
                    f"❌ **Grup Bulunamadı!**\n\nGrup ID: `{grup_id}`\n\n📋 Kayıtlı grupları görmek için: `/grup_listesi`",
                    parse_mode='Markdown'
                )
                return
            
            grup_info = self.grup_listesi[grup_id]
            
            # Aktiflik analizi
            mesaj_sayisi = grup_info.get('mesaj_sayisi', 0)
            kayit_tarihi = grup_info.get('kayit_tarihi', 'Bilinmiyor')
            
            # Günlük ortalama hesaplama
            try:
                kayit_date = datetime.datetime.strptime(kayit_tarihi, "%Y-%m-%d %H:%M")
                gecen_gun = (datetime.datetime.now() - kayit_date).days + 1
                gunluk_ortalama = mesaj_sayisi / gecen_gun if gecen_gun > 0 else 0
            except:
                gecen_gun = 1
                gunluk_ortalama = mesaj_sayisi
            
            # Aktiflik seviyesi
            if gunluk_ortalama >= 10:
                aktiflik_seviye = "🔥 Çok Aktif"
                aktiflik_renk = "🟢"
            elif gunluk_ortalama >= 5:
                aktiflik_seviye = "⚡ Aktif"
                aktiflik_renk = "🟡"
            elif gunluk_ortalama >= 1:
                aktiflik_seviye = "💫 Orta"
                aktiflik_renk = "🟠"
            elif mesaj_sayisi > 0:
                aktiflik_seviye = "🌟 Düşük"
                aktiflik_renk = "🔴"
            else:
                aktiflik_seviye = "😴 İnaktif"
                aktiflik_renk = "⚫"
            
            rapor_text = f"""
📊 **DETAYLI GRUP RAPORU** 📊

🏢 **GRUP BİLGİLERİ:**
• **İsim:** {grup_info.get('isim', 'Bilinmeyen')}
• **ID:** `{grup_id}`
• **Tür:** {grup_info.get('tür', 'Bilinmiyor')}
• **Üye Sayısı:** {grup_info.get('uye_sayisi', 'Bilinmiyor')}

📅 **AKTİVİTE BİLGİLERİ:**
• **Kayıt Tarihi:** {kayit_tarihi}
• **Son Aktivite:** {grup_info.get('son_aktivite', 'Hiç')}
• **Toplam Mesaj:** {mesaj_sayisi}
• **Günlük Ortalama:** {gunluk_ortalama:.1f} mesaj
• **Aktif Gün Sayısı:** {gecen_gun}

{aktiflik_renk} **AKTİFLİK DEĞERLENDİRMESİ:**
• **Seviye:** {aktiflik_seviye}
• **Bot Durumu:** {grup_info.get('bot_durumu', 'member')}

📈 **PERFORMANS ANALİZİ:**
• **Haftalık Tahmini:** {gunluk_ortalama * 7:.0f} mesaj
• **Aylık Tahmini:** {gunluk_ortalama * 30:.0f} mesaj
• **Büyüme Trendi:** {'📈 Artan' if gunluk_ortalama > 2 else '📉 Azalan' if gunluk_ortalama < 1 else '➡️ Sabit'}

💡 **ÖNERİLER:**
{f"• Grup çok aktif! Aktiviteyi sürdürün 🎉" if gunluk_ortalama >= 5 else 
 f"• Grup aktivitesini artırmak için oyunlar oynayın 🎮" if gunluk_ortalama >= 1 else
 f"• Gruba daha fazla katılım sağlanmalı 📢"}
            """
            
            await update.message.reply_text(rapor_text, parse_mode='Markdown')
            
        except ValueError:
            await update.message.reply_text("❌ Geçersiz grup ID! Sayı olmalı.")
        except Exception as e:
            await update.message.reply_text(f"❌ Rapor oluşturulurken hata: {str(e)[:100]}")

    async def aktif_uyeler_raporu_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Grup aktif üyeler raporu - Sadece grupta kullanılabilir"""
        
        # Sadece grup sohbetlerinde çalışır
        if update.effective_chat.type not in ['group', 'supergroup']:
            await update.message.reply_text(
                "❌ **GRUP KOMUTU**\n\n🔒 Bu komut sadece grup sohbetlerinde kullanılabilir.\n\n💡 **Nasıl kullanırım?**\n1. Beni bir gruba ekle\n2. Grupta `/aktif_uyeler` komutunu kullan",
                parse_mode='Markdown'
            )
            return
            
        grup_id = update.effective_chat.id
        grup_name = update.effective_chat.title or "Bu Grup"
        
        # Grup verilerini kontrol et
        if grup_id not in self.grup_listesi:
            await update.message.reply_text(
                "📊 **GRUP VERİLERİ YOK**\n\n⚠️ Bu grup henüz veri tabanında kayıtlı değil.\n\n💡 **Çözüm:**\n• Biraz daha mesaj atın\n• Bot otomatik olarak verileri kaydetmeye başlayacak",
                parse_mode='Markdown'
            )
            return
            
        grup_info = self.grup_listesi[grup_id]
        
        # Aktif üyeler verisi var mı kontrol et
        if 'aktif_uyeler' not in grup_info or not grup_info['aktif_uyeler']:
            await update.message.reply_text(
                "👥 **AKTİF ÜYE VERİSİ YOK**\n\n⚠️ Henüz aktif üye verisi toplanmamış.\n\n🔄 **Durum:**\n• Bot mesajları izlemeye yeni başladı\n• Üyeler mesaj atınca veriler toplanacak",
                parse_mode='Markdown'
            )
            return
            
        # Aktif üyeleri mesaj sayısına göre sırala
        aktif_uyeler = grup_info['aktif_uyeler']
        sirali_uyeler = sorted(
            aktif_uyeler.items(),
            key=lambda x: x[1]['mesaj_sayisi'],
            reverse=True
        )
        
        # Rapor oluştur
        rapor_text = f"""👥 **AKTİF ÜYELER RAPORU** 👥

🏢 **Grup:** {grup_name}
📊 **Toplam Mesaj:** {grup_info.get('mesaj_sayisi', 0)}
👤 **Takip Edilen Üyeler:** {len(aktif_uyeler)}

🏆 **EN AKTİF ÜYELER:**

"""
        
        # En aktif 10 üyeyi göster
        for i, (user_id, user_data) in enumerate(sirali_uyeler[:10], 1):
            # Medal emojileri
            if i == 1:
                medal = "🥇"
            elif i == 2:
                medal = "🥈"
            elif i == 3:
                medal = "🥉"
            else:
                medal = f"{i}️⃣"
                
            user_name = user_data.get('isim', 'Bilinmeyen')
            mesaj_sayisi = user_data.get('mesaj_sayisi', 0)
            son_mesaj = user_data.get('son_mesaj', 'Bilinmiyor')
            
            # Yüzdelik hesapla
            yuzde = (mesaj_sayisi / grup_info.get('mesaj_sayisi', 1)) * 100
            
            # Aktivite seviyesi
            if mesaj_sayisi >= 50:
                aktivite = "🔥 Süper Aktif"
            elif mesaj_sayisi >= 20:
                aktivite = "⚡ Çok Aktif"
            elif mesaj_sayisi >= 10:
                aktivite = "💫 Aktif"
            else:
                aktivite = "📝 Yeni"
                
            rapor_text += f"""{medal} **{user_name}**
   💬 {mesaj_sayisi} mesaj (%{yuzde:.1f})
   🏷️ {aktivite}
   🕐 Son: {son_mesaj[:10]}

"""

        # Alt bilgi
        rapor_text += f"""📈 **GRUP STATİSTİKLERİ:**
• **En Aktif Gün:** {max(sirali_uyeler, key=lambda x: x[1]['mesaj_sayisi'])[1].get('son_mesaj', 'Bilinmiyor')[:10] if sirali_uyeler else 'Veri yok'}
• **Bot Kayıt Tarihi:** {grup_info.get('kayit_tarihi', 'Bilinmiyor')[:10]}
• **Son Güncelleme:** {grup_info.get('son_aktivite', 'Şimdi')[:16]}

🤖 **Not:** Bu veriler bot eklendikten sonra toplanan mesajlara dayanır."""

        await update.message.reply_text(rapor_text, parse_mode='Markdown')

    async def otomatik_aktiflik_paylasimi(self):
        """Her akşam 20:00'da otomatik aktiflik ve aktif üyeler raporu paylaş"""
        if not self.otomatik_aktiflik_aktif or len(self.grup_listesi) == 0:
            return
        
        try:
            bugun = datetime.datetime.now().strftime("%Y-%m-%d")
            
            # Her grup için ayrı rapor oluştur ve gönder
            for grup_id, grup_info in self.grup_listesi.items():
                try:
                    grup_ismi = grup_info.get('isim', 'Bilinmeyen Grup')
                    
                    # Grup günlük rapor başlığı
                    rapor_mesaj = f"""📊 **GÜNLÜK GRUP RAPORU** 📊
📅 **Tarih:** {bugun}
🏢 **Grup:** {grup_ismi}

"""
                    
                    # Aktif üyeler raporunu oluştur
                    if 'aktif_uyeler' in grup_info and grup_info['aktif_uyeler']:
                        aktif_uyeler = grup_info['aktif_uyeler']
                        
                        # Günlük mesajlara göre sırala
                        sirali_uyeler = sorted(
                            aktif_uyeler.items(),
                            key=lambda x: x[1].get('gunluk_mesaj', 0),
                            reverse=True
                        )
                        
                        # Sadece bugün mesaj atmış üyeleri göster
                        bugun_aktif_uyeler = [(uid, udata) for uid, udata in sirali_uyeler if udata.get('gunluk_mesaj', 0) > 0]
                        
                        if bugun_aktif_uyeler:
                            rapor_mesaj += f"""👥 **BUGÜNÜN EN AKTİF ÜYELERİ:**

"""
                            # Bugün aktif olan üyeleri sırala
                            for i, (user_id, user_data) in enumerate(bugun_aktif_uyeler[:5], 1):
                                user_name = user_data.get('isim', 'Bilinmeyen')
                                gunluk_mesaj = user_data.get('gunluk_mesaj', 0)
                                rapor_mesaj += f"{i}. 👤 {user_name} - {gunluk_mesaj} mesaj\n"
                        
                        # En aktif 5 üyeyi göster (genel)
                        rapor_mesaj += f"""

📊 **GENEL AKTİFLİK SIRALAMASI:**

"""
                        for i, (user_id, user_data) in enumerate(sirali_uyeler[:5], 1):
                            if i == 1:
                                medal = "🥇"
                            elif i == 2:
                                medal = "�"  
                            elif i == 3:
                                medal = "�"
                            else:
                                medal = f"{i}️⃣"
                                
                            user_name = user_data.get('isim', 'Bilinmeyen')
                            mesaj_sayisi = user_data.get('mesaj_sayisi', 0)
                            
                            # Yüzdelik hesapla
                            yuzde = (mesaj_sayisi / grup_info.get('mesaj_sayisi', 1)) * 100
                            
                            # Aktivite seviyesi emoji
                            if mesaj_sayisi >= 50:
                                aktivite_emoji = "🔥"
                            elif mesaj_sayisi >= 20:
                                aktivite_emoji = "⚡"
                            elif mesaj_sayisi >= 10:
                                aktivite_emoji = "💫"
                            else:
                                aktivite_emoji = "⭐"
                                
                            rapor_mesaj += f"{medal} **{user_name}** {aktivite_emoji}\n   💬 {mesaj_sayisi} mesaj (%{yuzde:.1f})\n\n"
                        
                        # Grup istatistikleri
                        rapor_mesaj += f"""� **GRUP İSTATİSTİKLERİ:**
• **Toplam Mesaj:** {grup_info.get('mesaj_sayisi', 0)}
• **Aktif Üye:** {len(aktif_uyeler)}
• **Ortalama:** {grup_info.get('mesaj_sayisi', 0) // len(aktif_uyeler) if len(aktif_uyeler) > 0 else 0} mesaj/üye

"""
                    else:
                        rapor_mesaj += """👥 **AKTİF ÜYE VERİSİ:**
⚠️ Henüz yeterli veri toplanmamış.
💬 Grup üyeleri mesaj attıkça veriler güncellenecek.

"""
                    
                    # Alt bilgi
                    rapor_mesaj += """🎯 **YARININ HEDEFLERİ:**
• Daha fazla sohbete katılın! 💬
• Bot oyunlarını deneyin! 🎮  
• Müzik komutlarını kullanın! 🎵

🤖 **Bu rapor her gün saat 20:00'da otomatik gönderilir.**
📊 Daha detaylı analiz için: `/aktif_uyeler`"""

                    # Rapora gönder
                    await self.application.bot.send_message(
                        chat_id=grup_id,
                        text=rapor_mesaj,
                        parse_mode='Markdown'
                    )
                    
                    await asyncio.sleep(1)  # Rate limiting için bekle
                    
                except Exception as grup_error:
                    print(f"Grup {grup_id} ({grup_info.get('isim', 'Bilinmeyen')}) için rapor gönderilemedi: {grup_error}")
                    
        except Exception as e:
            print(f"Otomatik günlük rapor paylaşımında hata: {e}")

    async def gunaydin_mesaji_gonder(self):
        """Her sabah 07:00'da tüm gruplara günaydın mesajı gönder"""
        if len(self.grup_listesi) == 0:
            return
        
        try:
            # Günaydın mesajları listesi
            gunaydin_mesajlari = [
                """🌅 **GÜNAYDINN!** 🌅

☀️ Yeni bir gün, yeni umutlar! 
🌸 Güzel bir gün geçirmeniz dileğiyle...

💫 **Bugün sizleri neler bekliyor:**
🎮 Eğlenceli oyunlar
🎵 Müzik etkinlikleri  
💬 Keyifli sohbetler
🏆 Heyecanlı yarışmalar

🤖 Bot oyunlarını /oyunlar komutuyla keşfedebilirsiniz!

Herkese güzel bir gün! 🌈✨""",

                """🌞 **İYİ SABAHLAR!** 🌞

🌻 Gülümseyin, yeni bir gün başlıyor! 
☕ Kahvenizi alın, enerjinizi toplayın!

🎯 **Bugün yapabilecekleriniz:**
🎲 Kelime oyunları oynayın
🧠 Bilgi yarışmasına katılın
🎪 Matematik oyununu deneyin
🎨 Emoji tahmin edin

📱 /oyunlar yazarak başlayabilirsiniz!

Harika bir gün geçirin! 🌺🎉""",

                """🌅 **GÜZEL BİR SABAH!** 🌅

🌱 Her yeni gün yeni bir fırsat!
🌈 Pozitif enerjinizi saçın etrafınıza!

⭐ **Bot oyunlarıyla eğlenmeye ne dersiniz:**
🎯 Hedef oyunu
🔤 Kelime bulma
🎵 Müzik tahmin
🧩 Bulmaca çözme

🚀 Oyunlar için /oyunlar komutunu kullanın!

Mutlu, sağlıklı bir gün dilerim! 🌟💖""",

                """☀️ **HAYIRLI SABAHLAR!** ☀️

🌸 Başarı dolu bir gün olsun!
💪 Hedefinize bir adım daha yaklaşın!

🎊 **Grup aktiviteleri:**
🎮 İnteraktif oyunlar
🎪 Eğlenceli yarışmalar
🎭 Yaratıcı etkinlikler
🎨 Sosyal oyunlar

🎯 /oyunlar ile tüm oyunları görüntüleyin!

Size muhteşem bir gün! 🌻🎈"""
            ]
            
            # Rastgele bir mesaj seç
            import random
            gunaydin_mesaji = random.choice(gunaydin_mesajlari)
            
            # Tüm gruplara gönder
            gonderilen_grup_sayisi = 0
            for grup_id in self.grup_listesi.keys():
                try:
                    await self.application.bot.send_message(
                        chat_id=grup_id,
                        text=gunaydin_mesaji,
                        parse_mode='Markdown'
                    )
                    gonderilen_grup_sayisi += 1
                    await asyncio.sleep(0.5)  # Rate limiting için bekle
                except Exception as grup_error:
                    print(f"Grup {grup_id}'e günaydın mesajı gönderilemedi: {grup_error}")
            
            print(f"🌅 Günaydın mesajı {gonderilen_grup_sayisi} gruba gönderildi")
                    
        except Exception as e:
            print(f"Günaydın mesajı gönderiminde hata: {e}")

    def scheduler_worker(self):
        """Scheduler thread'i"""
        while self.scheduler_running:
            schedule.run_pending()
            time.sleep(1)

    def start_scheduler(self):
        """Scheduler'ı başlat"""
        if not self.scheduler_running:
            # Her gün 20:00'da otomatik aktiflik paylaşımı
            schedule.every().day.at(self.aktiflik_paylasim_saati).do(
                self.schedule_aktiflik_paylasimi
            )
            
            # Her gün 07:00'da günaydın mesajı
            schedule.every().day.at("07:00").do(
                self.schedule_gunaydin_mesaji
            )
            
            # Her gün 00:01'de günlük verileri sıfırla
            schedule.every().day.at("00:01").do(
                self.schedule_gunluk_reset
            )
            
            self.scheduler_running = True
            self.scheduler_thread = threading.Thread(target=self.scheduler_worker, daemon=True)
            self.scheduler_thread.start()
            print(f"🕒 Otomatik aktiflik paylaşımı planlandı: {self.aktiflik_paylasim_saati}")
            print(f"🌅 Günaydın mesajı planlandı: 07:00")
            print(f"🔄 Günlük veri sıfırlama planlandı: 00:01")

    def schedule_aktiflik_paylasimi(self):
        """Scheduler için wrapper fonksiyon"""
        if self.application:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self.otomatik_aktiflik_paylasimi())
            loop.close()

    def schedule_gunaydin_mesaji(self):
        """Günaydın mesajı için scheduler wrapper fonksiyon"""
        if self.application:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self.gunaydin_mesaji_gonder())
            loop.close()

    def schedule_gunluk_reset(self):
        """Günlük veri sıfırlama için scheduler wrapper fonksiyon"""
        if self.application:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self.gunluk_veri_sifirla())
            loop.close()

    async def gunluk_veri_sifirla(self):
        """Her gün gece yarısında günlük verileri sıfırla"""
        try:
            print("🔄 Günlük veri sıfırlama başlatılıyor...")
            
            for grup_id, grup_info in self.grup_listesi.items():
                if 'aktif_uyeler' in grup_info:
                    # Her kullanıcının günlük mesaj sayısını sıfırla
                    for user_id, user_data in grup_info['aktif_uyeler'].items():
                        # Toplam mesaj sayısını koruyalım, ama günlük sıfırlama için ayrı alan açalım
                        if 'gunluk_mesaj' not in user_data:
                            user_data['gunluk_mesaj'] = user_data.get('mesaj_sayisi', 0)
                        user_data['gunluk_mesaj'] = 0
                    
                    # Grup günlük mesaj sayısını da sıfırla
                    if 'gunluk_mesaj_sayisi' not in grup_info:
                        grup_info['gunluk_mesaj_sayisi'] = grup_info.get('mesaj_sayisi', 0)
                    grup_info['gunluk_mesaj_sayisi'] = 0
            
            # Verileri kaydet
            self.verileri_kaydet()
            print("✅ Günlük veri sıfırlama tamamlandı!")
            
        except Exception as e:
            print(f"❌ Günlük veri sıfırlama hatası: {e}")

    def stop_scheduler(self):
        """Scheduler'ı durdur"""
        self.scheduler_running = False
        schedule.clear()
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=1.0)

    async def aktiflik_ayarlari_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Otomatik aktiflik paylaşım ayarları"""
        if not context.args:
            # Mevcut ayarları göster
            durum = "✅ Aktif" if self.otomatik_aktiflik_aktif else "❌ Pasif"
            ayar_text = f"""
⚙️ **OTOMATİK AKTİFLİK AYARLARI** ⚙️

📊 **Durum:** {durum}
🕐 **Paylaşım Saati:** {self.aktiflik_paylasim_saati}
🏢 **Hedef Grup Sayısı:** {len(self.grup_listesi)}

📝 **Kullanım:**
• `/aktiflik_ayar ac` - Otomatik paylaşımı aç
• `/aktiflik_ayar kapat` - Otomatik paylaşımı kapat
• `/aktiflik_ayar saat 21:30` - Saati değiştir
• `/aktiflik_ayar test` - Test mesajı gönder

ℹ️ **Bilgi:** Her akşam belirlenen saatte tüm gruplara günlük aktiflik raporu gönderilir.
            """
            
            await update.message.reply_text(ayar_text, parse_mode='Markdown')
            return
        
        komut = context.args[0].lower()
        
        if komut == "ac":
            self.otomatik_aktiflik_aktif = True
            self.start_scheduler()
            await update.message.reply_text(
                "✅ **Otomatik aktiflik paylaşımı açıldı!**\n\n🕐 Her akşam " + 
                f"{self.aktiflik_paylasim_saati}'da tüm gruplara aktiflik raporu gönderilecek.",
                parse_mode='Markdown'
            )
            
        elif komut == "kapat":
            self.otomatik_aktiflik_aktif = False
            await update.message.reply_text(
                "❌ **Otomatik aktiflik paylaşımı kapatıldı.**\n\n💡 Açmak için: `/aktiflik_ayar ac`",
                parse_mode='Markdown'
            )
            
        elif komut == "saat" and len(context.args) >= 2:
            yeni_saat = context.args[1]
            try:
                # Saat formatını kontrol et
                datetime.datetime.strptime(yeni_saat, "%H:%M")
                self.aktiflik_paylasim_saati = yeni_saat
                
                # Scheduler'ı yeniden başlat
                self.stop_scheduler()
                if self.otomatik_aktiflik_aktif:
                    self.start_scheduler()
                
                await update.message.reply_text(
                    f"🕐 **Paylaşım saati güncellendi!**\n\n⏰ Yeni saat: {yeni_saat}\n📅 Her gün bu saatte aktiflik raporu gönderilecek.",
                    parse_mode='Markdown'
                )
            except ValueError:
                await update.message.reply_text(
                    "❌ **Geçersiz saat formatı!**\n\n💡 **Doğru format:** HH:MM\n📝 **Örnek:** `/aktiflik_ayar saat 21:30`",
                    parse_mode='Markdown'
                )
                
        elif komut == "test":
            await update.message.reply_text("🧪 **Test aktiflik raporu gönderiliyor...**")
            await self.otomatik_aktiflik_paylasimi()
            await update.message.reply_text("✅ **Test raporu gönderildi!**")
            
        else:
            await update.message.reply_text(
                "❌ **Geçersiz komut!**\n\n📝 **Kullanım:**\n• `/aktiflik_ayar ac/kapat`\n• `/aktiflik_ayar saat HH:MM`\n• `/aktiflik_ayar test`",
                parse_mode='Markdown'
            )

    async def grup_cagirma_ayarlari_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Grup çağırma ayarları"""
        if not context.args:
            # Mevcut ayarları göster
            durum = "✅ Aktif" if self.grup_cagirma_aktif else "❌ Pasif"
            komutlar_str = ", ".join(self.cagirma_komutlari)
            
            ayar_text = f"""
🗣️ **GRUP ÇAĞIRMA AYARLARI** 🗣️

📊 **Durum:** {durum}
🎯 **Çağırma Komutları:** {komutlar_str}
💬 **Yanıt Çeşidi:** {len(self.cagirma_yanitlari)} farklı yanıt

📝 **Kullanım:**
• `/cagirma_ayar ac` - Grup çağırmayı aç
• `/cagirma_ayar kapat` - Grup çağırmayı kapat
• `/cagirma_ayar komut_ekle <komut>` - Yeni çağırma komutu ekle
• `/cagirma_ayar komut_sil <komut>` - Çağırma komutunu sil
• `/cagirma_ayar test` - Test çağırma yap

ℹ️ **Bilgi:** Gruplarda bu komutlardan biriyle botu çağırabilirsiniz!
            """
            
            await update.message.reply_text(ayar_text, parse_mode='Markdown')
            return
        
        komut = context.args[0].lower()
        
        if komut == "ac":
            self.grup_cagirma_aktif = True
            await update.message.reply_text(
                "✅ **Grup çağırma sistemi açıldı!**\n\n🗣️ Artık gruplarda şu komutlarla beni çağırabilirsiniz:\n• " + 
                "\n• ".join(self.cagirma_komutlari),
                parse_mode='Markdown'
            )
            
        elif komut == "kapat":
            self.grup_cagirma_aktif = False
            await update.message.reply_text(
                "❌ **Grup çağırma sistemi kapatıldı.**\n\n💡 Açmak için: `/cagirma_ayar ac`",
                parse_mode='Markdown'
            )
            
        elif komut == "komut_ekle" and len(context.args) >= 2:
            yeni_komut = context.args[1].lower().replace("@", "")
            if yeni_komut not in self.cagirma_komutlari:
                self.cagirma_komutlari.append(yeni_komut)
                await update.message.reply_text(
                    f"✅ **Yeni çağırma komutu eklendi!**\n\n🎯 **Eklenen:** `{yeni_komut}`\n📝 **Güncel liste:** {', '.join(self.cagirma_komutlari)}",
                    parse_mode='Markdown'
                )
            else:
                await update.message.reply_text("❌ Bu komut zaten mevcut!")
                
        elif komut == "komut_sil" and len(context.args) >= 2:
            silinecek_komut = context.args[1].lower().replace("@", "")
            if silinecek_komut in self.cagirma_komutlari and len(self.cagirma_komutlari) > 1:
                self.cagirma_komutlari.remove(silinecek_komut)
                await update.message.reply_text(
                    f"✅ **Çağırma komutu silindi!**\n\n❌ **Silinen:** `{silinecek_komut}`\n📝 **Güncel liste:** {', '.join(self.cagirma_komutlari)}",
                    parse_mode='Markdown'
                )
            elif len(self.cagirma_komutlari) <= 1:
                await update.message.reply_text("❌ En az bir çağırma komutu kalmalı!")
            else:
                await update.message.reply_text("❌ Bu komut bulunamadı!")
                
        elif komut == "test":
            test_yanit = random.choice(self.cagirma_yanitlari)
            await update.message.reply_text(f"🧪 **Test Çağırma:**\n\n{test_yanit}")
            
        else:
            await update.message.reply_text(
                "❌ **Geçersiz komut!**\n\n📝 **Kullanım:**\n• `/cagirma_ayar ac/kapat`\n• `/cagirma_ayar komut_ekle <komut>`\n• `/cagirma_ayar komut_sil <komut>`\n• `/cagirma_ayar test`",
                parse_mode='Markdown'
            )

    async def grup_cagirma_kontrol(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Grup mesajlarında çağırma kontrolü"""
        if not self.grup_cagirma_aktif or update.effective_chat.type not in ['group', 'supergroup']:
            return False
        
        mesaj_text = update.message.text.lower().strip()
        
        # Çağırma komutlarını kontrol et
        for komut in self.cagirma_komutlari:
            if (mesaj_text.startswith(komut) or 
                f" {komut} " in mesaj_text or 
                mesaj_text.endswith(komut) or
                f"@{komut}" in mesaj_text):
                
                # Rastgele yanıt seç
                yanit = random.choice(self.cagirma_yanitlari)
                
                # Grup aktivitesini güncelle
                await self.grup_mesaj_takip(update, context)
                
                # Çağırma yanıtı gönder
                await update.message.reply_text(yanit)
                
                return True
        
        return False

    async def grup_hizli_komutlar_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Grup için hızlı komutlar menüsü"""
        if update.effective_chat.type not in ['group', 'supergroup']:
            await update.message.reply_text("❌ Bu komut sadece gruplarda kullanılabilir!")
            return
        
        keyboard = self.olustur_klavye([
            [{"text": "🎮 Oyun Oyna", "callback": "grup_oyun_menu"}, {"text": "🎵 Müzik", "callback": "grup_muzik_menu"}],
            [{"text": "🧠 Soru Sor", "callback": "grup_soru"}, {"text": "😄 Espri", "callback": "grup_espri"}],
            [{"text": "📊 Grup İstatistik", "callback": "grup_istatistik_hizli"}, {"text": "🏆 Aktiflik", "callback": "grup_aktiflik_hizli"}],
            [{"text": "❓ Yardım", "callback": "grup_yardim"}]
        ])
        
        await update.message.reply_text(
            f"🎯 **GRUP KOMUT MERKEZİ** 🎯\n\n👥 **Grup:** {update.effective_chat.title}\n🤖 **Bot:** ZEKA-BOT\n\n🚀 Hangi aktiviteyi seçiyorsunuz?",
            reply_markup=keyboard,
            parse_mode='Markdown'
        )

    async def grup_otomatik_yanitlar_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Grup otomatik yanıtlarını yönet"""
        if not context.args:
            await update.message.reply_text(
                """
⚙️ **GRUP OTOMATİK YANITLAR** ⚙️

📝 **Kullanım:**
• `/grup_yanitlar liste` - Mevcut yanıtları listele
• `/grup_yanitlar ekle <tetikleyici> | <yanıt>` - Yeni yanıt ekle
• `/grup_yanitlar sil <tetikleyici>` - Yanıt sil
• `/grup_yanitlar test <tetikleyici>` - Yanıt test et

💡 **Örnek:**
`/grup_yanitlar ekle merhaba | Merhaba! Hoş geldin! 👋`

🎯 **Tetikleyici kelimeler** grup mesajlarında geçtiğinde bot otomatik yanıt verir.
                """,
                parse_mode='Markdown'
            )
            return
        
        # Grup için otomatik yanıtlar sözlüğü (basit implementasyon)
        grup_id = update.effective_chat.id
        if not hasattr(self, 'grup_otomatik_yanitlar'):
            self.grup_otomatik_yanitlar = defaultdict(dict)
        
        komut = context.args[0].lower()
        
        if komut == "liste":
            yanitlar = self.grup_otomatik_yanitlar.get(grup_id, {})
            if yanitlar:
                liste_text = "📋 **GRUP OTOMATİK YANITLARI:**\n\n"
                for tetikleyici, yanit in yanitlar.items():
                    liste_text += f"🔸 `{tetikleyici}` → {yanit}\n"
                await update.message.reply_text(liste_text, parse_mode='Markdown')
            else:
                await update.message.reply_text("📭 Bu grupta henüz otomatik yanıt tanımlanmamış.")
                
        elif komut == "ekle" and len(context.args) >= 2:
            try:
                # Tetikleyici ve yanıtı ayır
                icerik = " ".join(context.args[1:])
                if " | " in icerik:
                    tetikleyici, yanit = icerik.split(" | ", 1)
                    self.grup_otomatik_yanitlar[grup_id][tetikleyici.lower()] = yanit
                    await update.message.reply_text(
                        f"✅ **Otomatik yanıt eklendi!**\n\n🔸 **Tetikleyici:** `{tetikleyici}`\n💬 **Yanıt:** {yanit}",
                        parse_mode='Markdown'
                    )
                else:
                    await update.message.reply_text("❌ **Format hatası!** Kullanım: `/grup_yanitlar ekle <tetikleyici> | <yanıt>`")
            except Exception as e:
                await update.message.reply_text("❌ Yanıt eklenirken hata oluştu!")
                
        elif komut == "sil" and len(context.args) >= 2:
            tetikleyici = context.args[1].lower()
            if grup_id in self.grup_otomatik_yanitlar and tetikleyici in self.grup_otomatik_yanitlar[grup_id]:
                del self.grup_otomatik_yanitlar[grup_id][tetikleyici]
                await update.message.reply_text(f"✅ **Otomatik yanıt silindi:** `{tetikleyici}`", parse_mode='Markdown')
            else:
                await update.message.reply_text("❌ Bu tetikleyici bulunamadı!")
                
        elif komut == "test" and len(context.args) >= 2:
            tetikleyici = context.args[1].lower()
            if grup_id in self.grup_otomatik_yanitlar and tetikleyici in self.grup_otomatik_yanitlar[grup_id]:
                yanit = self.grup_otomatik_yanitlar[grup_id][tetikleyici]
                await update.message.reply_text(f"🧪 **Test Yanıt:**\n\n{yanit}")
            else:
                await update.message.reply_text("❌ Bu tetikleyici için yanıt bulunamadı!")

    async def otomatik_yanit_kontrol(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Grup mesajlarında otomatik yanıt kontrolü"""
        if (update.effective_chat.type not in ['group', 'supergroup'] or 
            not hasattr(self, 'grup_otomatik_yanitlar')):
            return False
        
        grup_id = update.effective_chat.id
        if grup_id not in self.grup_otomatik_yanitlar:
            return False
        
        mesaj_text = update.message.text.lower()
        
        # Tetikleyicileri kontrol et
        for tetikleyici, yanit in self.grup_otomatik_yanitlar[grup_id].items():
            if tetikleyici in mesaj_text:
                await update.message.reply_text(yanit)
                return True
        
        return False

    def baslatici_olustur(self):
        """Bot uygulamasını oluştur"""
        self.application = Application.builder().token(self.token).build()
        
        # Komut handler'ları ekle
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("test", self.test_command))  # Test komutu
        self.application.add_handler(CommandHandler("bot", self.bot_command))
        self.application.add_handler(CommandHandler("grup", self.grup_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("profil", self.profil_command))
        self.application.add_handler(CommandHandler("istatistik", self.istatistik_command))
        self.application.add_handler(CommandHandler("espri", self.espri_command))
        self.application.add_handler(CommandHandler("matematik", self.matematik_command))
        self.application.add_handler(CommandHandler("oyun_sayi", self.sayi_tahmin_command))
        self.application.add_handler(CommandHandler("bilgi", self.bilgi_command))
        self.application.add_handler(CommandHandler("hakkimda", self.hakkimda_command))
        self.application.add_handler(CommandHandler("copilot", self.copilot_command))
        self.application.add_handler(CommandHandler("gercek", self.gercek_command))
        self.application.add_handler(CommandHandler("gunun_sozu", self.gunun_sozu_command))
        
        # Müzik komutları
        self.application.add_handler(CommandHandler("muzik_oneri", self.muzik_oneri_command))
        self.application.add_handler(CommandHandler("muzik_bilgi", self.muzik_bilgi_command))
        self.application.add_handler(CommandHandler("muzik_oyun", self.muzik_oyun_command))
        self.application.add_handler(CommandHandler("playlist", self.playlist_command))
        self.application.add_handler(CommandHandler("muzik_trivia", self.muzik_trivia_command))
        self.application.add_handler(CommandHandler("muzik_dinle", self.muzik_dinle_command))  # Yeni müzik dinle komutu
        
        # Grup yönetim komutları
        self.application.add_handler(CommandHandler("grup_listesi", self.grup_listesi_command))
        self.application.add_handler(CommandHandler("grup_mesaj", self.grup_mesaj_command))
        self.application.add_handler(CommandHandler("grup_broadcast", self.grup_broadcast_command))
        self.application.add_handler(CommandHandler("grup_istatistik", self.grup_istatistik_command))
        self.application.add_handler(CommandHandler("grup_yonetim", self.grup_yonetim_menu))
        self.application.add_handler(CommandHandler("grup_aktiflik", self.grup_aktiflik_siralamasi_command))
        self.application.add_handler(CommandHandler("grup_rapor", self.grup_detayli_rapor_command))
        self.application.add_handler(CommandHandler("aktif_uyeler", self.aktif_uyeler_raporu_command))  # Yeni aktif üyeler raporu
        self.application.add_handler(CommandHandler("aktiflik_ayar", self.aktiflik_ayarlari_command))
        
        # Grup çağırma ve otomatik yanıt komutları
        self.application.add_handler(CommandHandler("cagirma_ayar", self.grup_cagirma_ayarlari_command))
        self.application.add_handler(CommandHandler("grup_komutlar", self.grup_hizli_komutlar_command))
        self.application.add_handler(CommandHandler("grup_yanitlar", self.grup_otomatik_yanitlar_command))
        self.application.add_handler(CommandHandler("test_gunaydin", self.test_gunaydin_command))  # Test günaydın komutu
        
        # Callback handler
        self.application.add_handler(CallbackQueryHandler(self.callback_handler))
        
        # Chat member handler (grup üyelik takibi)
        self.application.add_handler(ChatMemberHandler(self.grup_uyelik_takip, ChatMemberHandler.MY_CHAT_MEMBER))
        
        # Önce oyun kontrolleri için mesaj handler (hem grup hem özel mesajlar)
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.mesaj_handler))
        
        # Sesli mesaj ve audio handler'ları
        self.application.add_handler(MessageHandler(filters.VOICE, self.voice_handler))
        self.application.add_handler(MessageHandler(filters.AUDIO, self.audio_handler))
        self.application.add_handler(MessageHandler(filters.VIDEO_NOTE, self.video_note_handler))
        
        # Sonra grup aktivite takibi (sadece grup mesajları)
        self.application.add_handler(MessageHandler(
            filters.TEXT & ~filters.COMMAND & filters.ChatType.GROUPS, 
            self.grup_mesaj_takip
        ))

    async def baslat(self):
        """Botu başlat - Gelişmiş hata yönetimi ile"""
        print("🤖 Telegram ZEKA-BOT başlatılıyor...")
        print("🚀 GitHub Copilot Edition aktif!")
        print("📱 Telegram bağlantısı kuruluyor...")
        
        # Conflict'i önlemek için kısa bir bekleme
        print("⏳ Telegram API conflict'i önlemek için 3 saniye bekleniyor...")
        await asyncio.sleep(3)
        
        self.baslatici_olustur()
        
        # Otomatik aktiflik paylaşımını başlat
        if self.otomatik_aktiflik_aktif:
            self.start_scheduler()
        
        print("✅ Bot başarıyla başlatıldı!")
        print("💬 Telegram'da botunuzla konuşmaya başlayabilirsiniz!")
        print("🔄 Bot çalışıyor... (Ctrl+C ile durdurun)")
        
        # Telegram API konfliktini çözmek için daha gelişmiş başlatma
        max_retries = 3
        retry_count = 0
        
        while retry_count < max_retries:
            try:
                async with self.application:
                    await self.application.start()
                    
                    # Webhook'u temizle ve polling'i başlat
                    print("🔄 Webhook temizleniyor...")
                    try:
                        await self.application.bot.delete_webhook(drop_pending_updates=True)
                        print("✅ Webhook temizlendi!")
                        # Ekstra temizlik için bir kez daha
                        await self.application.bot.delete_webhook()
                        print("✅ Webhook çifte temizlendi!")
                    except Exception as e:
                        print(f"⚠️ Webhook temizleme hatası (devam ediliyor): {e}")
                    
                    await self.application.updater.start_polling(
                        drop_pending_updates=True,
                        timeout=30,
                        read_timeout=30,
                        write_timeout=30,
                        connect_timeout=30
                    )
                    
                    print("🎉 Bot başarıyla çalışmaya başladı!")
                    
                    # Sonsuza kadar çalış
                    try:
                        await asyncio.Event().wait()  # Sonsuz bekle
                    except KeyboardInterrupt:
                        print("\n👋 Bot kapatılıyor...")
                    finally:
                        await self.application.updater.stop()
                        await self.application.stop()
                        
                # Başarılı olduysa döngüden çık
                break
                        
            except Exception as e:
                retry_count += 1
                if "Conflict" in str(e) and retry_count < max_retries:
                    print(f"⚠️ Telegram oturum konflikti! {retry_count}/{max_retries} deneme...")
                    print("⏳ 10 saniye bekleniyor...")
                    await asyncio.sleep(10)
                    continue
                else:
                    print(f"❌ Bot başlatılamadı: {e}")
                    if retry_count >= max_retries:
                        print("💡 Çözüm önerileri:")
                        print("1. BotFather'dan yeni token alın")
                        print("2. 5 dakika bekleyip tekrar deneyin")
                        print("3. Bilgisayarı yeniden başlatın")
                    raise

    async def voice_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Sesli mesaj handler'ı - Müzik çalar"""
        user_id = update.effective_user.id
        user_name = update.effective_user.first_name or "Kullanıcı"
        
        try:
            # Sesli mesaj alındığında müzik önerisi gönder
            await update.message.reply_text(
                f"🎵 **SESLİ MESAJ ALINDI!** 🎵\n\n"
                f"Merhaba {user_name}! 🎤\n\n"
                f"📢 Sesli mesajın için teşekkürler!\n"
                f"🎶 Sana özel bir müzik önerisi:\n\n"
                f"🎵 **Bu Akşam - Buray**\n"
                f"🔗 https://youtu.be/qDXjhGiaW04\n\n"
                f"🎧 Müzik dinlemek için /muzik_dinle komutunu kullanabilirsin!",
                parse_mode='Markdown'
            )
            
            # Rastgele müzik önerisi de gönder
            await self.sesli_mesaj_muzik_onerisi(update, context)
            
        except Exception as e:
            print(f"Sesli mesaj handler hatası: {e}")

    async def audio_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Audio dosyası handler'ı - Müzik analizi yapar"""
        user_id = update.effective_user.id
        user_name = update.effective_user.first_name or "Kullanıcı"
        
        try:
            # Audio dosyası bilgilerini al
            audio = update.message.audio
            title = audio.title or "Bilinmeyen Şarkı"
            performer = audio.performer or "Bilinmeyen Sanatçı"
            duration = audio.duration if audio.duration else 0
            
            # Müzik analizi yap
            analiz_mesaji = f"🎵 **MÜZİK ANALİZİ** 🎵\n\n"
            analiz_mesaji += f"🎤 **Sanatçı:** {performer}\n"
            analiz_mesaji += f"🎶 **Şarkı:** {title}\n"
            analiz_mesaji += f"⏱️ **Süre:** {duration//60}:{duration%60:02d}\n\n"
            
            # Süreye göre yorum yap
            if duration > 300:  # 5 dakikadan uzun
                yorum = "🎭 Uzun ve epik bir parça!"
            elif duration > 180:  # 3-5 dakika
                yorum = "🎯 Mükemmel şarkı uzunluğu!"
            elif duration > 60:   # 1-3 dakika
                yorum = "⚡ Kısa ve enerjik!"
            else:
                yorum = "🔥 Hızlı bir parça!"
            
            analiz_mesaji += f"💭 **Yorum:** {yorum}\n\n"
            analiz_mesaji += f"🎵 Güzel müzik zevki {user_name}!\n"
            analiz_mesaji += f"🎧 Daha fazla müzik için /muzik_dinle"
            
            await update.message.reply_text(analiz_mesaji, parse_mode='Markdown')
            
            # Benzer müzik öner
            await self.benzer_muzik_onerisi(update, context, performer)
            
        except Exception as e:
            print(f"Audio handler hatası: {e}")

    async def video_note_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Video not (yuvarlak video) handler'ı"""
        user_name = update.effective_user.first_name or "Kullanıcı"
        
        try:
            await update.message.reply_text(
                f"📹 **VIDEO NOT ALINDI!** 📹\n\n"
                f"Merhaba {user_name}! 🎬\n\n"
                f"🎥 Video notun için teşekkürler!\n"
                f"🎵 Sana video müziği önerisi:\n\n"
                f"🎬 **Müzikal Filmlerden En İyiler**\n"
                f"🔗 https://youtu.be/D_OtkGQ4hQs\n\n"
                f"🎭 Daha fazla müzik için /muzik_dinle",
                parse_mode='Markdown'
            )
        except Exception as e:
            print(f"Video note handler hatası: {e}")

    async def sesli_mesaj_muzik_onerisi(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Sesli mesaj için özel müzik önerisi"""
        import random
        
        # Sesli mesaj için özel şarkı listesi
        sesli_sarkilar = [
            {
                "baslik": "Imagine Dragons - Believer",
                "link": "https://youtu.be/7wtfhZwyrcc",
                "aciklama": "Güçlü vokal için mükemmel!"
            },
            {
                "baslik": "Adele - Hello", 
                "link": "https://youtu.be/YQHsXMglC9A",
                "aciklama": "Duygusal ses tonları için ideal!"
            },
            {
                "baslik": "Ed Sheeran - Perfect",
                "link": "https://youtu.be/2Vv-BfVoq4g", 
                "aciklama": "Melodik sesler için harika!"
            },
            {
                "baslik": "Sıla - Yan Benimle",
                "link": "https://youtu.be/XbYXCkgH_N8",
                "aciklama": "Türkçe vokal için mükemmel!"
            }
        ]
        
        secilen_sarki = random.choice(sesli_sarkilar)
        
        await update.message.reply_text(
            f"🎤 **ÖZEL MÜZİK ÖNERİSİ** 🎤\n\n"
            f"🎵 **{secilen_sarki['baslik']}**\n"
            f"💬 {secilen_sarki['aciklama']}\n"
            f"🔗 {secilen_sarki['link']}\n\n"
            f"🎶 Sesli mesajların harika! Müzik kariyerin parlak! ✨",
            parse_mode='Markdown'
        )

    async def benzer_muzik_onerisi(self, update: Update, context: ContextTypes.DEFAULT_TYPE, sanatci: str):
        """Gönderilen müziğe benzer öneriler"""
        import random
        
        # Sanatçı bazlı öneriler
        sanatci_onerileri = {
            "ed sheeran": ["🎵 James Arthur - Say You Won't Let Go", "🎵 Lewis Capaldi - Someone You Loved"],
            "imagine dragons": ["🎵 OneRepublic - Counting Stars", "🎵 Maroon 5 - Sugar"],
            "tarkan": ["🎵 Mustafa Ceceli - İyiki Hayatımdasın", "🎵 Murat Boz - Janti"],
            "sezen aksu": ["🎵 Ajda Pekkan - Pet'r Oil", "🎵 Nilüfer - Show Yapma"]
        }
        
        # Genel öneriler
        genel_oneriler = [
            "🎵 The Weeknd - Blinding Lights",
            "🎵 Dua Lipa - Levitating", 
            "🎵 Billie Eilish - Bad Guy",
            "🎵 Post Malone - Circles"
        ]
        
        sanatci_lower = sanatci.lower()
        oneriler = sanatci_onerileri.get(sanatci_lower, genel_oneriler)
        secilen_oneri = random.choice(oneriler)
        
        await update.message.reply_text(
            f"🎯 **BENZERİNİ BEĞENEBİLİRSİN** 🎯\n\n"
            f"{secilen_oneri}\n\n"
            f"🎧 Daha fazla müzik için /muzik_dinle komutunu kullan!",
            parse_mode='Markdown'
        )

def main():
    """Ana fonksiyon"""
    print("=" * 60)
    print("  📱 TELEGRAM ZEKA-BOT BAŞLATILIYOR 🚀")
    print("=" * 60)
    print("🤖 GitHub Copilot Edition")
    print("📡 Telegram API bağlantısı kuruluyor...")
    print()
    
    # Environment variable'dan token oku
    TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
    
    # Eğer env'de yoksa dosyadan oku
    if not TOKEN:
        TOKEN = "7916441586:AAE_sjIIwF5rER8kg_00PJJlPZ1F-pqaTvw"  # BotFather'dan aldığınız token
    
    if TOKEN == "BURAYA_TELEGRAM_BOT_TOKENINIZI_GIRIN" or not TOKEN or TOKEN == "123456789:ABCdefGHIjklMNOpqrsTUVwxyz-Example":
        print("❌ HATA: Telegram Bot Token'ı ayarlanmamış!")
        print()
        print("📝 Çözüm adımları:")
        print("1. Telegram'da @BotFather'a gidin")
        print("2. /newbot komutuyla yeni bot oluşturun")
        print("3. Aldığınız token'ı aşağıdaki yere yapıştırın:")
        print("   telegram_zeka_bot.py dosyasında TOKEN = 'buraya_token'")
        print()
        print("🔗 Detaylı rehber: TELEGRAM_KURULUM.md")
        input("Devam etmek için Enter'a basın...")
        return
    
    # Loglama ayarla
    logging.basicConfig(
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        level=logging.INFO
    )
    
    # Bot oluştur ve başlat
    bot = TelegramZekaBot(TOKEN)
    
    try:
        print("🚀 Bot başlatılıyor...")
        asyncio.run(bot.baslat())
    except KeyboardInterrupt:
        print("\n👋 Bot kapatılıyor...")
        print("📊 Bot başarıyla durduruldu!")
    except Exception as e:
        print(f"❌ Hata: {e}")
        print("🔧 Sorun giderme için TELEGRAM_KURULUM.md dosyasını kontrol edin")
        input("Devam etmek için Enter'a basın...")


if __name__ == "__main__":
    main()

if __name__ == "__main__":
    main()
