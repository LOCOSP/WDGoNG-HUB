"""Ham Toolkit - ANTENNA, TRIM, MAGLOOP, SMITH, FILTER and COIL pages."""
import cmath
import math

import htk_math as hm
from htk_data import CORES
from htk_ui import FREQ, Field, Page, fmt_len, fmt_num, fmt_part

GROUP = "ANTENNAS & COILS"
ANT_TYPES = ("Dipole", "Ground plane", "5/8 vertical", "J-pole", "Inverted V", "End-fed half wave",
             "Full-wave loop", "Moxon", "Yagi 3 elements")


class Antenna(Page):
    name, title, sub, group = "ANTENNA", "Antenna designer", "9 types, drawn", GROUP
    icon = "1383 4346 5356 4649 5659"
    help = ("Pick a type and type the frequency: the drawing shows every dimension, live.",
            "Lengths are starting points. Cut long, measure, then use the TRIM page.",
            "Velocity factor: about 0.95 for insulated wire near ground, 0.97-0.98 for bare wire.",
            "Moxon and Yagi figures already include the end effect, so the factor is not applied.",
            "Wire diameter only matters for the Moxon.")
    fields = (FREQ, Field("ant", "Antenna", kind="choice", choices=ANT_TYPES),
              Field("vf", "Wire velocity factor", step=0.01, lo=0.5, hi=1.0),
              Field("wire", "Wire diameter", unit="mm", step=0.5, lo=0.1, hi=100))

    def draw(self, g, app, x, y, w, h):
        f, vf, m = app.v["freq"], app.v["vf"], app.v["metric"]
        lam = hm.C_MPS / f
        kind = ANT_TYPES[int(app.v["ant"]) % len(ANT_TYPES)]
        L = lambda k, v=vf: fmt_len(lam * k * v, m)
        band = hm.band_of(f)
        g.t("%s for %s MHz" % (kind, fmt_num(f)), x, y, 27, "hi", True, maxw=w - 200)
        g.tr("%s band" % band if band else "not a ham band", x + w, y + 4, 21, "success" if band else "warn", True)
        dy, dh = y + 38, 300
        g.box(x, dy, w, dh, "edge", 50)
        sketch = (self._dipole, self._gp, self._gp, self._jpole, self._invv, self._efhw, self._loop, self._moxon,
                  self._yagi)[ANT_TYPES.index(kind)]
        rows, tip = sketch(g, app, x, dy, w, dh, lam, L, kind)
        yy = dy + dh + 10
        half = (len(rows) + 1) // 2
        for col, part in enumerate((rows[:half], rows[half:])):
            g.rows(x + col * w // 2, yy, part, label_w=190, step=28)
        g.note(x, yy + half * 28 + 6, *tip)

    def _dipole(self, g, app, x, y, w, h, lam, L, kind):
        cy, x1, x2, cx = y + h // 2, x + 50, x + w - 50, x + w // 2
        g.line(x1, cy, cx - 8, cy, "hi", 4)
        g.line(cx + 8, cy, x2, cy, "hi", 4)
        # current distribution, breathing at the transmit rhythm
        a = math.sin(app.t * 3) * 46
        g.poly([(x1 + i * (x2 - x1) / 24, cy - a * math.sin(math.pi * i / 24)) for i in range(25)], "purple", 1)
        g.box(cx - 8, cy - 8, 16, 16, "warn")
        g.line(cx, cy + 8, cx, y + h, "teal", 3)
        g.t("coax + 1:1 choke", cx + 10, y + h - 28, 19, "teal")
        g.dim_h(x1, cx, cy - 62, "leg " + L(.25))
        g.dim_h(cx, x2, cy - 62, "leg " + L(.25))
        g.dim_h(x1, x2, cy + 76, "total " + L(.5), "hi", 0.24)
        return ((("Total length", L(.5), "hi"), ("Each leg", L(.25)), ("Feed impedance", "~50-73 ohm"),
                 ("Gain", "2.15 dBi")),
                ("With VF 0.95 this is the classic 142.5 / f(MHz) metres. Purple: the current - highest at the feed.",))

    def _invv(self, g, app, x, y, w, h, lam, L, kind):
        cx, top, dx = x + w // 2 - 40, y + 40, 250
        ey = top + int(dx * math.tan(math.radians(30)))
        for s in (-1, 1):
            g.line(cx + s * 8, top + 4, cx + s * dx, ey, "hi", 4)
            g.line(cx + s * dx, ey, cx + s * (dx + 50), ey + 29, "dim", 1)
        g.box(cx - 8, top - 8, 16, 16, "warn")
        g.line(cx, top + 8, cx, y + h, "teal", 3)
        g.t("120 deg", cx + 14, top + 44, 20, "warn")
        g.tr("leg " + L(.25 * .97), cx - 170, top + 40, 21, "ice", True)
        g.t("leg " + L(.25 * .97), cx + 170, top + 40, 21, "ice", True)
        drop = lam * .25 * .97 * app.v["vf"] * .5
        g.dim_v(cx + dx + 74, top, ey, "drop " + fmt_len(drop, app.v["metric"]))
        g.line(x, y + h - 6, x + w, y + h - 6, "success", 2)
        return ((("Each leg", L(.25 * .97), "hi"), ("Total wire", L(.5 * .97)), ("Feed impedance", "~50 ohm"),
                 ("Mast needed", "drop + 2.5 m or more")),
                ("About 3 % shorter than a flat dipole. Keep the wire ends out of reach: high voltage there.",))

    def _efhw(self, g, app, x, y, w, h, lam, L, kind):
        x1, y1, x2, y2 = x + 130, y + h - 70, x + w - 60, y + 60
        g.line(x1 + 24, y1, x2, y2, "hi", 4)
        g.box(x1 - 24, y1 - 24, 48, 48, "warn")
        g.tc("49:1", x1, y1 - 12, 21, "void", True)
        g.line(x1, y1 + 24, x1, y + h, "teal", 3)
        g.line(x1 - 24, y1 + 10, x + 20, y1 + 40, "dim", 3)
        g.t("counterpoise " + L(.05), x + 170, y1 + 34, 20, "dim")
        g.tc("radiator " + L(.5), (x1 + x2) / 2 - 120, (y1 + y2) / 2 - 44, 23, "ice", True)
        g.dot(x2, y2, 6, "danger")
        g.tr("high voltage end", x2 - 14, y2 - 24, 19, "danger")
        return ((("Radiator", L(.5), "hi"), ("Counterpoise", L(.05)), ("Feed impedance", "~2500 ohm"),
                 ("Transformer", "49:1 on FT240-43")),
                ("Also resonant near 2x, 3x and 4x: cut it for the 40 m band and it covers 40, 20, 15 and 10.",))

    def _loop(self, g, app, x, y, w, h, lam, L, kind):
        s, cx, top = 200, x + w // 2, y + 46
        l, r, b = cx - s // 2, cx + s // 2, top + s
        g.poly(((cx - 8, b), (l, b), (l, top), (r, top), (r, b), (cx + 8, b)), "hi", 4)
        g.box(cx - 8, b - 8, 16, 16, "warn")
        g.line(cx, b + 8, cx, y + h, "teal", 3)
        g.t("75 ohm 1/4 wave section, then coax", cx + 14, y + h - 27, 19, "teal")
        g.dim_v(r + 30, top, b, "side " + L(.255, 1))
        g.tc("total " + L(1.02, 1), cx, top + 86, 21, "hi", True)
        return ((("Wire, total", L(1.02, 1), "hi"), ("Square, side", L(.255, 1)), ("Delta, side", L(.34, 1)),
                 ("Feed impedance", "~100-120 ohm")),
                ("306 / f(MHz) metres of wire. Fed at the bottom or top: horizontal polarisation; at the side: vertical.",))

    def _jpole(self, g, app, x, y, w, h, lam, L, kind):
        ty, by = y + 26, y + h - 40
        H, lx = by - ty, x + int(w * .42)
        sx, sy = lx + 34, by - H // 3
        for a in ((lx, ty, lx, by), (sx, sy, sx, by), (lx, by, sx, by)):
            g.line(*a, "hi", 4)
        tap = by - 18
        g.dot(lx, tap, 5, "warn")
        g.dot(sx, tap, 5, "warn")
        g.line(sx, tap, x + int(w * .8), tap, "teal", 3)
        g.t("coax", x + int(w * .8) + 8, tap - 11, 20, "teal")
        g.dim_v(lx - 30, ty, by, "long element " + L(.75), left=True)
        g.dim_v(sx + 30, sy, tap - 22, "stub " + L(.25))
        g.t("feed tap ~" + fmt_len(lam * .05, app.v["metric"]) + " up", sx + 40, tap + 8, 20, "warn")
        return ((("Long element", L(.75), "hi"), ("Stub", L(.25)), ("Feed tap from base", "~" + L(.05, 1)),
                 ("Gain", "~2.2 dBi, no radials")),
                ("Slide the tap for minimum SWR and put a choke at the feed point.",))

    def _gp(self, g, app, x, y, w, h, lam, L, kind):
        coil = kind == "5/8 vertical"
        bx, by, ty = x + w // 2, y + int(h * .7), y + 22
        top = by - (36 if coil else 0)
        g.line(bx, ty, bx, top, "hi", 4)
        if coil:
            for i in range(6):
                s = 8 if i % 2 else -8
                g.line(bx - s, top + i * 6, bx + s, top + i * 6 + 6, "warn", 2)
            g.t("matching coil", bx + 18, by - 32, 19, "warn")
        for dx, dy, c in ((-260, 56, "txt"), (260, 56, "txt"), (-130, 28, "dim"), (130, 28, "dim")):
            g.line(bx, by, bx + dx, by + dy, c, 3)
        g.dot(bx, by, 6, "warn")
        g.line(bx, by, bx, y + h, "teal", 3)
        k = .625 if coil else .25
        g.dim_v(bx + 34, ty, top - 4, "radiator " + L(k))
        g.t("4 radials " + L(.25 * 1.05), x + 14, by + 58, 21, "ice", True)
        rows = (("Radiator", L(k), "hi"), ("Radials, 4 of", L(.25 * 1.05)),
                ("Feed impedance", "needs the coil" if coil else "~36 flat, ~50 sloped"),
                ("Low-angle gain", "~3 dB over 1/4 wave" if coil else "~0 dBd at best"))
        tip = ("Radials about 5 % longer than the radiator. Sloping them down 45 deg brings the feed to 50 ohm.",)
        return rows, tip

    def _moxon(self, g, app, x, y, w, h, lam, L, kind):
        a, b, c, d = hm.moxon(app.v["freq"], app.v["wire"])
        s = 480 / a
        fl = lambda v: fmt_len(v, app.v["metric"])
        lx, cx = x + w // 2 - 240, x + w // 2
        rx, top = lx + 480, y + 62
        yb, yc = top + b * s, top + (b + c) * s
        yd = top + (b + c + d) * s
        g.poly(((lx, yb), (lx, top), (cx - 8, top)), "hi", 4)
        g.poly(((cx + 8, top), (rx, top), (rx, yb)), "hi", 4)
        g.poly(((lx, yc), (lx, yd), (rx, yd), (rx, yc)), "ice", 4)
        g.box(cx - 8, top - 8, 16, 16, "warn")
        g.t("driver", lx + 16, top + 10, 20, "hi")
        g.t("reflector", lx + 16, yd - 30, 20, "ice")
        g.dim_h(lx, rx, top - 20, "A  " + fl(a), "txt", 0.25)
        g.t("B " + fl(b), rx + 14, (top + yb) / 2 - 10, 20, "hi", True)
        g.t("C " + fl(c), rx + 14, (yb + yc) / 2 - 10, 20, "warn", True)
        g.t("D " + fl(d), rx + 14, (yc + yd) / 2 - 10, 20, "ice", True)
        g.line(cx, top - 40, cx, top - 56, "success", 3)
        g.t("beams this way", cx + 10, top - 60, 19, "success")
        return ((("A  width", fl(a), "hi"), ("B  driver tails", fl(b)), ("C  tip gap", fl(c), "warn"),
                 ("D  reflector tails", fl(d)), ("Boom (B+C+D)", fl(b + c + d)), ("Feed impedance", "~50 ohm, direct")),
                ("About 6 dBi with an excellent front-to-back. The tip gap C is critical: use a rigid insulator.",))

    def _yagi(self, g, app, x, y, w, h, lam, L, kind):
        cx, cy, s = x + w // 2, y + h // 2 + 6, 230 / .495
        g.line(cx - 230, cy, cx + 230, cy, "dim", 6)
        for px, k, lab, col in ((-230, .495, "reflector", "ice"), (-10, .473, "driven", "hi"), (220, .440, "director", "teal")):
            hh = k * s / 2
            g.line(cx + px, cy - hh, cx + px, cy + hh, col, 5)
            g.t(lab, cx + px + 10, cy - hh - 4, 20, col, True)
            g.t(L(k, 1), cx + px + 10, cy - hh + 18, 21, col)
        g.box(cx - 17, cy - 8, 16, 16, "warn")
        g.dim_h(cx - 230, cx - 10, cy + 62, L(.2, 1), "dim")
        g.dim_h(cx - 10, cx + 220, cy + 62, L(.2, 1), "dim")
        g.line(cx + 270, cy, cx + 330, cy, "success", 3)
        g.line(cx + 330, cy, cx + 316, cy - 9, "success", 3)
        g.line(cx + 330, cy, cx + 316, cy + 9, "success", 3)
        return ((("Reflector", L(.495, 1), "ice"), ("Driven element", L(.473, 1), "hi"), ("Director", L(.440, 1), "teal"),
                 ("Boom", L(.4, 1)), ("Gain", "~7-8 dBi"), ("Feed impedance", "~20-30 ohm: match it")),
                ("Rule-of-thumb sizes for thin elements. Model it before you cut metal.",))


class Trim(Page):
    name, title, sub, group = "TRIM", "Trim to resonance", "how much to cut", GROUP
    icon = "0454 5494 3346 4336 6286 6684"
    help = ("Built it and it resonates in the wrong place? Type the length you have now and",
            "the frequency where the SWR dips; the page tells you what to cut or add.",
            "Resonance goes as 1 / length, so the correction is simple - but nearby objects",
            "and the ground pull it too. Do two thirds of the cut, measure, do the rest.")
    fields = (Field("tr_len", "Total length now", unit="m", step=0.05, lo=0.001, hi=10000),
              Field("tr_res", "Resonates at", unit="MHz", step=0.05, lo=0.01, hi=100000),
              Field("tr_tgt", "Target", unit="MHz", step=0.05, lo=0.01, hi=100000),
              Field("tr_ends", "Trim at", kind="choice", choices=("both ends", "one end")))

    def draw(self, g, app, x, y, w, h):
        v, m = app.v, app.v["metric"]
        new = v["tr_len"] * v["tr_res"] / v["tr_tgt"]
        d = new - v["tr_len"]
        n = 2 if int(v["tr_ends"]) == 0 else 1
        if abs(d) < v["tr_len"] * 5e-4:
            g.t("Spot on - leave it alone", x, y, 34, "success", True)
        else:
            g.t("%s %s%s" % ("CUT" if d < 0 else "ADD", fmt_len(abs(d) / n, m), " from each end" if n == 2 and d < 0
                             else " to each end" if n == 2 else ""), x, y, 34, "danger" if d < 0 else "success", True)
        s = min(1.0, v["tr_len"] / new) if new else 1
        full, by = w - 60, y + 120
        now_w = full * (1 if d <= 0 else s)
        new_w = full * (new / v["tr_len"] if d <= 0 else 1)
        cx = x + 30 + full / 2
        for ww, yy, col, lab in ((now_w, by, "txt", "now  " + fmt_len(v["tr_len"], m)),
                                 (new_w, by + 80, "hi", "target  " + fmt_len(new, m))):
            x0 = cx - ww / 2 if n == 2 else x + 30
            g.line(x0, yy, x0 + ww, yy, col, 5)
            g.t(lab, x + 60, yy - 32, 21, col, True)
        for side in ((0, 1) if n == 2 else (1,)):
            a = (cx + (-1 if side == 0 else 1) * new_w / 2) if n == 2 else x + 30 + new_w
            b = (cx + (-1 if side == 0 else 1) * now_w / 2) if n == 2 else x + 30 + now_w
            g.box(min(a, b), by - 5, max(2, abs(a - b)), 90, "danger" if d < 0 else "success", 90)
        g.rows(x, by + 130, (("New total length", fmt_len(new, m), "hi"), ("Change in total", ("-" if d < 0 else "+") + fmt_len(abs(d), m)),
                             ("Change", "%+.2f %%" % (100 * d / v["tr_len"])),
                             ("Rate near target", "%.1f kHz per cm" % (v["tr_tgt"] * 10 / new))))
        g.note(x, by + 262, "Low resonance = too long. High resonance = too short.",
               "Measure at the feed point if you can: the coax hides and shifts the dip.")


class MagLoop(Page):
    name, title, sub, group = "MAGLOOP", "Small magnetic loop", "small loop, big kV", GROUP
    icon = "2141 4163 6365 6547 4727 2705 0503 0321"
    help = ("A round, single-turn copper loop: capacitor to resonate it, bandwidth, efficiency",
            "and the voltage across the capacitor. Best between 1/8 and 1/4 wave around.",
            "Real loops lose more: joints, capacitor contacts and the ground are not included.",
            "The capacitor voltage is lethal and burns: never touch the loop while transmitting,",
            "and keep a distance - the magnetic field close to it is very strong.")
    fields = (FREQ, Field("ml_circ", "Circumference", unit="m", step=0.1, lo=0.05, hi=200),
              Field("ml_dia", "Tube diameter", unit="mm", step=1.0, lo=0.5, hi=500),
              Field("ml_w", "TX power", unit="W", step=5.0, lo=0.1, hi=5000))

    def draw(self, g, app, x, y, w, h):
        v, m = app.v, app.v["metric"]
        if v["ml_dia"] / 1000.0 > v["ml_circ"] / 8:
            g.t("The tube is too thick for that loop", x, y, 24, "warn", True)
            return
        r = hm.magloop(v["freq"], v["ml_circ"], v["ml_dia"], v["ml_w"])
        lam = hm.C_MPS / v["freq"]
        if r["size"] > .25:
            g.t("Too big for %s MHz" % fmt_num(v["freq"]), x, y, 32, "danger", True)
            g.t("A small loop here is %s to %s around." % (fmt_len(lam / 8, m), fmt_len(lam / 4, m)), x, y + 52, 23, "txt")
            g.t("Change the circumference, or press [B] until you reach a lower band.", x, y + 84, 21, "dim")
            return
        g.t("%.1f kV on the capacitor" % (r["vpk"] / 1000), x, y, 32, "danger" if r["vpk"] > 1000 else "warn", True)
        cx, cy, R = x + w - 150, y + 196, 120
        g.ring(cx, cy, R, "warn", 9)
        for i in range(3):
            q = (app.t * .5 + i / 3.0) % 1
            for s in (-1, 1):
                px = cx + s * (R + 6 + q * 20)
                g.line(px, cy - 24 + q * 8, px, cy + 24 - q * 8, "purple", 2)
        g.box(cx - 22, cy - R - 6, 44, 22, "void")
        g.line(cx - 7, cy - R - 16, cx - 7, cy - R + 20, "hi", 4)
        g.line(cx + 7, cy - R - 16, cx + 7, cy - R + 20, "hi", 4)
        g.ring(cx, cy + R - 36, 26, "teal", 4)
        g.tc("feed loop 1/5", cx, cy + 14, 19, "teal")
        g.tc("diameter " + fmt_len(r["dia"], m), cx, cy - 40, 20, "ice", True)
        db = 10 * math.log10(r["eff"])
        y2 = g.rows(x, y + 52, (
            ("Tuning capacitor", fmt_part(("C", r["C"])), "hi"), ("Efficiency", "%.0f %%  (%.1f dB)" % (r["eff"] * 100, db),
                                                              "success" if r["eff"] > .5 else "warn"),
            ("Bandwidth, SWR 2", "%.1f kHz" % (r["bw"] * .3536), "ice"), ("Loaded Q", "%.0f" % r["q"]), None,
            ("Inductance", fmt_part(("L", r["L"]))), ("Radiation resistance", "%.4f ohm" % r["Rr"]),
            ("Copper loss", "%.4f ohm" % r["Rl"]), ("Loop current", "%.1f A rms" % r["amps"]),
            ("Circumference", "%.3f wavelengths" % r["size"])), label_w=230)
        k = r["size"]
        msg = ("Under 1/8 wave: it works, but efficiency falls fast.", "warn") if k < .1 else \
              ("Good size for this band.", "success")
        g.t(msg[0], x, y2 + 6, 21, msg[1])
        g.t("Lethal RF voltage. Hands off, and stay well back while transmitting.", x, y2 + 34, 21, "danger", True)


class Smith(Page):
    name, title, sub, group = "SMITH", "Smith chart + L match", "R+jX to 50 ohm", GROUP
    icon = "3060 6093 9396 9669 6939 3906 0603 0330 0494 5077"
    help = ("Type the impedance your VNA shows (R and X). The dot is your antenna, the purple",
            "circle its SWR, and the coloured path is the L network that brings it to 50 ohm.",
            "Top half of the chart is inductive (X positive), bottom half capacitive.",
            "Two networks usually work: pick with 'Network'. With a series L and shunt C the",
            "network is also a low-pass, which helps against harmonics.")
    fields = (Field("sm_r", "Resistance R", unit="ohm", step=1.0, lo=0.1, hi=100000),
              Field("sm_x", "Reactance X", unit="ohm", step=1.0, lo=-100000, hi=100000), FREQ,
              Field("sm_net", "Network", kind="choice", choices=("A", "B")))

    def draw(self, g, app, x, y, w, h):
        r, xx, f = app.v["sm_r"], app.v["sm_x"], app.v["freq"]
        cx, cy, R = x + 200, y + 200, 190
        app.ctx.image("smith.png", x, y)
        P = lambda z: (lambda q: (cx + q.real * R, cy - q.imag * R))((z - 50) / (z + 50))
        zl = complex(r, xx)
        gam = abs((zl - 50) / (zl + 50))
        swr = hm.gamma_to_swr(gam)
        if gam > .01:
            g.poly([(cx + gam * R * math.cos(a * math.pi / 24), cy - gam * R * math.sin(a * math.pi / 24))
                    for a in range(49)], "purple", 2)
        nets = hm.l_match(r, xx)
        order, a, b = nets[int(app.v["sm_net"]) % 2]
        n, z = 28, zl
        path = [P(zl)]
        for i in range(1, n + 1):
            path.append(P(1 / (1 / zl + 1j * a * i / n) if order == "shunt" else zl + 1j * a * i / n))
        z = 1 / (1 / zl + 1j * a) if order == "shunt" else zl + 1j * a
        g.poly(path, "warn", 3)
        g.poly([P(z)] + [P(z + 1j * b * i / n if order == "shunt" else 1 / (1 / z + 1j * b * i / n))
                         for i in range(1, n + 1)], "success", 3)
        g.dot(cx, cy, 5, "success")
        g.dot(*P(zl), 7, "hi")
        g.tc("inductive", cx + 2, y + 26, 18, "dim")
        g.tc("capacitive", cx + 2, y + 354, 18, "dim")
        X = x + 424
        col = "success" if swr <= 1.5 else "warn" if swr <= 3 else "danger"
        g.t("SWR %s" % ("%.2f : 1" % swr if swr < 1000 else "infinite"), X, y, 32, col, True)
        g.t("Z = %s %s j%s ohm" % (fmt_num(r), "+" if xx >= 0 else "-", fmt_num(abs(xx))), X, y + 42, 22, "hi")
        rl = "%.1f dB" % (-20 * math.log10(gam)) if gam > 1e-6 else "perfect"
        yy = g.rows(X, y + 76, (("Return loss", rl), ("Reflection", "%.3f at %.0f deg" % (
            gam, math.degrees(cmath.phase((zl - 50) / (zl + 50))) if gam > 1e-6 else 0))), label_w=140)
        first = hm.reactance_part(order, a, f)
        second = hm.reactance_part("series" if order == "shunt" else "shunt", b, f)
        g.t("L network at %s MHz" % fmt_num(f), X, yy + 10, 21, "dim")
        if not first and not second:
            g.t("No network needed.", X, yy + 40, 24, "success", True)
        else:
            yy = g.rows(X, yy + 40, [(("Shunt %s" if (i == 0) == (order == "shunt") else "Series %s") % p[0], fmt_part(p), c)
                                     for i, (p, c) in enumerate(((first, "warn"), (second, "success"))) if p], label_w=140, px=24, step=34)
            self._schem(g, X, yy + 14, order, first, second)
        g.note(x, y + 414, "Orange: the part next to the antenna. Green: the part on the radio side.",
               "Ideal parts: real coils add loss, more so when the step is large.")

    @staticmethod
    def _schem(g, x, y, order, first, second):
        a, b = y + 20, y + 96
        g.t("TX", x, a - 12, 21, "txt", True)
        g.t("ANT", x + 330, a - 12, 21, "txt", True)
        g.line(x + 30, a, x + 324, a, "dim", 2)
        g.line(x + 30, b, x + 324, b, "dim", 2)
        ser, sh = (second, first) if order == "shunt" else (first, second)
        cs, ch = ("success", "warn") if order == "shunt" else ("warn", "success")
        if ser:
            part(g, x + 177, a, ser[0], False, cs)
        if sh:
            sx = x + 270 if order == "shunt" else x + 84
            part(g, sx, (a + b) // 2, sh[0], True, ch, (b - a) // 2)


def part(g, x, y, kind, vertical, col, reach=34):
    """L or C symbol centred on x, y."""
    if vertical:
        g.line(x, y - reach, x, y + reach, col, 2)
        g.box(x - 3, y - 14 if kind == "L" else y - 4, 6, 28 if kind == "L" else 8, "void")
        if kind == "C":
            g.line(x - 14, y - 5, x + 14, y - 5, col, 4)
            g.line(x - 14, y + 5, x + 14, y + 5, col, 4)
        else:
            for i in range(4):
                s = 7 if i % 2 else -7
                g.line(x - s, y - 14 + i * 7, x + s, y - 7 + i * 7, col, 3)
    elif kind == "C":
        g.box(x - 4, y - 3, 8, 6, "void")
        g.line(x - 5, y - 14, x - 5, y + 14, col, 4)
        g.line(x + 5, y - 14, x + 5, y + 14, col, 4)
    else:
        g.box(x - 21, y - 3, 42, 6, "void")
        for i in range(6):
            s = 7 if i % 2 else -7
            g.line(x - 21 + i * 7, y - s, x - 14 + i * 7, y + s, col, 3)


class Filter(Page):
    name, title, sub, group = "FILTER", "Low-pass filter designer", "kills harmonics", GROUP
    icon = "0252 5277 7797"
    keys_hint = "[C] cut-off for my band"
    help = ("A pi low-pass for 50 ohm: part values, schematic and response. Chebyshev is steeper,",
            "Butterworth is flatter. The green lines on the plot are your frequency and its harmonics.",
            "[C] sets the cut-off 10 % above the top of the ham band you are on.",
            "Use NP0 / C0G or silver mica capacitors with voltage margin, and wind the coils on",
            "powdered iron (see COIL). Measure it with a VNA before putting power through it.")
    fields = (FREQ, Field("fl_fc", "Cut-off", unit="MHz", step=0.5, lo=0.01, hi=100000),
              Field("fl_type", "Response", kind="choice", choices=("Chebyshev 0.1 dB", "Butterworth")),
              Field("fl_n", "Order", kind="choice", choices=("3 poles", "5 poles", "7 poles")))

    def keys(self, app, chars):
        if app.ctx.key_pressed("c"):
            app.commit()
            f = app.v["freq"]
            top = next((hi for _, lo, hi in hm.BANDS if lo <= f <= hi), f)
            app.put("fl_fc", round(top * 1.1, 3))
            app.say("cut-off %s MHz: 10 %% above the band" % fmt_num(app.v["fl_fc"]))
            return True
        return False

    def draw(self, g, app, x, y, w, h):
        v = app.v
        n, ch, f, fc = 3 + 2 * (int(v["fl_n"]) % 3), (0.1 if int(v["fl_type"]) == 0 else None), v["freq"], v["fl_fc"]
        parts = hm.lpf_parts(hm.lpf_g(n, ch), fc)
        g.t("%d-pole low-pass, %s MHz" % (n, fmt_num(fc)), x, y, 27, "hi", True)
        a, b, x0 = y + 84, y + 156, x + 40
        step = (w - 100) // (n + 1)
        g.line(x0, a, x + w - 40, a, "dim", 2)
        g.line(x0, b, x + w - 40, b, "dim", 2)
        g.t("TX", x, a - 12, 21, "txt", True)
        g.t("ANT", x + w - 36, a - 12, 21, "txt", True)
        for i, p in enumerate(parts):
            px = x0 + step * (i + 1)
            part(g, px, a if p[0] == "L" else (a + b) // 2, p[0], p[0] == "C", "teal" if p[0] == "L" else "ice", 36)
            g.tc("%s%d" % (p[0], i // 2 + 1), px, y + 42 if p[0] == "L" else b + 6, 19, "dim")
            g.tc(fmt_part(p), px, y + 104 if p[0] == "L" else b + 26, 21, "teal" if p[0] == "L" else "ice", True)
        # response
        px, py, pw, ph = x + 50, y + 222, w - 60, 176
        lo, span = math.log10(fc / 4), math.log10(32)
        X = lambda ff: px + (math.log10(ff) - lo) / span * pw
        Y = lambda db: py + min(db, 80) / 80 * ph
        g.box(px, py, pw, ph, "edge", 50)
        for db in (0, 20, 40, 60, 80):
            g.line(px, Y(db), px + pw, Y(db), "edge")
            g.tr("-%d" % db if db else "0", px - 6, Y(db) - 10, 18, "dim")
        for k in range(1, 6):
            if fc / 4 <= f * k <= fc * 8:
                g.line(X(f * k), py, X(f * k), py + ph, "success" if k == 1 else "warn", 1)
                g.t("f" if k == 1 else "%df" % k, X(f * k) + 4, py + ph - 22, 18, "success" if k == 1 else "warn")
        g.poly([(px + pw * i / 70.0, Y(hm.lpf_atten(n, ch, 10 ** (lo + span * i / 70.0) / fc))) for i in range(71)
                if hm.lpf_atten(n, ch, 10 ** (lo + span * i / 70.0) / fc) < 84], "hi", 3)
        at = [hm.lpf_atten(n, ch, f * k / fc) for k in (1, 2, 3)]
        yy = py + ph + 12
        g.t("At %s MHz: %.2f dB" % (fmt_num(f), at[0]), x, yy, 21, "success" if at[0] < .5 else "danger", True)
        g.t("2nd harmonic -%.0f dB" % at[1], x + 290, yy, 21, "success" if at[1] > 30 else "warn", True)
        g.t("3rd harmonic -%.0f dB" % at[2], x + 560, yy, 21, "success" if at[2] > 40 else "warn", True)
        if at[0] >= .5:
            g.t("Your own signal is above the cut-off: press [C] or raise it.", x, yy + 30, 21, "danger", True)
        else:
            g.note(x, yy + 30, "Calculated with ideal parts. Real ones flatten out around -50 to -60 dB.")


class Coil(Page):
    name, title, sub, group = "COIL", "Coils and toroids", "turns, L and C", GROUP
    icon = "0525 2433 3447 4753 5367 6774 7595"
    help = ("How many turns for an inductance - on a toroid or as an air-core solenoid - and what",
            "it resonates with. A wire through the hole of a toroid once is one turn.",
            "Core constants are typical maker values: powdered iron is within about 5 %, ferrite 20 %",
            "or more. Mix 43 and 61 are for transformers and chokes, not for tuned circuits.")
    fields = (Field("co_l", "Inductance", unit="uH", step=0.1, lo=0.001, hi=100000),
              Field("co_mode", "Wound on", kind="choice", choices=("Toroid", "Air core")),
              Field("co_core", "Core", kind="choice", choices=tuple(c[0] for c in CORES)),
              Field("co_wire", "Wire diameter", unit="mm", step=0.1, lo=0.05, hi=20),
              Field("co_c", "Capacitor", unit="pF", step=5.0, lo=0.1, hi=1e7), FREQ)
    extra_fields = (Field("co_dia", "Coil diameter", unit="mm", step=1.0, lo=1, hi=1000),
           Field("co_gap", "Gap between turns", unit="mm", step=0.1, lo=0, hi=100))

    def visible(self, app):
        f = self.fields
        return f if int(app.v["co_mode"]) == 0 else f[:2] + self.extra_fields + f[3:]

    def draw(self, g, app, x, y, w, h):
        v, m = app.v, app.v["metric"]
        uh, wd = v["co_l"], v["co_wire"]
        cx, cy = x + w - 170, y + 170
        if int(v["co_mode"]) == 0:
            name, al, od, idm, ht, fer, rng = CORES[int(v["co_core"]) % len(CORES)]
            n = max(1, int(math.sqrt(uh * 1000 / al) + .5))
            real = al * n * n / 1000
            fit = int(math.pi * (idm - wd) / wd) if idm > wd else 0
            wire = n * (od - idm + 2 * ht + 4 * wd) / 1000 + .1
            g.t("%d turns on %s" % (n, name), x, y, 32, "hi", True)
            R, ri = 140, 140 * idm / od
            g.ring(cx, cy, R, "edge" if fer else "danger" if "red" in name else "warn", R - ri)
            show = min(n, 48)
            arc = min(300.0, n * 360.0 * wd / (math.pi * max(idm - wd, .1)))
            for i in range(show):
                a = math.radians(90 + arc / 2 - (arc * i / (show - 1) if show > 1 else 0) + 180)
                c, s = math.cos(a), math.sin(a)
                g.line(cx + c * (ri - 5), cy - s * (ri - 5), cx + c * (R + 5), cy - s * (R + 5), "magenta" if n > fit else "ice" if fer else "hi", 3)
            rows = [("You get", "%s uH" % fmt_num(round(real, 3)), "ice"), ("Wire needed", fmt_len(wire, m)),
                    ("Fits in one layer", "%d turns max" % fit, "success" if n <= fit else "danger"),
                    ("AL", "%s nH / turn^2" % fmt_num(al)), ("Core", "%s, %s" % ("ferrite" if fer else "iron powder", rng + ("" if fer or "-" not in rng else " MHz")))]
            warn = "Ferrite: good for transformers and chokes, too lossy for a tuned circuit." if fer else ""
            if n > fit:
                warn = "Too many turns for that wire: thinner wire or a bigger core."
        else:
            dia, pitch = v["co_dia"], wd + v["co_gap"]
            nf = hm.air_coil_turns(uh, dia, pitch)
            real, wire = uh, nf * math.hypot(math.pi * dia, pitch) / 1000
            g.t("%.1f turns, %s mm" % (nf, fmt_num(dia)), x, y, 32, "hi", True)
            show = max(2, min(int(nf + .5), 22))
            wpx, top = min(280, show * 20), cy - 60
            for i in range(show):
                px = cx - wpx / 2 + wpx * i / show
                g.line(px, top + 120, px + wpx / show * .5, top, "ice", 3)
                g.line(px + wpx / show * .5, top, px + wpx / show, top + 120, "dim", 2)
            g.dim_h(cx - wpx / 2, cx + wpx / 2, top - 20, fmt_len(nf * pitch / 1000, m))
            ratio = nf * pitch / dia
            rows = [("Coil length", fmt_len(nf * pitch / 1000, m), "ice"), ("Wire needed", fmt_len(wire, m)),
                    ("Length / diameter", "%.2f" % ratio)]
            warn = "Shorter than 0.4 diameters: the formula loses accuracy." if ratio < .4 else ""
        yy = g.rows(x, y + 52, rows, label_w=200)
        if warn:
            g.t(warn, x, y + 330, 21, "warn", True)
        fr = 1 / (2 * math.pi * math.sqrt(real * 1e-6 * v["co_c"] * 1e-12)) / 1e6
        w2 = 2 * math.pi * v["freq"] * 1e6
        g.t("With this capacitor", x, max(yy + 10, y + 214), 20, "dim")
        g.t("resonates at %s MHz" % fmt_num(round(fr, 3)), x, max(yy + 34, y + 238), 27, "success", True)
        g.t("For %s MHz use %s" % (fmt_num(v["freq"]), fmt_part(("C", 1 / (w2 * w2 * real * 1e-6)))),
            x, max(yy + 68, y + 272), 21, "teal")
        xl = w2 * real * 1e-6
        g.rows(x, y + 372, (("Reactance", "%s ohm at %s MHz" % (fmt_num(round(xl, 1)), fmt_num(v["freq"]))),
                            ("Skin depth", "%.3f mm in copper" % hm.skin_depth_mm(v["freq"]))), label_w=200)
        g.note(x, y + 440, "Stray and self capacitance are not included: expect to spread or squeeze a turn.")


PAGES = (Antenna, Trim, MagLoop, Smith, Filter, Coil)
