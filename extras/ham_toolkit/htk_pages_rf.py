"""Ham Toolkit - BANDS, SWR, COAX, dBm, ERP and SAFETY pages."""
import math

import htk_math as hm
from htk_data import BANDPLAN, CABLES, MODE_COLOR
from htk_ui import FREQ, TXW, Field, Page, fmt_len, fmt_num, fmt_v, fmt_w

GROUP = "SPECTRUM & POWER"
GAIN = Field("gain", "Antenna gain", step=0.5, lo=-30, hi=60)
GAIN_UNIT = Field("gain_unit", "Gain unit", kind="choice", choices=("dBi", "dBd"))
FEED = Field("feed", "Feedline loss", unit="dB", step=0.1, lo=0.0, hi=100)
OTHER = Field("other", "Other losses", unit="dB", step=0.1, lo=0.0, hi=100)
CABLE = Field("cable", "Cable", kind="choice", choices=tuple(c[0] for c in CABLES))


def mode_color(mode):
    return MODE_COLOR.get(mode) or ("success" if "FM" in mode else "txt")


def coax_loss(app):
    c = CABLES[int(app.v["cable"]) % len(CABLES)]
    return hm.cable_loss_per_100m(c[2], app.v["freq"]) * app.v["len"] / 100.0


def copy_coax(app):
    """[C]: feedline loss from the COAX page into the shared field."""
    if not app.ctx.key_pressed("c"):
        return False
    app.commit()
    loss = coax_loss(app)
    app.put("feed", round(loss, 2))
    app.say("feedline loss %.2f dB, from the COAX page" % loss)
    return True


def eirp_dbm(app):
    v = app.v
    gain = v["gain"] + (hm.DBD_TO_DBI if int(v["gain_unit"]) == 1 else 0.0)
    return 10 * math.log10(v["txw"] * 1000) + gain - v["feed"] - v["other"], gain


class Bands(Page):
    name, title, sub, group = "BANDS", "Band plan and harmonics", "IARU Region 1", GROUP
    icon = "0898 1814 3832 5855 7871"
    help = ("What the band plan says about your frequency, and where your transmitter's harmonics",
            "land: red means a service you must not disturb. [B] jumps from band to band and",
            "[P] through a list of well-known frequencies (APRS, ISS, ADS-B, Meshtastic...).",
            "Band plan: IARU Region 1, simplified. National rules differ - check your own licence.")
    fields = (FREQ,)

    def draw(self, g, app, x, y, w, h):
        f = app.v["freq"]
        band, seg = hm.segment_of(f)
        if band:
            g.t("%s MHz  -  %s band" % (fmt_num(f), band), x, y, 28, "success", True)
            if seg:
                g.t("%s   (%s - %s MHz)" % (seg[2], fmt_num(seg[0]), fmt_num(seg[1])), x, y + 36, 22, mode_color(seg[2]), True)
            else:
                g.t("Between band plan segments", x, y + 36, 22, "warn")
        else:
            srv = hm.lands_in(f)
            g.t("%s MHz  -  %s" % (fmt_num(f), srv[0] if srv else "outside the ham bands"), x, y, 28, "warn", True)
            g.t("Not a ham band. [B] jumps to the next one.", x, y + 36, 21, "dim")
        hy, plan = y + 84, BANDPLAN.get(band)
        if plan:
            bx, bw, by, bh = x, w - 10, y + 82, 36
            lo, span, modes = plan[0][0], plan[-1][1] - plan[0][0], []
            for s0, s1, mode in plan:
                g.box(bx + int((s0 - lo) / span * bw), by, max(2, int((s1 - s0) / span * bw)), bh, mode_color(mode), 150)
                if mode not in modes:
                    modes.append(mode)
            px = bx + (f - lo) / span * bw
            g.box(px - 2, by - 9, 5, bh + 18, "hi")
            g.t(fmt_num(lo), bx, by + bh + 8, 19, "dim")
            g.tr(fmt_num(plan[-1][1]), bx + bw, by + bh + 8, 19, "dim")
            lx, ly = bx, by + bh + 36
            for mode in modes:
                lw = g.tw(mode, 19) + 36
                if lx + lw > bx + bw:
                    lx, ly = bx, ly + 26
                g.box(lx, ly + 4, 13, 13, mode_color(mode), 170)
                g.t(mode, lx + 20, ly, 19, "txt")
                lx += lw
            hy = ly + 40
        g.t("HARMONICS - where your spurious outputs land", x, hy, 19, "dim")
        hy += 28
        for n in range(2, 6):
            where = hm.lands_in(f * n)
            other = [p for p in where if not p.endswith("ham band")]
            col = "danger" if other else "warn" if where else "success"
            g.t("%dx" % n, x, hy, 21, "dim", True)
            g.t("%s MHz" % fmt_num(round(f * n, 4)), x + 46, hy, 21, "hi")
            g.t(", ".join(other + [p for p in where if p not in other]) or "clear of the listed services",
                x + 250, hy, 21, col, bool(where))
            hy += 30
        g.note(x, hy + 10, "The FILTER page designs the low-pass that removes them. Main services only.")


class Swr(Page):
    name, title, sub, group = "SWR", "SWR and mismatch", "and at the antenna", GROUP
    icon = "0828 2834 3441 4148 4855 5562 6268 6898"
    keys_hint = "[C] loss from COAX"
    help = ("Type the SWR, or type forward and reflected watts straight off your meter.",
            "Add the feedline loss ([C] copies it from COAX) to see the true SWR at the antenna:",
            "a lossy cable absorbs the reflection and flatters the meter in the shack.")
    fields = (Field("swr", "SWR at the radio", unit=": 1", step=0.1, lo=1.0, hi=99.0),
              Field("fwd", "Forward power", unit="W", step=5.0, lo=0.0, hi=100000),
              Field("ref", "Reflected power", unit="W", step=0.5, lo=0.0, hi=100000), FEED)

    def keys(self, app, chars):
        return copy_coax(app)

    def draw(self, g, app, x, y, w, h):
        v = app.v
        s, fwd = max(1.0, v["swr"]), v["fwd"]
        q = hm.swr_to_gamma(s)
        refl = q * q
        col = lambda k: "success" if k <= 1.5 else "warn" if k <= 2.0 else "danger"
        g.t("SWR %.2f : 1" % s, x, y, 36, col(s), True)
        gx, gy, gw = x + 14, y + 58, w - 60
        X = lambda k: gx + (min(k, 4.0) - 1) / 3 * gw
        for lo, hi, c in ((1.0, 1.5, "success"), (1.5, 2.0, "warn"), (2.0, 4.0, "danger")):
            g.box(X(lo), gy, X(hi) - X(lo), 16, c, 110)
        g.box(X(s) - 3, gy - 7, 6, 30, "hi")
        for t in (1.0, 1.5, 2.0, 3.0, 4.0):
            g.tc("%.1f" % t if t < 4 else "4+", X(t), gy + 22, 19, "dim")
        rows = (("Return loss", "%.2f dB" % (-20 * math.log10(q)) if q > 0 else "infinite: perfect match", "hi"),
                ("Reflection coefficient", "%.3f" % q),
                ("Power reflected", "%.2f %%   %s" % (refl * 100, fmt_w(fwd * refl))),
                ("Delivered to the line", fmt_w(fwd * (1 - refl)), "ice"),
                ("Mismatch loss", "%.3f dB" % (-10 * math.log10(1 - refl))),
                ("If the load is resistive", "%.0f or %.1f ohm" % (50 * s, 50 / s)))
        yy = g.rows(x, y + 116, rows, label_w=270)
        g.line(x, yy + 8, x + w - 20, yy + 8, "edge")
        ql = q * 10 ** (v["feed"] / 10.0)
        if ql >= 0.995:
            g.t("With %.1f dB of loss that SWR cannot happen: even an open cable shows less." % v["feed"], x, yy + 22, 21, "warn")
            g.t("Check the loss figure - or the antenna is disconnected.", x, yy + 50, 21, "warn")
            return
        sl = hm.gamma_to_swr(ql)
        g.t("At the antenna: SWR %.2f : 1" % sl, x, yy + 20, 27, col(sl), True)
        # total line loss including the extra loss caused by the mismatch
        a = 10 ** (v["feed"] / 10.0)
        tot = 10 * math.log10((a * a - ql * ql) / (a * (1 - ql * ql)))
        g.t("Line loss %.2f dB, of which %.2f dB are caused by the SWR." % (tot, tot - v["feed"]), x, yy + 56, 21, "txt")
        g.t("Radiated: %s of %s." % (fmt_w(fwd * (1 - refl) * 10 ** (-tot / 10)), fmt_w(fwd)), x, yy + 84, 21, "ice")


class Coax(Page):
    name, title, sub, group = "COAX", "Coaxial cable", "loss and stubs", GROUP
    icon = "0474 0575 7294 7794 2232 2737"
    help = ("Matched-line loss of eight common cables side by side, for your frequency and length.",
            "The bars show how much of your power reaches the far end.",
            "Stub: physical length of a quarter or half wave inside the chosen cable.",
            "Typical catalogue figures - check your cable's datasheet.")
    fields = (CABLE, FREQ, Field("len", "Length", unit="m", step=1.0, lo=0.0, hi=100000))

    def draw(self, g, app, x, y, w, h):
        f, length, m = app.v["freq"], app.v["len"], app.v["metric"]
        ci = int(app.v["cable"]) % len(CABLES)
        name, vf, pts = CABLES[ci]
        tot = coax_loss(app)
        g.t("%s: %.2f dB, %.0f %% gets through" % (name, tot, 100 * 10 ** (-tot / 10)), x, y, 28, "hi", True)
        ty = y + 48
        cols = (x + 6, x + 140, x + 250, x + 360, x + w - 60)
        for c, t in zip(cols, ("CABLE", "dB/100m", "LOSS", "OUT OF 100 W", "VF")):
            g.t(t, c, ty, 18, "dim")
        ty += 26
        for i, (cn, cvf, cp) in enumerate(CABLES):
            per = hm.cable_loss_per_100m(cp, f)
            loss, on = per * length / 100.0, i == ci
            out = 10 ** (-loss / 10.0)
            if on:
                g.box(x, ty - 3, w, 30, "edge", 200)
            c = "hi" if on else "txt"
            g.t(cn, cols[0], ty, 21, c, on)
            g.t("%.1f" % per, cols[1], ty, 21, c)
            g.t("%.2f dB" % loss, cols[2], ty, 21, c)
            g.box(cols[3], ty + 4, max(1, 270 * out), 14, "success" if out > .8 else "warn" if out > .5 else "danger", 190)
            g.t("%.1f W" % (100 * out), cols[3] + 280, ty, 21, c)
            g.t("%.2f" % cvf, cols[4], ty, 21, c)
            ty += 31
        lam = hm.C_MPS / f
        ty += 8
        g.t("Inside %s:  1/4 wave = %s   1/2 wave = %s" % (name, fmt_len(lam / 4 * vf, m), fmt_len(lam / 2 * vf, m)), x, ty, 21, "teal", True)
        g.t("Delay %.1f ns   -   %.2f wavelengths long" % (length / (hm.C_MPS * vf) * 1000, length / (lam * vf)), x, ty + 29, 21, "ice")
        lo, hi = pts[0][0], pts[-1][0]
        if lo <= f <= hi:
            g.note(x, ty + 64, "Typical catalogue figures, matched line. Check your cable's datasheet.")
        else:
            g.note(x, ty + 64, "The data for %s covers %s-%s MHz: this is extrapolated, treat as rough." % (name, fmt_num(lo), fmt_num(hi)), color="warn")


class Dbm(Page):
    name, title, sub, group = "dBm", "Level converter", "volts, S-meter", GROUP
    icon = "0929 2925 2545 4541 4161 6146 4696"
    help = ("One level in any unit, converted to all the others on 50 ohm, plus the S-meter reading.",
            "For a negative level type the digits and press - to flip the sign:  7 3 - ENTER = -73.",
            "S9 is -73 dBm on HF and -93 dBm on VHF / UHF, 6 dB per S-unit (IARU Region 1).")
    fields = (Field("lvl", "Level", step=1.0, lo=-1e9, hi=1e9),
              Field("lvl_unit", "Unit", kind="choice", choices=hm.LEVEL_UNITS))

    def draw(self, g, app, x, y, w, h):
        dbm = hm.level_to_dbm(app.v["lvl"], int(app.v["lvl_unit"]) % 6)
        if dbm is None:
            g.t("W, mW and uV must be greater than zero", x, y, 24, "warn")
            return
        if not -400 < dbm < 400:
            g.t("That is outside any radio's world (+-400 dBm)", x, y, 24, "warn")
            return
        watts = 10 ** ((dbm - 30) / 10.0)
        vrms = math.sqrt(watts * 50)
        g.t("%.2f dBm" % dbm, x, y, 38, "hi", True)
        for k, (lab, s9) in enumerate((("HF", -73.0), ("VHF / UHF", -93.0))):
            yy = y + 60 + k * 78
            g.t(lab, x, yy + 10, 21, "dim")
            g.t(hm.s_meter(dbm, s9), x + 680, yy + 8, 25, "teal", True)
            u = 9 + (dbm - s9) / 6 if dbm <= s9 else 9 + (dbm - s9) / 10
            for i in range(30):
                on = u * 2 >= i + 1
                c = "danger" if i >= 18 else "success"
                g.box(x + 116 + i * 18, yy + (4 if on else 10), 14, 30 if on else 20, c if on else "edge", 230 if on else 120)
            for i, t in ((1, "1"), (5, "3"), (9, "5"), (13, "7"), (17, "9"), (21, "+20"), (25, "+40"), (29, "+60")):
                g.tc(t, x + 123 + i * 18, yy + 38, 18, "dim")
        yy = g.rows(x, y + 236, (("Power", fmt_w(watts), "ice"), ("dBW", "%.2f" % (dbm - 30)),
                                 ("Volts rms, 50 ohm", fmt_v(vrms)), ("Volts peak-peak", fmt_v(vrms * 2 * math.sqrt(2))),
                                 ("dBuV, 50 ohm", "%.2f" % (dbm + 106.9897)),
                                 ("Above thermal noise", "%.0f dB in 2.4 kHz SSB" % (dbm + 174 - 33.8))), label_w=240)
        g.note(x, yy + 10, "S-units are 6 dB each on paper. Real S-meters rarely agree.")


class Erp(Page):
    name, title, sub, group = "ERP", "Radiated power", "radiated power", GROUP
    icon = "1941 4179 2666 4120 4160"
    keys_hint = "[C] loss from COAX"
    help = ("Transmitter power, minus losses, plus antenna gain: EIRP (over isotropic) and ERP",
            "(over a dipole, 2.15 dB less). [C] copies the feedline loss from the COAX page.",
            "Many licences and exposure rules are written in ERP or EIRP: mind which one.")
    fields = (TXW, FEED, OTHER, GAIN, GAIN_UNIT)

    def keys(self, app, chars):
        return copy_coax(app)

    def draw(self, g, app, x, y, w, h):
        v = app.v
        e, gain = eirp_dbm(app)
        W = lambda d: fmt_w(10 ** ((d - 30) / 10))
        p = 10 * math.log10(v["txw"] * 1000)
        g.t("EIRP %s" % W(e), x, y, 36, "hi", True)
        g.t("ERP %s" % W(e - hm.DBD_TO_DBI), x + 400, y + 3, 32, "ice", True)
        steps = (("transmitter", p, "txt"), ("after the feedline", p - v["feed"], "txt"),
                 ("into the antenna", p - v["feed"] - v["other"], "txt"), ("EIRP", e, "hi"))
        lo, hi = min(s[1] for s in steps) - 6, max(s[1] for s in steps) + 1
        for i, (lab, d, c) in enumerate(steps):
            yy = y + 66 + i * 50
            g.t(lab, x, yy + 6, 20, "dim")
            g.box(x + 190, yy, max(3, (d - lo) / (hi - lo) * (w - 480)), 34, "teal" if i < 3 else "magenta", 150)
            g.t("%.1f dBm  %s" % (d, W(d)), x + w - 270, yy + 5, 22, c, i == 3)
        yy = g.rows(x, y + 282, (("Antenna gain", "%.2f dBi  =  %.2f dBd" % (gain, gain - hm.DBD_TO_DBI)),
                                 ("Net system gain", "%+.2f dB over isotropic" % (e - p), "ice"),
                                 ("Same signal from a dipole", "%s into it, no losses" % W(e - hm.DBD_TO_DBI))), label_w=270)
        g.t("COAX page: %s, %s at %s MHz = %.2f dB.  [C] to use it" % (
            CABLES[int(v["cable"]) % len(CABLES)][0], fmt_len(v["len"], v["metric"]), fmt_num(v["freq"]), coax_loss(app)),
            x, yy + 14, 20, "teal")
        g.note(x, yy + 48, "The SAFETY page turns this EIRP into a distance to keep.")


class Safety(Page):
    name, title, sub, group = "SAFETY", "RF exposure distance", "how far is safe", GROUP
    icon = "4119 4189 1989 4346 4748"
    keys_hint = "[C] loss from COAX"
    help = ("Distance at which the field of your station falls to the public reference level of the EU",
            "Recommendation 1999/519/EC, averaged over 6 minutes, in the direction of maximum gain.",
            "The cautious figure adds a ground reflection (field x1.6). TX time is how much of the",
            "6 minutes you are transmitting. Close to an antenna (near field) the formula is not",
            "valid, on HF above all: treat it as a first estimate, not as a certificate.")
    MODES = (("SSB 20 %", .2), ("CW 40 %", .4), ("FM / digital 100 %", 1.0))
    fields = (FREQ, TXW, GAIN, FEED, Field("sf_mode", "Mode duty", kind="choice", choices=tuple(m[0] for m in MODES)),
              Field("sf_tx", "TX time in 6 minutes", unit="%", step=5.0, lo=1, hi=100))

    def keys(self, app, chars):
        return copy_coax(app)

    def draw(self, g, app, x, y, w, h):
        v, f = app.v, app.v["freq"]
        e, _ = eirp_dbm(app)
        duty = self.MODES[int(v["sf_mode"]) % 3][1] * v["sf_tx"] / 100.0
        eirp = 10 ** ((e - 30) / 10) * duty
        pub, occ = hm.exposure_limit(f), hm.exposure_limit(f, True)
        if pub is None:
            g.t("The reference levels here cover 0.15 MHz to 300 GHz", x, y, 24, "warn")
            return
        d = lambda lim, k=1.0: math.sqrt(30 * eirp) * k / lim
        near = hm.C_MPS / f / (2 * math.pi)
        fd = lambda m: fmt_len(m, v["metric"])
        far = d(pub, 1.6)
        g.t("Keep people %s away" % fd(far), x, y, 34, "warn", True)
        base, ax = y + 236, x + 70
        scale = (w - 190) / max(far, near, d(pub)) / 1.05
        g.box(ax, base - 130, max(2, d(occ) * scale), 130, "danger", 120)
        g.box(ax, base - 130, d(pub) * scale, 130, "warn", 60)
        g.box(ax, base - 130, far * scale, 130, "warn", 45)
        g.line(ax, base, ax, base - 170, "hi", 5)
        for i in range(3):
            r = (app.t * 40 + i * 30) % 90
            g.line(ax + r + 6, base - 150 - r * .22, ax + r + 6, base - 150 + r * .22, "purple", 2)
        g.line(x, base, x + w, base, "success", 2)
        px = ax + far * scale + 26
        g.dot(px, base - 74, 11, "hi")
        g.line(px, base - 64, px, base - 28, "hi", 4)
        g.line(px, base - 28, px - 12, base, "hi", 4)
        g.line(px, base - 28, px + 12, base, "hi", 4)
        g.line(px - 14, base - 50, px + 14, base - 50, "hi", 3)
        if near * scale < w - 80:
            g.line(ax + near * scale, base - 130, ax + near * scale, base + 6, "ice", 1)
            g.t("near field", ax + near * scale + 5, base - 152, 18, "ice")
        yy = g.rows(x, base + 16, (
            ("Public, with reflection", fd(far), "warn"), ("Public, free space", fd(d(pub))),
            ("Trained operator", fd(d(occ)), "danger"),
            ("Averaged EIRP", "%s  (duty %.0f %%)" % (fmt_w(eirp), duty * 100)),
            ("Reference level", "%.1f V/m public, %.1f V/m operator" % (pub, occ))), label_w=250)
        if far < near:
            g.t("You are inside the near field (%s): this formula is not reliable there." % fd(near), x, yy + 8, 21, "danger", True)
            g.t("Keep at least that distance, or measure / model it.", x, yy + 34, 21, "danger")
        else:
            g.note(x, yy + 10, "Far-field estimate in the main lobe. Not a substitute for your country's own procedure.")


PAGES = (Bands, Swr, Coax, Dbm, Erp, Safety)
