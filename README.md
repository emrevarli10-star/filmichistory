# filmichistory

Biraz sinema, biraz tarih. filmichistory blogunun ve bülten sayfalarının kaynağı.

## Nasıl çalışır

- `content/posts/` içindeki her `.md` dosyası bir yazı. Üstteki `---` bloğunda başlık, tarih, kategori, kapak görseli ve kısa özet var.
- Bir yazının üst bloğunda `draft: true` varsa yazı yayına girmez. Onaylanınca bu satır silinir.
- `content/tarihte-bugun.json` kısa "Tarihte bugün" notları.
- `static/` stil dosyası ve görseller.
- `site.json` site adı, kategoriler, Kit form numarası ve alan adı.
- `build.py` bunlardan sayfaları üretir. Tarihi gelmemiş yazılar gizli kalır.

Her `main` güncellemesinde ve her gece 00:05'te (İstanbul) GitHub Actions siteyi yeniden oluşturup GitHub Pages'te yayınlar.

Yerelde önizleme: `pip install markdown && python3 build.py --all`, sonra `docs/index.html` dosyasını aç.
