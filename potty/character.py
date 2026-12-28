"""Draws the potty buddy as SVG, so that every animal, outfit and pose shares one set of shapes and one style.

Coordinates: x=0 is the middle of the body, the feet stand at y=0, the chin is at y=-222, the crown at y=-414.
Only the fixed text below goes into the picture, never anything the user typed.
"""

COLORS = {"teal": "#2FA7A0", "blue": "#3D7CC9", "purple": "#6A3FA6", "pink": "#EC5A94", "red": "#D8433B",
          "yellow": "#F2B632", "green": "#4F9E4A", "white": "#FFF8EE"}
# For buttons, hems, bands and collars, which would vanish if they had the colour of the cloth.
DARK = {"teal": "#1F7872", "blue": "#2B5A94", "purple": "#4A2A78", "pink": "#C93A75", "red": "#A32D27",
        "yellow": "#C28A12", "green": "#357031", "white": "#C7B59B"}

_NAMES = tuple(COLORS)
OPTIONS = {
    "animal": ("fox", "bear", "bunny", "penguin", "dog", "cat"),
    "gender": ("girl", "boy"),
    "top": ("tshirt", "shirt", "shortdress", "longdress"),
    "topColor": _NAMES,
    "bottom": ("pants", "shorts", "skirt"),
    "bottomColor": _NAMES,
    "head": ("none", "hairbow", "cap", "hat", "headband"),
    "headColor": _NAMES,
    "glasses": ("none", "glasses"),
    "glassesColor": _NAMES,
    "bow": ("none", "bow"),
    "bowColor": _NAMES,
}
POSES = ("wait", "go", "yay")
DEFAULT = {"animal": "fox", "gender": "girl", "top": "tshirt", "topColor": "teal", "bottom": "shorts",
           "bottomColor": "blue", "head": "hairbow", "headColor": "pink", "glasses": "none", "glassesColor": "blue",
           "bow": "none", "bowColor": "red"}

INK = "#4A2F20"      # eyes, mouth, brows
CREAM = "#FFF3E4"
BEAK = "#F2962E"
MOUTH = "#8C2F2A"


def valid(look):
    """Settings files and web requests can hold anything, so every type is checked before it is looked up."""
    return (isinstance(look, dict) and set(look) == set(OPTIONS)
            and all(isinstance(look[key], str) and look[key] in OPTIONS[key] for key in OPTIONS))


# -- shapes ------------------------------------------------------------------------------------------------------------

def _path(d, fill, extra=""):
    return f'<path d="{d}" fill="{fill}"{extra}/>'


def _oval(cx, cy, rx, ry, fill, extra=""):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}"{extra}/>'


def _limb(d, color, width, cap="round", extra=""):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="{cap}"{extra}/>'


def _line(d, color=INK, width=5.6):
    return _limb(d, color, width, extra=' stroke-linejoin="round"')


def _edge(name, width=4):
    """White cloth gets a soft rim, or it disappears on light fur and light pages."""
    return f' stroke="{DARK[name]}" stroke-width="{width}" stroke-linejoin="round"' if name == "white" else ""


def _mirror(draw):
    return draw(-1) + draw(1)


def _n(value):
    return f"{round(value, 1):g}"


# -- animals -----------------------------------------------------------------------------------------------------------

_ROUND_HEAD = ("M0 -414C72 -414 122 -378 122 -318C122 -262 72 -222 0 -222C-72 -222 -122 -262 -122 -318"
               "C-122 -378 -72 -414 0 -414Z")

_FUR = {"fox": ("#DE5426", "#6B3526"), "bear": ("#A9693B", "#7A4526"), "bunny": ("#CBB29F", "#F6E9DC"),
        "penguin": ("#34435E", "#34435E"), "dog": ("#CF9250", "#8A5230"), "cat": ("#A7AEBD", "#EEF0F5")}


def _nose():
    return _oval(0, -303, 16, "10.5", INK)


def _mouth(pose):
    if pose == "wait":
        return _line("M-20 -282C-10 -266 10 -266 20 -282")
    if pose == "go":
        return _line("M-22 -268C-12 -282 -6 -282 0 -270C6 -258 12 -260 22 -274")
    return _path("M-22 -284C-20 -250 20 -250 22 -284Z", MOUTH)


def _fox_tail():
    return (_path("M-35 -75C-100 -35 -175 -60 -172 -135C-170 -175 -160 -200 -138 -225C-120 -195 -100 -175 -98 -145"
                  "C-95 -120 -70 -120 -35 -130Z", "#DE5426")
            + _path("M-138 -225C-160 -200 -170 -175 -172 -142L-150 -158L-135 -136L-120 -160L-99 -150"
                    "C-102 -180 -122 -198 -138 -225Z", CREAM))


def _fox_head():
    fur, dark = _FUR["fox"]
    ears = (_path("M-22 -395L-98 -472C-112 -476 -116 -470 -117 -460L-112 -345Z", fur)
            + _path("M-52 -395L-96 -442L-98 -370Z", dark)
            + _path("M22 -395L98 -472C112 -476 116 -470 117 -460L112 -345Z", fur)
            + _path("M52 -395L96 -442L98 -370Z", dark))
    return (ears
            + _path("M0 -414C75 -414 128 -375 128 -315C100 -275 50 -222 0 -222C-50 -222 -100 -275 -128 -315"
                    "C-128 -375 -75 -414 0 -414Z", fur)
            + _path("M128 -315C80 -330 35 -300 0 -320C-35 -300 -80 -330 -128 -315C-100 -275 -50 -222 0 -222"
                    "C50 -222 100 -275 128 -315Z", CREAM))


def _bear_tail():
    return _oval(-90, -72, 31, 31, _FUR["bear"][0])


def _bear_head():
    fur = _FUR["bear"][0]
    ears = _mirror(lambda s: _oval(s * 92, -402, 40, 40, fur) + _oval(s * 94, -405, 22, 22, "#E9C79A"))
    return ears + _path(_ROUND_HEAD, fur) + _oval(0, -280, 60, 46, "#E9C79A")


def _bunny_tail():
    puffs = ((-96, -72, 24), (-114, -86, 17), (-118, -62, 17), (-98, -50, 16), (-80, -84, 16))
    return "".join(_oval(x, y, r + 3, r + 3, "#D5C3B3") for x, y, r in puffs) + \
        "".join(_oval(x, y, r, r, "#FFF8EE") for x, y, r in puffs)


def _bunny_head():
    fur = _FUR["bunny"][0]
    ears = _mirror(lambda s: (
        _path(f"M{s * 16} -390C{s * 18} -470 {s * 40} -550 {s * 76} -546C{s * 114} -540 {s * 100} -450 {s * 76} -385Z",
              fur)
        + _path(f"M{s * 36} -405C{s * 36} -465 {s * 52} -525 {s * 74} -522C{s * 94} -516 {s * 82} -455 {s * 66} -402Z",
                "#F2AEB6")))
    return ears + _path(_ROUND_HEAD, fur) + _oval(0, -281, 54, 40, CREAM)


def _bunny_face(pose):
    nose = _path("M-12 -307C-6 -314 6 -314 12 -307C9 -299 3 -295 0 -295C-3 -295 -9 -299 -12 -307Z", "#D9607A")
    teeth = ""
    if pose != "go":
        top = -271 if pose == "wait" else -282
        teeth = _mirror(lambda s: f'<rect x="{min(0, s * 10)}" y="{top}" width="10" height="13" rx="2.5" '
                                  f'fill="#FFFFFF" stroke="#A98F7C" stroke-width="1.8"/>')
    # The teeth hang under the smile, but sit inside the open mouth.
    return nose + (teeth + _mouth(pose) if pose == "wait" else _mouth(pose) + teeth)


def _penguin_head():
    return (_path(_ROUND_HEAD, _FUR["penguin"][0])
            + _path("M0 -378C24 -408 96 -402 100 -340C104 -276 56 -232 0 -232C-56 -232 -104 -276 -100 -340"
                    "C-96 -402 -24 -408 0 -378Z", "#FFFFFF"))


def _penguin_face(pose):
    shade = "#B9650F"
    if pose == "wait":
        return (_path("M-30 -303C-14 -322 14 -322 30 -303C18 -284 8 -274 0 -274C-8 -274 -18 -284 -30 -303Z", BEAK)
                + _line("M-25 -301C-12 -290 12 -290 25 -301", shade, 4))
    if pose == "go":
        return (_path("M-27 -296C-14 -322 14 -322 27 -296C16 -284 8 -276 0 -276C-8 -276 -16 -284 -27 -296Z", BEAK)
                + _line("M-22 -292C-13 -302 -7 -302 0 -294C7 -286 13 -288 22 -298", shade, 4))
    return (_path("M-25 -303C-22 -240 22 -240 25 -303Z", MOUTH)
            + _path("M-17 -270C-8 -250 8 -250 17 -270C6 -264 -6 -264 -17 -270Z", BEAK)
            + _path("M-30 -303C-14 -327 14 -327 30 -303C10 -292 -10 -292 -30 -303Z", BEAK))


def _dog_tail():
    d = "M-55 -85C-120 -80 -158 -125 -148 -195"
    return _limb(d, _FUR["dog"][0], 30) + _limb("M-150 -180L-148 -195", CREAM, 30)


def _dog_head():
    fur, dark = _FUR["dog"]
    ears = _mirror(lambda s: _path(
        f"M{s * 56} -406C{s * 118} -432 {s * 154} -376 {s * 158} -310C{s * 162} -262 {s * 112} -250 {s * 104} -290"
        f"C{s * 96} -325 {s * 100} -360 {s * 56} -406Z", dark))
    return (_path(_ROUND_HEAD, fur) + _oval(50, -346, 37, 41, "#A8693A") + _oval(0, -280, 60, 44, CREAM) + ears)


def _cat_tail():
    d = "M-50 -80C-130 -40 -176 -90 -158 -145C-146 -185 -140 -215 -168 -240"
    return (_limb(d, _FUR["cat"][0], 28)
            + _limb(d, "#6B7387", 28, "butt", ' stroke-dasharray="0 62 15 24 15 24 15 24 15 999"')
            + _oval(-168, -240, 14, 14, "#6B7387"))


def _cat_head():
    fur, stripe = _FUR["cat"][0], "#6B7387"
    ears = _mirror(lambda s: (
        _path(f"M{s * 118} -345L{s * 112} -456Q{s * 108} -474 {s * 92} -464L{s * 34} -408Z", fur)
        + _path(f"M{s * 104} -382L{s * 101} -445L{s * 58} -404Z", "#F2AEB6")))
    stripes = _limb("M0 -408L0 -386", stripe, 9) + _mirror(lambda s: (
        _limb(f"M{s * 25} -404L{s * 21} -391", stripe, 8)
        + _limb(f"M{s * 115} -333L{s * 96} -329", stripe, 8)
        + _limb(f"M{s * 116} -311L{s * 100} -312", stripe, 8)))
    return ears + _path(_ROUND_HEAD, fur) + stripes + _oval(0, -280, 48, 34, "#EEF0F5")


def _cat_face(pose):
    whiskers = _mirror(lambda s: (_line(f"M{s * 34} -292L{s * 138} -306", "#4F5668", 2.6)
                                  + _line(f"M{s * 34} -282L{s * 136} -276", "#4F5668", 2.6)))
    nose = _path("M-11 -309Q0 -313 11 -309Q7 -299 0 -296Q-7 -299 -11 -309Z", "#D9607A")
    return whiskers + nose + _mouth(pose)


def _plain_face(pose):
    return _nose() + _mouth(pose)


_ANIMALS = {"fox": (_fox_tail, _fox_head, _plain_face), "bear": (_bear_tail, _bear_head, _plain_face),
            "bunny": (_bunny_tail, _bunny_head, _bunny_face), "penguin": (str, _penguin_head, _penguin_face),
            "dog": (_dog_tail, _dog_head, _plain_face), "cat": (_cat_tail, _cat_head, _cat_face)}


# -- body and clothes --------------------------------------------------------------------------------------------------

# Right-hand side of each pose (the left is its mirror): where the paw is and where a short sleeve ends.
_ARMS = {"wait": ((115, -120), (79, -173)), "go": ((30, -125), (51.8, -174.6)), "yay": ((140, -310), (87, -233.8))}


def _arm(side, pose, look):
    fur, paw = _FUR[look["animal"]]
    (hx, hy), (sx, sy) = _ARMS[pose]
    name, color = look["topColor"], COLORS[look["topColor"]]
    dx, dy = hx - 62, hy + 198
    length = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / length, dy / length

    def point(x, y):
        return f"{_n(side * x)} {_n(y)}"

    out = _limb(f"M{point(62, -198)}L{point(hx, hy)}", fur, 40)
    if look["top"] == "shirt":
        # The cuff stops just short of the paw, which is drawn over the end of the sleeve.
        sx, sy = hx - ux * 36, hy - uy * 36
    d = f"M{point(60, -198)}L{point(sx, sy)}"
    if name == "white":
        out += _limb(d, DARK[name], 52)
    out += _limb(d, color, 46)
    if look["top"] == "shirt":
        x, y = hx - ux * 27, hy - uy * 27
        out += _limb(f"M{point(x + uy * 20, y - ux * 20)}L{point(x - uy * 20, y + ux * 20)}", DARK[name], 9)
    rim = ' stroke="#C9B5A3" stroke-width="2.5"' if look["animal"] in ("bunny", "cat") else ""
    return out + _oval(_n(side * hx), _n(hy), 22, 22, paw, rim)


def _arms(pose, look):
    return _mirror(lambda s: _arm(s, pose, look))


def _feet_color(animal):
    return BEAK if animal == "penguin" else _FUR[animal][1]


def _foot(x, rx, look):
    rim = ' stroke="#C9B5A3" stroke-width="2.5"' if look["animal"] in ("bunny", "cat") else ""
    return _oval(x, -16, rx, 17, _feet_color(look["animal"]), rim)


def _pant_leg(d, cuff, look, width=56, front=False):
    """One leg of the long pants, over the leg underneath; the front one of a crossed pair gets a darker rim."""
    name = look["bottomColor"]
    rim = _limb(d, DARK[name], width + 7, "butt") if front or name == "white" else ""
    return rim + _limb(d, COLORS[name], width, "butt") + _limb(cuff, DARK[name], width, "butt")


def _lower_body(pose, look):
    """Legs, what is worn on them up to the knee, and the feet, in the order that lets crossed legs overlap."""
    fur = _FUR[look["animal"]][0]
    bottom = None if look["top"].endswith("dress") else look["bottom"]
    name = look["bottomColor"]
    color = COLORS[name]
    if pose == "go":
        shorts = bottom == "shorts"
        # Long pants hide the whole leg, so no fur is drawn under them to peek out at the bend.
        under = bottom != "pants"
        out = _limb("M38 -85L-18 -30", fur, 48) if under else ""
        if bottom == "pants":
            out += _pant_leg("M35 -92C8 -72 -31 -58 -31 -28", "M-31 -39L-31 -28", look, 51)
        out += _foot(-30, 35, look) + (_limb("M-38 -85L20 -30", fur, 48) if under else "")
        if shorts:
            for d in ("M36 -90L12 -66", "M-36 -90L-10 -64"):
                if name == "white":
                    out += _limb(d, DARK[name], 65)
                out += _limb(d, color, 60)
        elif bottom == "pants":
            out += _pant_leg("M-35 -92C-8 -72 31 -58 31 -28", "M31 -39L31 -28", look, 51, front=True)
        return out + _foot(32, 35, look)
    out = _limb("M-38 -80L-40 -30", fur, 50) + _limb("M38 -80L40 -30", fur, 50)
    if bottom == "shorts":
        out += "".join(f'<rect x="{x}" y="-100" width="68" height="62" rx="10" fill="{color}"{_edge(name)}/>'
                       for x in (-74, 6))
    elif bottom == "pants":
        out += "".join(_pant_leg(f"M{s * 38} -95L{s * 41} -27", f"M{s * 40.4} -39L{s * 41} -27", look) for s in (-1, 1))
    return out + _foot(-46, 36, look) + _foot(46, 36, look)


def _hips(look):
    name = look["bottomColor"]
    if look["bottom"] == "skirt":
        pleats = "".join(_line(f"M{x1} -112L{x2} {y}", DARK[name], 4)
                         for x1, x2, y in ((-52, -76, -65), (-18, -26, -59), (18, 26, -59), (52, 76, -65)))
        return (_path("M-76 -138L76 -138C90 -112 104 -88 116 -70Q60 -54 0 -56Q-60 -54 -116 -70C-104 -88 -90 -112 "
                      "-76 -138Z", COLORS[name], _edge(name)) + pleats
                + _line("M-111 -71Q0 -44 111 -71", DARK[name], 5))
    return _oval(0, -145, 80, 75, COLORS[name], _edge(name))


_TORSO = ("M-82 -120C-85 -190 -60 -240 0 -240C60 -240 85 -190 82 -120C40 -108 -40 -108 -82 -120Z")


def _dress_skirt(pose, look):
    name = look["topColor"]
    color, dark = COLORS[name], DARK[name]
    if look["top"] == "shortdress":
        body = _path("M-81 -140L81 -140C94 -118 108 -94 120 -78Q60 -62 0 -64Q-60 -62 -120 -78C-108 -94 -94 -118 "
                     "-81 -140Z", color, _edge(name))
        detail = _line("M-112 -82Q0 -57 112 -82", dark, 5)
    elif pose == "go":
        # Pinched in where the knees press together, so the long dress shows the hurry too.
        body = _path("M-81 -140L81 -140C84 -112 46 -96 46 -76C46 -60 70 -48 78 -32Q0 -18 -78 -32C-70 -48 -46 -60 "
                     "-46 -76C-46 -96 -84 -112 -81 -140Z", color, _edge(name))
        detail = (_line("M-71 -37Q0 -23 71 -37", dark, 6) + _line("M-6 -112C8 -94 10 -82 0 -68", dark, 4.5)
                  + _line("M-34 -84Q-14 -72 -2 -71M34 -84Q14 -70 4 -66", dark, 4.5))
    else:
        body = _path("M-81 -140L81 -140C94 -106 110 -68 118 -34Q60 -20 0 -22Q-60 -20 -118 -34C-110 -68 -94 -106 "
                     "-81 -140Z", color, _edge(name))
        detail = (_line("M-111 -40Q0 -15 111 -40", dark, 6) + _line("M-34 -118L-52 -44", dark, 4)
                  + _line("M34 -118L52 -44", dark, 4))
    return body + detail + _line("M-79 -139Q0 -123 79 -139", dark, 9)


def _upper_body(pose, look):
    name = look["topColor"]
    dress = look["top"].endswith("dress")
    out = _path(_TORSO, COLORS[name], _edge(name))
    if dress:
        out += _dress_skirt(pose, look)
    elif name == look["bottomColor"]:
        out += _line("M-80 -119C-40 -107 40 -107 80 -119", DARK[name], 6)
    if look["top"] == "shirt":
        button = DARK[name] if name in ("white", "yellow") else "#FFF8EE"
        out += _line("M0 -212L0 -114", DARK[name], 4)
        out += "".join(_oval(0, y, 6, 6, button) for y in (-180, -155, -130))
        out += _mirror(lambda s: _path(f"M0 -214L{s * 54} -240L{s * 58} -212L{s * 30} -184Z",
                                       COLORS[name], f' stroke="{DARK[name]}" stroke-width="5" '
                                                     'stroke-linejoin="round"'))
    return out


# -- face and accessories ----------------------------------------------------------------------------------------------

def _lashes():
    return _mirror(lambda s: _line(f"M{s * 58} -347L{s * 68} -364", width=4.2)
                   + _line(f"M{s * 58} -347L{s * 75} -356", width=4.2))


def _eyes(pose):
    if pose == "yay":
        return _line("M-64 -338C-57 -354 -43 -354 -36 -338") + _line("M36 -338C43 -354 57 -354 64 -338")
    return _mirror(lambda s: _oval(s * 50, -342, "13.5", 17, INK) + _oval(s * 50 + 4, -349, 5, 5, "#FFFFFF"))


def _brows(pose, look):
    if pose == "go":
        return _line("M-68 -374L-36 -386") + _line("M68 -374L36 -386")
    if look["gender"] == "girl":
        return ""
    return _mirror(lambda s: _line(f"M{s * 66} -374Q{s * 52} -384 {s * 36} -378", width=8.5))


def _headwear(look):
    kind, name = look["head"], look["headColor"]
    color, dark, rim = COLORS[name], DARK[name], _edge(name)
    if kind == "hairbow":
        return (_path("M62 -402L16 -430L16 -376Z", color, rim) + _path("M62 -402L108 -430L108 -376Z", color, rim)
                + _oval(62, -402, 13, 14, dark))
    if kind == "cap":
        # The visor is drawn last, so it starts on the front of the dome and sticks out past it.
        return (_path("M-90 -398C-90 -444 -50 -462 0 -462C50 -462 90 -444 90 -398Q0 -420 -90 -398Z", color, rim)
                + _line("M0 -458Q-36 -442 -42 -412M0 -458Q36 -442 42 -416", dark, 3.5)
                + _oval(0, -462, 12, 8, dark)
                + _line("M-88 -400Q0 -420 88 -400", dark, 7)
                + _path("M8 -413C52 -434 122 -434 154 -411Q170 -397 160 -387Q152 -379 138 -386"
                        "C106 -400 56 -402 8 -408Z", dark, f' stroke="{dark}" stroke-width="4" stroke-linejoin="round"')
                + _line("M40 -417C80 -427 125 -423 151 -402", color, 4))
    if kind == "hat":
        return (_oval(0, -408, 132, 19, color, rim)
                + _path("M-78 -410C-78 -462 -48 -476 0 -476C48 -476 78 -462 78 -410Q0 -396 -78 -410Z", color, rim)
                + _path("M-77 -434Q0 -421 77 -434L78 -412Q0 -398 -78 -412Z", dark))
    if kind == "headband":
        petals = "".join(_oval(x, y, 11, 11, color, f' stroke="{dark}" stroke-width="3"')
                         for x, y in ((-62, -419), (-50, -408), (-55, -393), (-70, -394), (-75, -409)))
        return (_line("M-106 -377C-70 -420 70 -420 106 -377", dark, 20)
                + _line("M-106 -377C-70 -420 70 -420 106 -377", color, 13)
                + petals + _oval(-62, -405, 8, 8, "#FFF8EE" if name == "yellow" else "#F2B632"))
    return ""


def _glasses(look):
    if look["glasses"] == "none":
        return ""
    name = look["glassesColor"]
    color = COLORS[name]
    d = ("M-18 -346Q0 -360 18 -346M-82 -346L-112 -356M82 -346L112 -356"
         "M-82 -343A32 31 0 1 0 -18 -343A32 31 0 1 0 -82 -343M18 -343A32 31 0 1 0 82 -343A32 31 0 1 0 18 -343")
    rim = _line(d, DARK[name], 10) if name == "white" else ""
    return rim + _line(d, color, 6.5)


def _bow_tie(look):
    if look["bow"] == "none":
        return ""
    name = look["bowColor"]
    dark = DARK[name]
    rim = f' stroke="{dark}" stroke-width="4" stroke-linejoin="round"'
    return (_mirror(lambda s: _path(f"M0 -206L{s * 40} -228Q{s * 48} -206 {s * 40} -184Z", COLORS[name], rim))
            + _oval(0, -206, 11, 12, dark))


def draw(pose, look):
    """The whole picture. The caller has checked look with valid() and that pose is one of POSES."""
    tail, head, face = _ANIMALS[look["animal"]]
    dress = look["top"].endswith("dress")
    # Long ears need more room above, and the picture must never be cut off.
    box = "-190 -560 380 570" if look["animal"] == "bunny" else "-190 -490 380 500"
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}">', tail()]
    if pose != "go":
        parts.append(_arms(pose, look))
    parts += [
        _lower_body(pose, look),
        "" if dress else _hips(look),
        _upper_body(pose, look),
        head(),
        _lashes() if look["gender"] == "girl" else "",
        _headwear(look),
        _eyes(pose),
        _brows(pose, look) if pose == "go" else "",
        _oval(-80, -300, 14, 9, "#F7A9A0") + _oval(80, -300, 14, 9, "#F7A9A0"),
        face(pose),
        "" if pose == "go" else _brows(pose, look),
        _glasses(look),
        _bow_tie(look),
    ]
    if pose == "go":
        parts.append(_arms(pose, look))  # the hands are held in front of the tummy
    return "".join(parts) + "</svg>"
