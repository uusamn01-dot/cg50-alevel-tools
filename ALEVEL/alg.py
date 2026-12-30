# alg.py - polynomials and algebraic fractions (A level Maths)
# Long division, factor/remainder theorem, factorising, solving,
# simplifying fractions, partial fractions, unknown coefficients.
try:
    from ALEVEL import kit
    from ALEVEL import cas
    from ALEVEL import pfrac
    from ALEVEL import lin
    from ALEVEL.kit import say, show, choose, settings
    from ALEVEL.frac import Q, ask, quad_roots
    from ALEVEL.cas import (get_expr, pr, V, N, simp, subst)
    from ALEVEL.kit import echo, readln
except ImportError:
    import kit
    import cas
    import pfrac
    import lin
    from kit import say, show, choose, settings
    from frac import Q, ask, quad_roots
    from cas import get_expr, pr, V, N, simp, subst
    from kit import echo, readln

X = "x"


def P(p):
    return pr(pfrac.pnode(p, X))


def poly_in(prompt):
    while True:
        e = get_expr(prompt)
        r = pfrac.ratio(e, X)
        if r and pfrac.pdeg(r[1]) == 0:
            return [c.over(r[1][0]) for c in r[0]]
        echo("Needs a polynomial in x")


def sub_line(p, a):
    # f(a) = 2(3)^3 - 4(3) + 1 ... = value
    ts = ""
    for k in range(len(p) - 1, -1, -1):
        c = p[k]
        if c.zero():
            continue
        av = "(" + str(a) + ")" if (a.neg() or not a.isint()) else str(a)
        body = (av + ("" if k == 1 else "^" + str(k))) if k else ""
        ca = c.ab()
        piece = (str(ca) if (not ca.eq(1) or k == 0) else "") + body
        if ts == "":
            ts = ("-" if c.neg() else "") + piece
        else:
            ts += (" - " if c.neg() else " + ") + piece
    return ts


def divide(p, d, quiet=False):
    # long division with each step shown; returns (quotient, remainder)
    q = [Q(0)] * max(1, len(p) - len(d) + 1)
    r = list(p)
    dd = pfrac.pdeg(d)
    lead = d[dd]
    while pfrac.pdeg(r) >= dd and pfrac.pdeg(r) >= 0:
        k = pfrac.pdeg(r) - dd
        c = r[pfrac.pdeg(r)].over(lead)
        q[k] = c
        t = [Q(0)] * k + [c]
        prod = pfrac.pmul(t, d)
        if not quiet:
            say(" " + P([Q(0)] * pfrac.pdeg(r) + [r[pfrac.pdeg(r)]]) + " / " + P([Q(0)] * dd + [lead]) + " = " + P(t))
            say("  (" + P(t) + ")(" + P(d) + ") = " + P(prod))
        r = pfrac.padd(r, pfrac.pneg(prod))
        if not quiet:
            say("  subtract -> " + P(r))
    return pfrac.trim(q), pfrac.trim(r)


def m_divide():
    p = poly_in("Divide f(x) = ")
    d = poly_in("by g(x) = ")
    say("(" + P(p) + ") / (" + P(d) + ")")
    q, r = divide(p, d)
    say("Quotient = " + P(q))
    say("Remainder = " + P(r))
    say("So " + P(p) + " = (" + P(d) + ")(" + P(q) + ")" + ("" if pfrac.pdeg(r) < 0 else " + " + P(r)))
    show()


def m_factor_thm():
    p = poly_in("f(x) = ")
    echo("Divisor (bx - c): enter b, c")
    b = ask("b [1] = ", True) or Q(1)
    c = ask("c = ")
    a = c.over(b)
    say("Divisor " + P([c.negate(), b]) + " = 0 when x = " + str(a))
    say("Remainder theorem: remainder = f(" + str(a) + ")")
    say(" f(" + str(a) + ") = " + sub_line(p, a))
    v = pfrac.peval(p, a)
    say("        = " + str(v))
    if v.zero():
        say("Remainder 0, so (" + P([c.negate(), b]) + ") IS a factor")
    else:
        say("Remainder " + str(v) + " (not 0), so NOT a factor")
    show()


def factorise(p):
    # narrated full factorisation; returns (rational roots, leftover)
    roots = []
    rest = pfrac.trim(p)
    while pfrac.pdeg(rest) >= 3:
        found = None
        L = 1
        for c in rest:
            L = L * c.d // cas.gcd(L, c.d)
        ip = [c.times(L).n for c in rest]
        cands = []
        if ip[0] == 0:
            cands = [Q(0)]
        else:
            for pq in pfrac.divisors(ip[0]):
                for qq in pfrac.divisors(ip[-1]):
                    for s in (1, -1):
                        r = Q(s * pq, qq)
                        if not any([r.eq(x) for x in cands]):
                            cands.append(r)
        cands.sort(key=lambda r: (abs(r.n) + r.d, r.d, r.neg()))
        cands = cands[:3000]
        say("Try factor theorem on " + P(rest) + ":")
        for r in cands[:12]:
            v = pfrac.peval(rest, r)
            say(" f(" + str(r) + ") = " + str(v) + ("  <- factor!" if v.zero() else ""))
            if v.zero():
                found = r
                break
        if found is None:
            for r in cands[12:]:
                if pfrac.peval(rest, r).zero():
                    found = r
                    say(" f(" + str(r) + ") = 0  <- factor!")
                    break
        if found is None:
            say(" no rational roots")
            break
        f = [Q(-found.n), Q(found.d)]
        say("Divide by (" + P(f) + "):")
        rest, rm = divide(rest, f, True)
        say(" = (" + P(f) + ")(" + P(rest) + ")")
        roots.append(found)
    return roots, rest


def nice_num(x):
    # exact fraction when the root is rational, else 6 s.f.
    try:
        from ALEVEL.frac import frac_of
    except ImportError:
        from frac import frac_of
    q = frac_of(x, 1000)
    return str(q) if abs(q.f() - x) < 1e-9 else "%.6g" % x


def m_solve():
    p = poly_in("f(x) = ")
    say("Solve " + P(p) + " = 0")
    roots, rest = factorise(p)
    xs = [r.f() for r in roots]
    if pfrac.pdeg(rest) == 2:
        say("Quadratic factor " + P(rest) + ":")
        xs += quad_roots(rest[2], rest[1], rest[0], "x", say)
    elif pfrac.pdeg(rest) == 1:
        r = rest[0].negate().over(rest[1])
        say("Linear factor: x = " + str(r))
        xs.append(r.f())
    elif pfrac.pdeg(rest) > 2:
        say("Remaining factor has no rational roots - use numeth.py")
    if pfrac.pdeg(rest) == 2:
        r2, left = pfrac.rat_roots(rest)
        if len(r2) == 2:
            k = rest[2].over(r2[0].d * r2[1].d)
            roots = roots + r2
            rest = [k]
    fs = "".join(["(" + P([Q(-r.n), Q(r.d)]) + ")" for r in roots])
    if pfrac.pdeg(rest) >= 1:
        fs += "(" + P(rest) + ")"
    elif not rest[0].eq(1):
        fs = str(rest[0]) + fs
    say("Factorised: " + fs)
    xs = sorted(set([round(x, 10) for x in xs]))
    say("ROOTS: " + ", ".join([nice_num(x) for x in xs]))
    show()


def fac(p):
    # (constant, factor text) for polynomial p, e.g. (2, "(x - 1)(x + 3)")
    p = pfrac.trim(p)
    if pfrac.pdeg(p) <= 0:
        return p[0], ""
    roots, rest = pfrac.rat_roots(p)
    K = rest[-1]
    rest = [c.over(K) for c in rest]
    L = 1
    for c in rest:
        L = L * c.d // cas.gcd(L, c.d)
    rest = [c.times(L) for c in rest]
    K = K.over(L)
    out = ""
    seen = []
    for r in roots:
        if any([r.eq(x) for x in seen]):
            continue
        seen.append(r)
        m = len([x for x in roots if x.eq(r)])
        K = K.over(Q(r.d).pw(m))
        t = P([Q(-r.n), Q(r.d)])
        out += (t if t == X else "(" + t + ")") + ("^" + str(m) if m > 1 else "")
    if pfrac.pdeg(rest) >= 1:
        out += "(" + P(rest) + ")"
    return K, out


def fac_txt(p):
    K, f = fac(p)
    if f == "":
        return str(K)
    return ("" if K.eq(1) else ("-" if K.eq(-1) else str(K))) + f


def nfac(t):
    # how many factors are multiplied together in text like 2x(x + 1)^2
    n = 0
    dep = 0
    prev = ""
    for ch in t:
        if ch == "(":
            if dep == 0 and prev not in ("^",):
                n += 1
            dep += 1
        elif ch == ")":
            dep -= 1
        elif dep == 0 and (ch.isdigit() or ch.isalpha()) and not (prev.isdigit() or prev.isalpha() or prev == "^"):
            n += 1
        prev = ch
    return n


def m_simplify():
    e = get_expr("Fraction(s) in x: ")
    r = pfrac.ratio(e, X)
    if r is None:
        echo("Not a rational expression")
        return
    n, d = r
    say("As one fraction:")
    say(" (" + P(n) + ")/(" + P(d) + ")")
    say("Factorise top and bottom:")
    say(" top = " + fac_txt(n))
    say(" bottom = " + fac_txt(d))
    g = pfrac.pgcd(n, d)
    if pfrac.pdeg(g) >= 1:
        say("Cancel common factor " + fac(g)[1])
        n, _ = pfrac.pdivmod(n, g)
        d, _ = pfrac.pdivmod(d, g)
    Kn, fn_ = fac(n)
    Kd, fd = fac(d)
    K = Kn.over(Kd)
    sign = "-" if K.neg() else ""
    K = K.ab()
    top = (str(K.n) if (K.n != 1 or not fn_) else "") + fn_
    bot = (str(K.d) if K.d != 1 else "") + fd
    if bot == "":
        res = sign + top
    else:
        if nfac(bot) > 1:
            bot = "(" + bot + ")"
        res = sign + top + "/" + bot
    say("ANSWER: " + res)
    show()


def m_pfrac():
    e = get_expr("Fraction in x: ")
    cas.MAINV[0] = X
    res = pfrac.decompose(e, X, " ")
    if res is None:
        say("Can't split this into linear partial fractions")
    show()


def m_unknowns():
    echo("Polynomial with unknown a, b")
    echo("e.g. x^3 + ax^2 + bx - 6")
    e = get_expr("f(x) = ")
    names = [v for v in ("a", "b", "c") if cas.has(e, v)]
    rows = []
    rhs = []
    for i in range(len(names)):
        echo("Condition " + str(i + 1) + ": divisor (px - q)")
        pp = ask(" p [1] = ", True) or Q(1)
        q = ask(" q = ")
        rem = ask(" remainder (0 = factor) = ")
        xv = q.over(pp)
        val = simp(subst(e, X, N(xv)))
        say("f(" + str(xv) + ") = " + pr(val) + " = " + str(rem))
        base = simp(val)
        for nm in names:
            base = simp(subst(base, nm, N(0)))
        row = []
        for nm in names:
            t = val
            for o in names:
                t = simp(subst(t, o, N(1) if o == nm else N(0)))
            row.append(t[1] - base[1])
        rows.append(row)
        rhs.append(rem - base[1])
    say("Solve simultaneously:")
    sol = lin.solve(rows, rhs, names)
    if sol:
        say("SO: " + ", ".join([names[i] + " = " + str(sol[i]) for i in range(len(names))]))
        f2 = e
        for i in range(len(names)):
            f2 = subst(f2, names[i], N(sol[i]))
        say("f(x) = " + pr(simp(f2)))
    show()


PROOFS = [
    ("sqrt 2 irrational", [
        "Assume sqrt2 IS rational:",
        " sqrt2 = a/b, a and b whole numbers",
        " with no common factor (simplest form).",
        "Square: 2 = a^2/b^2, so a^2 = 2b^2.",
        "So a^2 is even, so a is even:",
        " let a = 2k.",
        "Then 4k^2 = 2b^2, so b^2 = 2k^2:",
        " b^2 is even, so b is even.",
        "a and b are both even: they share",
        " the factor 2. This CONTRADICTS",
        " a/b being in simplest form.",
        "So sqrt2 is irrational."]),
    ("sqrt p irrational", None),
    ("Infinitely many primes", [
        "Assume there are FINITELY many",
        " primes: p1, p2, ..., pn (all of them).",
        "Let N = p1 p2 ... pn + 1.",
        "Dividing N by any pi leaves",
        " remainder 1, so no pi divides N.",
        "So N is either prime itself, or has",
        " a prime factor not in the list.",
        "Either way there is a prime not in",
        " the list: CONTRADICTION.",
        "So there are infinitely many primes."]),
    ("n^2 even => n even", [
        "Assume n^2 is even but n is ODD:",
        " n = 2k + 1 for an integer k.",
        "n^2 = 4k^2 + 4k + 1",
        "    = 2(2k^2 + 2k) + 1, which is odd.",
        "This CONTRADICTS n^2 being even.",
        "So if n^2 is even, n is even.",
        "(Same idea: n^2 odd => n odd,",
        " and 3 | n^2 => 3 | n.)"]),
    ("No ints: pa + qb = 1", None),
    ("log2(3) irrational", [
        "Assume log2(3) = a/b, a, b positive",
        " whole numbers.",
        "Then 2^(a/b) = 3, so 2^a = 3^b.",
        "2^a is even (a >= 1); 3^b is odd.",
        "Even = odd: CONTRADICTION.",
        "So log2(3) is irrational."]),
    ("Rational + irrational", [
        "a rational, b irrational. Assume",
        " a + b = c is RATIONAL.",
        "Then b = c - a: a rational minus a",
        " rational is rational (p/q - r/s =",
        " (ps - qr)/qs).",
        "So b is rational: CONTRADICTION.",
        "So a + b is irrational."]),
    ("No greatest even", [
        "Assume there is a greatest even",
        " number, N = 2k.",
        "N + 2 = 2(k + 1) is even and",
        " bigger than N: CONTRADICTION.",
        "So there is no greatest even number."]),
    ("How to write one", [
        "PROOF BY CONTRADICTION:",
        "1. 'Assume the opposite is true.'",
        "2. Write it in algebra (a/b in",
        " lowest terms, n = 2k + 1, finite",
        " list p1..pn).",
        "3. Use logic/algebra until you reach",
        " something impossible.",
        "4. Say clearly: 'this contradicts",
        " ...', so the assumption is false",
        " and the statement is TRUE."]),
]


def m_proof():
    j = choose("Which proof?", [p[0] for p in PROOFS])
    name, lines = PROOFS[j - 1]
    if j == 2:
        p = kit.whole("prime p = ", 2, 9999)
        P = str(p)
        lines = ["Assume sqrt" + P + " = a/b, simplest form",
                 " (a, b share no factor).",
                 "Square: a^2 = " + P + "b^2.",
                 "So " + P + " divides a^2. " + P + " is prime,",
                 " so " + P + " divides a: a = " + P + "k.",
                 "Then " + str(p * p) + "k^2 = " + P + "b^2,",
                 " so b^2 = " + P + "k^2: " + P + " divides b.",
                 "a and b share the factor " + P + ":",
                 " CONTRADICTION.",
                 "So sqrt" + P + " is irrational."]
    elif j == 5:
        pq = kit.numsn("p, q (e.g. 6,9) = ", 2)
        a, b = int(pq[0]), int(pq[1])
        g = cas.gcd(abs(a), abs(b))
        if g < 2:
            lines = ["hcf(" + str(a) + ", " + str(b) + ") = 1, so whole",
                     "numbers DO exist: no proof here."]
        else:
            lines = ["Assume whole numbers a, b exist with",
                     " " + str(a) + "a + " + str(b) + "b = 1.",
                     "LHS = " + str(g) + "(" + str(a // g) + "a + " + str(b // g) + "b), a",
                     " multiple of " + str(g) + ".",
                     "So 1 is a multiple of " + str(g) + ", i.e.",
                     " 1/" + str(g) + " = " + str(a // g) + "a + " + str(b // g) + "b is a",
                     " whole number: CONTRADICTION.",
                     "So no such whole numbers exist."]
    say(name.upper())
    for t in lines:
        say(t)
    show()


def main():
    cas.MAINV[0] = X
    kit.menu("== ALGEBRA ==", [("Long division", m_divide),
                               ("Factor/remainder", m_factor_thm),
                               ("Factorise + solve", m_solve),
                               ("Simplify fraction", m_simplify),
                               ("Partial fractions", m_pfrac),
                               ("Find unknown a, b", m_unknowns),
                               ("Proof (contradict)", m_proof)])


kit.start(main)   # menu.py and test.py start tools themselves
