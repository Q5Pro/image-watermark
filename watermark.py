"""
Image Watermark
=================
Bir klasördeki tüm resimlere toplu olarak metin veya logo filigranı
(watermark) ekleyen araç. Fotoğrafçılar, içerik üreticileri için
telif/marka koruması amaçlı.

Kullanım:
    python watermark.py ./fotograflar --text "© 2024 Adınız" --output ./damgali
    python watermark.py ./fotograflar --text "ÖRNEK" --position center --opacity 0.3 --output ./damgali
    python watermark.py ./fotograflar --logo logo.png --position bottom-right --output ./damgali
"""

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg"}

POSITIONS = ["top-left", "top-right", "bottom-left", "bottom-right", "center"]


def find_images(directory: Path) -> list:
    return [
        p for p in directory.iterdir()
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
    ]


def get_font(size: int):
    """Sistemde bulunabilecek bir TrueType font dener, bulamazsa
    Pillow'un yerleşik (boyutu sabit) fontuna düşer."""
    font_candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "C:\\Windows\\Fonts\\arial.ttf",
    ]
    for path in font_candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def calculate_position(position: str, img_size: tuple, element_size: tuple, margin: int) -> tuple:
    img_w, img_h = img_size
    elem_w, elem_h = element_size

    positions = {
        "top-left": (margin, margin),
        "top-right": (img_w - elem_w - margin, margin),
        "bottom-left": (margin, img_h - elem_h - margin),
        "bottom-right": (img_w - elem_w - margin, img_h - elem_h - margin),
        "center": ((img_w - elem_w) // 2, (img_h - elem_h) // 2),
    }
    return positions[position]


def add_text_watermark(image: Image.Image, text: str, position: str, opacity: float, font_size: int) -> Image.Image:
    image = image.convert("RGBA")
    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    font = get_font(font_size)
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w, text_h = bbox[2] - bbox[0], bbox[3] - bbox[1]

    margin = max(10, font_size // 3)
    x, y = calculate_position(position, image.size, (text_w, text_h), margin)

    alpha = int(255 * opacity)

    # Okunabilirliği artırmak için ince bir gölge/kontur efekti
    shadow_alpha = int(alpha * 0.6)
    draw.text((x + 2, y + 2), text, font=font, fill=(0, 0, 0, shadow_alpha))
    draw.text((x, y), text, font=font, fill=(255, 255, 255, alpha))

    return Image.alpha_composite(image, overlay)


def add_logo_watermark(image: Image.Image, logo_path: str, position: str, opacity: float, scale: float) -> Image.Image:
    image = image.convert("RGBA")
    logo = Image.open(logo_path).convert("RGBA")

    # Logoyu, ana resmin belirli bir oranına göre yeniden boyutlandır
    target_width = int(image.width * scale)
    ratio = target_width / logo.width
    target_height = int(logo.height * ratio)
    logo = logo.resize((target_width, target_height), Image.LANCZOS)

    if opacity < 1.0:
        alpha = logo.split()[3]
        alpha = alpha.point(lambda p: int(p * opacity))
        logo.putalpha(alpha)

    margin = max(10, image.width // 40)
    x, y = calculate_position(position, image.size, logo.size, margin)

    result = image.copy()
    result.paste(logo, (x, y), logo)
    return result


def process_images(input_dir: Path, output_dir: Path, args):
    images = find_images(input_dir)
    if not images:
        print(f"'{input_dir}' içinde resim bulunamadı.")
        return

    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"{len(images)} resim işleniyor...\n")

    for path in images:
        try:
            image = Image.open(path)

            if args.logo:
                watermarked = add_logo_watermark(image, args.logo, args.position, args.opacity, args.logo_scale)
            else:
                watermarked = add_text_watermark(image, args.text, args.position, args.opacity, args.font_size)

            output_path = output_dir / path.name
            # JPEG, RGBA desteklemediğinden gerekirse RGB'ye çevir
            if path.suffix.lower() in (".jpg", ".jpeg"):
                watermarked = watermarked.convert("RGB")

            watermarked.save(output_path, quality=92)
            print(f"  ✓ {path.name}")
        except Exception as e:
            print(f"  ✗ {path.name}: {e}")

    print(f"\nTamamlandı. Çıktılar: '{output_dir}'")


def main():
    parser = argparse.ArgumentParser(description="Toplu resim filigran (watermark) ekleme aracı")
    parser.add_argument("input_dir", help="Resimlerin bulunduğu klasör")
    parser.add_argument("--output", required=True, help="Çıktı klasörü")
    parser.add_argument("--text", help="Filigran metni (logo kullanılmıyorsa zorunlu)")
    parser.add_argument("--logo", help="Filigran olarak kullanılacak logo dosyası (PNG önerilir, şeffaflık desteklenir)")
    parser.add_argument("--position", choices=POSITIONS, default="bottom-right", help="Filigran konumu")
    parser.add_argument("--opacity", type=float, default=0.5, help="Saydamlık (0.0-1.0, varsayılan: 0.5)")
    parser.add_argument("--font-size", type=int, default=36, help="Metin filigranı font boyutu")
    parser.add_argument("--logo-scale", type=float, default=0.15, help="Logo genişliğinin resme oranı (varsayılan: 0.15)")
    args = parser.parse_args()

    if not args.text and not args.logo:
        print("Hata: --text veya --logo belirtmelisiniz.")
        sys.exit(1)

    input_dir = Path(args.input_dir)
    if not input_dir.is_dir():
        print(f"Hata: '{args.input_dir}' bir klasör değil.")
        sys.exit(1)

    process_images(input_dir, Path(args.output), args)


if __name__ == "__main__":
    main()
