# frac.py - exact fractions (MicroPython has no fractions module)

import math
try:
    from ALEVEL.kit import echo, readln
except ImportError:
    from kit import echo, readln


def _floor(x):
    i = int(x)
    return i - 1 if x < i else i


def gcd(a, b):
    a = abs(a)
    b = abs(b)
    while b:
        a, b = b, a % b
    return a


class Q:
    def __init__(self, n, d=1):
        if d == 0:
            raise ZeroDivisionError("x/0")
        if d < 0:
            n = -n
            d = -d
        g = gcd(n, d)
        if g > 1:
            n //= g
            d //= g
        self.n = n
        self.d = d

    def __add__(self, o):
        o = toQ(o)
        return Q(self.n * o.d + o.n * self.d, self.d * o.d)

    def __sub__(self, o):
        o = toQ(o)
        return Q(self.n * o.d - o.n * self.d, self.d * o.d)

    # Casio's Python only lets user types use + - and comparisons,
    # so multiply, divide and negate are ordinary methods.
    def times(self, o):
        o = toQ(o)
        return Q(self.n * o.n, self.d * o.d)

    def over(self, o):
        o = toQ(o)
        return Q(self.n * o.d, self.d * o.n)

    def negate(self):
        return Q(-self.n, self.d)

    def pw(self, k):
        if k >= 0:
            return Q(self.n ** k, self.d ** k)
        return Q(self.d ** (-k), self.n ** (-k))

    def zero(self):
        return self.n == 0

    def isint(self):
        return self.d == 1

    def neg(self):
        return self.n < 0

    def f(self):
        return self.n / self.d

    def eq(self, o):
        o = toQ(o)
        return self.n == o.n and self.d == o.d

    def lt(self, o):
        o = toQ(o)
        return self.n * o.d < o.n * self.d

    def ab(self):
        return Q(abs(self.n), self.d)

    def key(self):
        return (self.n, self.d)

    def __str__(self):
        if self.d == 1:
            return str(self.n)
        return str(self.n) + "/" + str(self.d)


def toQ(x):
    if isinstance(x, Q):
        return x
    if isinstance(x, int):
        return Q(x, 1)
    return frac_of(x)


def frac_of(x, maxd=10000):
    # best fraction with denominator <= maxd (continued fractions)
    if x == int(x):
        return Q(int(x), 1)
    h0, h1 = 0, 1
    k0, k1 = 1, 0
    y = x
    for i in range(30):
        a = int(_floor(y))
        h0, h1 = h1, a * h1 + h0
        k0, k1 = k1, a * k1 + k0
        if k1 > maxd:
            h1, k1 = h0, k0
            break
        if abs(y - a) < 1e-12:
            break
        y = 1 / (y - a)
        if abs(h1 / k1 - x) < 1e-12:
            break
    return Q(h1, k1)


def exact(x, maxd=1000):
    # fraction if x is (almost exactly) a simple fraction, else None
    q = frac_of(x, maxd)
    if abs(q.f() - x) < 1e-9 * (1 + abs(x)):
        return q
    return None


def iroot(v, k):
    s = 1
    if v < 0:
        if k % 2 == 0:
            return None
        s = -1
        v = -v
    r = int(round(v ** (1.0 / k)))
    for c in (r - 1, r, r + 1):
        if c >= 0 and c ** k == v:
            return s * c
    return None


def qroot(x, k):
    if k == 1:
        return x
    a = iroot(x.n, k)
    b = iroot(x.d, k)
    if a is None or b is None:
        return None
    return Q(a, b)


def parseQ(s):
    # exact fraction from text like -3/4, 2.5, 7, 1.5e-3
    try:
        from ALEVEL import kit
    except ImportError:
        import kit
    s = kit.norm(s).strip().replace(" ", "").lower()
    if "/" in s:
        a, b = s.split("/", 1)
        return parseQ(a).over(parseQ(b))
    neg = s.startswith("-")
    if neg or s.startswith("+"):
        s = s[1:]
    t = 0
    if "e" in s:
        s, t = s.split("e")
        t = int(t)
    if "." in s:
        ip, fp = s.split(".", 1)
        q = Q(int((ip or "0") + fp), 10 ** len(fp))
    else:
        q = Q(int(s), 1)
    if t:
        q = q.times(Q(10).pw(t))
    return q.negate() if neg else q


def ask(prompt, blank=False):
    # read an exact number: 3, -2/5, 0.25, (-3), 2^-1
    while True:
        s = readln(prompt).strip()
        if s == "" and blank:
            return None
        try:
            return parseQ(s)
        except Exception:
            pass
        try:
            try:
                from ALEVEL import core
            except ImportError:
                import core
            e = core.simp(core.parse(s))
            if e[0] == "n":
                return e[1]
        except Exception:
            pass
        echo("Use a number or fraction, e.g. -3/4")


def surd(q):
    # sqrt(q) = k sqrt(m) with k a fraction and m a square-free whole number
    if q.neg():
        return None
    n = q.n * q.d          # sqrt(n/d) = sqrt(n d)/d
    k = 1
    i = 2
    while i * i <= n and i < 3000:   # (bounded: huge numbers stay as they are)
        while n % (i * i) == 0:
            n //= i * i
            k *= i
        i += 1
    return Q(k, q.d), n


def sqrt_txt(q):
    k, m = surd(q)
    if m == 1:
        return str(k)
    s = "sqrt(" + str(m) + ")"
    if k.eq(1):
        return s
    if k.d == 1:
        return str(k.n) + s
    return ("" if k.n == 1 else str(k.n)) + s + "/" + str(k.d)


def br(q):
    # bracket a negative or fractional number used as a divisor
    return str(q) if (q.isint() and not q.neg()) else "(" + str(q) + ")"


def quad_roots(a, b, c, var="x", say=None):
    # exact roots of ax^2 + bx + c = 0 with working; returns floats
    a, b, c = toQ(a), toQ(b), toQ(c)
    D = b.times(b) - Q(4).times(a).times(c)
    if say:
        say(" a=" + str(a) + ", b=" + str(b) + ", c=" + str(c))
        say(" b^2 - 4ac = (" + str(b) + ")^2 - 4(" + str(a) + ")(" + str(c) + ")")
        say("   = " + str(D))
    if D.neg():
        if say:
            say(" < 0: no real roots")
        return []
    two_a = Q(2).times(a)
    if D.zero():
        r = b.negate().over(two_a)
        if say:
            say(" = 0: one repeated root")
            say(" " + var + " = -b/2a = " + str(r))
        return [r.f()]
    k, m = surd(D)
    if m == 1:
        r1 = (b.negate() + k).over(two_a)
        r2 = (b.negate() - k).over(two_a)
        if say:
            say(" " + var + " = (" + str(b.negate()) + " +/- " + str(k) + ")/" + br(two_a))
            if D.zero():
                say(" " + var + " = " + str(r1) + " (repeated)")
            else:
                say(" " + var + " = " + str(r1) + " or " + str(r2))
        return [r1.f()] if D.zero() else sorted([r1.f(), r2.f()])
    # irrational: (-b +/- k sqrt(m))/2a, cancel common factor
    p, s, d = b.negate(), k, two_a
    L = 1
    for x in (p, s, d):
        L = L * x.d // gcd(L, x.d)
    P, S, Dd = p.times(L).n, s.times(L).n, d.times(L).n
    g = gcd(gcd(P, S), Dd)
    P, S, Dd = P // g, S // g, Dd // g
    if Dd < 0:
        P, S, Dd = -P, S, -Dd
    rt = "sqrt(" + str(m) + ")"
    st = rt if S == 1 else str(S) + rt
    if say:
        say(" " + var + " = (" + str(b.negate()) + " +/- sqrt(" + str(D) + "))/" + br(two_a))
        if sqrt_txt(D) != "sqrt(" + str(D) + ")":
            say("   sqrt(" + str(D) + ") = " + sqrt_txt(D))
        if Dd == 1:
            say(" " + var + " = " + (str(P) + " +/- " if P else "+/-") + st)
        else:
            say(" " + var + " = (" + (str(P) + " +/- " if P else "+/-") + st + ")/" + str(Dd))
    v1 = (P + S * math.sqrt(m)) / Dd
    v2 = (P - S * math.sqrt(m)) / Dd
    if say:
        say("   = " + ("%.6g" % v1) + " or " + ("%.6g" % v2))
    return sorted([v1, v2])


def ptxt(cs, v="x"):
    # polynomial text from coefficients, highest power first: 2x^2 - x + 3
    n = len(cs) - 1
    s = ""
    for i in range(len(cs)):
        c = toQ(cs[i])
        p = n - i
        if c.zero():
            continue
        m = c.ab()
        ms = str(m)
        if p and m.d != 1:
            ms = "(" + ms + ")"
        body = ("" if (m.eq(1) and p) else ms) + ((v + ("^" + str(p) if p > 1 else "")) if p else "")
        s += (" - " if c.neg() else " + ") + body
    if s == "":
        return "0"
    return s[3:] if s.startswith(" + ") else "-" + s[3:]
