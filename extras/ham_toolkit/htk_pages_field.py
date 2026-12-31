"""Ham Toolkit - LINK, LORA, POWER, MORSE, LOG and REF pages."""
import math
import random
import time

import htk_math as hm
from htk_data import (BANDS, CTCSS, CWABBR, KOCH, LOG_MODES, LORA_BWS, LORA_PRESETS, MORSE, PHONETIC,
                      QCODES, RST)
from htk_pages_geo import lookup
from htk_ui import FREQ, Field, Page, fmt_dist, fmt_len, fmt_num

GROUP = "IN THE FIELD"


def lora_now(app):
    v = app.v
    name, sf, bw, cr = LORA_PRESETS[int(v["lo_pre"]) % len(LORA_PRESETS)]
    if not sf:
        sf, bw, cr = 7 + int(v["lo_sf"]) % 6, float(LORA_BWS[int(v["lo_bw"]) % 4]), 5 + int(v["lo_cr"]) % 4
    return name, sf, bw, cr, hm.lora(sf, bw, cr, max(1, int(v["lo_len"])))


class Link(Page):
    name, title, sub, group = "LINK", "Point-to-point link", "range and Fresnel", GROUP
    icon = "1915 7973 1513 7371 1733 3353 5373"
    keys_hint = "[C] sensitivity from LORA"
    help = ("Will it reach? Free-space loss, received level and margin, plus the profile of the path",
            "with the bulge of the earth and 60 % of the first Fresnel zone, which should stay clear.",
            "[C] copies the receiver sensitivity from the LORA page.",
            "No terrain, trees or buildings are known here: in a city expect 20 to 40 dB less,",
            "and one hill in between ends the conversation.")
    fields = (FREQ, Field("lk_km", "Distance", unit="km", step=1.0, lo=0.01, hi=2000),
              Field("lk_h1", "Antenna height A", unit="m", step=1.0, lo=0, hi=9000),
              Field("lk_h2", "Antenna height B", unit="m", step=1.0, lo=0, hi=9000),
              Field("lk_tx", "TX power", unit="dBm", step=1.0, lo=-50, hi=70),
              Field("lk_g", "Both antennas + cables", unit="dB", step=0.5, lo=-60, hi=120),
              Field("lk_sens", "RX sensitivity", unit="dBm", step=1.0, lo=-180, hi=0))

    def keys(self, app, chars):
        if app.ctx.key_pressed("c"):
            app.commit()
            n, sf, bw, cr, l = lora_now(app)
            app.put("lk_sens", round(l["sens"], 1))
            app.say("sensitivity of %s, SF%d %g kHz" % (n, sf, bw))
            return True
        return False

    def draw(self, g, app, x, y, w, h):
        v, m = app.v, app.v["metric"]
        f, km, h1, h2 = v["freq"], v["lk_km"], v["lk_h1"], v["lk_h2"]
        loss = hm.fspl(f, km)
        rx = v["lk_tx"] + v["lk_g"] - loss
        margin = rx - v["lk_sens"]
        clear, worst = 1e9, km / 2
        for i in range(1, 60):
            d1 = km * i / 60.0
            c = h1 + (h2 - h1) * i / 60.0 - hm.bulge(d1, km - d1) - .6 * hm.fresnel1(f, d1, km - d1)
            if c < clear:
                clear, worst = c, d1
        horizon = 4.12 * (math.sqrt(h1) + math.sqrt(h2))
        if km > horizon:
            verdict = ("BEYOND THE RADIO HORIZON", "danger")
        elif margin < 0:
            verdict = ("NOT ENOUGH SIGNAL", "danger")
        elif clear < 0:
            verdict = ("MARGINAL: GROUND IN THE FRESNEL ZONE", "warn")
        elif margin < 10:
            verdict = ("IT REACHES, WITH LITTLE MARGIN", "warn")
        else:
            verdict = ("GOOD LINK", "success")
        g.t(verdict[0], x, y, 32, verdict[1], True)
        px, py, pw, ph = x + 6, y + 46, w - 12, 216
        g.box(px, py, pw, ph, "edge", 50)
        mid = hm.bulge(km / 2, km / 2)
        fr = hm.fresnel1(f, km / 2, km / 2)
        top = max(h1, h2, mid + 1, max(h1, h2) * .5 + mid * .0 + fr) * 1.12 + 1
        bot = min(0, min(h1, h2) - fr) * .4
        X = lambda d: px + 24 + d / km * (pw - 48)
        Y = lambda z: py + ph - 14 - (z - bot) / (top - bot) * (ph - 36)
        ds = [km * i / 32.0 for i in range(33)]
        for d in ds[:-1]:
            xa, ya = int(X(d)), int(Y(hm.bulge(d, km - d)))
            g.box(xa, ya, int(X(d + km / 32.0)) - xa, int(py + ph) - ya, "teal", 80)
        los = lambda d: h1 + (h2 - h1) * d / km
        for s in (1, -1):
            g.poly([(X(d), min(py + ph, max(py, Y(los(d) + s * .6 * hm.fresnel1(f, d, km - d))))) for d in ds], "purple", 2)
        g.line(X(0), Y(h1), X(km), Y(h2), "hi", 2)
        for d, z, lab in ((0, h1, "A"), (km, h2, "B")):
            g.line(X(d), Y(0), X(d), Y(z), "warn", 4)
            g.dot(X(d), Y(z), 6, "warn")
            g.t(lab, X(d) + (10 if d == 0 else -24), Y(z) - 26, 21, "warn", True)
        q = (app.t * .4) % 1
        g.dot(X(km * q), Y(los(km * q)), 4, "magenta")
        yy = g.rows(x, py + ph + 14, (
            ("Received level", "%.1f dBm" % rx, "hi"), ("Margin", "%+.1f dB" % margin, "success" if margin >= 10 else "warn" if margin >= 0 else "danger"),
            ("Free-space loss", "%.1f dB" % loss), ("Radio horizon", fmt_dist(horizon, m), "ice"),
            ("Clearance, tightest", "%s at %s from A" % (("-" if clear < 0 else "") + fmt_len(abs(clear), m), fmt_dist(worst, m)), "success" if clear >= 0 else "warn"),
            ("1st Fresnel, middle", "%s radius" % fmt_len(fr, m))), label_w=230)
        far = 10 ** ((v["lk_tx"] + v["lk_g"] - v["lk_sens"] - 10 - 32.45 - 20 * math.log10(f)) / 20)
        g.note(x, yy + 6, "In free space, with 10 dB to spare: %s. Down here the horizon and the ground decide." % fmt_dist(far, m))


class Lora(Page):
    name, title, sub, group = "LORA", "LoRa airtime", "Meshtastic/MeshCore", GROUP
    icon = "1991 2794 4996 7198 0989"
    help = ("Time on the air, bit rate, sensitivity and duty cycle of a LoRa packet, for the Meshtastic",
            "and MeshCore presets or your own settings. The formula is Semtech's (AN1200.13).",
            "Payload is everything that goes on the air: a short text plus the mesh header is",
            "roughly 40-70 bytes. Every hop repeats the packet and spends the airtime again.",
            "The limit in the EU 869.4-869.65 MHz band is 10 % of the time, for each node.")
    fields = (Field("lo_pre", "Preset", kind="choice", choices=tuple(p[0] for p in LORA_PRESETS)),
              Field("lo_len", "Payload", unit="bytes", step=5.0, lo=1, hi=255),
              Field("lo_hops", "Times repeated", step=1.0, lo=0, hi=50),
              Field("lo_duty", "Duty cycle limit", unit="%", step=1.0, lo=0.1, hi=100))
    extra_fields = (Field("lo_sf", "Spreading factor", kind="choice", choices=tuple("SF%d" % i for i in range(7, 13))),
              Field("lo_bw", "Bandwidth kHz", kind="choice", choices=LORA_BWS),
              Field("lo_cr", "Coding rate", kind="choice", choices=("4/5", "4/6", "4/7", "4/8")))

    def visible(self, app):
        return self.fields[:1] + self.extra_fields + self.fields[1:] if int(app.v["lo_pre"]) == 0 else self.fields

    def draw(self, g, app, x, y, w, h):
        name, sf, bw, cr, l = lora_now(app)
        ms = l["air"] * 1000
        g.t("%.0f ms on the air" % ms if ms >= 10 else "%.1f ms on the air" % ms, x, y, 38, "hi", True)
        g.t("SF%d  %g kHz  4/%d" % (sf, bw, cr), x + 420, y + 10, 24, "teal", True)
        px, py, pw, ph = x, y + 56, w, 120                 # the chirps, travelling
        g.box(px, py, pw, ph, "edge", 50)
        n = 8 + (12 - sf) * 3
        sw = pw / n
        off = (app.t * 60) % sw
        for i in range(-1, n + 1):
            a = px + i * sw + off
            k = (i * 7 + int(app.t * 60 / sw) * 5) % 11 / 11.0 if i > 5 else 0
            for z0, z1, xx, ww in ((k, 1, a, (1 - k) * sw), (0, k, a + (1 - k) * sw, k * sw)):
                xa, xb = max(px, xx), min(px + pw, xx + ww)
                if xb - xa > 1:
                    ya = z0 + (z1 - z0) * (xa - xx) / ww
                    yb = z0 + (z1 - z0) * (xb - xx) / ww
                    g.line(xa, py + ph - 8 - ya * (ph - 16), xb, py + ph - 8 - yb * (ph - 16), "warn" if i <= 5 else "magenta", 2)
        dc = app.v["lo_duty"] / 100
        per_h = 3600 * dc / l["air"]
        tot = l["air"] * (1 + app.v["lo_hops"])
        yy = g.rows(x, py + ph + 14, (
            ("Bit rate", "%.2f kbps" % (l["bps"] / 1000)), ("Sensitivity, typical", "%.1f dBm" % l["sens"], "ice"),
            ("Works down to SNR", "%.1f dB: %s" % (l["snr"], "%.0f times under the noise" % 10 ** (-l["snr"] / 10))),
            ("Link budget at 22 dBm", "%.1f dB" % (22 - l["sens"]), "ice"), ("Symbol time", "%.2f ms%s" % (l["tsym"] * 1000, "  (low data rate mode)" if l["ldro"] else "")),
            None,
            ("Packets per hour, max", "%d within %g %%" % (per_h, dc * 100), "hi"),
            ("Quiet time after each", "%.1f s" % (l["air"] / dc - l["air"]), "warn"),
            ("Channel used by the mesh", "%.2f s for one message" % tot)), label_w=270)
        g.t("Channel busy if 20 nodes send one every 15 min:", x, yy + 8, 20, "dim")
        use = 20 * tot / 900
        g.box(x, yy + 36, w - 130, 16, "edge", 200)
        g.box(x, yy + 36, min(1, use) * (w - 130), 16, "success" if use < .1 else "warn" if use < .25 else "danger", 220)
        g.t("%.1f %%" % (use * 100), x + w - 118, yy + 32, 22, "success" if use < .1 else "warn" if use < .25 else "danger", True)


class Power(Page):
    name, title, sub, group = "POWER", "Battery and solar", "battery and solar", GROUP
    icon = "0383 0308 0888 8388 2662 5636 3653"
    help = ("How long a battery lasts for a portable station or a mesh node, and whether a solar",
            "panel keeps it alive. RX current is what it draws all the time; TX, while transmitting.",
            "Sun hours: equivalent hours of full sun a day - use the worst month (winter: 2 to 4 in",
            "most of Europe, 4 to 5 in the Canaries). Panel yield is taken as 65 % for angle, dirt",
            "and conversion losses. A battery gives less in the cold and as it ages.")
    fields = (Field("pw_ah", "Battery capacity", unit="Ah", step=0.5, lo=0.01, hi=10000),
              Field("pw_v", "Battery voltage", unit="V", step=0.1, lo=1, hi=100),
              Field("pw_use", "Usable part", unit="%", step=5.0, lo=5, hi=100),
              Field("pw_rx", "RX / idle current", unit="mA", step=5.0, lo=0.001, hi=100000),
              Field("pw_tx", "TX current", unit="mA", step=50.0, lo=0, hi=100000),
              Field("pw_duty", "TX time", unit="%", step=1.0, lo=0, hi=100),
              Field("pw_pan", "Solar panel", unit="W", step=1.0, lo=0, hi=10000),
              Field("pw_sun", "Sun hours a day", unit="h", step=0.5, lo=0, hi=16))

    def draw(self, g, app, x, y, w, h):
        v = app.v
        ma = max(1e-6, v["pw_rx"] * (1 - v["pw_duty"] / 100) + v["pw_tx"] * v["pw_duty"] / 100)
        wh = v["pw_ah"] * v["pw_v"] * v["pw_use"] / 100
        hours = v["pw_ah"] * v["pw_use"] * 10 / ma
        need, sun = ma / 1000 * v["pw_v"] * 24, v["pw_pan"] * v["pw_sun"] * .65
        life = "%.0f minutes" % (hours * 60) if hours < 1.5 else "%.1f hours" % hours if hours < 72 else "%.1f days" % (hours / 24) if hours < 24e3 else "years"
        g.t("%s on battery alone" % life, x, y, 34, "hi", True)
        # a week, hour by hour, starting full at midnight
        px, py, pw, ph = x + 54, y + 74, w - 70, 190
        g.box(px, py, pw, ph, "edge", 50)
        for k in (0, 50, 100):
            g.tr("%d%%" % k, px - 6, py + ph * (1 - k / 100) - 10, 18, "dim")
        lvl, pts, dead = wh, [(px, py)], None
        for i in range(1, 169):
            hr = (i - 1) % 24
            s = max(0.0, math.sin(math.pi * (hr + .5 - 6) / 12)) if 6 <= hr < 18 else 0
            lvl = min(wh, max(0.0, lvl - need / 24 + sun * s * math.pi / 24))
            if lvl <= 0 and dead is None:
                dead = i
            if i % 2 == 0:
                pts.append((px + pw * i / 168.0, py + ph * (1 - lvl / wh)))
        for d in range(7):
            g.box(px + pw * (d + .25) / 7, py, pw / 14, ph, "warn", 22)
            g.tc("day %d" % (d + 1), px + pw * (d + .5) / 7, py + ph + 4, 18, "dim")
        g.poly(pts, "success" if dead is None else "danger", 3)
        g.t("battery over one week%s" % (", with the panel" if sun else ""), px + 8, py - 25, 19, "dim")
        yy = g.rows(x, py + ph + 36, (
            ("Average current", "%.1f mA" % ma), ("Uses each day", "%.2f Wh" % need), ("Panel gives each day", "%.2f Wh" % sun, "ice"),
            ("Battery holds", "%.1f Wh usable" % wh), ("Without any sun", "%.1f days" % (hours / 24))), label_w=240)
        if sun >= need:
            msg = ("It lives on the sun: %.1f times what it needs." % (sun / need), "success") if dead is None else \
                  ("Enough sun, but the battery does not last the night.", "warn")
        else:
            p = need / (.65 * v["pw_sun"]) if v["pw_sun"] > 0 else 0
            msg = ("For ever would take a %.1f W panel at %g sun hours." % (p, v["pw_sun"]) if p else "No sun, no miracle.", "warn")
        g.t(msg[0], x, yy + 10, 24, msg[1], True)


class Morse(Page):
    name, title, sub, group = "MORSE", "Morse trainer and keyer", "send, copy, play", GROUP
    icon = "0909 0949 6979 0444 5464 7484"
    help = ("PLAY shows a character in light - read the lamp and type it. Ten right in a row adds",
            "a new letter, in Koch order. KEY: hold the SPACE bar as a straight key and see what you",
            "send, decoded live; it follows your speed. SEND: type a text and the lamp transmits it.",
            "There is no sound: extras cannot play audio.")
    fields = (Field("mo_mode", "Mode", kind="choice", choices=("PLAY: read the lamp", "KEY: SPACE bar", "SEND: flash a text")),
              Field("mo_wpm", "Speed", unit="WPM", step=1.0, lo=3, hi=25))
    extra_fields = (Field("mo_text", "Text to flash", kind="text", charset="free", size=60),)

    def __init__(self):
        self.reset()

    def reset(self):
        self.queue, self.qt, self.lamp = [], 0.0, False
        self.ch, self.wait, self.last = None, .6, ("", "dim")
        self.sym, self.copy, self.down, self.up, self.unit = "", "", 0.0, 9.0, None

    def visible(self, app):
        return self.fields + self.extra_fields if int(app.v["mo_mode"]) == 2 else self.fields

    @property
    def grabs(self):
        return self.playing

    playing, _mode = False, None

    @staticmethod
    def timeline(text, u):
        out = []
        for ch in text.upper():
            if ch == " ":
                out.append((False, 4 * u))
                continue
            for s in MORSE.get(ch, ""):
                out += [(True, u if s == "." else 3 * u), (False, u)]
            out.append((False, 2 * u))
        return out

    def keys(self, app, chars):
        mode, ctx = int(app.v["mo_mode"]), app.ctx
        if mode == 1 and (ctx.key_down("space") or ctx.key_pressed("space")):
            return True
        if mode == 1 and ctx.key_pressed("backspace"):
            self.copy = self.sym = ""
            return True
        if mode == 0 and app.field().kind == "choice":
            for ch in chars:
                ch = ch.upper()
                if ch in KOCH and self.ch and not self.last[0]:
                    st = app.v
                    if ch == self.ch:
                        st["mo_run"] += 1
                        st["mo_best"] = max(st["mo_best"], st["mo_run"])
                        self.last = ("%s  %s  -  right!" % (self.ch, MORSE[self.ch]), "success")
                        if st["mo_run"] % 10 == 0 and st["mo_lvl"] < len(KOCH):
                            st["mo_lvl"] += 1
                            app.say("new letter: %s  %s" % (KOCH[int(st["mo_lvl"]) - 1], MORSE[KOCH[int(st["mo_lvl"]) - 1]]))
                        self.wait = .9
                    else:
                        st["mo_run"] = 0
                        self.last = ("%s  %s  -  you said %s" % (self.ch, MORSE[self.ch], ch), "danger")
                        self.wait = 2.2
                    app.dirty = True
                    self.queue = []
                    return True
            if ctx.key_pressed("space"):               # show it again
                if self.ch and not self.last[0]:
                    self.queue = self.timeline(self.ch, 1.2 / app.v["mo_wpm"])
                return True
            return any(c.isalnum() for c in chars)
        return False

    def tick(self, app, dt):
        mode, u = int(app.v["mo_mode"]), 1.2 / app.v["mo_wpm"]
        self.playing = mode == 0 and app.field().kind == "choice"
        if mode != self._mode:
            self._mode = mode
            self.reset()
        if mode == 1:
            self.key(app, dt, u)
            return
        if mode == 0 and (self.ch is None or self.last[0]):
            self.wait -= dt
            if self.wait <= 0:
                pool = KOCH[:max(2, int(app.v["mo_lvl"]))]
                fresh = pool[-3:] if random.random() < .4 else pool
                self.ch, self.last = random.choice(fresh), ("", "dim")
                self.queue = [(False, .25)] + self.timeline(self.ch, u)
        if mode == 2 and not self.queue:
            self.queue = self.timeline(app.v["mo_text"], u) + [(False, 7 * u)]
        self.lamp = False
        self.qt += dt
        while self.queue and self.qt >= self.queue[0][1]:
            self.qt -= self.queue.pop(0)[1]
        if self.queue:
            self.lamp = self.queue[0][0]
        else:
            self.qt = 0.0

    def key(self, app, dt, u):
        u = self.unit or u
        on = app.ctx.key_down("space")
        if on:
            if not self.lamp:
                self.down = 0.0
            self.down += dt
        else:
            if self.lamp:
                dash = self.down > 2 * u
                self.sym = (self.sym + ("-" if dash else "."))[-8:]
                k = self.down / 3 if dash else self.down
                self.unit = min(.4, max(.04, u * .8 + k * .2))
                self.up = 0.0
            before, self.up = self.up, self.up + dt
            if self.sym and self.up > 2.2 * u:
                self.copy += next((c for c, m in MORSE.items() if m == self.sym), "#")
                self.sym = ""
            elif before <= 6 * u < self.up and self.copy and not self.copy.endswith(" "):
                self.copy += " "
            self.copy = self.copy[-200:]
        self.lamp = on

    def draw(self, g, app, x, y, w, h):
        mode, v = int(app.v["mo_mode"]), app.v
        lh = 210
        g.box(x, y, w, lh, "hi" if self.lamp else "edge", 255 if self.lamp else 60)
        g.frame(x, y, w, lh, "warn")
        ly = y + lh + 18
        if mode == 0:
            pool = KOCH[:max(2, int(v["mo_lvl"]))]
            if self.last[0]:
                g.t(self.last[0], x, ly, 38, self.last[1], True)
            else:
                g.t("Which character is it?  Type it.", x, ly, 30, "hi", True)
            g.t("in a row: %d     best: %d     letters: %d of %d" % (v["mo_run"], v["mo_best"], len(pool), len(KOCH)), x, ly + 56, 23, "ice")
            run = int(v["mo_run"]) % 10
            for i in range(10):
                g.box(x + i * 40, ly + 92, 34, 12, "success" if i < run else "edge", 220)
            g.t("%d more for the next letter" % (10 - run), x + 414, ly + 86, 21, "dim")
            for i, c in enumerate(pool):
                cx, cy = x + (i % 9) * 91, ly + 122 + (i // 9) * 30
                g.t(c, cx, cy, 22, "hi", True)
                g.t(MORSE[c], cx + 18, cy, 22, "teal")
            g.t("[SPACE] shows it again", x, y + h - 30, 20, "dim")
        elif mode == 1:
            u = self.unit or 1.2 / v["mo_wpm"]
            g.t(self.sym or " ", x, ly - 4, 46, "warn", True)
            g.t("your speed: %.0f WPM" % (1.2 / u), x + 480, ly + 6, 23, "ice")
            n = 40
            for i in range(0, max(1, len(self.copy)), n):
                g.t(self.copy[i:i + n], x, ly + 60 + (i // n) * 40, 34, "hi", True)
            g.t("Hold SPACE: short = dot, long = dash. Pause = next letter. [BACKSPACE] clears.", x, y + h - 30, 20, "dim")
            if not self.copy and not self.sym:
                g.t("Try:  ...  ---  ...", x, ly + 60, 34, "dim", True)
        else:
            s = v["mo_text"].strip()
            g.t(s or "Type a text on the left", x, ly, 32, "hi" if s else "warn", True)
            code = "  ".join(MORSE.get(c, "") if c != " " else "/" for c in s.upper())
            for i in range(0, min(len(code), 256), 64):
                g.t(code[i:i + 64], x, ly + 52 + i // 64 * 34, 25, "teal", True)
            tot = sum(d for _, d in self.timeline(s, 1.2 / v["mo_wpm"]))
            g.t("%.0f seconds at %g WPM, repeating" % (tot, v["mo_wpm"]), x, y + h - 60, 21, "ice")


def adif(app):
    F = lambda k, s: "<%s:%d>%s " % (k, len(s), s)
    out = ["Ham Toolkit log export\n", F("ADIF_VER", "3.1.4"), F("PROGRAMID", "Ham Toolkit"), "<EOH>\n"]
    me, grid = app.v["lg_me"].strip(), app.v["my"].strip()
    if not grid or not hm.grid_valid(grid):
        pos = app.here()
        grid = hm.to_grid(pos[0], pos[1], 6) if pos else ""
    for t, call, f, mode, rs, rr, gr in app.log:
        z = time.gmtime(t)
        s = F("CALL", call) + F("QSO_DATE", time.strftime("%Y%m%d", z)) + F("TIME_ON", time.strftime("%H%M%S", z))
        s += F("FREQ", "%.6f" % f) + F("MODE", mode) + F("RST_SENT", rs) + F("RST_RCVD", rr)
        band = hm.band_of(f)
        if band:
            s += F("BAND", band)
        if gr:
            s += F("GRIDSQUARE", gr)
        if me:
            s += F("STATION_CALLSIGN", me)
        if grid:
            s += F("MY_GRIDSQUARE", grid)
        out.append(s + "<EOR>\n")
    return "".join(out)


class Log(Page):
    name, title, sub, group = "LOG", "Field logbook", "with ADIF export", GROUP
    icon = "1181 8189 8919 1911 3373 3565 3767 0222"
    LIMIT = 1500
    help = ("A small logbook for portable operation. Type the callsign and press ENTER: it is saved",
            "with the UTC time, frequency, mode and reports. It warns about duplicates (same call,",
            "band and mode on the same UTC day) and shows country, distance and heading as you type.",
            "Export writes hamlog.adi into the game's loot folder (loot/extras/ham_toolkit): load it",
            "into your main logbook, LoTW, QRZ, POTA... The export always holds the complete log.")
    fields = (Field("lg_call", "Callsign, then ENTER", kind="text", charset="call", size=14), FREQ,
              Field("lg_mode", "Mode", kind="choice", choices=tuple(m[0] for m in LOG_MODES)),
              Field("lg_rs", "Report sent (empty = default)", kind="text", charset="free", size=6),
              Field("lg_rr", "Report received", kind="text", charset="free", size=6),
              Field("lg_grid", "Their locator (optional)", kind="text"),
              Field("lg_me", "My callsign", kind="text", charset="call", size=14),
              Field("export", "Export ADIF", kind="action"), Field("undo", "Delete the last one", kind="action"))

    def is_dupe(self, app, call):
        f, mode = app.v["freq"], LOG_MODES[int(app.v["lg_mode"]) % len(LOG_MODES)][0]
        band, day = hm.band_of(f), int(app.now // 86400)
        return any(q[1] == call and q[3] == mode and hm.band_of(q[2]) == band and q[0] // 86400 == day for q in app.log)

    def submit(self, app, field):
        v = app.v
        if field.key == "lg_grid" and v["lg_grid"] and not hm.grid_valid(v["lg_grid"]):
            app.say("locator must look like IL18 / IL18rl", "warn")
            return
        if field.key != "lg_call":
            return
        call = v["lg_call"].strip()
        if len(call) < 3 or not any(c.isdigit() for c in call) or not any(c.isalpha() for c in call):
            app.say("that does not look like a callsign", "warn")
            return
        if len(app.log) >= self.LIMIT:
            app.say("the log is full (%d): export it, then delete some" % self.LIMIT, "warn")
            return
        if self.is_dupe(app, call) and not app.confirm("dupe" + call, "duplicate! ENTER again to log it anyway"):
            return
        mode, rst = LOG_MODES[int(v["lg_mode"]) % len(LOG_MODES)]
        gr = v["lg_grid"].strip()
        app.log.append([int(app.now), call, round(v["freq"], 6), mode, v["lg_rs"].strip() or rst, v["lg_rr"].strip() or rst,
                        gr if hm.grid_valid(gr) else ""])
        for k in ("lg_call", "lg_rs", "lg_rr", "lg_grid"):
            app.put(k, "")
        if app.save_log():
            app.say("%s logged at %s UTC - 73!" % (call, time.strftime("%H:%M", time.gmtime(app.now))))
        else:
            app.say("%s is in the list but could NOT be saved to disk" % call, "danger")

    def action(self, app, key):
        if not app.log:
            app.say("the log is empty", "warn")
        elif key == "undo":
            q = app.log[-1]
            if app.confirm("undo", "ENTER again to delete %s" % q[1]):
                app.log.pop()
                app.save_log()
                app.say("%s deleted" % q[1])
        elif key == "export":
            ctx = app.ctx
            path = None
            if ctx.loot_save is not None:
                try:
                    path = ctx.loot_save("hamlog.adi", adif(app))
                except Exception as e:
                    ctx.log("ADIF export failed: %s" % e, "warn")
            if path:
                app.say("%d contacts saved to loot/extras/ham_toolkit/hamlog.adi" % len(app.log))
            else:
                app.say("could not write the file (permission or disk space)", "danger")

    def draw(self, g, app, x, y, w, h):
        call = app.v["lg_call"].strip()
        pos, m = app.here(), app.v["metric"]
        if call:
            got = lookup(call)
            dupe = self.is_dupe(app, call)
            g.t(call, x, y, 44, "danger" if dupe else "hi", True)
            if dupe:
                g.tr("DUPLICATE", x + w, y + 8, 32, "danger", True)
            if got:
                s = got[0][1]
                if pos:
                    gr = app.v["lg_grid"]
                    p = hm.grid_to_latlon(gr) if gr and hm.grid_valid(gr) else got[1]
                    d, b = hm.gc_dist_bearing(pos[0], pos[1], *p)
                    s += "   %s   %03.0f deg" % (fmt_dist(d, m), b)
                g.t(s, x, y + 52, 23, "success")
            else:
                g.t("...", x, y + 52, 23, "dim")
        else:
            g.t(time.strftime("%H:%M:%S", time.gmtime(app.now)) + " UTC", x, y, 44, "ice", True)
            g.t(time.strftime("%A %d %B %Y", time.gmtime(app.now)), x, y + 52, 23, "dim")
        n = len(app.log)
        dxcc, best = app.cached(("log", n, app.log[-1][0] if n else 0, pos and round(pos[0], 1)), lambda: self.stats(app, pos))
        for i, (lab, val, c) in enumerate((("contacts", str(n), "hi"), ("countries", str(dxcc), "success"),
                                           ("best DX", "%s %s" % (best[1], fmt_dist(best[0], m)) if best[0] else "-", "magenta"))):
            g.t(lab, x + (0, 130, 270)[i], y + 90, 19, "dim")
            g.t(val, x + (0, 130, 270)[i], y + 110, 28, c, True)
        ty = y + 158
        cols = (0, 78, 160, 330, 450, 580, 700)
        for c, lab in zip(cols, ("DATE", "UTC", "CALL", "MHz", "MODE", "RST", "LOCATOR")):
            g.t(lab, x + c, ty, 18, "dim")
        for i, q in enumerate(reversed(app.log[-10:])):
            yy = ty + 26 + i * 29
            if i == 0:
                g.box(x - 4, yy - 2, w, 28, "edge", 140)
            z = time.gmtime(q[0])
            for c, s, col in zip(cols, (time.strftime("%d %b", z), time.strftime("%H:%M", z), q[1], fmt_num(q[2]),
                                        "DV" if q[3] == "DIGITALVOICE" else q[3], "%s/%s" % (q[4], q[5]), q[6]),
                                 ("dim", "txt", "hi", "teal", "txt", "txt", "ice")):
                g.t(s, x + c, yy, 21, col, c == 160, maxw=165 if c == 160 else 120)
        if not n:
            g.t("Type a callsign on the left and press ENTER.", x, ty + 40, 24, "txt")

    @staticmethod
    def stats(app, pos):
        ent, best = set(), (0, "")
        for q in app.log:
            got = lookup(q[1])
            if got:
                ent.add(got[0][0])
                if pos:
                    p = hm.grid_to_latlon(q[6]) if q[6] else got[1]
                    d = hm.gc_dist_bearing(pos[0], pos[1], *p)[0]
                    if d > best[0]:
                        best = (d, q[1])
        return len(ent), best


class Ref(Page):
    name, title, sub, group = "REF", "Quick reference", "Q codes, tones", GROUP
    icon = "1141 4144 4447 1949 1119 4181 8189 8949"
    help = ("Spell a callsign in the phonetic alphabet and in Morse, look up Q codes, CW",
            "abbreviations, RST reports, CTCSS tones and the IARU Region 1 bands.",
            "88.5 and 123.0 Hz, in green, are among the most used on repeaters.")
    SECTIONS = ("Phonetic speller", "Q codes", "CW abbreviations", "RST reports", "CTCSS tones", "Ham bands")
    fields = (Field("rf_sec", "Section", kind="choice", choices=SECTIONS),)
    extra_fields = (Field("rf_text", "Spell this", kind="text", charset="call", size=14),)

    def visible(self, app):
        return self.fields + self.extra_fields if int(app.v["rf_sec"]) == 0 else self.fields

    def draw(self, g, app, x, y, w, h):
        sec = int(app.v["rf_sec"]) % len(self.SECTIONS)
        g.t(self.SECTIONS[sec], x, y, 28, "hi", True)
        y += 48
        if sec == 0:
            s = app.v["rf_text"].strip() or "EA8ABC"
            for i, c in enumerate(s[:14]):
                xx, yy = x + (i // 7) * (w // 2), y + (i % 7) * 62
                g.t(c, xx, yy, 44, "success", True)
                g.t(PHONETIC.get(c, "?"), xx + 48, yy + 2, 28, "hi", True)
                g.t(MORSE.get(c, ""), xx + 48, yy + 30, 22, "teal", True)
            return
        table = {1: QCODES, 2: CWABBR, 3: RST, 5: [(b[0], "%s - %s MHz" % (fmt_num(b[1]), fmt_num(b[2]))) for b in BANDS]}.get(sec)
        if sec == 4:
            for i, t in enumerate(CTCSS):
                cx, cy = x + (i // 13) * (w // 3), y + (i % 13) * 34
                g.tr(str(i + 1), cx + 34, cy + 2, 20, "dim")
                g.t("%.1f" % t, cx + 48, cy, 24, "hi" if t not in (88.5, 123.0) else "success", True)
            return
        per = (len(table) + 1) // 2 if len(table) > 13 else len(table)
        st = min(42, 440 // per)
        for i, (k, d) in enumerate(table):
            cx, cy = x + (i // per) * (w // 2), y + (i % per) * st
            g.t(k, cx, cy, 24, "success", True)
            g.t(d, cx + 88, cy + 1, 22, "txt", maxw=w // 2 - 96 if len(table) > 13 else None)


PAGES = (Link, Lora, Power, Morse, Log, Ref)
