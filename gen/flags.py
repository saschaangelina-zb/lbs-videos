import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def hexc(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------- flags
def flag_img(code, S):
    im = Image.new("RGB", (S, S), "white"); d = ImageDraw.Draw(im)

    def hstripes(cols, weights=None):
        weights = weights or [1] * len(cols); t = sum(weights); y = 0
        for c, w in zip(cols, weights):
            h = S * w / t; d.rectangle([0, y, S, y + h + 1], fill=hexc(c)); y += h

    def vstripes(cols):
        n = len(cols)
        for i, c in enumerate(cols):
            d.rectangle([S * i / n, 0, S * (i + 1) / n + 1, S], fill=hexc(c))

    def nordic(bg, cross):
        d.rectangle([0, 0, S, S], fill=hexc(bg))
        d.rectangle([S * .30, 0, S * .46, S], fill=hexc(cross))
        d.rectangle([0, S * .42, S, S * .58], fill=hexc(cross))

    def star(cx, cy, ro, ri, col, n=5, rot=-90):
        pts = []
        for k_ in range(2 * n):
            rr_ = ro if k_ % 2 == 0 else ri; a_ = math.radians(rot) + k_ * math.pi / n
            pts.append((cx + rr_ * math.cos(a_), cy + rr_ * math.sin(a_)))
        d.polygon(pts, fill=col)

    if code == "SUI":
        d.rectangle([0, 0, S, S], fill=hexc("DA291C"))
        d.rectangle([S * .40, S * .20, S * .60, S * .80], fill="white")
        d.rectangle([S * .20, S * .40, S * .80, S * .60], fill="white")
    elif code == "GER": hstripes(["000000", "DD0000", "FFCE00"])
    elif code == "FRA": vstripes(["0055A4", "FFFFFF", "EF4135"])
    elif code == "ITA": vstripes(["009246", "FFFFFF", "CE2B37"])
    elif code == "MEX":
        vstripes(["006847", "FFFFFF", "CE1126"])
        d.ellipse([S * .40, S * .40, S * .60, S * .60], fill=hexc("8C5A2B"))
        d.ellipse([S * .44, S * .44, S * .56, S * .56], fill=hexc("C9A227"))
        d.arc([S * .37, S * .42, S * .63, S * .66], 20, 160, fill=hexc("2E7D32"), width=max(2, S // 40))
    elif code == "AUT": hstripes(["ED2939", "FFFFFF", "ED2939"])
    elif code == "NED": hstripes(["AE1C28", "FFFFFF", "21468B"])
    elif code == "BEL": vstripes(["000000", "FDDA24", "EF3340"])
    elif code == "IRL": vstripes(["169B62", "FFFFFF", "FF883E"])
    elif code == "POL": hstripes(["FFFFFF", "DC143C"])
    elif code == "UKR": hstripes(["0057B7", "FFD700"])
    elif code == "SWE": nordic("006AA7", "FECC00")
    elif code == "DEN": nordic("C8102E", "FFFFFF")
    elif code == "FIN": nordic("FFFFFF", "002F6C")
    elif code == "JPN":
        d.rectangle([0, 0, S, S], fill="white")
        d.ellipse([S * .25, S * .25, S * .75, S * .75], fill=hexc("BC002D"))
    elif code == "HUN": hstripes(["CE2939", "FFFFFF", "477050"])
    elif code == "COL": hstripes(["FCD116", "003893", "CE1126"], [2, 1, 1])
    elif code == "KOR":
        d.rectangle([0, 0, S, S], fill="white")
        c_ = S / 2; r_ = S * .2
        d.pieslice([c_ - r_, c_ - r_, c_ + r_, c_ + r_], 180, 360, fill=hexc("CD2E3A"))
        d.pieslice([c_ - r_, c_ - r_, c_ + r_, c_ + r_], 0, 180, fill=hexc("0047A0"))
        d.ellipse([c_ - r_, c_ - r_ / 2, c_, c_ + r_ / 2], fill=hexc("CD2E3A"))
        d.ellipse([c_, c_ - r_ / 2, c_ + r_, c_ + r_ / 2], fill=hexc("0047A0"))
        def tri(cx_, cy_, ang, pat):
            for k_, broken in enumerate(pat):
                off = (k_ - 1) * S * .045
                L_ = S * .075; w_ = S * .028
                for seg in ([(-L_, L_)] if not broken else [(-L_, -L_ * .12), (L_ * .12, L_)]):
                    p = []
                    for (u, v) in [(seg[0], off - w_ / 2), (seg[1], off - w_ / 2), (seg[1], off + w_ / 2), (seg[0], off + w_ / 2)]:
                        p.append((cx_ + u * math.cos(ang) - v * math.sin(ang), cy_ + u * math.sin(ang) + v * math.cos(ang)))
                    d.polygon(p, fill="black")
        R2 = S * .36
        for (ax, ay, pat) in [(-1, -1, (0, 0, 0)), (1, 1, (1, 1, 1)), (1, -1, (1, 0, 1)), (-1, 1, (0, 1, 0))]:
            cx_, cy_ = c_ + ax * R2 * .7071, c_ + ay * R2 * .7071
            ang = math.atan2(ay, ax) + math.pi / 2
            tri(cx_, cy_, ang, pat)
    elif code == "THA": hstripes(["A51931", "F4F5F8", "2D2A4A", "F4F5F8", "A51931"], [1, 1, 2, 1, 1])
    elif code == "IDN": hstripes(["FF0000", "FFFFFF"])
    elif code == "VNM":
        d.rectangle([0, 0, S, S], fill=hexc("DA251D"))
        star(S / 2, S / 2 + S * .02, S * .3, S * .12, hexc("FFFF00"))
    elif code == "PHI":
        hstripes(["0038A8", "CE1126"])
        d.polygon([(0, 0), (S * .55, S / 2), (0, S)], fill="white")
        cx_, cy_ = S * .18, S / 2
        d.ellipse([cx_ - S * .06, cy_ - S * .06, cx_ + S * .06, cy_ + S * .06], fill=hexc("FCD116"))
        for k_ in range(8):
            a_ = k_ * math.pi / 4
            d.line([cx_ + S * .07 * math.cos(a_), cy_ + S * .07 * math.sin(a_), cx_ + S * .12 * math.cos(a_), cy_ + S * .12 * math.sin(a_)], fill=hexc("FCD116"), width=max(1, int(S * .02)))
        for (sx_, sy_) in [(S * .05, S * .12), (S * .05, S * .88), (S * .44, S / 2)]:
            star(sx_, sy_, S * .04, S * .016, hexc("FCD116"))
    elif code == "ENG":
        d.rectangle([0, 0, S, S], fill="white")
        d.rectangle([S * .40, 0, S * .60, S], fill=hexc("CE1124")); d.rectangle([0, S * .40, S, S * .60], fill=hexc("CE1124"))
    elif code == "URU":
        hstripes(["FFFFFF", "0038A8"] * 4 + ["FFFFFF"])
        d.rectangle([0, 0, S * .48, S * 5 / 9], fill="white")
        cx_, cy_ = S * .24, S * .27
        for k_ in range(16):
            a_ = k_ * math.pi / 8
            d.polygon([(cx_ + S * .07 * math.cos(a_ - .2), cy_ + S * .07 * math.sin(a_ - .2)), (cx_ + S * .19 * math.cos(a_), cy_ + S * .19 * math.sin(a_)),
                       (cx_ + S * .07 * math.cos(a_ + .2), cy_ + S * .07 * math.sin(a_ + .2))], fill=hexc("FCD116"))
        d.ellipse([cx_ - S * .09, cy_ - S * .09, cx_ + S * .09, cy_ + S * .09], fill=hexc("FCD116"), outline=hexc("7B3F00"), width=max(1, int(S * .01)))
    elif code == "GBR":
        d.rectangle([0, 0, S, S], fill=hexc("012169"))
        d.line([0, 0, S, S], fill="white", width=int(S*.2)); d.line([0, S, S, 0], fill="white", width=int(S*.2))
        d.line([0, 0, S, S], fill=hexc("C8102E"), width=int(S*.07)); d.line([0, S, S, 0], fill=hexc("C8102E"), width=int(S*.07))
        d.rectangle([S*.38, 0, S*.62, S], fill="white"); d.rectangle([0, S*.38, S, S*.62], fill="white")
        d.rectangle([S*.43, 0, S*.57, S], fill=hexc("C8102E")); d.rectangle([0, S*.43, S, S*.57], fill=hexc("C8102E"))
    elif code == "USA":
        hstripes(["B22234", "FFFFFF"] * 6 + ["B22234"])
        d.rectangle([0, 0, S*.5, S*7/13], fill=hexc("3C3B6E"))
        for r_ in range(5):
            for c_ in range(5):
                x = S*.06 + c_*S*.095; y = S*.06 + r_*S*.1; q = S*.018
                d.ellipse([x-q, y-q, x+q, y+q], fill="white")
    elif code == "BRA":
        d.rectangle([0, 0, S, S], fill=hexc("009C3B"))
        d.polygon([(S*.5, S*.12), (S*.92, S*.5), (S*.5, S*.88), (S*.08, S*.5)], fill=hexc("FFDF00"))
        d.ellipse([S*.3, S*.3, S*.7, S*.7], fill=hexc("002776"))
        d.arc([S*.2, S*.38, S*.8, S*.9], 225, 315, fill="white", width=int(S*.04))
    elif code == "ARG":
        hstripes(["74ACDF", "FFFFFF", "74ACDF"])
        star(S*.5, S*.5, S*.12, S*.07, hexc("F6B40E"), n=12)
        d.ellipse([S*.44, S*.44, S*.56, S*.56], fill=hexc("F6B40E"))
    elif code == "ESP": hstripes(["AA151B", "F1BF00", "AA151B"], [1, 2, 1])
    elif code == "POR":
        d.rectangle([0, 0, S, S], fill=hexc("DA291C")); d.rectangle([0, 0, S*.4, S], fill=hexc("046A38"))
        d.ellipse([S*.25, S*.35, S*.55, S*.65], fill=hexc("FFE900")); d.ellipse([S*.32, S*.42, S*.48, S*.6], fill=hexc("DA291C"))
    elif code == "TUR":
        d.rectangle([0, 0, S, S], fill=hexc("E30A17"))
        d.ellipse([S*.18, S*.25, S*.68, S*.75], fill="white"); d.ellipse([S*.3, S*.3, S*.7, S*.7], fill=hexc("E30A17"))
        star(S*.72, S*.5, S*.1, S*.04, (255, 255, 255), rot=-90)
    elif code == "GRE":
        hstripes(["0D5EAF", "FFFFFF"] * 4 + ["0D5EAF"])
        d.rectangle([0, 0, S*5/9, S*5/9], fill=hexc("0D5EAF"))
        d.rectangle([S*2/9, 0, S*3/9, S*5/9], fill="white"); d.rectangle([0, S*2/9, S*5/9, S*3/9], fill="white")
    elif code == "CZE":
        hstripes(["FFFFFF", "D7141A"]); d.polygon([(0, 0), (S*.5, S*.5), (0, S)], fill=hexc("11457E"))
    elif code == "IND":
        hstripes(["FF9933", "FFFFFF", "138808"])
        d.ellipse([S*.4, S*.4, S*.6, S*.6], outline=hexc("000080"), width=int(S*.025))
        for k_ in range(12):
            a_ = k_*math.pi/12; d.line([S*.5 + math.cos(a_)*S*.1, S*.5 + math.sin(a_)*S*.1, S*.5 - math.cos(a_)*S*.1, S*.5 - math.sin(a_)*S*.1], fill=hexc("000080"), width=int(S*.008))
    elif code == "NGA": vstripes(["008751", "FFFFFF", "008751"])
    elif code == "CHL":
        hstripes(["FFFFFF", "D52B1E"]); d.rectangle([0, 0, S*.42, S*.5], fill=hexc("0039A6"))
        star(S*.21, S*.25, S*.12, S*.05, (255, 255, 255))
    elif code == "NOR":
        d.rectangle([0, 0, S, S], fill=hexc("BA0C2F"))
        d.rectangle([S*.26, 0, S*.50, S], fill="white"); d.rectangle([0, S*.38, S, S*.62], fill="white")
        d.rectangle([S*.32, 0, S*.44, S], fill=hexc("00205B")); d.rectangle([0, S*.44, S, S*.56], fill=hexc("00205B"))
    elif code == "ISL":
        d.rectangle([0, 0, S, S], fill=hexc("02529C"))
        d.rectangle([S*.26, 0, S*.50, S], fill="white"); d.rectangle([0, S*.38, S, S*.62], fill="white")
        d.rectangle([S*.32, 0, S*.44, S], fill=hexc("DC1E35")); d.rectangle([0, S*.44, S, S*.56], fill=hexc("DC1E35"))
    elif code == "ROU": vstripes(["002B7F", "FCD116", "CE1126"])
    elif code == "EST": hstripes(["0072CE", "000000", "FFFFFF"])
    elif code == "RUS": hstripes(["FFFFFF", "0039A6", "D52B1E"])
    elif code == "CHN":
        d.rectangle([0, 0, S, S], fill=hexc("EE1C25"))
        star(S*.27, S*.32, S*.15, S*.06, hexc("FFFF00"))
        for (sx, sy, rt) in [(.48, .16, -60), (.56, .26, -80), (.56, .40, -100), (.48, .50, -120)]:
            star(S*sx, S*sy, S*.05, S*.02, hexc("FFFF00"), rot=rt)
    elif code == "KSA":
        d.rectangle([0, 0, S, S], fill=hexc("006C35"))
        fA = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", int(S*.10))
        d.text((S*.5, S*.36), "لا إله إلا الله", font=fA, fill="white", anchor="mm", direction="rtl", language="ar")
        d.text((S*.5, S*.52), "محمد رسول الله", font=fA, fill="white", anchor="mm", direction="rtl", language="ar")
        d.rectangle([S*.2, S*.68, S*.78, S*.71], fill="white")
        d.polygon([(S*.78, S*.665), (S*.84, S*.695), (S*.78, S*.725)], fill="white")
        d.rectangle([S*.24, S*.64, S*.26, S*.75], fill="white")
    elif code == "KOS":
        d.rectangle([0, 0, S, S], fill=hexc("244AA5"))
        mp = [(.33, .42), (.40, .36), (.50, .34), (.58, .38), (.66, .44), (.67, .54), (.62, .64), (.54, .70),
              (.46, .69), (.40, .62), (.34, .56), (.31, .48)]
        d.polygon([(S*x, S*y) for x, y in mp], fill=hexc("D0A650"))
        for k_ in range(6):
            a_ = math.radians(-150 + k_ * 24)
            star(S*.5 + math.cos(a_)*S*.30, S*.62 + math.sin(a_)*S*.40, S*.045, S*.018, (255, 255, 255))
    elif code == "SRB":
        hstripes(["C6363C", "0C4076", "FFFFFF"])
        x0, y0, w_, h_ = S*.22, S*.30, S*.2, S*.26
        d.rectangle([x0, y0 - S*.06, x0 + w_, y0], fill=hexc("D4AF37"))
        d.polygon([(x0, y0), (x0 + w_, y0), (x0 + w_, y0 + h_*.65), (x0 + w_/2, y0 + h_), (x0, y0 + h_*.65)], fill=hexc("C6363C"), outline=hexc("D4AF37"))
        d.rectangle([x0 + w_*.42, y0 + h_*.1, x0 + w_*.58, y0 + h_*.85], fill="white")
        d.rectangle([x0 + w_*.15, y0 + h_*.3, x0 + w_*.85, y0 + h_*.45], fill="white")
    return im


ZOD = {"ARI": ("\u2648", "E63946"), "TAU": ("\u2649", "2A9D4B"), "GEM": ("\u264A", "F4C430"),
       "CAN": ("\u264B", "2F6FDB"), "LEO": ("\u264C", "FF7A00"), "VIR": ("\u264D", "6B8E23"),
       "LIB": ("\u264E", "E6B800"), "SCO": ("\u264F", "1E3A8A"), "SAG": ("\u2650", "C0392B"),
       "CAP": ("\u2651", "7A5230"), "AQU": ("\u2652", "17A2C8"), "PIS": ("\u2653", "5B4BD6")}


def zodiac_img(code, S):
    sym, col = ZOD[code]; c = np.array(hexc(col), np.float32)
    yy_, xx_ = np.mgrid[0:S, 0:S] / S
    k_ = np.clip(1.25 - np.sqrt((xx_ - .35) ** 2 + (yy_ - .3) ** 2) * 1.1, 0.55, 1.25)[..., None]
    im = Image.fromarray(np.clip(c * k_, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(S * .62))
    d.text((S * .5, S * .53), sym, font=f, fill="white", anchor="mm", stroke_width=int(S * .02), stroke_fill=(0, 0, 0, 90))
    return im


def ball_sprite(code, r, outline=(255, 255, 255)):
    k = 4; S = 2 * r * k
    fl = (zodiac_img(code, S) if code in ZOD else flag_img(code, S)).convert("RGBA")
    mask = Image.new("L", (S, S), 0); ImageDraw.Draw(mask).ellipse([0, 0, S - 1, S - 1], fill=255)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0)); out.paste(fl, (0, 0), mask)
    ImageDraw.Draw(out).ellipse([0, 0, S - 1, S - 1], outline=outline, width=int(S * 0.07))
    return out.resize((2 * r, 2 * r), Image.LANCZOS)


def shine_sprite(r):
    k = 4; S = 2 * r * k
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.ellipse([S * .18, S * .12, S * .55, S * .40], fill=(255, 255, 255, 80))
    sh = sh.filter(ImageFilter.GaussianBlur(S * 0.04))
    return sh.resize((2 * r, 2 * r), Image.LANCZOS)


