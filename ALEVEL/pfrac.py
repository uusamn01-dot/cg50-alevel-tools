# pfrac.py - polynomial algebra and partial fractions for integ.py
# Polynomials are lists of exact fractions, lowest power first.

try:
    from ALEVEL import cas
    from ALEVEL.cas import (Q, N, V, say, pr, simp, add, mul, pw, fn, has, ZERO, ONE)
except ImportError:
    import cas
    from cas import Q, N, V, say, pr, simp, add, mul, pw, fn, has, ZERO, ONE


def trim(p):
    p = list(p)
    while len(p) > 1 and p[-1].zero():
        p.pop()
    if not p:
        p = [Q(0)]
    return p


def pdeg(p):
    p = trim(p)
    if len(p) == 1 and p[0].zero():
        return -1
    return len(p) - 1


def padd(a, b):
    n = max(len(a), len(b))
    r = []
    for i in range(n):
        x = a[i] if i < len(a) else Q(0)
        y = b[i] if i < len(b) else Q(0)
        r.append(x + y)
    return trim(r)


def pneg(a):
    return [x.negate() for x in a]


def pmul(a, b):
    r = [Q(0)] * (len(a) + len(b) - 1)
    for i in range(len(a)):
        if a[i].zero():
            continue
        for j in range(len(b)):
            r[i + j] = r[i + j] + a[i].times(b[j])
    return trim(r)


def ppow(a, k):
    r = [Q(1)]
    for i in range(k):
        r = pmul(r, a)
    return r


def pdivmod(a, b):
    a = trim(a)
    b = trim(b)
    db = pdeg(b)
    if pdeg(a) < db:
        return [Q(0)], a
    q = [Q(0)] * (pdeg(a) - db + 1)
    r = list(a)
    lead = b[db]
    while pdeg(r) >= db and pdeg(r) >= 0:
        k = pdeg(r) - db
        c = r[pdeg(r)].over(lead)
        q[k] = c
        for i in range(db + 1):
            r[i + k] = r[i + k] - c.times(b[i])
        r = trim(r)
    return trim(q), trim(r)


def peval(p, x):
    r = Q(0)
    for c in reversed(p):
        r = r.times(x) + c
    return r


def pgcd(a, b):
    a = trim(a)
    b = trim(b)
    while pdeg(b) >= 0:
        q, r = pdivmod(a, b)
        a, b = b, r
    if pdeg(a) <= 0:
        return [Q(1)]
    lead = a[-1]
    return [c.over(lead) for c in a]


def pnode(p, v):
    ts = []
    for i in range(len(p)):
        if not p[i].zero():
            ts.append(mul([N(p[i]), pw(V(v), N(i))]))
    return simp(add(ts)) if ts else ZERO


def ratio(e, v):
    # (numerator, denominator) polynomials if e is rational in v
    t = e[0]
    if t == "n":
        return [e[1]], [Q(1)]
    if t == "v":
        if e[1] == v:
            return [Q(0), Q(1)], [Q(1)]
        return None
    if t == "+":
        n, d = [Q(0)], [Q(1)]
        for a in e[1]:
            r = ratio(a, v)
            if r is None:
                return None
            n = padd(pmul(n, r[1]), pmul(r[0], d))
            d = pmul(d, r[1])
        return n, d
    if t == "*":
        n, d = [Q(1)], [Q(1)]
        for a in e[1]:
            r = ratio(a, v)
            if r is None:
                return None
            n = pmul(n, r[0])
            d = pmul(d, r[1])
        return n, d
    if t == "^":
        if e[2][0] != "n" or not e[2][1].isint():
            return None
        r = ratio(e[1], v)
        if r is None:
            return None
        k = e[2][1].n
        if k >= 0:
            return ppow(r[0], k), ppow(r[1], k)
        return ppow(r[1], -k), ppow(r[0], -k)
    return None


def divisors(n):
    # (bounded so silly inputs like 1e300 can't freeze the calculator)
    n = abs(n)
    out = []
    i = 1
    while i * i <= n and i < 3000:
        if n % i == 0:
            out.append(i)
            if i != n // i:
                out.append(n // i)
        i += 1
    return out


def rat_roots(p):
    # rational roots with multiplicity; returns (roots, leftover poly)
    p = trim(p)
    L = 1
    for c in p:
        L = L * c.d // cas.gcd(L, c.d)
    ip = [c.times(L).n for c in p]
    roots = []
    rest = list(p)
    changed = True
    while changed and pdeg(rest) >= 1:
        changed = False
        # zero root
        if rest[0].zero():
            roots.append(Q(0))
            rest = trim(rest[1:])
            changed = True
            continue
        L = 1
        for c in rest:
            L = L * c.d // cas.gcd(L, c.d)
        ip = [c.times(L).n for c in rest]
        a0 = ip[0]
        an = ip[-1]
        if abs(a0) > 10 ** 12 or abs(an) > 10 ** 12:
            break
        for pq in divisors(a0):
            for qq in divisors(an):
                for s in (1, -1):
                    r = Q(s * pq, qq)
                    if peval(rest, r).zero():
                        roots.append(r)
                        rest, rm = pdivmod(rest, [r.negate(), Q(1)])
                        changed = True
                        break
                if changed:
                    break
            if changed:
                break
    return roots, rest


def plist(e, v):
    # e as a coefficient list (lowest power first), or None
    d = cas.expandp(e, v)
    if d is None:
        return None
    n = 0
    for k in d:
        if k[1] != 1 or k[0] < 0:
            return None
        n = max(n, k[0])
    return trim([d.get((i, 1), Q(0)) for i in range(n + 1)])


def solve_poly(p, v, say, ind=" "):
    # exact real roots of p = 0 with the working (common factor,
    # factor theorem, quadratic formula). None if it can't finish.
    try:
        from ALEVEL.frac import quad_roots, ptxt
    except ImportError:
        from frac import quad_roots, ptxt
    rest = trim(p)
    xs = []
    k = 0
    while pdeg(rest) >= 1 and rest[0].zero():
        rest = trim(rest[1:])
        k += 1
    if k:
        say(ind + "Take out " + v + ("^" + str(k) if k > 1 else "") + ": " + v +
            ("^" + str(k) if k > 1 else "") + "(" + ptxt(list(reversed(rest)), v) + ")")
        say(ind + " so " + v + " = 0 or " + ptxt(list(reversed(rest)), v) + " = 0")
        xs.append(0.0)
    while pdeg(rest) >= 3:
        rs, left = rat_roots(rest)
        if not rs:
            return None
        r = rs[0]
        VAR[0] = v
        say(ind + "f(" + str(r) + ") = 0, so (" + lin_str(r) + ")")
        say(ind + " is a factor (factor theorem)")
        rest, rm = pdivmod(rest, [r.negate(), Q(1)])
        say(ind + " other factor: " + ptxt(list(reversed(rest)), v))
        xs.append(r.f())
    d = pdeg(rest)
    if d == 2:
        xs += quad_roots(rest[2], rest[1], rest[0], v, lambda t: say(ind + t[1:]))
    elif d == 1:
        r = rest[0].negate().over(rest[1])
        say(ind + v + " = " + str(r))
        xs.append(r.f())
    out = []
    for x in sorted(xs):
        if not out or abs(out[-1] - x) > 1e-12:
            out.append(x)
    return out


VAR = ["x"]


def lin_str(r):
    # integer-form factor for root r: qx - p
    p, q = r.n, r.d
    s = ("" if q == 1 else str(q)) + VAR[0]
    if p > 0:
        s += " - " + str(p)
    elif p < 0:
        s += " + " + str(-p)
    return s


def lin_node(r, v):
    return simp(add([mul([N(r.d), V(v)]), N(-r.n)]))


def solve_lin(A, b):
    # Gaussian elimination over exact fractions
    n = len(b)
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        piv = None
        for r in range(c, n):
            if not M[r][c].zero():
                piv = r
                break
        if piv is None:
            return None
        M[c], M[piv] = M[piv], M[c]
        for r in range(n):
            if r != c and not M[r][c].zero():
                f = M[r][c].over(M[c][c])
                M[r] = [M[r][k] - f.times(M[c][k]) for k in range(n + 1)]
    return [M[i][n].over(M[i][i]) for i in range(n)]


def decompose(e, v, ind, ig=None):
    # narrated partial fractions. Returns (poly, unknowns, coeffs) where
    # the fraction = poly + sum coeffs[i]/(q x - p)^j, or None.
    # (if the denominator cancels completely and ig is given, returns
    #  ("done", integral))
    r = ratio(e, v)
    if r is None:
        return None
    VAR[0] = v
    n, d = r
    if pdeg(d) < 1:
        return None
    g = pgcd(n, d)
    if pdeg(g) >= 1:
        n, _ = pdivmod(n, g)
        d, _ = pdivmod(d, g)
        say(ind + "Cancel common factor " + pr(pnode(g, v)) + ":")
        say(ind + " " + pr(pnode(n, v)) + " / (" + pr(pnode(d, v)) + ")")
    if pdeg(d) < 1:
        if ig is None:
            return [c.over(d[0]) for c in n], [], []
        return "done", ig(pnode([c.over(d[0]) for c in n], v), v, len(ind))
    nonzero = [i for i in range(len(d)) if not d[i].zero()]
    if len(nonzero) == 1:
        return None  # monomial denominator: handled by expansion
    roots, rest = rat_roots(d)
    if pdeg(rest) >= 1:
        if pdeg(rest) == 2:
            disc = rest[1].times(rest[1]) - Q(4).times(rest[2]).times(rest[0])
            if disc.neg():
                if ig is not None and not roots:
                    return "done", irreducible(n, d, v, ind, ig)
                say(ind + "Denominator has a factor")
                say(ind + pr(pnode(rest, v)) + " with no real roots")
                say(ind + "(needs arctan - Further")
                say(ind + " Maths, not A level)")
                return None
        say(ind + "Denominator doesn't factor")
        say(ind + "into rational linear terms")
        return None
    poly = [Q(0)]
    num = n
    if pdeg(n) >= pdeg(d):
        poly, num = pdivmod(n, d)
        say(ind + "Top-heavy: divide first")
        rs = pr(pnode(num, v))
        rs = (" - " + rs[1:]) if rs.startswith("-") else (" + " + rs)
        say(ind + " " + pr(pnode(n, v)) + " = (" + pr(pnode(d, v)) + ")(" + pr(pnode(poly, v)) + ")" + rs)
        say(ind + " So it = " + pr(pnode(poly, v)) + " +")
        say(ind + "   (" + pr(pnode(num, v)) + ")/(" + pr(pnode(d, v)) + ")")
    # multiplicities
    mult = {}
    order = []
    for rt in roots:
        k = rt.key()
        if k in mult:
            mult[k][1] += 1
        else:
            mult[k] = [rt, 1]
            order.append(k)
    # leading constant so d = L' * prod (qx - p)^m
    prod = [Q(1)]
    for k in order:
        rt, m = mult[k]
        prod = pmul(prod, ppow([Q(-rt.n), Q(rt.d)], m))
    Lc = d[-1].over(prod[-1])
    fs = ""
    for k in order:
        rt, m = mult[k]
        fs += "(" + lin_str(rt) + ")" + ("" if m == 1 else "^" + str(m))
    say(ind + "Factorise denominator:")
    say(ind + " " + pr(pnode(d, v)) + " = " + ("" if Lc.eq(1) else str(Lc)) + fs)
    if pdeg(num) < 0:
        coeffs = []
        unknowns = []
    else:
        unknowns = []
        for k in order:
            rt, m = mult[k]
            for j in range(1, m + 1):
                unknowns.append((rt, j))
        names = "ABCDEFGH"
        form = ""
        for i in range(len(unknowns)):
            rt, j = unknowns[i]
            form += (" + " if form else "") + names[i] + "/(" + lin_str(rt) + ")" + ("" if j == 1 else "^" + str(j))
        say(ind + "Partial fractions:")
        say(ind + " (" + pr(pnode(num, v)) + ")/(" + pr(pnode(d, v)) + ")")
        say(ind + "  = " + form)
        # each unknown multiplies d / (qx-p)^j
        cols = []
        for (rt, j) in unknowns:
            f, _ = pdivmod(d, ppow([Q(-rt.n), Q(rt.d)], j))
            cols.append(f)
        say(ind + "Multiply through by the")
        say(ind + "denominator, then:")
        # cover-up for highest power of each factor
        known = {}
        for i in range(len(unknowns)):
            rt, j = unknowns[i]
            if j == mult[rt.key()][1]:
                lhs = peval(num, rt)
                cf = peval(cols[i], rt)
                if not cf.zero():
                    val = lhs.over(cf)
                    known[i] = val
                    say(ind + " " + v + " = " + str(rt) + ": " + str(lhs) + " = " + str(cf) + names[i])
                    say(ind + "   " + names[i] + " = " + str(val))
        # remaining unknowns by comparing coefficients
        n_u = len(unknowns)
        rows = []
        rhs = []
        size = pdeg(d)
        for pwr in range(size):
            row = []
            for i in range(n_u):
                row.append(cols[i][pwr] if pwr < len(cols[i]) else Q(0))
            rows.append(row)
            rhs.append(num[pwr] if pwr < len(num) else Q(0))
        sol = solve_lin(rows[:n_u], rhs[:n_u])
        if sol is None:
            return None
        rest_idx = [i for i in range(n_u) if i not in known]
        if rest_idx:
            say(ind + " Comparing coefficients:")
            for i in rest_idx:
                say(ind + "   " + names[i] + " = " + str(sol[i]))
        coeffs = sol
        form2 = ""
        for i in range(n_u):
            rt, j = unknowns[i]
            c = sol[i]
            if c.zero():
                continue
            fac = "(" + lin_str(rt) + ")" + ("" if j == 1 else "^" + str(j))
            if c.d == 1:
                t = str(abs(c.n)) + "/" + fac
            else:
                t = str(abs(c.n)) + "/(" + str(c.d) + fac + ")"
            if form2 == "":
                form2 = ("-" if c.neg() else "") + t
            else:
                form2 += (" - " if c.neg() else " + ") + t
        if pdeg(poly) >= 0:
            ps = pr(pnode(poly, v))
            form2 = ps + (" " + form2 if form2.startswith("-") else " + " + form2)
            form2 = form2.replace(" -", " - ", 1) if " -" in form2 and " - " not in form2 else form2
        say(ind + "So the fraction =")
        say(ind + " " + form2)
    return poly, unknowns, coeffs


def irreducible(n, d, v, ind, ig):
    # n/d with d a quadratic that has no real roots:
    # divide if top-heavy, then numerator = k(d') + m
    D = pnode(d, v)
    parts = []
    if pdeg(n) <= 0:
        return None   # k/(quadratic): left to the arctan rule
    if pdeg(n) >= 2:
        poly, n = pdivmod(n, d)
        say(ind + "Top-heavy: divide first")
        say(ind + " = " + pr(simp(add([pnode(poly, v), mul([pnode(n, v), pw(D, N(-1))])]))))
        R = ig(pnode(poly, v), v, len(ind) + 1)
        if R is None:
            return None
        parts.append(R)
    n = n + [Q(0)] * (2 - len(n))
    dd = [d[1], Q(2).times(d[2])]
    k = n[1].over(dd[1])
    m = n[0] - k.times(dd[0])
    if not k.zero():
        ks_ = str(k) if (k.isint() and not k.neg()) else "(" + str(k) + ")"
        say(ind + "Numerator = " + ks_ + "(" + pr(pnode(dd, v)) + ")" +
            (" + " + str(m) if not m.zero() else ""))
        say(ind + " (" + pr(pnode(dd, v)) + " is the derivative")
        say(ind + "  of the bottom: f'/f -> ln)")
        parts.append(simp(mul([N(k), fn("lnabs", D)])))
        say(ind + " int " + ks_ + " f'/f = " + pr(parts[-1]))
    if not m.zero():
        R = ig(simp(mul([N(m), pw(D, N(-1))])), v, len(ind) + 1)
        if R is None:
            return None
        parts.append(R)
    return simp(add(parts)) if parts else ZERO


def integrate_rational(e, v, ind, ig):
    # returns antiderivative node or None, narrating partial fractions
    res = decompose(e, v, ind, ig)
    if res is None:
        return None
    if res[0] == "done":
        return res[1]
    poly, unknowns, coeffs = res
    say(ind + "Integrate each part:")
    parts = []
    if pdeg(poly) >= 0:
        P = pnode(poly, v)
        R = ig(P, v, len(ind) + 1)
        if R is None:
            return None
        parts.append(R)
    for i in range(len(unknowns)):
        rt, j = unknowns[i]
        c = coeffs[i]
        if c.zero():
            continue
        L = lin_node(rt, v)
        q = Q(rt.d)
        if j == 1:
            R = simp(mul([N(c.over(q)), fn("lnabs", L)]))
            say(ind + " int " + str(c) + "/(" + lin_str(rt) + ") = " + pr(R))
        else:
            R = simp(mul([N(c.over(q.times(1 - j))), pw(L, N(1 - j))]))
            say(ind + " int " + str(c) + "/(" + lin_str(rt) + ")^" + str(j) + " = " + pr(R))
        parts.append(R)
    return simp(add(parts))
