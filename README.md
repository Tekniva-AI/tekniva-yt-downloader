# Tekniva YT Downloader

[![Version](https://img.shields.io/badge/version-beta%200.3.0-blue)](https://github.com/Tekniva-AI/tekniva-yt-downloader/releases)
[![Windows](https://img.shields.io/badge/platform-Windows%20x64-0078D4)](#kurulum)
[![License](https://img.shields.io/badge/license-GPL--3.0--or--later-green)](LICENSE)
[![Tests](https://github.com/Tekniva-AI/tekniva-yt-downloader/actions/workflows/ci.yml/badge.svg)](https://github.com/Tekniva-AI/tekniva-yt-downloader/actions/workflows/ci.yml)

YouTube ve YouTube Music bağlantılarından seçtiğiniz videoları **MP4/MKV**, şarkıları **kapaklı MP3, M4A, OPUS, FLAC veya WAV** olarak indiren; [HandBrake](https://github.com/HandBrake/HandBrake) tarzı ön ayarlar, video kodeki, sessiz video, ses seviyesi eşitleme, altyazı, bölüm ve kesit ayarları sunan, yedi dil destekli açık kaynak Windows masaüstü uygulaması.

**[Windows için indir →](https://github.com/Tekniva-AI/tekniva-yt-downloader/releases/tag/v0.3.0-beta)** · [Değişiklikler](CHANGELOG.md) · [Katkıda bulun](CONTRIBUTING.md) · [Topluluk](https://github.com/Tekniva-AI/tekniva-yt-downloader/discussions) · [Instagram](https://www.instagram.com/tekniva.com.tr/)

## beta 0.3.0'da neler yeni?

- **yt-dlp her zaman en yeni sürüm:** Program açılışta [yt-dlp nightly](https://github.com/yt-dlp/yt-dlp-nightly-builds/releases) son sürümünü denetler, indirir, doğrular ve kendiliğinden kullanır. YouTube değiştiğinde yeni program indirmeniz gerekmez.
- **Otomatik program güncellemesi:** Yeni Tekniva sürümü yayımlandığında arka planda indirilir; üstteki **Güncellemeyi yükle** düğmesiyle veya programı kapattığınızda yüklenir.
- **Yerel altyazı dosyaları:** Bilgisayarınızdaki SRT/VTT/ASS dosyalarını kuyruktaki videoya ekleyin; video yeniden kodlanmadan altyazı izi olarak gömülür.

## beta 0.2.0 ile gelenler

Bu büyük güncellemede arayüz baştan düzenlendi. Çıktı ayarları HandBrake'teki gibi **ön ayar + sekmeler** düzeninde; dosyaların kaydedileceği yer de pencerenin altında her zaman görünür.

- **Ön ayarlar:** Tek tıkla “1080p H.264 (her cihazda oynar)”, “720p H.265 (küçük dosya)”, “Sessiz video”, “Arşiv MKV”, “MP3 320 kbps”, “MP3 eşit ses seviyesi”, “M4A orijinal”, “FLAC”. Kendi ayarlarınızı **Ön ayarı kaydet** ile adlandırıp saklayabilirsiniz.
- **Video sekmesi:** Orijinal (yeniden kodlama yok), H.264 veya H.265/HEVC; sabit kalite (RF 14–35), kodlama hızı ve 30/60 fps sınırı.
- **Ses sekmesi:** **Sesi tamamen kapat** ile yalnızca görüntü indirilir (ses akışı hiç indirilmez). **Ses seviyesini eşitle** (EBU R128) farklı kaynaklardaki şarkıları benzer yükseklikte çalar.
- **Yalnızca ses:** MP3, M4A, OPUS, FLAC ve WAV. M4A/OPUS, YouTube'un özgün akışını yeniden kodlamadan kopyalar. MP3/M4A/OPUS/FLAC dosyalarına kapak ve etiket gömülür.
- **Altyazı ve bölümler:** Seçtiğiniz dillerdeki altyazılar (isteğe bağlı otomatik altyazılar) videoya gömülür; bölüm işaretleri ve başlık bilgisi eklenir. Altyazı bulunamazsa video yine indirilir.
- **Kesit:** Başlangıç/bitiş zamanı girerek videonun yalnızca bir bölümünü indirin (ör. 1:30 – 3:00).
- **Kayıt çubuğu (altta, sabit):** Kayıt yeri, **Klasör seç**, **Klasörü aç**, **Klasörleme** (doğrudan veya *Türe göre: Video / Müzik*) ve **Dosya adı** (*Başlık* veya *Sanatçı - Başlık*).
- **Özet satırı:** Çıkacak dosyayı (biçim, kodek, RF, ses, altyazı, kesit) ve hedef klasörü indirmeden önce gösterir.

## Ekran görüntüleri

Görseller beta 0.2.0 arayüzünü gösterir. Listelerdeki içerikler tanıtım için hazırlanmış örneklerdir; gerçek indirme yapılmamıştır.

### Koyu görünüm — Özet sekmesi, ön ayar ve altta sabit kayıt çubuğu

![Koyu mod: ön ayar, Özet sekmesi, kuyruk ve altta kayıt yeri çubuğu](docs/images/main-dark.png)

### Açık görünüm — Yalnızca ses (MP3) ve türe göre klasörleme

![Açık mod: MP3 ön ayarı ve Müzik klasörüne kayıt](docs/images/main-light.png)

### Video, Ses ve Altyazı sekmeleri

![Video sekmesi: H.265 kodek, RF kalite ve kodlama hızı](docs/images/options-video-dark.png)

![Ses sekmesi: sesi tamamen kapatma ve ses seviyesi eşitleme](docs/images/options-audio-dark.png)

![Altyazı ve bölümler sekmesi: dil seçimi ve bölüm işaretleri](docs/images/options-subtitles-dark.png)

### Ayarlar

![Dil ve tema seçenekleri](docs/images/settings-dark.png)

![Varsayılan curl_cffi, aria2 motor seçimi ve pano takibi](docs/images/settings-network-dark.png)

![Kayıt klasörü ve kanal/sanatçı/oynatma listesi alt klasör seçenekleri](docs/images/settings-storage-dark.png)

## Özellikler

- Tek video, kanal, Shorts, yayın kaydı, oynatma listesi ve desteklenen YouTube Music şarkı/albüm bağlantıları.
- Sıraya ekleme, yeniden açılışta kuyruk koruma ve yalnızca seçilen içerikleri indirme.
- HandBrake tarzı **ön ayarlar** ve **Özet / Video / Ses / Altyazı ve bölümler** sekmeleri; kendi ön ayarlarınızı kaydetme ve silme.
- Video: **MP4** veya **MKV**; en yüksek kalite veya 2160p, 1440p, 1080p, 720p, 480p, 360p sınırı; isteğe bağlı 30/60 fps sınırı.
- Video kodeki: **Orijinal** (yeniden kodlama yok, en hızlı), **H.264** (en uyumlu) veya **H.265/HEVC** (küçük dosya); RF kalite ve kodlama hızı.
- **Sessiz video:** ses akışı indirilmez; gerekirse sesi tek kopyalama geçişiyle kaldırır, görüntü yeniden kodlanmaz.
- **Ses seviyesi eşitleme** (EBU R128, −14 LUFS) video ve ses dosyalarında.
- Ses: **MP3** 128/192/320 kbps, **M4A** ve **OPUS** özgün akış kopyası, **FLAC** ve **WAV**. JPEG ön kapak ve başlık/sanatçı etiketleri (WAV hariç).
- Altyazıları videoya gömme (dil listesi, otomatik altyazı seçeneği), bölüm işaretleri ve başlık bilgisi.
- **Yerel altyazı dosyaları** (SRT, VTT, ASS/SSA): kuyruktaki videoya ekleme, tamamlanmış dosyaya anında gömme, dosya adından dil tanıma, Windows-1254 Türkçe karakter desteği.
- **Otomatik güncelleme:** yt-dlp en yeni nightly sürüme, program yeni release'e kendiliğinden güncellenir (SHA-256 doğrulamalı, Ayarlar'dan kapatılabilir).
- **Kesit indirme:** başlangıç/bitiş zamanı; dosya adına kesit eklenir, tam sürümle karışmaz.
- **Her zaman görünen kayıt çubuğu:** kayıt yeri, klasör seçme/açma, *Türe göre (Video / Müzik)* klasörleme, *Sanatçı - Başlık* dosya adı.
- Türkçe karakterlere duyarlı arama; başlık, süre, seçim ve duruma göre sıralama; bekleyen/tamamlanan/hatalı filtreleri.
- Yüzdelik indirme ve FFmpeg hazırlama ilerlemesi; geçen süre, durdurma ve açıklayıcı hata kayıtları.
- Varsayılan `curl_cffi` bağlantı katmanı; Ayarlar'dan isteğe bağlı aria2 motoru. Bağlantı sayısı motor tercihinden bağımsızdır.
- Panodan bağlantı ekleme; isteğe bağlı otomatik pano takibi, sağ tık menüsü ve tamamlanan dosyayı çift tıklayarak açma.
- İçerik başlığından oluşan dosya adları; aynı başlıkta farklı içeriklere çakışmayan adlar atanır.
- İsteğe bağlı kanal, sanatçı ve oynatma listesi alt klasörleri (Ayarlar → Kayıt).
- Silinen veya boş kalan dosyayı yeniden indirme. Yardımcı kayıtlar, kapak ve altyazı geçici dosyaları indirme klasörüne yazılmaz.
- Açık/koyu görünüm; Türkçe, English, Deutsch, Français, Español, العربية ve हिन्दी.

## Kurulum

1. [Release sayfasından](https://github.com/Tekniva-AI/tekniva-yt-downloader/releases/tag/v0.3.0-beta) `Tekniva-YT-Downloader-0.3.0-Windows-x64.zip` veya tek dosya `Tekniva-YT-Downloader-0.3.0-Windows-x64.exe` indirin.
2. ZIP'i yazma izniniz olan bir klasöre çıkarın. Uygulamayı ZIP'in içinden çalıştırmayın.
3. Node.js eksik veya eskiyse ilk listeleme/indirme işleminde uygulama kurulum onayı ister. **Evet** seçildiğinde resmi Node.js bileşeni otomatik indirilir, doğrulanır ve uygulama klasörüne eklenir. İşlem daha sonra kendiliğinden devam eder.
4. `Tekniva YT Downloader.exe` dosyasını açın. Python, curl_cffi, FFmpeg (H.264/H.265/Opus/MP3/FLAC kodlayıcılarıyla) ve aria2 pakete dahildir.

Eksik Node.js için sistem kurulumu, PATH değişikliği veya yönetici izni gerekmez. Uygulama `tools/node-v22.23.3/node.exe` ve Node.js lisansını kendi klasöründe tutar. EXE ve ZIP aynı davranışı sunar. İlk bileşen kurulumu internet bağlantısı gerektirir; sonraki açılışlarda yerel kopya yeniden kullanılır.

0.1.x'ten geçiş: eski EXE'yi yenisiyle değiştirmeniz yeterlidir. `ayarlar.json`, kuyruk ve “zaten indirildi” kayıtları korunur; eski MP4/MP3 seçimleriniz “Video · En yüksek kalite” ve “Müzik · MP3” ön ayarlarına karşılık gelir.

0.3.0'dan sonraki sürümler program içinden otomatik yüklenir; yeni EXE indirmeniz gerekmez.

Hedef platform Windows 10/11, 64 bit. macOS/Linux paketleri şu anda yayımlanmıyor. Uygulama beta aşamasındadır ve Windows için kod imzası bulunmaz; SmartScreen uyarısında **Ek bilgi → Yine de çalıştır** seçilebilir.

Release içinde taşınabilir ZIP, ayrı EXE ve `SHA256SUMS.txt` bulunur. Bütünlük kontrolü için PowerShell'de:

```powershell
Get-FileHash .\Tekniva-YT-Downloader-0.3.0-Windows-x64.zip -Algorithm SHA256
```

Çıkan değeri release içindeki `SHA256SUMS.txt` ile karşılaştırın.

## Kullanım

1. Video, kanal veya oynatma listesi bağlantısını yapıştırın; **Listeyi getir** (yeni liste) veya **Sıraya ekle** (mevcut kuyruğa ekle) düğmesine basın.
2. **Ön ayar** menüsünden hazır bir profil seçin ya da sekmelerden ayarları değiştirin. Ayarı değiştirdiğinizde ön ayar adı “Özel ayarlar” olur; **Ön ayarı kaydet** ile kendi adınızla saklayabilirsiniz.
3. **Özet** satırında çıkacak dosyayı ve hedef klasörü kontrol edin. Gerekirse **Kesit** alanlarına başlangıç/bitiş zamanı yazın.
4. Alttaki **Kayıt yeri** çubuğundan klasörü, klasörlemeyi ve dosya adı düzenini seçin.
5. İndirmek istediğiniz satırları işaretleyin (**Seçim** menüsü: tümünü/sonuçları/hatalıları seç, seçimi temizle) ve **Seçilenleri indir**'e basın.
6. Bitince **Klasörü aç** ile dosyalara erişin veya tamamlanan satıra çift tıklayın.

Tek video bağlantısında video otomatik seçilir; kanal/listelerde seçim size bırakılır. Kanal kapsamı ayarı yalnızca kanal bağlantılarını etkiler. Video bağlantısında oynatma listesi parametresi varsa yalnızca o video listelenir; tüm liste için `playlist?list=...` bağlantısını kullanın.

### Hazır ön ayarlar

| Ön ayar | Çıktı | Ne zaman? |
|---|---|---|
| Video · En yüksek kalite | MP4, orijinal akışlar, yeniden kodlama yok | En hızlı ve kayıpsız; modern oynatıcılar |
| Video · 1080p H.264 | MP4, H.264 RF 22 | TV, eski telefon, sosyal medya – her yerde oynar |
| Video · 720p H.265 | MP4, HEVC RF 26 | Küçük dosya, arşiv |
| Video · Sessiz | MP4, ses yok | Arka plan videosu, sunum, kurgu |
| Video · Arşiv MKV | MKV, altyazı + bölümler | Arşiv, çok dilli içerik |
| Müzik · MP3 320 kbps | MP3, kapak + etiket | Müzik kitaplığı |
| Müzik · MP3 eşit ses seviyesi | MP3 192 kbps, EBU R128 | Araç, telefon, karışık listeler |
| Ses · M4A orijinal | AAC kopyası, kapak + etiket | Kayıpsız kopya, Apple cihazlar |
| Ses · FLAC | FLAC, kapak + etiket | Ses düzenleme yazılımları |

### Klasör düzeni

Alttaki **Klasörleme** menüsü:

```text
Doğrudan bu klasöre              Türe göre (Video / Müzik)
Kayıt yeri/                      Kayıt yeri/
  Video başlığı.mp4                Video/
  Şarkı başlığı.mp3                  Video başlığı.mp4
                                   Müzik/
                                     Sanatçı - Şarkı.mp3
```

Ayarlar → Kayıt sekmesindeki alt klasör seçenekleri bunlara eklenir ve **tür → kanal → sanatçı → oynatma listesi** sırasıyla birleşir. Sanatçı bilgisi yoksa kanal adı kullanılır. İçerik bir oynatma listesinden gelmiyorsa liste klasörü açılmaz. Klasör adları güvenli dosya adlarına dönüştürülür. Kesit indirmelerinin adı `Başlık [1.30-3.00].mp4` biçimindedir.

Uygulama klasöründeki `ayarlar.json`, `kuyruk.json`, `veri/` ve `islem-kayitlari/` kişisel yerel kayıtlardır. Bunlar Git'e dahil edilmez. Tamamlanan indirmelerin klasöründe yardımcı JSON/TXT, ayrı kapak veya altyazı dosyası bırakılmaz; devam eden indirmelerde geçici parçalar görülebilir.

### Kalite, kodek ve hız

**Orijinal** kodekte YouTube'un sunduğu görüntü/ses akışları yeniden kodlanmadan birleştirilir; kalite korunur, indirme en hızlıdır. MP4/MKV bir kapsayıcıdır; VP9, AV1 veya Opus içerebilir ve eski cihazlarda oynatılmayabilir. Bu durumda **H.264** seçin. **H.265/HEVC** aynı kalitede daha küçük dosya üretir, ancak kodlama daha uzun sürer. RF değeri düştükçe kalite ve dosya boyutu artar (HandBrake ile aynı mantık; 20–23 çoğu video için uygundur). Dönüştürme süresi işlemciye ve **Kodlama hızı** seçimine bağlıdır; ilerleme yüzdesi kuyrukta görünür.

**Sesi tamamen kapat** seçildiğinde yalnızca görüntü akışı indirilir; kaynak tek dosyaysa ses tek kopyalama geçişiyle çıkarılır, görüntü yeniden kodlanmaz. **Ses seviyesini eşitle** EBU R128 (−14 LUFS, −1.5 dBTP) hedefini kullanır; MP3/FLAC/WAV'da zaten yapılan tek kodlamaya eklenir, M4A/OPUS ve videoda sesi bir kez yeniden kodlar.

MP3 320 kbps kaynak ses kalitesini artırmaz; daha düşük kaliteli kaynağı 320 kbps olarak dönüştürür. FLAC/WAV kayıpsız kapsayıcıdır, YouTube kaynağı kayıplı olduğu için kaliteyi artırmaz; düzenleme yazılımları için kullanışlıdır.

**Ayarlar → Bağlantı ve kuyruk → İndirme motoru** bölümünde `curl_cffi` varsayılandır; aria2 isteğe bağlıdır. **Aktarım modu** motor seçiminden bağımsızdır: Otomatik/Dengeli dört, Hızlı sekiz, Uyumlu tek bağlantı kullanır. Geçici aktarım hatasında yeni URL ile uyumlu yerleşik bağlantı denenir; gerektiğinde aynı çözünürlük ve kare hızını koruyan HLS akışı aranır. Kesit indirmelerinde aktarım FFmpeg ile yapılır. Toplu indirmede içerikler arasında Otomatik/Dengeli modda 5, Hızlı modda 2, Uyumlu modda 8 saniyelik kısa aralık bırakılır.

YouTube desteği [yt-dlp nightly derlemelerinin](https://github.com/yt-dlp/yt-dlp-nightly-builds/releases) **en yenisini** kullanır: pakete derleme anındaki son sürüm girer, program da açılışta daha yenisi varsa onu indirip kullanır. Certifi sertifika verisi pakete dahildir; TLS doğrulaması kapatılmaz.

### Otomatik güncelleme

- **yt-dlp:** Açılışta (en fazla 6 saatte bir) son nightly denetlenir. `yt-dlp` dosyası indirilir, `SHA2-256SUMS` ile karşılaştırılır ve ayrı bir süreçte denenir; ancak bundan sonra `veri/yt-dlp/` altından kullanılır. Bozuk veya değiştirilmiş dosya yok sayılır ve paketteki sürüme dönülür.
- **Program:** GitHub'da yeni bir Tekniva sürümü yayımlandığında EXE arka planda indirilir ve `SHA256SUMS.txt` ile doğrulanır. Başlıktaki turuncu **Güncellemeyi yükle** düğmesi programı yeni sürümle yeniden başlatır; düğmeye basmazsanız program kapanırken yüklenir. İndirme sürerken yükleme yapılmaz. Ayarlar, kuyruk ve indirme kayıtları korunur.
- **Ayarlar → Dil ve görünüm:** otomatik güncellemeyi kapatma, kullanılan program/yt-dlp sürümü ve **Şimdi denetle**.

### Yerel altyazı dosyaları

1. Kuyrukta videoya tıklayın (veya işaretleyin).
2. **Altyazı ve bölümler** sekmesinde **Seçili içeriğe altyazı ekle…** düğmesine ya da satıra sağ tıklayıp aynı komuta basın.
3. Bir veya daha fazla `.srt`, `.vtt`, `.ass`, `.ssa` dosyası seçin. Dil dosya adından anlaşılır (`Film.tr.srt`, `film_eng.srt`); anlaşılmazsa Diller alanındaki ilk dil kullanılır.

Tamamlanmış videoya altyazı hemen eklenir; bekleyen videoya indirme bitince eklenir (Durum sütununda “1 yerel altyazı” görünür). Video ve ses yeniden kodlanmaz. MP4'te altyazı `mov_text`, MKV'de özgün biçim (ASS stilleriyle) olarak eklenir. Türkçe SRT dosyaları Windows-1254 kodlamasında olsa da karakterler doğru aktarılır. Ses dosyalarına (MP3 vb.) altyazı eklenmez.

Hız bağlantınıza, YouTube/CDN'e, işlemcinize ve diskinize bağlıdır. Sınırsız hız veya erişim kısıtlarını aşma garantisi verilmez. Özel, silinmiş, bölgeye kapalı veya erişim gerektiren içerikler indirilemeyebilir.

### Kuyruk araçları

- **Panodan ekle** geçerli YouTube bağlantısını kuyruğa ekler. Bağlantı alanında Enter da sıraya ekler. Liste odaktayken Ctrl+V panodan ekleme, Space seçim ve Enter dosyayı açma için kullanılabilir.
- **Ayarlar → Bağlantı ve kuyruk → Kopyalanan YouTube bağlantılarını sıraya ekle** isteğe bağlıdır ve başlangıçta kapalıdır.
- **Tümü / Bekleyen / Tamamlanan / Hatalar** filtreleri aramayla birlikte çalışır. **Seçim** menüsü toplu seçim işlemlerini içerir.
- **Sağ tık** dosyayı veya YouTube kaynağını açar ve kuyruktaki öğeyi kaldırır.
- Kapak önizlemeleri arka planda yüklenir; kapak alınamaması listeleme ve indirmeyi engellemez.

Arayüz düzeninde [HandBrake](https://github.com/HandBrake/HandBrake)'in ön ayar/sekme/kayıt çubuğu yaklaşımından, kuyrukta [MediaHuman](https://www.mediahuman.com/youtube-downloader/)'ın kullanım yaklaşımından esinlenildi. Bu projelerin kodu kullanılmamıştır; Tekniva YT Downloader bağımsız geliştirilen, GPL-3.0-or-later lisanslı bir projedir.

## Sık karşılaşılan sorunlar

| Sorun | Kontrol |
|---|---|
| Liste boş görünüyor | Aramayı ve filtreyi temizleyin, bağlantının desteklenen bir YouTube adresi olduğunu kontrol edin ve işlem kaydını açın. |
| HTTP 403 / 429 | Bir süre bekleyin, uygulamanın yeni sürümünü kontrol edin ve Otomatik modu deneyin. Altyazı açıksa kapatmayı deneyin (ek istek yapar). |
| MP4 eski cihazda/TV'de açılmıyor | **Video · 1080p H.264** ön ayarını kullanın. |
| H.264/H.265 dönüştürme yavaş | Kodlama hızını **Çok hızlı** yapın veya **Orijinal** kodeği seçin. |
| Altyazı eklenmedi | Seçilen dilde altyazı yoksa video altyazısız indirilir. Otomatik altyazıları da açın veya dil kodunu kontrol edin (tr, en, de…). |
| Kesit hatası | Zamanı `1:30` veya `0:01:30` biçiminde yazın; bitiş başlangıçtan sonra olmalıdır. |
| Node.js hazırlanamadı | İnternet bağlantısını ve uygulama klasörüne yazma iznini kontrol edip tekrar deneyin. Uygulamayı ZIP içinden açmayın. |
| Kapak oynatıcıda görünmüyor | Oynatıcı eski bilgiyi önbelleğe almış olabilir. Kaynağın küçük resim sağlaması gerekir. WAV kapak desteklemez. |
| Altyazı karakterleri bozuk | Dosya UTF-8 veya Windows-1254 olmalıdır; farklı kodlamadaysa UTF-8 olarak kaydedip yeniden ekleyin. |
| Güncelleme gelmiyor | Ayarlar → Dil ve görünüm → **Şimdi denetle**. İnternet bağlantısını ve uygulama klasörüne yazma iznini kontrol edin. |
| Daha önce indirilen dosya silindi | Aynı ayarlarla tekrar indirin; uygulama dosyanın gerçekten mevcut ve dolu olduğunu kontrol eder. |

## Kaynaktan çalıştırma

Windows'ta Python 3.13 ve Git kurulu olmalıdır. Node.js 22+ sistemde bulunabilir; bulunmazsa uygulama onayınızla yerel kopyayı hazırlar. Komutlar depo kökünde çalıştırılır:

```powershell
git clone https://github.com/Tekniva-AI/tekniva-yt-downloader.git
cd tekniva-yt-downloader
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe program/bootstrap_tools.py
.\.venv\Scripts\python.exe program/kanal_indirici.py
```

`bootstrap_tools.py` resmi aria2 1.37.0 Windows paketini indirir, sabit SHA-256 değerini doğrular ve gerekli aracı çıkarır. FFmpeg Python bağımlılığı ile gelir. Node.js için ilk işlem sırasında aynı onaylı uygulama içi kurulum kullanılır. İndirilen Node.js ZIP dosyası sabit SHA-256 ile doğrulanır; yalnızca çalıştırılabilir dosya ve lisans çıkarılır, npm veya sistem kurulum betikleri çalıştırılmaz. Resmi sürüm/checksum: https://nodejs.org/dist/v22.23.3/SHASUMS256.txt.

### Test ve paketleme

```powershell
.\.venv\Scripts\python.exe program/test_program.py
.\.venv\Scripts\python.exe program/test_profiles.py
.\.venv\Scripts\python.exe program/test_updates.py
.\.venv\Scripts\python.exe program/test_dependencies.py
.\.venv\Scripts\python.exe -m unittest discover -s program -p test_performance.py -v
.\.venv\Scripts\python.exe program/verify_theme.py
.\.venv\Scripts\python.exe program/kanal_indirici.py --screenshots docs/images
.\.venv\Scripts\python.exe program/build_release.py --rebuild
.\.venv\Scripts\python.exe program/package_release.py
```

Temel testler yerel HTTP sunucusu ve sentetik medya kullanır; YouTube'dan gerçek şarkı indirmez. Tema doğrulaması ve `--screenshots` görünür test pencereleri açar; ikincisi README görsellerini örnek kuyrukla yeniden üretir (kişisel dosya okumaz/yazmaz). `--rebuild` mevcut sürümü tekrar paketler; seçenek verilmezse patch sürümü artar. Sürümün tek kaynağı `program/translations.py` içindeki `VERSION` değeridir. Sürüm yayımlarken changelog ve README bağlantılarını da güncelleyin.

`program/translations.py` içindeki `VERSION` artırılıp `main`e gönderildiğinde GitHub Actions Windows EXE/ZIP'i derler, testleri çalıştırır ve release'i yayımlar; kurulu programlar bu release'i otomatik alır. `v0.3.0-beta` biçimindeki etiketle de derleme başlatılabilir. `release.yml` sürümü tag ile karşılaştırır, testleri çalıştırır ve temiz Windows ZIP/EXE/checksum dosyalarını **taslak release** olarak oluşturur. Maintainer test edip taslağı yayımlar. CI `main` push ve pull request'lerinde testleri çalıştırır.

Gerçek dağıtım doğrulaması için paketlemeden sonra `python program/test_portable_release.py` çalıştırın. Bu isteğe bağlı test internetten resmi Node.js'i indirir; sistem Node.js/FFmpeg'i görünmez yapan izole klasörlerde EXE ve ZIP kurulumunu, EJS/sertifika kaynaklarını, yerel HTTP indirmesini ve gerçek kapaklı MP3/MP4 hazırlamasını denetler. Ses testi üretilmiş kısa bir örnekte yeni tek geçişi eski üç geçişli MP3 yolu ile karşılaştırır; sonuç tüm cihazlarda aynı hız artışını garanti etmez. Release iş akışı bu kontrolü otomatik çalıştırır.

## Proje yapısı

```text
program/
  kanal_indirici.py   İndirme, adlandırma ve arka plan işlemleri
  profiles.py         Çıktı profilleri, ön ayarlar ve kesit zamanları
  media_processing.py Tek geçişli FFmpeg dönüştürme, kapak/etiket yazma
  tekniva_gui.py      Tkinter masaüstü arayüzü (ön ayar, sekmeler, kayıt çubuğu)
  screenshots.py      README ekran görüntüleri (örnek veriyle)
  updates.py          yt-dlp nightly ve program güncellemeleri
  translations.py    Yedi dil ve sürüm
  test_program.py    Yerel medya ve arayüz testleri
  test_profiles.py   Ön ayar, kodek, sessiz video, eşitleme, altyazı, kesit testleri
  test_updates.py    Otomatik güncelleme ve yerel altyazı testleri
  dependencies.py    Onaylı yerel Node.js kurulumu
  test_dependencies.py Kurulum, iptal ve doğrulama testleri
  bootstrap_tools.py Doğrulanmış aria2 hazırlığı
  build_release.py   PyInstaller Windows paketi
  package_release.py Temiz dağıtım ve SHA-256
docs/images/         Kişisel bilgi içermeyen tanıtım görselleri
.github/             CI, release ve katkı şablonları
```

## Topluluk ve katkı

Hata bildirmek veya özellik önermek için [Issues](https://github.com/Tekniva-AI/tekniva-yt-downloader/issues), soru ve fikirler için [Discussions](https://github.com/Tekniva-AI/tekniva-yt-downloader/discussions) kullanın. Kod, çeviri, dokümantasyon ve test katkıları kabul edilir. Depoyu fork edin, kendi branch'inizde commit yapın ve pull request açın. Ayrıntılar [CONTRIBUTING.md](CONTRIBUTING.md) içinde.

Güvenlik bildirimleri için [SECURITY.md](SECURITY.md), topluluk iletişimi için [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) okuyun. Kullanıcıları ilgilendiren her yayımlanan değişiklikte sürüm artırılır.

## Lisans ve bileşenler

Copyright © 2026 Tekniva. Proje **GPL-3.0-or-later** lisansı ile paylaşılır; tam metin [LICENSE](LICENSE) dosyasındadır. Paketlenen üçüncü taraf bileşenler kendi lisanslarına tabidir; lisans metinleri ve kaynak bağlantıları [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) ve `licenses/` içinde bulunur. YouTube/Google ile resmi bir bağlantısı yoktur. Yalnızca indirme hakkınız olan içeriklerde kullanın.

## English

**Tekniva YT Downloader** is an open-source Windows desktop app for selectively downloading YouTube and YouTube Music content. Version 0.2.0 introduces a [HandBrake](https://github.com/HandBrake/HandBrake)-style layout: a preset list plus **Summary / Video / Audio / Subtitles and chapters** tabs, and an always-visible **Save to** bar at the bottom of the window.

- **Video:** MP4 or MKV, resolution and 30/60 fps caps; Original (no re-encode), H.264 or H.265/HEVC with constant quality (RF) and encoder speed.
- **Audio:** remove the audio track completely (picture only) or normalize loudness (EBU R128).
- **Audio only:** MP3 (128–320 kbps), M4A and OPUS (original stream copy), FLAC and WAV, with embedded cover art and tags (except WAV).
- **Subtitles and chapters:** embed subtitles for chosen languages (optionally automatic captions) plus chapter markers; a missing subtitle never fails the video.
- **Range:** download only a section (start/end time).
- **Save bar:** destination folder, browse/open, *By type (Video / Music)* folders and *Artist - Title* file names. Optional channel/artist/playlist subfolders stay in Settings.
- Built-in presets (1080p H.264, 720p H.265, muted video, archive MKV, MP3 320, normalized MP3, M4A, FLAC) and your own saved presets.

Version 0.3.0 keeps yt-dlp on the **newest nightly automatically** (downloaded, SHA-256 checked and test-imported before use), updates the program itself from new GitHub releases (install button or on exit), and lets you attach **local subtitle files** (SRT/VTT/ASS) to queue items; they are embedded without re-encoding.

Queues, Turkish-aware search, sortable lists, filters, clipboard paste, seven interface languages and light/dark themes remain. Download the portable Windows x64 ZIP or single EXE from [Releases](https://github.com/Tekniva-AI/tekniva-yt-downloader/releases), extract it to a writable directory and launch `Tekniva YT Downloader.exe`. Python, curl_cffi, FFmpeg and aria2 are bundled; a missing Node.js runtime is installed into the app folder after consent and checksum verification. Settings, queue and resume data from 0.1.x are kept.

Source setup: Python 3.13, install `requirements-dev.txt`, run `program/bootstrap_tools.py`, then `program/kanal_indirici.py`. Tests: `python program/test_program.py`, `python program/test_profiles.py` and `python program/test_updates.py`. Bumping `VERSION` on `main` builds and publishes the release automatically. Build the current version: `python program/build_release.py --rebuild`, then `python program/package_release.py`.

Contributions are welcome through forks and pull requests. Network availability and download speed depend on YouTube; access restrictions cannot be guaranteed away. Re-encoding time depends on your CPU. MP3/FLAC conversion cannot improve source fidelity. Licensed under GPL-3.0-or-later; bundled components retain their own licenses. HandBrake and MediaHuman inspired the interface only; no code from them is used.
