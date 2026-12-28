"""Ham Toolkit - the maths. Pure functions, no drawing, no ctx."""
import math

from htk_data import BANDPLAN, BANDS, SERVICES, WMM2025

C_MPS = 299.792458          # speed of light in m/us, so lambda[m] = C_MPS / f[MHz]
R_EARTH_KM = 6371.0
LEVEL_UNITS = ("dBm", "dBW", "W", "mW", "uV", "dBuV")
DBD_TO_DBI = 2.15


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


def gc_point(lat, lon, bearing, km):
    """Point `km` away along a great circle."""
    d, b, p1 = km / R_EARTH_KM, math.radians(bearing), math.radians(lat)
    p2 = math.asin(math.sin(p1) * math.cos(d) + math.cos(p1) * math.sin(d) * math.cos(b))
    dl = math.atan2(math.sin(b) * math.sin(d) * math.cos(p1), math.cos(d) - math.sin(p1) * math.sin(p2))
    return math.degrees(p2), (lon + math.degrees(dl) + 540.0) % 360.0 - 180.0


# ----------------------------------------------------------------------------- antennas
def moxon(f, dia_mm):
    """Moxon rectangle (L. B. Cebik's fit, free space, 50 ohm): A, B, C, D in metres.
    A = width, B = driver tails, C = gap between tips, D = reflector tails."""
    lam = C_MPS / f
    d1 = math.log10(max(dia_mm, 0.01) / 1000.0 / lam)
    a = -0.0008571428571 * d1 ** 2 - 0.009571428571 * d1 + 0.3398571429
    b = -0.002142857143 * d1 ** 2 - 0.02035714286 * d1 + 0.008285714286
    c = 0.001809523381 * d1 ** 2 + 0.01780952381 * d1 + 0.05164285714
    d = 0.001 * d1 + 0.07178571429
    return a * lam, b * lam, c * lam, d * lam


def magloop(f, circ, dia_mm, watts):
    """Small transmitting loop, round, one turn, copper."""
    lam, w = C_MPS / f, 2 * math.pi * f * 1e6
    r, a = circ / (2 * math.pi), dia_mm / 2000.0
    area = math.pi * r * r
    rr = 320 * math.pi ** 4 * (area / lam ** 2) ** 2
    rs = math.sqrt(math.pi * f * 1e6 * 4e-7 * math.pi / 5.8e7)
    rl = circ / (2 * math.pi * a) * rs
    ind = 4e-7 * math.pi * r * (math.log(8 * r / a) - 2)
    xl = w * ind
    q = xl / (2 * (rr + rl))                      # loaded by a matched transmitter
    amps = math.sqrt(watts / (rr + rl))
    eff = rr / (rr + rl)
    return {"L": ind, "C": 1 / (w * xl), "Rr": rr, "Rl": rl, "eff": eff, "q": q, "bw": f * 1000 / q,
            "vpk": amps * xl * math.sqrt(2), "amps": amps, "size": circ / lam, "dia": 2 * r}


def l_match(r, x, z0=50.0):
    """Two-element matches from r+jx to z0: list of (order, first, second) with order
    'shunt' (susceptance at the load, then series reactance) or 'series' (the reverse)."""
    out = []
    if r <= 0:
        return out
    if r >= z0:
        root = math.sqrt(r / z0) * math.sqrt(max(0.0, r * r + x * x - z0 * r))
        for s in (1, -1):
            b = (x + s * root) / (r * r + x * x)
            xs = -x if abs(b) < 1e-12 else 1 / b + x * z0 / r - z0 / (b * r)
            out.append(("shunt", b, xs))
    else:
        root = math.sqrt(r * (z0 - r))
        for s in (1, -1):
            out.append(("series", s * root - x, s * math.sqrt((z0 - r) / r) / z0))
    return out


def reactance_part(kind, val, f):
    """('L', henry) / ('C', farad) / None for a series reactance or a shunt susceptance."""
    w = 2 * math.pi * f * 1e6
    if abs(val) < 1e-9:
        return None
    if kind == "series":
        return ("L", val / w) if val > 0 else ("C", -1 / (w * val))
    return ("C", val / w) if val > 0 else ("L", -1 / (w * val))


# ----------------------------------------------------------------------------- filters, coils
def lpf_g(n, cheb_db=None):
    """Prototype g1..gn, odd n. cheb_db None = Butterworth, else ripple in dB."""
    if cheb_db is None:
        return [2 * math.sin((2 * k - 1) * math.pi / (2 * n)) for k in range(1, n + 1)]
    beta = math.log(1 / math.tanh(cheb_db / 17.37))
    gam = math.sinh(beta / (2 * n))
    a = [math.sin((2 * k - 1) * math.pi / (2 * n)) for k in range(1, n + 1)]
    b = [gam ** 2 + math.sin(k * math.pi / n) ** 2 for k in range(1, n + 1)]
    g = [2 * a[0] / gam]
    for k in range(1, n):
        g.append(4 * a[k - 1] * a[k] / (b[k - 1] * g[-1]))
    return g


def lpf_atten(n, cheb_db, ratio):
    """Attenuation in dB at f / f_cutoff = ratio (ideal parts)."""
    if cheb_db is None:
        return 10 * math.log10(1 + ratio ** (2 * n))
    e2 = 10 ** (cheb_db / 10) - 1
    t = math.cos(n * math.acos(ratio)) if ratio <= 1 else math.cosh(n * math.acosh(ratio))
    return 10 * math.log10(1 + e2 * t * t)


def lpf_parts(g, fc, z0=50.0):
    """Pi network: shunt C first. [('C', F), ('L', H), ...]"""
    w = 2 * math.pi * fc * 1e6
    return [("C", v / (w * z0)) if i % 2 == 0 else ("L", v * z0 / w) for i, v in enumerate(g)]


def air_coil_turns(uh, dia_mm, pitch_mm):
    """Wheeler, single layer. Turns (float) for an inductance; dia is the mean diameter."""
    r, p = dia_mm / 2 / 25.4, pitch_mm / 25.4
    k = 10 * p * uh
    return (k + math.sqrt(k * k + 36 * r ** 3 * uh)) / (2 * r * r)


def skin_depth_mm(f):
    return 0.0661 / math.sqrt(f)


# ----------------------------------------------------------------------------- exposure
def exposure_limit(f, occupational=False):
    """E field reference level in V/m (1999/519/EC and ICNIRP 1998), None out of range."""
    if not 0.15 <= f <= 300000:
        return None
    if occupational:
        return (610.0 if f < 1 else 610.0 / f if f < 10 else 61.0 if f < 400
                else 3.0 * math.sqrt(f) if f < 2000 else 137.0)
    return (87.0 if f < 1 else 87.0 / math.sqrt(f) if f < 10 else 28.0 if f < 400
            else 1.375 * math.sqrt(f) if f < 2000 else 61.0)


# ----------------------------------------------------------------------------- links
def fspl(f, km):
    return 32.45 + 20 * math.log10(f) + 20 * math.log10(max(km, 1e-6))


def fresnel1(f, d1, d2):
    """First Fresnel zone radius in m; distances in km."""
    d = d1 + d2
    return 0.0 if d <= 0 else math.sqrt(C_MPS / f * d1 * d2 * 1000.0 / d)


def bulge(d1, d2):
    """Earth bulge in m between two points (km), 4/3 earth."""
    return d1 * d2 * 1e6 / (2 * R_EARTH_KM * 1000 * 4 / 3)


def lora(sf, bw_khz, cr, payload, preamble=16):
    """Semtech AN1200.13 airtime. cr = 5..8 for 4/5..4/8."""
    ts = 2 ** sf / (bw_khz * 1000.0)
    de = 1 if ts >= 0.016 else 0
    sym = 8 + max(math.ceil((8 * payload - 4 * sf + 28 + 16) / (4.0 * (sf - 2 * de))) * cr, 0)
    air = (preamble + 4.25 + sym) * ts
    snr = -7.5 - 2.5 * (sf - 7)
    return {"tsym": ts, "air": air, "ldro": bool(de), "bps": sf * (4.0 / cr) / ts,
            "snr": snr, "sens": -174 + 10 * math.log10(bw_khz * 1000) + 6 + snr}


# ----------------------------------------------------------------------------- sky
def _rot(ra, dec, t):
    """RA/dec (deg) -> the sub-point on earth (lat, lon) at unix time t."""
    gmst = (18.697374558 + 24.06570982441908 * (t - 946728000.0) / 86400.0) * 15.0
    return dec, (ra - gmst + 180.0) % 360.0 - 180.0


def _ecl(lam, beta, eps):
    l, b, e = math.radians(lam), math.radians(beta), math.radians(eps)
    dec = math.asin(math.sin(b) * math.cos(e) + math.cos(b) * math.sin(e) * math.sin(l))
    ra = math.atan2(math.cos(b) * math.sin(l) * math.cos(e) - math.sin(b) * math.sin(e), math.cos(b) * math.cos(l))
    return math.degrees(ra), math.degrees(dec)


def sun_point(t):
    d = (t - 946728000.0) / 86400.0
    g = math.radians(357.529 + 0.98560028 * d)
    lam = 280.459 + 0.98564736 * d + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g)
    ra, dec = _ecl(lam, 0.0, 23.439 - 0.00000036 * d)
    return _rot(ra, dec, t)


def moon_point(t):
    """Low-precision lunar theory (Astronomical Almanac), good to about half a degree."""
    T = (t - 946728000.0) / 86400.0 / 36525.0
    s = lambda a, b: math.sin(math.radians(a + b * T))
    lam = (218.32 + 481267.881 * T + 6.29 * s(135.0, 477198.87) - 1.27 * s(259.3, -413335.36)
           + 0.66 * s(235.7, 890534.22) + 0.21 * s(269.9, 954397.74) - 0.19 * s(357.5, 35999.05)
           - 0.11 * s(186.5, 966404.03))
    beta = (5.13 * s(93.3, 483202.02) + 0.28 * s(228.2, 960400.89) - 0.28 * s(318.3, 6003.15)
            - 0.17 * s(217.6, -407332.21))
    ra, dec = _ecl(lam, beta, 23.439)
    return _rot(ra, dec, t)


def elevation(lat, lon, sub):
    """Elevation (deg) of a far body whose sub-point is `sub`."""
    p, q, dl = math.radians(lat), math.radians(sub[0]), math.radians(lon - sub[1])
    return math.degrees(math.asin(max(-1.0, min(1.0, math.sin(p) * math.sin(q)
                                                + math.cos(p) * math.cos(q) * math.cos(dl)))))


def moon_azel(lat, lon, t):
    sub = moon_point(t)
    el = elevation(lat, lon, sub)
    el -= 0.95 * math.cos(math.radians(el))            # parallax: the moon is close
    return gc_dist_bearing(lat, lon, *sub)[1], el


def sun_events(lat, lon, t):
    """Next sunrise and sunset after t (unix) within 24 h, None if there is none."""
    rise = sset = None
    alt = lambda u: elevation(lat, lon, sun_point(u)) + 0.833
    a, step = alt(t), 900.0
    for i in range(96):
        u0, b = t + i * step, alt(t + (i + 1) * step)
        if (a < 0) != (b < 0):
            lo, hi = u0, u0 + step
            for _ in range(8):
                mid = (lo + hi) / 2
                if (alt(mid) < 0) == (a < 0):
                    lo = mid
                else:
                    hi = mid
            if a < 0 and rise is None:
                rise = hi
            elif a >= 0 and sset is None:
                sset = hi
        a = b
    return rise, sset


def dish(lat, lon, sat_lon):
    """Geostationary look angles: true azimuth, elevation, LNB skew (deg)."""
    p, dl = math.radians(lat), math.radians(sat_lon - lon)
    cosb = math.cos(p) * math.cos(dl)
    el = math.degrees(math.atan2(cosb - 6378.137 / 42164.0, math.sqrt(max(1e-12, 1 - cosb * cosb))))
    az = gc_dist_bearing(lat, lon, 0.0, sat_lon)[1]
    skew = math.degrees(math.atan2(math.sin(dl), math.tan(p))) if abs(lat) > 1e-6 else 90.0
    if lat < 0:
        skew = math.degrees(math.atan2(-math.sin(dl), -math.tan(p)))
    return az, el, skew


# ----------------------------------------------------------------------------- magnetic declination
_WMM = [tuple(float(v) for v in ln.split(",")) for ln in WMM2025.split()]


def declination(lat, lon, t):
    """Magnetic declination (deg, east positive) at sea level, World Magnetic Model 2025."""
    dt = min(max((t - 1735689600.0) / 31557600.0, 0.0), 5.0)
    lat = min(max(lat, -89.9), 89.9)
    a, f = 6378.137, 1 / 298.257223563
    e2, p = f * (2 - f), math.radians(lat)
    rc = a / math.sqrt(1 - e2 * math.sin(p) ** 2)
    x, z = rc * math.cos(p), rc * (1 - e2) * math.sin(p)
    r = math.hypot(x, z)
    pg = math.asin(z / r)                              # geocentric latitude
    ct, st, lam = math.sin(pg), math.cos(pg), math.radians(lon)
    P, dP = {(0, 0): 1.0}, {(0, 0): 0.0}               # Schmidt semi-normalised, d/dtheta
    for n in range(1, 13):
        for m in range(n + 1):
            if m == n:
                k = math.sqrt(1 - 1 / (2.0 * n)) if n > 1 else 1.0
                P[n, m] = k * st * P[n - 1, m - 1]
                dP[n, m] = k * (st * dP[n - 1, m - 1] + ct * P[n - 1, m - 1])
            else:
                k1 = (2 * n - 1) / math.sqrt(n * n - m * m)
                k2 = math.sqrt(((n - 1) ** 2 - m * m) / float(n * n - m * m)) if n > 1 else 0.0
                P[n, m] = k1 * ct * P[n - 1, m] - k2 * P.get((n - 2, m), 0.0)
                dP[n, m] = k1 * (ct * dP[n - 1, m] - st * P[n - 1, m]) - k2 * dP.get((n - 2, m), 0.0)
    bn = be = bd = 0.0
    for n, m, g, h, gd, hd in _WMM:
        n, m, g, h = int(n), int(m), g + dt * gd, h + dt * hd
        q = (6371.2 / r) ** (n + 2)
        c, s = math.cos(m * lam), math.sin(m * lam)
        bn += q * (g * c + h * s) * dP[n, m]
        be += q * m * (g * s - h * c) * P[n, m] / st
        bd -= q * (n + 1) * (g * c + h * s) * P[n, m]
    d = pg - p
    north = bn * math.cos(d) - bd * math.sin(d)
    return math.degrees(math.atan2(be, north))


# ----------------------------------------------------------------------------- direction finding
def fix_from_bearings(shots):
    """Least-squares crossing of bearings [(lat, lon, true bearing)].
    -> (lat, lon, rms km, crossing angle deg, all_in_front) or None."""
    if len(shots) < 2:
        return None
    la0 = sum(s[0] for s in shots) / len(shots)
    lo0 = shots[0][1]
    kx, ky = 111.32 * math.cos(math.radians(la0)), 110.57
    a = b = c = u = v = 0.0
    pts, cross = [], 0.0
    for la, lo, br in shots:
        th = math.radians(br)
        x, y = ((lo - lo0 + 540) % 360 - 180) * kx, (la - la0) * ky
        nx, ny = math.cos(th), -math.sin(th)
        k = nx * x + ny * y
        a, b, c = a + nx * nx, b + nx * ny, c + ny * ny
        u, v = u + nx * k, v + ny * k
        for _, _, o in pts:
            ang = abs((br - o + 90) % 180 - 90)
            cross = max(cross, ang)
        pts.append((x, y, br))
    det = a * c - b * b
    if abs(det) < 1e-6:
        return None
    x, y = (c * u - b * v) / det, (a * v - b * u) / det
    err, front = 0.0, True
    for px, py, br in pts:
        th = math.radians(br)
        err += (math.cos(th) * (x - px) - math.sin(th) * (y - py)) ** 2
        front = front and math.sin(th) * (x - px) + math.cos(th) * (y - py) > 0
    lat = la0 + y / ky
    if abs(lat) > 89:
        return None
    return lat, lo0 + x / kx, math.sqrt(err / len(pts)), cross, front
