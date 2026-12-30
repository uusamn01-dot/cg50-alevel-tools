# Uncertainty solver for the fx-CG50 (Casio MicroPython 1.9.4)
# A level Physics practical skills - every line of working shown.
# Lists: type values with commas, e.g. 2.31,2.35,2.29
# Uncertainties can be absolute (0.05) or percentage (2%)


try:
    from ALEVEL import kit
    from ALEVEL.kit import (say, show, fmt, num, nums, evals, choose)
    from ALEVEL.kit import echo, readln
except ImportError:
    import kit
    from kit import say, show, fmt, num, nums, evals, choose
    from kit import echo, readln

UNC_SF = [1]  # sig figs for the final uncertainty (1 or 2)


def unc_in(prompt, value):
    # absolute uncertainty; accepts "2%" meaning 2% of value
    while True:
        s = readln(prompt).strip()
        try:
            if s.endswith("%"):
                return abs(evals(s[:-1]) / 100 * value)
            return abs(evals(s))
        except Exception:
            echo("e.g. 0.05 or 2%")


def dp_str(x, d):
    # x to d decimal places (d may be negative = round to tens etc.)
    if d > 0:
        return ("%." + str(d) + "f") % x
    return str(int(round(x, d)))


def final(val, dv, unit=""):
    # round uncertainty to UNC_SF s.f. and value to match
    say("Final answer:")
    if dv <= 0:
        say(" " + fmt(val) + " " + unit + " (no uncertainty)")
        return
    big = abs(val) if val != 0 else dv
    e = 0
    if big >= 1e5 or big < 1e-3:
        e = kit.mag(big)
        say(" (in units of 10^" + str(e) + ")")
    sv = val / (10 ** e)
    sd = dv / (10 ** e)
    d = UNC_SF[0] - 1 - kit.mag(sd)
    r = round(sd, d)
    if r > 0 and kit.mag(r) > kit.mag(sd):
        d -= 1
        r = round(sd, d)
    say(" uncertainty " + fmt(sd) + " -> " + dp_str(r, d) + " (" + str(UNC_SF[0]) + "sf)")
    say(" value, same d.p.:")
    if e:
        say(" (" + dp_str(sv, d) + " +/- " + dp_str(r, d) + ")E" + str(e) + " " + unit)
    else:
        say(" " + dp_str(sv, d) + " +/- " + dp_str(r, d) + " " + unit)
    if val != 0:
        say(" (+/- " + fmt(100 * dv / abs(val), 3) + "%)")


def pct(dx, x):
    return 100 * dx / abs(x)


# ---------------- modes ----------------

def reading():
    echo("SINGLE READING")
    k = choose("Instrument:", ["Analogue scale", "Digital display",
                               "Ruler (2 ends read)", "Stated by maker"])
    x = num("Reading = ")
    if k == 1:
        r = num("Smallest division = ")
        dx = r / 2
        say("Analogue: +/- half the smallest division")
        say(" = " + fmt(r) + "/2 = " + fmt(dx))
    elif k == 2:
        r = num("Last digit step\n(e.g. 0.01) = ")
        dx = r
        say("Digital: +/- 1 in the last")
        say("digit = +/- " + fmt(dx))
    elif k == 3:
        r = num("Smallest division = ")
        dx = r
        say("Two readings (zero end and far end), each +/- half a division, so total:")
        say(" " + fmt(r / 2) + " + " + fmt(r / 2) + " = " + fmt(dx))
    else:
        dx = unc_in("Uncertainty (abs or %) = ", x)
        say("Given: +/- " + fmt(dx))
    say("% uncertainty = dx/x * 100")
    say(" = " + fmt(dx) + "/" + fmt(x) + " * 100")
    say(" = " + fmt(pct(dx, x)) + "%")
    final(x, dx)
    show()


def repeats():
    echo("REPEATED READINGS")
    v = nums("Values (commas):\n")
    n = len(v)
    say("n = " + str(n))
    say("Sum = " + " + ".join([fmt(x) for x in v]))
    s = sum(v)
    say("    = " + fmt(s))
    m = s / n
    say("Mean = " + fmt(s) + "/" + str(n) + " = " + fmt(m))
    hi = max(v)
    lo = min(v)
    say("Range = max - min")
    say(" = " + fmt(hi) + " - " + fmt(lo) + " = " + fmt(hi - lo))
    dx = (hi - lo) / 2
    say("Uncertainty = range/2")
    say(" = " + fmt(dx))
    if m != 0:
        say("% unc = " + fmt(dx) + "/" + fmt(m) + " * 100")
        say(" = " + fmt(pct(dx, m)) + "%")
    # flag possible anomalies (more than 2 half-ranges from the rest)
    if n >= 4:
        for i in range(n):
            x = v[i]
            rest = v[:i] + v[i + 1:]
            rm = sum(rest) / len(rest)
            rr = (max(rest) - min(rest)) / 2
            if rr > 0 and abs(x - rm) > 3 * rr:
                say("Check " + fmt(x) + ": far from the")
                say(" others - anomaly? If so, remove it and re-run.")
    final(m, dx)
    show()


def combine():
    echo("PRODUCTS/QUOTIENTS/POWERS")
    echo("y = k * A^p * B^q * ...")
    echo("(divide = power -1, sqrt = power 0.5)")
    k = num("Constant k (exact) [1] = ", True)
    if k is None:
        k = 1.0
    n = kit.whole("How many quantities? ", 1, 8)
    q = []
    for i in range(n):
        name = readln("Name of quantity " + str(i + 1) + ": ").strip() or ("Q" + str(i + 1))
        x = num(name + " value = ")
        dx = unc_in(name + " uncertainty\n(abs or %) = ", x)
        pw = num(name + " power [1] = ", True)
        if pw is None:
            pw = 1.0
        q.append((name, x, dx, pw))
    say("Rule: % uncertainties add; power p multiplies % by |p|")
    say("(exact constants: 0%)")
    total = 0
    y = k
    parts = []
    for (name, x, dx, pw) in q:
        pc = pct(dx, x)
        say("%" + name + " = " + fmt(dx) + "/" + fmt(x) + " * 100 = " + fmt(pc) + "%")
        if pw != 1:
            say(" * |" + fmt(pw) + "| = " + fmt(abs(pw) * pc) + "%")
        total += abs(pw) * pc
        parts.append(fmt(abs(pw) * pc))
        y = y * (x ** pw)
    say("%y = " + " + ".join(parts))
    say("   = " + fmt(total) + "%")
    expr = fmt(k) if k != 1 else ""
    for (name, x, dx, pw) in q:
        xs = fmt(x)
        if pw != 1 and ("E" in xs or x < 0):
            xs = "(" + xs + ")"
        expr += (" * " if expr else "") + xs + ("" if pw == 1 else "^" + kit.p(pw))
    say("y = " + expr)
    say("  = " + fmt(y))
    dy = abs(y) * total / 100
    say("dy = " + fmt(total) + "% of " + fmt(abs(y)))
    say("   = " + fmt(dy))
    final(y, dy)
    show()


def sums():
    echo("SUMS/DIFFERENCES")
    echo("y = A + B - C ...")
    echo("Absolute uncertainties add")
    n = kit.whole("How many terms? ", 1, 8)
    y = 0
    tot = 0
    expr = ""
    us = []
    for i in range(n):
        x = num("Term " + str(i + 1) + " (negative to subtract) = ")
        dx = unc_in(" its uncertainty (abs/%) = ", x)
        y += x
        tot += dx
        if expr == "":
            expr = fmt(x)
        elif x < 0:
            expr += " - " + fmt(-x)
        else:
            expr += " + " + fmt(x)
        us.append(fmt(dx))
    say("y = " + expr + " = " + fmt(y))
    say("dy = " + " + ".join(us))
    say("   = " + fmt(tot))
    if y != 0:
        say("% unc = " + fmt(tot) + "/" + fmt(abs(y)) + " * 100")
        say(" = " + fmt(pct(tot, y)) + "%")
        if pct(tot, y) > 10 and n > 1:
            say("(Large: subtracting similar values magnifies % unc.)")
    final(y, tot)
    show()


def maxmin():
    echo("MAX/MIN METHOD (any f)")
    echo("Use for ln, log, sin etc.")
    f = readln("y = f(x), e.g. ln(x):\n").strip()
    x = num("x = ")
    dx = unc_in("dx (abs or %) = ", x)
    try:
        y = evals(f, {"x": x})
        y1 = evals(f, {"x": x + dx})
        y2 = evals(f, {"x": x - dx})
    except Exception:
        echo("Can't evaluate that - check x is in range (e.g. ln x>0)")
        return
    say("y = " + f + " at x=" + fmt(x))
    say("  = " + fmt(y))
    say("x + dx = " + fmt(x + dx) + " -> y = " + fmt(y1))
    say("x - dx = " + fmt(x - dx) + " -> y = " + fmt(y2))
    hi = max(y1, y2)
    lo = min(y1, y2)
    dy = (hi - lo) / 2
    say("dy = (max - min)/2")
    say("   = (" + fmt(hi) + " - " + fmt(lo) + ")/2")
    say("   = " + fmt(dy))
    final(y, dy)
    show()


def gradient():
    echo("GRADIENT UNCERTAINTY")
    k = choose("Method:", ["Data + error bars",
                           "Best & worst m"])
    if k == 2:
        mb = num("Best gradient = ")
        mw = num("Worst gradient = ")
        say("% unc = |best - worst|/best * 100")
        say("  = |" + fmt(mb) + " - " + fmt(mw) + "|/" + fmt(abs(mb)) + " * 100")
        pc = 100 * abs(mb - mw) / abs(mb)
        say("  = " + fmt(pc) + "%")
        say("dm = " + fmt(abs(mb - mw)))
        cb = num("Best intercept (blank skip) ", True)
        if cb is not None:
            cw = num("Worst intercept = ")
            say("dc = |" + fmt(cb) + " - " + fmt(cw) + "| = " + fmt(abs(cb - cw)))
        final(mb, abs(mb - mw))
        show()
        return
    xs = nums("x values (commas):\n")
    ys = nums("y values (commas):\n")
    if len(xs) != len(ys) or len(xs) < 2:
        echo("Need matching x and y lists")
        return
    s = readln("y error bar: one value for\nall, or a list: ").strip()
    try:
        if "," in s:
            dys = [abs(evals(t)) for t in s.split(",")]
        elif s.endswith("%"):
            pv = evals(s[:-1]) / 100
            dys = [abs(y) * pv for y in ys]
        else:
            dys = [abs(evals(s))] * len(ys)
    except Exception:
        dys = [0.0] * len(ys)
    if len(dys) != len(ys):
        echo("Error bar list length wrong")
        return
    pts = sorted(zip(xs, ys, dys), key=lambda p: p[0])
    n = len(pts)
    Sx = sum([p[0] for p in pts])
    Sy = sum([p[1] for p in pts])
    Sxy = sum([p[0] * p[1] for p in pts])
    Sxx = sum([p[0] * p[0] for p in pts])
    say("Best fit (least squares):")
    say(" n=" + str(n) + " Sx=" + fmt(Sx) + " Sy=" + fmt(Sy))
    say(" Sxy=" + fmt(Sxy) + " Sxx=" + fmt(Sxx))
    den = n * Sxx - Sx * Sx
    if den == 0:
        echo("All x equal - no gradient")
        return
    m = (n * Sxy - Sx * Sy) / den
    c = (Sy - m * Sx) / n
    say(" m = (nSxy - SxSy)/(nSxx - Sx^2)")
    say("   = " + fmt(m))
    say(" c = (Sy - m Sx)/n = " + fmt(c))
    x1, y1, d1 = pts[0]
    x2, y2, d2 = pts[-1]
    say("Worst lines: through the ends of the first and last error bars:")
    ma = ((y2 + d2) - (y1 - d1)) / (x2 - x1)
    mb = ((y2 - d2) - (y1 + d1)) / (x2 - x1)
    say(" A: (" + fmt(x1) + "," + fmt(y1 - d1) + ") to (" + fmt(x2) + "," + fmt(y2 + d2) + ")")
    say("    m = " + fmt(ma))
    say(" B: (" + fmt(x1) + "," + fmt(y1 + d1) + ") to (" + fmt(x2) + "," + fmt(y2 - d2) + ")")
    say("    m = " + fmt(mb))
    if abs(ma - m) >= abs(mb - m):
        mw = ma
        cw = (y1 - d1) - ma * x1
    else:
        mw = mb
        cw = (y1 + d1) - mb * x1
    dm = abs(m - mw)
    say("Worst = furthest from best:")
    say(" m_worst = " + fmt(mw))
    say("dm = |best - worst| = " + fmt(dm))
    if m != 0:
        say("% unc = " + fmt(dm) + "/" + fmt(abs(m)) + " * 100")
        say(" = " + fmt(pct(dm, m)) + "%")
    say("(Alt: (max-min)/2 = " + fmt(abs(ma - mb) / 2) + ")")
    say("Intercept: best " + fmt(c))
    say(" worst " + fmt(cw) + "  dc = " + fmt(abs(c - cw)))
    say("Gradient:")
    final(m, dm)
    show()


def compare():
    echo("COMPARE WITH ACCEPTED")
    x = num("Your value = ")
    a = num("Accepted value = ")
    dx = num("Your uncertainty (blank\nif none) = ", True)
    d = abs(x - a)
    say("% difference = |exp - acc|/acc * 100")
    say(" = " + fmt(d) + "/" + fmt(abs(a)) + " * 100")
    say(" = " + fmt(100 * d / abs(a)) + "%")
    if dx is not None:
        say("Range of your value:")
        say(" " + fmt(x - dx) + " to " + fmt(x + dx))
        if d <= dx:
            say("Accepted value IS inside your uncertainty: results agree.")
        else:
            say("Accepted value is OUTSIDE your uncertainty: suggests a systematic error.")
    show()


def set_unc():
    UNC_SF[0] = 2 if UNC_SF[0] == 1 else 1


def main():
    kit.ANG = "deg"
    kit.menu("== UNCERTAINTY ==", [("Single reading", reading),
                                   ("Repeated readings", repeats),
                                   ("Products, powers", combine),
                                   ("Add/subtract", sums),
                                   ("Max/min method", maxmin),
                                   ("Graph gradient", gradient),
                                   ("Compare accepted", compare)],
             lambda: [("Final unc: " + str(UNC_SF[0]) + " s.f. (swap)", set_unc)])


kit.start(main)   # menu.py and test.py start tools themselves
