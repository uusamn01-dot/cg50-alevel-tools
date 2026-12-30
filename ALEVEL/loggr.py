# loggr.py - log graphs: straight-line form, k and n with uncertainties
import math
try:
    from ALEVEL import kit
    from ALEVEL.kit import (say, show, fmt, sig, choose, nums, settings)
    from ALEVEL.kit import echo, readln
except ImportError:
    import kit
    from kit import say, show, fmt, sig, choose, nums, settings
    from kit import echo, readln


def fit(xs, ys):
    n = len(xs)
    Sx = sum(xs)
    Sy = sum(ys)
    Sxy = sum([a * b for a, b in zip(xs, ys)])
    Sxx = sum([a * a for a in xs])
    m = (n * Sxy - Sx * Sy) / (n * Sxx - Sx * Sx)
    c = (Sy - m * Sx) / n
    return m, c, Sx, Sy, Sxy, Sxx


def run():
    k = choose("Model:", ["y = k x^n  (power law)",
                          "y = A e^(kx)  (exponential)"])
    b = choose("Logs:", ["ln (base e)", "lg (base 10)"])
    L = math.log if b == 1 else kit.log10
    ln = "ln" if b == 1 else "lg"
    xs = nums("x values (commas):\n")
    ys = nums("y values (commas):\n")
    if len(xs) != len(ys) or len(xs) < 2:
        echo("Need matching lists")
        return
    dys = None
    s = readln("y uncertainty (blank none,\none value, % or list): ").strip()
    try:
        if s == "":
            dys = None
        elif s.endswith("%"):
            dys = [abs(y) * kit.evals(s[:-1]) / 100 for y in ys]
        elif "," in s:
            dys = [abs(kit.evals(t)) for t in s.split(",")]
        else:
            dys = [abs(float(s))] * len(ys)
    except Exception:
        dys = None
    if k == 1:
        say("y = k x^n")
        say("Take " + ln + ": " + ln + " y = n " + ln + " x + " + ln + " k")
        say(" plot " + ln + " y (up) against " + ln + " x")
        say(" gradient = n, intercept = " + ln + " k")
        X = [L(x) for x in xs]
    else:
        say("y = A e^(kx)")
        if b == 1:
            say("Take ln: ln y = kx + ln A")
        else:
            say("Take lg: lg y = (k lg e)x + lg A")
        say(" plot " + ln + " y against x")
        X = list(xs)
    Y = [L(y) for y in ys]
    say("Table:")
    for i in range(len(xs)):
        row = " " + fmt(xs[i]) + " | " + fmt(ys[i]) + " -> " + fmt(X[i]) + ", " + fmt(Y[i])
        say(row)
    m, c, Sx, Sy, Sxy, Sxx = fit(X, Y)
    n = len(X)
    say("Best fit (least squares):")
    say(" n=" + str(n) + " Sx=" + fmt(Sx) + " Sy=" + fmt(Sy))
    say(" Sxy=" + fmt(Sxy) + " Sxx=" + fmt(Sxx))
    say(" gradient = (nSxy-SxSy)/(nSxx-Sx^2)")
    say("   = " + fmt(m))
    say(" intercept = (Sy - m Sx)/n = " + fmt(c))
    dm = None
    dc = None
    if dys:
        # error bars become dy/y in ln space
        conv = 1.0 if b == 1 else 1 / math.log(10)
        dY = [conv * dy / abs(y) for dy, y in zip(dys, ys)]
        say("Error bars: d(" + ln + " y) = " + ("" if b == 1 else "0.434 * ") + "dy/y")
        pts = sorted(zip(X, Y, dY))
        x1, y1, e1 = pts[0]
        x2, y2, e2 = pts[-1]
        ma = ((y2 + e2) - (y1 - e1)) / (x2 - x1)
        mb = ((y2 - e2) - (y1 + e1)) / (x2 - x1)
        say(" steepest m = " + fmt(ma))
        say(" shallowest m = " + fmt(mb))
        mw = ma if abs(ma - m) >= abs(mb - m) else mb
        cw = (y1 - e1) - ma * x1 if mw == ma else (y1 + e1) - mb * x1
        dm = abs(m - mw)
        dc = abs(c - cw)
        say(" worst m = " + fmt(mw) + ", dm = " + fmt(dm))
        say(" worst c = " + fmt(cw) + ", dc = " + fmt(dc))
    say("RESULTS:")
    base = math.e if b == 1 else 10.0
    if k == 1:
        say(" n = gradient = " + fmt(m))
        if dm is not None:
            say("   +/- " + fmt(dm) + " (" + fmt(100 * dm / abs(m), 3) + "%)")
        kk = base ** c
        say(" k = " + ("e" if b == 1 else "10") + "^intercept = " + fmt(kk))
        if dc is not None:
            hi = base ** (c + dc)
            lo = base ** (c - dc)
            say("   range " + fmt(lo) + " to " + fmt(hi))
            say("   k = " + sig(kk) + " +/- " + sig((hi - lo) / 2))
        say(" so y = " + sig(kk) + " x^" + sig(m))
    else:
        kg = m if b == 1 else m / (1 / kit.LN10)
        if b != 1:
            say(" k = gradient/lg e = " + fmt(m) + "/0.4343")
        say(" k = " + fmt(kg))
        if dm is not None:
            dk = dm if b == 1 else dm / (1 / kit.LN10)
            say("   +/- " + fmt(dk) + " (" + fmt(100 * dk / abs(kg), 3) + "%)")
        A = base ** c
        say(" A = " + ("e" if b == 1 else "10") + "^intercept = " + fmt(A))
        if dc is not None:
            hi = base ** (c + dc)
            lo = base ** (c - dc)
            say("   A = " + sig(A) + " +/- " + sig((hi - lo) / 2))
        say(" so y = " + sig(A) + " e^(" + sig(kg) + "x)")
        if kg < 0:
            say(" (decay: half-life = ln2/|k| = " + sig(math.log(2) / abs(kg)) + ")")
    show()


def main():
    kit.menu("== LOG GRAPHS ==", [("Fit data", run)])


kit.start(main)   # menu.py and test.py start tools themselves
