# func.py - modulus, composite and inverse functions, transformations
try:
    from ALEVEL import kit
    from ALEVEL import cas
    from ALEVEL.kit import (say, show, fmt, choose, num, settings)
    from ALEVEL.frac import Q, ask, quad_roots
    from ALEVEL.cas import (get_expr, get_val, pr, simp, subst, isolate, V, tidy2)
    from ALEVEL.kit import echo, readln
except ImportError:
    import kit
    import cas
    from kit import say, show, fmt, choose, num, settings
    from frac import Q, ask, quad_roots
    from cas import get_expr, get_val, pr, simp, subst, isolate, V, tidy2
    from kit import echo, readln

OPS = ["<", "<=", ">", ">="]


def lin_txt(a, b):
    s = ("" if a.eq(1) else ("-" if a.eq(-1) else str(a))) + "x" if not a.zero() else ""
    if b.zero():
        return s or "0"
    if s == "":
        return str(b)
    return s + (" - " + str(b.negate()) if b.neg() else " + " + str(b))


def neg_txt(c, d, sgn):
    # cx + d, or -(cx + d) written simply (-(3) -> -3)
    if sgn > 0:
        return lin_txt(c, d)
    if c.zero():
        return str(d.negate())
    return "-(" + lin_txt(c, d) + ")"


def co(q):
    return "" if q.eq(1) else ("-" if q.eq(-1) else str(q))


def st(q, var=""):
    if q.zero():
        return ""
    return (" - " if q.neg() else " + ") + co(q.ab()) + var if var else (" - " if q.neg() else " + ") + str(q.ab())


def regions(f, crit, op, ind=" "):
    # test each region between critical values; returns answer text
    crit = sorted(set([round(c, 12) for c in crit]))
    pts = []
    if not crit:
        pts = [(None, None, 0.0)]
    else:
        pts.append((None, crit[0], crit[0] - 1))
        for i in range(len(crit) - 1):
            pts.append((crit[i], crit[i + 1], (crit[i] + crit[i + 1]) / 2))
        pts.append((crit[-1], None, crit[-1] + 1))
    good = []
    say(ind + "Test a value in each region:")
    for lo, hi, t in pts:
        v = f(t)
        ok = (v < 0) if op in ("<", "<=") else (v > 0)
        rng = ("x < " + fmt(hi, 6)) if lo is None and hi is not None else (
            ("x > " + fmt(lo, 6)) if hi is None and lo is not None else (
                "all x" if lo is None else fmt(lo, 6) + " < x < " + fmt(hi, 6)))
        say(ind + " " + rng + ": try x=" + fmt(t, 4) + " -> " + ("TRUE" if ok else "false"))
        if ok:
            good.append((lo, hi))
    eq = "=" in op
    parts = []
    for lo, hi in good:
        a = "<=" if eq else "<"
        if lo is None and hi is None:
            parts.append("all real x")
        elif lo is None:
            parts.append("x " + a + " " + fmt(hi, 6))
        elif hi is None:
            parts.append("x " + (">=" if eq else ">") + " " + fmt(lo, 6))
        else:
            parts.append(fmt(lo, 6) + " " + a + " x " + a + " " + fmt(hi, 6))
    if eq:
        for c in crit:
            if abs(f(c)) < 1e-9 and not any([(lo is not None and abs(lo - c) < 1e-9) or
                                              (hi is not None and abs(hi - c) < 1e-9) for lo, hi in good]):
                parts.append("x = " + fmt(c, 6))
    return " or ".join(parts) if parts else "no solutions"


def m_modeq():
    k = choose("Solve:", ["|ax + b| = cx + d", "|ax+b| = |cx+d|"])
    a, b = ask("a = "), ask("b = ")
    c, d = ask("c (0 if none) = "), ask("d = ")
    L = "|" + lin_txt(a, b) + "|"
    R = lin_txt(c, d) if k == 1 else "|" + lin_txt(c, d) + "|"
    say(L + " = " + R)
    sols = []
    for sgn, lab in ((1, "+"), (-1, "-")):
        cc, dd = c.times(sgn), d.times(sgn)
        say("Case " + lab + ": " + lin_txt(a, b) + " = " + neg_txt(c, d, sgn))
        if (a - cc).zero():
            say(" x terms cancel: " + ("always true" if (dd - b).zero() else "no solution"))
            continue
        x = (dd - b).over(a - cc)
        say(" " + co(a - cc) + "x = " + str(dd - b) + ("" if (a - cc).eq(1) else "  ->  x = " + str(x)))
        if k == 1:
            rhs = c.times(x) + d
            say(" check: RHS = " + str(rhs) + (" >= 0 OK" if not rhs.neg() else " < 0: REJECT"))
            if rhs.neg():
                continue
        sols.append(x)
    uniq = []
    for x in sols:
        if not any([x.eq(y) for y in uniq]):
            uniq.append(x)
    say("SOLUTIONS: " + (", ".join(["x = " + str(x) for x in uniq]) if uniq else "none"))
    show()


def m_modineq():
    k = choose("Solve:", ["|ax + b| ? cx + d", "|ax+b| ? |cx+d|"])
    a, b = ask("a = "), ask("b = ")
    c, d = ask("c (0 if none) = "), ask("d = ")
    op = OPS[choose("Inequality:", OPS) - 1]
    A, B, C, D = a.f(), b.f(), c.f(), d.f()
    L = "|" + lin_txt(a, b) + "|"
    R = lin_txt(c, d) if k == 1 else "|" + lin_txt(c, d) + "|"
    say(L + " " + op + " " + R)
    crit = []
    if k == 1:
        say("Critical values (where equal):")
        for sgn in (1, -1):
            cc, dd = c.times(sgn), d.times(sgn)
            if (a - cc).zero():
                continue
            x = (dd - b).over(a - cc)
            ok = not (c.times(x) + d).neg()
            say(" " + lin_txt(a, b) + " = " + neg_txt(c, d, sgn) + ": x = " + str(x) + ("" if ok else " (reject)"))
            if ok:
                crit.append(x.f())
        f = lambda x: abs(A * x + B) - (C * x + D)
    else:
        say("Both sides >= 0, so square:")
        qa = a.times(a) - c.times(c)
        qb = Q(2).times(a.times(b) - c.times(d))
        qc = b.times(b) - d.times(d)
        say(" (" + lin_txt(a, b) + ")^2 - (" + lin_txt(c, d) + ")^2 " + op + " 0")
        say(" " + str(qa) + "x^2 + (" + str(qb) + ")x + (" + str(qc) + ") " + op + " 0")
        if qa.zero():
            if not qb.zero():
                crit.append(qc.negate().over(qb).f())
                say(" linear: x = " + str(qc.negate().over(qb)))
        else:
            crit = quad_roots(qa, qb, qc, "x", say)
        f = lambda x: abs(A * x + B) - abs(C * x + D)
    ans = regions(f, crit, op)
    say("ANSWER: " + ans)
    show()


def m_composite():
    cas.MAINV[0] = "x"
    f = get_expr("f(x) = ")
    g = get_expr("g(x) = ")
    fg_raw = subst(f, "x", g)
    fg = tidy2(simp(fg_raw), "x")
    gf_raw = subst(g, "x", f)
    gf = tidy2(simp(gf_raw), "x")
    say("fg(x) = f(g(x)): put g(x) into f")
    say(" = f(" + pr(g) + ")")
    say(" = " + pr(fg))
    say("gf(x) = g(f(x)): put f(x) into g")
    say(" = g(" + pr(f) + ")")
    say(" = " + pr(gf))
    show()
    a = get_val("Evaluate fg at x = (blank skip) ", True)
    if a is not None:
        ga = simp(subst(g, "x", a))
        say("g(" + pr(a) + ") = " + cas.show_val(ga))
        fga = simp(subst(f, "x", ga))
        say("f(" + pr(ga) + ") = " + cas.show_val(fga))
        say("so fg(" + pr(a) + ") = " + pr(fga))
        show()


def m_inverse():
    cas.MAINV[0] = "x"
    f = get_expr("f(x) = ")
    say("y = " + pr(f))
    say("Make x the subject:")
    r = isolate(V("y"), f, "x")
    if r is None:
        try:
            from ALEVEL import pfrac
        except ImportError:
            import pfrac
        rt = pfrac.ratio(f, "x")
        if rt and pfrac.pdeg(rt[0]) <= 1 and pfrac.pdeg(rt[1]) == 1:
            n, d = rt[0] + [Q(0)], rt[1]
            a, b = n[1], n[0]
            c, dd = d[1], d[0]
            say(" y = (" + lin_txt(a, b) + ")/(" + lin_txt(c, dd) + ")")
            say(" y(" + lin_txt(c, dd) + ") = " + lin_txt(a, b))
            say(" " + co(c) + "xy" + st(dd, "y") + " = " + lin_txt(a, b))
            say(" x(" + co(c) + "y" + st(a.negate()) + ") = " + str(b) + st(dd.negate(), "y"))
            r = simp(cas.mul([cas.add([cas.N(b), cas.mul([cas.N(dd.negate()), V("y")])]),
                              cas.pw(cas.add([cas.mul([cas.N(c), V("y")]), cas.N(a.negate())]), cas.N(-1))]))
            say(" x = " + pr(r))
        else:
            pq = cas.expandp(f, "x")
            ok = pq is not None and set(pq.keys()) <= set([(2, 1), (1, 1), (0, 1)]) and (2, 1) in pq
            if not ok:
                say(" x appears more than once and can't be rearranged here")
                show()
                return
            a = pq[(2, 1)]
            b = pq.get((1, 1), Q(0))
            c = pq.get((0, 1), Q(0))
            h = b.negate().over(a.times(2))
            k = c - b.times(b).over(a.times(4))
            X_ = "(x" + (" - " + str(h) if not h.neg() else " + " + str(h.ab())) + ")" if not h.zero() else "x"
            say(" complete the square:")
            say(" y = " + ("" if a.eq(1) else str(a)) + X_ + "^2" + st(k))
            say(" " + X_ + "^2 = " + ("(y" + st(k.negate()) + ")" if a.eq(1) else "(y" + st(k.negate()) + ")/" + str(a)))
            cas.NODIST[0] = True   # keep sqrt((x + 2)/2) whole
            inner = simp(cas.mul([cas.add([V("y"), cas.N(k.negate())]), cas.N(Q(1).over(a))]))
            root = cas.pw(inner, cas.N(Q(1, 2)))
            r = simp(cas.add([cas.N(h), root]))
            rm = simp(cas.add([cas.N(h), cas.neg(root)]))
            say(" x = " + pr(r) + " or")
            say(" x = " + pr(rm))
            say("Swap x and y:")
            say("If the domain is x >= " + str(h) + ":")
            say(" f^-1(x) = " + pr(simp(subst(r, "y", V("x")))))
            say("If the domain is x <= " + str(h) + ":")
            say(" f^-1(x) = " + pr(simp(subst(rm, "y", V("x")))))
            say("(f must be one-to-one, so the")
            say(" domain is one side of x = " + str(h) + ")")
            cas.NODIST[0] = False
            show()
            return
    inv = simp(subst(r, "y", V("x")))
    say("Swap x and y:")
    say("f^-1(x) = " + pr(inv))
    show()
    lo = num("Domain of f from x = (blank skip) ", True)
    if lo is not None:
        hi = num("to x = ")
        vs = [cas.val(f, "x", lo + (hi - lo) * i / 200.0) for i in range(201)]
        vs = [v for v in vs if v is not None]
        if vs:
            say("Range of f (sampled):")
            say(" " + fmt(min(vs), 6) + " <= f(x) <= " + fmt(max(vs), 6))
            say("= DOMAIN of f^-1. Range of")
            say("f^-1 = domain of f.")
            say("(f^-1 exists only if f is one-to-one on this domain)")
        show()


def m_transform():
    echo("y = a f(bx + c) + d")
    a = num("a [1] = ", True) or 1.0
    b = num("b [1] = ", True) or 1.0
    c = num("c [0] = ", True) or 0.0
    d = num("d [0] = ", True) or 0.0
    say("Start with y = f(x):")
    n = 1
    if c:
        say(str(n) + ") f(x " + ("+ " if c > 0 else "- ") + fmt(abs(c), 6) + "): translate by")
        say("   (" + fmt(-c, 6) + ", 0)  [" + ("left" if c > 0 else "right") + "]")
        n += 1
    if b != 1:
        say(str(n) + ") f(" + fmt(b, 6) + "x ...): stretch parallel to")
        say("   x-axis, scale factor 1/" + fmt(b, 6) + " = " + fmt(1 / b, 6))
        if b < 0:
            say("   (negative: also reflect in y-axis)")
        n += 1
    if a != 1:
        say(str(n) + ") " + fmt(a, 6) + "f(...): stretch parallel to")
        say("   y-axis, scale factor " + fmt(a, 6))
        if a < 0:
            say("   (negative: also reflect in x-axis)")
        n += 1
    if d:
        say(str(n) + ") + " + fmt(d, 6) + ": translate by (0, " + fmt(d, 6) + ")")
    say("Point (p, q) moves to")
    say(" ((p - c)/b, aq + d)")
    show()
    p = num("Map a point: p (blank skip) = ", True)
    if p is not None:
        q = num("q = ")
        def pm(v):
            return (" - " + fmt(-v, 6)) if v < 0 else (" + " + fmt(v, 6))

        def br(v):
            return "(" + fmt(v, 6) + ")" if v < 0 else fmt(v, 6)
        say("(" + fmt(p, 6) + ", " + fmt(q, 6) + ") ->")
        say(" ((" + fmt(p, 6) + pm(-c) + ")/" + br(b) + ", " + fmt(a, 6) + "*" + br(q) + pm(d) + ")")
        say(" = (" + fmt((p - c) / b, 6) + ", " + fmt(a * q + d, 6) + ")")
        show()


def main():
    kit.menu("== FUNCTIONS ==", [("Modulus equation", m_modeq),
                                 ("Modulus < or >", m_modineq),
                                 ("Composite fg, gf", m_composite),
                                 ("Inverse function", m_inverse),
                                 ("Transformations", m_transform)])


kit.start(main)   # menu.py and test.py start tools themselves
