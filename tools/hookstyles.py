"""Hook looks beyond black-on-white. render(text, path, style, size=60, max_w=880) -> (w, h)
styles: yb (yellow text / black box), wb (white / black box), red (white / red box), outline (white text, thick black
outline, no box), youtline (yellow text, black outline, no box), news (white box + red 'عاجل' tag), sticker (white box,
black border, tilted, shadow), gold (hookgold: yellow quoted, no Latin). '|' forces the line break (max 2 lines)."""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hookimg import render as box, FONT

Y = (255, 214, 0, 255); K = (0, 0, 0, 255); W_ = (255, 255, 255, 255); R = (214, 32, 40, 255)


def _outline(src, dst, px, color=K, shadow=True):
    im = Image.open(src).convert("RGBA")
    pad = px + 12
    big = Image.new("RGBA", (im.width, im.height + 2 * pad), (0, 0, 0, 0)); big.alpha_composite(im, (0, pad))
    a = big.getchannel("A").point(lambda v: 255 if v > 60 else 0)
    ring = a.filter(ImageFilter.MaxFilter(2 * px + 1))
    out = Image.new("RGBA", big.size, (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", big.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 150), (0, 0), ring)
        out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)), (0, 0))
    edge = Image.new("RGBA", big.size, (0, 0, 0, 0)); edge.paste(color, (0, 0), ring)
    out.alpha_composite(edge); out.alpha_composite(big)
    out = out.crop((0, max(0, out.getbbox()[1] - 4), out.width, min(out.height, out.getbbox()[3] + 4)))
    out.save(dst)
    return out.size


def render(text, path, style="yb", size=60, max_w=880, gap=-24):
    kw = dict(size=size, max_w=max_w, single=True, gap=gap)
    if style == "yb": return box(text, path, fg=Y, bg=(12, 12, 12, 255), **kw)
    if style == "wb": return box(text, path, fg=W_, bg=(12, 12, 12, 255), **kw)
    if style == "red": return box(text, path, fg=W_, bg=R, **kw)
    if style in ("outline", "youtline"):
        box(text, path, fg=W_ if style == "outline" else Y, bg=(0, 0, 0, 0), size=size + 6, max_w=max_w, single=True, gap=gap - 6)
        return _outline(path, path, 7)
    if style == "gold":
        from hookgold import render as gold
        return gold(text, path, size=size + 10, max_w=max_w - 80)
    if style == "news":
        w, h = box(text, path, **kw)
        im = Image.open(path).convert("RGBA")
        bb = im.getbbox()
        f = ImageFont.truetype(FONT, int(size * 0.62), layout_engine=ImageFont.Layout.RAQM)
        tag = "عاجل 🚨"[:4]
        tw = int(f.getlength(tag, direction="rtl")) + 36; th = int(size * 0.62 * 1.55)
        out = Image.new("RGBA", (im.width, im.height + th - 14), (0, 0, 0, 0))
        out.alpha_composite(im, (0, th - 14))
        d = ImageDraw.Draw(out)
        x1 = bb[2] - 10; x0 = x1 - tw
        d.rounded_rectangle((x0, 0, x1, th), radius=12, fill=R)
        d.text(((x0 + x1) // 2, th // 2 + 2), tag, font=f, fill=W_, anchor="mm", direction="rtl")
        out.save(path); return out.size
    if style == "sticker":
        w, h = box(text, path, **kw)
        im = Image.open(path).convert("RGBA"); bb = im.getbbox()
        card = im.crop(bb)
        bord = Image.new("RGBA", (card.width + 12, card.height + 12), (0, 0, 0, 0))
        ImageDraw.Draw(bord).rounded_rectangle((0, 0, bord.width - 1, bord.height - 1), radius=26, fill=K)
        bord.alpha_composite(card, (6, 6))
        rot = bord.rotate(2.5, expand=True, resample=Image.BICUBIC)
        out = Image.new("RGBA", (im.width, rot.height + 30), (0, 0, 0, 0))
        sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); x = (im.width - rot.width) // 2
        sh.paste((0, 0, 0, 170), (x + 8, 20), rot.getchannel("A"))
        out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8))); out.alpha_composite(rot, (x, 8))
        out.save(path); return out.size
    raise ValueError(style)


if __name__ == "__main__":
    print(render(sys.argv[1], sys.argv[2], sys.argv[3]))
