"""Ham Toolkit - drawing helper, input fields, page base class and number formatting."""
import math

import htk_math as hm

GROUP_COLOR = {"ANTENNAS & COILS": "teal", "SPECTRUM & POWER": "magenta", "THE WORLD": "success", "IN THE FIELD": "warn"}


# ----------------------------------------------------------------------------- formatting
def fmt_num(v):
    if v == 0:
        return "0"
    a = abs(v)
    if a >= 1e6 or a < 0.0001:
        return "%.4g" % v
    s = "%.5f" % v if a < 1000 else "%.4f" % v
    return s.rstrip("0").rstrip(".")


def fmt_len(m, metric):
    if metric:
        if m >= 10.0:
            return "%.2f m" % m
        if m >= 1.0:
            return "%.3f m" % m
        return "%.1f cm" % (m * 100.0) if m >= 0.1 else "%.1f mm" % (m * 1000.0)
    inches = m / 0.0254
    ft = int(inches // 12)
    return "%d ft %.1f in" % (ft, inches - ft * 12) if ft else "%.2f in" % inches


def fmt_dist(km, metric):
    v, u = (km, "km") if metric else (km / 1.609344, "mi")
    return ("%.0f %s" if v >= 100 else "%.1f %s" if v >= 10 else "%.2f %s") % (v, u)


def _si(v, unit, scales, digits):
    for k, p in scales:
        if v >= k:
            break
    return "%.*f %s%s" % (digits, v / k, p, unit)


def fmt_w(w):
    return "0 W" if w <= 0 else _si(w, "W", ((1e3, "k"), (1, ""), (1e-3, "m"), (1e-6, "u"), (1e-9, "n"), (1e-12, "p")), 2)


def fmt_v(v):
    return _si(v, "V", ((1e3, "k"), (1, ""), (1e-3, "m"), (1e-6, "u")), 2 if v >= 1e3 else 3)


def fmt_part(part):
    """('L', henry) / ('C', farad) -> '1.25 uH' / '330 pF'."""
    k, v = part
    if k == "L":
        return _si(v, "H", ((1e-3, "m"), (1e-6, "u"), (1e-9, "n")), 2 if v >= 1e-7 else 1)
    return _si(v, "F", ((1e-6, "u"), (1e-9, "n"), (1e-12, "p")), 2 if v >= 1e-9 else 1)


def pretty_grid(g):
    """IL18RL52 -> IL18rl52 (the usual way to write a locator)."""
    g = g.strip()
    return g[:4].upper() + g[4:6].lower() + g[6:8]


def hm_utc(t):
    m = int(t // 60) % 1440
    return "%02d:%02d" % (m // 60, m % 60)


# ----------------------------------------------------------------------------- drawing
class G:
    """Thin layer over ctx. Text sizes are the real height in pixels: the game multiplies
    every text by the player's Text size setting (x1.16 to x1.5), which breaks dense
    layouts, so we measure that factor once per frame and divide it out."""

    def __init__(self, ctx):
        self.ctx, self.w, self.h = ctx, ctx.w, ctx.h
        per_char = ctx.measure("0" * 100, 20) / 100.0
        # JetBrains Mono advances 0.4545 of the height plus 1 px; the sandbox answers measure()
        # with a fit made at size 40, where that pixel is 1/40 of the size.
        self.k = min(max((per_char / 20.0 - 0.025) / 0.4545, 0.5), 3.0)

    def tw(self, s, px=20):
        return len(str(s)) * (px * 0.4545 + 1.0) * 1.004 + 2

    def t(self, s, x, y, px=20, color="txt", bold=False, maxw=None):
        """Text that always fits: shrinks to 72 %, then is cut."""
        s = str(s)
        room = min(self.w - x, maxw if maxw is not None else 9999)
        if not s or room < 8:
            return x
        full = self.tw(s, px)
        if full > room:
            small = max(px * 0.72, ((room - 2) / 1.004 / len(s) - 1.0) / 0.4545)
            y += (px - small) / 2
            px = small
            fit = int((room - 2) / 1.004 / (px * 0.4545 + 1.0) + 0.001)
            if fit < len(s):
                s = s[:max(1, fit - 2)] + ".."
        self.ctx.text(s, x, y, px / self.k, color, bold)
        return x + self.tw(s, px)

    def tr(self, s, x, y, px=20, color="txt", bold=False):
        self.t(s, x - self.tw(s, px), y, px, color, bold)

    def tc(self, s, x, y, px=20, color="txt", bold=False):
        self.t(s, x - self.tw(s, px) / 2, y, px, color, bold)

    def box(self, x, y, w, h, color="edge", alpha=255):
        self.ctx.rect(x, y, w, h, color, True, alpha)

    def frame(self, x, y, w, h, color="edge", alpha=255):
        self.ctx.rect(x, y, w, h, color, False, alpha)

    def line(self, x1, y1, x2, y2, color="txt", thick=1):
        self.ctx.line(x1, y1, x2, y2, color, thick)

    def dot(self, x, y, r, color="hi"):
        self.ctx.circle(x, y, r, color)

    def ring(self, x, y, r, color="edge", thick=2, inside="void"):
        """ctx.circle paints a solid disc: a ring is two of them."""
        self.ctx.circle(x, y, r, color)
        self.ctx.circle(x, y, r - thick, inside)

    def poly(self, pts, color="hi", thick=2):
        for a, b in zip(pts, pts[1:]):
            self.ctx.line(a[0], a[1], b[0], b[1], color, thick)

    def rows(self, x, y, rows, label_w=250, px=21, step=29):
        """(label, value[, colour]) rows; None is a half-line gap."""
        for r in rows:
            if not r:
                y += step // 2
                continue
            col = r[2] if len(r) > 2 else "txt"
            self.t(r[0], x, y + 2, px - 2, "dim", maxw=label_w - 8)
            self.t(r[1], x + label_w, y, px, col, col != "txt")
            y += step
        return y

    def note(self, x, y, *lines, **kw):
        for s in lines:
            self.t(s, x, y, 18, kw.get("color", "dim"))
            y += 21
        return y

    def dim_h(self, x1, x2, y, label, col="ice", at=0.5):
        self.line(x1, y, x2, y, col)
        self.line(x1, y - 5, x1, y + 5, col)
        self.line(x2, y - 5, x2, y + 5, col)
        self.tc(label, x1 + (x2 - x1) * at, y - 24, 20, col, True)

    def dim_v(self, x, y1, y2, label, col="ice", left=False):
        self.line(x, y1, x, y2, col)
        self.line(x - 5, y1, x + 5, y1, col)
        self.line(x - 5, y2, x + 5, y2, col)
        yy = (y1 + y2) / 2 - 10
        if left:
            self.tr(label, x - 9, yy, 20, col, True)
        else:
            self.t(label, x + 9, yy, 20, col, True)

    def compass(self, cx, cy, r, marks):
        """marks: (true bearing, colour, thickness)."""
        self.ring(cx, cy, r, "edge", 3)
        for a in range(0, 360, 30):
            s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
            k = 0.82 if a % 90 == 0 else 0.9
            self.line(cx + s * r * k, cy - c * r * k, cx + s * (r - 3), cy - c * (r - 3), "dim")
        for a, lab in ((0, "N"), (90, "E"), (180, "S"), (270, "W")):
            s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
            self.tc(lab, cx + s * (r + 13), cy - c * (r + 13) - 10, 19, "hi" if lab == "N" else "dim", lab == "N")
        for b, col, th in marks:
            s, c = math.sin(math.radians(b)), math.cos(math.radians(b))
            tx, ty = cx + s * (r - 8), cy - c * (r - 8)
            self.line(cx, cy, tx, ty, col, th)
            if th > 2:
                for d in (150, 210):
                    s2, c2 = math.sin(math.radians(b + d)), math.cos(math.radians(b + d))
                    self.line(tx, ty, tx + s2 * 13, ty - c2 * 13, col, th)
        self.dot(cx, cy, 4, "hi")


# ----------------------------------------------------------------------------- fields
DIGITS = set("0123456789.")
CHARSETS = {
    "grid": set("ABCDEFGHIJKLMNOPQRSTUVWX0123456789"),
    "call": set("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/"),
    "free": set("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,/=+-"),
}


class Field:
    """kind: num | choice | text | action."""

    def __init__(self, key, label, kind="num", unit="", step=1.0, lo=None, hi=None, choices=None,
                 charset="grid", size=8):
        self.key, self.label, self.kind, self.unit = key, label, kind, unit
        self.step, self.lo, self.hi, self.choices = step, lo, hi, choices
        self.charset, self.size = charset, size


def _freq_step(v):
    return 10 ** (math.floor(math.log10(max(v, 0.001))) - 2)


FREQ = Field("freq", "Frequency", unit="MHz", step=_freq_step, lo=0.01, hi=100000)
CABLE = Field("cable", "Cable", kind="choice", choices=())
TXW = Field("txw", "TX power", unit="W", step=5.0, lo=0.001, hi=100000)
MYGRID = Field("my", "My locator (empty = GPS)", kind="text")
DX = Field("dx", "DX locator", kind="text")


class Page:
    name, title, sub, group = "", "", "", ""
    icon = ""                   # little drawing for the menu: "x1y1x2y2 ..." on a 0-9 grid
    help = ()
    keys_hint = ""
    grabs = False               # True while the page wants every letter for itself
    fields = ()
    extra_fields = ()           # the ones visible() swaps in depending on a choice

    def visible(self, app):
        return self.fields

    def load(self, app):
        pass

    def keys(self, app, chars):
        """Page shortcuts. Return True when the input was consumed."""
        return False

    def action(self, app, key):
        pass

    def submit(self, app, field):
        """ENTER on a text field."""

    def tick(self, app, dt):
        pass

    def draw(self, g, app, x, y, w, h):
        pass


def here_or_note(g, app, x, y):
    """My position, or None after explaining what is missing."""
    pos = app.here()
    if pos is None:
        g.t("Where are you?", x, y, 30, "warn", True)
        g.t("Waiting for a GPS fix - or type your locator in" if not app.v["my"].strip()
            else "Your locator is not valid (it looks like IL18rl). Fix it in", x, y + 44, 21, "txt")
        g.t("'My locator' on the GRID page.", x, y + 72, 21, "txt")
    return pos


def path_mood(app, a, b, t=None):
    """Day / night at both ends of a path, and the classic rule of thumb for HF."""
    sub = hm.sun_point(app.now if t is None else t)
    ea, eb = hm.elevation(a[0], a[1], sub), hm.elevation(b[0], b[1], sub)
    gray = [abs(e) < 6 for e in (ea, eb)]
    if any(gray) and (all(gray) or min(ea, eb) < 6):
        return "gray line", "try 40 / 80 / 160 m now - it does not last", "warn"
    if ea > 0 and eb > 0:
        return "daylight at both ends", "usually 20 m and up", "hi"
    if ea <= 0 and eb <= 0:
        return "night at both ends", "usually 40 m and down", "purple"
    return "day at one end, night at the other", "usually 20 / 30 / 40 m", "ice"
