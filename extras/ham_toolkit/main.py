"""Ham Toolkit - a field calculator for radio amateurs, for WatchDogsGo NG.

Six pages, LEFT / RIGHT to turn:

  ANTENNA  wire lengths for a frequency: half-wave dipole (and each leg), quarter-wave
           ground plane + radials, 5/8 vertical, J-pole, with the IARU Region 1 band.
  SWR      SWR <-> reflection coefficient, return loss, mismatch loss, reflected and
           delivered power. Type SWR, or type forward + reflected watts off your meter.
  dBm      one level in dBm, dBW, W, mW, uV or dBuV -> all the others, Vrms / Vpp on
           50 ohm and the S-meter reading (HF and VHF/UHF S9 references).
  COAX     matched-line loss of common cables at a frequency and length, side by side,
           plus the physical length of a quarter / half-wave stub in the chosen cable.
  ERP      transmitter power, feedline and other losses, antenna gain -> ERP and EIRP.
  GRID     your Maidenhead locator live from GPS (or typed), and distance + short and
           long path bearing to any other locator.

Keys: UP / DOWN pick a field, type digits (or letters for a locator), ENTER confirms,
- / + nudge a number or cycle a choice, BACKSPACE edits, U toggles metric / imperial,
C on the ERP page copies the feedline loss from the COAX page. For a negative value
(dBm, dB) type the digits and press - to flip the sign: 7 3 - ENTER = -73.

Pure stdlib + ctx. Permission: gps (optional - only the GRID page uses it).
"""
import math

C_MPS = 299.792458          # speed of light in m/us, so lambda[m] = C_MPS / f[MHz]
R_EARTH_KM = 6371.0
SAVE_FILE = "state.json"

TABS = ("ANTENNA", "SWR", "dBm", "COAX", "ERP", "GRID")

# IARU Region 1 amateur bands (MHz). National allocations differ - check your licence.
BANDS = (
    ("2200m", 0.1357, 0.1378), ("630m", 0.472, 0.479), ("160m", 1.810, 2.000),
    ("80m", 3.500, 3.800), ("60m", 5.3515, 5.3665), ("40m", 7.000, 7.200),
    ("30m", 10.100, 10.150), ("20m", 14.000, 14.350), ("17m", 18.068, 18.168),
    ("15m", 21.000, 21.450), ("12m", 24.890, 24.990), ("10m", 28.000, 29.700),
    ("6m", 50.000, 52.000), ("4m", 70.000, 70.500), ("2m", 144.000, 146.000),
    ("70cm", 430.000, 440.000), ("23cm", 1240.0, 1300.0), ("13cm", 2300.0, 2450.0),
)

# Matched loss in dB/100 m at (MHz, dB) points - typical catalogue figures, interpolated
# log-log. Real cable varies by maker and age: treat as a guide, check your datasheet.
CABLES = (
    ("RG-174", 0.66, ((10, 10.8), (50, 19.0), (100, 27.6), (200, 41.0), (400, 62.3), (1000, 111.6))),
    ("RG-58", 0.66, ((10, 4.6), (50, 10.8), (100, 16.1), (200, 24.0), (400, 36.7), (1000, 65.6))),
    ("RG-8X", 0.82, ((10, 3.6), (50, 8.2), (100, 12.1), (200, 17.7), (400, 26.2), (1000, 44.3))),
    ("RG-213", 0.66, ((10, 2.0), (50, 4.6), (100, 6.6), (200, 9.8), (400, 14.8), (1000, 26.2))),
    ("Aircell 7", 0.83, ((10, 2.1), (28, 3.5), (100, 6.6), (144, 7.9), (432, 14.1), (1296, 26.1), (2400, 37.0))),
    ("LMR-400", 0.85, ((30, 2.2), (50, 3.0), (150, 4.9), (220, 5.9), (450, 8.9), (900, 12.8), (1500, 16.7), (2400, 21.7))),
    ("Ecoflex 10", 0.86, ((10, 1.2), (28, 2.1), (144, 4.8), (432, 8.9), (1296, 16.5), (2400, 23.5))),
    ("Ecoflex 15", 0.86, ((10, 0.9), (28, 1.5), (144, 3.4), (432, 6.1), (1296, 11.4), (2400, 16.5))),
)

LEVEL_UNITS = ("dBm", "dBW", "W", "mW", "uV", "dBuV")
GAIN_UNITS = ("dBi", "dBd")
DBD_TO_DBI = 2.15

DEFAULTS = {
    "freq": 145.0, "vf": 0.95,
    "swr": 1.5, "fwd": 100.0, "ref": 4.0,
    "lvl": -73.0, "lvl_unit": 0,
    "cable": 3, "len": 20.0,
    "txw": 100.0, "feed": 1.3, "other": 0.3, "gain": 2.15, "gain_unit": 0,
    "my": "", "dx": "JO62QM",
    "metric": True,
}


# ----------------------------------------------------------------------------- maths
def band_of(f):
    for name, lo, hi in BANDS:
        if lo <= f <= hi:
            return name
    return None


def swr_to_gamma(s):
    s = max(1.0, s)
    return (s - 1.0) / (s + 1.0)


def gamma_to_swr(g):
    g = min(max(g, 0.0), 0.999999)
    return (1.0 + g) / (1.0 - g)


def level_to_dbm(v, unit):
    """Any level in LEVEL_UNITS -> dBm (voltages referred to 50 ohm)."""
    u = LEVEL_UNITS[unit]
    if u == "dBm":
        return v
    if u == "dBW":
        return v + 30.0
    if u in ("W", "mW", "uV") and v <= 0:
        return None
    if u == "W":
        return 10 * math.log10(v * 1000.0)
    if u == "mW":
        return 10 * math.log10(v)
    if u == "uV":
        return 10 * math.log10((v * 1e-6) ** 2 / 50.0 * 1000.0)
    if u == "dBuV":                         # 0 dBuV on 50 ohm = -106.99 dBm
        return v - 106.9897
    return None


def s_meter(dbm, s9):
    """S-reading for a level, 6 dB per S-unit, S9 at `s9` dBm."""
    if dbm >= s9 + 0.5:
        return "S9+%d dB" % round(dbm - s9)
    if dbm >= s9 - 3.0:
        return "S9"
    s = 9 + (dbm - s9) / 6.0
    return "S%d" % max(0, int(math.floor(s + 0.5))) if s >= 0.5 else "below S1"


def cable_loss_per_100m(points, f):
    """Log-log interpolation (and extrapolation from the end segments)."""
    if f <= 0:
        return None
    pts = points
    if f <= pts[0][0]:
        a, b = pts[0], pts[1]
    elif f >= pts[-1][0]:
        a, b = pts[-2], pts[-1]
    else:
        for i in range(len(pts) - 1):
            if pts[i][0] <= f <= pts[i + 1][0]:
                a, b = pts[i], pts[i + 1]
                break
    k = math.log(b[1] / a[1]) / math.log(b[0] / a[0])
    return a[1] * (f / a[0]) ** k


def to_grid(lat, lon, chars=8):
    lon = min(max(lon + 180.0, 0.0), 359.999999)
    lat = min(max(lat + 90.0, 0.0), 179.999999)
    g = chr(65 + int(lon // 20)) + chr(65 + int(lat // 10))
    g += str(int((lon % 20) // 2)) + str(int(lat % 10))
    lo_r, la_r = (lon % 2) * 12, (lat % 1) * 24
    g += chr(97 + int(lo_r)) + chr(97 + int(la_r))
    g += str(int((lo_r % 1) * 10)) + str(int((la_r % 1) * 10))
    return g[:chars]


def grid_valid(g):
    g = g.strip()
    if len(g) not in (2, 4, 6, 8):
        return False
    u = g.upper()
    checks = ((0, "AR"), (1, "AR"), (2, "09"), (3, "09"), (4, "AX"), (5, "AX"), (6, "09"), (7, "09"))
    for i, (lo, hi) in checks[:len(u)]:
        if not lo <= u[i] <= hi:
            return False
    return True


def grid_to_latlon(g):
    """Centre of the locator square -> (lat, lon). Assumes grid_valid(g)."""
    u = g.strip().upper()
    lon, lat = -180.0, -90.0
    sizes = ((20.0, 10.0), (2.0, 1.0), (2.0 / 24, 1.0 / 24), (2.0 / 240, 1.0 / 240))
    for i in range(len(u) // 2):
        a, b = u[2 * i], u[2 * i + 1]
        base = "A" if i in (0, 2) else "0"
        lon += (ord(a) - ord(base)) * sizes[i][0]
        lat += (ord(b) - ord(base)) * sizes[i][1]
    w, h = sizes[len(u) // 2 - 1]
    return lat + h / 2, lon + w / 2


def gc_dist_bearing(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    d = 2 * R_EARTH_KM * math.asin(min(1.0, math.sqrt(h)))
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return d, (math.degrees(math.atan2(y, x)) + 360.0) % 360.0


# ----------------------------------------------------------------------------- format
def fmt_len(m, metric):
    if metric:
        if m >= 10.0:
            return "%.2f m" % m
        return "%.3f m" % m if m >= 1.0 else "%.1f cm" % (m * 100.0)
    inches = m / 0.0254
    ft = int(inches // 12)
    return "%d ft %.1f in" % (ft, inches - ft * 12) if ft else "%.2f in" % inches


def fmt_dist(km, metric):
    return "%.0f km" % km if metric else "%.0f mi" % (km / 1.609344)


def fmt_w(w):
    if w <= 0:
        return "0 W"
    if w >= 1000:
        return "%.2f kW" % (w / 1000.0)
    if w >= 1:
        return "%.2f W" % w
    if w >= 1e-3:
        return "%.2f mW" % (w * 1e3)
    if w >= 1e-6:
        return "%.2f uW" % (w * 1e6)
    if w >= 1e-9:
        return "%.2f nW" % (w * 1e9)
    return "%.2f pW" % (w * 1e12)


def fmt_v(v):
    if v >= 1:
        return "%.3f V" % v
    if v >= 1e-3:
        return "%.3f mV" % (v * 1e3)
    return "%.3f uV" % (v * 1e6)


def fmt_num(v):
    if v == 0:
        return "0"
    a = abs(v)
    if a >= 1000 or a < 0.001:
        return "%.4g" % v
    return ("%.4f" % v).rstrip("0").rstrip(".")


# ----------------------------------------------------------------------------- fields
class Field:
    def __init__(self, key, label, kind="num", unit="", step=1.0, lo=None, hi=None, choices=None):
        self.key, self.label, self.kind, self.unit = key, label, kind, unit
        self.step, self.lo, self.hi, self.choices = step, lo, hi, choices


def _freq_step(v):
    return 10 ** (math.floor(math.log10(max(v, 0.001))) - 2)


PAGE_FIELDS = (
    (Field("freq", "Frequency", unit="MHz", step=_freq_step, lo=0.01, hi=100000),
     Field("vf", "Wire velocity factor", step=0.01, lo=0.5, hi=1.0)),
    (Field("swr", "SWR", unit=": 1", step=0.1, lo=1.0, hi=99.0),
     Field("fwd", "Forward power", unit="W", step=5.0, lo=0.0, hi=100000),
     Field("ref", "Reflected power", unit="W", step=0.5, lo=0.0, hi=100000)),
    (Field("lvl", "Level", step=1.0, lo=-1e9, hi=1e9),
     Field("lvl_unit", "Unit", kind="choice", choices=LEVEL_UNITS)),
    (Field("cable", "Cable", kind="choice", choices=tuple(c[0] for c in CABLES)),
     Field("freq", "Frequency", unit="MHz", step=_freq_step, lo=0.01, hi=100000),
     Field("len", "Length", unit="m", step=1.0, lo=0.0, hi=100000)),
    (Field("txw", "TX power", unit="W", step=5.0, lo=0.0, hi=100000),
     Field("feed", "Feedline loss", unit="dB", step=0.1, lo=0.0, hi=100),
     Field("other", "Other losses", unit="dB", step=0.1, lo=0.0, hi=100),
     Field("gain", "Antenna gain", step=0.5, lo=-30, hi=60),
     Field("gain_unit", "Gain unit", kind="choice", choices=GAIN_UNITS)),
    (Field("my", "My locator (empty = GPS)", kind="text"),
     Field("dx", "DX locator", kind="text")),
)

_DIGITS = set("0123456789.")
_GRID_CHARS = set("ABCDEFGHIJKLMNOPQRSTUVWXabcdefghijklmnopqrstuvwx0123456789")


# ----------------------------------------------------------------------------- extra
class Extra:
    def on_load(self, ctx):
        saved = ctx.storage.read_json(SAVE_FILE, default=None) or {}
        self.v = dict(DEFAULTS)
        for k, d in DEFAULTS.items():
            got = saved.get(k)
            if isinstance(d, bool):
                if isinstance(got, bool):
                    self.v[k] = got
            elif isinstance(d, str):
                if isinstance(got, str):
                    self.v[k] = got[:8]
            elif isinstance(got, (int, float)) and not isinstance(got, bool):
                self.v[k] = type(d)(got)
        self.page = int(saved.get("page", 0)) % len(TABS)
        self.sel = [0] * len(TABS)
        self.buf = None              # digits being typed into the selected number field
        self.t = 0.0
        self.msg, self.msg_t = "", 0.0
        self.dirty = False

    def on_enter(self, ctx):
        self.buf = None

    def on_exit(self, ctx):
        self._commit(ctx)
        self._save(ctx)

    def on_unload(self, ctx):
        self._save(ctx)

    # ---------------------------------------------------------------- input
    def _field(self):
        fields = PAGE_FIELDS[self.page]
        return fields[self.sel[self.page] % len(fields)]

    def _say(self, ctx, s):
        self.msg, self.msg_t = s, ctx.now()

    def _commit(self, ctx):
        if self.buf is None:
            return
        f, s = self._field(), self.buf
        self.buf = None
        if s.lstrip("-") in ("", "."):
            return
        try:
            val = float(s)
        except ValueError:
            self._say(ctx, "not a number: " + s)
            return
        self._set(ctx, f, val)

    def _set(self, ctx, f, val):
        if f.lo is not None:
            val = max(f.lo, val)
        if f.hi is not None:
            val = min(f.hi, val)
        self.v[f.key] = val
        self.dirty = True
        # keep the SWR page consistent: SWR + forward -> reflected, or the reverse
        if f.key == "ref":
            fwd = self.v["fwd"]
            if fwd > 0 and val < fwd:
                self.v["swr"] = gamma_to_swr(math.sqrt(val / fwd))
            elif fwd > 0:
                self._say(ctx, "reflected >= forward: check the meter")
        elif f.key in ("swr", "fwd"):
            self.v["ref"] = self.v["fwd"] * swr_to_gamma(self.v["swr"]) ** 2

    def _handle_keys(self, ctx):
        f = self._field()
        nfields = len(PAGE_FIELDS[self.page])

        if ctx.key_pressed("left") or ctx.key_pressed("right"):
            self._commit(ctx)
            self.page = (self.page + (1 if ctx.key_pressed("right") else -1)) % len(TABS)
            self.dirty = True
            return
        if ctx.key_pressed("up") or ctx.key_pressed("down"):
            self._commit(ctx)
            d = 1 if ctx.key_pressed("down") else -1
            self.sel[self.page] = (self.sel[self.page] + d) % nfields
            return

        chars = ctx.chars()
        if f.kind == "text":
            val = self.v[f.key]
            for ch in chars:
                if ch in _GRID_CHARS and len(val) < 8:
                    val += ch
            if ctx.key_pressed("backspace"):
                val = val[:-1]
            if ctx.key_pressed("enter") and val and not grid_valid(val):
                self._say(ctx, "locator must look like IL18 / IL18rl / IL18rl52")
            if val != self.v[f.key]:
                self.v[f.key] = val
                self.dirty = True
            return

        # shortcuts (number and choice fields only, so they never eat locator letters)
        if ctx.key_pressed("u"):
            self.v["metric"] = not self.v["metric"]
            self.dirty = True
            self._say(ctx, "units: " + ("metric" if self.v["metric"] else "imperial"))
        if self.page == 4 and ctx.key_pressed("c"):
            self._commit(ctx)
            loss = self._coax_total_loss()
            if loss is not None:
                self._set(ctx, PAGE_FIELDS[4][1], round(loss, 2))
                self._say(ctx, "feedline loss %.2f dB from COAX page" % loss)

        if f.kind == "choice":
            n = len(f.choices)
            if ctx.key_pressed("equal") or ctx.key_pressed("enter") or ctx.key_pressed("space"):
                self.v[f.key] = (int(self.v[f.key]) + 1) % n
                self.dirty = True
            elif ctx.key_pressed("minus"):
                self.v[f.key] = (int(self.v[f.key]) - 1) % n
                self.dirty = True
            return

        # number field: typing builds a buffer, ENTER commits, -/+ nudge
        signed = f.lo is not None and f.lo < 0
        for ch in chars:
            if ch in _DIGITS:
                self.buf = (self.buf or "") + ch
            elif ch == "-" and signed and self.buf is not None:
                # while typing, '-' flips the sign (type 73, press -, ENTER = -73)
                self.buf = self.buf[1:] if self.buf.startswith("-") else "-" + self.buf
        if ctx.key_pressed("backspace"):
            if self.buf is None:
                self.buf = fmt_num(self.v[f.key])
            self.buf = self.buf[:-1]
        if ctx.key_pressed("enter"):
            self._commit(ctx)
        if self.buf is None:
            step = f.step(self.v[f.key]) if callable(f.step) else f.step
            if ctx.key_pressed("equal"):
                self._set(ctx, f, round(self.v[f.key] + step, 6))
            elif ctx.key_pressed("minus"):
                self._set(ctx, f, round(self.v[f.key] - step, 6))

    def _save(self, ctx):
        if not self.dirty:
            return
        data = dict(self.v)
        data["page"] = self.page
        try:
            ctx.storage.write_json(SAVE_FILE, data)
            self.dirty = False
        except Exception as e:                       # storage full / unavailable: keep going
            ctx.log("could not save state: %s" % e, "warn")

    # ---------------------------------------------------------------- frame
    def on_frame(self, ctx, dt):
        self.t += dt
        self._handle_keys(ctx)
        if self.dirty and int(self.t) % 5 == 0 and int(self.t - dt) % 5 != 0:
            self._save(ctx)                          # at most every 5 s while changing

        w, h = ctx.w, ctx.h
        ctx.image("icon.png", 0, 0)
        ctx.text("HAM TOOLKIT", 76, 4, 28, "ice", bold=True)
        ctx.text("field calculator for radio amateurs", 76, 38, 15, "dim")
        x = w
        for i in range(len(TABS) - 1, -1, -1):
            label = TABS[i]
            tw = int(ctx.measure(label, 17)) + 20
            x -= tw + 6
            on = i == self.page
            ctx.rect(x, 14, tw, 30, "teal" if on else "edge", fill=on, alpha=255 if on else 160)
            ctx.text(label, x + 10, 20, 17, "void" if on else "dim", bold=on)
        ctx.rect(0, 70, w, 1, "edge")

        top = 86
        fh = self._draw_fields(ctx, 0, top, 520)
        out_x = 560
        ctx.rect(out_x - 20, top, 1, h - top - 40, "edge")
        page = TABS[self.page]
        draw = {"ANTENNA": self._p_antenna, "SWR": self._p_swr, "dBm": self._p_dbm,
                "COAX": self._p_coax, "ERP": self._p_erp, "GRID": self._p_grid}[page]
        draw(ctx, out_x, top, w - out_x, h - top - 40, fh)

        if self.msg and ctx.now() - self.msg_t < 3.0:
            ctx.text(self.msg, 0, h - 52, 16, "warn")
        f = self._field()
        if f.kind == "text":
            hint = "[UP/DOWN] field  type letters+digits  [BKSP] delete"
        elif f.kind == "choice":
            hint = "[UP/DOWN] field  [-/+] or [ENTER] change"
        else:
            hint = "[UP/DOWN] field  type a number + [ENTER]  [-/+] nudge"
            if f.lo is not None and f.lo < 0:
                hint += " ('-' while typing = negative)"
        extra = "  [C] copy coax loss" if self.page == 4 else ""
        ctx.text("[LEFT/RIGHT] page  " + hint + "  [U] units" + extra + "  [ESC] back",
                 0, h - 24, 15, "dim")

    def _draw_fields(self, ctx, x, y, width):
        fields = PAGE_FIELDS[self.page]
        sel = self.sel[self.page] % len(fields)
        row = 54
        for i, f in enumerate(fields):
            yy = y + i * row
            on = i == sel
            ctx.rect(x, yy, width, row - 8, "edge", fill=True, alpha=200 if on else 70)
            if on:
                ctx.rect(x, yy, 4, row - 8, "hi")
            ctx.text(f.label, x + 14, yy + 4, 14, "dim")
            if f.kind == "choice":
                val = f.choices[int(self.v[f.key]) % len(f.choices)]
                s = ("< %s >" % val) if on else val
            elif f.kind == "text":
                s = self.v[f.key] or ("(GPS)" if f.key == "my" else "")
                s = _pretty_grid(s) if s != "(GPS)" else s
                if on and int(self.t * 2) % 2 == 0:
                    s += "_"
            else:
                if on and self.buf is not None:
                    s = self.buf + ("_" if int(self.t * 2) % 2 == 0 else " ")
                else:
                    s = fmt_num(self.v[f.key])
                if f.unit:
                    s += " " + f.unit
            color = "hi" if on else "txt"
            if f.kind == "text" and self.v[f.key] and not grid_valid(self.v[f.key]):
                color = "warn"
            ctx.text(s, x + 14, yy + 20, 22, color, bold=on)
        return y + len(fields) * row

    # ---------------------------------------------------------------- pages
    @staticmethod
    def _rows(ctx, x, y, rows, size=20, step=30, label_w=280):
        for item in rows:
            if not item:
                y += step // 2
                continue
            label, value = item[0], item[1]
            color = item[2] if len(item) > 2 else "txt"
            ctx.text(label, x, y + 2, size - 4, "dim")
            ctx.text(value, x + label_w, y, size, color, bold=color != "txt")
            y += step
        return y

    def _p_antenna(self, ctx, x, y, w, h, fy):
        f, vf, m = self.v["freq"], self.v["vf"], self.v["metric"]
        lam = C_MPS / f
        band = band_of(f)
        ctx.text("%s MHz  -  %s" % (fmt_num(f), ("%s band" % band) if band else "outside the ham bands"),
                 x, y, 22, "success" if band else "warn", bold=True)
        rows = (
            ("Wavelength (free space)", fmt_len(lam, m)),
            None,
            ("1/2 wave dipole, total", fmt_len(lam / 2 * vf, m), "hi"),
            ("   each leg", fmt_len(lam / 4 * vf, m), "hi"),
            ("1/4 wave vertical", fmt_len(lam / 4 * vf, m), "ice"),
            ("   radials (~5% longer)", fmt_len(lam / 4 * vf * 1.05, m)),
            ("5/8 wave vertical", fmt_len(lam * 0.625 * vf, m), "ice"),
            ("J-pole: long element", fmt_len(lam * 0.75 * vf, m), "teal"),
            ("   matching stub", fmt_len(lam / 4 * vf, m)),
            ("   feed tap from base", "~" + fmt_len(lam * 0.05, m)),
        )
        yy = self._rows(ctx, x, y + 40, rows)
        ctx.text("Starting lengths: cut long, trim for minimum SWR. 1/2 dipole with VF 0.95",
                 x, yy + 6, 14, "dim")
        ctx.text("equals the classic 142.5/f(MHz) m. The 5/8 needs a matching coil.", x, yy + 24, 14, "dim")

    def _p_swr(self, ctx, x, y, w, h, fy):
        s, fwd = max(1.0, self.v["swr"]), self.v["fwd"]
        g = swr_to_gamma(s)
        refl = g * g
        rl = -20 * math.log10(g) if g > 0 else float("inf")
        ml = -10 * math.log10(1 - refl) if refl < 1 else float("inf")
        color = "success" if s <= 1.5 else ("warn" if s <= 2.0 else "danger")
        ctx.text("SWR %.2f : 1" % s, x, y, 30, color, bold=True)
        # gauge 1.0 .. 3.0
        gx, gy, gw = x, y + 44, min(w - 20, 560)
        for lo, hi, c in ((1.0, 1.5, "success"), (1.5, 2.0, "warn"), (2.0, 3.0, "danger")):
            ctx.rect(gx + int((lo - 1) / 2 * gw), gy, int((hi - lo) / 2 * gw), 10, c, alpha=110)
        px = gx + int(min(s - 1.0, 2.0) / 2 * gw)
        ctx.rect(px - 2, gy - 5, 5, 20, "hi")
        for t in (1.0, 1.5, 2.0, 2.5, 3.0):
            ctx.text("%.1f" % t, gx + int((t - 1) / 2 * gw) - 10, gy + 16, 12, "dim")
        rows = (
            ("Reflection coeff. |G|", "%.3f" % g),
            ("Return loss", "%.2f dB" % rl if rl != float("inf") else "inf (perfect match)", "hi"),
            ("Mismatch loss", "%.3f dB" % ml, "hi"),
            ("Power reflected", "%.2f %%" % (refl * 100)),
            None,
            ("Reflected power", fmt_w(fwd * refl)),
            ("Delivered to load", fmt_w(fwd * (1 - refl)), "ice"),
            ("Resistive load would be", "%.1f or %.1f ohm (50 ohm line)" % (50.0 * s, 50.0 / s)),
        )
        yy = self._rows(ctx, x, y + 84, rows)
        ctx.text("Losses at the load only - feedline loss makes SWR look better at the shack.",
                 x, yy + 6, 14, "dim")

    def _p_dbm(self, ctx, x, y, w, h, fy):
        dbm = level_to_dbm(self.v["lvl"], int(self.v["lvl_unit"]))
        if dbm is None:
            ctx.text("W, mW and uV must be greater than zero", x, y, 20, "warn")
            return
        watts = 10 ** ((dbm - 30) / 10.0)
        vrms = math.sqrt(watts * 50.0)
        ctx.text("%.2f dBm" % dbm, x, y, 30, "hi", bold=True)
        rows = (
            ("dBW", "%.2f dBW" % (dbm - 30)),
            ("Power", fmt_w(watts), "ice"),
            ("Vrms on 50 ohm", fmt_v(vrms)),
            ("Vpp on 50 ohm", fmt_v(vrms * 2 * math.sqrt(2))),
            ("dBuV (50 ohm)", "%.2f dBuV" % (dbm + 106.9897)),
            None,
            ("S-meter HF (S9 = -73 dBm)", s_meter(dbm, -73.0), "teal"),
            ("S-meter VHF/UHF (S9 = -93)", s_meter(dbm, -93.0), "teal"),
        )
        yy = self._rows(ctx, x, y + 46, rows, label_w=300)
        ctx.text("S-units per IARU Region 1 R.1: 6 dB each. Real S-meters rarely agree.",
                 x, yy + 6, 14, "dim")

    def _coax_total_loss(self):
        c = CABLES[int(self.v["cable"]) % len(CABLES)]
        per = cable_loss_per_100m(c[2], self.v["freq"])
        return None if per is None else per * self.v["len"] / 100.0

    def _p_coax(self, ctx, x, y, w, h, fy):
        f, length, m = self.v["freq"], self.v["len"], self.v["metric"]
        ci = int(self.v["cable"]) % len(CABLES)
        name, vf, pts = CABLES[ci]
        total = self._coax_total_loss()
        out = 10 ** (-total / 10.0)
        ctx.text("%s: %.2f dB over %s at %s MHz" % (name, total, fmt_len(length, m), fmt_num(f)),
                 x, y, 22, "hi", bold=True)
        ctx.text("100 W in -> %.1f W out  (%.0f %%)" % (100 * out, 100 * out), x, y + 32, 18, "ice")
        # comparison table
        ty = y + 70
        ctx.text("CABLE", x, ty, 14, "dim")
        ctx.text("dB/100m", x + 150, ty, 14, "dim")
        ctx.text("LOSS", x + 260, ty, 14, "dim")
        ctx.text("OUT of 100 W", x + 360, ty, 14, "dim")
        ctx.text("VF", x + 520, ty, 14, "dim")
        ty += 22
        for i, (cn, cvf, cpts) in enumerate(CABLES):
            per = cable_loss_per_100m(cpts, f)
            loss = per * length / 100.0
            on = i == ci
            if on:
                ctx.rect(x - 6, ty - 3, min(w - 10, 600), 24, "edge", alpha=200)
            col = "hi" if on else "txt"
            ctx.text(cn, x, ty, 17, col, bold=on)
            ctx.text("%.1f" % per, x + 150, ty, 17, col)
            ctx.text("%.2f dB" % loss, x + 260, ty, 17, col)
            ctx.text("%.1f W" % (100 * 10 ** (-loss / 10.0)), x + 360, ty, 17, col)
            ctx.text("%.2f" % cvf, x + 520, ty, 17, col)
            ty += 25
        lam = C_MPS / f
        ty += 6
        ctx.text("Stub in %s:  1/4 wave %s   1/2 wave %s" % (name, fmt_len(lam / 4 * vf, m),
                                                           fmt_len(lam / 2 * vf, m)), x, ty, 17, "teal")
        lo, hi = pts[0][0], pts[-1][0]
        note = "Typical catalogue figures, matched line. Check your cable's datasheet."
        if not lo <= f <= hi:
            note = "Outside %s-%s MHz data for %s: extrapolated. " % (fmt_num(lo), fmt_num(hi), name) + "Treat as rough."
        ctx.text(note, x, ty + 28, 14, "warn" if not lo <= f <= hi else "dim")

    def _p_erp(self, ctx, x, y, w, h, fy):
        p = self.v["txw"]
        gain_dbi = self.v["gain"] + (DBD_TO_DBI if int(self.v["gain_unit"]) == 1 else 0.0)
        net = gain_dbi - self.v["feed"] - self.v["other"]
        if p <= 0:
            ctx.text("TX power must be greater than zero", x, y, 20, "warn")
            return
        p_dbm = 10 * math.log10(p * 1000)
        eirp_dbm = p_dbm + net
        erp_dbm = eirp_dbm - DBD_TO_DBI
        ctx.text("EIRP %s" % fmt_w(10 ** ((eirp_dbm - 30) / 10)), x, y, 30, "hi", bold=True)
        rows = (
            ("Transmitter", "%s  (%.1f dBm)" % (fmt_w(p), p_dbm)),
            ("Antenna gain", "%.2f dBi  /  %.2f dBd" % (gain_dbi, gain_dbi - DBD_TO_DBI)),
            ("Total losses", "%.2f dB" % (self.v["feed"] + self.v["other"])),
            ("Net system gain", "%+.2f dB (vs isotropic)" % net, "ice"),
            None,
            ("EIRP", "%s  (%.1f dBm)" % (fmt_w(10 ** ((eirp_dbm - 30) / 10)), eirp_dbm), "hi"),
            ("ERP (vs dipole)", "%s  (%.1f dBm)" % (fmt_w(10 ** ((erp_dbm - 30) / 10)), erp_dbm), "hi"),
        )
        coax = self._coax_total_loss()
        yy = self._rows(ctx, x, y + 46, rows)
        if coax is not None:
            ctx.text("COAX page: %s, %s at %s MHz = %.2f dB   [C] to use it"
                     % (CABLES[int(self.v["cable"]) % len(CABLES)][0], fmt_len(self.v["len"], self.v["metric"]),
                        fmt_num(self.v["freq"]), coax), x, yy + 6, 14, "teal")
        ctx.text("ERP = EIRP - 2.15 dB. Many licences and exposure limits are written in ERP.",
                 x, yy + 26, 14, "dim")

    def _p_grid(self, ctx, x, y, w, h, fy):
        m = self.v["metric"]
        my = self.v["my"].strip()
        src = None
        if my:
            if grid_valid(my):
                mlat, mlon = grid_to_latlon(my)
                src = "typed"
        else:
            gps = ctx.gps
            fix = gps.fix() if gps is not None else None
            if fix and fix.get("valid"):
                mlat, mlon = fix["lat"], fix["lon"]
                my = to_grid(mlat, mlon, 8)
                src = "GPS, %d sats" % fix.get("sats", 0)
        if src is None:
            why = ("type your locator in the field on the left" if ctx.gps is None
                   else "waiting for a GPS fix... or type your locator on the left")
            if self.v["my"].strip():
                why = "your locator is not valid (e.g. IL18rl)"
            ctx.text("MY LOCATOR", x, y, 16, "dim")
            ctx.text(why, x, y + 26, 20, "warn")
            return
        ctx.text("MY LOCATOR  (%s)" % src, x, y, 16, "dim")
        ctx.text(_pretty_grid(my[:6]), x, y + 20, 56, "hi", bold=True)
        if len(my) > 6:
            ctx.text(my[6:8], x + int(ctx.measure(_pretty_grid(my[:6]), 56)) + 8, y + 48, 26, "dim")
        ctx.text("%.5f, %.5f" % (mlat, mlon), x, y + 84, 16, "txt")

        dx = self.v["dx"].strip()
        yy = y + 124
        if not dx:
            ctx.text("Type a DX locator on the left for distance and bearing.", x, yy, 18, "dim")
            return
        if not grid_valid(dx):
            ctx.text("DX locator is not valid (2, 4, 6 or 8 characters, e.g. JO62qm)", x, yy, 18, "warn")
            return
        dlat, dlon = grid_to_latlon(dx)
        d, b = gc_dist_bearing(mlat, mlon, dlat, dlon)
        lp = 2 * math.pi * R_EARTH_KM - d
        rows = (
            ("DX square centre", "%s   %.4f, %.4f" % (_pretty_grid(dx), dlat, dlon)),
            ("Short path", "%s  at  %03.0f deg" % (fmt_dist(d, m), b), "hi"),
            ("Long path", "%s  at  %03.0f deg" % (fmt_dist(lp, m), (b + 180) % 360), "ice"),
        )
        yy = self._rows(ctx, x, yy, rows, size=22, step=34, label_w=220)
        # compass rose with the short-path bearing
        r = 42
        cx, cy = x + w - r - 40, y + 50
        if cx - r > x + 360:
            ctx.circle(cx, cy, r, "edge")
            for a, lab in ((0, "N"), (90, "E"), (180, "S"), (270, "W")):
                ra = math.radians(a)
                ctx.text(lab, cx + int(math.sin(ra) * (r + 12)) - 5, cy - int(math.cos(ra) * (r + 12)) - 8, 14, "dim")
            rb = math.radians(b)
            ctx.line(cx, cy, cx + int(math.sin(rb) * (r - 4)), cy - int(math.cos(rb) * (r - 4)), "hi", thick=3)
        ctx.text("Distances between square centres - an 8-char locator is good to ~0.5 km.",
                 x, yy + 6, 14, "dim")


def _pretty_grid(g):
    """IL18RL52 -> IL18rl52 (the usual way to write a locator)."""
    g = g.strip()
    return g[:4].upper() + g[4:6].lower() + g[6:8]
