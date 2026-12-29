#!/usr/bin/env python3
"""给透明主体叠加中文表情文字，输出带文字静态帧。

文字样式可配置（pack.json -> text 字段）：
  scheme: "black_white"（默认，黑字 + 白描边，常规表情包风格）
          "red_gold"（红填充 + 金描边，喜庆款，仅按需启用）
  font:   字体文件路径；留空按 fallback 列表自动选可用中文字体。

配字可含换行（\n）；超宽时自动缩字号，多行底部居中排布。

用法：
  python3 add_text.py <主体> <输出帧> <文字> [scheme] [font_path]
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

FONT_FALLBACKS = [
    "/opt/vm/preinstall/npm-global/lib/node_modules/@larksuite/whiteboard-cli/dist/fonts/NotoSansSC-Bold.ttf",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
]

SCHEMES = {
    "black_white": {"fill": (26, 26, 26, 255), "outline": (255, 255, 255, 255), "outline_ratio": 0.11},
    "red_gold": {"fill": (216, 30, 6, 255), "outline": (245, 197, 66, 255), "outline_ratio": 0.08},
}

PAD_RATIO = 0.08  # 左右留白占画布比例


def pick_font(font_path, size):
    candidates = [font_path] if font_path else []
    candidates += FONT_FALLBACKS
    for p in candidates:
        if p and os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()


def _fit_font(draw, lines, text, font_path, canvas, max_ratio=0.095):
    """从大到小缩字号，直到最长一行不超出画布宽度。"""
    size = int(canvas * max_ratio)
    while size >= 12:
        font = pick_font(font_path, size)
        widest = max(draw.textbbox((0, 0), ln, font=font)[2] for ln in lines)
        if widest <= canvas * (1 - 2 * PAD_RATIO):
            return font, size
        size -= 2
    return pick_font(font_path, 12), 12


def add_text(src, dst, text, scheme="black_white", font_path=None, canvas=1536):
    style = SCHEMES.get(scheme, SCHEMES["black_white"])
    im = Image.open(src).convert("RGBA")
    side = max(im.size)
    sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    sq.paste(im, ((side - im.width) // 2, (side - im.height) // 2), im)
    im = sq.resize((canvas, canvas), Image.Resampling.LANCZOS)
    d = ImageDraw.Draw(im)

    lines = text.split("\n")
    font, font_size = _fit_font(d, lines, text, font_path, canvas)
    outline = max(2, int(font_size * style["outline_ratio"]))

    # 逐行量高，整体在底部留 7% 边距
    line_h = [d.textbbox((0, 0), ln, font=font)[3] for ln in lines]
    total_h = sum(line_h) + int(font_size * 0.15) * (len(lines) - 1)
    y = canvas - total_h - int(canvas * 0.07)

    for ln, lh in zip(lines, line_h):
        bbox = d.textbbox((0, 0), ln, font=font)
        tw = bbox[2] - bbox[0]
        x = (canvas - tw) // 2
        for ox in range(-outline, outline + 1):
            for oy in range(-outline, outline + 1):
                if ox * ox + oy * oy <= outline * outline:
                    d.text((x + ox, y + oy), ln, font=font, fill=style["outline"])
        d.text((x, y), ln, font=font, fill=style["fill"])
        y += lh + int(font_size * 0.15)

    im.save(dst)
    print("OK", dst, f"scheme={scheme} lines={len(lines)} size={font_size}")


if __name__ == "__main__":
    scheme = sys.argv[4] if len(sys.argv) > 4 else "black_white"
    font_path = sys.argv[5] if len(sys.argv) > 5 else None
    add_text(sys.argv[1], sys.argv[2], sys.argv[3], scheme, font_path)
