# diff.py - differentiation with full working (fx-CG50)
# Needs cas.py in the same folder. A level Maths Year 1 + Year 2.
# Type expressions like: 3x^4-2x+1, x^2 sin(x), e^(3x)/(x+1),
# ln(x^2+1), sqrt(x), sin^2(x), 2^x. Use brackets: e^(2x), sin(3x).

try:
    from ALEVEL import kit
    from ALEVEL import cas
    from ALEVEL.cas import (say, show, choose, simp, parse, pr, der, has, tidy, expandp, pnode, split_coef, s_pow, s_mul, N, V, Q, ZERO, ONE, EC, add, mul, pw, fn, neg, get_expr, get_val, ev, exact_at, show_val, nroots, nice, val, fmt, subst, isq, DERIV, same)
    from ALEVEL.kit import echo, readln
except ImportError:
    import kit
    import cas
    from cas import (say, show, choose, simp, parse, pr, der, has, tidy,
                     expandp, pnode, split_coef, s_pow, s_mul, N, V, Q, ZERO,
                     ONE, EC, add, mul, pw, fn, neg, get_expr, get_val, ev,
                     exact_at, show_val, nroots, nice, val, fmt, subst, isq,
                     DERIV, same)
    from kit import echo, readln

LO = -10.0   # search range for stationary points
HI = 10.0


def Dv(v):
    return "d/d" + v


def ex_str(q):
    if q.isint() and not q.neg():
        return str(q)
    return "(" + str(q) + ")"


def power_rule(e, p, v, d):
    # monomial c v^n
    k = list(p.keys())[0]
    n = Q(k[0], k[1])
    c = p[k]
    r = simp(mul([N(c.times(n)), pw(V(v), N(n - Q(1)))]))
    ind = " " * d
    if n.zero():
        say(ind + Dv(v) + "[" + pr(e) + "] = 0")
        return ZERO
    cs = "" if c.eq(1) else ex_str(c) + " * "
    if n.eq(1):
        say(ind + Dv(v) + "[" + pr(e) + "] = " + pr(r))
        return r
    m = n - Q(1)
    raw = cs + ex_str(n) + v + ("" if m.eq(1) else "^" + ex_str(m))
    if raw == pr(r):
        say(ind + Dv(v) + "[" + pr(e) + "] = " + raw)
    else:
        say(ind + Dv(v) + "[" + pr(e) + "] = " + raw)
        say(ind + "  = " + pr(r))
    return r


def expandable(e, v):
    # expand products like (2x+1)(x-3), x^2(x+1), (x^2+1)/x
    # but NOT powers of brackets (chain rule is the method there)
    if e[0] != "*":
        return False
    for f in e[1]:
        if f[0] == "^" and f[1][0] == "+":
            return False
    return True


def nd(e, v, d=0):
    # differentiate e, narrating each rule; returns simplified result
    ind = " " * d
    if not has(e, v):
        say(ind + Dv(v) + "[" + pr(e) + "] = 0 (constant)")
        return ZERO
    t = e[0]
    if t == "v":
        say(ind + Dv(v) + "[" + v + "] = 1")
        return ONE
    p = expandp(e, v)
    if p is not None and len(p) == 1:
        return power_rule(e, p, v, d)
    if p is not None and expandable(e, v):
        pe = pnode(p, v)
        say(ind + "Expand: " + pr(pe))
        return nd(pe, v, d)
    if t == "+":
        say(ind + "Term by term:")
        rs = []
        for a in e[1]:
            rs.append(nd(a, v, d + 1))
        r = simp(add(rs))
        return r
    if t == "*":
        fs = e[1]
        consts = [f for f in fs if not has(f, v)]
        vs = [f for f in fs if has(f, v)]
        if consts:
            K = simp(mul(consts))
            inner = vs[0] if len(vs) == 1 else ("*", vs)
            say(ind + "Constant " + pr(K) + " in front")
            r0 = nd(inner, v, d)
            r = simp(mul([K, r0]))
            say(ind + "times " + pr(K) + ": " + pr(r))
            return r
        nums = []
        dens = []
        for f in vs:
            if f[0] == "^" and f[2][0] == "n" and f[2][1].neg():
                dens.append(s_pow(f[1], N(f[2][1].negate())))
            else:
                nums.append(f)
        if dens and (nums or len(dens) > 1):
            return quotient(nums, dens, v, d)
        if len(vs) == 1:
            return nd(vs[0], v, d)
        return product(vs, v, d)
    if t == "^":
        b, x = e[1], e[2]
        if not has(x, v):
            n = x
            if b == V(v):
                r = simp(mul([n, pw(b, add([n, N(-1)]))]))
                say(ind + Dv(v) + "[" + pr(e) + "] = " + pr(n) + " " + v + "^(" + pr(simp(add([n, N(-1)]))) + ")")
                say(ind + "  = " + pr(r))
                return r
            say(ind + "Chain rule on " + pr(e) + ":")
            say(ind + " let u = " + pr(b))
            say(ind + " y = u^" + ex_str(n[1]) if n[0] == "n" else ind + " y = u^(" + pr(n) + ")")
            du = nd(b, v, d + 1)
            say(ind + " dy/du = " + pr(simp(mul([n, pw(V("u"), add([n, N(-1)]))]))))
            r = simp(mul([n, pw(b, add([n, N(-1)])), du]))
            say(ind + " dy/d" + v + " = dy/du * du/d" + v)
            say(ind + "  = " + pr(r))
            return r
        if not has(b, v):
            g = x
            if b == EC:
                if g == V(v):
                    say(ind + Dv(v) + "[e^" + v + "] = e^" + v)
                    return e
                say(ind + "Chain rule: d/d" + v + "[e^u] = u' e^u")
                say(ind + " u = " + pr(g))
                dg = nd(g, v, d + 1)
                r = simp(mul([dg, e]))
                say(ind + " = " + pr(r))
                return r
            say(ind + "d/d" + v + "[a^u] = a^u ln(a) u'")
            say(ind + " a = " + pr(b) + ", u = " + pr(g))
            dg = nd(g, v, d + 1)
            r = simp(mul([e, fn("ln", b), dg]))
            say(ind + " = " + pr(r))
            return r
        say(ind + "Variable power: use")
        say(ind + " y = e^(" + pr(x) + " ln(" + pr(b) + "))")
        r = der(e, v)
        say(ind + " = " + pr(r))
        return r
    # functions
    name = e[1]
    u = e[2]
    if u == V(v):
        r = simp(DERIV[name](u))
        say(ind + Dv(v) + "[" + pr(e) + "] = " + pr(r))
        return r
    outer = simp(DERIV[name](V("u")))
    say(ind + "Chain rule on " + pr(e) + ":")
    say(ind + " u = " + pr(u) + ", y = " + pr(fn(name, V("u"))))
    say(ind + " dy/du = " + pr(outer))
    du = nd(u, v, d + 1)
    r = simp(mul([DERIV[name](u), du]))
    say(ind + " dy/d" + v + " = " + pr(r))
    return r


def product(vs, v, d):
    ind = " " * d
    u = vs[0]
    w = vs[1] if len(vs) == 2 else ("*", vs[1:])
    say(ind + "Product rule: y = uv")
    say(ind + " u = " + pr(u))
    say(ind + " v = " + pr(w))
    say(ind + " u' :")
    du = nd(u, v, d + 1)
    say(ind + " v' :")
    dw = nd(w, v, d + 1)
    say(ind + " y' = uv' + vu'")
    say(ind + "  = (" + pr(u) + ")(" + pr(dw) + ") + (" + pr(w) + ")(" + pr(du) + ")")
    r = simp(add([mul([u, dw]), mul([w, du])]))
    say(ind + "  = " + pr(r))
    return r


def quotient(nums, dens, v, d):
    ind = " " * d
    u = ONE if not nums else (nums[0] if len(nums) == 1 else ("*", nums))
    w = dens[0] if len(dens) == 1 else simp(("*", dens))
    say(ind + "Quotient rule u/v:")
    say(ind + " u = " + pr(u))
    say(ind + " v = " + pr(w))
    say(ind + " u' :")
    du = nd(u, v, d + 1)
    say(ind + " v' :")
    dw = nd(w, v, d + 1)
    say(ind + " y'=(vu'-uv')/v^2")
    say(ind + "  = ((" + pr(w) + ")(" + pr(du) + ") - (" + pr(u) + ")(" + pr(dw) + "))")
    say(ind + "    / (" + pr(w) + ")^2")
    t1 = simp(mul([w, du]))
    t2 = simp(neg(mul([u, dw])))
    fo = cas.factor_out([t1, t2], v)
    if fo is None:
        top = tidy(simp(add([t1, t2])), v)
        say(ind + " numerator = " + pr(top))
        r = simp(mul([top, pw(w, N(-2))]))
    else:
        say(ind + " numerator: take out " + pr(fo[0]))
        say(ind + "  = " + pr(fo[0]) + " [" + pr(fo[1]) + "]")
        r = simp(mul([fo[0], fo[1], pw(w, N(-2))]))
        say(ind + " cancel with v^2 = " + pr(simp(pw(w, N(2)))))
    say(ind + "  y' = " + pr(r))
    return r


def check(e, r, v):
    # compare narrated answer with the engine numerically
    good = 0
    bad = 0
    dd = der(e, v)
    for x in (0.37, 1.3, 2.6, -0.8, -1.7, 3.3):
        a = val(r, v, x)
        b = val(dd, v, x)
        if a is None or b is None:
            continue
        if abs(a - b) <= 1e-6 * (1 + abs(b)):
            good += 1
        else:
            bad += 1
    if bad:
        say("WARNING: working check failed")
        say(" engine says: " + pr(dd))
        return dd
    return r


def vars_of(e, acc=None):
    if acc is None:
        acc = []
    t = e[0]
    if t == "v":
        if e[1] not in acc:
            acc.append(e[1])
    elif t in ("+", "*"):
        for a in e[1]:
            vars_of(a, acc)
    elif t == "^":
        vars_of(e[1], acc)
        vars_of(e[2], acc)
    elif t == "f":
        vars_of(e[2], acc)
    return acc


def pick_var(e):
    vs = vars_of(e)
    if len(vs) == 1:
        return vs[0]
    if "x" in vs or not vs:
        return "x"
    s = readln("Differentiate w.r.t. which\nletter? ").strip().lower()
    return s or vs[0]


def differentiate(e, v, label="y"):
    cas.MAINV[0] = v
    say(label + " = " + pr(e))
    r = nd(e, v, 0)
    r = check(e, r, v)
    poly = expandp(r, v) is not None
    bp = cas.bracket_pow(r)
    fo = None
    if r[0] == "+" and (bp or not poly):
        # take out common factors, as in a mark scheme answer
        fo = cas.factor_out(r[1], v)
        if fo is not None and fo[0][0] == "n":
            fo = None
    if fo is not None:
        t = simp(mul([fo[0], fo[1]]))
    else:
        t = r if (bp and poly) else tidy(r, v)
    t = cas.trig_tidy(t)
    say("")
    say("d" + label + "/d" + v + " = " + pr(r))
    if pr(t) != pr(r):
        say("  = " + pr(t))
        r = t
    try:
        n = cas.trig_simplest(r, v)
    except Exception:
        n = None
    if n is not None:
        say("Trig identities tidy it:")
        say(" (sin^2+cos^2=1, 1+tan^2=sec^2,")
        say("  sin2A=2sinAcosA, cos2A=c^2-s^2)")
        say("  = " + pr(n))
        r = n
    return r


def m_ref():
    for t in ["STANDARD RESULTS",
              "d/dx sin(kx) =\n k cos(kx)",
              "d/dx cos(kx) =\n -k sin(kx)",
              "d/dx tan(kx) =\n k sec^2(kx)",
              "d/dx sec x =\n sec x tan x",
              "d/dx cosec x =\n -cosec x cot x",
              "d/dx cot x =\n -cosec^2 x",
              "d/dx e^(kx) = ke^(kx)\nd/dx a^x = a^x ln a\nd/dx ln(f) = f'/f",
              "CHAIN: dy/dx =\n dy/du * du/dx",
              "PRODUCT: (uv)' =\n u v' + v u'",
              "QUOTIENT: (u/v)' =\n (v u' - u v')/v^2",
              "x = f(y): dy/dx =\n 1/(dx/dy)",
              "IDENTITIES:\nsin^2 + cos^2 = 1\n1 + tan^2 = sec^2\n1 + cot^2 = cosec^2",
              "sin2A = 2sinAcosA\ncos2A = cos^2A-sin^2A\n = 2cos^2A - 1\n = 1 - 2sin^2A",
              "Calculus in RADIANS"]:
        say(t)
    show()


def m_diff():
    e = get_expr("y = ")
    v = pick_var(e)
    cas.MAINV[0] = v
    e = simp(e)
    r = differentiate(e, v)
    show()
    k = choose("Next:", ["2nd derivative", "Value at a point"], True)
    if k == 1:
        say("Differentiate again:")
        r2 = differentiate(r, v, "(dy/d" + v + ")")
        say("d2y/d" + v + "2 = " + pr(r2))
        show()
    elif k == 2:
        a = get_val(v + " = ")
        say("At " + v + " = " + pr(a) + ":")
        try:
            say(" y = " + show_val(exact_at(e, v, a)))
            say(" dy/d" + v + " = " + show_val(exact_at(r, v, a)))
        except Exception:
            say(" undefined there")
        show()


def line_str(m, c):
    # y = mx + c, plus integer form ax + by + c = 0 when rational
    old = cas.MAINV[0]
    cas.MAINV[0] = "x"
    s = "y = " + pr(simp(add([mul([m, V("x")]), c])))
    cas.MAINV[0] = old
    if m[0] == "n" and c[0] == "n":
        mq, cq = m[1], c[1]
        L = mq.d * cq.d // cas.gcd(mq.d, cq.d)
        A = mq.times(L)
        C = cq.times(L)
        # A x - L y + C = 0
        a, b, cc = A.n, -L, C.n
        if a < 0 or (a == 0 and b < 0):
            a, b, cc = -a, -b, -cc
        g = cas.gcd(cas.gcd(a, b), cc)
        if g > 1:
            a //= g
            b //= g
            cc //= g
        t = ""
        for co, nm in ((a, "x"), (b, "y"), (cc, "")):
            if co == 0:
                continue
            sgn = " - " if co < 0 else (" + " if t else "")
            if t == "" and co < 0:
                sgn = "-"
            mag = abs(co)
            t += sgn + (str(mag) if (mag != 1 or nm == "") else "") + nm
        s += "\n  or " + t + " = 0"
    return s


def br(e):
    s = pr(e)
    if e[0] == "+" or s.startswith("-") or "/" in s:
        return "(" + s + ")"
    return s


def m_tangent():
    e = get_expr("y = ")
    v = "x"
    cas.MAINV[0] = v
    a = get_val("at x = ")
    r = differentiate(e, v)
    try:
        y1 = exact_at(e, v, a)
        m = exact_at(r, v, a)
    except Exception:
        say("Undefined at that x")
        show()
        return
    say("")
    say("At x = " + pr(a) + ":")
    say(" y = " + show_val(y1))
    say(" gradient m = " + show_val(m))
    say("Tangent: y - y1 = m(x - x1)")
    say(" y - " + br(y1) + " = " + br(m) + "(x - " + br(a) + ")")
    c = simp(add([y1, neg(mul([m, a]))]))
    for ln in line_str(m, c).split("\n"):
        say(" " + ln)
    if isq(m, 0):
        say("Normal: vertical line")
        say(" x = " + pr(a))
    else:
        mn = simp(neg(pw(m, N(-1))))
        say("Normal gradient = -1/m")
        say(" = " + show_val(mn))
        cn = simp(add([y1, neg(mul([mn, a]))]))
        say("Normal:")
        for ln in line_str(mn, cn).split("\n"):
            say(" " + ln)
    show()


def m_stationary():
    e = get_expr("y = ")
    v = "x"
    cas.MAINV[0] = v
    r = differentiate(e, v)
    show()
    say("Second derivative:")
    r2 = differentiate(r, v, "(dy/dx)")
    say("d2y/dx2 = " + pr(r2))
    show()
    say("Solve dy/dx = 0")
    say(" " + pr(r) + " = 0")
    try:
        from ALEVEL import pfrac
    except ImportError:
        import pfrac
    pl = pfrac.plist(r, v)
    roots = None
    if pl is not None and pfrac.pdeg(pl) >= 1:
        roots = pfrac.solve_poly(pl, v, say)
    if roots is None:
        say(" (search " + fmt(LO) + " < x < " + fmt(HI) + ")")
        roots = nroots(lambda x: val(r, v, x), LO, HI)
    if not roots:
        say("No stationary points in this range.")
    pts = []
    for x in roots:
        xn = nice(x, r, v)
        xs = pr(xn) if xn is not None else fmt(x)
        try:
            yn = exact_at(e, v, xn) if xn is not None else None
            ys = show_val(yn) if yn is not None else fmt(ev(e, {v: x}))
        except Exception:
            ys = "undefined"
        say("x = " + xs + ": y = " + ys)
        s2 = val(r2, v, x)
        if s2 is None:
            say(" d2y/dx2 undefined")
            continue
        say(" d2y/dx2 = " + fmt(s2))
        if s2 > 1e-9:
            say("  > 0 -> MINIMUM")
        elif s2 < -1e-9:
            say("  < 0 -> MAXIMUM")
        else:
            say("  = 0 -> test gradient either side:")
            hh = 1e-3 * (1 + abs(x))
            gl = val(r, v, x - hh)
            gr = val(r, v, x + hh)
            if gl is not None and gr is not None:
                say("  left " + fmt(gl, 3) + ", right " + fmt(gr, 3))
                if gl < 0 and gr > 0:
                    say("  - then + -> MINIMUM")
                elif gl > 0 and gr < 0:
                    say("  + then - -> MAXIMUM")
                else:
                    say("  same sign -> POINT OF")
                    say("  INFLECTION (stationary)")
        pts.append(x)
    # increasing / decreasing
    edges = [min([LO] + [x - 1 for x in roots])] + roots + [max([HI] + [x + 1 for x in roots])]
    say("")
    say("Sign of dy/dx between:")
    for i in range(len(edges) - 1):
        a, b = edges[i], edges[i + 1]
        g = val(r, v, (a + b) / 2)
        if g is None:
            continue
        tag = "increasing" if g > 0 else ("decreasing" if g < 0 else "flat")
        say(" " + fmt(a, 4) + " < x < " + fmt(b, 4) + ": " + tag)
    # inflection points
    ip = []
    p2 = pfrac.plist(r2, v)
    r2s = pfrac.solve_poly(p2, v, lambda t: None) if (p2 and pfrac.pdeg(p2) >= 1) else None
    if r2s is None:
        r2s = nroots(lambda x: val(r2, v, x), LO, HI)
    for x in r2s:
        hh = 1e-3 * (1 + abs(x))
        a = val(r2, v, x - hh)
        b = val(r2, v, x + hh)
        if a is not None and b is not None and a * b < 0:
            ip.append(x)
    if ip:
        say("d2y/dx2 = 0 and changes")
        say("sign (points of inflection):")
        for x in ip:
            xn = nice(x, r2, v)
            say(" x = " + (pr(xn) if xn is not None else fmt(x)))
    show()


# ---------------- implicit ----------------

DY = ("v", "dy/dx")


def idiff(e):
    # d/dx of e(x, y) as (A, B) meaning A + B dy/dx
    t = e[0]
    if t == "n" or t == "c":
        return ZERO, ZERO
    if t == "v":
        if e[1] == "x":
            return ONE, ZERO
        if e[1] == "y":
            return ZERO, ONE
        return ZERO, ZERO
    if t == "+":
        A = []
        B = []
        for a in e[1]:
            p, q = idiff(a)
            A.append(p)
            B.append(q)
        return simp(add(A)), simp(add(B))
    if t == "*":
        fs = e[1]
        A = []
        B = []
        for i in range(len(fs)):
            p, q = idiff(fs[i])
            o = fs[:i] + fs[i + 1:]
            A.append(mul(o + [p]))
            B.append(mul(o + [q]))
        return simp(add(A)), simp(add(B))
    if t == "^":
        b, x = e[1], e[2]
        if x[0] in ("n", "c") or not (has(x, "x") or has(x, "y")):
            p, q = idiff(b)
            k = mul([x, pw(b, add([x, N(-1)]))])
            return simp(mul([k, p])), simp(mul([k, q]))
        if not (has(b, "x") or has(b, "y")):
            p, q = idiff(x)
            k = mul([e, fn("ln", b)])
            return simp(mul([k, p])), simp(mul([k, q]))
        raise ValueError("variable power")
    p, q = idiff(e[2])
    k = DERIV[e[1]](e[2])
    return simp(mul([k, p])), simp(mul([k, q]))


def ab_str(A, B):
    return pr(simp(add([A, mul([B, DY])])))


def m_implicit():
    echo("Equation in x and y,")
    echo("e.g. x^2+3xy+y^2=11")
    while True:
        s = readln("> ").strip()
        if "=" not in s:
            echo("Include the = sign")
            continue
        try:
            L, R = s.split("=", 1)
            Le = simp(parse(L))
            Re = simp(parse(R))
            break
        except Exception as ex:
            echo("Can't read: " + str(ex))
    cas.MAINV[0] = "x"
    say(pr(Le) + " = " + pr(Re))
    say("Differentiate both sides w.r.t. x. For y terms use the chain rule: d/dx[f(y)]")
    say(" = f'(y) dy/dx")
    try:
        sides = []
        for side in (Le, Re):
            ts = side[1] if side[0] == "+" else [side]
            At = []
            Bt = []
            for t in ts:
                a, b = idiff(t)
                if has(t, "x") and has(t, "y"):
                    say(" " + pr(t) + ": product rule")
                say(" d/dx[" + pr(t) + "] = " + ab_str(a, b))
                At.append(a)
                Bt.append(b)
            sides.append((simp(add(At)), simp(add(Bt))))
    except Exception:
        say("Can't do this one (variable powers like x^y)")
        show()
        return
    (A1, B1), (A2, B2) = sides
    say("So:")
    say(" " + ab_str(A1, B1) + " = " + ab_str(A2, B2))
    say("dy/dx terms on one side:")
    Bc = simp(add([B1, neg(B2)]))
    Ac = simp(add([A2, neg(A1)]))
    say(" (" + pr(Bc) + ") dy/dx = " + pr(Ac))
    if isq(Bc, 0):
        say("No dy/dx terms - check")
        show()
        return
    r = simp(mul([Ac, pw(Bc, N(-1))]))
    say("dy/dx = " + pr(r))
    show()
    while True:
        k = choose("Next:", ["Gradient at (x, y)", "Tangent & normal"],
                   True)
        if k == 0:
            return
        x0 = get_val("x = ")
        y0 = get_val("y = ")
        try:
            chk = simp(add([subst(subst(Le, "x", x0), "y", y0),
                            neg(subst(subst(Re, "x", x0), "y", y0))]))
            okp = abs(ev(chk, {})) < 1e-9
        except Exception:
            okp = True
        if not okp:
            say("Note: that point is NOT on the curve - check it.")
        try:
            m = simp(subst(subst(r, "x", x0), "y", y0))
        except Exception:
            say("Gradient undefined there")
            say("(vertical tangent?)")
            show()
            continue
        say("At (" + pr(x0) + ", " + pr(y0) + "):")
        say(" dy/dx = " + show_val(m))
        if k == 2:
            c = simp(add([y0, neg(mul([m, x0]))]))
            say("Tangent:")
            for ln in line_str(m, c).split("\n"):
                say(" " + ln)
            if isq(m, 0):
                say("Normal: x = " + pr(x0))
            else:
                mn = simp(neg(pw(m, N(-1))))
                cn = simp(add([y0, neg(mul([mn, x0]))]))
                say("Normal (m = " + pr(mn) + "):")
                for ln in line_str(mn, cn).split("\n"):
                    say(" " + ln)
        show()


# ---------------- parametric ----------------

def m_param():
    echo("Use t as the parameter")
    xe = get_expr("x = ")
    ye = get_expr("y = ")
    cas.MAINV[0] = "t"
    xe = simp(xe)
    ye = simp(ye)
    say("x = " + pr(xe) + ", y = " + pr(ye))
    say("dx/dt:")
    dx = check(xe, nd(xe, "t", 1), "t")
    dx = tidy(dx, "t")
    say(" dx/dt = " + pr(dx))
    say("dy/dt:")
    dy = check(ye, nd(ye, "t", 1), "t")
    dy = tidy(dy, "t")
    say(" dy/dt = " + pr(dy))
    say("dy/dx = (dy/dt)/(dx/dt)")
    r = simp(mul([dy, pw(dx, N(-1))]))
    say(" = " + pr(r))
    rt = cas.trig_tidy(r)
    if pr(rt) != pr(r):
        say(" = " + pr(rt))
        r = rt
    show()
    while True:
        k = choose("Next:", ["At a value of t", "Stationary points"], True)
        if k == 0:
            return
        if k == 1:
            t0 = get_val("t = ")
            try:
                x0 = exact_at(xe, "t", t0)
                y0 = exact_at(ye, "t", t0)
                say("Point: (" + show_val(x0) + ", " + show_val(y0) + ")")
                m = exact_at(r, "t", t0)
                say("Gradient = " + show_val(m))
                c = simp(add([y0, neg(mul([m, x0]))]))
                say("Tangent:")
                for ln in line_str(m, c).split("\n"):
                    say(" " + ln)
                if not isq(m, 0):
                    mn = simp(neg(pw(m, N(-1))))
                    cn = simp(add([y0, neg(mul([mn, x0]))]))
                    say("Normal (m = " + pr(mn) + "):")
                    for ln in line_str(mn, cn).split("\n"):
                        say(" " + ln)
            except Exception:
                say("Undefined at that t")
                say("(dx/dt = 0: vertical)")
        else:
            say("dy/dt = 0: " + pr(dy) + " = 0")
            rs = nroots(lambda t: val(dy, "t", t), LO, HI)
            if not rs:
                say(" none in range")
            for t in rs:
                tn = nice(t, dy, "t")
                say(" t = " + (pr(tn) if tn is not None else fmt(t)) +
                    ": (" + fmt(ev(xe, {"t": t})) + ", " + fmt(ev(ye, {"t": t})) + ")")
        show()


# ---------------- first principles ----------------

def bterm(c, i, j):
    s = ""
    if c.eq(1) and (i or j):
        s = ""
    elif c.eq(-1) and (i or j):
        s = "-"
    else:
        s = str(c)
    if i:
        s += "x" + ("" if i == 1 else "^" + str(i))
    if j:
        s += "h" + ("" if j == 1 else "^" + str(j))
    return s


def bpoly(dct):
    ks = sorted(dct.keys(), key=lambda k: (-(k[0] + k[1]), -k[0]))
    s = ""
    for k in ks:
        c = dct[k]
        if c.zero():
            continue
        t = bterm(c, k[0], k[1])
        if s == "":
            s = t
        elif t.startswith("-"):
            s += " - " + t[1:]
        else:
            s += " + " + t
    return s or "0"


def m_first():
    echo("First principles: polynomial")
    e = get_expr("f(x) = ")
    p = expandp(e, "x")
    ok = p is not None
    if ok:
        for k in p:
            if k[1] != 1 or k[0] < 0 or k[0] > 8:
                ok = False
    if not ok:
        echo("Needs a polynomial with whole powers 0-8")
        return
    cas.MAINV[0] = "x"
    say("f(x) = " + pr(pnode(p, "x")))
    say("f'(x) = lim h->0 of")
    say(" [f(x+h) - f(x)]/h")
    parts = []
    for k in sorted(p.keys(), key=lambda k: -k[0]):
        n = k[0]
        c = p[k]
        if n == 0:
            parts.append(str(c))
        else:
            parts.append(("" if c.eq(1) else str(c)) + "(x+h)" + ("" if n == 1 else "^" + str(n)))
    fx = ""
    for s_ in parts:
        if fx == "":
            fx = s_
        elif s_.startswith("-"):
            fx += " - " + s_[1:]
        else:
            fx += " + " + s_
    say("f(x+h) = " + fx)
    big = {}
    for k in p:
        n = k[0]
        c = p[k]
        C = 1
        for j in range(n + 1):
            key = (n - j, j)
            big[key] = (big[key] + c.times(C)) if key in big else c.times(C)
            C = C * (n - j) // (j + 1)
    say(" = " + bpoly(big))
    diff1 = {}
    for key in big:
        if key[1] > 0:
            diff1[key] = big[key]
    say("f(x+h) - f(x) = " + bpoly(diff1))
    divd = {}
    for key in diff1:
        divd[(key[0], key[1] - 1)] = diff1[key]
    say("Divide by h:")
    say(" " + bpoly(divd))
    say("As h -> 0, terms with h -> 0:")
    lim = {}
    for key in divd:
        if key[1] == 0:
            lim[key] = divd[key]
    say("f'(x) = " + bpoly(lim))
    show()


# ---------------- connected rates ----------------

def bpr(e):
    # bracket anything that isn't a plain whole number
    s = pr(e)
    return s if (e[0] == "n" and e[1].isint() and not e[1].neg()) else "(" + s + ")"


def m_rates():
    echo("Connected rates of change")
    echo("e.g. V = 4/3 pi r^3")
    dep = readln("Name of quantity (e.g. V): ").strip() or "y"
    ind = readln("Variable it depends on (e.g. r): ").strip().lower() or "x"
    e = get_expr(dep + " = ")
    cas.MAINV[0] = ind
    e = simp(e)
    k = choose("You know:", ["d" + ind + "/dt, find d" + dep + "/dt",
                             "d" + dep + "/dt, find d" + ind + "/dt"])
    rate = get_val("Known rate = ")
    a = get_val(ind + " = ")
    r = differentiate(e, ind, dep)
    try:
        m = exact_at(r, ind, a)
    except Exception:
        say("Undefined at that value")
        show()
        return
    say("At " + ind + " = " + pr(a) + ": d" + dep + "/d" + ind + " = " + show_val(m))
    say("Chain rule:")
    if k == 1:
        say(" d" + dep + "/dt = d" + dep + "/d" + ind + " * d" + ind + "/dt")
        res = simp(mul([m, rate]))
        say("  = " + bpr(m) + " * " + bpr(rate))
        say("  = " + show_val(res))
    else:
        say(" d" + ind + "/dt = d" + dep + "/dt / (d" + dep + "/d" + ind + ")")
        if isq(m, 0):
            say(" d" + dep + "/d" + ind + " = 0: undefined")
        else:
            res = simp(mul([rate, pw(m, N(-1))]))
            say("  = " + bpr(rate) + " / " + bpr(m))
            say("  = " + show_val(res))
    show()


def set_range():
    global LO, HI
    LO = kit.num("search from x = ")
    HI = kit.num("to x = ")
    if HI < LO:
        LO, HI = HI, LO


def main():
    kit.menu("== DIFFERENTIATION ==", [("Differentiate", m_diff),
                                       ("Tangent & normal", m_tangent),
                                       ("Stationary points", m_stationary),
                                       ("Implicit", m_implicit),
                                       ("Parametric", m_param),
                                       ("First principles", m_first),
                                       ("Connected rates", m_rates),
                                       ("Rules + trig list", m_ref)],
             lambda: [("Search x " + fmt(LO) + " to " + fmt(HI), set_range)])


kit.start(main)   # menu.py and test.py start tools themselves
