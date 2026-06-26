# 🖼️ Image Watermark

Bir klasördeki tüm resimlere toplu olarak metin veya logo filigranı
(watermark) ekleyen araç. Fotoğrafçılar ve içerik üreticileri için
telif/marka koruması amaçlı.

## Özellikler

- ✍️ Metin filigranı (gölge/kontur efektiyle okunabilirlik artırılmış)
- 🖼️ Logo/imza filigranı (PNG şeffaflığı korunarak)
- 📍 5 konum seçeneği: dört köşe + merkez
- 🎚️ Ayarlanabilir saydamlık (opacity)
- 📐 Logo, resmin boyutuna göre otomatik ölçeklenir
- 🌍 Türkçe karakter desteği (sistem font tespiti)
- 📁 Klasördeki tüm resimleri tek seferde işleme

## Kurulum

```bash
pip install -r requirements.txt
```

## Kullanım

```bash
# Metin filigranı (sağ alt köşe, varsayılan)
python watermark.py ./fotograflar --text "© 2024 Adınız" --output ./damgali

# Ortada, düşük opaklıklı "ÖRNEK" filigranı
python watermark.py ./fotograflar --text "ÖRNEK" --position center --opacity 0.3 --output ./damgali

# Logo filigranı
python watermark.py ./fotograflar --logo logo.png --position bottom-right --output ./damgali

# Büyük font, sol üst köşe
python watermark.py ./fotograflar --text "DRAFT" --position top-left --font-size 60 --output ./damgali
```

| Parametre | Açıklama | Varsayılan |
|---|---|---|
| `--text` | Filigran metni | — |
| `--logo` | Filigran logosu (PNG önerilir) | — |
| `--position` | `top-left`, `top-right`, `bottom-left`, `bottom-right`, `center` | `bottom-right` |
| `--opacity` | Saydamlık (0.0-1.0) | 0.5 |
| `--font-size` | Metin filigranı font boyutu | 36 |
| `--logo-scale` | Logo genişliğinin resme oranı | 0.15 |

`--text` veya `--logo`'dan biri zorunludur.

## Lisans

MIT


---

> Made in [discord.gg/codeshare](https://discord.gg/codeshare) · [astra-dev.com.tr](https://astra-dev.com.tr)
