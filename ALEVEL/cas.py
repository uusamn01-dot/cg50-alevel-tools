# cas.py - calculus helpers on top of core.py (fx-CG50)
# Derivatives, polynomial expansion, tidying, root finding.
# Keep core.py, kit.py and frac.py in the same folder.

import math
try:
    from ALEVEL import kit
    from ALEVEL.core import *
    from ALEVEL.core import (OUT, say, show, choose, fmt, Q, gcd, toQ, frac_of, iroot, qroot)
except ImportError:
    import kit
    from core import *
    from core import OUT, say, show, choose, fmt, Q, gcd, toQ, frac_of, iroot, qroot


# ======================= calculus helpers =======================

DERIV = {
    "sin": lambda u: fn("cos", u),
    "cos": lambda u: neg(fn("sin", u)),
    "tan": lambda u: pw(fn("sec", u), N(2)),
    "sec": lambda u: mul([fn("sec", u), fn("tan", u)]),
    "cosec": lambda u: neg(mul([fn("cosec", u), fn("cot", u)])),
    "cot": lambda u: neg(pw(fn("cosec", u), N(2))),
    "ln": lambda u: pw(u, N(-1)),
    "lnabs": lambda u: pw(u, N(-1)),
    "atan": lambda u: pw(add([ONE, pw(u, N(2))]), N(-1)),
    "asin": lambda u: pw(add([ONE, neg(pw(u, N(2)))]), N(Q(-1, 2))),
    "acos": lambda u: neg(pw(add([ONE, neg(pw(u, N(2)))]), N(Q(-1, 2)))),
}


def der(e, v):
    return simp(der0(e, v))


def der0(e, v):
    t = e[0]
    if not has(e, v):
        return ZERO
    if t == "v":
        return ONE
    if t == "+":
        return add([der0(a, v) for a in e[1]])
    if t == "*":
        fs = e[1]
        terms = []
        for i in range(len(fs)):
            if not has(fs[i], v):
                continue
            terms.append(mul(fs[:i] + [der0(fs[i], v)] + fs[i + 1:]))
        return add(terms)
    if t == "^":
        b, ex = e[1], e[2]
        if not has(ex, v):
            return mul([ex, pw(b, add([ex, N(-1)])), der0(b, v)])
        if not has(b, v):
            return mul([e, fn("ln", b), der0(ex, v)])
        return mul([e, add([mul([der0(ex, v), fn("ln", b)]),
                            mul([ex, der0(b, v), pw(b, N(-1))])])])
    if e[1] not in DERIV:
        raise ValueError("can't differentiate " + e[1] + "() here")
    return mul([DERIV[e[1]](e[2]), der0(e[2], v)])


# generalised polynomials: dict {(n, d) power: Q coef}

def expandp(e, v):
    t = e[0]
    if t == "n":
        return {(0, 1): e[1]}
    if t == "v":
        if e[1] == v:
            return {(1, 1): Q(1)}
        return None
    if t == "c" or t == "f" or t == "l":
        return None
    if t == "+":
        r = {}
        for a in e[1]:
            p = expandp(a, v)
            if p is None:
                return None
            for k in p:
                r[k] = r[k] + p[k] if k in r else p[k]
        return clean(r)
    if t == "*":
        r = {(0, 1): Q(1)}
        for a in e[1]:
            p = expandp(a, v)
            if p is None:
                return None
            r = pmul(r, p)
        return r
    if t == "^":
        if e[2][0] != "n":
            return None
        q = e[2][1]
        p = expandp(e[1], v)
        if p is None:
            return None
        if len(p) == 1:
            k = list(p.keys())[0]
            c = p[k]
            if q.isint():
                cc = c.pw(q.n)
            else:
                rt = qroot(c, q.d)
                if rt is None or (c.neg() and q.d % 2 == 0):
                    return None
                cc = rt.pw(q.n)
            nk = Q(k[0], k[1]).times(q)
            return {nk.key(): cc}
        if q.isint() and 0 <= q.n <= 12:
            r = {(0, 1): Q(1)}
            for i in range(q.n):
                r = pmul(r, p)
            return r
        return None
    return None


def clean(r):
    o = {}
    for k in r:
        if not r[k].zero():
            o[k] = r[k]
    return o


def pmul(a, b):
    r = {}
    for i in a:
        for j in b:
            k = (Q(i[0], i[1]) + Q(j[0], j[1])).key()
            c = a[i].times(b[j])
            r[k] = r[k] + c if k in r else c
    return clean(r)


def pnode(p, v):
    ts = []
    for k in p:
        q = Q(k[0], k[1])
        ts.append(s_mul([N(p[k]), s_pow(V(v), N(q))]))
    return s_add(ts) if ts else ZERO


def content(p):
    # common factor of polynomial dict p, e.g. x^2/2 - 1/2 -> 1/2
    g = 0
    L = 1
    for k in p:
        g = gcd(g, p[k].n)
        L = L * p[k].d // gcd(L, p[k].d)
    if g == 0:
        return Q(1)
    c = Q(g, L)
    lead = max(p.keys(), key=lambda k: Q(k[0], k[1]).f())
    if p[lead].neg():
        c = c.negate()
    return c


def bracket_pow(e):
    t = e[0]
    if t == "^":
        if e[1][0] == "+":
            return True
        return bracket_pow(e[1]) or bracket_pow(e[2])
    if t in ("+", "*"):
        for a in e[1]:
            if bracket_pow(a):
                return True
        return False
    if t == "f":
        return bracket_pow(e[2])
    return False


def tidy2(e, v):
    # tidy, but keep things like (x^3+1)^5 unexpanded
    if bracket_pow(e) and expandp(e, v) is not None:
        return dist(e)
    return tidy(e, v)


def trig_tidy(e):
    # sin(u)/cos(u) -> tan(u) and cos(u)/sin(u) -> cot(u) in answers
    if e[0] == "+":
        return simp(add([trig_tidy(a) for a in e[1]]))
    if e[0] not in ("*", "^"):
        return e
    fs = e[1] if e[0] == "*" else [e]
    pw_ = {}
    rest = []
    for f in fs:
        b, n = (f[1], f[2]) if f[0] == "^" else (f, N(1))
        if b[0] == "f" and b[1] in ("sin", "cos") and n[0] == "n" and n[1].isint():
            k = ks(b[2])
            d = pw_.setdefault(k, [b[2], 0, 0])
            d[1 if b[1] == "sin" else 2] += n[1].n
        else:
            rest.append(f)
    if not pw_:
        return e
    changed = False
    for k in pw_:
        u, a, b = pw_[k]
        if a > 0 and b < 0:
            m = min(a, -b)
            rest.append(pw(fn("tan", u), N(m)))
            a -= m
            b += m
            changed = True
        elif a < 0 and b > 0:
            m = min(-a, b)
            rest.append(pw(fn("cot", u), N(m)))
            a += m
            b -= m
            changed = True
        if a < 0 and b == 0:
            rest.append(pw(fn("cosec", u), N(-a)))   # 1/sin -> cosec
            changed = True
        elif b < 0 and a == 0:
            rest.append(pw(fn("sec", u), N(-b)))     # 1/cos -> sec
            changed = True
        else:
            if a:
                rest.append(pw(fn("sin", u), N(a)))
            if b:
                rest.append(pw(fn("cos", u), N(b)))
    return simp(mul(rest)) if changed else e


def fparts(t):
    # coefficient and {key: [base, power]} of one term
    c, r = split_coef(t)
    fs = r[1] if r[0] == "*" else ([] if r == ONE else [r])
    d = {}
    for f in fs:
        if f[0] == "^" and f[2][0] == "n":
            b, x = f[1], f[2][1]
        else:
            b, x = f, Q(1)
        k = ks(b)
        if k in d:
            d[k][1] = d[k][1] + x
        else:
            d[k] = [b, x]
    return c, d


def factor_out(terms, v):
    # take out what every term shares, the way an answer is written:
    # 12(3x-2)^3(2x+1)^3 - 6(3x-2)^4(2x+1)^2
    #   -> 6(3x - 2)^3 (2x + 1)^2 (x + 4).  None if nothing in common
    if len(terms) < 2:
        return None
    parts = [fparts(t) for t in terms]
    keys = []
    for c, d in parts:
        for k in d:
            if k not in keys:
                keys.append(k)
    mins = {}
    base = {}
    for k in keys:
        m = None
        for c, d in parts:
            x = d[k][1] if k in d else Q(0)
            if k in d:
                base[k] = d[k][0]
            if m is None or x.lt(m):
                m = x
        if not m.zero():
            mins[k] = m
    gn = 0
    gd = 1
    for c, d in parts:
        gn = gcd(gn, c.n)
        gd = gd * c.d // gcd(gd, c.d)
    g = Q(gn, gd)
    if all([c.neg() for c, d in parts]):
        g = g.negate()
    if not mins:
        return None
    inner = []
    for c, d in parts:
        fs = [N(c.over(g))]
        for k in keys:
            x = (d[k][1] if k in d else Q(0)) - mins.get(k, Q(0))
            if not x.zero():
                fs.append(pw(base[k], N(x)))
        inner.append(mul(fs))
    inner = tidy(simp(add(inner)), v)
    if inner[0] == "+" and all([is_neg(a) for a in inner[1]]):
        g = g.negate()
        inner = simp(neg(inner))
    common = [N(g)] + [pw(base[k], N(mins[k])) for k in keys if k in mins]
    return simp(mul(common)), inner


def tidy(e, v):
    # expanded form if it is a (generalised) polynomial, else try to
    # take out common factors like e^(2x): e^(2x)(2x^2 - 2x + 2)
    p = expandp(e, v)
    if p is not None:
        return pnode(p, v)
    if e[0] != "+":
        return e
    common = None
    for t in e[1]:
        c, r = split_coef(t)
        fs = r[1] if r[0] == "*" else ([] if r == ONE else [r])
        ks_ = {}
        for f in fs:
            if expandp(f, v) is None:
                ks_[ks(f)] = f
        if common is None:
            common = ks_
        else:
            nc = {}
            for k in common:
                if k in ks_:
                    nc[k] = common[k]
            common = nc
        if not common:
            return e
    rests = []
    for t in e[1]:
        c, r = split_coef(t)
        fs = r[1] if r[0] == "*" else ([] if r == ONE else [r])
        left = list(common.keys())
        keep = []
        for f in fs:
            k = ks(f)
            if k in left:
                left.remove(k)
            else:
                keep.append(f)
        rests.append(mul([N(c)] + keep))
    p = expandp(add(rests), v)
    if p is None:
        return e
    g = content(p)
    if not g.eq(1):
        for k in p:
            p[k] = p[k].over(g)
    return simp(mul([N(g)] + list(common.values()) + [pnode(p, v)]))


def nroots(f, lo, hi, steps=400):
    # roots of float function f on [lo, hi] (sign changes + touches)
    kit.busy()
    xs = []
    h = (hi - lo) / steps
    vals = []
    for i in range(steps + 1):
        x = lo + i * h
        y = f(x)
        vals.append((x, y))
    for i in range(1, len(vals)):
        x0, y0 = vals[i - 1]
        x1, y1 = vals[i]
        if y0 is None or y1 is None:
            continue
        if y0 == 0:
            xs.append(x0)
            continue
        if y0 * y1 < 0:
            a, b, fa = x0, x1, y0
            ok = True
            for k in range(60):
                m = (a + b) / 2
                fm = f(m)
                if fm is None:
                    ok = False
                    break
                if fa * fm <= 0:
                    b = m
                else:
                    a = m
                    fa = fm
            r = (a + b) / 2
            # reject poles (value blows up near the change)
            fr = f(r)
            if ok and fr is not None and abs(fr) < 1e-6 * (1 + abs(y0) + abs(y1)):
                xs.append(r)
    # touching roots: local min of |f| that is ~0
    for i in range(1, len(vals) - 1):
        x0, y0 = vals[i - 1]
        x1, y1 = vals[i]
        x2, y2 = vals[i + 1]
        if y0 is None or y1 is None or y2 is None:
            continue
        if abs(y1) <= abs(y0) and abs(y1) <= abs(y2) and y0 * y2 > 0 and y1 * y0 >= 0:
            a, b = x0, x2
            for k in range(60):
                m1 = a + (b - a) / 3
                m2 = b - (b - a) / 3
                f1 = f(m1)
                f2 = f(m2)
                if f1 is None or f2 is None:
                    break
                if abs(f1) < abs(f2):
                    b = m2
                else:
                    a = m1
            r = (a + b) / 2
            fr = f(r)
            if fr is not None and abs(fr) < 1e-9:
                xs.append(r)
    # roots sitting exactly on an end of the range (e.g. x = 360)
    big = max([abs(y) for x, y in vals if y is not None] + [0.0])
    for x, y in (vals[0], vals[-1]):
        if y is not None and abs(y) < 1e-12 * (1 + big):
            xs.append(x)
    xs.sort()
    out = []
    for x in xs:
        if not out or abs(x - out[-1]) > 1e-6 * (1 + abs(x)):
            out.append(x)
    return out


def nice(x, e=None, v="x"):
    # try to turn float root x into an exact node (checked in e if given)
    cands = []
    q = frac_of(x, 1000)
    if abs(q.f() - x) < 1e-7 * (1 + abs(x)):
        cands.append(N(q))
    qp = frac_of(x / math.pi, 24)
    if abs(qp.f() * math.pi - x) < 1e-7 * (1 + abs(x)) and not qp.zero():
        cands.append(s_mul([N(qp), PI]))
    for c in cands:
        if e is None:
            return c
        try:
            r = exact_at(e, v, c)
            if isq(r, 0):
                return c
        except Exception:
            pass
    return None




# ---- trig identities: spot a neater equal form (checked numerically) ----
TRIGF = ("sin", "cos", "tan", "sec", "cosec", "cot")


def _targs(e, out):
    if type(e) is not tuple:
        return
    if e[0] == "f" and e[1] in TRIGF:
        k = pr(e[2])
        if k not in out:
            out[k] = e[2]
    for x in e[1:]:
        if type(x) is tuple:
            _targs(x, out)
        elif type(x) is list:
            for y in x:
                _targs(y, out)


def trig_simplest(e, v):
    # e.g. sin/(1+cos) + ... -> 1/(1 + cos x); cos^2 - sin^2 -> cos(2x)
    args = {}
    _targs(e, args)
    if not args or len(args) > 2:
        return None
    pts = (0.31, 0.47, 0.73, 1.13, -0.61, 2.03)
    ys = [val(e, v, p) for p in pts]
    best = None
    blen = len(pr(e)) - 2
    for u in args.values():
        two = mul([N(2), u])
        one = N(1)
        cands = [fn("cos", two), fn("sin", two), fn("tan", two),
                 pw(fn("sec", u), N(2)), pw(fn("cosec", u), N(2)),
                 fn("sec", u), fn("cosec", u), fn("tan", u), fn("cot", u),
                 mul([fn("sec", u), fn("tan", u)]),
                 mul([fn("cosec", u), fn("cot", u)]),
                 pw(add([one, fn("cos", u)]), N(-1)),
                 pw(add([one, neg(fn("cos", u))]), N(-1)),
                 pw(add([one, fn("sin", u)]), N(-1)),
                 pw(add([one, neg(fn("sin", u))]), N(-1)), one]
        for c in cands:
            try:
                c = simp(c)
            except Exception:
                continue
            k = None
            ok = 0
            for i in range(len(pts)):
                cv = val(c, v, pts[i])
                if ys[i] is None or cv is None or abs(cv) < 1e-9:
                    continue
                r = ys[i] / cv
                if k is None:
                    k = r
                elif abs(r - k) > 1e-8 * (1 + abs(k)):
                    k = None
                    ok = -99
                    break
                ok += 1
            if k is None or ok < 4 or abs(k) < 1e-12:
                continue
            q = frac_of(k, 12)
            if abs(q.f() - k) > 1e-9 * (1 + abs(k)):
                continue
            cand = simp(mul([N(q), c]))
            L = len(pr(cand))
            if L < blen:
                best, blen = cand, L
    return best
