# trig.py - trig equations, identities, R-form, radians (A level Maths)
# Every solution in the range is found and shown with its working.
import math
try:
    from ALEVEL import kit
    from ALEVEL.kit import (say, show, fmt, choose, num, settings)
    from ALEVEL.frac import (Q, ask, quad_roots, sqrt_txt, frac_of, ptxt)
    from ALEVEL.kit import echo, readln
except ImportError:
    import kit
    from kit import say, show, fmt, choose, num, settings
    from frac import Q, ask, quad_roots, sqrt_txt, frac_of, ptxt
    from kit import echo, readln


def deg():
    return kit.ANG == "deg"


def full():
    return 360.0 if deg() else 2 * math.pi


def ang(x):
    # angle text: degrees, or a multiple of pi in radians when exact
    if deg():
        return fmt(x, 6)
    q = frac_of(x / math.pi, 24)
    if abs(q.f() * math.pi - x) < 1e-9 and not q.zero():
        n = q.n
        s = ("" if abs(n) == 1 else str(abs(n))) + "pi"
        s = ("-" if n < 0 else "") + s
        return s if q.d == 1 else s + "/" + str(q.d)
    return fmt(x, 6)


def asin_(k):
    r = math.asin(k)
    return kit.deg(r) if deg() else r


def acos_(k):
    r = math.acos(k)
    return kit.deg(r) if deg() else r


def atan_(k):
    r = math.atan(k)
    return kit.deg(r) if deg() else r


INV = {"sec": "cos", "cosec": "sin", "cot": "tan"}


def basic(fn, a, b, k, lo, hi, quiet=False):
    # solve fn(a x + b) = k for lo <= x <= hi. Returns list of x.
    unit = " deg" if deg() else ""
    if fn == "cot" and k == 0:
        say(" cot(u) = 0 -> cos(u) = 0")
        fn = "cos"
    if fn in INV:
        if k == 0:
            say(" " + fn + " = 0 has no solutions")
            return []
        say(" " + fn + "(u) = " + fmt(k, 6) + " -> " + INV[fn] + "(u) = 1/" + fmt(k, 6) + " = " + fmt(1 / k, 6))
        fn = INV[fn]
        k = 1 / k
    inner = ("" if a == 1 else fmt(a, 6)) + "x" + ("" if b == 0 else (" + " + ang(b) if b > 0 else " - " + ang(-b)))
    ulo, uhi = a * lo + b, a * hi + b
    if ulo > uhi:
        ulo, uhi = uhi, ulo
    if not (a == 1 and b == 0):
        say(" Let u = " + inner)
        say(" range: " + ang(ulo) + " <= u <= " + ang(uhi))
    P = full()
    if fn in ("sin", "cos") and abs(k) > 1 + 1e-12:
        say(" |" + fmt(k, 6) + "| > 1: no solutions")
        return []
    k = max(-1.0, min(1.0, k)) if fn != "tan" else k
    if fn == "sin":
        al = asin_(k)
        base = [al, P / 2 - al]
        say(" u = sin^-1(" + fmt(k, 6) + ") = " + ang(al) + unit)
        say(" sin is also " + ("+" if k >= 0 else "-") + " at 180-u: " + ang(P / 2 - al) if deg() else " also pi - u = " + ang(P / 2 - al))
        step = P
    elif fn == "cos":
        al = acos_(k)
        base = [al, -al]
        say(" u = cos^-1(" + fmt(k, 6) + ") = " + ang(al) + unit)
        say(" cos is symmetric: also " + ang(P - al) + " (= -u + " + ("360" if deg() else "2pi") + ")")
        step = P
    else:
        al = atan_(k)
        base = [al]
        say(" u = tan^-1(" + fmt(k, 6) + ") = " + ang(al) + unit)
        say(" tan repeats every " + ("180" if deg() else "pi"))
        step = P / 2
    us = []
    for b0 in base:
        n = int(kit.floor((ulo - b0) / step)) - 1
        while True:
            u = b0 + n * step
            if u > uhi + 1e-9:
                break
            if u >= ulo - 1e-9:
                if all([abs(u - w) > 1e-9 for w in us]):
                    us.append(u)
            n += 1
    us.sort()
    if not us:
        say(" no values of u in range")
        return []
    say(" u in range: " + ", ".join([ang(u) for u in us]))
    xs = []
    for u in us:
        x = (u - b) / a
        xs.append(x)
    if not (a == 1 and b == 0):
        top = "u" if b == 0 else "(u " + ("- " + ang(b) if b > 0 else "+ " + ang(-b)) + ")"
        say(" x = " + top + ("" if a == 1 else "/" + fmt(a, 6)))
    xs.sort()
    say(" x = " + ", ".join([ang(x) for x in xs]) + unit)
    return xs


def get_range():
    # EXE alone gives the usual 0 to 360 (or 0 to 2pi)
    while True:
        lo = num("from x [0] = ", True)
        hi = num("to x [" + ("360" if deg() else "2pi") + "] = ", True)
        if lo is None:
            lo = 0.0
        if hi is None:
            hi = 360.0 if deg() else 2 * math.pi
        if lo < hi and hi - lo <= 10 * full():
            return lo, hi
        echo("Need from < to, and at most")
        echo("10 full turns apart")


def m_basic():
    fns = ["sin", "cos", "tan", "sec", "cosec", "cot"]
    f = fns[choose("Function:", fns) - 1]
    echo("Solve " + f + "(ax + b) = k")
    a = num("a [1] = ", True) or 1.0
    b = num("b [0] = ", True) or 0.0
    k = num("k = ")
    lo, hi = get_range()
    say("Solve " + f + "(u) = " + fmt(k, 6) + ", u = ax + b")
    basic(f, a, b, k, lo, hi)
    show()


TEMPL = [
    ("a sin^2 x + b sin x + c = 0", "sin", None),
    ("a cos^2 x + b cos x + c = 0", "cos", None),
    ("a tan^2 x + b tan x + c = 0", "tan", None),
    ("a cos^2 x + b sin x + c = 0", "sin", "cos^2 = 1 - sin^2"),
    ("a sin^2 x + b cos x + c = 0", "cos", "sin^2 = 1 - cos^2"),
    ("a sec^2 x + b tan x + c = 0", "tan", "sec^2 = 1 + tan^2"),
    ("a cosec^2 x + b cot x + c = 0", "cot", "cosec^2 = 1 + cot^2"),
    ("a cos 2x + b sin x + c = 0", "sin", "cos 2x = 1 - 2sin^2 x"),
    ("a cos 2x + b cos x + c = 0", "cos", "cos 2x = 2cos^2 x - 1"),
    ("a tan x + b cot x + c = 0", "tan", "x tan x: a tan^2 + c tan + b = 0"),
]


def eqtxt(name, cs):
    # "a cos^2 x + b sin x + c = 0" with the numbers put in
    out = ""
    parts = name.split(" = ")[0].split(" + ")
    for i in range(len(parts)):
        q = cs[i]
        body = parts[i][2:]
        if q.zero():
            continue
        m = q.ab()
        ms = "" if (m.eq(1) and body) else (str(m) if m.isint() else "(" + str(m) + ")")
        out += (" - " if q.neg() else " + ") + ms + body
    out = out[3:] if out.startswith(" + ") else "-" + out[3:]
    return (out or "0") + " = 0"


SHORT = ["a sin^2+b sin+c", "a cos^2+b cos+c", "a tan^2+b tan+c",
         "a cos^2+b sin+c", "a sin^2+b cos+c", "a sec^2+b tan+c",
         "a cosec^2+b cot+c", "a cos2x+b sin+c", "a cos2x+b cos+c",
         "a tan+b cot+c"]


def m_quad():
    k = choose("Type (= 0):", SHORT +
               ["a sin2x + b sinx", "a sin2x + b cosx",
                "a sinx = b cosx"])
    a = ask("a = ")
    b = ask("b = ")
    c = ask("c = ") if k <= len(TEMPL) else Q(0)
    lo, hi = get_range()
    if k > len(TEMPL):
        return factor_types(k - len(TEMPL), a, b, lo, hi)
    name, t, ident = TEMPL[k - 1]
    say(eqtxt(name, (a, b, c)))
    A, B, C = a, b, c
    if ident:
        say("Use " + ident + ":")
        if k in (4, 5):
            A, B, C = a.negate(), b, a + c
        elif k in (6, 7):
            A, B, C = a, b, a + c
        elif k == 8:
            A, B, C = Q(-2).times(a), b, a + c
        elif k == 9:
            A, B, C = Q(2).times(a), b, c - a
        elif k == 10:
            A, B, C = a, c, b
    say(" " + ptxt([A, B, C], "s") + " = 0")
    say(" where s = " + t + " x")
    say("Solve the quadratic:")
    roots = quad_roots(A, B, C, "s", say)
    xs = []
    for r in roots:
        say("")
        say(t + " x = " + fmt(r, 6) + ":")
        if t in ("sin", "cos") and abs(r) > 1 + 1e-12:
            say(" |" + t + " x| can't exceed 1:")
            say(" reject")
            continue
        xs += basic(t, 1.0, 0.0, r, lo, hi)
    xs.sort()
    say("")
    say("ALL SOLUTIONS: " + (", ".join([ang(x) for x in xs]) if xs else "none"))
    show()


def factor_types(k, a, b, lo, hi):
    xs = []
    if k == 1:
        say(str(a) + " sin 2x + (" + str(b) + ") sin x = 0")
        say("sin 2x = 2 sin x cos x:")
        say(" sin x(" + str(Q(2).times(a)) + " cos x + (" + str(b) + ")) = 0")
        say("sin x = 0:")
        xs += basic("sin", 1.0, 0.0, 0.0, lo, hi)
        r = b.negate().over(a.times(2)).f()
        say("cos x = " + str(b.negate().over(a.times(2))) + ":")
        xs += basic("cos", 1.0, 0.0, r, lo, hi)
    elif k == 2:
        say(str(a) + " sin 2x + (" + str(b) + ") cos x = 0")
        say("sin 2x = 2 sin x cos x:")
        say(" cos x(" + str(Q(2).times(a)) + " sin x + (" + str(b) + ")) = 0")
        say("cos x = 0:")
        xs += basic("cos", 1.0, 0.0, 0.0, lo, hi)
        r = b.negate().over(a.times(2)).f()
        say("sin x = " + str(b.negate().over(a.times(2))) + ":")
        xs += basic("sin", 1.0, 0.0, r, lo, hi)
    else:
        say(str(a) + " sin x = " + str(b) + " cos x")
        say("divide by " + str(a) + " cos x:")
        say(" tan x = " + str(b.over(a)))
        xs += basic("tan", 1.0, 0.0, b.over(a).f(), lo, hi)
    xs = sorted(set([round(x, 9) for x in xs]))
    say("ALL SOLUTIONS: " + (", ".join([ang(x) for x in xs]) if xs else "none"))
    show()


def m_rform():
    echo("p sin(kx) + q cos(kx)")
    p = num("p (sin coefficient) = ")
    q = num("q (cos coefficient) = ")
    kk = num("k [1] = ", True) or 1.0
    forms = ["R sin(kx + a)", "R sin(kx - a)", "R cos(kx + a)", "R cos(kx - a)"]
    f = choose("Write as:", forms)
    R = math.sqrt(p * p + q * q)
    if f == 1:
        Rc, Rs, ex = p, q, ["R sin(kx)cos a + R cos(kx)sin a", "R cos a = p", "R sin a = q"]
    elif f == 2:
        Rc, Rs, ex = p, -q, ["R sin(kx)cos a - R cos(kx)sin a", "R cos a = p", "R sin a = -q"]
    elif f == 3:
        Rc, Rs, ex = q, -p, ["R cos(kx)cos a - R sin(kx)sin a", "R cos a = q", "R sin a = -p"]
    else:
        Rc, Rs, ex = q, p, ["R cos(kx)cos a + R sin(kx)sin a", "R cos a = q", "R sin a = p"]
    say(forms[f - 1] + " = " + ex[0])
    say("Compare coefficients:")
    say(" " + ex[1] + " = " + fmt(Rc, 6))
    say(" " + ex[2] + " = " + fmt(Rs, 6))
    say("Square and add: R^2 = " + kit.p(p) + "^2 + " + kit.p(q) + "^2 = " + fmt(R * R, 6))
    rs = ""
    try:
        rq = frac_of(R * R, 1000)
        if abs(rq.f() - R * R) < 1e-9:
            rs = sqrt_txt(rq)
    except Exception:
        pass
    say(" R = " + (rs + " = " if rs and rs != fmt(R, 6) else "") + fmt(R, 6))
    al = kit.atan2(Rs, Rc)
    if deg():
        al = kit.deg(al)
    say("Divide: tan a = " + fmt(Rs, 6) + "/" + kit.p(Rc) + " = " + fmt(Rs / Rc if Rc else 0, 6))
    say(" a = " + ang(al) + (" deg" if deg() else " rad"))
    if not (0 < al < full() / 4):
        say(" (a isn't between 0 and " + ang(full() / 4) + ":")
        say("  another form may suit)")
    fx = "sin" if f <= 2 else "cos"
    sg = 1 if f in (1, 3) else -1
    kx = ("" if kk == 1 else fmt(kk, 6)) + "x"
    say(fmt(p, 6) + " sin(" + kx + ")" + (" - " if q < 0 else " + ") + fmt(abs(q), 6) + " cos(" + kx + ")")
    say(" = " + fmt(R, 6) + " " + fx + "(" + kx + " " + ("+ " if sg > 0 else "- ") + ang(al) + ")")
    say("Max = R = " + fmt(R, 6) + ", min = -R = " + fmt(-R, 6))
    # where the maximum is: angle inside = 90 (sin) or 0 (cos)
    top = (full() / 4) if fx == "sin" else 0.0
    xm = (top - sg * al) / kk
    say(" max when " + ("k" if kk != 1 else "") + "x " + ("+ " if sg > 0 else "- ") + "a = " + ang(top))
    say("  x = " + ang(xm) + " (+ multiples of period)")
    show()
    if kit.yes("Solve = c?"):
        c = num("c = ")
        lo, hi = get_range()
        say("Solve " + fmt(R, 6) + " " + fx + "(u) = " + fmt(c, 6))
        say(" " + fx + "(u) = " + fmt(c, 6) + "/" + fmt(R, 6) + " = " + fmt(c / R, 6))
        xs = basic(fx, kk, sg * al, c / R, lo, hi)
        say("ALL SOLUTIONS: " + (", ".join([ang(x) for x in xs]) if xs else "none"))
        show()


def m_any():
    try:
        from ALEVEL import cas
    except ImportError:
        import cas
    echo("Any trig equation in x")
    echo("(solved numerically, exact values recognised)")
    s = readln("Equation: ").strip()
    if "=" not in s:
        echo("Needs an = sign")
        return
    L, R = s.split("=", 1)
    e = cas.simp(cas.add([cas.parse(L), cas.neg(cas.parse(R))]))
    lo, hi = get_range()
    sc = (math.pi / 180) if deg() else 1.0
    say("Solve " + cas.pr(e) + " = 0")
    say("for " + ang(lo) + " <= x <= " + ang(hi))
    rs = cas.nroots(lambda x: cas.val(e, "x", x * sc), lo, hi, 720)
    if not rs:
        say("No solutions in range")
    else:
        say("Sign changes / touches found at:")
        say(" x = " + ", ".join([ang(x) if not deg() else fmt(round(x, 6), 6) for x in rs]))
    show()


def m_arc():
    echo("Arc and sector (radius r)")
    r = num("r = ")
    echo("Angle in radians, or end with d for degrees (60d)")
    while True:
        a = readln("theta = ").strip().lower()
        isdeg = a.endswith("d") or a.endswith("deg")
        a = a.replace("deg", "").rstrip("d")
        try:
            old = kit.ANG
            kit.ANG = "rad"
            t = kit.evals(a)
            kit.ANG = old
            break
        except Exception:
            kit.ANG = old
            echo("Not a number - try again")
    th = kit.rad(t) if isdeg else t
    if isdeg:
        say("theta = " + fmt(t, 6) + " * pi/180 = " + fmt(th, 6) + " rad")
    s = r * th
    A = 0.5 * r * r * th
    say("Arc length s = r theta = " + fmt(r, 6) + " * " + fmt(th, 6))
    say(" = " + fmt(s, 6))
    say("Sector area = 1/2 r^2 theta")
    say(" = 0.5 * " + fmt(r, 6) + "^2 * " + fmt(th, 6) + " = " + fmt(A, 6))
    say("Perimeter = 2r + s = " + fmt(2 * r + s, 6))
    ch = 2 * r * math.sin(th / 2)
    say("Chord = 2r sin(theta/2) = " + fmt(ch, 6))
    seg = 0.5 * r * r * (th - math.sin(th))
    say("Segment = 1/2 r^2 (theta - sin theta)")
    say(" = 0.5 * " + fmt(r, 6) + "^2 * (" + fmt(th, 6) + " - " + fmt(math.sin(th), 6) + ")")
    say(" = " + fmt(seg, 6))
    show()


def small(e, cas):
    t = e[0]
    if t in ("+", "*"):
        return (t, [small(a, cas) for a in e[1]])
    if t == "^":
        return ("^", small(e[1], cas), small(e[2], cas))
    if t == "f" and cas.has(e[2], "x"):
        u = small(e[2], cas)
        if e[1] in ("sin", "tan"):
            return u
        if e[1] == "cos":
            return cas.add([cas.ONE, cas.mul([cas.N(Q(-1, 2)), cas.pw(u, cas.N(2))])])
    return e


def m_small():
    try:
        from ALEVEL import cas
    except ImportError:
        import cas
    echo("Small angle approximations")
    echo("sin x ~ x, tan x ~ x, cos x ~ 1 - x^2/2 (x radians)")
    e = cas.get_expr("Expression in x: ")
    cas.MAINV[0] = "x"
    raw = small(e, cas)
    a = cas.simp(raw)
    say("Replace sin(u) -> u, tan(u) -> u,")
    say(" cos(u) -> 1 - u^2/2:")
    say(" " + cas.pr(e))
    say(" ~ " + cas.pr(raw))
    say(" = " + cas.pr(a))
    t = cas.tidy(a, "x")
    if cas.pr(t) != cas.pr(a):
        say(" = " + cas.pr(t))
    show()


def m_exact():
    say("Exact values (deg / rad):")
    say(" 0: sin 0, cos 1, tan 0")
    say(" 30 pi/6: 1/2, sqrt3/2, 1/sqrt3")
    say(" 45 pi/4: 1/sqrt2, 1/sqrt2, 1")
    say(" 60 pi/3: sqrt3/2, 1/2, sqrt3")
    say(" 90 pi/2: 1, 0, undefined")
    say("CAST: All +ve 0-90, Sin 90-180,")
    say(" Tan 180-270, Cos 270-360")
    show()


def main():
    kit.ANG = "deg"
    kit.menu(lambda: "== TRIG (" + kit.ANG + ") ==",
             [("sin(ax+b) = k etc", m_basic),
              ("Quadratic types", m_quad), ("R-form", m_rform),
              ("Any equation", m_any), ("Arcs and sectors", m_arc),
              ("Small angle approx", m_small), ("Exact values", m_exact)])


kit.start(main)   # menu.py and test.py start tools themselves
