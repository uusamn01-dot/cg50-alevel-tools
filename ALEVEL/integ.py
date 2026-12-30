# integ.py - integration with full working (fx-CG50)
# Needs cas.py and pfrac.py in the same folder. A level Year 1 + 2.
# Methods: power rule, standard results, reverse chain rule,
# f'(x)/f(x), trig identities, partial fractions, by parts,
# substitution, definite integrals, areas, trapezium rule, DEs.
# Every answer is checked by differentiating it numerically.

try:
    from ALEVEL import kit
    from ALEVEL import cas
    from ALEVEL import pfrac
    from ALEVEL.cas import (say, show, choose, simp, parse, pr, der, has, tidy, expandp, pnode, split_coef, s_pow, s_mul, N, V, Q, ZERO, ONE, EC, PI, add, mul, pw, fn, neg, get_expr, get_val, ev, exact_at, show_val, nroots, nice, val, fmt, subst, isq, same, frac_of)
    from ALEVEL.kit import echo, readln
except ImportError:
    import kit
    import cas
    import pfrac
    from cas import (say, show, choose, simp, parse, pr, der, has, tidy,
                     expandp, pnode, split_coef, s_pow, s_mul, N, V, Q, ZERO,
                     ONE, EC, PI, add, mul, pw, fn, neg, get_expr, get_val, ev,
                     exact_at, show_val, nroots, nice, val, fmt, subst, isq,
                     same, frac_of)
    from kit import echo, readln

LO = -10.0
HI = 10.0
DEPTH = [0]


def lin(u, v):
    # u = a v + b ?  -> (a, b) as Q, else None
    p = expandp(u, v)
    if p is None:
        return None
    for k in p:
        if k not in ((0, 1), (1, 1)):
            return None
    if (1, 1) not in p:
        return None
    return p[(1, 1)], p.get((0, 1), Q(0))


def sample_ratio(a, b, v):
    # is a/b constant? returns Q or None
    rs = []
    for x in (0.31, 0.77, 1.21, 1.93, 2.47, -0.6, -1.37, 2.9):
        p = val(a, v, x)
        q = val(b, v, x)
        if p is None or q is None or abs(q) < 1e-12:
            continue
        rs.append(p / q)
    if len(rs) < 3:
        return None
    for r in rs:
        if abs(r - rs[0]) > 1e-7 * (1 + abs(rs[0])):
            return None
    k = frac_of(rs[0], 1000)
    if abs(k.f() - rs[0]) > 1e-7 * (1 + abs(rs[0])):
        return None
    return k


def check(F, f, v):
    # numerical check: dF/dv == f at several points
    good = 0
    for x in (0.37, 0.71, 1.3, 1.9, 2.6, -0.8, -1.7, 3.3, 0.53):
        h = 1e-4 * (1 + abs(x))
        a = val(F, v, x + h)
        b = val(F, v, x - h)
        a2 = val(F, v, x + h / 2)
        b2 = val(F, v, x - h / 2)
        c = val(f, v, x)
        if a is None or b is None or c is None or a2 is None or b2 is None:
            continue
        d1 = (a - b) / (2 * h)
        d = (a2 - b2) / h
        if abs(d1 - d) > 1e-4 * (1 + abs(d)):
            continue  # too close to a pole to judge
        if abs(d - c) > 1e-4 * (1 + abs(c)):
            return False
        good += 1
    return good >= 3


# ------------------------------------------------------------------
# main narrated integrator: returns antiderivative node or None

def ig(e, v, d=0):
    DEPTH[0] += 1
    try:
        if DEPTH[0] > 14:
            return None
        return ig0(simp(e), v, d)
    finally:
        DEPTH[0] -= 1


def ig0(e, v, d):
    ind = " " * d
    if not has(e, v):
        r = simp(mul([e, V(v)]))
        say(ind + "int " + pr(e) + " d" + v + " = " + pr(r))
        return r
    # standard forms with a linear inside come first: (3x+1)^5 etc.
    r = try_quiet(standard, e, v, d)
    if r is not None:
        return r
    p = expandp(e, v)
    if p is not None:
        pe = pnode(p, v)
        if pr(pe) != pr(e):
            say(ind + "Expand/split: " + pr(pe))
        return power_terms(p, v, d)
    if e[0] == "+":
        say(ind + "Term by term:")
        rs = []
        for t in e[1]:
            r = ig(t, v, d + 1)
            if r is None:
                return None
            rs.append(r)
        return simp(add(rs))
    if e[0] == "*":
        consts = [f for f in e[1] if not has(f, v)]
        if consts:
            K = simp(mul(consts))
            vs = [f for f in e[1] if has(f, v)]
            inner = vs[0] if len(vs) == 1 else ("*", vs)
            say(ind + "Constant " + pr(K) + " out:")
            r = ig(inner, v, d)
            if r is None:
                return None
            res = simp(mul([K, r]))
            ks_ = pr(K)
            say(ind + "times " + (ks_ if not ks_.startswith("-") else "(" + ks_ + ")") + ": " + pr(res))
            return res
    for meth in (trig_ident, trig_prod, recog, rational, linsub, parts,
                 trig_pow, arctan):
        r = try_quiet(meth, e, v, d)
        if r is not None:
            return r
    return None


def try_quiet(meth, e, v, d):
    mark = len(cas.OUT)
    try:
        r = meth(e, v, d)
    except (ZeroDivisionError, ValueError, KeyError):
        r = None
    if r is None:
        del cas.OUT[mark:]
    return r


def power_terms(p, v, d):
    ind = " " * d
    ts = []
    keys = sorted(p.keys(), key=lambda k: -Q(k[0], k[1]).f())
    if len(keys) > 1:
        say(ind + "Power rule:")
    for k in keys:
        n = Q(k[0], k[1])
        c = p[k]
        term = simp(mul([N(c), pw(V(v), N(n))]))
        if n.eq(-1):
            r = simp(mul([N(c), fn("lnabs", V(v))]))
            say(ind + " int " + pr(term) + " = " + pr(r) + "  (1/" + v + " -> ln|" + v + "|)")
        elif n.zero():
            r = simp(mul([N(c), V(v)]))
            say(ind + " int " + pr(term) + " = " + pr(r))
        else:
            m = n + Q(1)
            r = simp(mul([N(c.over(m)), pw(V(v), N(m))]))
            ms = str(m) if m.isint() and not m.neg() else "(" + str(m) + ")"
            cs = "" if c.eq(1) else ("-" if c.eq(-1) else "(" + str(c) + ")")
            raw = cs + v + "^" + ms + "/" + ms
            say(ind + " int " + pr(term) + " = " + raw + ("" if raw == pr(r) else " = " + pr(r)))
        ts.append(r)
    return simp(add(ts))


# ---------------- standard results with linear inside ----------------

def standard(e, v, d):
    ind = " " * d
    t = e[0]
    if t == "^" and e[1][0] == "f" and isq(e[2], 2) and e[1][1] in ("sec", "cosec"):
        b = e[1]
        u = b[2]
        L = lin(u, v)
        if L is None:
            return None
        a = L[0]
        if b[1] == "sec":
            r = simp(mul([N(Q(1).over(a)), fn("tan", u)]))
            say(ind + "int sec^2(u) = tan(u)" + ("" if a.eq(1) else ", then /" + str(a)))
        else:
            r = simp(mul([N(Q(-1).over(a)), fn("cot", u)]))
            say(ind + "int cosec^2(u) = -cot(u)" + ("" if a.eq(1) else ", then /" + str(a)))
        say(ind + " = " + pr(r))
        return r
    if t == "^":
        b, x = e[1], e[2]
        if has(b, v) and not has(x, v) and x[0] == "n":
            L = lin(b, v)
            if L is None or b[0] != "+":
                return None
            a = L[0]
            n = x[1]
            if n.eq(-1):
                r = simp(mul([N(Q(1).over(a)), fn("lnabs", b)]))
                say(ind + "int 1/(ax+b) = ln|ax+b|/a, a=" + str(a))
                say(ind + " = " + pr(r))
                return r
            m = n + Q(1)
            r = simp(mul([N(Q(1).over(a.times(m))), pw(b, N(m))]))
            say(ind + "Reverse chain rule:")
            say(ind + " int (ax+b)^n = (ax+b)^(n+1)/(a(n+1))")
            say(ind + " a=" + str(a) + ", n+1=" + str(m))
            say(ind + " = " + pr(r))
            return r
        if b == EC:
            L = lin(x, v)
            if L is None:
                return None
            a = L[0]
            r = simp(mul([N(Q(1).over(a)), e]))
            if a.eq(1):
                say(ind + "int " + pr(e) + " = " + pr(r))
            else:
                say(ind + "int e^(ax+b) = e^(ax+b)/a, a=" + str(a))
                say(ind + " = " + pr(r))
            return r
        if b[0] == "n" and not has(b, v):
            L = lin(x, v)
            if L is None:
                return None
            a = L[0]
            r = simp(mul([N(Q(1).over(a)), e, pw(fn("ln", b), N(-1))]))
            say(ind + "int k^u = k^u/ln(k) (/a)")
            say(ind + " = " + pr(r))
            return r
        if b[0] == "f" and x[0] == "n" and x[1].eq(2):
            u = b[2]
            L = lin(u, v)
            if L is None:
                return None
            a = L[0]
            if b[1] == "sec":
                r = simp(mul([N(Q(1).over(a)), fn("tan", u)]))
                say(ind + "int sec^2(u) = tan(u) (/a)")
                say(ind + " = " + pr(r))
                return r
            if b[1] == "cosec":
                r = simp(mul([N(Q(-1).over(a)), fn("cot", u)]))
                say(ind + "int cosec^2(u) = -cot(u) (/a)")
                say(ind + " = " + pr(r))
                return r
        return None
    if t == "f":
        u = e[2]
        L = lin(u, v)
        if L is None:
            return None
        a = L[0]
        k = Q(1).over(a)
        nm = e[1]
        if nm == "sin":
            r = simp(mul([N(k.negate()), fn("cos", u)]))
            rule = "int sin(u) = -cos(u)"
        elif nm == "cos":
            r = simp(mul([N(k), fn("sin", u)]))
            rule = "int cos(u) = sin(u)"
        elif nm == "tan":
            r = simp(mul([N(k), fn("lnabs", fn("sec", u))]))
            rule = "int tan(u) = ln|sec(u)|"
        elif nm == "cot":
            r = simp(mul([N(k), fn("lnabs", fn("sin", u))]))
            rule = "int cot(u) = ln|sin(u)|"
        elif nm == "sec":
            r = simp(mul([N(k), fn("lnabs", add([fn("sec", u), fn("tan", u)]))]))
            rule = "int sec(u) = ln|sec u + tan u|"
        elif nm == "cosec":
            r = simp(mul([N(k.negate()), fn("lnabs", add([fn("cosec", u), fn("cot", u)]))]))
            rule = "int cosec u = -ln|cosec u + cot u|"
        else:
            return None
        if u == V(v):
            say(ind + rule.replace("(u)", "(" + v + ")").replace(" u", " " + v))
        else:
            say(ind + rule + ", u = " + pr(u))
            if not a.eq(1):
                say(ind + " /" + str(a) + " (reverse chain)")
        say(ind + " = " + pr(r))
        return r
    if t == "*" and len(e[1]) == 2:
        f1, f2 = e[1]
        for (p_, q_, out, sg) in (("sec", "tan", "sec", 1), ("cosec", "cot", "cosec", -1)):
            if f1[0] == "f" and f2[0] == "f" and same(f1[2], f2[2]):
                names = (f1[1], f2[1])
                if names == (p_, q_) or names == (q_, p_):
                    u = f1[2]
                    L = lin(u, v)
                    if L is None:
                        return None
                    r = simp(mul([N(Q(sg).over(L[0])), fn(out, u)]))
                    say(ind + "int " + p_ + "(u)" + q_ + "(u) = " + ("" if sg > 0 else "-") + out + "(u)")
                    say(ind + " = " + pr(r))
                    return r
    return None


# ---------------- trig identities ----------------

def trig_ident(e, v, d):
    ind = " " * d
    if e[0] == "^" and e[1][0] == "f" and isq(e[2], 2):
        nm = e[1][1]
        u = e[1][2]
        if lin(u, v) is None:
            return None
        u2 = simp(mul([N(2), u]))
        if nm == "sin":
            new = simp(add([N(Q(1, 2)), mul([N(Q(-1, 2)), fn("cos", u2)])]))
            say(ind + "Identity: sin^2(u) = (1 - cos(2u))/2")
        elif nm == "cos":
            new = simp(add([N(Q(1, 2)), mul([N(Q(1, 2)), fn("cos", u2)])]))
            say(ind + "Identity: cos^2(u) = (1 + cos(2u))/2")
        elif nm == "tan":
            new = simp(add([pw(fn("sec", u), N(2)), N(-1)]))
            say(ind + "Identity: tan^2(u) = sec^2(u) - 1")
        elif nm == "cot":
            new = simp(add([pw(fn("cosec", u), N(2)), N(-1)]))
            say(ind + "Identity: cot^2(u) = cosec^2(u) - 1")
        else:
            return None
        say(ind + " so integrand = " + pr(new))
        return ig(new, v, d)
    if e[0] == "*":
        c, r = split_coef(e)
        fs = r[1] if r[0] == "*" else [r]
        for f in fs:
            if (f[0] == "^" and f[1][0] == "f" and isq(f[2], 2) and
                    f[1][1] in ("sin", "cos", "tan") and lin(f[1][2], v) is not None):
                others = [g for g in fs if g is not f]
                if not is_poly(simp(mul(others)), v):
                    break
                u = f[1][2]
                u2 = simp(mul([N(2), u]))
                nm = f[1][1]
                if nm == "sin":
                    ts = [N(Q(1, 2)), mul([N(Q(-1, 2)), fn("cos", u2)])]
                    say(ind + "Identity: sin^2(u) = (1 - cos(2u))/2")
                elif nm == "cos":
                    ts = [N(Q(1, 2)), mul([N(Q(1, 2)), fn("cos", u2)])]
                    say(ind + "Identity: cos^2(u) = (1 + cos(2u))/2")
                else:
                    ts = [pw(fn("sec", u), N(2)), N(-1)]
                    say(ind + "Identity: tan^2(u) = sec^2(u) - 1")
                new = simp(add([mul([N(c)] + others + [t]) for t in ts]))
                say(ind + " so integrand = " + pr(new))
                return ig(new, v, d)
        if len(fs) == 2 and fs[0][0] == "f" and fs[1][0] == "f":
            names = (fs[0][1], fs[1][1])
            if (names == ("sin", "cos") or names == ("cos", "sin")) and same(fs[0][2], fs[1][2]):
                u = fs[0][2]
                new = simp(mul([N(c.times(Q(1, 2))), fn("sin", simp(mul([N(2), u])))]))
                say(ind + "Identity: sin(u)cos(u) = sin(2u)/2")
                say(ind + " so integrand = " + pr(new))
                return ig(new, v, d)
    return None


def trig_prod(e, v, d):
    # sin(A)cos(B) etc. with different A, B: compound angle formulae
    ind = " " * d
    c, r = split_coef(e)
    fs = r[1] if r[0] == "*" else [r]
    if len(fs) != 2 or fs[0][0] != "f" or fs[1][0] != "f":
        return None
    f1, f2 = fs
    if f1[1] == "cos" and f2[1] == "sin":
        f1, f2 = f2, f1
    n1, n2 = f1[1], f2[1]
    if n1 not in ("sin", "cos") or n2 not in ("sin", "cos"):
        return None
    A, B = f1[2], f2[2]
    if lin(A, v) is None or lin(B, v) is None or same(A, B):
        return None
    S = simp(add([A, B]))
    D = simp(add([A, neg(B)]))
    sg = 1
    if lin(D, v)[0].neg():
        D = simp(add([B, neg(A)]))
        sg = -1
    h = N(c.times(Q(1, 2)))
    if n1 == "sin" and n2 == "cos":
        say(ind + "sin A cos B = (sin(A+B) + sin(A-B))/2")
        new = mul([h, add([fn("sin", S), mul([N(sg), fn("sin", D)])])])
    elif n1 == "cos":
        say(ind + "cos A cos B = (cos(A+B) + cos(A-B))/2")
        new = mul([h, add([fn("cos", S), fn("cos", D)])])
    else:
        say(ind + "sin A sin B = (cos(A-B) - cos(A+B))/2")
        new = mul([h, add([fn("cos", D), neg(fn("cos", S))])])
    say(ind + " (from the compound angle formulae)")
    new = simp(new)
    say(ind + " so integrand = " + pr(new))
    return ig(new, v, d)


def linsub(e, v, d):
    # x sqrt(x + 1), x/(2x + 1)^3 ...: substitute u = ax + b
    ind = " " * d
    c, r = split_coef(e)
    fs = r[1] if r[0] == "*" else [r]
    hit = None
    for f in fs:
        if (f[0] == "^" and f[2][0] == "n" and f[1][0] == "+" and
                lin(f[1], v) is not None and
                not (f[2][1].isint() and not f[2][1].neg())):
            if hit is not None:
                return None
            hit = f
    if hit is None:
        return None
    others = [f for f in fs if f is not hit]
    rest = simp(mul([N(c)] + others))
    if not is_poly(rest, v):
        return None
    g, k = hit[1], hit[2][1]
    a, b = lin(g, v)
    xs = simp(mul([N(Q(1).over(a)), add([V("u"), N(b.negate())])]))
    say(ind + "Substitute u = " + pr(g) + ":")
    say(ind + " " + v + " = " + pr(xs) + ", d" + v + " = " + ("du" if a.eq(1) else "du/" + str(a)))
    old = cas.MAINV[0]
    cas.MAINV[0] = "u"
    try:
        new = simp(mul([N(Q(1).over(a)), subst(rest, v, xs), pw(V("u"), N(k))]))
        p = expandp(new, "u")
        if p is None:
            return None
        say(ind + " integrand = " + pr(pnode(p, "u")))
        F = power_terms(p, "u", d + 1)
    finally:
        cas.MAINV[0] = old
    res = simp(subst(F, "u", g))
    say(ind + "Put u = " + pr(g) + " back:")
    say(ind + " = " + pr(res))
    return res


def arctan(e, v, d):
    # k/(ax^2 + bx + c) with no real roots: beyond A level (Further
    # Maths), shown for completeness
    ind = " " * d
    c, r = split_coef(e)
    if not (r[0] == "^" and isq(r[2], -1)):
        return None
    p = expandp(r[1], v)
    if p is None or (2, 1) not in p:
        return None
    for key in p:
        if key not in ((2, 1), (1, 1), (0, 1)):
            return None
    a, b, cc = p[(2, 1)], p.get((1, 1), Q(0)), p.get((0, 1), Q(0))
    h = b.over(a.times(2))
    k2 = cc.over(a) - h.times(h)
    if a.neg() or k2.neg() or k2.zero():
        return None
    X = simp(add([V(v), N(h)]))
    if not h.zero():
        say(ind + "Complete the square:")
        say(ind + " " + pr(r[1]) + " = " + ("" if a.eq(1) else str(a)) +
            "((" + pr(X) + ")^2 + " + str(k2) + ")")
    k = pw(N(k2), N(Q(1, 2)))
    res = simp(mul([N(c.over(a)), pw(k, N(-1)), fn("atan", mul([X, pw(k, N(-1))]))]))
    say(ind + "Standard result (Further Maths):")
    say(ind + " int 1/(u^2 + k^2) = (1/k) tan^-1(u/k)")
    say(ind + " u = " + pr(X) + ", k^2 = " + str(k2))
    say(ind + " = " + pr(res))
    return res


def trig_pow(e, v, d):
    # sin^m(u) cos^n(u): odd power -> keep one factor and use
    # sin^2 + cos^2 = 1; all even -> double angle formulae
    ind = " " * d
    c, r = split_coef(e)
    fs = r[1] if r[0] == "*" else [r]
    u = None
    m = 0
    n = 0
    for f in fs:
        if f[0] == "f":
            b, k = f, 1
        elif (f[0] == "^" and f[1][0] == "f" and f[2][0] == "n" and
              f[2][1].isint() and not f[2][1].neg()):
            b, k = f[1], f[2][1].n
        else:
            return None
        if b[1] not in ("sin", "cos"):
            return None
        if u is None:
            u = b[2]
        elif not same(u, b[2]):
            return None
        if b[1] == "sin":
            m += k
        else:
            n += k
    if u is None or lin(u, v) is None or m + n < 3:
        return None
    W = V("w")
    if m % 2 == 1 or n % 2 == 1:
        if n % 2 == 1 and (m % 2 == 0 or n <= m):
            keep, other, kk, op = "cos", "sin", (n - 1) // 2, m
        else:
            keep, other, kk, op = "sin", "cos", (m - 1) // 2, n
        poly = mul([pw(add([ONE, neg(pw(W, N(2)))]), N(kk)), pw(W, N(op))])
        P = subst(pnode(expandp(simp(poly), "w"), "w"), "w", fn(other, u))
        terms = P[1] if P[0] == "+" else [P]
        new = simp(add([mul([N(c), fn(keep, u), t]) for t in terms]))
        say(ind + "Odd power: keep one " + keep + "(u)")
        say(ind + " and use " + keep + "^2 = 1 - " + other + "^2:")
        say(ind + " = " + pr(new))
        say(ind + "Each term is f' f^n:")
        return ig(new, v, d)
    u2 = simp(mul([N(2), u]))
    if m == n:
        new = simp(mul([N(c.times(Q(1, 2 ** m))), pw(fn("sin", u2), N(m))]))
        say(ind + "sin(u)cos(u) = sin(2u)/2, so")
        say(ind + " integrand = " + pr(new))
        return ig(new, v, d)
    half = N(Q(1, 2))
    poly = mul([pw(mul([half, add([ONE, neg(W)])]), N(m // 2)),
                pw(mul([half, add([ONE, W])]), N(n // 2))])
    P = subst(pnode(expandp(simp(poly), "w"), "w"), "w", fn("cos", u2))
    terms = P[1] if P[0] == "+" else [P]
    new = simp(add([mul([N(c), t]) for t in terms]))
    say(ind + "Even powers: double angles")
    if n:
        say(ind + " cos^2(u) = (1 + cos(2u))/2")
    if m:
        say(ind + " sin^2(u) = (1 - cos(2u))/2")
    say(ind + " = " + pr(new))
    return ig(new, v, d)


# ---------------- recognition (reverse chain rule) ----------------

OUTER = {
    "sin": lambda g: neg(fn("cos", g)),
    "cos": lambda g: fn("sin", g),
    "tan": lambda g: fn("lnabs", fn("sec", g)),
    "cot": lambda g: fn("lnabs", fn("sin", g)),
}


def recog(e, v, d):
    ind = " " * d
    c, r = split_coef(e)
    fs = r[1] if r[0] == "*" else [r]
    for i in range(len(fs)):
        h = fs[i]
        others = fs[:i] + fs[i + 1:]
        rest = simp(mul(others)) if others else ONE
        cands = []
        if h[0] == "^" and has(h[1], v) and h[2][0] == "n":
            g = h[1]
            n = h[2][1]
            if n.eq(-1):
                cands.append((g, fn("lnabs", g), "int f'/f = ln|f|"))
            else:
                m = n + Q(1)
                cands.append((g, mul([N(Q(1).over(m)), pw(g, N(m))]), "int f' f^n = f^(n+1)/(n+1)"))
            if g[0] == "f" and g[1] == "sec" and n.eq(2):
                cands.append((g[2], fn("tan", g[2]), "int f' sec^2(f) = tan(f)"))
            if g[0] == "f" and g[1] == "cosec" and n.eq(2):
                cands.append((g[2], neg(fn("cot", g[2])), "int f' cosec^2(f) = -cot(f)"))
        if h[0] == "^" and h[1] == EC and has(h[2], v):
            cands.append((h[2], h, "int f' e^f = e^f"))
        if h[0] == "^" and h[1][0] == "n" and has(h[2], v):
            cands.append((h[2], mul([h, pw(fn("ln", h[1]), N(-1))]), "int f' k^f = k^f/ln k"))
        if h[0] == "f" and h[1] in OUTER:
            cands.append((h[2], OUTER[h[1]](h[2]), "int f' " + h[1] + "(f)"))
        if has(h, v) and h[0] != "v":
            cands.append((h, mul([N(Q(1, 2)), pw(h, N(2))]), "int f' f = f^2/2"))
        for (g, F, rule) in cands:
            if lin(g, v) is not None and rest == ONE:
                continue
            dg = der(g, v)
            if isq(dg, 0):
                continue
            k = sample_ratio(rest, dg, v)
            if k is None:
                continue
            res = simp(mul([N(c.times(k)), F]))
            say(ind + "Spot the derivative:")
            say(ind + " f = " + pr(g) + ", f' = " + pr(dg))
            if not k.eq(1):
                say(ind + " " + pr(rest) + " = " + str(k) + " * f'")
            say(ind + " " + rule)
            say(ind + " = " + pr(res))
            return res
    return None


# ---------------- partial fractions ----------------

def rational(e, v, d):
    return pfrac.integrate_rational(e, v, " " * d, ig)


# ---------------- integration by parts ----------------

def is_poly(e, v):
    p = expandp(e, v)
    if p is None:
        return False
    for k in p:
        if k[1] != 1 or k[0] < 0:
            return False
    return True


def is_ln(f):
    return (f[0] == "f" and f[1] in ("ln", "lnabs")) or \
        (f[0] == "^" and f[1][0] == "f" and f[1][1] in ("ln", "lnabs") and
         f[2][0] == "n" and f[2][1].isint() and f[2][1].n > 0)


def easy_dv(f, v):
    if f[0] == "^" and f[1] == EC and lin(f[2], v):
        return True
    if f[0] == "^" and f[1][0] == "n" and lin(f[2], v):
        return True
    if f[0] == "f" and f[1] in ("sin", "cos") and lin(f[2], v):
        return True
    if f[0] == "^" and f[1][0] == "f" and f[1][1] == "sec" and isq(f[2], 2):
        return True
    return False


def parts(e, v, d):
    ind = " " * d
    c, r = split_coef(e)
    fs = r[1] if r[0] == "*" else [r]
    u = None
    dv = None
    lns = [f for f in fs if is_ln(f)]
    if len(fs) == 1 and lns:
        u = fs[0]
        dv = ONE
    elif len(lns) == 1:
        rest = [f for f in fs if f is not lns[0]]
        R = simp(mul(rest))
        if expandp(R, v) is not None:
            u = lns[0]
            dv = R
    if u is None:
        cyc = cyclic(fs, v)
        if cyc is not None:
            return cyclic_work(c, cyc, v, d)
        polys = [f for f in fs if is_poly(f, v)]
        others = [f for f in fs if not is_poly(f, v)]
        if polys and len(others) == 1 and easy_dv(others[0], v):
            u = simp(mul(polys))
            dv = others[0]
    if u is None and len(fs) == 2:
        for a, b in ((fs[0], fs[1]), (fs[1], fs[0])):
            p = expandp(a, v)
            if p is not None and len(p) == 1 and DEPTH[0] < 6:
                k = list(p.keys())[0]
                n = Q(k[0], k[1])
                if n.isint() and n.n >= 2:
                    trial = simp(mul([V(v), b]))
                    mark = len(cas.OUT)
                    ok = try_quiet(recog, trial, v, d + 1)
                    del cas.OUT[mark:]
                    if ok is not None:
                        u = simp(mul([N(p[k]), pw(V(v), N(n - Q(1)))]))
                        dv = trial
                        break
    if u is None:
        return None
    du = der(u, v)
    say(ind + "By parts:")
    say(ind + " int u v' = uv")
    say(ind + "   - int v u'")
    say(ind + " u = " + pr(u) + " (diff)")
    say(ind + " v' = " + pr(dv) + " (int)")
    say(ind + " u' = " + pr(du))
    say(ind + " v:")
    vv = ig(dv, v, d + 1)
    if vv is None:
        return None
    say(ind + " v = " + pr(vv))
    uv = simp(mul([u, vv]))
    rest = simp(mul([vv, du]))
    rest = tidy(rest, v)
    say(ind + " = " + pr(uv) + " - int " + pr(rest) + " d" + v)
    say(ind + " Now int " + pr(rest) + ":")
    J = ig(rest, v, d + 1)
    if J is None:
        return None
    res = simp(mul([N(c), add([uv, neg(J)])]))
    res = tidy(res, v)
    say(ind + " = " + pr(res))
    return res


def cyclic(fs, v):
    if len(fs) != 2:
        return None
    a, b = fs
    if b[0] == "^" and b[1] == EC:
        a, b = b, a
    if not (a[0] == "^" and a[1] == EC and b[0] == "f" and b[1] in ("sin", "cos")):
        return None
    La = lin(a[2], v)
    Lb = lin(b[2], v)
    if La is None or Lb is None:
        return None
    return a, b, La[0], Lb[0]


def cyclic_work(c, cyc, v, d):
    ind = " " * d
    ex, tr, p, q = cyc
    u = tr[2]
    nm = tr[1]
    other = "cos" if nm == "sin" else "sin"
    T1 = fn(nm, u)
    T2 = fn(other, u)
    say(ind + "e^(..) * " + nm + "(..): use parts")
    say(ind + "TWICE - the integral I returns")
    say(ind + " I = int " + pr(ex) + " " + pr(T1))
    say(ind + " u = " + pr(T1) + ", dv/dx = " + pr(ex))
    sg = "-" if nm == "sin" else "+"
    k1 = q.over(p)
    k1s = "" if k1.eq(1) else ("(" + str(k1) + ")" if not k1.isint() else str(k1))
    A = simp(mul([N(Q(1).over(p)), ex, T1]))
    B = simp(mul([N(Q(1).over(p)), ex, T2]))
    say(ind + " I = " + pr(A) + " " + sg + " " + k1s + "J")
    say(ind + " where J = int " + pr(ex) + " " + pr(T2))
    sg2 = "+" if nm == "sin" else "-"
    say(ind + " Parts on J (u = " + pr(T2) + "):")
    say(ind + " J = " + pr(B) + " " + sg2 + " " + k1s + "I")
    say(ind + " Substitute J into I:")
    say(ind + " I = " + pr(A) + " " + sg + " " + k1s + "[" + pr(B) + " " + sg2 + " " + k1s + "I]")
    rhs = simp(add([A, mul([N(k1 if nm == "cos" else k1.negate()), B])]))
    k2 = k1.times(k1)
    kk = Q(1) + k2
    def co(z):
        return "" if z.eq(1) else ("(" + str(z) + ")" if not z.isint() else str(z))
    say(ind + " I + " + co(k2) + "I = " + pr(rhs))
    say(ind + " " + co(kk) + "I = " + pr(rhs))
    say(ind + " I = [" + pr(rhs) + "] / " + co(kk))
    den = p.times(p) + q.times(q)
    if nm == "sin":
        inner = add([mul([N(p), T1]), mul([N(q.negate()), T2])])
    else:
        inner = add([mul([N(p), T1]), mul([N(q), T2])])
    res = simp(mul([N(c.over(den)), ex, inner]))
    say(ind + " I = " + pr(res))
    return res


# ------------------------------------------------------------------

def integrate(e, v, quiet_check=False):
    cas.MAINV[0] = v
    e = simp(e)
    say("int " + pr(e) + " d" + v)
    DEPTH[0] = 0
    r = ig(e, v, 0)
    if r is None:
        del cas.OUT[:]
        say("int " + pr(e) + " d" + v)
        say("No A level method found.")
        say("(Try a substitution from the question, menu 2.)")
        return None
    r = cas.tidy2(r, v)
    r = cas.dist(r)
    t = cas.trig_tidy(r)
    if check(t, e, v):
        r = t
    if check(r, e, v):
        if not quiet_check:
            say("Check by d/d" + v + ":")
            say(" gives f(" + v + ") back: OK")
    else:
        say("WARNING: the check failed - don't trust this answer.")
    return r


def m_indef():
    e = get_expr("Integrate f(x) = ")
    r = integrate(e, "x")
    if r is not None:
        say("")
        say("ANSWER: " + pr(r) + " + c")
    show()


def simpson(e, v, a, b, n=200):
    h = (b - a) / n
    s = 0.0
    for i in range(n + 1):
        x = a + i * h
        y = val(e, v, x)
        if y is None:
            y = val(e, v, x + (1e-9 if i == 0 else -1e-9) * (1 + abs(x)))
            if y is None:
                return None
        w = 1 if i in (0, n) else (4 if i % 2 else 2)
        s += w * y
    return s * h / 3


def lncombine(e):
    # sum of k ln(q) with numbers q -> single ln
    if e[0] != "+":
        return e
    q = Q(1)
    others = []
    found = 0
    for t in e[1]:
        c, r = split_coef(t)
        if r[0] == "f" and r[1] == "ln" and r[2][0] == "n" and c.isint():
            q = q.times(r[2][1].pw(c.n))
            found += 1
        else:
            others.append(t)
    if found < 2:
        return e
    return simp(add(others + [fn("ln", N(q))]))


def undefined_in(e, v, a, b):
    xa = ev(a, {})
    xb = ev(b, {})
    for i in range(1, 400):
        x = xa + (xb - xa) * i / 400.0
        y = val(e, v, x)
        if y is None or abs(y) > 1e8:
            return x
    return None


def definite(e, a, b, v="x", label=True):
    # returns (exact node or None, float)
    cas.MAINV[0] = v
    bad = undefined_in(e, v, a, b)
    if bad is not None:
        say("f is undefined near " + v + " = " + fmt(bad, 4))
        say("which is inside the limits:")
        say("the integral is improper, you can't integrate across it")
        return None, None
    F = integrate(e, v, True)
    num = None
    try:
        num = simpson(e, v, ev(a, {}), ev(b, {}))
    except Exception:
        num = None
    if F is None:
        if num is not None:
            say("Numerical value:")
            say(" ~ " + fmt(num))
        return None, num
    say("")
    say("[" + pr(F) + "] from " + pr(a) + " to " + pr(b))
    try:
        Fb = exact_at(F, v, b)
        Fa = exact_at(F, v, a)
        res = simp(add([Fb, neg(Fa)]))
        res = lncombine(res)
        say(" = (" + pr(Fb) + ") - (" + pr(Fa) + ")")
        say(" = " + show_val(res))
        x = ev(res, {})
    except Exception:
        say(" undefined at a limit")
        return None, num
    if num is not None and abs(num - x) > 1e-3 * (1 + abs(x)):
        say("WARNING: numerical value is")
        say(" " + fmt(num) + " - the function may")
        say(" be undefined inside [a, b]")
    return res, x


def m_def():
    e = get_expr("f(x) = ")
    a = get_val("lower limit a = ")
    b = get_val("upper limit b = ")
    res, x = definite(e, a, b)
    show()


# ---------------- substitution ----------------

def invert(g, v, U):
    # solve g(v) = U for v, layer by layer
    cur = g
    rhs = U
    for i in range(20):
        if cur == V(v):
            return simp(rhs)
        t = cur[0]
        if t == "+":
            w = [a for a in cur[1] if has(a, v)]
            o = [a for a in cur[1] if not has(a, v)]
            if len(w) != 1:
                return None
            rhs = add([rhs, neg(add(o))]) if o else rhs
            cur = w[0]
        elif t == "*":
            w = [a for a in cur[1] if has(a, v)]
            o = [a for a in cur[1] if not has(a, v)]
            if len(w) != 1:
                return None
            rhs = mul([rhs, pw(mul(o), N(-1))])
            cur = w[0]
        elif t == "^":
            if has(cur[1], v) and not has(cur[2], v):
                rhs = pw(rhs, pw(cur[2], N(-1)))
                cur = cur[1]
            elif cur[1] == EC:
                rhs = fn("ln", rhs)
                cur = cur[2]
            elif cur[1][0] == "n":
                rhs = mul([fn("ln", rhs), pw(fn("ln", cur[1]), N(-1))])
                cur = cur[2]
            else:
                return None
        elif t == "f" and cur[1] in ("ln", "lnabs"):
            rhs = pw(EC, rhs)
            cur = cur[2]
        else:
            return None
        rhs = simp(rhs)
    return None


def swap_in(e, g):
    # write e in terms of u = g: g -> u, g^n -> u^n, and for
    # u = sin/cos: cos^2 or sin^2 -> 1 - u^2; u = e^(kx): e^(mkx) -> u^m
    if same(e, g):
        return V("u")
    t = e[0]
    if t == "+" or t == "*":
        return (t, [swap_in(a, g) for a in e[1]])
    if t == "^":
        b, x = e[1], e[2]
        if same(b, g):
            return pw(V("u"), x)
        if x[0] == "n" and x[1].isint() and x[1].n % 2 == 0 and b[0] == "f" and \
                g[0] == "f" and same(b[2], g[2]) and \
                set([b[1], g[1]]) == set(["sin", "cos"]):
            return pw(add([ONE, neg(pw(V("u"), N(2)))]), N(x[1].n // 2))
        if b == EC and g[0] == "^" and g[1] == EC:
            k = sample_ratio(x, g[2], "x")
            if k is not None:
                return pw(V("u"), N(k))
        if g[0] == "^" and same(b, g[1]) and x[0] == "n" and g[2][0] == "n":
            return pw(V("u"), N(x[1].over(g[2][1])))
        return pw(swap_in(b, g), swap_in(x, g))
    if t == "v" and g[0] == "^" and g[1] == e and g[2][0] == "n":
        return pw(V("u"), N(Q(1).over(g[2][1])))
    if t == "f":
        return fn(e[1], swap_in(e[2], g))
    return e


def m_sub():
    echo("Substitution u=g(x)")
    e = get_expr("Integrate f(x) = ")
    g = get_expr("u = ")
    a = get_val("lower limit (blank = none) ", True)
    b = None
    if a is not None:
        b = get_val("upper limit = ")
    cas.MAINV[0] = "x"
    say("u = " + pr(g))
    dudx = der(g, "x")
    say("du/dx = " + pr(dudx))
    say(" so dx = " + pr(simp(pw(dudx, N(-1)))) + " du")
    G = simp(mul([e, pw(dudx, N(-1))]))
    G = cas.tidy2(G, "x")
    say("f(x) dx = " + pr(G) + " du")
    cas.MAINV[0] = "u"
    F = simp(swap_in(G, g))
    if has(F, "x"):
        xu = invert(g, "x", V("u"))
        if xu is None:
            say("Can't write this in terms of u. Try another u.")
            show()
            return
        say("Replace x using x = " + pr(xu) + ":")
        F = simp(subst(F, "x", xu))
    F = cas.tidy2(F, "u")
    say("Integral becomes:")
    say(" int " + pr(F) + " du")
    if a is not None:
        ua = exact_at(g, "x", a)
        ub = exact_at(g, "x", b)
        say("Limits: x=" + pr(a) + " -> u=" + pr(ua))
        say("        x=" + pr(b) + " -> u=" + pr(ub))
        res, x = definite(F, ua, ub, "u")
        show()
        return
    R = integrate(F, "u")
    if R is None:
        show()
        return
    cas.MAINV[0] = "x"
    back = simp(subst(R, "u", g))
    back = cas.dist(cas.tidy2(back, "x"))
    if back[0] == "+" and any([a[0] == "n" for a in back[1]]):
        back = simp(add([a for a in back[1] if a[0] != "n"]))
        say("(number terms go into + c)")
    say("Substitute back u = " + pr(g) + ":")
    say("ANSWER: " + pr(back) + " + c")
    if not check(back, e, "x"):
        say("WARNING: check failed")
    show()


# ---------------- area ----------------

def pieces(e, a, b):
    xa = ev(a, {})
    xb = ev(b, {})
    rs = [x for x in nroots(lambda x: val(e, "x", x), xa, xb, 200) if xa + 1e-9 < x < xb - 1e-9]
    pts = [a]
    for x in rs:
        n = nice(x, e, "x")
        pts.append(n if n is not None else N(frac_of(x, 10 ** 9)))
    pts.append(b)
    return pts, rs


def m_area():
    k = choose("Area:", ["Curve and x-axis", "Between 2 curves"])
    if k == 1:
        e = get_expr("y = ")
        a = get_val("from x = ")
        b = get_val("to x = ")
        g = None
    else:
        e1 = get_expr("upper/first curve y = ")
        g = get_expr("second curve y = ")
        e = simp(add([e1, neg(g)]))
        say("Area between: integrate")
        say(" (" + pr(e1) + ") - (" + pr(g) + ")")
        say(" = " + pr(e))
        a = get_val("from x (blank = find\nintersections) ", True)
        if a is None:
            rs = nroots(lambda x: val(e, "x", x), LO, HI)
            if len(rs) < 2:
                say("Fewer than 2 intersections found - enter limits.")
                show()
                return
            ns = []
            for x in rs:
                n = nice(x, e, "x")
                ns.append(n if n is not None else N(frac_of(x, 10 ** 9)))
            say("Curves meet at x = " + ", ".join([pr(n) for n in ns]))
            a = ns[0]
            b = ns[-1]
        else:
            b = get_val("to x = ")
    pts, rs = pieces(e, a, b)
    if len(pts) > 2:
        say("Sign changes at x = " + ", ".join([pr(p) for p in pts[1:-1]]))
        say("so split the integral:")
    total = 0.0
    exact = []
    for i in range(len(pts) - 1):
        say("")
        say("Part " + str(i + 1) + ": " + pr(pts[i]) + " to " + pr(pts[i + 1]))
        res, x = definite(e, pts[i], pts[i + 1])
        if x is None:
            show()
            return
        if x < 0:
            say(" negative: region is below,")
            say(" area = " + fmt(-x))
            if res is not None:
                exact.append(simp(neg(res)))
        else:
            if res is not None:
                exact.append(res)
        total += abs(x)
    say("")
    if len(exact) == len(pts) - 1:
        say("TOTAL AREA = " + show_val(lncombine(simp(add(exact)))))
    else:
        say("TOTAL AREA = " + fmt(total))
    show()


# ---------------- trapezium rule ----------------

def m_trap():
    e = get_expr("y = ")
    a = get_val("from x = ")
    b = get_val("to x = ")
    n = kit.whole("number of strips n = ", 1, 200)
    xa = ev(a, {})
    xb = ev(b, {})
    h = (xb - xa) / n
    say("h = (b - a)/n = " + fmt(h))
    ys = []
    for i in range(n + 1):
        x = xa + i * h
        y = val(e, "x", x)
        if y is None:
            say("y undefined at x = " + fmt(x))
            show()
            return
        ys.append(y)
        say(" x" + str(i) + " = " + fmt(x) + "  y" + str(i) + " = " + fmt(y))
    mid = sum(ys[1:-1])
    say("Area ~ h/2 [y0 + yn + 2(y1+..+y" + str(n - 1) + ")]")
    say(" = " + fmt(h / 2) + " * [" + fmt(ys[0]) + " + " + fmt(ys[-1]) + " + 2*" + fmt(mid) + "]")
    T = h / 2 * (ys[0] + ys[-1] + 2 * mid)
    say(" = " + fmt(T))
    show()
    k = choose("Compare exact?", ["Yes", "No"])
    if k == 1:
        res, x = definite(e, a, b)
        if x is not None:
            say("Trapezium " + fmt(T) + " vs exact " + fmt(x))
            if x != 0:
                say("% error = " + fmt(100 * abs(T - x) / abs(x), 4) + "%")
            say("OVER-estimate" if T > x else "UNDER-estimate")
            say("(curve concave up -> over; concave down -> under)")
        show()


# ---------------- separable differential equations ----------------

def split_xy(E, iv, dv):
    # E = f(iv) g(dv)? returns (f, g) or None
    if not has(E, iv):
        return ONE, E
    if not has(E, dv):
        return E, ONE
    if E[0] == "+":
        fo = cas.factor_out(E[1], iv)
        if fo is None:
            return None
        E = simp(mul([fo[0], fo[1]]))
    c, r = split_coef(E)
    fs = r[1] if r[0] == "*" else [r]
    fx = [N(c)]
    gy = []
    for f in fs:
        if f[0] == "^" and f[1] == EC and f[2][0] == "+":
            # e^(x + y) = e^x e^y
            for t in f[2][1]:
                (gy if has(t, dv) else fx).append(pw(EC, t))
            continue
        if has(f, dv) and has(f, iv):
            return None
        (gy if has(f, dv) else fx).append(f)
    return simp(mul(fx)), (simp(mul(gy)) if gy else ONE)


def m_de():
    echo("Separable DE, e.g. dy/dx = xy^2, dN/dt = -kN")
    dv = readln("Dependent letter [y]: ").strip().lower() or "y"
    iv = readln("Independent letter [x]: ").strip().lower() or "x"
    E = get_expr("d" + dv + "/d" + iv + " = ")
    sp = split_xy(E, iv, dv)
    if sp is None:
        say("d" + dv + "/d" + iv + " = " + pr(E))
        say("This can't be written as")
        say(" f(" + iv + ") g(" + dv + "), so it isn't")
        say(" separable.")
        show()
        return
    f, g = sp
    cas.MAINV[0] = dv
    say("d" + dv + "/d" + iv + " = (" + pr(f) + ")(" + pr(g) + ")")
    say("Separate variables:")
    gi = simp(pw(g, N(-1)))
    say(" int " + pr(gi) + " d" + dv + " = int " + pr(f) + " d" + iv)
    say("Left side:")
    L = integrate(gi, dv, True)
    if L is None:
        show()
        return
    cas.MAINV[0] = iv
    say("Right side:")
    R = integrate(f, iv, True)
    if R is None:
        show()
        return
    say("")
    say(pr(L) + " = " + pr(R) + " + c")
    show()
    x0 = get_val("Given: when " + iv + " = (blank none) ", True)
    if x0 is None:
        return
    y0 = get_val(" " + dv + " = ")
    try:
        c = simp(add([exact_at(L, dv, y0), neg(exact_at(R, iv, x0))]))
    except Exception:
        say("Undefined at that point")
        show()
        return
    say("Sub " + iv + " = " + pr(x0) + ", " + dv + " = " + pr(y0) + ":")
    say(" c = " + show_val(c))
    cL, rL = split_coef(L)
    if rL[0] == "f" and rL[1] == "lnabs" and rL[2] == V(dv):
        say("ln|" + dv + "| = " + (pr(R) + " + c" if cL.eq(1) else "(" + pr(R) + " + c)/" + str(cL)))
        e1 = simp(mul([R, N(Q(1).over(cL))]))
        say(dv + " = A e^(" + pr(e1) + "), A = e^c")
        A = simp(mul([y0, pw(pw(EC, exact_at(e1, iv, x0)), N(-1))]))
        say(" A = " + show_val(A))
        say(dv + " = " + pr(simp(mul([A, pw(EC, e1)]))))
    else:
        p = expandp(L, dv)
        if p is not None and len(p) == 1 and (1, 1) in p:
            k = p[(1, 1)]
            sol = simp(mul([N(Q(1).over(k)), add([R, c])]))
            say(dv + " = " + pr(sol))
        elif p is not None and len(p) == 1:
            kk = list(p.keys())[0]
            n = Q(kk[0], kk[1])
            k = p[kk]
            inner = cas.dist(simp(mul([N(Q(1).over(k)), add([R, c])])))
            say(dv + "^" + ("(" + str(n) + ")" if not n.isint() or n.neg() else str(n)) + " = " + pr(inner))
            sol = simp(pw(inner, pw(N(n), N(-1))))
            sg = ""
            if n.isint() and n.n % 2 == 0 and ev(y0, {}) < 0:
                sg = "-"
            say(dv + " = " + sg + pr(sol))
            if n.isint() and n.n % 2 == 0:
                say(" (sign chosen from " + dv + "0)")
        else:
            RC = simp(add([R, c]))
            say(pr(L) + " = " + pr(RC))
            say("Make " + dv + " the subject:")
            sol = cas.isolate(L, RC, dv)
            if sol is not None:
                say(dv + " = " + pr(sol))
    show()


# ---------------- parametric area ----------------

def m_param():
    echo("PARAMETRIC AREA")
    echo("x and y in terms of t")
    xe = get_expr("x = ")
    ye = get_expr("y = ")
    cas.MAINV[0] = "t"
    xe = simp(xe)
    ye = simp(ye)
    k = choose("Limits given as:", ["t values", "x values"])
    lims = []
    for lab in ("lower", "upper"):
        a = get_val(("t" if k == 1 else "x") + " " + lab + " = ")
        if k == 2:
            g = simp(add([xe, neg(a)]))
            rs = nroots(lambda t, g=g: val(g, "t", t), LO, HI)
            if not rs:
                say("x = " + pr(a) + " for no t in " + fmt(LO) + " to " + fmt(HI))
                show()
                return
            r = rs[0]
            if len(rs) > 1:
                j = choose("x = " + pr(a) + " at t =", [fmt(z, 6) for z in rs[:6]])
                r = rs[j - 1]
            node = nice(r, g, "t")
            say("x = " + pr(a) + ": solve " + pr(xe) + " = " + pr(a))
            if node is None:
                node = N(frac_of(r, 100000))
                say(" t ~ " + fmt(r, 6))
            else:
                say(" t = " + show_val(node))
            a = node
        lims.append(a)
    say("Area = int y (dx/dt) dt")
    say("(change x-limits to t-limits)")
    dx = tidy(simp(der(xe, "t")), "t")
    say(" dx/dt = " + pr(dx))
    e = simp(mul([ye, dx]))
    say(" y dx/dt = (" + pr(ye) + ")(" + pr(dx) + ")")
    say("   = " + pr(e))
    say("t from " + pr(lims[0]) + " to " + pr(lims[1]) + ":")
    res, x = definite(e, lims[0], lims[1], "t")
    if x is not None:
        if x < 0:
            say("Negative: the curve runs right to")
            say("left or is below the x-axis.")
            say("AREA = " + (show_val(simp(neg(res))) if res is not None else fmt(-x, 6)))
        else:
            say("AREA = " + (show_val(res) if res is not None else fmt(x, 6)))
    show()


def set_range():
    global LO, HI
    LO = kit.num("search from x = ")
    HI = kit.num("to x = ")
    if HI < LO:
        LO, HI = HI, LO


def main():
    kit.menu("== INTEGRATION ==", [("Indefinite", m_indef),
                                   ("Substitution u=..", m_sub),
                                   ("Definite", m_def), ("Area", m_area),
                                   ("Trapezium rule", m_trap),
                                   ("Differential eqn", m_de),
                                    ("Parametric area", m_param)],
             lambda: [("Search x " + fmt(LO) + " to " + fmt(HI), set_range)])


kit.start(main)   # menu.py and test.py start tools themselves
