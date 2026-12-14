"""Ham Toolkit - a field calculator for radio amateurs, for WatchDogsGo NG.

Seven pages, LEFT / RIGHT to turn ([H] or ? shows the help card, also on first run):

  ANTENNA  wire lengths for a frequency: half-wave dipole (and each leg), quarter-wave
           ground plane + radials, 5/8 vertical, J-pole, with the IARU Region 1 band,
           and a drawing of the chosen antenna with its live dimensions.
  BANDS    IARU Region 1 band plan segment for the frequency (CW / digital / SSB / FM /
           beacons / satellite) on a band bar, and where the 2nd..5th harmonics land -
           another ham band, FM broadcast, airband, GNSS, Wi-Fi... - with a low-pass hint.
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
C on the ERP page copies the feedline loss from the COAX page, B jumps to the next
ham band (ANTENNA, BANDS, COAX). For a negative value
(dBm, dB) type the digits and press - to flip the sign: 7 3 - ENTER = -73.

Pure stdlib + ctx. Permission: gps (optional - only the GRID page uses it).
"""
import math

C_MPS = 299.792458          # speed of light in m/us, so lambda[m] = C_MPS / f[MHz]
R_EARTH_KM = 6371.0
SAVE_FILE = "state.json"

TABS = ("ANTENNA", "BANDS", "SWR", "dBm", "COAX", "ERP", "GRID")
_TABS_V1 = ("ANTENNA", "SWR", "dBm", "COAX", "ERP", "GRID")      # saved page index in 1.0.x
FREQ_PAGES = ("ANTENNA", "BANDS", "COAX")

# IARU Region 1 amateur bands (MHz). National allocations differ - check your licence.
BANDS = (
    ("2200m", 0.1357, 0.1378), ("630m", 0.472, 0.479), ("160m", 1.810, 2.000),
    ("80m", 3.500, 3.800), ("60m", 5.3515, 5.3665), ("40m", 7.000, 7.200),
    ("30m", 10.100, 10.150), ("20m", 14.000, 14.350), ("17m", 18.068, 18.168),
    ("15m", 21.000, 21.450), ("12m", 24.890, 24.990), ("10m", 28.000, 29.700),
    ("6m", 50.000, 52.000), ("4m", 70.000, 70.500), ("2m", 144.000, 146.000),
    ("70cm", 430.000, 440.000), ("23cm", 1240.0, 1300.0), ("13cm", 2300.0, 2450.0),
)

# IARU Region 1 band plan, simplified to the main segments (MHz). Many national plans
# differ in detail (and 60m / 4m / 70cm / 13cm vary a lot): check your own licence.
CW, DIG, SSB, FM, BCN, SAT, ALL = "CW", "Digital", "SSB / phone", "FM", "Beacons", "Satellite", "All modes"
BANDPLAN = {
    "160m": ((1.810, 1.838, CW), (1.838, 1.843, DIG), (1.843, 2.000, SSB)),
    "80m": ((3.500, 3.570, CW), (3.570, 3.600, DIG), (3.600, 3.800, SSB)),
    "60m": ((5.3515, 5.354, CW), (5.354, 5.366, ALL), (5.366, 5.3665, "Weak signal")),
    "40m": ((7.000, 7.040, CW), (7.040, 7.060, DIG), (7.060, 7.200, SSB)),
    "30m": ((10.100, 10.130, CW), (10.130, 10.150, DIG)),
    "20m": ((14.000, 14.070, CW), (14.070, 14.099, DIG), (14.099, 14.101, BCN), (14.101, 14.350, SSB)),
    "17m": ((18.068, 18.095, CW), (18.095, 18.109, DIG), (18.109, 18.111, BCN), (18.111, 18.168, SSB)),
    "15m": ((21.000, 21.070, CW), (21.070, 21.149, DIG), (21.149, 21.151, BCN), (21.151, 21.450, SSB)),
    "12m": ((24.890, 24.915, CW), (24.915, 24.929, DIG), (24.929, 24.931, BCN), (24.931, 24.990, SSB)),
    "10m": ((28.000, 28.070, CW), (28.070, 28.190, DIG), (28.190, 28.225, BCN), (28.225, 29.000, SSB),
            (29.000, 29.200, ALL), (29.200, 29.300, DIG), (29.300, 29.510, SAT), (29.510, 29.700, FM)),
    "6m": ((50.000, 50.100, CW), (50.100, 50.400, SSB), (50.400, 50.500, BCN), (50.500, 52.000, ALL)),
    "4m": ((70.000, 70.500, ALL),),
    "2m": ((144.000, 144.025, SAT), (144.025, 144.150, CW), (144.150, 144.400, SSB), (144.400, 144.490, BCN),
           (144.490, 144.794, ALL), (144.794, 144.990, DIG), (144.990, 145.194, "FM repeater in"),
           (145.194, 145.594, "FM simplex"), (145.594, 145.800, "FM repeater out"), (145.800, 146.000, SAT)),
    "70cm": ((430.000, 432.000, ALL), (432.000, 432.100, CW), (432.100, 432.400, SSB), (432.400, 432.490, BCN),
             (432.490, 433.000, ALL), (433.000, 433.400, "FM repeater in"), (433.400, 434.000, "FM simplex"),
             (434.000, 435.000, ALL), (435.000, 438.000, SAT), (438.000, 440.000, "FM / digital / ATV")),
    "23cm": ((1240.0, 1296.0, ALL), (1296.0, 1296.150, CW), (1296.150, 1296.800, SSB),
             (1296.800, 1296.994, BCN), (1296.994, 1300.0, ALL)),
    "13cm": ((2300.0, 2450.0, ALL),),
}
MODE_COLOR = {CW: "teal", DIG: "purple", SSB: "ice", BCN: "warn", SAT: "magenta", ALL: "dim",
              "Weak signal": "warn"}

# Non-amateur services a harmonic could land in (MHz) - the ones worth a warning.
SERVICES = (
    (0.5265, 1.6065, "MW broadcast"), (5.900, 6.200, "SW broadcast 49m"), (7.200, 7.450, "SW broadcast 41m"),
    (9.400, 9.900, "SW broadcast 31m"), (11.600, 12.100, "SW broadcast 25m"),
    (13.570, 13.870, "SW broadcast 22m"), (15.100, 15.800, "SW broadcast 19m"),
    (17.480, 17.900, "SW broadcast 16m"), (21.450, 21.850, "SW broadcast 13m"),
    (25.670, 26.100, "SW broadcast 11m"), (26.965, 27.405, "CB 27 MHz"),
    (87.5, 108.0, "FM broadcast"), (108.0, 117.975, "aero radionav (VOR/ILS)"),
    (117.975, 137.0, "airband"), (137.0, 138.0, "weather satellites"), (156.0, 162.05, "marine VHF"),
    (174.0, 240.0, "DAB / TV band III"), (433.05, 434.79, "ISM 433"), (446.0, 446.2, "PMR446"),
    (470.0, 694.0, "DVB-T television"), (791.0, 821.0, "LTE 800 downlink"), (832.0, 862.0, "LTE 800 uplink"),
    (863.0, 870.0, "ISM / LoRa 868"), (880.0, 915.0, "GSM 900 uplink"), (925.0, 960.0, "GSM 900 downlink"),
    (1088.0, 1092.0, "ADS-B 1090"), (1164.0, 1215.0, "GNSS L5 / E5"), (1559.0, 1610.0, "GNSS L1 (GPS)"),
    (1805.0, 1880.0, "LTE 1800 downlink"), (2110.0, 2170.0, "LTE 2100 downlink"),
    (2400.0, 2483.5, "Wi-Fi / Bluetooth 2.4"), (2500.0, 2690.0, "LTE 2600"), (3400.0, 3800.0, "5G n78"),
    (5150.0, 5850.0, "Wi-Fi 5 GHz"),
)

ANT_TYPES = ("Dipole", "Ground plane", "5/8 vertical", "J-pole")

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
    "metric": True, "ant": 0, "help_seen": False,
}


# ----------------------------------------------------------------------------- maths
def band_of(f):
    for name, lo, hi in BANDS:
        if lo <= f <= hi:
            return name
    return None


def segment_of(f):
    """(band, (lo, hi, mode)) for a frequency, or (band, None) / (None, None)."""
    band = band_of(f)
    for seg in BANDPLAN.get(band, ()):
        if seg[0] <= f < seg[1] or (f == seg[1] and seg is BANDPLAN[band][-1]):
            return band, seg
    return band, None


def lands_in(f):
    """Names of the ham band and services a frequency falls in."""
    out = []
    b = band_of(f)
    if b:
        out.append(b + " ham band")
    out += [name for lo, hi, name in SERVICES if lo <= f <= hi]
    return out


def next_band(f, step=1):
    """Centre of the next (or previous) ham band from f."""
    centres = [(lo + hi) / 2.0 for _, lo, hi in BANDS if lo >= 1.8]
    if step > 0:
        nxt = [c for c in centres if c > f + 1e-9]
        return nxt[0] if nxt else centres[0]
    prv = [c for c in centres if c < f - 1e-9]
    return prv[-1] if prv else centres[-1]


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
     Field("vf", "Wire velocity factor", step=0.01, lo=0.5, hi=1.0),
     Field("ant", "Drawing", kind="choice", choices=ANT_TYPES)),
    (Field("freq", "Frequency", unit="MHz", step=_freq_step, lo=0.01, hi=100000),),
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
        page = saved.get("page", 0)
        page = page if isinstance(page, int) else 0
        if saved and saved.get("layout") != 2:             # state written by 1.0.x
            page = TABS.index(_TABS_V1[page % len(_TABS_V1)])
        self.page = page % len(TABS)
        self.help = not self.v["help_seen"]                 # the help card opens on first run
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

    def _page_name(self):
        return TABS[self.page]

    def _handle_keys(self, ctx):
        f = self._field()
        nfields = len(PAGE_FIELDS[self.page])
        chars = ctx.chars()

        # help card: '?' anywhere, H except while typing a locator (H is a locator letter)
        want_help = "?" in chars or (f.kind != "text" and ctx.key_pressed("h"))
        if self.help:
            if want_help or ctx.key_pressed("enter") or ctx.key_pressed("space") \
                    or ctx.key_pressed("left") or ctx.key_pressed("right"):
                self.help = False
                if not self.v["help_seen"]:
                    self.v["help_seen"] = True
                    self.dirty = True
            return                                       # the card swallows every other key
        if want_help:
            self._commit(ctx)
            self.help = True
            return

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
        if self._page_name() in FREQ_PAGES and ctx.key_pressed("b"):
            self._commit(ctx)
            self.v["freq"] = round(next_band(self.v["freq"]), 4)
            self.dirty = True
            self._say(ctx, "jumped to the %s band" % band_of(self.v["freq"]))
        if self._page_name() == "ERP" and ctx.key_pressed("c"):
            self._commit(ctx)
            loss = self._coax_total_loss()
            if loss is not None:
                self._set(ctx, PAGE_FIELDS[TABS.index("ERP")][1], round(loss, 2))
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
        data["layout"] = 2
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
        out_x = max(340, min(560, int(w * 0.455)))        # 560 on the uConsole's 1232 px
        fh = self._draw_fields(ctx, 0, top, out_x - 40)
        ctx.rect(out_x - 20, top, 1, h - top - 40, "edge")
        page = TABS[self.page]
        if page == "ANTENNA" and h - 64 - (fh + 16) >= 150:
            self._draw_antenna(ctx, 0, fh + 16, out_x - 40, h - 64 - (fh + 16))
        draw = {"ANTENNA": self._p_antenna, "BANDS": self._p_bands, "SWR": self._p_swr,
                "dBm": self._p_dbm, "COAX": self._p_coax, "ERP": self._p_erp,
                "GRID": self._p_grid}[page]
        draw(ctx, out_x, top, w - out_x, h - top - 40, fh)

        if self.msg and ctx.now() - self.msg_t < 3.0:
            ctx.text(self.msg, 0, h - 52, 16, "warn")
        f = self._field()
        if f.kind == "text":
            hint = "[UP/DOWN] field  type letters+digits  [BKSP] delete"
        elif f.kind == "choice":
            hint = "[UP/DOWN] field  [-/+] or [ENTER] change"
        else:
            hint = "[UP/DOWN] field  number + [ENTER]  [-/+] nudge"
        extra = ""
        if page == "ERP":
            extra = "  [C] coax loss"
        elif page in FREQ_PAGES:
            extra = "  [B] next band"
        ctx.text("[LEFT/RIGHT] page  " + hint + "  [U] units" + extra + "  [H] help  [ESC] back",
                 0, h - 24, 15, "dim")
        if self.help:
            self._draw_help(ctx, w, h)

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
        tw = min(w - 16, 600)
        c1, c2, c3, c4 = (int(tw * k) for k in (0.25, 0.433, 0.6, 0.867))
        ctx.text("CABLE", x, ty, 14, "dim")
        ctx.text("dB/100m", x + c1, ty, 14, "dim")
        ctx.text("LOSS", x + c2, ty, 14, "dim")
        ctx.text("OUT of 100 W", x + c3, ty, 14, "dim")
        ctx.text("VF", x + c4, ty, 14, "dim")
        ty += 22
        for i, (cn, cvf, cpts) in enumerate(CABLES):
            per = cable_loss_per_100m(cpts, f)
            loss = per * length / 100.0
            on = i == ci
            if on:
                ctx.rect(x - 6, ty - 3, tw, 24, "edge", alpha=200)
            col = "hi" if on else "txt"
            ctx.text(cn, x, ty, 17, col, bold=on)
            ctx.text("%.1f" % per, x + c1, ty, 17, col)
            ctx.text("%.2f dB" % loss, x + c2, ty, 17, col)
            ctx.text("%.1f W" % (100 * 10 ** (-loss / 10.0)), x + c3, ty, 17, col)
            ctx.text("%.2f" % cvf, x + c4, ty, 17, col)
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

    # ---------------------------------------------------------------- BANDS page
    def _p_bands(self, ctx, x, y, w, h, fy):
        f = self.v["freq"]
        band, seg = segment_of(f)
        if band:
            ctx.text("%s MHz  -  %s band" % (fmt_num(f), band), x, y, 22, "success", bold=True)
            if seg:
                ctx.text("Segment: %s   (%s - %s MHz)" % (seg[2], fmt_num(seg[0]), fmt_num(seg[1])),
                         x, y + 32, 18, _mode_color(seg[2]))
            else:
                ctx.text("Between band plan segments", x, y + 32, 18, "warn")
        else:
            ctx.text("%s MHz  -  outside the ham bands" % fmt_num(f), x, y, 22, "warn", bold=True)
            ctx.text("[B] jumps to the next ham band", x, y + 32, 18, "dim")

        hy = y + 70
        plan = BANDPLAN.get(band)
        if plan:
            bx, bw, by, bh = x, w - 30, y + 72, 30
            lo, hi = plan[0][0], plan[-1][1]
            span = hi - lo
            modes = []
            for s0, s1, mode in plan:
                sx = bx + int((s0 - lo) / span * bw)
                sw = max(2, int((s1 - s0) / span * bw))
                col = _mode_color(mode)
                ctx.rect(sx, by, sw, bh, col, alpha=150)
                if mode not in modes:
                    modes.append(mode)
            px = bx + int(min(max((f - lo) / span, 0.0), 1.0) * bw)
            ctx.rect(px - 2, by - 8, 4, bh + 16, "hi")
            ctx.text(fmt_num(lo), bx, by + bh + 4, 13, "dim")
            ctx.text(fmt_num(hi), bx + bw - int(ctx.measure(fmt_num(hi), 13)), by + bh + 4, 13, "dim")
            lx, ly = bx, by + bh + 26
            for mode in modes:
                lw = int(ctx.measure(mode, 14)) + 30
                if lx + lw > bx + bw:
                    lx, ly = bx, ly + 20
                ctx.rect(lx, ly + 3, 12, 12, _mode_color(mode), alpha=150)
                ctx.text(mode, lx + 18, ly, 14, "txt")
                lx += lw
            hy = ly + 34

        ctx.text("HARMONICS - where your transmitter's spurious outputs land", x, hy, 15, "dim")
        hy += 24
        for n in range(2, 6):
            fh = f * n
            where = lands_in(fh)
            other = [p for p in where if not p.endswith("ham band")]
            col = "danger" if other else ("warn" if where else "success")
            ctx.text("%dx" % n, x, hy, 19, "dim", bold=True)
            ctx.text("%s MHz" % fmt_num(round(fh, 4)), x + 44, hy, 19, "hi")
            ctx.text(", ".join(where) if where else "clear of the listed services",
                     x + 210, hy, 19, col, bold=bool(where))
            hy += 30
        ctx.text("Low-pass filter: pass %s MHz, cut off well below %s MHz (2nd harmonic)."
                 % (fmt_num(f), fmt_num(round(2 * f, 3))), x, hy + 4, 15, "teal")
        ctx.text("IARU Region 1 plan, simplified - national plans differ. Main services only.",
                 x, hy + 26, 14, "dim")

    # ---------------------------------------------------------------- antenna drawing
    @staticmethod
    def _dim_h(ctx, x1, x2, y, label, col="ice", at=0.5):
        ctx.line(x1, y, x2, y, col)
        ctx.line(x1, y - 5, x1, y + 5, col)
        ctx.line(x2, y - 5, x2, y + 5, col)
        tw = int(ctx.measure(label, 15))
        ctx.text(label, x1 + int((x2 - x1) * at) - tw // 2, y - 21, 15, col, bold=True)

    @staticmethod
    def _dim_v(ctx, x, y1, y2, label, col="ice", left=False):
        ctx.line(x, y1, x, y2, col)
        ctx.line(x - 5, y1, x + 5, y1, col)
        ctx.line(x - 5, y2, x + 5, y2, col)
        tw = int(ctx.measure(label, 15))
        ctx.text(label, x - tw - 8 if left else x + 8, (y1 + y2) // 2 - 9, 15, col, bold=True)

    def _draw_antenna(self, ctx, x, y, w, h):
        f, vf, m = self.v["freq"], self.v["vf"], self.v["metric"]
        lam = C_MPS / f
        kind = ANT_TYPES[int(self.v["ant"]) % len(ANT_TYPES)]
        ctx.rect(x, y, w, h, "edge", alpha=60)
        ctx.text(kind.upper() + "  at  %s MHz" % fmt_num(f), x + 12, y + 8, 15, "dim", bold=True)
        ctx.text("[-/+] on Drawing", x + w - 12 - int(ctx.measure("[-/+] on Drawing", 13)), y + 10, 13, "dim")
        L = lambda k: fmt_len(lam * k * vf, m)
        if kind == "Dipole":
            cy = y + h // 2 + 6
            x1, x2, cx = x + 34, x + w - 34, x + w // 2
            ctx.line(x1, cy, cx - 7, cy, "hi", thick=3)
            ctx.line(cx + 7, cy, x2, cy, "hi", thick=3)
            ctx.rect(cx - 7, cy - 7, 14, 14, "warn")
            ctx.circle(x1, cy, 4, "dim")
            ctx.circle(x2, cy, 4, "dim")
            ctx.line(cx, cy + 7, cx, y + h - 16, "teal", thick=3)
            ctx.text("coax", cx + 8, y + h - 34, 14, "teal")
            self._dim_h(ctx, x1, cx, cy - 30, "leg " + L(0.25))
            self._dim_h(ctx, cx, x2, cy - 30, "leg " + L(0.25))
            self._dim_h(ctx, x1, x2, cy + 50, "total " + L(0.5), "hi", at=0.25)
            return
        if kind == "J-pole":
            ty, by = y + 40, y + h - 34
            H = by - ty
            lx = x + int(w * 0.42)
            sx = lx + 28
            sy = by - H // 3
            ctx.line(lx, ty, lx, by, "hi", thick=3)
            ctx.line(sx, sy, sx, by, "hi", thick=3)
            ctx.line(lx, by, sx, by, "hi", thick=3)
            tap = by - max(8, int(H * 0.05 / 0.75))
            ctx.circle(lx, tap, 4, "warn")
            ctx.circle(sx, tap, 4, "warn")
            ctx.line(sx + 4, tap, x + int(w * 0.82), tap, "teal", thick=3)
            ctx.line(x + int(w * 0.82), tap, x + int(w * 0.82), y + h - 8, "teal", thick=3)
            ctx.text("coax", x + int(w * 0.82) - 42, y + h - 24, 14, "teal")
            self._dim_v(ctx, lx - 26, ty, by, "long " + L(0.75), left=True)
            self._dim_v(ctx, sx + 26, sy, tap - 14, "stub " + L(0.25))
            ctx.text("feed tap ~" + fmt_len(lam * 0.05, m) + " up", sx + 40, tap + 6, 14, "warn")
            return
        # verticals: ground plane and 5/8 with radials
        bx, by = x + w // 2, y + int(h * 0.68)
        ty = y + 40
        coil = kind == "5/8 vertical"
        rad_top = by - (30 if coil else 0)
        ctx.line(bx, ty, bx, rad_top, "hi", thick=3)
        if coil:
            zz = 6
            for i in range(6):
                ya, yb = rad_top + i * 5, rad_top + (i + 1) * 5
                ctx.line(bx - zz if i % 2 else bx + zz, ya, bx + zz if i % 2 else bx - zz, yb, "warn", thick=2)
            ctx.text("matching coil", bx + 14, by - 26, 13, "warn")
        ctx.circle(bx, by, 4, "warn")
        rw, rh = int(w * 0.40), int(h * 0.20)
        for dx, dy, c in ((-rw, rh, "txt"), (rw, rh, "txt"), (-rw // 2, rh // 2, "dim"), (rw // 2, rh // 2, "dim")):
            ctx.line(bx, by, bx + dx, by + dy, c, thick=2)
        ctx.line(bx, by + 4, bx, y + h - 8, "teal", thick=3)
        ctx.text("coax", bx + 8, y + h - 26, 14, "teal")
        self._dim_v(ctx, bx + 30, ty, rad_top, ("radiator " + L(0.625)) if coil else ("radiator " + L(0.25)))
        ctx.text("4 radials " + fmt_len(lam / 4 * vf * 1.05, m), x + 12, by + rh - 4, 15, "ice", bold=True)

    # ---------------------------------------------------------------- help card
    def _draw_help(self, ctx, w, h):
        x0, y0, pw, ph = 30, 24, w - 60, h - 48
        ctx.rect(x0, y0, pw, ph, "void", alpha=245)
        ctx.rect(x0, y0, pw, ph, "teal", fill=False)
        x, y = x0 + 28, y0 + 18
        ctx.text("HAM TOOLKIT - HELP", x, y, 26, "ice", bold=True)
        ctx.text("v1.1 - by h0tbyt3 (EA8)", x + int(ctx.measure("HAM TOOLKIT - HELP", 26)) + 20, y + 8, 15, "dim")
        y += 46
        pages = (
            ("ANTENNA", "antenna lengths for a frequency, with a drawing and its dimensions"),
            ("BANDS", "band plan segment, and where the 2nd..5th harmonics land"),
            ("SWR", "SWR <-> return / mismatch loss - or type fwd + ref watts off your meter"),
            ("dBm", "dBm, W, uV, dBuV, volts on 50 ohm and the S-meter reading"),
            ("COAX", "loss of 8 cables at your frequency and length, stub lengths"),
            ("ERP", "TX power, losses and antenna gain -> ERP and EIRP"),
            ("GRID", "your locator from the GPS, distance and bearing to any locator"),
        )
        for name, desc in pages:
            ctx.text(name, x, y, 20, "teal", bold=True)
            ctx.text(desc, x + 120, y, 20, "txt")
            y += 32
        y += 18
        keys = (
            "LEFT / RIGHT  page        UP / DOWN  field        ESC  leave the extra",
            "Type a number + ENTER.  - / +  nudge a value or change a choice.",
            "Negative values: type the digits, then -   (7 3 - ENTER = -73 dBm)",
            "B  next ham band     C  coax loss into ERP     U  metric / imperial",
            "Everything you type is kept between sessions.",
        )
        for k in keys:
            ctx.text(k, x, y, 19, "ice")
            y += 29
        ctx.text("press  H,  ?  or  ENTER  to close", x, y0 + ph - 34, 18, "warn", bold=True)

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


def _mode_color(mode):
    if mode in MODE_COLOR:
        return MODE_COLOR[mode]
    return "success" if "FM" in mode else "txt"


def _pretty_grid(g):
    """IL18RL52 -> IL18rl52 (the usual way to write a locator)."""
    g = g.strip()
    return g[:4].upper() + g[4:6].lower() + g[6:8]
