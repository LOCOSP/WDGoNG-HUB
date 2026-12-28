"""Ham Toolkit 2 - the pocket shack of a radio amateur, for WatchDogsGo NG.

24 pages behind one menu, all offline: antennas, filters and matching; band plan, SWR, coax,
radiated power and exposure; locator, gray-line map, beacons, callsign lookup, dish pointing
and direction finding; link budget, LoRa airtime, batteries, Morse, a logbook and reference.

    main.py             menu, input, saved state
    htk_ui.py           drawing helper, fields, formatting
    htk_math.py         every formula (pure functions)
    htk_data.py         tables: band plan, cables, beacons, magnetic model...
    htk_dxcc.py         callsign prefixes
    htk_pages_*.py      the pages, six per file
    map_*.png           world map drawn from Natural Earth (public domain)
    smith.png           Smith chart grid

Keys: arrows, ENTER, TAB = menu, H or ? = help for the page you are on. Permissions: gps
(optional, your position) and loot_write (only when you choose "Export ADIF" in LOG).
It never transmits and never reads your loot.
"""
import htk_math as hm
import htk_pages_ant
import htk_pages_field
import htk_pages_geo
import htk_pages_rf
from htk_data import PRESETS
from htk_ui import CHARSETS, DIGITS, G, GROUP_COLOR, fmt_num, hm_utc, pretty_grid

VERSION = "2.0"
SAVE_FILE, LOG_FILE = "state.json", "log.json"
PAGES = tuple(c() for mod in (htk_pages_ant, htk_pages_rf, htk_pages_geo, htk_pages_field) for c in mod.PAGES)
NAMES = [p.name for p in PAGES]
COLS = 6
FREQ_PAGES = {p.name for p in PAGES if any(f.key == "freq" for f in p.fields)}
_OLD_TABS = {None: ("ANTENNA", "SWR", "dBm", "COAX", "ERP", "GRID"),            # 1.0.x
             2: ("ANTENNA", "BANDS", "SWR", "dBm", "COAX", "ERP", "GRID")}      # 1.1.x

DEFAULTS = {
    "freq": 145.5, "vf": 0.95, "ant": 0, "wire": 1.6, "metric": True, "help_seen": False,
    "swr": 1.5, "fwd": 100.0, "ref": 4.0, "lvl": -73.0, "lvl_unit": 0, "cable": 3, "len": 20.0,
    "txw": 100.0, "feed": 1.3, "other": 0.3, "gain": 2.15, "gain_unit": 0, "my": "", "dx": "JO62QM",
    "tr_len": 20.1, "tr_res": 6.95, "tr_tgt": 7.1, "tr_ends": 0,
    "ml_circ": 3.0, "ml_dia": 22.0, "ml_w": 10.0,
    "sm_r": 25.0, "sm_x": 30.0, "sm_net": 0,
    "fl_fc": 160.6, "fl_type": 0, "fl_n": 2,
    "co_l": 1.0, "co_mode": 0, "co_core": 3, "co_wire": 0.5, "co_c": 100.0, "co_dia": 10.0, "co_gap": 0.5,
    "sf_mode": 0, "sf_tx": 50.0, "mp_off": 0.0, "bc_band": 0, "px_call": "",
    "ds_sat": 0, "ds_lon": 0.0, "ds_off": 25.0, "fx_brg": 0.0, "fx_ref": 0,
    "lk_km": 10.0, "lk_h1": 10.0, "lk_h2": 10.0, "lk_tx": 22.0, "lk_g": 4.0, "lk_sens": -131.5,
    "lo_pre": 1, "lo_sf": 4, "lo_bw": 2, "lo_cr": 0, "lo_len": 50.0, "lo_hops": 3.0, "lo_duty": 10.0,
    "pw_ah": 3.0, "pw_v": 3.7, "pw_use": 85.0, "pw_rx": 12.0, "pw_tx": 120.0, "pw_duty": 2.0, "pw_pan": 1.0, "pw_sun": 3.0,
    "mo_mode": 0, "mo_wpm": 8.0, "mo_text": "CQ CQ DE EA8", "mo_lvl": 2, "mo_run": 0, "mo_best": 0,
    "lg_call": "", "lg_mode": 0, "lg_rs": "", "lg_rr": "", "lg_grid": "", "lg_me": "",
    "rf_sec": 0, "rf_text": "",
}
TEXT_MAX = {f.key: f.size for p in PAGES for f in p.fields + p.extra_fields
            if f.kind == "text"}
LIMITS = {f.key: (f.lo, f.hi) for p in PAGES for f in p.fields + p.extra_fields if f.kind == "num"}


def _good_log(rows):
    out = []
    for q in rows if isinstance(rows, list) else ():
        if isinstance(q, list) and len(q) == 7 and isinstance(q[0], int) and isinstance(q[2], (int, float)) \
                and all(isinstance(q[i], str) for i in (1, 3, 4, 5, 6)) and (not q[6] or hm.grid_valid(q[6])):
            out.append(q)
    return out


class Extra:
    # ---------------------------------------------------------------- lifecycle
    def on_load(self, ctx):
        self.ctx, self.now, self.t = ctx, ctx.now(), 0.0
        saved = ctx.storage.read_json(SAVE_FILE, default=None)
        saved = saved if isinstance(saved, dict) else {}
        self.v = dict(DEFAULTS)
        for k, d in DEFAULTS.items():
            got = saved.get(k)
            if isinstance(d, bool):
                if isinstance(got, bool):
                    self.v[k] = got
            elif isinstance(d, str):
                if isinstance(got, str):
                    self.v[k] = got.upper()[:TEXT_MAX.get(k, 8)]
            elif isinstance(got, (int, float)) and not isinstance(got, bool) and got == got and abs(got) < 1e12:
                lo, hi = LIMITS.get(k, (None, None))
                got = got if lo is None else min(max(got, lo), hi)
                self.v[k] = type(d)(got)
        if saved and saved.get("layout") != 3:             # 1.x: page index -> name, new help
            tabs = _OLD_TABS.get(saved.get("layout"), _OLD_TABS[2])
            i = saved.get("page", 0)
            saved["page"] = tabs[i % len(tabs)] if isinstance(i, int) else NAMES[0]
            self.v["help_seen"] = False
        self.page = NAMES.index(saved["page"]) if saved.get("page") in NAMES else 0
        fox = saved.get("fox")
        self.fox = [s for s in fox if isinstance(s, list) and len(s) == 3
                    and all(isinstance(a, (int, float)) for a in s)][:12] if isinstance(fox, list) else []
        raw = ctx.storage.read_json(LOG_FILE, default=[])
        self.log = _good_log(raw)
        self.home, self.help = True, not self.v["help_seen"]
        self.sel = {}
        self.buf, self.msg, self.pending, self.cache = None, ("", "warn", -9.0), (None, 0.0), {}
        self.preset, self.dirty = -1, False
        self.saved_at = 0.0

    def on_enter(self, ctx):
        self.ctx, self.buf, self.home = ctx, None, True

    def on_exit(self, ctx):
        self.commit()
        self.save()

    def on_unload(self, ctx):
        self.save()

    def save(self):
        if not self.dirty:
            return
        data = dict(self.v, page=NAMES[self.page], layout=3, fox=self.fox)
        try:
            self.ctx.storage.write_json(SAVE_FILE, data)
            self.dirty = False
        except Exception as e:                              # storage full / unavailable: keep going
            self.ctx.log("could not save the settings: %s" % e, "warn")

    def save_log(self):
        try:
            return self.ctx.storage.write_json(LOG_FILE, self.log) is not False
        except Exception as e:
            self.ctx.log("could not save the log: %s" % e, "warn")
            return False

    # ---------------------------------------------------------------- services for the pages
    def say(self, s, color="success"):
        self.msg = (s, color, self.t)

    def confirm(self, what, question):
        """True on the second ENTER within 4 seconds."""
        if self.pending[0] == what and self.t - self.pending[1] < 4:
            self.pending = (None, 0.0)
            return True
        self.pending = (what, self.t)
        self.say(question, "warn")
        return False

    def cached(self, key, fn):
        """Remember a slow result; one entry per kind of question is enough."""
        slot = key[:2] if key[0] == "sun" else key[0]
        got = self.cache.get(slot)
        if got is None or got[0] != key:
            got = self.cache[slot] = (key, fn())
        return got[1]

    def here(self):
        """(lat, lon, source) from the typed locator, else the GPS, else None."""
        my = self.v["my"].strip()
        if my:
            return hm.grid_to_latlon(my) + ("typed",) if hm.grid_valid(my) else None
        ctx = self.ctx
        gps = ctx.gps
        fix = gps.fix() if gps is not None else None
        if fix and fix.get("valid"):
            return fix["lat"], fix["lon"], "GPS, %d sats" % fix.get("sats", 0)
        return None

    def declination(self, pos):
        key = ("decl", round(pos[0], 1), round(pos[1], 1), int(self.now // 86400))
        return self.cached(key, lambda: hm.declination(pos[0], pos[1], self.now))

    def put(self, key, val):
        if key in LIMITS:
            lo, hi = LIMITS[key]
            val = min(max(val, lo), hi)
        self.v[key] = val
        self.dirty = True

    # ---------------------------------------------------------------- fields
    def fields(self):
        return PAGES[self.page].visible(self)

    def field(self):
        fs = self.fields()
        return fs[self.sel.get(self.page, 0) % len(fs)]

    def commit(self):
        if self.buf is None:
            return
        f, s, self.buf = self.field(), self.buf, None
        if s.strip("-.") == "":
            return
        try:
            self.set_num(f, float(s))
        except ValueError:
            self.say("not a number: " + s, "warn")

    def set_num(self, f, val):
        lo, hi = f.lo, f.hi
        if (lo is not None and val < lo) or (hi is not None and val > hi):
            self.say("limits: %s to %s" % (fmt_num(lo), fmt_num(hi)), "warn")
        self.put(f.key, val)
        v = self.v
        if f.key == "ref":                                  # keep the SWR page consistent
            if v["fwd"] > 0 and v["ref"] < v["fwd"]:
                v["swr"] = min(99.0, hm.gamma_to_swr((v["ref"] / v["fwd"]) ** .5))
            elif v["fwd"] > 0:
                self.say("reflected >= forward: check the meter", "warn")
        elif f.key in ("swr", "fwd"):
            v["ref"] = v["fwd"] * hm.swr_to_gamma(v["swr"]) ** 2

    # ---------------------------------------------------------------- input
    def go(self, i):
        self.commit()
        self.page, self.home, self.dirty = i % len(PAGES), False, True
        self.msg = ("", "warn", -9.0)

    def keys(self):
        ctx, pressed = self.ctx, self.ctx.key_pressed
        chars = ctx.chars()
        if self.help:
            if chars or any(pressed(k) for k in ("enter", "space", "left", "right", "up", "down", "tab", "backspace")):
                self.help = False
                if not self.v["help_seen"]:
                    self.v["help_seen"] = self.dirty = True
            return
        if "?" in chars:
            self.commit()
            self.help = True
            return
        if pressed("tab"):
            self.commit()
            self.home = not self.home
            return
        if self.home:
            self.home_keys(pressed, chars)
            return
        page = PAGES[self.page]
        if pressed("left") or pressed("right"):
            self.go(self.page + (1 if pressed("right") else -1))
            return
        if pressed("up") or pressed("down"):
            self.commit()
            n = len(self.fields())
            self.sel[self.page] = (self.sel.get(self.page, 0) % n + (1 if pressed("down") else -1)) % n
            return
        f = self.field()
        if f.kind == "text":
            self.text_keys(page, f, pressed, chars)
            return
        if page.keys(self, chars):
            return
        if not page.grabs:
            if pressed("h"):
                self.commit()
                self.help = True
                return
            if pressed("m"):
                self.commit()
                self.home = True
                return
            if pressed("u"):
                self.put("metric", not self.v["metric"])
                self.say("units: " + ("metric" if self.v["metric"] else "imperial"))
            if page.name in FREQ_PAGES and (pressed("b") or pressed("p")):
                self.commit()
                if pressed("b"):
                    self.put("freq", round(hm.next_band(self.v["freq"]), 4))
                    self.say("%s band" % hm.band_of(self.v["freq"]))
                else:
                    self.preset = (self.preset + 1) % len(PRESETS)
                    self.put("freq", PRESETS[self.preset][1])
                    self.say("%s: %s MHz" % (PRESETS[self.preset][0], fmt_num(self.v["freq"])))
        if f.kind == "action":
            if pressed("enter") or pressed("space"):
                page.action(self, f.key)
        elif f.kind == "choice":
            d = 1 if pressed("equal") or pressed("enter") or pressed("space") else -1 if pressed("minus") else 0
            if d:
                self.put(f.key, (int(self.v[f.key]) + d) % len(f.choices))
        else:
            self.num_keys(f, pressed, chars)

    def home_keys(self, pressed, chars):
        n, p = len(PAGES), self.page
        for ch in chars:
            i = ord(ch.lower()) - 97
            if 0 <= i < n:
                self.go(i)
                return
        if pressed("enter") or pressed("space"):
            self.go(p)
        elif pressed("left") or pressed("right"):
            self.page = (p + (1 if pressed("right") else -1)) % n
        elif pressed("up") or pressed("down"):
            self.page = (p + (COLS if pressed("down") else -COLS)) % n

    def text_keys(self, page, f, pressed, chars):
        val = self.v[f.key]
        for ch in chars:
            if ch.upper() in CHARSETS[f.charset] and len(val) < f.size:
                val += ch.upper()
        if pressed("backspace"):
            val = val[:-1]
        if val != self.v[f.key]:
            self.put(f.key, val)
        if pressed("enter"):
            if f.charset == "grid" and val and not hm.grid_valid(val):
                self.say("a locator looks like IL18, IL18rl or IL18rl52", "warn")
            else:
                page.submit(self, f)

    def num_keys(self, f, pressed, chars):
        for ch in chars:
            ch = "." if ch == "," else ch
            if ch in DIGITS and len(self.buf or "") < 14:
                self.buf = (self.buf or "") + ch
            elif ch == "-" and f.lo is not None and f.lo < 0 and self.buf is not None:
                self.buf = self.buf[1:] if self.buf.startswith("-") else "-" + self.buf     # 7 3 - = -73
                return
        if pressed("backspace"):
            self.buf = (fmt_num(self.v[f.key]) if self.buf is None else self.buf)[:-1]
        if pressed("enter"):
            self.commit()
        elif self.buf is None and (pressed("equal") or pressed("minus")):
            step = f.step(self.v[f.key]) if callable(f.step) else f.step
            val = round(self.v[f.key] + (step if pressed("equal") else -step), 6)
            self.set_num(f, min(max(val, f.lo), f.hi))

    # ---------------------------------------------------------------- frame
    def on_frame(self, ctx, dt):
        self.ctx, self.now = ctx, ctx.now()
        self.t += dt
        self.keys()
        if not self.home and not self.help:
            PAGES[self.page].tick(self, dt)
        if self.dirty and self.t - self.saved_at > 5:
            self.saved_at = self.t
            self.save()
        g = G(ctx)
        if self.help:
            self.draw_help(g)
        elif self.home:
            self.draw_home(g)
        else:
            self.draw_page(g)

    def draw_page(self, g):
        w, h, page = g.w, g.h, PAGES[self.page]
        col = GROUP_COLOR[page.group]
        g.box(0, 0, 6, 40, col)
        x = g.t(page.name, 16, 1, 34, col, True)
        g.t(page.title, x + 16, 10, 22, "txt")
        prv, nxt = NAMES[(self.page - 1) % len(PAGES)], NAMES[(self.page + 1) % len(PAGES)]
        g.tr("< %s   %s >" % (prv, nxt), w - 140, 10, 20, "dim")
        g.tr(hm_utc(self.now) + " UTC", w, 8, 22, "ice", True)
        g.box(0, 44, w, 1, col, 150)
        top, left = 58, 380
        out = left + 24
        self.draw_fields(g, 0, top, left)
        self.draw_footer(g, page)       # before the page: the game drops what comes last if it runs late
        page.draw(g, self, out, top, w - out, h - top - 34)

    def draw_footer(self, g, page):
        y = g.h - 24
        if self.msg[0] and self.t - self.msg[2] < 4:
            g.box(0, y - 4, g.w, 28, "edge", 220)
            g.t(self.msg[0], 10, y - 1, 22, self.msg[1], True)
            return
        kind = self.field().kind
        s = {"text": "[UP/DOWN] field  type, [ENTER]", "choice": "[UP/DOWN] field  [-/+] change",
             "action": "[UP/DOWN] field  [ENTER] do it"}.get(kind, "[UP/DOWN] field  number [ENTER], [-/+] nudge")
        if kind != "text":
            if page.keys_hint and not (page.name == "PREFIX"):
                s += "  " + page.keys_hint
            if page.name in FREQ_PAGES:
                s += "  [B]and [P]reset"
        elif page.name == "PREFIX":
            s = page.keys_hint
        g.t(s, 0, y, 19, "dim")
        g.tr("[TAB] menu  [?] help", g.w, y, 19, "dim")

    def draw_fields(self, g, x, y, w):
        fs = self.fields()
        sel = self.sel.get(self.page, 0) % len(fs)
        for i, f in enumerate(fs):
            on = i == sel
            if f.kind == "action":
                g.box(x, y, w, 34, "teal" if on else "edge", 255 if on else 110)
                g.t(f.label, x + 14, y + 6, 22, "void" if on else "txt", on)
                y += 40
                continue
            g.box(x, y, w, 50, "edge", 210 if on else 70)
            if on:
                g.box(x, y, 4, 50, "hi")
            g.t(f.label, x + 14, y + 3, 18, "txt" if on else "dim")
            color = "hi" if on else "txt"
            cur = "_" if on and int(self.t * 2) % 2 == 0 else ""
            if f.kind == "choice":
                s = f.choices[int(self.v[f.key]) % len(f.choices)]
                s = "< %s >" % s if on else s
            elif f.kind == "text":
                s = self.v[f.key]
                if f.charset == "grid":
                    color = "warn" if s and not hm.grid_valid(s) else color
                    s = pretty_grid(s)
                room = int((w - 40) / (24 * .4545 + 1))
                s = ("(GPS)" if f.key == "my" and not s else s)[-room:] + cur
            else:
                s = self.buf + cur if on and self.buf is not None else fmt_num(self.v[f.key])
                s += " " + f.unit if f.unit else ""
            g.t(s, x + 14, y + 22, 25, color, on, maxw=w - 20)
            y += 56

    def draw_home(self, g):
        w, h = g.w, g.h
        self.ctx.image("icon.png", 0, 0)
        g.t("HAM TOOLKIT", 78, 0, 38, "ice", True)
        g.t("the pocket shack of a radio amateur", 80, 38, 19, "dim")
        pos = self.here()
        g.tr(hm_utc(self.now) + ":%02d UTC" % (self.now % 60), w, 0, 34, "hi", True)
        if pos:
            el = hm.elevation(pos[0], pos[1], hm.sun_point(self.now))
            s = "%s   sun %+.0f deg, %s" % (hm.to_grid(pos[0], pos[1], 6), el, "day" if el > 6 else "gray line!" if el > -6 else "night")
        else:
            s = "no position yet: GRID page"
        g.tr(s, w, 38, 20, "ice" if pos else "warn")
        gap, y = 8, 70
        tw, th = (w - gap * (COLS - 1)) / COLS, 90
        for i, p in enumerate(PAGES):
            c = i % COLS
            x, col, on = c * (tw + gap), GROUP_COLOR[p.group], i == self.page
            if c == 0:
                g.t(p.group, 0, y, 18, col, True)
                y += 23
            g.box(x, y, tw, th, col if on else "edge", 60 if on else 85)
            if on:
                g.frame(x, y, tw, th, col)
                g.frame(x + 1, y + 1, tw - 2, th - 2, col)
            g.t(p.name, x + 12, y + 8, 26, "hi" if on else "txt", True)
            g.t(p.sub, x + 12, y + 62, 18, col if on else "dim", maxw=tw - 18)
            g.t(chr(97 + i), x + 12, y + 36, 20, "dim")
            for seg in p.icon.split():
                a, b, d, e = (int(k) for k in seg)
                k = 4.2
                g.line(x + tw - 50 + a * k, y + 12 + b * k, x + tw - 50 + d * k, y + 12 + e * k, col, 2)
            if c == COLS - 1:
                y += th + 10
        if self.msg[0] and self.t - self.msg[2] < 4:
            g.t(self.msg[0], 0, h - 24, 21, self.msg[1], True)
        else:
            g.t("[ARROWS] choose   [ENTER] open   or press its letter   [?] help   [ESC] leave", 0, h - 24, 19, "dim")

    def draw_help(self, g):
        first = not self.v["help_seen"]
        w, h, page = g.w, g.h, PAGES[self.page]
        whole = self.home or first
        col = "teal" if whole else GROUP_COLOR[page.group]
        g.frame(0, 0, w, h, col)
        y = 18
        g.t("HAM TOOLKIT %s" % VERSION if whole else "%s - %s" % (page.name, page.title), 28, y, 34, col, True)
        g.tr("by h0tbyt3 (EA8)", w - 28, y + 10, 20, "dim")
        y += 58
        for s in (("24 tools for the shack and the hill, all of them offline. Pick one in the menu with the",
                   "arrows and ENTER, or press its letter. Inside a page, LEFT and RIGHT go to the next one.")
                  if whole else page.help):
            g.t(s, 28, y, 23, "txt")
            y += 33
        y += 18
        for k, d in (("TAB  (or M)", "back to the menu"), ("UP / DOWN", "choose a field"),
                     ("number + ENTER", "type a value; - / + nudge it"), ("- / +", "change a choice"),
                     ("7 3 - ENTER", "a negative number: -73"), ("B / P", "next ham band / next well-known frequency"),
                     ("U", "metric / imperial"), ("? (or H)", "help for the page you are on"), ("ESC", "leave the extra")):
            g.t(k, 28, y, 21, "ice", True)
            g.t(d, 250, y, 21, "txt")
            y += 29
        g.t("Everything you type is remembered. The formulas are the usual ones, but the tables are typical", 28, y + 14, 20, "dim")
        g.t("values: check your cable, your core and your licence. It never transmits.", 28, y + 38, 20, "dim")
        g.t("any key closes this", 28, h - 40, 22, "warn", True)
