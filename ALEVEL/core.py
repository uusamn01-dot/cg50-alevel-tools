# core.py - expression engine: parser, simplifier, printer, evaluation
# and rearranging. Used by the physics formula tools and by cas.py.

import math

try:
    from ALEVEL import kit
    from ALEVEL.kit import (OUT, say, show, choose, fmt)
    from ALEVEL.frac import (Q, gcd, toQ, frac_of, iroot, qroot)
    from ALEVEL.kit import echo, readln
except ImportError:
    import kit
    from kit import OUT, say, show, choose, fmt
    from frac import Q, gcd, toQ, frac_of, iroot, qroot
    from kit import echo, readln


# ======================= expression nodes =======================
# ('n', Q) number      ('v', name) variable     ('c', 'e'|'pi')
# ('+', [terms])       ('*', [factors])         ('^', base, exp)
# ('f', name, arg)  name: sin cos tan sec cosec cot ln lnabs

def N(q):
    return ("n", toQ(q))


ZERO = ("n", Q(0))
ONE = ("n", Q(1))
EC = ("c", "e")
PI = ("c", "pi")


def V(name):
    return ("v", name)


def add(ts):
    return ("+", list(ts))


def mul(fs):
    return ("*", list(fs))


def pw(b, e):
    return ("^", b, e)


def fn(name, a):
    return ("f", name, a)


def neg(e):
    return mul([N(-1), e])


def sub(a, b):
    return add([a, neg(b)])


def div(a, b):
    return mul([a, pw(b, N(-1))])


def isnum(e):
    return e[0] == "n"


def isq(e, q):
    return e[0] == "n" and e[1].eq(q)


def has(e, v):
    t = e[0]
    if t == "v":
        return e[1] == v
    if t == "n" or t == "c" or t == "l":
        return False
    if t == "+" or t == "*":
        for a in e[1]:
            if has(a, v):
                return True
        return False
    if t == "^":
        return has(e[1], v) or has(e[2], v)
    return has(e[2], v)


def has_var(e):
    t = e[0]
    if t == "v":
        return True
    if t == "n" or t == "c" or t == "l":
        return False
    if t == "+" or t == "*":
        for a in e[1]:
            if has_var(a):
                return True
        return False
    if t == "^":
        return has_var(e[1]) or has_var(e[2])
    return has_var(e[2])


def ks(e):
    t = e[0]
    if t == "n":
        return "n" + str(e[1])
    if t == "v" or t == "c" or t == "l":
        return t + e[1]
    if t == "+" or t == "*":
        return t + "(" + ",".join([ks(a) for a in e[1]]) + ")"
    if t == "^":
        return "^(" + ks(e[1]) + "," + ks(e[2]) + ")"
    return "f" + e[1] + "(" + ks(e[2]) + ")"


def same(a, b):
    return ks(a) == ks(b)


# ======================= simplifier =======================

MAINV = ["x"]   # main variable for ordering terms (shared list)


def _reset():
    # each menu action starts clean (no state left by the last one)
    MAINV[0] = "x"
    NODIST[0] = False


kit.HOOKS.append(_reset)
NODIST = [False]   # True: keep sqrt(GMm/F) whole when rearranging


def split_coef(a):
    if a[0] == "*" and a[1] and a[1][0][0] == "n":
        rest = a[1][1:]
        if len(rest) == 1:
            return a[1][0][1], rest[0]
        return a[1][0][1], ("*", rest)
    if a[0] == "n":
        return a[1], ONE
    return Q(1), a


def deg(a):
    # degree of MAINV in a monomial-like term (for ordering)
    t = a[0]
    if t == "v":
        return 1 if a[1] == MAINV[0] else 0
    if t == "^" and a[1] == ("v", MAINV[0]) and a[2][0] == "n":
        return a[2][1].f()
    if t == "*":
        s = 0
        for f in a[1]:
            s += deg(f)
        return s
    return 0


def rank(f):
    t = f[0]
    if t == "n":
        return 0
    if t == "c" or t == "l":
        return 1
    b = f[1] if t == "^" else f
    if b[0] == "v":
        return 6 if b[1] == "dy/dx" else 2
    if b == EC:
        return 3
    if b[0] == "c" or b[0] == "l":
        return 1
    if b[0] == "f" or t == "f":
        return 4
    if b[0] == "n":
        return 3 if (t == "^" and f[2][0] != "n") else 1   # x 2^x
    if b[0] == "+":
        # brackets before functions: 10(2x + 1)^4 ln(x)
        return 3.4 if t == "^" else 3.5
    return 5


def s_add(ts):
    flat = []
    for a in ts:
        if a[0] == "+":
            flat.extend(a[1])
        elif (a[0] == "*" and len(a[1]) == 2 and a[1][0][0] == "n"
              and a[1][1][0] == "+"):
            # c(p + q) inside a sum -> cp + cq
            for t in a[1][1][1]:
                flat.append(s_mul([a[1][0], t]))
        else:
            flat.append(a)
    const = Q(0)
    groups = {}
    order = []
    for a in flat:
        if a[0] == "n":
            const = const + a[1]
            continue
        c, r = split_coef(a)
        k = ks(r)
        if k in groups:
            groups[k][0] = groups[k][0] + c
        else:
            groups[k] = [c, r]
            order.append(k)
    out = []
    for k in order:
        c, r = groups[k]
        if c.zero():
            continue
        if c.eq(1):
            out.append(r)
        elif r[0] == "*":
            out.append(("*", [N(c)] + r[1]))
        else:
            out.append(("*", [N(c), r]))
    if not const.zero():
        out.append(N(const))
    out.sort(key=lambda a: (-deg(a), 1 if is_neg(a) else 0, ks(a)))
    if not out:
        return ZERO
    if len(out) == 1:
        return out[0]
    return ("+", out)


def s_mul(fs):
    flat = []
    for a in fs:
        if a[0] == "*":
            flat.extend(a[1])
        else:
            flat.append(a)
    coef = Q(1)
    bases = {}
    order = []
    for f in flat:
        if f[0] == "n":
            coef = coef.times(f[1])
            continue
        if f[0] == "^":
            b, ex = f[1], f[2]
        else:
            b, ex = f, ONE
        k = ks(b)
        if k in bases:
            bases[k][1].append(ex)
        else:
            bases[k] = [b, [ex]]
            order.append(k)
    if coef.zero():
        return ZERO
    out = []
    for k in order:
        b, exs = bases[k]
        ex = exs[0] if len(exs) == 1 else s_add(exs)
        r = s_pow(b, ex)
        if r[0] == "n":
            coef = coef.times(r[1])
        elif r[0] == "*":
            for g in r[1]:
                if g[0] == "n":
                    coef = coef.times(g[1])
                else:
                    out.append(g)
        else:
            out.append(r)
    if coef.zero():
        return ZERO
    # second pass merges any repeated bases produced above
    if len(out) > 1:
        seen = {}
        for g in out:
            b = g[1] if g[0] == "^" else g
            k = ks(b)
            if k in seen:
                return s_mul([N(coef)] + out_merge(out))
            seen[k] = 1
    out.sort(key=lambda f: (rank(f), -deg(f), ks(f)))
    if not out:
        return N(coef)
    if coef.eq(1) and len(out) == 1:
        return out[0]
    if coef.eq(1):
        return ("*", out)
    return ("*", [N(coef)] + out)


def out_merge(out):
    # combine factors sharing a base (rare second pass)
    d = {}
    order = []
    for g in out:
        if g[0] == "^":
            b, ex = g[1], g[2]
        else:
            b, ex = g, ONE
        k = ks(b)
        if k in d:
            d[k][1] = s_add([d[k][1], ex])
        else:
            d[k] = [b, ex]
            order.append(k)
    res = []
    for k in order:
        res.append(s_pow(d[k][0], d[k][1]))
    return res


def s_pow(b, ex):
    if ex[0] == "n":
        q = ex[1]
        if q.zero():
            return ONE
        if q.eq(1):
            return b
        if b[0] == "n":
            bq = b[1]
            if bq.zero():
                if q.neg():
                    raise ZeroDivisionError("0^neg")
                return ZERO
            if bq.eq(1):
                return ONE
            if q.isint():
                return N(bq.pw(q.n))
            ip = q.n // q.d
            if ip != 0 and bq.n > 0:
                # keep the exponent between 0 and 1: 2^(3/2) = 2*2^(1/2)
                return s_mul([N(bq.pw(ip)), s_pow(b, N(q - Q(ip)))])
            r = qroot(bq, q.d)
            if r is not None and not (bq.neg() and q.d % 2 == 0):
                return N(r.pw(q.n))
            # pull out perfect parts, e.g. 8^(1/2) = 2*2^(1/2)
            if bq.isint() and bq.n > 0 and q.d == 2:
                k = 1
                m = bq.n
                i = 2
                while i * i <= m and i < 3000:
                    while m % (i * i) == 0:
                        m //= i * i
                        k *= i
                    i += 1
                if k > 1:
                    return s_mul([N(Q(k).pw(q.n)), ("^", N(m), ex)])
            if bq.d != 1 and q.d == 2:
                # (a/b)^(1/2) = (ab)^(1/2)/b
                return s_mul([N(Q(1, bq.d).pw(q.n)), s_pow(N(bq.n * bq.d), ex)])
            return ("^", b, ex)
        if b[0] == "^" and b[2][0] == "n":
            return s_pow(b[1], N(b[2][1].times(q)))
        if b[0] == "*" and (q.isint() or not NODIST[0]):
            return s_mul([s_pow(f, ex) for f in b[1]])
    if b[0] == "^" and b[2][0] != "n" and ex[0] == "n":
        return s_pow(b[1], s_mul([b[2], ex]))
    if b == EC:
        if ex[0] == "f" and ex[1] == "ln":
            return ex[2]
        if ex[0] == "*":
            c, r = split_coef(ex)
            if r[0] == "f" and r[1] == "ln":
                return s_pow(r[2], N(c))
        if ex[0] == "+":
            # e^(a + ln k) = k e^a
            out = []
            keep = []
            for t in ex[1]:
                c, r = split_coef(t)
                if r[0] == "f" and r[1] == "ln":
                    out.append(s_pow(r[2], N(c)))
                else:
                    keep.append(t)
            if out:
                return s_mul(out + [s_pow(EC, s_add(keep) if len(keep) > 1 else
                                          (keep[0] if keep else ZERO))])
    if b[0] == "n" and b[1].eq(1):
        return ONE
    return ("^", b, ex)


def pi_mult(a):
    # a = k*pi ? return k
    if a == PI:
        return Q(1)
    if a[0] == "n" and a[1].zero():
        return Q(0)
    if a[0] == "*" and len(a[1]) == 2 and a[1][0][0] == "n" and a[1][1] == PI:
        return a[1][0][1]
    return None


def sin_pi(k):
    # exact sin(k*pi) or None
    fl = k.n // k.d
    k = k - Q(2 * (fl // 2))
    sgn = 1
    if not k.lt(1):
        k = k - Q(1)
        sgn = -1
    if Q(1, 2).lt(k):
        k = Q(1) - k
    r = None
    if k.zero():
        r = ZERO
    elif k.eq(Q(1, 6)):
        r = N(Q(1, 2))
    elif k.eq(Q(1, 4)):
        r = ("*", [N(Q(1, 2)), ("^", N(2), N(Q(1, 2)))])
    elif k.eq(Q(1, 3)):
        r = ("*", [N(Q(1, 2)), ("^", N(3), N(Q(1, 2)))])
    elif k.eq(Q(1, 2)):
        r = ONE
    if r is None:
        return None
    if sgn < 0:
        return s_mul([N(-1), r])
    return r


def s_fn(name, a):
    if name == "lnabs" and a[0] == "n" and not a[1].zero():
        return s_fn("ln", N(a[1].ab()))
    if name in ("ln", "lnabs"):
        if isq(a, 1):
            return ZERO
        if a[0] == "^" and a[1][0] == "n" and a[2][0] == "n" and not a[1][1].neg():
            return s_mul([a[2], s_fn("ln", a[1])])
        if name == "lnabs" and not has_var(a):
            try:
                x = ev(a, {})
                if x > 0:
                    return s_fn("ln", a)
                if x < 0:
                    return s_fn("ln", s_mul([N(-1), a]))
            except Exception:
                pass
        if a == EC:
            return ONE
        if a[0] == "^" and a[1] == EC:
            return a[2]
        return ("f", name, a)
    k = pi_mult(a)
    if k is not None:
        s = sin_pi(k)
        c = sin_pi(k + Q(1, 2))
        if s is not None and c is not None:
            try:
                if name == "sin":
                    return s
                if name == "cos":
                    return c
                if name == "tan":
                    return s_mul([s, s_pow(c, N(-1))])
                if name == "cot":
                    return s_mul([c, s_pow(s, N(-1))])
                if name == "sec":
                    return s_pow(c, N(-1))
                if name == "cosec":
                    return s_pow(s, N(-1))
            except ZeroDivisionError:
                pass
    return ("f", name, a)


def simp(e):
    t = e[0]
    if t == "n" or t == "v" or t == "c" or t == "l":
        return e
    if t == "+":
        return s_add([simp(a) for a in e[1]])
    if t == "*":
        return s_mul([simp(a) for a in e[1]])
    if t == "^":
        return s_pow(simp(e[1]), simp(e[2]))
    return s_fn(e[1], simp(e[2]))


# ======================= printer =======================

FN_NAME = {"lnabs": "ln", "cosec": "cosec"}


def is_neg(e):
    c, r = split_coef(e)
    return c.neg()


FNAME = {"sind": "sin", "cosd": "cos", "tand": "tan", "asin": "sin^-1",
         "acos": "cos^-1", "atan": "tan^-1", "asind": "sin^-1",
         "acosd": "cos^-1", "atand": "tan^-1"}


def pr(e):
    t = e[0]
    if t == "n":
        return str(e[1])
    if t == "v" or t == "c" or t == "l":
        return e[1]
    if t == "+":
        s = ""
        ts = e[1]
        if NEST[0] and len(ts) == 2 and is_neg(ts[0]) and not is_neg(ts[1]):
            ts = [ts[1], ts[0]]   # (1 - x^2) rather than (-x^2 + 1)
        for a in ts:
            if s == "":
                s = pr(a)
            elif is_neg(a):
                b = s_mul([N(-1), a])
                s += " - " + ("(" + prn(b) + ")" if b[0] == "+" else pr(b))
            else:
                s += " + " + pr(a)
        return s
    if t == "*" or (t == "^" and e[2][0] == "n" and e[2][1].neg()):
        return pr_mul(e if t == "*" else ("*", [e]))
    if t == "^":
        return pr_pow(e)
    if e[1] == "lnabs":
        return "ln|" + prn(e[2]) + "|"
    return FNAME.get(e[1], e[1]) + "(" + prn(e[2]) + ")"


NEST = [0]


def prn(e):
    # print something that sits inside brackets
    NEST[0] += 1
    try:
        return pr(e)
    finally:
        NEST[0] -= 1


def atom_str(e):
    # factor inside a product
    if e[0] == "+":
        return "(" + prn(e) + ")"
    if e[0] == "n" and (e[1].neg() or not e[1].isint()):
        return "(" + pr(e) + ")"
    return pr(e)


TRIG = ("sin", "cos", "tan", "sec", "cosec", "cot", "sind", "cosd", "tand")


def pr_pow(e):
    b, ex = e[1], e[2]
    if ex[0] == "n" and ex[1].eq(Q(1, 2)):
        return "sqrt(" + prn(b) + ")"
    if (b[0] == "f" and b[1] in TRIG and ex[0] == "n" and ex[1].isint()
            and not ex[1].neg()):
        # sin^2(x), as written in textbooks
        return FNAME.get(b[1], b[1]) + "^" + str(ex[1]) + "(" + prn(b[2]) + ")"
    if b[0] == "f":
        bs = "(" + pr(b) + ")"   # (ln(x))^2, (sin(x))^(3/2)
    elif b[0] in ("v", "c", "f", "l") or (b[0] == "n" and b[1].isint() and not b[1].neg()):
        bs = pr(b)
    else:
        bs = "(" + prn(b) + ")"
    if ex[0] == "n" and ex[1].isint() and not ex[1].neg():
        es = str(ex[1])
    elif ex[0] in ("v", "c", "l"):
        es = ex[1]
    else:
        es = "(" + pr(ex) + ")"
    return bs + "^" + es


def numlike(p):
    # starts like a number, so it needs * before it: 3 * 2^x, (-2) * 5
    if p[:1].isdigit():
        return True
    if p[:1] == "(":
        j = p.find(")")
        q = p[1:j].lstrip("-")
        return j > 1 and q != "" and q[0].isdigit() and all([c.isdigit() or c in "/.E-" for c in q])
    return False


def join(parts):
    s = ""
    last = ""
    for p in parts:
        if s and numlike(p):
            s += " * " + p   # a number after anything: 4pi^2 * 0.2
        elif s == "" or p.startswith("(") or s.endswith("("):
            s += p
        else:
            s += " " + p
        last = p
    return s


def pr_mul(e):
    c, r = split_coef(e)
    fs = r[1] if r[0] == "*" else ([] if r == ONE else [r])
    num = []
    den = []
    for f in fs:
        if f[0] == "^" and f[2][0] == "n" and f[2][1].neg():
            den.append(s_pow(f[1], N(f[2][1].negate())))
        else:
            num.append(f)
    for i in range(len(num)):
        f = num[i]
        if f[0] == "+" and all([is_neg(a) for a in f[1]]):
            # -(x^2 + 2x + 9) rather than (-x^2 - 2x - 9)
            num[i] = ("+", [s_mul([N(-1), a]) for a in f[1]])
            c = c.negate()
            break
    sign = "-" if c.neg() else ""
    cn = abs(c.n)
    cd = c.d
    ns = join([atom_str(f) for f in num])
    if cn != 1 or ns == "":
        if ns and not ns.startswith("(") and ns[0].isdigit():
            ns = str(cn) + " * " + ns
        else:
            ns = str(cn) + ns
    if not den and cd == 1:
        return sign + ns
    ds = join([atom_str(f) for f in den])
    if cd != 1:
        if ds and not ds.startswith("(") and ds[0].isdigit():
            ds = str(cd) + " * " + ds
        else:
            ds = str(cd) + ds
    if len(den) + (1 if cd != 1 else 0) > 1 or (den and den[0][0] == "*"):
        ds = "(" + ds + ")"
    return sign + ns + "/" + ds


# ======================= parser =======================

FUNCS = ["cosec", "asind", "acosd", "atand", "sqrt", "asin", "acos", "atan",
         "sind", "cosd", "tand", "sin", "cos", "tan", "sec", "csc", "cot",
         "exp", "abs", "ln", "lg", "pi"]


class PErr(Exception):
    pass


def tokenize(s, names=None, low=True):
    s = kit.norm(s)
    if low:
        s = s.lower()
    # what the calculator keys type: math.sin( / log( (= ln) / log10(
    s = s.replace("log10", "lg").replace("log", "ln")
    s = s.replace("**", "^").replace(" ", "").replace("[", "(").replace("]", ")")
    s = s.replace("{", "(").replace("}", ")")
    toks = []
    i = 0
    n = len(s)
    cands = FUNCS if not names else sorted(names + FUNCS, key=lambda w: -len(w))
    while i < n:
        c = s[i]
        if c.isdigit() or (c == "." and i + 1 < n and s[i + 1].isdigit()):
            j = i
            while j < n and (s[j].isdigit() or s[j] == "."):
                j += 1
            # 6.63e-34 / 2E5 typed with the EXP key
            if j + 1 < n and s[j] in "eE":
                k = j + 1
                if s[k] in "+-":
                    k += 1
                if k < n and s[k].isdigit():
                    while k < n and s[k].isdigit():
                        k += 1
                    j = k
            toks.append(("num", s[i:j]))
            i = j
            continue
        if c.isalpha():
            hit = None
            for w in cands:
                if s[i:i + len(w)] == w:
                    hit = w
                    break
            if hit:
                toks.append(("name", hit))
                i += len(hit)
            else:
                toks.append(("name", c))
                i += 1
            continue
        if c in "+-*/^()|":
            toks.append(("op", c))
            i += 1
            continue
        raise PErr("bad character " + c)
    return toks


class Parser:
    def __init__(self, s, names=None, low=True):
        self.t = tokenize(s, names, low)
        self.names = names or []
        self.i = 0

    def peek(self):
        if self.i < len(self.t):
            return self.t[self.i]
        return ("end", "")

    def take(self):
        tk = self.peek()
        self.i += 1
        return tk

    def expect(self, v):
        tk = self.take()
        if tk[1] != v:
            raise PErr("expected " + v)

    def num(self, s):
        if "." in s:
            ip, fp = s.split(".")
            return Q(int((ip or "0") + fp), 10 ** len(fp))
        return Q(int(s))

    def sum_(self):
        ts = [self.prod()]
        while True:
            tk = self.peek()
            if tk == ("op", "+"):
                self.take()
                ts.append(self.prod())
            elif tk == ("op", "-"):
                self.take()
                ts.append(neg(self.prod()))
            else:
                break
        return ts[0] if len(ts) == 1 else add(ts)

    def prod(self):
        fs = [self.unary()]
        while True:
            tk = self.peek()
            if tk == ("op", "*"):
                self.take()
                fs.append(self.unary())
            elif tk == ("op", "/"):
                self.take()
                fs.append(pw(self.unary(), N(-1)))
            elif tk[0] in ("num", "name") or tk == ("op", "("):
                fs.append(self.power())
            else:
                break
        return fs[0] if len(fs) == 1 else mul(fs)

    def unary(self):
        tk = self.peek()
        if tk == ("op", "-"):
            self.take()
            return neg(self.unary())
        if tk == ("op", "+"):
            self.take()
            return self.unary()
        return self.power()

    def power(self):
        b = self.atom()
        if self.peek() == ("op", "^"):
            self.take()
            ex = self.unary()
            return pw(b, ex)
        return b

    def atom(self):
        tk = self.take()
        if tk[0] == "num":
            s = tk[1]
            t = 0
            for c in "eE":
                if c in s:
                    s, t = s.split(c)
                    t = int(t)
            if s.count(".") > 1:
                raise PErr("bad number")
            if t:
                m = self.num(s)
                return N(m.times(Q(10).pw(t)))
            return N(self.num(s))
        if tk == ("op", "("):
            e = self.sum_()
            self.expect(")")
            return e
        if tk == ("op", "|"):
            raise PErr("use ln|..| only in answers")
        if tk[0] == "name":
            w = tk[1]
            if w in self.names:
                return V(w)
            if w == "pi":
                return PI
            if w == "e":
                return EC
            if w in FUNCS:
                p = None
                if self.peek() == ("op", "^"):
                    self.take()
                    p = self.unary()
                if self.peek() == ("op", "("):
                    self.take()
                    a = self.sum_()
                    self.expect(")")
                else:
                    a = self.power()
                if w == "sqrt":
                    r = pw(a, N(Q(1, 2)))
                elif w == "lg":
                    r = mul([fn("ln", a), pw(fn("ln", N(10)), N(-1))])
                elif w == "exp":
                    r = pw(EC, a)
                else:
                    r = fn("cosec" if w == "csc" else w, a)
                return pw(r, p) if p is not None else r
            if len(w) == 1:
                return V(w)
            raise PErr("unknown " + w)
        raise PErr("unexpected " + str(tk[1]))


def parse(s, names=None, low=True):
    p = Parser(s, names, low)
    e = p.sum_()
    if p.peek()[0] != "end":
        raise PErr("unexpected " + str(p.peek()[1]))
    return e


def get_expr(prompt, allow_blank=False):
    while True:
        s = readln(prompt).strip()
        if s == "" and allow_blank:
            return None
        try:
            return simp(parse(s))
        except Exception as ex:
            echo("Can't read that: " + str(ex))
            echo("e.g. 3x^2+sin(2x)")


def get_val(prompt, allow_blank=False):
    # exact value like 1/2, pi/4, sqrt(3); returns node
    while True:
        s = readln(prompt).strip()
        if s == "" and allow_blank:
            return None
        try:
            e = simp(parse(s))
            ev(e, {})
            return e
        except Exception:
            echo("Need a number, e.g. pi/4")


# ======================= evaluation =======================

def ev(e, env):
    t = e[0]
    if t == "n":
        return e[1].f()
    if t == "v":
        return env[e[1]]
    if t == "c":
        return math.e if e[1] == "e" else math.pi
    if t == "l":
        return e[2]
    if t == "+":
        s = 0.0
        for a in e[1]:
            s += ev(a, env)
        return s
    if t == "*":
        s = 1.0
        for a in e[1]:
            s *= ev(a, env)
        return s
    if t == "^":
        b = ev(e[1], env)
        x = ev(e[2], env)
        if b < 0 and x != int(x):
            if e[2][0] == "n" and e[2][1].d % 2 == 1:
                return -((-b) ** x)
            raise ValueError("neg root")
        if b == 0 and x < 0:
            raise ZeroDivisionError("0^neg")
        return b ** x
    a = ev(e[2], env)
    nm = e[1]
    if nm == "sin":
        return math.sin(a)
    if nm == "cos":
        return math.cos(a)
    if nm == "tan":
        return math.tan(a)
    if nm == "sec":
        return 1 / math.cos(a)
    if nm == "cosec":
        return 1 / math.sin(a)
    if nm == "cot":
        return 1 / math.tan(a)
    if nm == "ln":
        return math.log(a)
    if nm == "lnabs":
        return math.log(abs(a))
    if nm in INV:
        return INV[nm](a)
    raise ValueError("fn")


R2D = 180 / math.pi
INV = {"sind": lambda a: math.sin(a / R2D), "cosd": lambda a: math.cos(a / R2D),
       "tand": lambda a: math.tan(a / R2D), "asin": math.asin,
       "acos": math.acos, "atan": math.atan,
       "asind": lambda a: math.asin(a) * R2D,
       "acosd": lambda a: math.acos(a) * R2D,
       "atand": lambda a: math.atan(a) * R2D, "abs": abs}


def subst(e, v, r):
    t = e[0]
    if t == "v":
        return r if e[1] == v else e
    if t == "n" or t == "c" or t == "l":
        return e
    if t == "+" or t == "*":
        return (t, [subst(a, v, r) for a in e[1]])
    if t == "^":
        return ("^", subst(e[1], v, r), subst(e[2], v, r))
    return ("f", e[1], subst(e[2], v, r))


def val(e, v, x):
    # safe float value of e at v = x (None if undefined)
    try:
        y = ev(e, {v: x})
        if y != y or abs(y) > 1e300:
            return None
        return y
    except Exception:
        return None


def exact_at(e, v, a):
    # exact value node of e at v = a (node). May raise ZeroDivisionError.
    return simp(subst(e, v, a))


def show_val(r):
    # "exact = decimal" text
    s = pr(r)
    try:
        x = ev(r, {})
        d = fmt(x, 6)
        if d != s:
            return s + " = " + d
    except Exception:
        pass
    return s


def dist(e):
    # c(p + q) -> cp + cq at the top level
    if e[0] == "*" and len(e[1]) == 2 and e[1][0][0] == "n" and e[1][1][0] == "+":
        return s_add([s_mul([e[1][0], t]) for t in e[1][1][1]])
    return e


# ======================= rearranging equations =======================

def count(e, v):
    t = e[0]
    if t == "v":
        return 1 if e[1] == v else 0
    if t in ("n", "c", "l"):
        return 0
    if t in ("+", "*"):
        return sum([count(a, v) for a in e[1]])
    if t == "^":
        return count(e[1], v) + count(e[2], v)
    return count(e[2], v)


UNDO = {"ln": None, "lnabs": None, "sin": "asin", "cos": "acos", "tan": "atan",
        "sind": "asind", "cosd": "acosd", "tand": "atand",
        "asin": "sin", "acos": "cos", "atan": "tan",
        "asind": "sind", "acosd": "cosd", "atand": "tand"}


def flipneg(e):
    # -k(a - b) -> k(b - a): move a minus sign into a bracket
    c, r = split_coef(e)
    if not c.neg() or e[0] != "*":
        return e
    fs = [f for f in e[1] if f[0] != "n"]
    sums = [f for f in fs if f[0] == "+"]
    if len(sums) != 1:
        return e
    rest = [f for f in fs if f[0] != "+"]
    return s_mul([N(c.negate())] + rest + [s_add([s_mul([N(-1), t]) for t in sums[0][1]])])


def isolate(lhs, rhs, v, ind=" "):
    # make v the subject of lhs = rhs, narrating each step.
    # Returns the expression for v, or None if v appears more than once.
    if has(rhs, v) and not has(lhs, v):
        lhs, rhs = rhs, lhs
    if has(rhs, v) or count(lhs, v) != 1:
        return None
    NODIST[0] = True
    try:
        cur = lhs
        n = 0
        while cur != V(v) and n < 30:
            n += 1
            t = cur[0]
            if t == "+":
                o = simp(add([a for a in cur[1] if not has(a, v)]))
                cur = [a for a in cur[1] if has(a, v)][0]
                if is_neg(o):
                    desc = "add " + pr(simp(neg(o)))
                else:
                    desc = "subtract " + pr(o)
                rhs = simp(add([rhs, neg(o)]))
            elif t == "*":
                o = simp(mul([a for a in cur[1] if not has(a, v)]))
                cur = [a for a in cur[1] if has(a, v)][0]
                inv = simp(pw(o, N(-1)))
                if isq(o, -1):
                    desc = "multiply by -1"
                elif "/" in pr(o) and "/" not in pr(inv):
                    desc = "multiply by " + pr(inv)
                else:
                    desc = "divide by " + pr(o)
                rhs = simp(mul([rhs, pw(o, N(-1))]))
            elif t == "^" and not has(cur[2], v):
                k = cur[2]
                if k[0] == "n" and k[1].neg():
                    desc = "take reciprocals"
                    rhs = simp(pw(rhs, N(-1)))
                    cur = simp(pw(cur[1], N(k[1].negate()))) if not k[1].eq(-1) else cur[1]
                elif k[0] == "n" and k[1].eq(Q(1, 2)):
                    desc = "square both sides"
                    rhs = simp(pw(rhs, N(2)))
                    cur = cur[1]
                elif k[0] == "n" and k[1].isint():
                    desc = ("square root (positive)" if k[1].eq(2) else
                            ("cube root" if k[1].eq(3) else "take the " + str(k[1]) + "th root"))
                    rhs = ("^", rhs, N(Q(1, k[1].n)))
                    cur = cur[1]
                else:
                    desc = "raise to the power 1/(" + pr(k) + ")"
                    rhs = ("^", rhs, simp(pw(k, N(-1))))
                    cur = cur[1]
            elif t == "^":
                b = cur[1]
                if b == EC:
                    desc = "ln both sides"
                    rhs = simp(fn("ln", rhs))
                else:
                    desc = "take ln, divide by ln(" + pr(b) + ")"
                    rhs = simp(mul([fn("ln", rhs), pw(fn("ln", b), N(-1))]))
                cur = cur[2]
            elif t == "f" and cur[1] in UNDO:
                nm = cur[1]
                if nm == "ln":
                    desc = "e^ both sides"
                    rhs = simp(pw(EC, rhs))
                elif nm == "lnabs":
                    desc = "e^ both sides (+ sign)"
                    rhs = simp(pw(EC, rhs))
                else:
                    desc = "apply " + FNAME.get(UNDO[nm], UNDO[nm])
                    rhs = fn(UNDO[nm], rhs)
                cur = cur[2]
            elif t == "f" and cur[1] in ("sec", "cosec", "cot"):
                base = {"sec": "cos", "cosec": "sin", "cot": "tan"}[cur[1]]
                desc = "use " + cur[1] + " = 1/" + base
                rhs = simp(pw(rhs, N(-1)))
                cur = fn(base, cur[2])
            else:
                return None
            if rhs[0] == "*":
                rhs = dist(flipneg(rhs))
            say(ind + desc + ":")
            say(ind + " " + pr(cur) + " = " + pr(rhs))
        return rhs
    finally:
        NODIST[0] = False
