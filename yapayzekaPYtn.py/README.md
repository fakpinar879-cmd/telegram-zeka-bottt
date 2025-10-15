# 🤖 Gelişmiş Yapay Zeka Bot - GitHub Copilot Edition

Bu proje, doğal dil işleme ve makine öğrenmesi özellikleriyle donatılmış gelişmiş bir Telegram botudur. Grup yönetimi, oyun sistemi ve günlük aktivite raporları ile donatılmıştır!

## 🚀 Hızlı Başlangıç

1. Repository'yi klonlayın:
```bash
git clone https://github.com/[KULLANICI-ADI]/telegram-zeka-bot.git
cd telegram-zeka-bot
```

2. Sanal ortam oluşturun:
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac
```

3. Gerekli paketleri yükleyin:
```bash
pip install -r requirements.txt
```

4. Konfigürasyon dosyasını oluşturun:
```bash
cp config.env.example config.env
```

5. `config.env` dosyasına Telegram bot token'ınızı ekleyin
6. Botu başlatın:
```bash
python telegram_zeka_bot.py
```

## 🌟 Özellikler

### 🧠 Zeka Özellikleri
- **Doğal Dil İşleme**: Kullanıcı mesajlarını anlayıp uygun yanıtlar üretir
- **Öğrenme Yeteneği**: Her konuşmadan öğrenir ve gelişir
- **Duygu Analizi**: Kullanıcının ruh halini algılar ve ona göre davranır
- **Konu Tanıma**: 7 farklı konuda uzmanlaşmış (hava, müzik, yemek, teknoloji, spor, bilim, sanat)

### 🎮 Oyun ve Eğlence
- **Sayı Tahmin Oyunu**: 1-100 arası sayı tahmin etme
- **Matematik Soruları**: Toplama, çıkarma, çarpma soruları
- **Bilgi Yarışması**: Genel kültür soruları
- **Espri Sistemi**: Programlama ve teknoloji esprileri
- **İlginç Gerçekler**: Rastgele bilimsel gerçekler

### 👤 Kullanıcı Profili ve Deneyim
- **Seviye Sistemi**: Başlangıç → Orta → İleri → Uzman
- **Deneyim Puanları**: Her aktiviteden puan kazanma
- **Başarı Sistemi**: Özel başarılar ve rozetler
- **Aktivite Takibi**: Kullanım istatistikleri
- **Kişiselleştirme**: Kullanıcı adı ve tercihler

### ⚙️ Gelişmiş Özellikler
- **Hatırlatma Sistemi**: Zamanlı hatırlatmalar
- **Tema Desteği**: 4 farklı görsel tema
- **Web Araması**: Google arama linkleri
- **Günün Sözü**: İlham verici alıntılar
- **Veri Kalıcılığı**: Tüm veriler güvenle saklanır

### 📱 Telegram Bot Özellikleri
- **Inline Klavyeler**: Kolay navigasyon
- **Gerçek Zamanlı Oyunlar**: Telegram üzerinden oyun
- **Kullanıcı Profil Sistemi**: Telegram üzerinde profil
- **Async Yapı**: Yüksek performans

### 🏢 Grup Yönetimi (YENİ!)
- **Grup Takip**: Otomatik grup üyelik takibi
- **Aktiflik Sıralaması**: Grup aktivite analizi
- **Detaylı Raporlar**: Grup performans raporları
- **Otomatik Paylaşım**: Her akşam 20:00'da aktiflik raporu
- **Grup Mesajlaşma**: Tüm gruplara mesaj gönderme
- **İstatistikler**: Kapsamlı grup istatistikleri

### 🎵 Müzik Sistemi (YENİ!)
- **Müzik Önerileri**: Türkçe sanatçı ve şarkı önerileri
- **Müzik Bilgisi**: Tür, sanatçı ve şarkı bilgileri
- **Müzik Oyunları**: İnteraktif müzik quizi
- **Playlist Oluşturma**: Temaya göre playlist'ler
- **Müzik Trivia**: Müzik bilgi yarışması

### �️ Grup Çağırma Sistemi (YENİ!)
- **Akıllı Çağırma**: `zeka`, `bot`, `zekabot` komutlarıyla çağırma
- **Mention Desteği**: `@zekabot` ile direkt çağırma
- **Otomatik Yanıtlar**: Özelleştirilebilir grup yanıtları
- **Hızlı Komutlar**: `/grup_komutlar` ile grup menüsü
- **Esnek Ayarlar**: Çağırma komutları ekleme/silme

#### 🔧 Grup Çağırma Özellikleri:
- **Doğal Çağırma**: Sadece "zeka" yazarak botu çağırabilirsiniz
- **Çoklu Tetikleyici**: 4 farklı çağırma yöntemi
- **Rastgele Yanıtlar**: 5 farklı hoşgeldin mesajı
- **Grup Odaklı**: Sadece grup sohbetlerinde aktif
- **Özelleştirilebilir**: Yeni çağırma komutları eklenebilir

## 🚀 Kullanım

### 💻 Konsol Versiyonu
1. `bot_baslat.bat` dosyasına çift tıklayın
2. Veya komut satırından: `python yapay_zeka_bot.py`

### 📱 Telegram Versiyonu
1. `TELEGRAM_KURULUM.md` dosyasını okuyun
2. BotFather'dan token alın
3. `telegram_bot_baslat.bat` çalıştırın

## 📁 Dosya Yapısı

```
yapayzekaPYtn.py/
├── yapay_zeka_bot.py         # Ana konsol bot kodu
├── telegram_zeka_bot.py      # Telegram bot versiyonu
├── bot_baslat.bat           # Konsol bot başlatıcı
├── telegram_bot_baslat.bat  # Telegram bot başlatıcı
├── TELEGRAM_KURULUM.md      # Telegram kurulum rehberi
├── requirements.txt         # Python gereksinimleri
├── config.env.example       # Yapılandırma örneği
├── README.md               # Bu dosya
└── bot_ogrenme_verisi.pkl  # Öğrenme verileri (otomatik oluşur)
```

## 🎯 Komutlar

### 📝 Konsol Bot Komutları
- `/yardım` - Tüm komutları gösterir
- `/istatistik` - Bot performans bilgileri
- `/profil` - Kullanıcı profili ve seviye bilgileri
- `/bot hakkında` - Bot detaylı bilgileri
- `/copilot` - GitHub Copilot bilgileri
- `/oyun sayı` - Sayı tahmin oyunu
- `/matematik` - Matematik sorusu
- `/espri` - Rastgele espri

### 📱 Telegram Bot Komutları

#### 🎮 Genel Komutlar
- `/start` - Botu başlatır ve ana menüyü gösterir
- `/help` - Yardım menüsü
- `/profil` - Kullanıcı profili ve istatistikler

#### 🏢 Grup Yönetimi Komutları
- `/grup_yonetim` - Grup yönetim merkezi
- `/grup_listesi` - Botun bulunduğu grupları listeler
- `/grup_aktiflik` - Grup aktiflik sıralaması
- `/grup_rapor <grup_id>` - Detaylı grup analiz raporu
- `/grup_mesaj <grup_id> <mesaj>` - Belirli gruba mesaj gönder
- `/grup_broadcast <mesaj>` - Tüm gruplara toplu mesaj
- `/aktiflik_ayar <komut>` - Otomatik paylaşım ayarları

#### �️ Grup Çağırma Komutları
- **Doğal Çağırma**: `zeka`, `bot`, `zekabot` - Grup içinde yazın
- **Mention**: `@zekabot` - Bot'u direkt etiketleyin
- `/cagirma_ayar ac/kapat` - Çağırma sistemini aç/kapat
- `/cagirma_ayar komut_ekle <komut>` - Yeni çağırma komutu ekle
- `/cagirma_ayar komut_sil <komut>` - Çağırma komutunu sil
- `/cagirma_ayar test` - Test çağırma yap

#### 🎯 Grup Hızlı Komutları
- `/grup_komutlar` - Grup komut merkezi (menü ile)
- `/grup_yanitlar liste` - Otomatik yanıtları listele
- `/grup_yanitlar ekle <tetik> | <yanıt>` - Otomatik yanıt ekle
- `/grup_yanitlar sil <tetikleyici>` - Otomatik yanıt sil

#### 🏆 Grup Aktivite Örnekleri
**Basit Çağırma:**
```
Kullanıcı: "zeka merhaba"
Bot: "👋 Merhaba! Ben ZEKA-BOT, size nasıl yardım edebilirim?"
```

**Otomatik Yanıt:**
```
Kullanıcı: "günaydın"
Bot: "🌅 Günaydın! Harika bir gün olsun!"
```

#### 🎵 Müzik Komutları
- `/muzik_oneri` - Müzik önerisi al
- `/muzik_bilgi` - Müzik bilgisi öğren
- `/muzik_oyun` - Müzik quizi oyna
- `/playlist` - Temaya göre playlist oluştur
- `/start` - Botu başlat
- `/help` - Yardım menüsü
- `/profil` - Profil bilgileri
- `/oyun_sayi` - Sayı tahmin oyunu
- `/matematik` - Matematik soruları
- `/bilgi` - Bilgi yarışması
- `/hakkimda` - Bot hakkında
- `/copilot` - GitHub Copilot bilgisi

## 🔧 Teknik Gereksinimler

### Konsol Bot:
- Python 3.6 veya üzeri
- Standard kütüphaneler

### Telegram Bot:
- Python 3.8 veya üzeri
- python-telegram-bot==20.7
- asyncio (Python 3.8+ ile gelir)

## 📦 Kurulum

### Konsol Bot:
```bash
# Dosyaları indirin
cd yapayzekaPYtn.py
python yapay_zeka_bot.py
```

### Telegram Bot:
```bash
# Gereksinimleri yükleyin
pip install -r requirements.txt

# Token'ınızı ayarlayın (TELEGRAM_KURULUM.md'ye bakın)
# Botu başlatın
python telegram_zeka_bot.py
```

## 🤝 GitHub Copilot Entegrasyonu

Bu bot, **GitHub Copilot ile AI-Human Collaboration** örneğidir:

- 🤖 **Copilot Katkıları**: Kod optimizasyonu, yeni özellikler, bug düzeltmeleri
- 👨‍💻 **İnsan Yaratıcılığı**: Konsept tasarımı, kullanıcı deneyimi, yaratıcı özellikler
- ⚡ **Sinerji**: Hızlı geliştirme + kaliteli kod + öğrenme

### Copilot ile Geliştirilen Özellikler:
- Async Telegram bot yapısı
- İnline klavye sistemleri
- Gelişmiş hata yönetimi
- Performans optimizasyonları
- Kod dokümantasyonu

## 🌟 Gelişmiş Özellikler

### 🎨 Kişiselleştirme
- Kullanıcı profillerini hatırlar
- Konuşma geçmişini takip eder
- Kişiye özel yanıtlar üretir

### 🧠 Öğrenme Sistemi
- Her konuşmadan öğrenir
- Benzer soruları tanır
- Kısmi eşleşme destekler

### 🏆 Başarı Sistemi
- **Sayı Tahmin Ustası**: İlk sayı tahmin oyununu kazanma
- **Matematik Dehası**: İlk matematik sorusunu doğru cevaplama
- **Bilgi Bankası**: İlk bilgi yarışması sorusunu doğru cevaplama

## 🔮 Gelecek Özellikler

- 🌐 Web arayüzü
- 🗣️ Ses tanıma ve sentez
- 🌍 Çoklu dil desteği
- 🔌 API entegrasyonu
- 🧠 Gelişmiş makine öğrenmesi
- 📊 Dashboard ve analitik

## 🆘 Sorun Giderme

### Konsol Bot Sorunları:
- Python sürümünüzü kontrol edin (3.6+)
- Dosya izinlerini kontrol edin
- Antivirus yazılımını kontrol edin

### Telegram Bot Sorunları:
- Token'ın doğru olduğundan emin olun
- İnternet bağlantınızı kontrol edin
- `pip install --upgrade python-telegram-bot`

## 📞 Destek

Sorun yaşarsanız:
1. `TELEGRAM_KURULUM.md` dosyasını okuyun
2. Console loglarını kontrol edin
3. GitHub Issues bölümünde sorun bildirin

## 📄 Lisans

Bu proje MIT lisansı altında geliştirilmiştir.

---

**🤖 ZEKA-BOT - GitHub Copilot Edition**  
*İnsan yaratıcılığı + AI gücü = Mükemmel bot! ✨*

### 🚀 Hızlı Başlangıç:
1. **Konsol**: `bot_baslat.bat` çift tık
2. **Telegram**: `TELEGRAM_KURULUM.md` oku → Token al → `telegram_bot_baslat.bat` çalıştır

**Mutlu kodlamalar! 🎉**

## 🌟 Özellikler

### 🧠 Zeka Özellikleri
- **Doğal Dil İşleme**: Kullanıcı mesajlarını anlayıp uygun yanıtlar üretir
- **Öğrenme Yeteneği**: Her konuşmadan öğrenir ve gelişir
- **Duygu Analizi**: Kullanıcının ruh halini algılar ve ona göre davranır
- **Konu Tanıma**: 7 farklı konuda uzmanlaşmış (hava, müzik, yemek, teknoloji, spor, bilim, sanat)

### 🎮 Oyun ve Eğlence
- **Sayı Tahmin Oyunu**: 1-100 arası sayı tahmin etme
- **Matematik Soruları**: Toplama, çıkarma, çarpma soruları
- **Bilgi Yarışması**: Genel kültür soruları
- **Espri Sistemi**: Programlama ve teknoloji esprileri
- **İlginç Gerçekler**: Rastgele bilimsel gerçekler

### 👤 Kullanıcı Profili ve Deneyim
- **Seviye Sistemi**: Başlangıç → Orta → İleri → Uzman
- **Deneyim Puanları**: Her aktiviteden puan kazanma
- **Başarı Sistemi**: Özel başarılar ve rozetler
- **Aktivite Takibi**: Kullanım istatistikleri
- **Kişiselleştirme**: Kullanıcı adı ve tercihler

### ⚙️ Gelişmiş Özellikler
- **Hatırlatma Sistemi**: Zamanlı hatırlatmalar
- **Tema Desteği**: 4 farklı görsel tema
- **Web Araması**: Google arama linkleri
- **Günün Sözü**: İlham verici alıntılar
- **Veri Kalıcılığı**: Tüm veriler güvenle saklanır

## 🚀 Kullanım

### Basit Başlatma
1. `bot_baslat.bat` dosyasına çift tıklayın
2. Veya komut satırından: `python yapay_zeka_bot.py`

### 📝 Komutlar
- `/yardım` - Tüm komutları gösterir
- `/istatistik` - Bot performans bilgileri
- `/profil` - Kullanıcı profili ve seviye bilgileri
- `/öğret [soru] | [cevap]` - Bota yeni şeyler öğretir

#### 🎮 Oyun Komutları
- `/oyun sayı` - Sayı tahmin oyunu başlatır
- `/matematik` - Matematik sorusu sorar
- `/bilgi` - Genel bilgi sorusu sorar

#### 🎨 Eğlence Komutları  
- `/espri` - Rastgele espri anlatır
- `/gerçek` - İlginç bilimsel gerçek paylaşır
- `/günün sözü` - İlham verici söz verir

#### ⚙️ Ayar Komutları
- `/tema [standart/renkli/minimal/eğlenceli]` - Görsel tema değiştirir
- `/hatırlatma [mesaj] | [dakika]` - Hatırlatma ayarlar
- `/ara [terim]` - Web araması yapar
- `çıkış` - Konuşmayı sonlandırır

### 💡 Kullanım Örnekleri

**🎮 Oyun Oynama:**
```
Kullanıcı: /oyun sayı
Bot: 🎮 Sayı tahmin oyununu başlattım! 1-100 arası bir sayı tuttum. Hadi tahmin et!
Kullanıcı: 50
Bot: 📈 Daha büyük bir sayı! (Deneme: 1)
Kullanıcı: 75
Bot: 🎉 Tebrikler! 2 denemede doğru buldun! +40 puan kazandın!
```

**🧮 Matematik Soruları:**
```
Kullanıcı: /matematik  
Bot: 🧮 Matematik sorusu: 7 × 8 = ?
Kullanıcı: 56
Bot: 🎉 Doğru! Cevap 56. +10 puan kazandın!
```

**👤 Profil Takibi:**
```
Kullanıcı: /profil
Bot: 👤 Kullanıcı Profili - Murat
     📊 Seviye: Orta
     ⭐ Deneyim Puanı: 245
     🏆 Başarılar: Sayı Tahmin Ustası, Matematik Dehası
```

**⏰ Hatırlatma Sistemi:**
```
Kullanıcı: /hatırlatma Toplantı var | 30
Bot: ⏰ 30 dakika sonra 'Toplantı var' için hatırlatma ayarladım!
[30 dakika sonra]
Bot: 🔔 HATIRLATMA: Toplantı var
```

## 🎯 Konu Alanları

Bot şu konularda özelleşmiş yanıtlar verebilir:
- 🌤️ **Hava Durumu**: Mevsimler, hava koşulları, iklim
- 🎵 **Müzik**: Şarkılar, sanatçılar, türler, enstrümanlar
- 🍽️ **Yemek**: Tarifler, lezzetler, mutfak, restoranlar
- 💻 **Teknoloji**: Bilgisayar, yazılım, yapay zeka, internet
- ⚽ **Spor**: Futbol, basketbol, koşu, egzersiz, antrenman
- 🔬 **Bilim**: Fizik, kimya, biyoloji, matematik, araştırma
- 🎨 **Sanat**: Resim, müze, yaratıcılık, tasarım, heykel

## 📊 Duygu Durumları

Bot şu duyguları algılayabilir:
- 😊 **Mutlu**: Pozitif kelimeler ve ifadeler
- 😢 **Üzgün**: Negatif durumları ve üzüntü belirtileri
- 😠 **Sinirli**: Öfke ve rahatsızlık işaretleri
- 🤩 **Heyecanlı**: Coşku, enerji ve tutkuyu algılar
- 😴 **Yorgun**: Bitkinlik ve yorgunluk belirtileri
- 😲 **Şaşkın**: Hayret ve şaşkınlık ifadeleri
- 😌 **Gurur**: Başarı ve övünç duyguları

## 🏆 Başarı Sistemi

Kullanıcılar şu başarıları kazanabilir:
- 🎯 **Sayı Tahmin Ustası**: İlk sayı tahmin oyununu kazanma
- 🧮 **Matematik Dehası**: İlk matematik sorusunu doğru cevaplama
- 📚 **Bilgi Bankası**: İlk bilgi yarışması sorusunu doğru cevaplama
- 🎓 **Öğretmen**: Bota 10 farklı şey öğretme
- 💬 **Konuşkan**: 100 mesaj gönderme
- ⭐ **Deneyimli**: 500 deneyim puanına ulaşma

## 🔧 Teknik Gereksinimler

- Python 3.6 veya üzeri
- Standard kütüphaneler (pickle, json, re, random, datetime)
- Windows/Linux/Mac uyumlu

## 📁 Dosya Yapısı

```
yapayzekaPYtn.py/
├── yapay_zeka_bot.py      # Ana bot kodu
├── bot_baslat.bat         # Windows başlatma scripti
├── README.md              # Bu dosya
└── bot_ogrenme_verisi.pkl # Öğrenme verileri (otomatik oluşur)
```

## 🌟 Gelişmiş Özellikler

### Öğrenme Sistemi
- Her konuşmadan öğrenir
- Benzer soruları tanır
- Kısmi eşleşme destekler
- Veriler kalıcı olarak saklanır

### Kişilik Sistemi
- Sabırlı (%80)
- Esprili (%70)
- Yardımsever (%90)
- Meraklı (%80)

### Güvenlik
- Hata toleransı
- Güvenli dosya işlemleri
- Kontrollü çıkış
- Input doğrulama

## 🚀 Geliştirilmesi Planlanan Özellikler

- Web arayüzü
- Ses tanıma
- Çoklu dil desteği
- API entegrasyonu
- Gelişmiş makine öğrenmesi

---
**🤖 Bu bot sizin için özel olarak tasarlandı!**