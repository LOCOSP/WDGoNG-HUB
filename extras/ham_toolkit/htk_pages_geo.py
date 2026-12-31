"""Ham Toolkit - GRID, MAP, BEACONS, PREFIX, DISH and FOX pages."""
import math

import htk_dxcc as dxcc
import htk_math as hm
from htk_data import BEACON_FREQS, BEACONS, SATS
from htk_ui import DX, MYGRID, Field, Page, fmt_dist, here_or_note, hm_utc, path_mood, pretty_grid

GROUP = "THE WORLD"


def dx_pos(app):
    s = app.v["dx"].strip()
    return hm.grid_to_latlon(s) if s and hm.grid_valid(s) else None


def lookup(call):
    """Callsign -> (entity, (lat, lon)) or None. Handles EA8/DL1ABC and DL1ABC/P."""
    call = call.strip().upper()
    parts = [p for p in call.split("/") if p and p not in ("P", "M", "MM", "AM", "QRP", "A", "LH")]
    if not parts or "/MM" in call or "/AM" in call:
        return None
    area = [p for p in parts if p.isdigit()]
    parts = [p for p in parts if not p.isdigit()] or parts
    c = min(parts, key=len) if len(parts) > 1 else parts[0]
    for n in range(min(6, len(c)), 0, -1):
        i = dxcc.PREFIXES.get(c[:n])
        if i is not None:
            e = dxcc.ENTITIES[i]
            pos = (e[5], e[6])
            digits = area or [ch for ch in c if ch.isdigit()]
            if digits:
                pos = dxcc.CALL_AREAS.get(e[1], {}).get(digits[0][0], pos)
            return e, pos
    return None


class Grid(Page):
    name, title, sub, group = "GRID", "Locator and bearing", "locator and compass", GROUP
    icon = "0090 0393 0696 0999 0009 3039 6069 9099"
    help = ("Your Maidenhead locator live from the GPS, or typed. Then distance and beam heading to",
            "any other locator, by the short and the long path.",
            "COMPASS is the heading for a magnetic compass: the page corrects the local magnetic",
            "declination by itself (World Magnetic Model 2025, good until 2030).",
            "The locator you type here is the one all the other pages use.")
    fields = (MYGRID, DX)

    def draw(self, g, app, x, y, w, h):
        pos = app.here()
        if pos is None:
            here_or_note(g, app, x, y)
            return
        m = app.v["metric"]
        loc = pretty_grid(app.v["my"]) if app.v["my"].strip() else hm.to_grid(pos[0], pos[1], 8)
        g.t("MY LOCATOR  (%s)" % pos[2], x, y, 19, "dim")
        e = g.t(loc[:6], x, y + 20, 64, "hi", True)
        g.t(loc[6:8], e + 10, y + 50, 30, "dim")
        g.t("%.5f, %.5f" % pos[:2], x, y + 90, 21, "txt")
        dec = app.declination(pos)
        g.t("Magnetic declination %.1f deg %s" % (abs(dec), "E" if dec >= 0 else "W"), x, y + 118, 21, "teal")
        d2 = dx_pos(app)
        cx, cy, r = x + w - 150, y + 140, 112
        if d2 is None:
            g.compass(cx, cy, r, ((dec, "danger", 2),))
            g.t("Type a DX locator, or send one here from the PREFIX page.", x, y + 170, 21, "dim")
            return
        d, b = hm.gc_dist_bearing(pos[0], pos[1], *d2)
        lp = (b + 180) % 360
        g.compass(cx, cy, r, ((dec, "danger", 2), (lp, "ice", 2), (b, "hi", 5)))
        g.tc("red: magnetic north", cx, cy + r + 30, 18, "danger")
        yy = y + 172
        g.t("TO %s" % pretty_grid(app.v["dx"]), x, yy, 27, "success", True)
        yy = g.rows(x, yy + 44, (("Distance", fmt_dist(d, m), "hi"),
                                 ("Beam heading, true", "%03.0f deg" % (b % 360), "hi"),
                                 ("Beam heading, COMPASS", "%03.0f deg" % ((b - dec) % 360), "danger")), label_w=270, px=24, step=35)
        yy = g.rows(x, yy + 10, (("Long path", "%s at %03.0f deg" % (fmt_dist(2 * math.pi * hm.R_EARTH_KM - d, m), lp), "ice"),
                                 ("DX square centre", "%.3f, %.3f" % d2)), label_w=270)
        mood = path_mood(app, pos, d2)
        g.t("Path now: " + mood[0], x, yy + 14, 22, mood[2], True)
        g.t("Rule of thumb for HF: " + mood[1] + ".", x, yy + 42, 20, "dim")


class WorldMap(Page):
    name, title, sub, group = "MAP", "Gray line world map", "gray line, moon", GROUP
    icon = "0393 0494 0396 0692 1335 3553 5376 7697"
    keys_hint = "[0] now"
    _key, _strips = None, []
    help = ("Day, night and the gray line, live. The bright line is the short path to your DX locator.",
            "Move 'Time shift' with - / + to see the map hours ahead: that is how you plan a gray line",
            "contact. Yellow disc: the sun overhead. Pale disc: the moon, with where to point for EME.",
            "Small dots: the 18 international beacons (green = on the air on 20 m right now).")
    fields = (DX, Field("mp_off", "Time shift", unit="h", step=0.5, lo=-24, hi=24))

    def keys(self, app, chars):
        if app.ctx.key_pressed("0") and app.buf is None:
            app.put("mp_off", 0.0)
            app.ctx.chars()
            return True
        return False

    def shade(self, t):
        """Night strips for the map, 8 px wide: cached, they move 1 px every 2 minutes."""
        key = int(t // 60)
        if key != self._key:
            self._key, self._strips = key, []
            sub = hm.sun_point(t)
            for lim, al in ((0.0, 95), (-12.0, 95)):       # sunset, then nautical dark: darker still
                s0 = math.sin(math.radians(lim))
                p = math.radians(sub[0])
                run = None
                for c in range(101):
                    span = None
                    if c < 100:
                        a, b = math.sin(p), math.cos(p) * math.cos(math.radians(c * 3.6 - 178.2 - sub[1]))
                        amp, ph = math.hypot(a, b), math.atan2(b, a)      # sin(lat+ph)*amp = sin(elev)
                        if amp > abs(s0):
                            q = math.asin(s0 / amp)
                            la = math.degrees(q - ph)
                            lb = math.degrees(math.pi - q - ph)
                            lo, hi = sorted(((la + 540) % 360 - 180, (lb + 540) % 360 - 180))
                            cand = [v for v in (lo, hi) if -90 < v < 90]
                            ys = [0] + sorted(int(round((90 - v) / 180 * 400)) for v in cand) + [400]
                        else:
                            ys = [0, 400]
                        span = []
                        for y0, y1 in zip(ys, ys[1:]):
                            mid = 90 - (y0 + y1) / 2 / 400 * 180
                            if y1 > y0 and hm.elevation(mid, c * 3.6 - 178.2, sub) < lim:
                                span.append((y0, y1))
                    if run and run[1] == span:
                        run[2] += 8
                    else:
                        if run:
                            self._strips += [(run[0], a0, run[2], a1 - a0, al) for a0, a1 in run[1]]
                        run = [c * 8, span, 8] if span is not None else None
        return self._strips

    def draw(self, g, app, x, y, w, h):
        t = app.now + app.v["mp_off"] * 3600
        mx, my = g.w - 800, y
        P = lambda la, lo: (mx + ((lo + 180) % 360) / 360 * 800, my + (90 - la) / 180 * 400)
        app.ctx.image("map_w.png", mx, my)
        app.ctx.image("map_e.png", mx + 400, my)
        for sx, sy, sw, sh, al in self.shade(t):
            g.box(mx + sx, my + sy, sw, sh, "void", al)
        live = int(app.now // 10) % 18 if app.v["mp_off"] == 0 else -1
        for i, b in enumerate(BEACONS):
            bx, by = P(*hm.grid_to_latlon(b[2]))
            g.box(bx - 2, by - 2, 4, 4, "success" if i == live and b[3] else "dim")
        sun, moon = hm.sun_point(t), hm.moon_point(t)
        sx, sy = P(*sun)
        g.dot(sx, sy, 12, "warn")
        g.dot(sx, sy, 8, "hi")
        g.dot(*P(*moon), 8, "ice")
        pos, d2 = app.here(), dx_pos(app)
        lx = 14
        if pos and d2:
            d, b = hm.gc_dist_bearing(pos[0], pos[1], *d2)
            pts = [P(*hm.gc_point(pos[0], pos[1], b, d * i / 48)) for i in range(49)]
            for a, c in zip(pts, pts[1:]):
                if abs(a[0] - c[0]) < 400:
                    g.line(a[0], a[1], c[0], c[1], "magenta", 2)
            k = pts[int(app.t * 16) % 49]
            g.dot(k[0], k[1], 4, "hi")
        for p, c, lab in ((d2, "danger", "DX"), (pos, "success", "ME")):
            if p:
                qx, qy = P(p[0], p[1])
                g.dot(qx, qy, 6, "void")
                g.dot(qx, qy, 5, c)
                g.t(lab, qx + 9 if qx < g.w - 50 else qx - 34, qy - 11, 20, c, True)
        g.frame(mx, my, 800, 400, "edge")
        g.t("%s UTC%s" % (hm_utc(t), "   (%+.1f h)" % app.v["mp_off"] if app.v["mp_off"] else "   live"), mx, my + 408, 25,
            "warn" if app.v["mp_off"] else "hi", True)
        if pos and d2:
            mood = path_mood(app, pos, d2, t)
            g.t("%s at %03.0f deg  -  %s" % (fmt_dist(d, app.v["metric"]), b, mood[0]), mx + 290, my + 410, 21, mood[2], True)
            g.t("HF rule of thumb: %s" % mood[1], mx + 290, my + 438, 19, "dim")
        yy = my + 128
        for lab, p, c in (("ME", pos, "success"), ("DX", d2, "danger")):
            if not p:
                g.t(lab + ": no locator (GRID page)" if lab == "ME" else "DX: type a locator", lx, yy, 20, "warn", maxw=376)
                yy += 34
                continue
            rise, sset = app.cached(("sun", lab, round(p[0], 1), round(p[1], 1), int(t // 600)),
                                    lambda: hm.sun_events(p[0], p[1], t))
            el = hm.elevation(p[0], p[1], sun)
            g.t(lab, lx, yy, 23, c, True)
            g.t("day" if el > 6 else "gray line" if el > -6 else "night", lx + 44, yy + 1, 21, "hi" if el > 6 else "warn" if el > -6 else "purple", True)
            g.t("sun %+.0f deg" % el, lx + 170, yy + 1, 21, "txt")
            if rise is None and sset is None:
                g.t("sun does not rise or set today", lx, yy + 30, 20, "dim")
            else:
                g.t("rise %s   set %s UTC" % (hm_utc(rise) if rise else "--:--", hm_utc(sset) if sset else "--:--"), lx, yy + 30, 21, "ice")
            az, mel = hm.moon_azel(p[0], p[1], t)
            g.t("moon az %03.0f  el %+.0f" % (az, mel), lx, yy + 58, 21, "txt" if mel > 0 else "dim")
            yy += 104
        if pos and d2:
            up = [hm.moon_azel(p[0], p[1], t)[1] > 0 for p in (pos, d2)]
            g.t("EME: the moon is up at both ends!" if all(up) else "EME: no common moon now", lx, yy, 20,
                "success" if all(up) else "dim", all(up), maxw=376)


class Beacons(Page):
    name, title, sub, group = "BEACONS", "HF beacon clock", "who is on air now", GROUP
    icon = "4149 1949 4979 4122 4162 2213 6273"
    help = ("The 18 NCDXF / IARU beacons take turns: ten seconds each, five bands, a cycle every three",
            "minutes. This page knows who is transmitting this very second. Tune to one of the five",
            "frequencies in CW: if you hear the call, that band is open to that part of the world.",
            "Each one sends its call and four one-second dashes at 100, 10, 1 and 0.1 watts:",
            "count the dashes you hear. The clock of the device must be right to a second.",
            "'off?' marks the beacons their project listed as off the air in December 2026.")
    fields = (Field("bc_band", "Follow", kind="choice", choices=tuple("%s  %.3f" % (n, f) for f, n in BEACON_FREQS)),)

    def draw(self, g, app, x, y, w, h):
        slot, pos = int(app.now // 10) % 18, app.here()
        left, frac = 10 - app.now % 10, (app.now % 10) / 10
        sel = int(app.v["bc_band"]) % 5
        g.t("ON THE AIR RIGHT NOW", x, y, 19, "dim")
        g.box(x, y + 24, w, 6, "edge", 160)
        g.box(x, y + 24, w * frac, 6, "teal")
        info = []
        for i, b in enumerate(BEACONS):
            p = hm.grid_to_latlon(b[2])
            info.append(hm.gc_dist_bearing(pos[0], pos[1], *p) if pos else None)
        for k, (f, band) in enumerate(BEACON_FREQS):
            i = (slot - k) % 18
            b, yy, on = BEACONS[i], y + 40 + k * 41, k == sel
            g.box(x, yy, w, 37, "teal" if on else "edge", 70)
            if on:
                g.box(x, yy, 5, 37, "teal")
            g.t(band, x + 14, yy + 6, 23, "hi" if on else "dim", True)
            g.t("%.3f" % f, x + 76, yy + 7, 21, "teal")
            g.t(b[0], x + 170, yy + 4, 26, "hi" if b[3] else "dim", True)
            g.t(b[1] + ("" if b[3] else "  off?"), x + 290, yy + 7, 21, "txt" if b[3] else "dim", maxw=230)
            if info[i]:
                g.t("%s  %03.0f deg" % (fmt_dist(info[i][0], app.v["metric"]), info[i][1]), x + 530, yy + 7, 21, "ice" if b[3] else "dim")
            g.tr("%d s" % math.ceil(left), x + w - 12, yy + 7, 21, "dim")
        # the call + four dashes at falling power
        yy = y + 254
        for j, (lab, s0) in enumerate((("call sign, 100 W", 0), ("100 W", 4), ("10 W", 5.2), ("1 W", 6.4), ("0.1 W", 7.6))):
            s1 = 3.8 if j == 0 else s0 + 1.0
            on = s0 <= app.now % 10 < s1
            bx = x + s0 / 10 * w * 1.1
            g.box(bx, yy, (s1 - s0) / 10 * w * 1.1, 12, "warn" if on else "edge", 255 if on else 170)
            g.t(lab, bx, yy + 14, 18, "warn" if on else "dim", maxw=(s1 - s0) / 10 * w * 1.1 + 14)
        # the next ones on the chosen band
        f, band = BEACON_FREQS[sel]
        g.t("NEXT ON %s" % band, x, yy + 46, 19, "dim")
        for n in range(10):
            i = (slot - sel + 1 + n) % 18
            b = BEACONS[i]
            cx, cy = x + (n // 5) * (w // 2), yy + 72 + (n % 5) * 28
            s = left + n * 10
            g.t("%d:%02d" % (s // 60, s % 60), cx, cy, 20, "teal")
            g.t(b[0], cx + 54, cy, 21, "hi" if b[3] else "dim", b[3])
            g.t(b[1] if b[3] else "off?", cx + 140, cy, 20, "txt" if b[3] else "dim", maxw=170)
            if info[i]:
                g.t("%03.0f" % info[i][1], cx + 316, cy, 20, "ice" if b[3] else "dim")
        # polar plot of the active ones around me
        px, py, r = 180, y + 254, 130
        g.ring(px, py, r, "edge", 2)
        g.ring(px, py, r // 2, "edge", 1)
        for a, lab in ((0, "N"), (90, "E"), (180, "S"), (270, "W")):
            g.tc(lab, px + math.sin(math.radians(a)) * (r + 13), py - math.cos(math.radians(a)) * (r + 13) - 10, 19, "dim")
        if pos:
            for i, b in enumerate(BEACONS):
                d, br = info[i]
                rr = d / 20015.0 * r
                qx, qy = px + math.sin(math.radians(br)) * rr, py - math.cos(math.radians(br)) * rr
                now = (slot - i) % 18 < 5 and b[3]
                if now:
                    g.line(px, py, qx, qy, "success", 1)
                    g.t(b[0], qx + 7, qy - 10, 18, "success", maxw=390 - qx)
                g.dot(qx, qy, 5 if now else 3, "success" if now else "dim")
            g.dot(px, py, 4, "hi")
            g.tc("beacons around you", px, py + r + 28, 19, "dim")
        else:
            g.tc("type your locator on GRID", px, py - 10, 19, "warn")


class Prefix(Page):
    name, title, sub, group = "PREFIX", "Who is that callsign?", "who is calling?", GROUP
    icon = "0444 4448 4884 8440 4440 6282"
    keys_hint = "[ENTER] send to GRID and MAP"
    help = ("Type a callsign, or just a prefix: country, zones, distance and beam heading.",
            "It understands portable calls such as EA8/DL1ABC or K1ABC/7.",
            "ENTER sends the place to the GRID and MAP pages as your DX.",
            "324 of the 340 DXCC entities: a few share a prefix with a neighbour and cannot be told",
            "apart (3D2/R, FO/A, 4U1UN...). Zones and position are typical for the entity.")
    fields = (Field("px_call", "Callsign or prefix", kind="text", charset="call", size=12),)

    def submit(self, app, field):
        got = lookup(app.v["px_call"])
        if got:
            app.put("dx", hm.to_grid(got[1][0], got[1][1], 6))
            app.say("%s is now the DX on GRID and MAP" % got[0][1])

    def draw(self, g, app, x, y, w, h):
        s = app.v["px_call"].strip()
        if not s:
            g.t("Type a callsign", x, y, 34, "dim", True)
            g.t("for example  VK9NT   EA8/DL1ABC   JT1CO   K1ABC/7", x, y + 50, 21, "dim")
            return
        got = lookup(s)
        if not got:
            g.t("Unknown prefix", x, y, 34, "warn", True)
            g.t("Maritime and air mobile stations have no country." if "/MM" in s or "/AM" in s else
                "Not in the table - or keep typing.", x, y + 50, 21, "dim")
            return
        e, p = got
        cont = {"EU": "Europe", "AF": "Africa", "AS": "Asia", "NA": "North America", "SA": "South America",
                "OC": "Oceania", "AN": "Antarctica"}.get(e[2], e[2])
        g.t(e[1], x, y, 42, "hi", True)
        g.t("%s   -   %s" % (e[0], cont), x, y + 52, 24, "success")
        sub = hm.sun_point(app.now)
        el = hm.elevation(p[0], p[1], sub)
        rows = [("CQ zone / ITU zone", "%d / %d" % (e[3], e[4]), "ice"), ("Locator, about", hm.to_grid(p[0], p[1], 4)),
                ("Sun time there", "%s, %s" % (hm_utc(app.now + p[1] * 240), "daylight" if el > 0 else "dark"))]
        pos = app.here()
        if pos:
            d, b = hm.gc_dist_bearing(pos[0], pos[1], *p)
            dec = app.declination(pos)
            rows += [None, ("Distance", fmt_dist(d, app.v["metric"]), "hi"), ("Beam heading, true", "%03.0f deg" % b, "hi"),
                     ("Beam heading, COMPASS", "%03.0f deg" % ((b - dec) % 360), "danger"),
                     ("Long path", "%03.0f deg" % ((b + 180) % 360))]
            g.compass(x + w - 140, y + 220, 104, ((dec, "danger", 2), (b, "hi", 5)))
        yy = g.rows(x, y + 100, rows, label_w=260, px=23, step=33)
        n = sum(1 for q in app.log if q[1].upper() == s)
        if n:
            g.t("Already in your log: %d contact%s" % (n, "" if n == 1 else "s"), x, yy + 12, 22, "success", True)
        elif not pos:
            g.t("Type your locator on the GRID page for the heading.", x, yy + 12, 20, "warn")


class Dish(Page):
    name, title, sub, group = "DISH", "Satellite dish pointer", "QO-100, Astra...", GROUP
    icon = "1015 1547 4776 4744 4474 3929 2959"
    help = ("Where to point a dish for a geostationary satellite, from your own locator.",
            "COMPASS is the azimuth for a magnetic compass, declination already corrected.",
            "On an offset dish the reflector stands more upright than the beam: 'Offset' is the angle",
            "printed on yours (often 20-27 deg). LNB skew is seen from behind the dish.",
            "QO-100 is the ham satellite: narrowband up 2400.0, down 10489.5 MHz.")
    fields = (Field("ds_sat", "Satellite", kind="choice", choices=tuple(s[0] for s in SATS)),
              Field("ds_lon", "Custom orbit (W negative)", unit="deg", step=0.5, lo=-180, hi=180),
              Field("ds_off", "Dish offset", unit="deg", step=0.5, lo=0, hi=45), MYGRID)

    def visible(self, app):
        f = self.fields
        return f if SATS[int(app.v["ds_sat"]) % len(SATS)][1] is None else (f[0], f[2], f[3])

    def draw(self, g, app, x, y, w, h):
        name, lon = SATS[int(app.v["ds_sat"]) % len(SATS)]
        lon = app.v["ds_lon"] if lon is None else lon
        pos = here_or_note(g, app, x, y)
        if not pos:
            return
        az, el, skew = hm.dish(pos[0], pos[1], lon)
        g.t("%s  (%.1f deg %s)" % (name, abs(lon), "E" if lon >= 0 else "W"), x, y, 25, "success", True)
        if el < 0:
            g.t("Below your horizon", x, y + 44, 36, "danger", True)
            g.t("This satellite cannot be seen from %s." % hm.to_grid(pos[0], pos[1], 6), x, y + 92, 21, "txt")
            return
        dec = app.declination(pos)
        g.t("ELEVATION %.1f" % el, x, y + 40, 36, "hi", True)
        g.t("COMPASS %03.0f" % ((az - dec) % 360), x + 400, y + 40, 36, "danger", True)
        bx, by = x + 130, y + 330
        g.line(x, by, x + 390, by, "success", 2)
        g.line(bx, by, bx, by - 70, "txt", 6)
        cx, cy = bx, by - 90
        a = math.radians(el)
        ux, uy = math.cos(a), -math.sin(a)
        n = math.radians(el - app.v["ds_off"])               # an offset reflector stands more upright
        nx, ny = math.cos(n), -math.sin(n)
        pts = []
        for i in range(-8, 9):
            s = i * 7.5
            q = s * s / 180.0
            pts.append((cx - ny * s + nx * q, cy + nx * s + ny * q))
        g.poly(pts, "ice", 5)
        for k in range(3):
            r = 60 + ((app.t * 60 + k * 70) % 210)
            g.line(cx + ux * r - uy * 14, cy + uy * r + ux * 14, cx + ux * r + uy * 14, cy + uy * r - ux * 14, "purple", 2)
        g.line(cx + ux * 30, cy + uy * 30, cx + ux * 290, cy + uy * 290, "warn", 1)
        g.t("%.1f deg up" % el, x + 254, by - 30, 21, "warn", True)
        g.compass(x + w - 170, y + 210, 104, ((dec, "danger", 2), (az, "hi", 5)))
        g.rows(x, by + 22, (("Azimuth, true", "%.1f deg" % az, "hi"), ("Azimuth, compass", "%.1f deg" % ((az - dec) % 360), "danger"),
                            ("Reflector tilt", "%.1f deg from vertical (offset %.1f)" % (el - app.v["ds_off"], app.v["ds_off"]), "ice"),
                            ("LNB skew", "%.1f deg %s, from behind the dish" % (abs(skew), "anticlockwise" if skew >= 0 else "clockwise"))), label_w=220)
        rng = math.sqrt(42164.0 ** 2 + 6371.0 ** 2 - 2 * 42164.0 * 6371.0 * math.cos(math.radians(
            hm.gc_dist_bearing(pos[0], pos[1], 0, lon)[0] / hm.R_EARTH_KM * 180 / math.pi)))
        g.note(x, by + 146, "%.0f km away: %.0f ms there and back." % (rng, rng * 2 / 299.792458))


class Fox(Page):
    name, title, sub, group = "FOX", "Fox hunt triangulation", "cross bearings", GROUP
    icon = "0963 9963 5963 4252 5262 6272"
    help = ("Find a transmitter: turn a directional antenna for the strongest signal, read your compass,",
            "type the bearing and 'Add'. Drive somewhere else and repeat: two bearings give a crossing,",
            "three or more give a position and tell you how well they agree.",
            "Your position comes from the GPS (or from your typed locator). Bearings taken from places",
            "at a right angle to the fox cross best. Nothing is transmitted.")
    fields = (Field("fx_brg", "Bearing to the signal", unit="deg", step=1.0, lo=0, hi=360),
              Field("fx_ref", "Read on a", kind="choice", choices=("magnetic compass", "map (true)")),
              Field("add", "Add this bearing here", kind="action"), Field("undo", "Remove the last one", kind="action"),
              Field("clear", "Clear all", kind="action"), Field("send", "Send fix to GRID", kind="action"))

    def action(self, app, key):
        shots = app.fox
        if key == "add":
            pos = app.here()
            if not pos:
                app.say("no position: wait for the GPS or type your locator on GRID", "warn")
            elif len(shots) >= 12:
                app.say("12 bearings is the limit: remove one", "warn")
            else:
                b = app.v["fx_brg"] + (app.declination(pos) if int(app.v["fx_ref"]) == 0 else 0)
                shots.append([round(pos[0], 6), round(pos[1], 6), round(b % 360, 1)])
                app.dirty = True
                app.say("bearing %d added" % len(shots))
        elif key == "undo" and shots:
            shots.pop()
            app.dirty = True
        elif key == "clear" and shots and app.confirm("clear", "ENTER again to clear all the bearings"):
            del shots[:]
            app.dirty = True
        elif key == "send":
            fix = hm.fix_from_bearings(shots)
            if fix:
                app.put("dx", hm.to_grid(fix[0], fix[1], 8))
                app.say("the fix is now the DX locator on GRID")

    def draw(self, g, app, x, y, w, h):
        shots, m = app.fox, app.v["metric"]
        fix = hm.fix_from_bearings(shots)
        pos = app.here()
        if not shots:
            g.t("No bearings yet", x, y, 32, "dim", True)
            g.t("Point your antenna at the signal, type the bearing, then", x, y + 48, 21, "txt")
            g.t("'Add this bearing here'. Two from different places make a fix.", x, y + 76, 21, "txt")
        elif not fix:
            g.t("%d bearing - move and take another" % len(shots) if len(shots) == 1 else "These bearings do not cross", x, y, 27, "warn", True)
        else:
            g.t("FOX AT %s" % hm.to_grid(fix[0], fix[1], 8), x, y, 32, "success" if fix[4] and fix[3] > 20 else "warn", True)
            g.t("%.5f, %.5f" % fix[:2], x + 420, y + 6, 24, "hi")
        my, mh, mw = y + 48, 330, w
        if shots:
            g.box(x, my, mw, mh, "edge", 50)
            pts = [(s[0], s[1]) for s in shots] + ([fix[:2]] if fix else []) + ([pos[:2]] if pos else [])
            la0 = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2
            lo0 = (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2
            kx = 111.32 * math.cos(math.radians(la0))
            ext = max(max(abs(p[0] - la0) * 110.57 / (mh * .42), abs(p[1] - lo0) * kx / (mw * .45)) for p in pts) or .002
            ext = max(ext, .0002)
            P = lambda la, lo: (x + mw / 2 + (lo - lo0) * kx / ext, my + mh / 2 - (la - la0) * 110.57 / ext)
            for i, s in enumerate(shots):
                a = P(s[0], s[1])
                th = math.radians(s[2])
                dx, dy = math.sin(th), -math.cos(th)
                far = min([k for k in ((x + mw - a[0]) / dx if dx > 1e-6 else (x - a[0]) / dx if dx < -1e-6 else 1e9,
                                       (my + mh - a[1]) / dy if dy > 1e-6 else (my - a[1]) / dy if dy < -1e-6 else 1e9)])
                g.line(a[0], a[1], a[0] + dx * far, a[1] + dy * far, "ice", 2)
                g.dot(a[0], a[1], 6, "ice")
                g.t(str(i + 1), a[0] + 9, a[1] - 4, 20, "ice", True)
            if pos:
                a = P(pos[0], pos[1])
                g.dot(a[0], a[1], 4, "success")
                g.t("me", a[0] - 30 if a[0] > x + 40 else a[0] + 9, a[1] - 24, 19, "success")
            if fix:
                a = P(fix[0], fix[1])
                r = 14 + 5 * math.sin(app.t * 5)
                for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    g.line(a[0] + sx * r, a[1] + sy * r, a[0] + sx * (r + 14), a[1] + sy * (r + 14), "danger", 3)
                g.dot(a[0], a[1], 5, "danger")
            nice = next((v for v in (.01, .02, .05, .1, .2, .5, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000)
                         if v / ext > 70), 5000)
            g.line(x + 14, my + mh - 14, x + 14 + nice / ext, my + mh - 14, "hi", 3)
            g.t("%d m" % (nice * 1000) if nice < 1 else "%d km" % nice, x + 14, my + mh - 38, 19, "hi")
        if fix:
            yy = my + mh + 12
            if not fix[4]:
                g.t("The lines cross BEHIND one of your positions: a bearing is reversed or wrong.", x, yy, 21, "danger", True)
            elif fix[3] < 20:
                g.t("They cross at only %.0f deg: take another one from the side." % fix[3], x, yy, 21, "warn", True)
            elif len(shots) > 2:
                g.t("Lines miss the point by %s on average." % fmt_dist(fix[2], m), x, yy, 21, "txt")
            else:
                g.t("Two bearings always cross: a third one tells you if they are right.", x, yy, 21, "dim")
            if pos:
                d, b = hm.gc_dist_bearing(pos[0], pos[1], fix[0], fix[1])
                g.t("From here: %s, compass %03.0f deg" % (fmt_dist(d, m), (b - app.declination(pos)) % 360), x, yy + 30, 25, "hi", True)


PAGES = (Grid, WorldMap, Beacons, Prefix, Dish, Fox)
