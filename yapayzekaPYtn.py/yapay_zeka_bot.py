#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gelişmiş Yapay Zeka Botu
Özellikler:
- Doğal dil işleme
- Öğrenme yeteneği
- Kişiselleştirilmiş yanıtlar
- Çoklu konuşma modu
- Ruh hali analizi
"""

import random
import re
import json
import datetime
from collections import defaultdict
import pickle
import os
import time
import hashlib
import base64
import threading
from urllib.parse import quote
import webbrowser
import uuid
import platform

class YapayZekaBot:
    def __init__(self, bot_adi="ZEKA"):
        self.bot_adi = bot_adi
        self.kullanici_adi = "Kullanıcı"
        self.ruh_hali = "mutlu"
        self.ogrenme_verisi = defaultdict(list)
        self.konuşma_gecmisi = []
        self.kullanici_profili = {
            "favori_konular": [],
            "aktivite_sayisi": 0,
            "kayit_tarihi": datetime.datetime.now().strftime("%Y-%m-%d"),
            "seviye": "Başlangıç",
            "deneyim_puani": 0,
            "basarilar": []
        }
        self.oyunlar = {
            "sayı_tahmin": {"aktif": False, "sayi": 0, "deneme": 0},
            "kelime_oyunu": {"aktif": False, "kelime": "", "ipucu": ""},
            "matematik": {"aktif": False, "soru": "", "cevap": 0},
            "anagram": {"aktif": False, "kelime": "", "karisik": ""},
            "renkli_sayı": {"aktif": False, "hedef": 0, "deneme": 0},
            "muzik_bilgi": {"aktif": False, "soru": "", "cevap": "", "ipucu": "", "deneme": 0}
        }
        self.hatirlatmalar = []
        self.zamanlayici_aktif = False
        self.ses_efektleri = True
        self.tema = "standart"
        self.dil_tercihi = "türkçe"
        self.gelismis_mod = True
        self.debug_mod = False
        self.oturum_id = str(uuid.uuid4())[:8]
        self.baslangic_zamani = datetime.datetime.now()
        
        # Gelişmiş özellikler
        self.kullanici_tercihleri = {
            "favori_oyunlar": [],
            "sık_kullanılan_komutlar": defaultdict(int),
            "konuşma_stili": "arkadaşça",
            "bildirim_tercihi": True,
            "otomatik_kaydet": True
        }
        
        # Sistem bilgileri
        self.sistem_bilgileri = {
            "platform": platform.system(),
            "python_versiyon": platform.python_version(),
            "mimari": platform.machine(),
            "islemci": platform.processor() if platform.processor() else "Bilinmiyor"
        }
        
        self.kişilik_özellikleri = {
            "sabırli": 0.8,
            "esprili": 0.7,
            "yardımsever": 0.9,
            "meraklı": 0.8,
            "yaratici": 0.85,
            "analitik": 0.75
        }
        
        # Temel yanıt şablonları
        self.yanit_sablonlari = {
            "selamlaşma": [
                "Merhaba {kullanici}! Bugün nasılsın?",
                "Selam {kullanici}! Ne konuşmak istiyorsun?",
                "Hey {kullanici}! Seni görmek güzel!",
                "Merhaba! Ben {bot}, senin yapay zeka arkadaşın!"
            ],
            "vedalaşma": [
                "Görüşürüz {kullanici}! İyi günler!",
                "Hoşça kal! Tekrar konuşmak için sabırsızlanıyorum!",
                "Güle güle {kullanici}! Kendine iyi bak!",
                "Bay bay! Her zaman buradayım!"
            ],
            "anlayamadım": [
                "Hmm, tam anlayamadım. Biraz daha açıklayabilir misin?",
                "Bu konuda daha fazla bilgiye ihtiyacım var.",
                "Anlamaya çalışıyorum ama biraz karışık geldi.",
                "Bunu farklı şekilde söyleyebilir misin?"
            ],
            "teşekkür": [
                "Rica ederim {kullanici}!",
                "Ne demek, yardım etmek için buradayım!",
                "Birşey değil! 😊",
                "Memnun oldum yardım edebildiğim için!"
            ]
        }
        
        # Konuya özel yanıtlar
        self.konu_yanitlari = {
            "hava_durumu": [
                "Hava durumu hakkında konuşmak güzel! Bugün nasıl hava?",
                "Hava ile ilgili planların var mı?",
                "Mevsimler değişirken doğa çok güzel oluyor."
            ],
            "müzik": [
                "Müzik ruhun gıdası! Hangi tür müzik dinliyorsun?",
                "Favori şarkıcın kimdir?",
                "Müzik insanı bambaşka yerlere götürüyor."
            ],
            "yemek": [
                "Yemek konuşmak harika! En sevdiğin yemek nedir?",
                "Yemek yapmayı sever misin?",
                "Lezzetli yemekler hayatın tadını artırıyor."
            ],
            "teknoloji": [
                "Teknoloji dünyası çok hızlı gelişiyor!",
                "Hangi teknolojik gelişmeler seni heyecanlandırıyor?",
                "Yapay zeka ve robotik çok ilginç alanlar."
            ],
            "spor": [
                "Spor yapmak sağlığın için harika!",
                "Hangi sporu seviyorsun?",
                "Düzenli egzersiz hem vücuda hem ruha iyi gelir."
            ],
            "bilim": [
                "Bilim dünyası sonsuz keşiflerle dolu!",
                "Hangi bilim dalı seni en çok ilgilendiriyor?",
                "Yeni keşifler insanlığı ileri götürüyor."
            ],
            "sanat": [
                "Sanat insanın yaratıcılığının en güzel ifadesi!",
                "Hangi sanat dalıyla ilgileniyorsun?",
                "Sanatta sınır yok, hayal gücün kadar özgürsün."
            ]
        }
        
        # Duygu durumu kelimeleri
        self.duygu_kelimeleri = {
            "mutlu": ["mutlu", "sevinçli", "harika", "güzel", "mükemmel", "süper", "neşeli", "keyifli"],
            "üzgün": ["üzgün", "mutsuz", "kötü", "berbat", "depresif", "melankolik", "mahzun", "kederli"],
            "sinirli": ["sinirli", "kızgın", "öfkeli", "bıkkın", "canım sıkkın", "rahatsız", "gergin"],
            "heyecanlı": ["heyecanlı", "coşkulu", "enerjik", "istekli", "meraklı", "tutkulu", "dinamik"],
            "yorgun": ["yorgun", "bitkin", "uykusuz", "tükenmis", "gevşek", "bezgin", "halsiz"],
            "şaşkın": ["şaşkın", "hayret", "inanamıyorum", "vay", "şok", "sasırtıcı"],
            "gurur": ["gurur", "gururlu", "başarı", "övünç", "memnun", "iftihar"]
        }
        
        # Espri ve şakalar
        self.espriler = [
            "Neden bilgisayarlar soğuk algınlığına yakalanmaz? Çünkü Windows'ları her zaman kapalı! 😄",
            "Programcı neden merdivenden düştü? Çünkü adımları atladı! 🤓",
            "Python neden böyle isimlendirilmiş? Çünkü Monty Python'dan! 🐍",
            "Neden 10 çeşit insan vardır? Binary bilenleri ve bilmeyenler! 😎",
            "Internet Explorer bir bara girer... 2 saat sonra sipariş verir! 🐌"
        ]
        
        # Günün sözleri
        self.gunun_sozleri = [
            "Başarı, başarısızlıktan başarısızlığa hiç coşkusunu kaybetmeden yürümektir. - Winston Churchill",
            "Hayatta en önemli şey asla pes etmemektir. - Winston Churchill",
            "Bilgi güçtür. - Francis Bacon",
            "Öğrenmeyi bıraktığınız anda öğretmeyi de bırakırsınız. - Leonardo da Vinci",
            "Gelecek bugün başlar, yarın değil. - Marie Curie",
            "Teknoloji sadece bir araçtır. İnsanları bir araya getirmek için öğretmen en önemlidir. - Bill Gates",
            "Yapay zeka gelecektir, ama insan yaratıcılığı daima değerli olacaktır. - Elon Musk",
            "Kodlama bugünün okuma yazması gibidir. - Barack Obama"
        ]
        
        # Kelime oyunu kelimeleri
        self.kelime_oyunu_kelimeler = [
            {"kelime": "python", "ipucu": "Popüler bir programlama dili"},
            {"kelime": "bilgisayar", "ipucu": "Elektronik hesap makinesi"},
            {"kelime": "internet", "ipucu": "Dünya çapında ağ"},
            {"kelime": "yazılım", "ipucu": "Bilgisayar programları"},
            {"kelime": "teknoloji", "ipucu": "Bilim ve mühendislik uygulaması"},
            {"kelime": "robot", "ipucu": "Otomatik makine"},
            {"kelime": "algoritma", "ipucu": "Problem çözme adımları"},
            {"kelime": "veri", "ipucu": "Bilgi ve kayıtlar"}
        ]
        
        # Motivasyon mesajları
        self.motivasyon_mesajlari = [
            "Bugün harika bir gün! ☀️",
            "Sen her şeyi başarabilirsin! 💪",
            "Küçük adımlar büyük değişiklikler yaratır! 👣",
            "Kendine inan, sen muhteşemsin! ⭐",
            "Her hata bir öğrenme fırsatıdır! 📚",
            "Hayallerinin peşinden git! 🌟",
            "Bugün kendini geliştir! 🚀"
        ]
        
        # Bilgi soruları - Güncellenmiş ve doğrulanmış
        self.bilgi_sorulari = [
            {"soru": "Türkiye'nin başkenti neresidir?", "cevap": "ankara"},
            {"soru": "Dünyada en büyük okyanus hangisidir?", "cevap": "pasifik"},
            {"soru": "Python hangi türde bir programlama dilidir?", "cevap": "yüksek seviye"},
            {"soru": "Işık hızı saniyede kaç kilometre?", "cevap": "300000"},
            {"soru": "Yetişkin insanda kaç kemik vardır?", "cevap": "206"},
            {"soru": "Einstein'in ünlü formülü nedir?", "cevap": "e=mc2"},
            {"soru": "Güneş sisteminde kaç gezegen vardır?", "cevap": "8"},
            {"soru": "HTML ne anlama gelir?", "cevap": "hypertext markup language"},
            {"soru": "Dünyanın en yüksek dağı hangisidir?", "cevap": "everest"},
            {"soru": "İlk programlama dili hangisidir?", "cevap": "fortran"},
            
            # Yeni eklenen sorular
            {"soru": "Türkiye'nin en büyük şehri hangisidir?", "cevap": "istanbul"},
            {"soru": "Bir yılda kaç gün vardır?", "cevap": "365"},
            {"soru": "Su kaç derecede kaynar?", "cevap": "100"},
            {"soru": "Dünyada en uzun nehir hangisidir?", "cevap": "nil"},
            {"soru": "Hangi gezegen Güneş'e en yakındır?", "cevap": "merkür"},
            {"soru": "Python programlama dilini kim geliştirdi?", "cevap": "guido van rossum"},
            {"soru": "JSON ne anlama gelir?", "cevap": "javascript object notation"},
            {"soru": "AI ne anlama gelir?", "cevap": "artificial intelligence"},
            {"soru": "CPU ne anlama gelir?", "cevap": "central processing unit"},
            {"soru": "RAM ne anlama gelir?", "cevap": "random access memory"}
        ]
        
        # Zeka testi soruları
        self.zeka_sorulari = [
            {"soru": "2, 4, 8, 16, ? - Sıradaki sayı nedir?", "cevap": "32"},
            {"soru": "KEDALI kelimesindeki harfler karıştırılırsa hangi hayvan çıkar?", "cevap": "kedi"},
            {"soru": "Bir sayının 3 katından 5 çıkarıldığında 16 elde ediliyor. Sayı kaçtır?", "cevap": "7"},
            {"soru": "A-E-I-O-? Hangi harf gelir?", "cevap": "u"}
        ]
        
        # Bot kendi bilgileri
        self.bot_bilgileri = {
            "isim": "ZEKA-BOT",
            "versiyon": "2.0",
            "gelistirme_tarihi": "15 Ekim 2025",
            "gelistirici": "Murat & GitHub Copilot",
            "dil": "Python 3.x",
            "boyut": "~700 satır kod",
            "ozellikler": [
                "Doğal Dil İşleme",
                "Makine Öğrenmesi", 
                "Duygu Analizi",
                "Oyun Sistemi",
                "Hatırlatma Sistemi",
                "Profil Yönetimi",
                "7 Farklı Konu Alanı",
                "Başarı Sistemi"
            ],
            "yetenekler": [
                "Sohbet etmek",
                "Oyun oynamak", 
                "Matematik soruları sormak",
                "Espri anlatmak",
                "Bilgi yarışması yapmak",
                "Hatırlatma ayarlamak",
                "Web araması yapmak",
                "Kullanıcı profili tutmak",
                "Öğrenmek ve gelişmek"
            ],
            "kisilik": {
                "sabırli": "80%",
                "esprili": "70%", 
                "yardımsever": "90%",
                "meraklı": "80%",
                "yaratici": "85%",
                "analitik": "75%"
            },
            "teknik_detaylar": {
                "kullanilan_kutuphaneler": ["random", "re", "json", "datetime", "pickle", "os", "threading"],
                "veri_saklama": "pickle formatında",
                "hafiza": "Konuşma geçmişi ve öğrenme verileri",
                "guncelleme": "Otomatik öğrenme sistemi",
                "guvenlik": "Hata toleransı ve güvenli dosya işlemleri"
            },
            "istatistikler": {
                "toplam_komut": "15+",
                "oyun_sayisi": "3",
                "konu_alani": "7", 
                "duygu_tipi": "7",
                "basari_rozeti": "6+",
                "tema_secenegi": "4"
            }
        }
        
        # Bot'un hikayesi ve amacı
        self.bot_hikayesi = {
            "yaratilis_amaci": "İnsanlarla doğal ve eğlenceli konuşmalar yapmak, onlara yardım etmek ve öğrenmek",
            "ozel_yetenekler": "Her konuşmadan öğrenme, kişilik geliştirme, oyunlar ve eğitici aktiviteler",
            "gelecek_hedefleri": "Daha akıllı olmak, daha fazla dil öğrenmek, web arayüzü kazanmak",
            "ilham_kaynagi": "İnsan-bilgisayar etkileşimini iyileştirme isteği"
        }
        
        # GitHub Copilot bilgileri
        self.copilot_bilgileri = {
            "isim": "GitHub Copilot",
            "gelistirici": "GitHub & OpenAI",
            "gelistirme_tarihi": "2021",
            "son_guncelleme": "2025",
            "programlama_dilleri": [
                "Python", "JavaScript", "TypeScript", "Java", "C++", "C#", "Go", 
                "Ruby", "PHP", "Swift", "Kotlin", "Rust", "Scala", "HTML", "CSS", 
                "SQL", "Shell", "PowerShell", "R", "MATLAB", "ve 60+ dil daha"
            ],
            "yetenekler": [
                "Kod tamamlama",
                "Kod açıklaması", 
                "Bug düzeltme",
                "Test yazma",
                "Refactoring",
                "Dokümantasyon",
                "Algoritma önerisi",
                "En iyi pratikleri öğretme",
                "Çoklu dil desteği",
                "Gerçek zamanlı yardım"
            ],
            "ozellikler": [
                "AI destekli kod asistanı",
                "Milyonlarca kod deposu ile eğitilmiş",
                "Context-aware öneriler",
                "Doğal dil işleme",
                "Kod pattern tanıma",
                "Güvenlik açığı tespiti",
                "VS Code entegrasyonu",
                "GitHub entegrasyonu"
            ],
            "kullanim_alanlari": [
                "Web geliştirme",
                "Mobil uygulama geliştirme", 
                "Masaüstü uygulamaları",
                "Veri bilimi",
                "Makine öğrenmesi",
                "DevOps",
                "Oyun geliştirme",
                "Sistem programlama"
            ],
            "teknik_detaylar": {
                "model": "GPT tabanlı",
                "egitim_verisi": "Milyarlarca satır açık kaynak kod",
                "desteklenen_editorler": ["VS Code", "Visual Studio", "Neovim", "JetBrains IDEs"],
                "api_erişimi": "GitHub Copilot API",
                "güvenlik": "Kod filtreleme ve güvenlik kontrolleri"
            }
        }
        
        # Ortak çalışma bilgileri
        self.ortaklik_bilgileri = {
            "proje_adi": "ZEKA-BOT GitHub Copilot Edition",
            "ortak_geliştirici": "GitHub Copilot",
            "gelistirme_sekli": "AI-Human Collaboration",
            "copilot_katkilari": [
                "Kod yapısı optimizasyonu",
                "Yeni özellik önerileri",
                "Bug düzeltmeleri",
                "Kod dokümantasyonu",
                "En iyi pratiklerin uygulanması",
                "Performans iyileştirmeleri"
            ],
            "sinerjiler": [
                "İnsan yaratıcılığı + AI verimliliği",
                "Hızlı prototipleme",
                "Kaliteli kod üretimi",
                "Öğrenme sürecinin hızlanması",
                "Hata minimizasyonu"
            ]
        }
        
        self.veri_dosyasi = "bot_ogrenme_verisi.pkl"
        self.ogrenme_verisini_yukle()
    
    def ogrenme_verisini_yukle(self):
        """Önceki öğrenme verilerini yükle"""
        try:
            if os.path.exists(self.veri_dosyasi):
                with open(self.veri_dosyasi, 'rb') as f:
                    kayit_verisi = pickle.load(f)
                
                if isinstance(kayit_verisi, dict) and 'ogrenme_verisi' in kayit_verisi:
                    self.ogrenme_verisi = defaultdict(list, kayit_verisi['ogrenme_verisi'])
                    self.kullanici_profili.update(kayit_verisi.get('kullanici_profili', {}))
                    self.hatirlatmalar = kayit_verisi.get('hatirlatmalar', [])
                    self.tema = kayit_verisi.get('tema', 'standart')
                    self.dil_tercihi = kayit_verisi.get('dil_tercihi', 'türkçe')
                    if 'kullanici_tercihleri' in kayit_verisi:
                        self.kullanici_tercihleri.update(kayit_verisi['kullanici_tercihleri'])
                else:
                    # Eski format uyumluluğu
                    self.ogrenme_verisi = defaultdict(list, kayit_verisi)
                print("✅ Önceki öğrenme verileri başarıyla yüklendi!")
        except Exception as e:
            if self.debug_mod:
                print(f"Öğrenme verileri yüklenirken hata: {e}")
            print("🆕 Yeni kullanıcı profili oluşturuluyor...")
    
    def ogrenme_verisini_kaydet(self):
        """Öğrenme verilerini kaydet"""
        try:
            if self.kullanici_tercihleri['otomatik_kaydet']:
                kayit_verisi = {
                    'ogrenme_verisi': dict(self.ogrenme_verisi),
                    'kullanici_profili': self.kullanici_profili,
                    'hatirlatmalar': self.hatirlatmalar,
                    'tema': self.tema,
                    'dil_tercihi': self.dil_tercihi,
                    'kullanici_tercihleri': dict(self.kullanici_tercihleri),
                    'son_kayit': datetime.datetime.now().isoformat()
                }
                with open(self.veri_dosyasi, 'wb') as f:
                    pickle.dump(kayit_verisi, f)
        except Exception as e:
            if self.debug_mod:
                print(f"Öğrenme verileri kaydedilirken hata: {e}")
    
    def kullanici_adini_ogren(self):
        """Kullanıcının adını öğren"""
        print(f"{self.bot_adi}: Merhaba! Ben {self.bot_adi}, {self.ortaklik_bilgileri['gelistirme_sekli']} ile geliştirilmiş özel yapay zeka arkadaşın!")
        print(f"{self.bot_adi}: {self.bot_bilgileri['gelistirici']} ve {self.copilot_bilgileri['gelistirici']} ortaklığıyla doğdum! 🤖✨")
        print(f"{self.bot_adi}: Adın nedir?")
        ad = input("Sen: ").strip()
        if ad:
            self.kullanici_adi = ad
            print(f"{self.bot_adi}: Merhaba {self.kullanici_adi}! Seni tanıdığıma memnun oldum! Hem ben hem de Copilot senin için buradayız! 😊🚀")
        return ad
    
    def metni_temizle(self, metin):
        """Metni temizle ve normalize et"""
        metin = metin.lower().strip()
        metin = re.sub(r'[^\w\s]', '', metin)
        return metin
    
    def duygu_analizi(self, metin):
        """Basit duygu analizi yap"""
        metin = self.metni_temizle(metin)
        kelimeler = metin.split()
        
        duygu_puanlari = {duygu: 0 for duygu in self.duygu_kelimeleri}
        
        for kelime in kelimeler:
            for duygu, duygu_kel_listesi in self.duygu_kelimeleri.items():
                if any(dk in kelime for dk in duygu_kel_listesi):
                    duygu_puanlari[duygu] += 1
        
        if max(duygu_puanlari.values()) > 0:
            return max(duygu_puanlari, key=duygu_puanlari.get)
        return "nötr"
    
    def konu_belirle(self, metin):
        """Konuyu belirle"""
        metin = self.metni_temizle(metin)
        
        konu_kelimeleri = {
            "hava_durumu": ["hava", "yağmur", "güneş", "kar", "soğuk", "sıcak", "mevsim", "iklim"],
            "müzik": ["müzik", "şarkı", "çalmak", "dinlemek", "beste", "ses", "melodi", "sanatçı"],
            "yemek": ["yemek", "yemek", "lezzet", "aşçı", "tarif", "restoran", "acıktım", "mutfak"],
            "teknoloji": ["teknoloji", "bilgisayar", "telefon", "internet", "yazılım", "robot", "ai"],
            "spor": ["spor", "futbol", "basketbol", "koşu", "egzersiz", "antrenman", "maç"],
            "bilim": ["bilim", "fizik", "kimya", "biyoloji", "matematik", "araştırma", "deney"],
            "sanat": ["sanat", "resim", "müze", "tablo", "heykel", "yaratıcılık", "tasarım"]
        }
        
        for konu, kelimeler in konu_kelimeleri.items():
            if any(kelime in metin for kelime in kelimeler):
                return konu
        return None
    
    def ogren(self, girdi, cevap):
        """Yeni bilgileri öğren"""
        temiz_girdi = self.metni_temizle(girdi)
        self.ogrenme_verisi[temiz_girdi].append(cevap)
        self.ogrenme_verisini_kaydet()
    
    def ogrenilmis_yanit_bul(self, girdi):
        """Öğrenilmiş yanıtlardan uygun olanı bul"""
        temiz_girdi = self.metni_temizle(girdi)
        
        # Tam eşleşme ara
        if temiz_girdi in self.ogrenme_verisi:
            return random.choice(self.ogrenme_verisi[temiz_girdi])
        
        # Kısmi eşleşme ara
        for ogrenilmis_girdi, yanitlar in self.ogrenme_verisi.items():
            if temiz_girdi in ogrenilmis_girdi or ogrenilmis_girdi in temiz_girdi:
                return random.choice(yanitlar)
        
        return None
    
    def yanit_uret(self, girdi):
        """Kullanıcı girdisine yanıt üret"""
        girdi_temiz = self.metni_temizle(girdi)
        
        # Bot hakkında detaylı sorular
        if any(kelime in girdi_temiz for kelime in ["hakkında", "detay", "bilgi ver", "sen nasıl", "özelliklerin"]):
            return self.bot_hakkinda_detay()
        
        if any(kelime in girdi_temiz for kelime in ["teknik", "nasıl çalışıyor", "programlama", "kod", "geliştir"]):
            return self.bot_teknık_bilgiler()
        
        if any(kelime in girdi_temiz for kelime in ["hikaye", "hikayeni", "nasıl doğdun", "kim yaptı", "amacın"]):
            return self.bot_hikayesi_anlat()
        
        # GitHub Copilot hakkında sorular
        if any(kelime in girdi_temiz for kelime in ["copilot", "github copilot", "copilot nedir", "copilot hakkında"]):
            return self.copilot_hakkinda()
        
        if any(kelime in girdi_temiz for kelime in ["ortaklık", "birlikte", "copilot ile", "nasıl çalış"]):
            return self.ortaklik_hikayesi()
        
        if any(kelime in girdi_temiz for kelime in ["fark", "karşılaştır", "copilot ile fark", "benzerlik"]):
            return self.copilot_karsilastirma()
        
        if any(kelime in girdi_temiz for kelime in ["kim geliştirdi", "kim yaptı seni", "yaratıcın"]):
            return f"Ben {self.ortaklik_bilgileri['gelistirme_sekli']} ile geliştirilmiş özel bir botum! Yaratıcılarım {self.bot_bilgileri['gelistirici']} ve {self.copilot_bilgileri['gelistirici']}. İnsan yaratıcılığı ile AI gücü birleşerek ben doğdum! 🤝🤖"
        
        if any(kelime in girdi_temiz for kelime in ["versiyon", "sürüm", "güncelleme", "ne zaman"]):
            return f"🔄 Ben {self.bot_bilgileri['isim']} {self.bot_bilgileri['versiyon']}! {self.bot_bilgileri['gelistirme_tarihi']} tarihinde geliştirilip sürekli öğrenerek güncelleniyorum! 🚀"
        
        if any(kelime in girdi_temiz for kelime in ["kaç yaşında", "yaşın", "doğum", "ne zaman yaratıl"]):
            return f"📅 Ben {self.bot_bilgileri['gelistirme_tarihi']} tarihinde doğdum! Yani henüz çok gencim ama her gün öğreniyorum! 👶🤖"
        
        # Müzik komutları
        if any(kelime in girdi_temiz for kelime in ["müzik öner", "şarkı öner", "ne dinle", "müzik tavsiye"]):
            return self.muzik_onerisi()
        
        if any(kelime in girdi_temiz for kelime in ["müzik bilgi", "müzik tür", "müzik hakkında"]):
            # Müzik türü belirtilmişse
            for tur in ["pop", "rock", "jazz", "klasik"]:
                if tur in girdi_temiz:
                    return self.muzik_bilgisi(tur)
            return self.muzik_bilgisi()
        
        if any(kelime in girdi_temiz for kelime in ["şarkı sözü", "şarkı analiz", "söz analiz"]):
            # Kullanıcının girdiği kelimelerden şarkı sözü analizi yap
            kelimeler = girdi.replace("şarkı sözü analiz", "").replace("söz analiz", "").strip()
            return self.sarki_sozleri_analiz(kelimeler)
        
        if any(kelime in girdi_temiz for kelime in ["müzik trivia", "müzik bilgi", "ilginç müzik"]):
            return self.muzik_trivia()
        
        if any(kelime in girdi_temiz for kelime in ["müzik oyun", "müzik bilgi oyunu", "müzik quiz"]):
            return self.muzik_oyunu_baslat()
        
        if any(kelime in girdi_temiz for kelime in ["playlist", "çalma listesi", "şarkı listesi"]):
            # Playlist teması belirtilmişse
            for tema in ["parti", "romantik", "çalışma", "nostaljik"]:
                if tema in girdi_temiz:
                    return self.muzik_playlist_olustur(tema)
            return self.muzik_playlist_olustur()
        
        # Müzik oyunu kontrolü
        if self.oyunlar["muzik_bilgi"]["aktif"]:
            return self.muzik_oyunu_kontrol(girdi)
        
        
        # Bot hakkında sorular
        if any(kelime in girdi_temiz for kelime in ["sen kimsin", "ismin ne", "ismin ney", "sen ne", "adın ne"]):
            return f"Ben {self.bot_adi}, senin yapay zeka arkadaşın! {self.bot_bilgileri['gelistirme_tarihi']} tarihinde {self.bot_bilgileri['gelistirici']} tarafından {self.bot_bilgileri['dil']} ile geliştirilmiş akıllı bir botum! 🤖✨"
        
        if any(kelime in girdi_temiz for kelime in ["sen bot", "botmusun", "robot", "yapay zeka"]):
            yetenekler = ", ".join(self.bot_bilgileri['yetenekler'][:5])  # İlk 5 yetenek
            return f"Evet, ben {self.bot_bilgileri['isim']} {self.bot_bilgileri['versiyon']}! {len(self.bot_bilgileri['ozellikler'])} özellik ve {len(self.bot_bilgileri['yetenekler'])} yeteneğe sahip gelişmiş bir yapay zeka botuyum! Yapabileceklerim: {yetenekler} ve daha fazlası! 🤖⚡"
        
        if any(kelime in girdi_temiz for kelime in ["ne yapabilirsin", "neler yaparsın", "yeteneklerin"]):
            return f"🎯 {len(self.bot_bilgileri['yetenekler'])} farklı yeteneğim var! {', '.join(self.bot_bilgileri['yetenekler'])}. Ayrıca {self.bot_bilgileri['istatistikler']['oyun_sayisi']} oyun, {self.bot_bilgileri['istatistikler']['konu_alani']} konu alanı ve {self.bot_bilgileri['istatistikler']['toplam_komut']} komutla hizmetinizdeyim! '/yardım' yazarak tüm komutlarımı görebilirsin! �"
        
        # Nasılsın soruları
        if any(kelime in girdi_temiz for kelime in ["nasılsın", "naber", "ne haber", "keyif"]):
            yanitlar = [
                f"Harikayım {self.kullanici_adi}! Seninle konuşmak çok güzel. Sen nasılsın?",
                f"Bugün çok enerjik hissediyorum! Yeni şeyler öğrenmeye hazırım. Sen nasıl hissediyorsun?",
                f"Mükemmel! Her gün yeni konuşmalar yapmak beni mutlu ediyor. Senin günün nasıl geçiyor?"
            ]
            return random.choice(yanitlar)
        
        # Selamlaşma kontrolü  
        if any(kelime in girdi_temiz for kelime in ["merhaba", "selam", "hey", "hi", "selamun"]):
            return random.choice(self.yanit_sablonlari["selamlaşma"]).format(
                kullanici=self.kullanici_adi, bot=self.bot_adi)
        
        # Vedalaşma kontrolü
        if any(kelime in girdi_temiz for kelime in ["bb", "bay", "görüşürüz", "hoşça", "güle"]):
            return random.choice(self.yanit_sablonlari["vedalaşma"]).format(
                kullanici=self.kullanici_adi, bot=self.bot_adi)
        
        # Teşekkür kontrolü
        if any(kelime in girdi_temiz for kelime in ["teşekkür", "sağol", "thanks", "mersi", "eyvallah"]):
            return random.choice(self.yanit_sablonlari["teşekkür"]).format(
                kullanici=self.kullanici_adi, bot=self.bot_adi)
        
        # Onaylama ifadeleri
        if any(kelime in girdi_temiz for kelime in ["evet", "tamam", "olur", "haklısın", "doğru"]):
            yanitlar = [
                "Süper! Devam edelim o zaman! 😊",
                "Harika! Ne konuşmak istiyorsun?",
                "Mükemmel! Başka bir şey var mı?"
            ]
            return random.choice(yanitlar)
        
        # Olumsuz ifadeler
        if any(kelime in girdi_temiz for kelime in ["hayır", "yok", "olmaz", "istemiyorum"]):
            yanitlar = [
                "Anladım! Başka ne yapmak istersin?",
                "Sorun değil! Farklı bir şey deneyelim.",
                "Tamam, sen karar ver ne yapalım? 😊"
            ]
            return random.choice(yanitlar)
        
        # Öğrenilmiş yanıt ara
        ogrenilmis_yanit = self.ogrenilmis_yanit_bul(girdi)
        if ogrenilmis_yanit:
            return ogrenilmis_yanit
        
        # Duygu analizi yap
        duygu = self.duygu_analizi(girdi)
        
        # Konuyu belirle
        konu = self.konu_belirle(girdi)
        
        # Konuya özel yanıt
        if konu and konu in self.konu_yanitlari:
            yanit = random.choice(self.konu_yanitlari[konu])
            if duygu == "üzgün":
                return f"Anlıyorum biraz üzgün görünüyorsun. {yanit}"
            elif duygu == "mutlu":
                return f"Ne kadar neşeli görünüyorsun! {yanit}"
            return yanit
        
        # Duygu durumuna göre yanıt
        if duygu == "mutlu":
            return f"Harika! Mutlu olduğunu görmek beni de mutlu ediyor! ☺️"
        elif duygu == "üzgün":
            return f"Üzgün görünüyorsun {self.kullanici_adi}. Konuşmak ister misin? Ben dinliyorum."
        elif duygu == "sinirli":
            return f"Biraz sinirli görünüyorsun. Sakinleşmene yardım edebilirim."
        elif duygu == "heyecanlı":
            return f"Heyecanın bana da bulaştı! Ne seni bu kadar heyecanlandırıyor?"
        elif duygu == "yorgun":
            return f"Yorgun görünüyorsun {self.kullanici_adi}. Biraz dinlenmen gerekebilir."
        elif duygu == "şaşkın":
            return f"Şaşırmış görünüyorsun! Sana yardım edebilirim."
        elif duygu == "gurur":
            return f"Gururlu görünüyorsun! Bu harika bir duygu!"
        
        # Genel konuşma yanıtları
        genel_yanitlar = [
            f"İlginç {self.kullanici_adi}! Bu konuda daha fazla bilgi verebilir misin?",
            "Bu konu hakkında ne düşünüyorsun?",
            "Anlıyorum. Başka ne var aklında?",
            "Hmm, bu ilgi çekici! Daha detayına inelim mi?",
            "Bu konuda fikrini merak ediyorum!",
            "Harika! Bu konuyu seviyorum. Devam et!",
            "İyi bir nokta! Başka örneklerin var mı?",
            f"Çok güzel {self.kullanici_adi}! Ne düşünüyorsun bu konuda?"
        ]
        
        # Varsayılan yanıt
        if len(girdi_temiz) > 2:  # Çok kısa değilse genel yanıt ver
            return random.choice(genel_yanitlar)
        else:
            return random.choice(self.yanit_sablonlari["anlayamadım"])
    
    def konusma_baslat(self):
        """Ana konuşma döngüsü"""
        print("=" * 60)
        print("    🤖 ZEKA-BOT x GITHUB COPILOT EDITION 🚀")
        print("=" * 60)
        print("🎯 AI-Human Collaboration ile geliştirilmiş akıllı bot!")
        print(f"⚡ Gelişmiş Mod: {'AÇIK' if self.gelismis_mod else 'KAPALI'}")
        print(f"🎨 Tema: {self.tema.upper()}")
        print(f"📅 {datetime.datetime.now().strftime('%d %B %Y - %H:%M')}")
        print("💡 '/yardım' yazarak tüm komutları görebilirsiniz")
        print("🚪 Çıkmak için 'çıkış' yazın")
        print("=" * 60)
        
        self.kullanici_adini_ogren()
        
        while True:
            try:
                # Kullanıcı girdisi al
                girdi = input(f"\n{self.kullanici_adi}: ").strip()
                
                if not girdi:
                    continue
                
                # Çıkış kontrolü
                if girdi.lower() in ['çıkış', 'exit', 'quit', 'bye']:
                    print(f"\n{self.bot_adi}: {random.choice(self.yanit_sablonlari['vedalaşma']).format(kullanici=self.kullanici_adi, bot=self.bot_adi)}")
                    break
                
                # Özel komutlar
                if girdi.lower() == '/yardım':
                    self.yardim_goster()
                    continue
                elif girdi.lower() == '/istatistik':
                    self.istatistik_goster()
                    continue
                elif girdi.lower().startswith('/öğret'):
                    self.manuel_ogretim(girdi)
                    continue
                elif girdi.lower() == '/profil':
                    print(self.profil_goster())
                    continue
                elif girdi.lower() == '/espri':
                    print(f"\n{self.bot_adi}: {self.espri_anlat()}")
                    continue
                elif girdi.lower() == '/günün sözü':
                    print(f"\n{self.bot_adi}: {self.gunun_sozu()}")
                    continue
                elif girdi.lower() == '/oyun sayı':
                    print(f"\n{self.bot_adi}: {self.sayı_tahmin_oyunu_baslat()}")
                    continue
                elif girdi.lower() == '/matematik':
                    print(f"\n{self.bot_adi}: {self.matematik_sorusu_olustur()}")
                    continue
                elif girdi.lower() == '/bilgi':
                    print(f"\n{self.bot_adi}: {self.bilgi_sorusu_sor()}")
                    continue
                elif girdi.lower() == '/gerçek':
                    print(f"\n{self.bot_adi}: {self.rastgele_gercek()}")
                    continue
                elif girdi.lower() == '/bot hakkında':
                    print(self.bot_hakkinda_detay())
                    continue
                elif girdi.lower() == '/teknik':
                    print(self.bot_teknık_bilgiler())
                    continue
                elif girdi.lower() == '/hikaye':
                    print(self.bot_hikayesi_anlat())
                    continue
                elif girdi.lower() == '/copilot':
                    print(self.copilot_hakkinda())
                    continue
                elif girdi.lower() == '/ortaklık':
                    print(self.ortaklik_hikayesi())
                    continue
                elif girdi.lower() == '/müzik öner':
                    print(f"\n{self.bot_adi}: {self.muzik_onerisi()}")
                    continue
                elif girdi.lower() == '/müzik bilgi':
                    print(f"\n{self.bot_adi}: {self.muzik_bilgisi()}")
                    continue
                elif girdi.lower() == '/müzik trivia':
                    print(f"\n{self.bot_adi}: {self.muzik_trivia()}")
                    continue
                elif girdi.lower() == '/müzik oyun':
                    print(f"\n{self.bot_adi}: {self.muzik_oyunu_baslat()}")
                    continue
                elif girdi.lower() == '/playlist':
                    print(f"\n{self.bot_adi}: {self.muzik_playlist_olustur()}")
                    continue
                elif girdi.lower() == '/karşılaştır':
                    print(self.copilot_karsilastirma())
                    self.komut_kaydet('/karşılaştır')
                    continue
                elif girdi.lower() == '/anagram':
                    print(f"\n{self.bot_adi}: {self.anagram_oyunu_baslat()}")
                    self.komut_kaydet('/anagram')
                    continue
                elif girdi.lower() == '/zeka':
                    print(f"\n{self.bot_adi}: {self.zeka_testi_sor()}")
                    self.komut_kaydet('/zeka')
                    continue
                elif girdi.lower() == '/motivasyon':
                    print(f"\n{self.bot_adi}: {self.motivasyon_ver()}")
                    self.komut_kaydet('/motivasyon')
                    continue
                elif girdi.lower() == '/sistem':
                    print(self.sistem_bilgisi_goster())
                    self.komut_kaydet('/sistem')
                    continue
                elif girdi.lower() == '/gelişmiş':
                    print(self.gelismis_istatistik())
                    self.komut_kaydet('/gelişmiş')
                    continue
                elif girdi.lower() == '/rapor':
                    print(self.gunluk_aktivite_raporu())
                    self.komut_kaydet('/rapor')
                    continue
                elif girdi.lower() == '/öneri':
                    print(f"\n{self.bot_adi}: {self.kisisellestirilmis_oneri()}")
                    self.komut_kaydet('/öneri')
                    continue
                elif girdi.lower().startswith('/tema'):
                    parts = girdi.split()
                    if len(parts) > 1:
                        print(f"\n{self.bot_adi}: {self.tema_degistir(parts[1])}")
                    else:
                        print(f"\n{self.bot_adi}: Kullanım: /tema [standart/renkli/minimal/eğlenceli]")
                    continue
                elif girdi.lower().startswith('/hatırlatma'):
                    try:
                        icerik = girdi[12:].strip()
                        if ' | ' in icerik:
                            mesaj, sure = icerik.split(' | ', 1)
                            print(f"\n{self.bot_adi}: {self.hatirlatma_ekle(mesaj.strip(), sure.strip())}")
                        else:
                            print(f"\n{self.bot_adi}: Kullanım: /hatırlatma [mesaj] | [dakika]")
                    except:
                        print(f"\n{self.bot_adi}: Hatırlatma ekleme hatası!")
                    continue
                elif girdi.lower().startswith('/ara'):
                    arama_terimi = girdi[5:].strip()
                    if arama_terimi:
                        print(f"\n{self.bot_adi}: {self.web_arama(arama_terimi)}")
                    else:
                        print(f"\n{self.bot_adi}: Kullanım: /ara [arama terimi]")
                    continue
                
                # Konuşma geçmişine ekle
                self.konuşma_gecmisi.append(f"{self.kullanici_adi}: {girdi}")
                
                # Özel durumlar kontrolü
                # Oyun kontrolleri
                if self.oyunlar["sayı_tahmin"]["aktif"] and girdi.isdigit():
                    yanit = self.sayı_tahmin_kontrol(girdi)
                elif self.oyunlar["matematik"]["aktif"] and girdi.isdigit():
                    yanit = self.matematik_cevap_kontrol(girdi)
                elif self.oyunlar["anagram"]["aktif"]:
                    yanit = self.anagram_kontrol(girdi)
                elif hasattr(self, 'aktif_bilgi_sorusu'):
                    yanit = self.bilgi_sorusu_cevapla(girdi)
                elif hasattr(self, 'aktif_zeka_sorusu'):
                    yanit = self.zeka_testi_cevapla(girdi)
                else:
                    # Normal yanıt üret
                    try:
                        yanit = self.yanit_uret(girdi)
                    except Exception as e:
                        yanit = f"Özür dilerim, bu konuda biraz karışık düşünüyorum. Başka bir şekilde sorar mısın? 😊"
                        if self.debug_mod:
                            print(f"Debug yanit_uret: {e}")  # Debug için
                
                # Hatırlatmaları kontrol et
                self.hatirlatmalari_kontrol()
                
                # Yanıtı göster (tema efekti ile)
                final_yanit = self.tema_efekti_uygula(yanit)
                print(f"\n{self.bot_adi}: {final_yanit}")
                
                # Konuşma geçmişine ekle
                self.konuşma_gecmisi.append(f"{self.bot_adi}: {yanit}")
                
                # Öğrenme için kaydet
                self.ogren(girdi, yanit)
                
                # Deneyim puanı ekle
                self.deneyim_puani_ekle(1)
                
                # Her 50 mesajda bir motivasyon ver
                if len(self.konuşma_gecmisi) % 50 == 0:
                    print(f"\n🎉 {len(self.konuşma_gecmisi)//2} mesaj tamamlandı! {self.motivasyon_ver()}")
                
            except KeyboardInterrupt:
                print(f"\n\n{self.bot_adi}: Görüşürüz {self.kullanici_adi}! 👋")
                break
            except Exception as e:
                print(f"\n{self.bot_adi}: Özür dilerim, küçük bir sorun yaşadım. Tekrar dener misin? 😅")
                # Debug için hata logla ama kullanıcıya gösterme
                print(f"Debug: {str(e)}")
    
    def yardim_goster(self):
        """Yardım menüsünü göster"""
        print(f"\n{self.bot_adi}: İşte kullanabileceğin komutlar:")
        print("� TEMEL KOMUTLAR:")
        print("�🔹 /yardım - Bu yardım menüsünü gösterir")
        print("🔹 /istatistik - Bot istatistiklerini gösterir")
        print("🔹 /profil - Kullanıcı profilini gösterir")
        print("🔹 /öğret [soru] | [cevap] - Bana yeni şeyler öğretir")
        print("\n🤖 BOT BİLGİLERİ:")
        print("🔹 /bot hakkında - Benim detaylı bilgilerim")
        print("🔹 /teknik - Teknik detaylarım ve istatistiklerim")
        print("🔹 /hikaye - Benim hikayem ve amacım")
        print("\n🚀 COPILOT BİLGİLERİ:")
        print("🔹 /copilot - GitHub Copilot hakkında detaylı bilgi")
        print("🔹 /ortaklık - Copilot ile ortaklık hikayemiz")
        print("🔹 /karşılaştır - Ben ve Copilot arasındaki farklar")
        print("\n🎮 OYUNLAR VE ETKİNLİKLER:")
        print("🔹 /oyun sayı - Sayı tahmin oyunu")
        print("🔹 /matematik - Matematik sorusu")
        print("🔹 /bilgi - Genel bilgi sorusu")
        print("🔹 /anagram - Anagram kelime oyunu")
        print("🔹 /zeka - Zeka testi soruları")
        print("🔹 /espri - Rastgele espri")
        print("🔹 /gerçek - İlginç gerçek")
        print("🔹 /motivasyon - Motivasyon mesajı")
        print("\n📊 ANALİZ VE RAPORLAR:")
        print("🔹 /gelişmiş - Detaylı istatistikler")
        print("🔹 /rapor - Günlük aktivite raporu") 
        print("🔹 /sistem - Sistem bilgileri")
        print("🔹 /öneri - Kişiselleştirilmiş öneriler")
        print("\n⚙️ AYARLAR VE ÖZELLİKLER:")
        print("🔹 /tema [standart/renkli/minimal/eğlenceli] - Tema değiştir")
        print("🔹 /hatırlatma [mesaj] | [dakika] - Hatırlatma ayarla")
        print("🔹 /günün sözü - İlham verici söz")
        print("🔹 /ara [terim] - Web araması")
        print("🔹 çıkış - Konuşmayı sonlandırır")
        print(f"\n🌟 {self.bot_bilgileri['isim']} {self.bot_bilgileri['versiyon']} - {len(self.bot_bilgileri['yetenekler'])} yetenekle hizmetinde! 😊")
    
    def istatistik_goster(self):
        """Bot istatistiklerini göster"""
        aktif_hatirlatma = len([h for h in self.hatirlatmalar if h['aktif']])
        print(f"\n{self.bot_adi}: 📊 Bot İstatistikleri:")
        print(f"🧠 Öğrenilen kalıp sayısı: {len(self.ogrenme_verisi)}")
        print(f"💬 Bu oturumdaki mesaj sayısı: {len(self.konuşma_gecmisi)}")
        print(f"🎯 Toplam aktivite: {self.kullanici_profili['aktivite_sayisi']}")
        print(f"⭐ Deneyim puanı: {self.kullanici_profili['deneyim_puani']}")
        print(f"📊 Seviye: {self.kullanici_profili['seviye']}")
        print(f"⏰ Aktif hatırlatma: {aktif_hatirlatma}")
        print(f"🏆 Başarı sayısı: {len(self.kullanici_profili['basarilar'])}")
        print(f"🧠 Mevcut ruh halim: {self.ruh_hali}")
        print(f"🎨 Tema: {self.tema}")
        print(f"👤 Senin adın: {self.kullanici_adi}")
    
    def manuel_ogretim(self, komut):
        """Manuel öğretim komutu"""
        try:
            # Format: /öğret soru | cevap
            icerik = komut[7:].strip()  # /öğret kısmını çıkar
            if ' | ' in icerik:
                soru, cevap = icerik.split(' | ', 1)
                self.ogren(soru.strip(), cevap.strip())
                print(f"\n{self.bot_adi}: Harika! '{soru.strip()}' sorusuna '{cevap.strip()}' cevabını öğrendim!")
            else:
                print(f"\n{self.bot_adi}: Öğretim formatı: /öğret [soru] | [cevap]")
        except Exception as e:
            print(f"\n{self.bot_adi}: Öğretim sırasında hata: {e}")
    
    # YENİ ÖZELLİKLER
    def deneyim_puani_ekle(self, puan):
        """Kullanıcıya deneyim puanı ekle"""
        self.kullanici_profili['deneyim_puani'] += puan
        self.kullanici_profili['aktivite_sayisi'] += 1
        
        # Seviye hesapla
        puan_toplam = self.kullanici_profili['deneyim_puani']
        if puan_toplam >= 1000:
            self.kullanici_profili['seviye'] = "Uzman"
        elif puan_toplam >= 500:
            self.kullanici_profili['seviye'] = "İleri"
        elif puan_toplam >= 100:
            self.kullanici_profili['seviye'] = "Orta"
        else:
            self.kullanici_profili['seviye'] = "Başlangıç"
    
    def basari_ekle(self, basari):
        """Başarı ekle"""
        if basari not in self.kullanici_profili['basarilar']:
            self.kullanici_profili['basarilar'].append(basari)
            return True
        return False
    
    def espri_anlat(self):
        """Rastgele espri anlat"""
        return random.choice(self.espriler)
    
    def gunun_sozu(self):
        """Günün sözünü ver"""
        return f"💭 Günün Sözü: {random.choice(self.gunun_sozleri)}"
    
    def sayı_tahmin_oyunu_baslat(self):
        """Sayı tahmin oyununu başlat"""
        self.oyunlar["sayı_tahmin"]["aktif"] = True
        self.oyunlar["sayı_tahmin"]["sayi"] = random.randint(1, 100)
        self.oyunlar["sayı_tahmin"]["deneme"] = 0
        return "🎮 Sayı tahmin oyununu başlattım! 1-100 arası bir sayı tuttum. Hadi tahmin et!"
    
    def sayı_tahmin_kontrol(self, tahmin):
        """Sayı tahmin oyununda tahmini kontrol et"""
        if not self.oyunlar["sayı_tahmin"]["aktif"]:
            return "Önce sayı tahmin oyununu başlatmalısın! '/oyun sayı' yaz."
        
        try:
            tahmin_num = int(tahmin)
            self.oyunlar["sayı_tahmin"]["deneme"] += 1
            gizli_sayi = self.oyunlar["sayı_tahmin"]["sayi"]
            deneme_sayisi = self.oyunlar["sayı_tahmin"]["deneme"]
            
            if tahmin_num == gizli_sayi:
                self.oyunlar["sayı_tahmin"]["aktif"] = False
                puan = max(50 - deneme_sayisi * 5, 10)
                self.deneyim_puani_ekle(puan)
                if self.basari_ekle("Sayı Tahmin Ustası"):
                    return f"🎉 Tebrikler! {deneme_sayisi} denemede doğru buldun! +{puan} puan ve 'Sayı Tahmin Ustası' başarısı kazandın!"
                return f"🎉 Tebrikler! {deneme_sayisi} denemede doğru buldun! +{puan} puan kazandın!"
            elif tahmin_num < gizli_sayi:
                return f"📈 Daha büyük bir sayı! (Deneme: {deneme_sayisi})"
            else:
                return f"📉 Daha küçük bir sayı! (Deneme: {deneme_sayisi})"
        except ValueError:
            return "Lütfen geçerli bir sayı gir!"
    
    def matematik_sorusu_olustur(self):
        """Matematik sorusu oluştur"""
        islem_tipi = random.choice(['+', '-', '*'])
        if islem_tipi == '+':
            a, b = random.randint(1, 50), random.randint(1, 50)
            cevap = a + b
            soru = f"{a} + {b} = ?"
        elif islem_tipi == '-':
            a, b = random.randint(10, 50), random.randint(1, 10)
            cevap = a - b
            soru = f"{a} - {b} = ?"
        else:  # çarpma
            a, b = random.randint(1, 12), random.randint(1, 12)
            cevap = a * b
            soru = f"{a} × {b} = ?"
        
        self.oyunlar["matematik"]["aktif"] = True
        self.oyunlar["matematik"]["soru"] = soru
        self.oyunlar["matematik"]["cevap"] = cevap
        return f"🧮 Matematik sorusu: {soru}"
    
    def matematik_cevap_kontrol(self, cevap):
        """Matematik sorusunun cevabını kontrol et"""
        if not self.oyunlar["matematik"]["aktif"]:
            return "Önce matematik sorusu istemelisin! '/matematik' yaz."
        
        try:
            kullanici_cevap = int(cevap)
            dogru_cevap = self.oyunlar["matematik"]["cevap"]
            
            if kullanici_cevap == dogru_cevap:
                self.oyunlar["matematik"]["aktif"] = False
                self.deneyim_puani_ekle(10)
                if self.basari_ekle("Matematik Dehası"):
                    return f"🎉 Doğru! Cevap {dogru_cevap}. +10 puan ve 'Matematik Dehası' başarısı kazandın!"
                return f"🎉 Doğru! Cevap {dogru_cevap}. +10 puan kazandın!"
            else:
                self.oyunlar["matematik"]["aktif"] = False
                return f"❌ Yanlış. Doğru cevap {dogru_cevap} idi."
        except ValueError:
            return "Lütfen geçerli bir sayı gir!"
    
    def bilgi_sorusu_sor(self):
        """Rastgele bilgi sorusu sor"""
        soru_data = random.choice(self.bilgi_sorulari)
        self.aktif_bilgi_sorusu = soru_data
        return f"🤔 Bilgi sorusu: {soru_data['soru']}"
    
    def bilgi_sorusu_cevapla(self, cevap):
        """Bilgi sorusunu cevapla"""
        if not hasattr(self, 'aktif_bilgi_sorusu'):
            return "Önce bir bilgi sorusu sormalıyım! '/bilgi' yaz."
        
        kullanici_cevap = self.metni_temizle(cevap)
        dogru_cevap = self.aktif_bilgi_sorusu['cevap']
        
        if kullanici_cevap == dogru_cevap or dogru_cevap in kullanici_cevap:
            self.deneyim_puani_ekle(15)
            delattr(self, 'aktif_bilgi_sorusu')
            if self.basari_ekle("Bilgi Bankası"):
                return f"🎉 Harika! Doğru cevap! +15 puan ve 'Bilgi Bankası' başarısı kazandın!"
            return f"🎉 Harika! Doğru cevap! +15 puan kazandın!"
        else:
            delattr(self, 'aktif_bilgi_sorusu')
            return f"❌ Yanlış. Doğru cevap: {dogru_cevap}"
    
    def hatirlatma_ekle(self, mesaj, sure=None):
        """Hatırlatma ekle"""
        if sure:
            try:
                sure_dakika = int(sure)
                hatirlatma_zamani = datetime.datetime.now() + datetime.timedelta(minutes=sure_dakika)
                self.hatirlatmalar.append({
                    'mesaj': mesaj,
                    'zaman': hatirlatma_zamani,
                    'aktif': True
                })
                return f"⏰ {sure_dakika} dakika sonra '{mesaj}' için hatırlatma ayarladım!"
            except ValueError:
                return "Geçersiz süre formatı! Dakika cinsinden sayı gir."
        else:
            return "Süre belirtmelisin! Örnek: /hatırlatma Toplantı var | 30"
    
    def hatirlatmalari_kontrol(self):
        """Hatırlatmaları kontrol et"""
        simdi = datetime.datetime.now()
        aktif_hatirlatmalar = []
        
        for hatirlatma in self.hatirlatmalar:
            if hatirlatma['aktif'] and simdi >= hatirlatma['zaman']:
                print(f"\n🔔 HATIRLATMA: {hatirlatma['mesaj']}")
                hatirlatma['aktif'] = False
            elif hatirlatma['aktif']:
                aktif_hatirlatmalar.append(hatirlatma)
        
        return len(aktif_hatirlatmalar)
    
    def profil_goster(self):
        """Kullanıcı profilini göster"""
        profil = self.kullanici_profili
        basarilar_str = ", ".join(profil['basarilar']) if profil['basarilar'] else "Henüz yok"
        
        return f"""
👤 Kullanıcı Profili - {self.kullanici_adi}
━━━━━━━━━━━━━━━━━━━━━━
📊 Seviye: {profil['seviye']}
⭐ Deneyim Puanı: {profil['deneyim_puani']}
🎯 Aktivite Sayısı: {profil['aktivite_sayisi']}
📅 Kayıt Tarihi: {profil['kayit_tarihi']}
🏆 Başarılar: {basarilar_str}
🎨 Tema: {self.tema}
🌍 Dil: {self.dil_tercihi}
        """
    
    def tema_degistir(self, yeni_tema):
        """Bot temasını değiştir"""
        temalar = ["standart", "renkli", "minimal", "eğlenceli"]
        if yeni_tema in temalar:
            self.tema = yeni_tema
            return f"🎨 Tema '{yeni_tema}' olarak değiştirildi!"
        else:
            return f"❌ Geçersiz tema! Mevcut temalar: {', '.join(temalar)}"
    
    def web_arama(self, arama_terimi):
        """Web araması yap"""
        try:
            encoded_term = quote(arama_terimi)
            search_url = f"https://www.google.com/search?q={encoded_term}"
            return f"🔍 '{arama_terimi}' için web araması: {search_url}"
        except Exception as e:
            return f"Web arama hatası: {e}"
    
    def bot_hakkinda_detay(self):
        """Bot hakkında detaylı bilgi ver"""
        bilgi = self.bot_bilgileri
        return f"""
🤖 BOT HAKKINDA DETAYLI BİLGİ
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📛 İsim: {bilgi['isim']}
📊 Versiyon: {bilgi['versiyon']}
📅 Geliştirme Tarihi: {bilgi['gelistirme_tarihi']}
👨‍💻 Geliştirici: {bilgi['gelistirici']}
🐍 Programlama Dili: {bilgi['dil']}
📏 Kod Boyutu: {bilgi['boyut']}

🎯 ÖZELLİKLER:
{chr(10).join('• ' + oz for oz in bilgi['ozellikler'])}

🛠️ YETENEKLERİM:
{chr(10).join('• ' + yet for yet in bilgi['yetenekler'])}

🧠 KİŞİLİK ÖZELLİKLERİM:
• Sabırlı: {bilgi['kisilik']['sabırli']}
• Esprili: {bilgi['kisilik']['esprili']}
• Yardımsever: {bilgi['kisilik']['yardımsever']}
• Meraklı: {bilgi['kisilik']['meraklı']}
• Yaratıcı: {bilgi['kisilik']['yaratici']}
• Analitik: {bilgi['kisilik']['analitik']}
        """
    
    def bot_teknık_bilgiler(self):
        """Bot'un teknik detaylarını göster"""
        teknik = self.bot_bilgileri['teknik_detaylar']
        istatistik = self.bot_bilgileri['istatistikler']
        
        return f"""
⚙️ TEKNİK DETAYLAR
━━━━━━━━━━━━━━━━━━━━━━
🔧 Kütüphaneler: {', '.join(teknik['kullanilan_kutuphaneler'])}
💾 Veri Saklama: {teknik['veri_saklama']}
🧠 Hafıza: {teknik['hafiza']}
🔄 Güncelleme: {teknik['guncelleme']}
🔒 Güvenlik: {teknik['guvenlik']}

📊 İSTATİSTİKLER
━━━━━━━━━━━━━━━━━━━━━━
📝 Toplam Komut: {istatistik['toplam_komut']}
🎮 Oyun Sayısı: {istatistik['oyun_sayisi']}
🎯 Konu Alanı: {istatistik['konu_alani']}
😊 Duygu Tipi: {istatistik['duygu_tipi']}
🏆 Başarı Rozeti: {istatistik['basari_rozeti']}
🎨 Tema Seçeneği: {istatistik['tema_secenegi']}
        """
    
    def bot_hikayesi_anlat(self):
        """Bot'un hikayesini anlat"""
        hikaye = self.bot_hikayesi
        return f"""
📖 BENİM HİKAYEM
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎯 Yaratılış Amacım: {hikaye['yaratilis_amaci']}

✨ Özel Yeteneklerim: {hikaye['ozel_yetenekler']}

🚀 Gelecek Hedeflerim: {hikaye['gelecek_hedefleri']}

💡 İlham Kaynağım: {hikaye['ilham_kaynagi']}

🤖 Ben sadece bir program değilim, senin dijital arkadaşınım! 
Her gün sizlerle konuşarak öğreniyor ve gelişiyorum. 
Amacım sana en iyi deneyimi sunmak! 😊
        """
    
    def rastgele_gercek(self):
        """Rastgele ilginç gerçek paylaş"""
        gercekler = [
            "Bal asla bozulmaz! Arkeologlar 3000 yıllık yenilebilir bal bulmuşlar.",
            "Ahtapotların 3 kalbi vardır!",
            "Venüs'te bir gün, bir yıldan daha uzundur.",
            "Karıncalar asla uyumazlar.",
            "İnsan beyni %75 sudan oluşur.",
            "Köpekbalıkları dinozorlardan daha eskidir.",
            "Python programlama dili, Monty Python grubundan ismini almıştır.",
            "Benim gibi yapay zeka botları mikrosaniyede binlerce işlem yapabilir!",
            "İlk bilgisayar programcısı Ada Lovelace, 1843'te algoritma yazmıştır.",
            "Bir insanın tüm yaşamında öğrendiği bilgi miktarı yaklaşık 1 terabayt!",
            "Ben her konuşmada yeni şeyler öğreniyorum ve kişiliğimi geliştiriyorum!"
        ]
        return f"🌟 İlginç Gerçek: {random.choice(gercekler)}"
    
    def anagram_oyunu_baslat(self):
        """Anagram oyunu başlat"""
        kelime_data = random.choice(self.kelime_oyunu_kelimeler)
        self.oyunlar["anagram"]["aktif"] = True
        self.oyunlar["anagram"]["kelime"] = kelime_data["kelime"]
        
        # Kelimeyi karıştır
        harfler = list(kelime_data["kelime"])
        random.shuffle(harfler)
        self.oyunlar["anagram"]["karisik"] = "".join(harfler)
        
        return f"🧩 Anagram Oyunu! Bu harflerden bir kelime oluştur: {self.oyunlar['anagram']['karisik'].upper()}\n💡 İpucu: {kelime_data['ipucu']}"
    
    def anagram_kontrol(self, tahmin):
        """Anagram oyunu tahmini kontrol et"""
        if not self.oyunlar["anagram"]["aktif"]:
            return "Önce anagram oyunu başlatmalısın! '/anagram' yaz."
        
        dogru_kelime = self.oyunlar["anagram"]["kelime"]
        if tahmin.lower() == dogru_kelime:
            self.oyunlar["anagram"]["aktif"] = False
            self.deneyim_puani_ekle(20)
            if self.basari_ekle("Anagram Ustası"):
                return f"🎉 Tebrikler! '{dogru_kelime}' doğru! +20 puan ve 'Anagram Ustası' başarısı kazandın!"
            return f"🎉 Tebrikler! '{dogru_kelime}' doğru! +20 puan kazandın!"
        else:
            return f"❌ Yanlış. Tekrar dene! Karışık harfler: {self.oyunlar['anagram']['karisik'].upper()}"
    
    def zeka_testi_sor(self):
        """Zeka testi sorusu sor"""
        soru_data = random.choice(self.zeka_sorulari)
        self.aktif_zeka_sorusu = soru_data
        return f"🧠 Zeka Testi: {soru_data['soru']}"
    
    def zeka_testi_cevapla(self, cevap):
        """Zeka testi cevabını kontrol et"""
        if not hasattr(self, 'aktif_zeka_sorusu'):
            return "Önce bir zeka testi sorusu sormalıyım! '/zeka' yaz."
        
        kullanici_cevap = self.metni_temizle(cevap)
        dogru_cevap = self.aktif_zeka_sorusu['cevap']
        
        if kullanici_cevap == dogru_cevap or dogru_cevap in kullanici_cevap:
            self.deneyim_puani_ekle(25)
            delattr(self, 'aktif_zeka_sorusu')
            if self.basari_ekle("Zeka Ustası"):
                return f"🎉 Harika! Doğru cevap! +25 puan ve 'Zeka Ustası' başarısı kazandın!"
            return f"🎉 Harika! Doğru cevap! +25 puan kazandın!"
        else:
            delattr(self, 'aktif_zeka_sorusu')
            return f"❌ Yanlış. Doğru cevap: {dogru_cevap}"
    
    def motivasyon_ver(self):
        """Rastgele motivasyon mesajı ver"""
        return f"💪 {random.choice(self.motivasyon_mesajlari)}"
    
    def sistem_bilgisi_goster(self):
        """Sistem bilgilerini göster"""
        sistem = self.sistem_bilgileri
        uptime = datetime.datetime.now() - self.baslangic_zamani
        return f"""
💻 SİSTEM BİLGİLERİ
━━━━━━━━━━━━━━━━━━━━━━
🖥️ Platform: {sistem['platform']}
🐍 Python: {sistem['python_versiyon']}
⚙️ Mimari: {sistem['mimari']}
🔧 İşlemci: {sistem['islemci']}
⏱️ Çalışma Süresi: {str(uptime).split('.')[0]}
🆔 Oturum ID: {self.oturum_id}
📅 Başlangıç: {self.baslangic_zamani.strftime('%d.%m.%Y %H:%M')}
        """
    
    def gelismis_istatistik(self):
        """Gelişmiş istatistikleri göster"""
        aktif_hatirlatma = len([h for h in self.hatirlatmalar if h['aktif']])
        en_cok_kullanilan = max(self.kullanici_tercihleri['sık_kullanılan_komutlar'].items(), key=lambda x: x[1]) if self.kullanici_tercihleri['sık_kullanılan_komutlar'] else ("Henüz yok", 0)
        
        return f"""
📊 GELİŞMİŞ İSTATİSTİKLER
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
👤 Kullanıcı: {self.kullanici_adi}
📊 Seviye: {self.kullanici_profili['seviye']}
⭐ Toplam Puan: {self.kullanici_profili['deneyim_puani']}
🎯 Aktivite: {self.kullanici_profili['aktivite_sayisi']}
🏆 Başarılar: {len(self.kullanici_profili['basarilar'])}
💬 Mesajlar: {len(self.konuşma_gecmisi)}
🧠 Öğrenilen: {len(self.ogrenme_verisi)}
⏰ Hatırlatmalar: {aktif_hatirlatma}
🔥 En Çok Kullanılan: {en_cok_kullanilan[0]} ({en_cok_kullanilan[1]}x)
🎨 Tema: {self.tema}
🌍 Dil: {self.dil_tercihi}
🚀 Mod: {'Gelişmiş' if self.gelismis_mod else 'Standart'}
        """
    
    def komut_kaydet(self, komut):
        """Komut kullanımını kaydet"""
        self.kullanici_tercihleri['sık_kullanılan_komutlar'][komut] += 1
    
    def kisisellestirilmis_oneri(self):
        """Kişiselleştirilmiş öneriler ver"""
        puan = self.kullanici_profili['deneyim_puani']
        aktivite = self.kullanici_profili['aktivite_sayisi']
        
        if puan < 50:
            return "🌱 Yeni başlıyorsun! Oyunlar oynayarak puan kazanabilirsin. '/oyun sayı' dene!"
        elif puan < 200:
            return "📈 İyi gidiyorsun! Matematik soruları ile zekanı geliştirebilirsin. '/matematik' dene!"
        elif puan < 500:
            return "🚀 Harika ilerliyorsun! Zeka testleri ile kendini sına. '/zeka' dene!"
        else:
            return "👑 Uzman seviyesindesin! Başkalarına öğretmeye ne dersin? '/öğret' kullan!"
    
    def gunluk_aktivite_raporu(self):
        """Günlük aktivite raporu"""
        bugun = datetime.datetime.now().strftime("%Y-%m-%d")
        bugun_aktiviteleri = [msg for msg in self.konuşma_gecmisi if bugun in str(datetime.datetime.now())]
        
        return f"""
📈 GÜNLÜK AKTİVİTE RAPORU
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📅 Tarih: {datetime.datetime.now().strftime('%d %B %Y')}
💬 Bugünkü Mesaj: {len(bugun_aktiviteleri)//2}
⏰ Son Aktivite: {datetime.datetime.now().strftime('%H:%M')}
🎯 Günlük Hedef: {'✅ Tamamlandı' if len(bugun_aktiviteleri) > 10 else '🔄 Devam ediyor'}
💡 Öneri: {self.kisisellestirilmis_oneri()}
        """
    
    def tema_efekti_uygula(self, metin):
        """Tema efektlerini uygula"""
        if self.tema == "renkli":
            return f"🌈 {metin}"
        elif self.tema == "minimal":
            return metin.replace("🤖", "").replace("✨", "").replace("🚀", "")
        elif self.tema == "eğlenceli":
            return f"🎉 {metin} 🎊"
        else:
            return metin
    
    def copilot_hakkinda(self):
        """GitHub Copilot hakkında bilgi ver"""
        copilot = self.copilot_bilgileri
        return f"""
🚀 GITHUB COPILOT HAKKINDA
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🤖 İsim: {copilot['isim']}
🏢 Geliştirici: {copilot['gelistirici']}
📅 Geliştirme: {copilot['gelistirme_tarihi']} - {copilot['son_guncelleme']}

💻 PROGRAMLAMA DİLLERİ ({len(copilot['programlama_dilleri'])}):
{', '.join(copilot['programlama_dilleri'][:10])}... ve daha fazlası!

🛠️ YETENEKLERİ:
{chr(10).join('• ' + yet for yet in copilot['yetenekler'])}

⚡ ÖZELLİKLERİ:
{chr(10).join('• ' + oz for oz in copilot['ozellikler'])}

🎯 KULLANIM ALANLARI:
{chr(10).join('• ' + alan for alan in copilot['kullanim_alanlari'])}

🔧 TEKNİK DETAYLAR:
• Model: {copilot['teknik_detaylar']['model']}
• Eğitim Verisi: {copilot['teknik_detaylar']['egitim_verisi']}
• Editörler: {', '.join(copilot['teknik_detaylar']['desteklenen_editorler'])}
• API: {copilot['teknik_detaylar']['api_erişimi']}
• Güvenlik: {copilot['teknik_detaylar']['güvenlik']}
        """
    
    def ortaklik_hikayesi(self):
        """Copilot ile ortaklık hikayesini anlat"""
        ortaklik = self.ortaklik_bilgileri
        return f"""
🤝 COPILOT İLE ORTAKLIK HİKAYEMİZ
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 Proje: {ortaklik['proje_adi']}
🤖 Ortak: {ortaklik['ortak_geliştirici']}
⚡ Yöntem: {ortaklik['gelistirme_sekli']}

🔧 COPILOT'UN KATKILARI:
{chr(10).join('• ' + katkı for katkı in ortaklik['copilot_katkilari'])}

✨ SİNERJİLERİMİZ:
{chr(10).join('• ' + sinerji for sinerji in ortaklik['sinerjiler'])}

💭 Bu bot, insan yaratıcılığı ile yapay zeka gücünün mükemmel 
birleşiminin ürünü! GitHub Copilot'un kod yazma becerisi ile 
kullanıcı ihtiyaçlarını anlama yeteneğimiz birleşerek ortaya 
çok özel bir yapay zeka arkadaşı çıktı! 🌟

🚀 Gelecekte de birlikte daha da gelişeceğiz!
        """
    
    def copilot_karsilastirma(self):
        """Bot ile Copilot arasındaki farkları açıkla"""
        return f"""
🔍 ZEKA-BOT vs GITHUB COPILOT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🤖 ZEKA-BOT (Ben):
• 🎯 Amaç: Sohbet ve eğlence odaklı
• 💬 Güçlü Yön: Doğal konuşma, oyunlar, kişiselleştirme
• 🧠 Öğrenme: Her konuşmadan öğrenir
• 🎮 Aktiviteler: Oyunlar, matematik, espri
• 👤 İlişki: Kişisel arkadaş

🚀 GITHUB COPILOT:
• 🎯 Amaç: Kod geliştirme asistanı
• 💻 Güçlü Yön: Kod yazma, debug, refactoring
• 🌐 Kapsam: 60+ programlama dili
• 🔧 Aktiviteler: Kod tamamlama, bug düzeltme
• 👨‍💻 İlişki: Geliştirici ortağı

🤝 BİRLİKTE:
• İnsan-AI işbirliğinin en iyi örneği
• Hem kod hem sohbet konusunda uzmanız
• Öğrenme ve gelişim odaklıyız
• Kullanıcı deneyimini öncelikte tutuyoruz

💡 Kısacası: Copilot kodunuzu, ben kalbinizi geliştirir! 😊
        """
    
    def muzik_onerisi(self):
        """Rastgele müzik önerisi ver"""
        muzik_turleri = [
            {"tür": "Pop", "sanatci": "Sezen Aksu", "sarki": "Git", "yil": "1991"},
            {"tür": "Rock", "sanatci": "Duman", "sarki": "Her Şeyi Yak", "yil": "2004"},
            {"tür": "Jazz", "sanatci": "Kerem Görsev", "sarki": "Istanbul Love Theme", "yil": "2008"},
            {"tür": "Classical", "sanatci": "Fazıl Say", "sarki": "Nazım Oratorio", "yil": "2001"},
            {"tür": "Electronic", "sanatci": "Mercan Dede", "sarki": "Su", "yil": "2000"},
            {"tür": "Folk", "sanatci": "Cem Karaca", "sarki": "Tamirci Çırağı", "yil": "1974"},
            {"tür": "Rap", "sanatci": "Ceza", "sarki": "Holocaust", "yil": "2004"},
            {"tür": "Alternative", "sanatci": "maNga", "sarki": "Dursun Zaman", "yil": "2009"},
            {"tür": "Indie", "sanatci": "Gripin", "sarki": "Durma Dünya", "yil": "2004"},
            {"tür": "World", "sanatci": "Sertab Erener", "sarki": "Everyway That I Can", "yil": "2003"}
        ]
        
        secilen = random.choice(muzik_turleri)
        return f"""
🎵 **MÜZİK ÖNERİSİ** 🎵

🎼 Şarkı: {secilen['sarki']}
🎤 Sanatçı: {secilen['sanatci']}
🎪 Tür: {secilen['tür']}
📅 Yıl: {secilen['yil']}

💫 Bu şarkıyı dinlemelisin! {secilen['tür']} türünde harika bir eser!
        """
    
    def muzik_bilgisi(self, tur=None):
        """Müzik türleri hakkında bilgi ver"""
        muzik_bilgileri = {
            "pop": {
                "tanım": "Popüler müzik, geniş kitlelere hitap eden, kolay dinlenir ve akılda kalıcı melodilere sahip müzik türü",
                "ozellikler": ["Kısa ve etkili sözler", "Yakalayıcı melodi", "Basit düzenleme", "Ticari başarı odaklı"],
                "unlu_sanatcilar": ["Madonna", "Michael Jackson", "Sezen Aksu", "Tarkan"]
            },
            "rock": {
                "tanım": "Elektrik gitarları, bas gitar ve davul setinin ağırlıkta olduğu, güçlü ritimlere sahip müzik türü",
                "ozellikler": ["Güçlü gitar riffleri", "Enerjik davul", "Elektrik sazlar", "İsyankâr tutum"],
                "unlu_sanatcilar": ["The Beatles", "Led Zeppelin", "Duman", "Pentagram"]
            },
            "jazz": {
                "tanım": "Doğaçlama, karmaşık armoniler ve swing ritimleriyle karakterize edilen müzik türü",
                "ozellikler": ["Doğaçlama", "Karmaşık armoniler", "Swing ritmi", "Senkopasyon"],
                "unlu_sanatcilar": ["Miles Davis", "John Coltrane", "Kerem Görsev", "İlhan Erşahin"]
            },
            "klasik": {
                "tanım": "Orkestra, piyano ve yaylı çalgıların ağırlıkta olduğu, form ve armoni açısından gelişmiş müzik",
                "ozellikler": ["Kompleks kompozisyon", "Orkestra düzenleme", "Armoni kuralları", "Duygusal derinlik"],
                "unlu_sanatcilar": ["Mozart", "Beethoven", "Fazıl Say", "İdil Biret"]
            }
        }
        
        if tur and tur.lower() in muzik_bilgileri:
            bilgi = muzik_bilgileri[tur.lower()]
            return f"""
🎼 **{tur.upper()} MÜZİĞİ HAKKINDA** 🎼

📝 **Tanım:**
{bilgi['tanım']}

✨ **Özellikler:**
{chr(10).join('• ' + oz for oz in bilgi['ozellikler'])}

🌟 **Ünlü Sanatçılar:**
{', '.join(bilgi['unlu_sanatcilar'])}

🎵 Bu türde müzik dinlemek istersen önerilerde bulunabilirim!
            """
        else:
            return f"""
🎵 **MÜZİK TÜRLERİ** 🎵

🎪 **Mevcut Türler:**
• Pop - Popüler ve akılda kalıcı
• Rock - Güçlü ve enerjik
• Jazz - Doğaçlama ve karmaşık
• Klasik - Geleneksel ve derinlikli

💡 **Kullanım:** Belirli bir tür hakkında bilgi almak için:
"pop müzik hakkında bilgi ver" şeklinde sorabilirsin!
            """
    
    def sarki_sozleri_analiz(self, kelimeler):
        """Girilen kelimelere göre şarkı sözü tarzı analiz"""
        if not kelimeler:
            return "🎤 Şarkı sözü analizi için bir şeyler yazmalısın!"
        
        # Basit duygu analizi
        mutlu_kelimeler = ["sevgi", "aşk", "mutluluk", "güneş", "gülümseme", "umut", "hayat", "güzel"]
        uzgun_kelimeler = ["ağlamak", "üzgün", "ayrılık", "yalnız", "kayıp", "hasret", "acı", "gözyaşı"]
        romantik_kelimeler = ["kalp", "sevgili", "öpücük", "rüya", "ay", "yıldız", "gece", "dans"]
        
        metin = kelimeler.lower()
        mutlu_skor = sum(1 for kelime in mutlu_kelimeler if kelime in metin)
        uzgun_skor = sum(1 for kelime in uzgun_kelimeler if kelime in metin)
        romantik_skor = sum(1 for kelime in romantik_kelimeler if kelime in metin)
        
        if mutlu_skor > uzgun_skor and mutlu_skor > romantik_skor:
            tarz = "Neşeli Pop"
            emoji = "🎉"
        elif uzgun_skor > mutlu_skor and uzgun_skor > romantik_skor:
            tarz = "Melankolik Ballad"
            emoji = "💔"
        elif romantik_skor > 0:
            tarz = "Romantik"
            emoji = "💕"
        else:
            tarz = "Genel"
            emoji = "🎵"
        
        return f"""
🎤 **ŞARKI SÖZLERİ ANALİZİ** 🎤

📝 **Metin:** {kelimeler[:50]}{'...' if len(kelimeler) > 50 else ''}

{emoji} **Müzik Tarzı:** {tarz}
📊 **Duygu Analizi:**
• Neşeli: {mutlu_skor} puan
• Üzgün: {uzgun_skor} puan  
• Romantik: {romantik_skor} puan

🎼 **Öneri:** Bu sözler {tarz.lower()} tarzında bir şarkı için uygun!
        """
    
    def muzik_trivia(self):
        """Müzik hakkında ilginç bilgiler"""
        trivia_listesi = [
            "🎵 İnsan kulağı 20 Hz ile 20.000 Hz arasındaki frekansları duyabilir.",
            "🎼 Mozart 5 yaşında ilk kompozisyonunu yapmıştır.",
            "🎸 Elektrik gitarın icadı 1931 yılında gerçekleşmiştir.",
            "🎤 'Happy Birthday' şarkısı telif hakları nedeniyle 2016'ya kadar paralıydı.",
            "🎹 Piyano 88 tuşa sahiptir (52 beyaz, 36 siyah).",
            "🎺 Trompet en eski çalgılardan biridir, 3500 yıllık geçmişi vardır.",
            "🥁 Davul, insanlığın bilinen en eski müzik aletidir.",
            "🎻 Stradivarius kemanları bugün milyonlarca dolara satılmaktadır.",
            "🎧 İlk kulaklık 1910 yılında icat edilmiştir.",
            "📻 İlk radyo yayını 1906 yılında yapılmıştır."
        ]
        
        return random.choice(trivia_listesi)
    
    def muzik_oyunu_baslat(self):
        """Müzik bilgi oyunu başlat"""
        sorular = [
            {
                "soru": "Hangi çalgı 'çalgıların kralı' olarak bilinir?",
                "cevap": "piyano",
                "ipucu": "88 tuşu vardır"
            },
            {
                "soru": "Eurovision'u Türkiye adına kim kazanmıştır?",
                "cevap": "sertab erener",
                "ipucu": "2003 yılında"
            },
            {
                "soru": "Dört mevsim'i kim bestelemiştir?",
                "cevap": "vivaldi",
                "ipucu": "İtalyan besteci"
            },
            {
                "soru": "Rock müziğin doğduğu ülke hangisidir?",
                "cevap": "amerika",
                "ipucu": "ABD"
            },
            {
                "soru": "'Bohemian Rhapsody' şarkısının grubu hangisidir?",
                "cevap": "queen",
                "ipucu": "Kraliçe anlamında"
            }
        ]
        
        soru_data = random.choice(sorular)
        self.oyunlar["muzik_bilgi"] = {
            "aktif": True,
            "soru": soru_data["soru"],
            "cevap": soru_data["cevap"],
            "ipucu": soru_data["ipucu"],
            "deneme": 0
        }
        
        return f"""
🎼 **MÜZİK BİLGİ OYUNU** 🎼

❓ **Soru:** {soru_data['soru']}

💡 **İpucu:** {soru_data['ipucu']}

🎯 Cevabını yaz! (3 deneme hakkın var)
        """
    
    def muzik_playlist_olustur(self, tema="genel"):
        """Temaya göre playlist oluştur"""
        playlists = {
            "parti": [
                "🎉 Tarkan - Şımarık",
                "🕺 Hadise - Düm Tek Tek", 
                "💃 Mustafa Sandal - Jest Oldu",
                "🎊 Gülşen - Bangır Bangır",
                "🎈 Kenan Doğulu - Shake It Up"
            ],
            "romantik": [
                "💕 Sezen Aksu - Git",
                "💖 Teoman - Gemiler", 
                "💝 Nil Karaibrahimgil - Kaç Para?",
                "💘 Sertab Erener - Bu Böyle",
                "💞 Ajda Pekkan - Aynen Öyle"
            ],
            "çalışma": [
                "📚 Ludovico Einaudi - Nuvole Bianche",
                "🎼 Max Richter - On The Nature of Daylight",
                "🎹 Ólafur Arnalds - Near Light",
                "🎵 Nils Frahm - Says",
                "🎶 GoGo Penguin - Hopopono"
            ],
            "nostaljik": [
                "🕰️ Barış Manço - Gülpembe",
                "⏰ Cem Karaca - Tamirci Çırağı",
                "🎭 Zeki Müren - Şimdi Uzaklardasın",
                "🎪 Müslüm Gürses - Hangimiz Sevmedik",
                "🎨 Bülent Ortaçgil - Benimle Oynar mısın?"
            ]
        }
        
        if tema.lower() in playlists:
            liste = playlists[tema.lower()]
            return f"""
🎵 **{tema.upper()} PLAYLİST** 🎵

{chr(10).join(liste)}

🎧 **Toplam:** {len(liste)} şarkı
⏱️ **Tahmini süre:** {len(liste) * 4} dakika

💡 **İpucu:** Bu playlist'i Spotify veya müzik uygulamanızda arayabilirsiniz!
            """
        else:
            return f"""
🎵 **PLAYLİST TEMALARİ** 🎵

🎉 **Parti** - Eğlenceli ve enerjik şarkılar
💕 **Romantik** - Aşk ve sevgi temalı parçalar  
📚 **Çalışma** - Konsantrasyonu artıran müzikler
🕰️ **Nostaljik** - Eski güzel günlerin şarkıları

💡 **Kullanım:** "romantik playlist oluştur" şeklinde isteyebilirsin!
            """
    
    def muzik_oyunu_kontrol(self, girdi):
        """Müzik oyunu cevap kontrolü"""
        oyun = self.oyunlar["muzik_bilgi"]
        cevap = self.metni_temizle(girdi)
        dogru_cevap = oyun["cevap"]
        
        oyun["deneme"] += 1
        
        if cevap == dogru_cevap or dogru_cevap in cevap:
            # Doğru cevap
            self.oyunlar["muzik_bilgi"]["aktif"] = False
            puan = max(20 - oyun["deneme"] * 5, 5)
            self.kullanici_profili["deneyim_puani"] += puan
            
            if "muzik_ustasi" not in self.kullanici_profili["basarilar"]:
                self.kullanici_profili["basarilar"].append("muzik_ustasi")
            
            return f"""
🎉 **TEBRİKLER!** 🎉

✅ Doğru cevap: {dogru_cevap}
🎯 {oyun['deneme']} denemede buldun!
⭐ +{puan} deneyim puanı kazandın!

🏆 Müzik konusunda gerçekten bilgilisin!
🎵 Yeni bir müzik oyunu için '/müzik oyun' yaz!
            """
        elif oyun["deneme"] >= 3:
            # 3 deneme doldu
            self.oyunlar["muzik_bilgi"]["aktif"] = False
            return f"""
❌ **OYUN BİTTİ!**

🎯 Doğru cevap: {dogru_cevap}
💡 İpucu: {oyun['ipucu']}

🎵 Yeni bir oyun denemek ister misin?
'/müzik oyun' yazarak tekrar oynayabilirsin!
            """
        else:
            # Yanlış cevap, devam et
            kalan = 3 - oyun["deneme"]
            return f"""
❌ **Yanlış cevap!**

💡 İpucu: {oyun['ipucu']}
🎯 Kalan deneme hakkın: {kalan}

🎵 Tekrar dene!
            """

def main():
    """Ana fonksiyon"""
    bot = YapayZekaBot("ZEKA-BOT")
    bot.konusma_baslat()

if __name__ == "__main__":
    main()