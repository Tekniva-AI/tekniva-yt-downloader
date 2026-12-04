# Tekniva YT Downloader

- Her kullanıcıya teslim edilen güncellemede sürüm numarasını artır. Küçük düzeltmelerde patch sürümünü artır; beta etiketi devam etsin.
- Sürümün tek kaynağı `program/translations.py` içindeki `VERSION` değeridir. Arayüz, Windows dosya özellikleri ve kullanım belgesi aynı sürümü göstermelidir.
- Yayın: `VERSION` artırılıp `main`e gönderildiğinde `release.yml` EXE/ZIP'i derler ve release'i yayımlar; kurulu programlar `program/updates.py` ile bu release'e kendiliğinden güncellenir. yt-dlp derlemede ve çalışırken her zaman en yeni nightly sürümdür; `requirements.txt` içindeki sabit sürüm yalnızca CI testleri içindir.
- `python program/build_release.py` yeni patch sürümü oluşturur. Aynı güncellemenin test veya paket onarımı için `--rebuild` kullan; bu işlem sürümü tekrar artırmaz.
- İndirilen klasörlere yardımcı JSON/TXT dosyası yazma; kayıtlar program klasöründe tutulur.
- İndirme klasörü ve kanal/sanatçı/oynatma listesi alt klasörü tercihleri Ayarlar menüsünde kalmalıdır. Kayıt yeri ayrıca ana pencerenin altındaki kayıt çubuğunda her zaman görünür (HandBrake düzeni). Varsayılan kayıt düzeni doğrudan seçilen klasördür.
- Çıktı ayarları `program/profiles.py` içindedir; dilden bağımsız değerler kullanılır. Yeni seçenek eklerken `clean_profile`, `variant_key`, ön ayarlar ve yedi dil birlikte güncellenir.
