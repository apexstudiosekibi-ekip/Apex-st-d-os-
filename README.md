# APK Decompiler Prototype

Bu depo, yüklenen .apk dosyalarını izolasyon içinde Jadx kullanarak tersine mühendislik (decompile) yapan basit bir prototip içerir. Sonuçlar kaynak olarak zip halinde indirilebilir.

Özellikler
- FastAPI backend: /upload endpoint'i (multipart/form-data) ile .apk kabul eder
- Jadx CLI Docker imajı ile izolasyonlu decompile
- Çıktı zip olarak indirme

Önemli NOTLAR (OKU)
- Yasal sorumluluk: Bu aracı yalnızca izinli olduğunuz APK'lar için kullanın. Tersine mühendislik bazı durumlarda yasal kısıtlamalara tabi olabilir.
- Güvenlik: APK'lar kötü amaçlı olabilir. Bu prototip temel izolasyon sağlar ancak prod için daha sıkı önlemler (sandbox, AV taraması, job queue, rate limits, auth) gereklidir.

Nasıl çalıştırılır (yerel)
1) Jadx CLI jar dosyasını indir: https://github.com/skylot/jadx/releases -> uygun "jadx-cli-<vers>.jar" dosyasını indirin ve proje köküne "jadx-cli.jar" adıyla koyun.
2) Jadx Docker imajını oluşturun:
   docker build -t my-jadx-image -f Dockerfile.jadx .

3) Sanal ortam oluşturup bağımlılıkları kurun ve backend'i çalıştırın:
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   python -m app.main

4) Tarayıcıdan index.html açarak ya da curl ile test:
   curl -F "apk=@/path/to/app.apk" http://localhost:8000/upload --output result.zip

Alternatif: docker-compose kullanarak backend'i container içinde çalıştırabilirsiniz (uyarı: socket bağlamak güvenlik riski):
   docker-compose up --build

Geliştirme/Üretim önerileri
- İşleri asenkron kuyruğa alın (Redis + worker)
- Konteyner sınırlarını (CPU, RAM, timeouts) sıkılaştırın, network izole edin
- Antivirüs taraması (ClamAV) ekleyin
- Kimlik doğrulama, rate-limiting ve sonuçların saklanma süresi politikası ekleyin

LICENSE
Lütfen bu projeyi kullanmadan önce lisans ve yasal gereksinimleri değerlendirin.
