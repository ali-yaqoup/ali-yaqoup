"""Build the v2 profile artwork: animated SVG hero/footer and PNG project cards."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "v2"
OUT.mkdir(parents=True, exist_ok=True)
SHOTS = Path(sys.argv[1])

F = "C:/Windows/Fonts/"
SANS, BOLD, SEMI, MONO = F + "segoeui.ttf", F + "segoeuib.ttf", F + "seguisb.ttf", F + "CascadiaMono.ttf"
def fnt(p, s): return ImageFont.truetype(p, s)

BG, PANEL, LINE = (11, 15, 23), (17, 22, 33), (38, 45, 61)
INK, MUTED = (236, 240, 247), (146, 156, 176)
BLUE, VIOLET = (99, 132, 255), (139, 92, 246)

S = 2  # supersample
W, H = 1000, 830


def grad(size, a, b, horizontal=False):
    w, h = size
    g = Image.new("RGB", (w, h))
    px = g.load()
    for i in range(w if horizontal else h):
        t = i / ((w if horizontal else h) - 1)
        c = tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3))
        if horizontal:
            for y in range(h): px[i, y] = c
        else:
            for x in range(w): px[x, i] = c
    return g


def rmask(size, r):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), r, fill=255)
    return m


def glow(img, xy, r, color, alpha=90):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse((xy[0] - r, xy[1] - r, xy[0] + r, xy[1] + r), fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(r // 2))
    img.alpha_composite(layer)


def cover(kind, accent):
    """Abstract product preview for projects without a public live site."""
    w, h = 952 * S, 500 * S
    im = grad((w, h), (16, 21, 34), (10, 13, 21)).convert("RGBA")
    glow(im, (int(w * .8), int(h * .2)), 260 * S, accent, 70)
    d = ImageDraw.Draw(im)
    a = accent
    if kind == "dash":
        d.rounded_rectangle((40*S, 40*S, 220*S, 460*S), 14*S, fill=(22, 28, 42))
        for i in range(6):
            d.rounded_rectangle((64*S, (80+i*52)*S, (64+120-(i%3)*24)*S, (96+i*52)*S), 6*S,
                                fill=a if i == 1 else (44, 52, 70))
        for i in range(3):
            x = (250 + i*226)*S
            d.rounded_rectangle((x, 40*S, x+206*S, 150*S), 14*S, fill=(22, 28, 42))
            d.rounded_rectangle((x+20*S, 66*S, x+110*S, 78*S), 5*S, fill=(60, 68, 88))
            d.rounded_rectangle((x+20*S, 96*S, x+(150-i*30)*S, 124*S), 6*S, fill=a if i == 0 else (200, 208, 224))
        d.rounded_rectangle((250*S, 172*S, 912*S, 460*S), 14*S, fill=(22, 28, 42))
        bars = [38, 62, 48, 80, 66, 92, 74, 110, 96, 128, 118, 150]
        for i, v in enumerate(bars):
            x = (286 + i*51)*S
            d.rounded_rectangle((x, (430-v*1.6)*S, x+30*S, 430*S), 6*S, fill=a if i >= 9 else (52, 62, 84))
    else:  # book
        cx, cy = w // 2, h // 2 + 10*S
        for side in (-1, 1):
            pts = [(cx, cy-170*S), (cx+side*330*S, cy-200*S), (cx+side*330*S, cy+170*S), (cx, cy+190*S)]
            d.polygon(pts, fill=(236, 232, 222) if side < 0 else (246, 243, 236))
            for i in range(7):
                if side > 0 and i < 3: continue
                y = cy - 130*S + i*40*S
                d.line((cx+side*40*S, y, cx+side*(280-(i%3)*40)*S, y-12*S), fill=(190, 184, 170), width=5*S)
        d.line((cx, cy-170*S, cx, cy+190*S), fill=(150, 140, 120), width=4*S)
        d.rounded_rectangle((cx+50*S, cy-160*S, cx+280*S, cy-30*S), 10*S, fill=a)
        d.ellipse((cx+140*S, cy-135*S, cx+190*S, cy-85*S), fill=(255, 236, 200))
        d.pieslice((cx+110*S, cy-80*S, cx+220*S, cy+10*S), 180, 360, fill=(255, 236, 200))
    return im.resize((952, 500), Image.LANCZOS)


def shot(name):
    im = Image.open(SHOTS / name).convert("RGB")
    im = im.resize((952, int(952 * im.height / im.width)), Image.LANCZOS)
    return im.crop((0, 0, 952, 500))


def card(fname, img, tag, title, blurb, stack, url, accent):
    c = Image.new("RGBA", (W*S, H*S), (0, 0, 0, 0))
    base = Image.new("RGBA", (W*S, H*S), PANEL + (255,))
    glow(base, (W*S, 0), 320*S, accent, 45)
    c.paste(base, (0, 0), rmask((W*S, H*S), 28*S))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, W*S-1, H*S-1), 28*S, outline=LINE, width=2*S)
    # browser frame
    x0, y0 = 24*S, 24*S
    d.rounded_rectangle((x0, y0, x0+952*S, y0+544*S), 16*S, fill=(24, 30, 44))
    for i, col in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]):
        d.ellipse((x0+18*S+i*22*S, y0+15*S, x0+30*S+i*22*S, y0+27*S), fill=col)
    d.rounded_rectangle((x0+100*S, y0+9*S, x0+600*S, y0+33*S), 12*S, fill=(14, 18, 28))
    d.text((x0+118*S, y0+12*S), url, font=fnt(MONO, 13*S), fill=MUTED)
    big = img.resize((952*S, 500*S), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", big.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, -20*S, 952*S, 500*S-1), 16*S, fill=255)
    c.paste(big, (x0, y0+44*S), m)
    # text
    ty = 590*S
    d.rounded_rectangle((40*S, ty, 40*S + int(d.textlength(tag, font=fnt(SEMI, 20*S))) + 32*S, ty+38*S), 19*S,
                        fill=tuple(int(v*.22) for v in accent))
    d.text((56*S, ty+5*S), tag, font=fnt(SEMI, 20*S), fill=tuple(min(255, int(v*1.25)) for v in accent))
    d.text((40*S, ty+46*S), title, font=fnt(BOLD, 50*S), fill=INK)
    d.text((40*S, ty+116*S), blurb, font=fnt(SANS, 27*S), fill=MUTED)
    x = 40*S
    for s in stack:
        tw = int(d.textlength(s, font=fnt(MONO, 19*S)))
        d.rounded_rectangle((x, ty+168*S, x+tw+28*S, ty+206*S), 8*S, outline=LINE, width=2*S, fill=(22, 28, 42))
        d.text((x+14*S, ty+174*S), s, font=fnt(MONO, 19*S), fill=(200, 208, 224))
        x += tw + 40*S
    c.resize((W, H), Image.LANCZOS).save(OUT / fname, optimize=True)


cards = [
    ("fatekit.png", shot("fatekit.png"), "E-commerce · Live", "FATEKIT",
     "Arabic RTL beauty store with a full admin dashboard.", ["Next.js", "Prisma", "PostgreSQL"], "nameer-beauty.vercel.app", (236, 72, 153)),
    ("portfolio.png", shot("portfolio.png"), "Portfolio · Live", "Ali Yaqoub — Portfolio",
     "3D personal site with scroll motion and a glass UI.", ["React", "Three.js", "GSAP"], "ali-yaqoup.github.io/Ali-Portfolio", BLUE),
    ("ecoswap.png", shot("ecoswap.png"), "Microfrontend · Live", "EcoSwap Cart",
     "Cart, address, and checkout module for a marketplace.", ["Vue 3", "Vuetify", "Pinia"], "ecoswap-cart-checkout-vue.netlify.app", (34, 197, 94)),
    ("thp.png", cover("dash", VIOLET), "Platform", "THP Hiring Platform",
     "Talent marketplace with bidding, auth, and analytics.", ["Angular", "Laravel", "Chart.js"], "github.com/ali-yaqoup/thp-hiring-platform-web", VIOLET),
    ("stockflow.png", cover("dash", (14, 165, 233)), "SaaS", "StockFlow",
     "Arabic-first inventory, POS, expenses, and reports.", ["React", "Firebase", "Express"], "github.com/ali-yaqoup/landing-page", (14, 165, 233)),
    ("graduation.png", cover("book", (245, 158, 11)), "Product", "Graduate Book",
     "Shareable digital graduation book with page-turn motion.", ["Next.js", "Three.js", "GSAP"], "github.com/ali-yaqoup/Graduation-Book", (245, 158, 11)),
]
for c_ in cards:
    card(*c_)

FONT = "'Segoe UI', -apple-system, BlinkMacSystemFont, Inter, Helvetica, Arial, sans-serif"
MONOF = "'Cascadia Code', 'SF Mono', Menlo, Consolas, monospace"

term = [
    ('<tspan fill="#7c8db5">$</tspan> whoami', 0),
    ('name     <tspan fill="#a5b4fc">"Ali Yaqoub"</tspan>', 1),
    ('role     <tspan fill="#a5b4fc">"Full-Stack Developer"</tspan>', 2),
    ('focus    <tspan fill="#a5b4fc">"Arabic RTL products"</tspan>', 3),
    ('stack    <tspan fill="#a5b4fc">"Next.js · TypeScript · Laravel"</tspan>', 4),
    ('status   <tspan fill="#4ade80">"open to work"</tspan>', 5),
]
tl = "\n".join(
    f'<text x="0" y="{i*30}" opacity="0">{t}<animate attributeName="opacity" from="0" to="1" begin="{0.6+k*0.45}s" dur="0.3s" fill="freeze"/></text>'
    for i, (t, k) in enumerate(term))

hero = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="440" viewBox="0 0 1200 440">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1220"/><stop offset="1" stop-color="#090c14"/></linearGradient>
<linearGradient id="tx" x1="0" x2="1"><stop offset="0" stop-color="#8ea6ff"/><stop offset="1" stop-color="#b794f6"/></linearGradient>
<radialGradient id="o1"><stop offset="0" stop-color="#6384ff" stop-opacity=".55"/><stop offset="1" stop-color="#6384ff" stop-opacity="0"/></radialGradient>
<radialGradient id="o2"><stop offset="0" stop-color="#8b5cf6" stop-opacity=".45"/><stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></radialGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#ffffff" stroke-opacity=".035"/></pattern>
<clipPath id="clip"><rect width="1200" height="440" rx="24"/></clipPath>
</defs>
<g clip-path="url(#clip)">
<rect width="1200" height="440" fill="url(#bg)"/>
<rect width="1200" height="440" fill="url(#grid)"/>
<circle cx="980" cy="60" r="300" fill="url(#o1)"><animate attributeName="cx" values="980;900;980" dur="14s" repeatCount="indefinite"/></circle>
<circle cx="760" cy="430" r="260" fill="url(#o2)"><animate attributeName="cy" values="430;380;430" dur="11s" repeatCount="indefinite"/></circle>
</g>
<rect x=".5" y=".5" width="1199" height="439" rx="24" fill="none" stroke="#262d3d"/>
<g font-family="{FONT}">
<g transform="translate(64 92)">
<rect width="292" height="34" rx="17" fill="#10291c" stroke="#1f5135"/>
<circle cx="20" cy="17" r="5" fill="#4ade80"><animate attributeName="opacity" values="1;.35;1" dur="2s" repeatCount="indefinite"/></circle>
<text x="34" y="22" font-size="14" fill="#86efac" font-weight="600">Open to internships &amp; freelance</text>
</g>
<text x="62" y="210" font-size="68" font-weight="700" fill="#eef2f8" letter-spacing="-1.5">Ali Yaqoub</text>
<text x="64" y="258" font-size="26" font-weight="600" fill="url(#tx)">Full-Stack Developer · Arabic RTL product builder</text>
<text x="64" y="304" font-size="17" fill="#929cb0">I take products from Figma to production — typed interfaces,</text>
<text x="64" y="330" font-size="17" fill="#929cb0">accessible UI, and the APIs behind them.</text>
<text x="64" y="384" font-size="14" fill="#6b7590">An-Najah National University  ·  Palestine</text>
</g>
<g transform="translate(690 92)">
<rect width="446" height="258" rx="16" fill="#0f1422" fill-opacity=".92" stroke="#2a3246"/>
<circle cx="22" cy="22" r="6" fill="#ff5f57"/><circle cx="42" cy="22" r="6" fill="#febc2e"/><circle cx="62" cy="22" r="6" fill="#28c840"/>
<text x="223" y="27" text-anchor="middle" font-family="{MONOF}" font-size="12" fill="#5d6782">~/ali-yaqoup</text>
<line x1="0" y1="44" x2="446" y2="44" stroke="#222a3c"/>
<g transform="translate(26 82)" font-family="{MONOF}" font-size="15" fill="#d5dbe8">
{tl}
<rect x="0" y="168" width="9" height="18" fill="#8ea6ff"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>
</g>
</g>
</svg>'''
(OUT / "hero.svg").write_text(hero, encoding="utf-8")

footer = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="200" viewBox="0 0 1200 200">
<defs>
<linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#18205a"/><stop offset=".55" stop-color="#2b1a5e"/><stop offset="1" stop-color="#0f1422"/></linearGradient>
<linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="c"><rect width="1200" height="200" rx="24"/></clipPath>
</defs>
<g clip-path="url(#c)">
<rect width="1200" height="200" fill="url(#g)"/>
<rect x="-400" width="400" height="200" fill="url(#sh)"><animate attributeName="x" values="-400;1200" dur="6s" repeatCount="indefinite"/></rect>
</g>
<rect x=".5" y=".5" width="1199" height="199" rx="24" fill="none" stroke="#343c5a"/>
<g font-family="{FONT}">
<text x="64" y="92" font-size="38" font-weight="700" fill="#eef2f8">Have a product in mind?</text>
<text x="64" y="132" font-size="18" fill="#b3bdd6">Open to internships, freelance work, and collaboration.</text>
<rect x="900" y="72" width="236" height="56" rx="28" fill="#eef2f8"/>
<text x="1018" y="107" text-anchor="middle" font-size="18" font-weight="700" fill="#141a2e">Get in touch  →</text>
</g>
</svg>'''
(OUT / "footer.svg").write_text(footer, encoding="utf-8")
print("built", sorted(p.name for p in OUT.iterdir()))
