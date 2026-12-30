# Sequences & series solver for the fx-CG50 (Casio MicroPython 1.9.4)
# A level Maths Year 1 + Year 2. Every line of working shown.
# Inputs accept fractions and maths: 1/2, -3, 2^5, sqrt(2)

import math

try:
    from ALEVEL import kit
    from ALEVEL.kit import (say, show, choose, evals, num)
    from ALEVEL.frac import Q, parseQ, qroot
    from ALEVEL.kit import echo, readln
except ImportError:
    import kit
    from kit import say, show, choose, evals, num
    from frac import Q, parseQ, qroot
    from kit import echo, readln


def fmt(x):
    return kit.fmt(x, 6)


def p(x):
    s = fmt(x)
    return "(" + s + ")" if x < 0 else s


def numQ(prompt):
    while True:
        s = readln(prompt).strip()
        try:
            return parseQ(s)
        except Exception:
            echo("Use a number or fraction")


def isint(x):
    return abs(x - round(x)) < 1e-9


# ---------------- arithmetic ----------------

def ap_formula(a, d):
    # nth term a + (n-1)d simplified to dn + (a-d)
    c = a - d
    s = "u_n = " + p(a) + " + (n-1)" + p(d)
    s2 = "    = " + (fmt(d) + "n" if d != 0 else "")
    if c > 0:
        s2 += (" + " if d != 0 else "") + fmt(c)
    elif c < 0:
        s2 += " - " + fmt(-c)
    if d == 0 and c == 0:
        s2 += "0"
    return s, s2


def ap_core(a, d):
    s1, s2 = ap_formula(a, d)
    say("Arithmetic: a=" + fmt(a) + ", d=" + fmt(d))
    say(s1)
    say(s2)
    n = num("Term/sum up to n (blank skip) = ", True)
    if n is not None:
        un = a + (n - 1) * d
        say("u_" + fmt(n) + " = " + p(a) + " + (" + fmt(n) + "-1)*" + p(d))
        say("     = " + fmt(un))
        say("S_n = n/2 (2a + (n-1)d)")
        say("S_" + fmt(n) + " = " + fmt(n) + "/2 * (2*" + p(a) + " + " + fmt(n - 1) + "*" + p(d) + ")")
        sn = n / 2 * (2 * a + (n - 1) * d)
        say("     = " + fmt(n / 2) + " * " + p(2 * a + (n - 1) * d))
        say("     = " + fmt(sn))
        say("(check: n/2(a+l) = " + fmt(n / 2 * (a + un)) + ")")


def ap_given():
    a = num("First term a = ")
    d = num("Common difference d = ")
    ap_core(a, d)
    show()


def ap_two():
    echo("Two terms: u_p and u_q")
    pp = num("p = ")
    A = num("u_p = ")
    qq = num("q = ")
    B = num("u_q = ")
    say("u_p = a + (p-1)d:")
    say(" " + fmt(A) + " = a + " + fmt(pp - 1) + "d  (1)")
    say(" " + fmt(B) + " = a + " + fmt(qq - 1) + "d  (2)")
    say("(2) - (1):")
    say(" " + fmt(B - A) + " = " + fmt(qq - pp) + "d")
    if qq == pp:
        say("Same term twice - can't")
        show()
        return
    d = (B - A) / (qq - pp)
    say(" d = " + fmt(d))
    a = A - (pp - 1) * d
    say("Sub into (1):")
    say(" a = " + fmt(A) + " - " + fmt(pp - 1) + "*" + p(d) + " = " + fmt(a))
    ap_core(a, d)
    show()


def ap_findn():
    a = num("First term a = ")
    d = num("Common difference d = ")
    k = choose("Know:", ["u_n = value", "S_n = value", "S_n > value"])
    X = num("value = ")
    if k == 1:
        say("a + (n-1)d = " + fmt(X))
        say(fmt(a) + " + (n-1)" + p(d) + " = " + fmt(X))
        if d == 0:
            say("d = 0: every term is " + fmt(a))
            show()
            return
        say("n - 1 = (" + fmt(X) + " - " + p(a) + ")/" + p(d))
        n = (X - a) / d + 1
        say("n = " + fmt(n))
        if isint(n) and n >= 1:
            say("n is a positive integer:")
            say(" it IS term " + fmt(n))
        else:
            say("Not a positive integer:")
            say(" " + fmt(X) + " is NOT a term")
    else:
        say("S_n = n/2(2a + (n-1)d)")
        say(fmt(X) + " = n/2(" + fmt(2 * a) + " + (n-1)" + p(d) + ")")
        A = d / 2
        B = a - d / 2
        C = -X
        say("x2, expand, rearrange:")
        say(" " + fmt(2 * A) + "n^2 + " + p(2 * B) + "n " + ("- " + fmt(-2 * C) if C < 0 else "+ " + fmt(2 * C)) + " = 0")
        A, B, C = 2 * A, 2 * B, 2 * C
        if A == 0:
            if B == 0:
                say("No solution")
                show()
                return
            r = [-C / B]
            say("n = " + fmt(r[0]))
        else:
            D = B * B - 4 * A * C
            say(" b^2-4ac = " + fmt(D))
            if D < 0:
                say(" < 0: sum never reaches it")
                show()
                return
            r1 = (-B + math.sqrt(D)) / (2 * A)
            r2 = (-B - math.sqrt(D)) / (2 * A)
            say(" n = (" + fmt(-B) + " +/- sqrt(" + fmt(D) + "))/" + p(2 * A))
            say(" n = " + fmt(r1) + " or " + fmt(r2))
            r = [r1, r2]
        good = [x for x in r if x > 0]
        if k == 2:
            ok = [x for x in good if isint(x)]
            if ok:
                say("n must be a positive")
                say("integer: n = " + fmt(ok[0]))
            else:
                say("No positive integer n:")
                say("the sum is never exactly " + fmt(X))
        else:
            if not good:
                say("No positive root")
            else:
                n0 = min(good)
                n1 = int(kit.floor(n0)) + 1
                say("Sum passes " + fmt(X) + " after")
                say(" n = " + fmt(n0) + ", so smallest")
                say(" integer n = " + str(n1))
                for t in (n1 - 1, n1):
                    if t >= 1:
                        say(" check S_" + str(t) + " = " + fmt(t / 2 * (2 * a + (t - 1) * d)))
                say("(If d<0 check direction of the inequality.)")
    show()


# ---------------- geometric ----------------

def gp_core(a, r):
    say("Geometric: a=" + fmt(a) + ", r=" + fmt(r))
    say("u_n = ar^(n-1) = " + fmt(a) + "*" + p(r) + "^(n-1)")
    say("S_n = a(1-r^n)/(1-r)")
    if abs(r) < 1:
        say("|r| < 1 so it converges:")
        say("S_inf = a/(1-r)")
        say(" = " + fmt(a) + "/(1 - " + p(r) + ")")
        say(" = " + fmt(a / (1 - r)))
    else:
        say("|r| >= 1: no sum to")
        say("infinity (diverges)")
    n = num("Term/sum up to n (blank skip) = ", True)
    if n is not None:
        un = a * r ** (n - 1)
        say("u_" + fmt(n) + " = " + fmt(a) + "*" + p(r) + "^" + fmt(n - 1))
        say("     = " + fmt(un))
        if r == 1:
            say("r = 1: S_n = na = " + fmt(n * a))
        else:
            say("S_" + fmt(n) + " = " + fmt(a) + "(1 - " + p(r) + "^" + fmt(n) + ")/(1 - " + p(r) + ")")
            rn = r ** n
            say("     = " + fmt(a) + "(1 - " + p(rn) + ")/" + p(1 - r))
            say("     = " + fmt(a * (1 - rn) / (1 - r)))


def gp_given():
    a = num("First term a = ")
    r = num("Common ratio r = ")
    gp_core(a, r)
    show()


def gp_two():
    echo("Two terms: u_p and u_q")
    pp = kit.whole("p = ", 1)
    A = num("u_p = ")
    qq = kit.whole("q = ", 1)
    B = num("u_q = ")
    say("u_p = ar^(p-1):")
    say(" " + fmt(A) + " = ar^" + str(pp - 1) + "  (1)")
    say(" " + fmt(B) + " = ar^" + str(qq - 1) + "  (2)")
    say("(2)/(1): r^" + str(qq - pp) + " = " + fmt(B) + "/" + p(A) + " = " + fmt(B / A))
    k = qq - pp
    w = B / A
    roots = []
    if k == 0:
        say("Same term twice")
        show()
        return
    if w > 0:
        r0 = w ** (1.0 / k)
        roots = [r0]
        if k % 2 == 0:
            roots.append(-r0)
            say(" even power: r = +/-" + fmt(r0))
        else:
            say(" r = " + fmt(r0))
    elif w < 0 and k % 2 == 1:
        r0 = -((-w) ** (1.0 / k))
        roots = [r0]
        say(" odd power: r = " + fmt(r0))
    else:
        say(" no real r")
        show()
        return
    for r in roots:
        a = A / r ** (pp - 1)
        say("r = " + fmt(r) + ": a = " + fmt(A) + "/" + p(r) + "^" + str(pp - 1) + " = " + fmt(a))
    say("")
    for r in roots:
        a = A / r ** (pp - 1)
        gp_core(a, r)
        say("")
    show()


def gp_findn():
    a = num("First term a = ")
    r = num("Common ratio r = ")
    k = choose("Smallest n with:", ["u_n > value", "u_n < value",
                                            "S_n > value", "S_inf - S_n < X"])
    X = num("value = ")
    if r <= 0 or a == 0:
        say("Log method needs a != 0 and r > 0.")
        show()
        return
    lr = kit.log10(r)
    if k in (1, 2):
        sym = ">" if k == 1 else "<"
        say(fmt(a) + "*" + fmt(r) + "^(n-1) " + sym + " " + fmt(X))
        say(fmt(r) + "^(n-1) " + sym + " " + fmt(X) + "/" + p(a) + " = " + fmt(X / a))
        if X / a <= 0:
            say("RHS <= 0: true for all n" if k == 1 else "never true")
            show()
            return
        say("take logs:")
        say("(n-1)log" + fmt(r) + " " + sym + " log" + fmt(X / a))
        flip = lr < 0
        if flip:
            say("log" + fmt(r) + " < 0 so the")
            say("inequality FLIPS:")
            sym = "<" if sym == ">" else ">"
        val = kit.log10(X / a) / lr + 1
        say("n " + sym + " " + fmt(kit.log10(X / a)) + "/" + fmt(lr) + " + 1")
        say("n " + sym + " " + fmt(val))
        if sym == ">":
            n = int(kit.floor(val)) + 1
        else:
            n = int(kit.ceil(val)) - 1
            say("(only small n work)")
        if sym == ">":
            say("smallest integer n = " + str(n))
            for t in (n - 1, n):
                if t >= 1:
                    say(" check u_" + str(t) + " = " + fmt(a * r ** (t - 1)))
        else:
            say("largest integer n = " + str(n))
    elif k == 3:
        if r == 1:
            say("r=1: S_n = na > " + fmt(X))
            say("n > " + fmt(X / a))
            show()
            return
        say(fmt(a) + "(1-" + fmt(r) + "^n)/(1-" + fmt(r) + ") > " + fmt(X))
        c = X * (1 - r) / a
        if r > 1:
            say("multiply by (1-r)<0: flips")
            say("1 - " + fmt(r) + "^n < " + fmt(c))
            say(fmt(r) + "^n > " + fmt(1 - c))
            if 1 - c <= 0:
                say("true for all n")
                show()
                return
            val = kit.log10(1 - c) / lr
            say("n > log" + fmt(1 - c) + "/log" + fmt(r))
            say("n > " + fmt(val))
            n = int(kit.floor(val)) + 1
        else:
            say("1 - " + fmt(r) + "^n > " + fmt(c))
            say(fmt(r) + "^n < " + fmt(1 - c))
            if 1 - c <= 0:
                say("impossible: S_n never")
                say("exceeds " + fmt(X) + " (S_inf = " + fmt(a / (1 - r)) + ")")
                show()
                return
            val = kit.log10(1 - c) / lr
            say("logs, log" + fmt(r) + " < 0 flips:")
            say("n > " + fmt(kit.log10(1 - c)) + "/" + fmt(lr))
            say("n > " + fmt(val))
            n = int(kit.floor(val)) + 1
        say("smallest integer n = " + str(n))
        for t in (n - 1, n):
            if t >= 1:
                say(" check S_" + str(t) + " = " + fmt(a * (1 - r ** t) / (1 - r)))
    else:
        if not (0 < r < 1):
            say("Needs 0 < r < 1")
            show()
            return
        S = a / (1 - r)
        say("S_inf = " + fmt(S))
        say("S_inf - S_n = ar^n/(1-r) < " + fmt(X))
        say(fmt(r) + "^n < " + fmt(X) + "*" + fmt(1 - r) + "/" + fmt(a) + " = " + fmt(X * (1 - r) / a))
        w = X * (1 - r) / a
        if w <= 0:
            say("never")
            show()
            return
        val = kit.log10(w) / lr
        say("logs (log r < 0 flips):")
        say("n > " + fmt(val))
        n = int(kit.floor(val)) + 1
        say("smallest integer n = " + str(n))
    show()


def gp_inf():
    k = choose("Sum to infinity:", ["Find S_inf (a, r)",
                                    "Find r (a, S_inf)",
                                    "Find a (r, S_inf)"])
    if k == 1:
        a = num("a = ")
        r = num("r = ")
        if abs(r) >= 1:
            say("|r| >= 1: diverges, no sum to infinity")
        else:
            say("S_inf = a/(1-r) = " + fmt(a) + "/" + p(1 - r))
            say(" = " + fmt(a / (1 - r)))
    elif k == 2:
        a = num("a = ")
        S = num("S_inf = ")
        say("S = a/(1-r)  ->  1 - r = a/S")
        say("r = 1 - " + fmt(a) + "/" + p(S))
        r = 1 - a / S
        say("  = " + fmt(r))
        say("Valid since |r| < 1" if abs(r) < 1 else "INVALID: |r| >= 1")
    else:
        r = num("r = ")
        S = num("S_inf = ")
        say("a = S(1 - r) = " + fmt(S) + "*" + p(1 - r))
        say("  = " + fmt(S * (1 - r)))
    show()


# ---------------- sigma notation ----------------

def sigma():
    echo("SIGMA: sum f(r), r = m..n")
    f = readln("f(r) = ").strip()
    m = kit.whole("from r = ")
    n = kit.whole("to r = ")
    if n < m:
        echo("Upper limit < lower")
        return
    cnt = n - m + 1
    try:
        t = [float(evals(f, {"r": m + i})) for i in range(min(cnt, 4))]
    except Exception:
        echo("Can't evaluate f(r)")
        return
    say("Sum " + f + ", r=" + str(m) + " to " + str(n))
    say("Terms: " + ", ".join([fmt(x) for x in t]) + (", ..." if cnt > 4 else ""))
    say("Number of terms = " + str(n) + " - " + str(m) + " + 1 = " + str(cnt))
    last = float(evals(f, {"r": n}))
    kind = 0
    if cnt >= 3:
        d1 = t[1] - t[0]
        d2 = t[2] - t[1]
        if abs(d1 - d2) < 1e-9 * (1 + abs(d1)):
            mid = float(evals(f, {"r": m + cnt // 2}))
            if abs(mid - (t[0] + (cnt // 2) * d1)) < 1e-6 * (1 + abs(mid)):
                kind = 1
        if kind == 0 and t[0] != 0 and t[1] != 0:
            r1 = t[1] / t[0]
            r2 = t[2] / t[1]
            if abs(r1 - r2) < 1e-9 * (1 + abs(r1)):
                kind = 2
    if kind == 1:
        d = t[1] - t[0]
        say("Constant difference d = " + fmt(d))
        say("-> arithmetic series")
        say("a = " + fmt(t[0]) + ", last l = " + fmt(last))
        say("S = n/2 (a + l)")
        say("  = " + str(cnt) + "/2 * (" + fmt(t[0]) + " + " + p(last) + ")")
        S = cnt / 2 * (t[0] + last)
        say("  = " + fmt(S))
    elif kind == 2:
        r = t[1] / t[0]
        a = t[0]
        say("Constant ratio r = " + fmt(r))
        say("-> geometric series")
        say("a = " + fmt(a) + ", " + str(cnt) + " terms")
        if r == 1:
            S = a * cnt
            say("r=1: S = na = " + fmt(S))
        else:
            say("S = a(1 - r^n)/(1 - r)")
            say("  = " + fmt(a) + "(1 - " + p(r) + "^" + str(cnt) + ")/(1 - " + p(r) + ")")
            S = a * (1 - r ** cnt) / (1 - r)
            say("  = " + fmt(S))
    else:
        say("Not arithmetic/geometric:")
        say("adding term by term")
        if cnt > 5000:
            say("Too many terms (over 5000)")
            show()
            return
        kit.busy()
        # compile f once, then add the terms up quickly
        g = eval("lambda r: " + kit.implicit(kit.clean(f).replace("^", "**")), kit.NS)
        S = 0.0
        for i in range(cnt):
            S += float(g(m + i))
        say("S = " + fmt(S))
        say("(Tip: split into separate sums of r, r^2 etc.)")
    show()


# ---------------- recurrence relations ----------------

def recur():
    echo("RECURRENCE u_(n+1) = f(u_n)")
    echo("use u (and n), e.g.")
    echo("  3*u - 2   or  1/(1-u)")
    f = readln("u_(n+1) = ").strip()
    u1 = num("u_1 = ")
    N = kit.whole("How many terms [10]? ", 1, 200, 10)
    us = [u1]
    try:
        for i in range(1, N):
            us.append(float(evals(f, {"u": us[-1], "n": i})))
    except Exception:
        say("Stopped: f can't be")
        say("evaluated (e.g. /0)")
    i = 1
    for x in us:
        say("u_" + str(i) + " = " + fmt(x))
        if i < len(us):
            say("  u_" + str(i + 1) + " = f(" + fmt(x) + ")")
        i += 1
    n = len(us)
    per = 0
    for P in range(1, n // 2 + 1):
        ok = True
        for j in range(n - P):
            if abs(us[j + P] - us[j]) > 1e-9 * (1 + abs(us[j])):
                ok = False
                break
        if ok:
            per = P
            break
    inc = all([us[j + 1] > us[j] for j in range(n - 1)])
    dec = all([us[j + 1] < us[j] for j in range(n - 1)])
    if per == 1:
        say("Constant sequence")
    elif per:
        say("PERIODIC, order " + str(per))
        say("(repeats every " + str(per) + " terms)")
        say("u_k = u_(k mod " + str(per) + ")-type:")
        k = num("Find u_k for k = (blank skip) ", True)
        if k is not None:
            k = int(k)
            idx = (k - 1) % per
            say("(" + str(k) + "-1) mod " + str(per) + " = " + str(idx))
            say("u_" + str(k) + " = u_" + str(idx + 1) + " = " + fmt(us[idx]))
            tot = sum(us[:per])
            say("Sum of one cycle = " + fmt(tot))
            full = k // per
            rem = k % per
            say("Sum to " + str(k) + " = " + str(full) + "*" + fmt(tot) + " + " + fmt(sum(us[:rem])))
            say("  = " + fmt(full * tot + sum(us[:rem])))
    elif inc:
        say("INCREASING (each term bigger than the last)")
    elif dec:
        say("DECREASING")
    else:
        say("Neither increasing nor")
        say("decreasing (from terms shown)")
    # limit for u_(n+1) = p u + q
    try:
        q0 = float(evals(f, {"u": 0.0, "n": 1}))
        p1 = float(evals(f, {"u": 1.0, "n": 1})) - q0
        lin = abs(float(evals(f, {"u": 7.0, "n": 5})) - (p1 * 7 + q0)) < 1e-9
    except Exception:
        lin = False
    if lin and abs(p1) < 1 and p1 != 0:
        say("Linear: p=" + fmt(p1) + ", q=" + fmt(q0))
        say("|p|<1 so converges to L:")
        say(" L = pL + q -> L = q/(1-p)")
        say(" = " + fmt(q0) + "/" + p(1 - p1) + " = " + fmt(q0 / (1 - p1)))
    elif n >= 6 and abs(us[-1] - us[-2]) < 1e-6 * (1 + abs(us[-1])):
        say("Appears to converge to")
        say(" ~" + fmt(us[-1]) + " (solve L = f(L))")
    show()


def recur_pq():
    echo("u_(n+1) = p u_n + q")
    echo("find p, q from 3 terms")
    a = num("u_1 = ")
    b = num("u_2 = ")
    c = num("u_3 = ")
    say(fmt(b) + " = " + p(a) + "p + q  (1)")
    say(fmt(c) + " = " + p(b) + "p + q  (2)")
    say("(2)-(1): " + fmt(c - b) + " = " + fmt(b - a) + "p")
    if b == a:
        say("u_1 = u_2: can't find p")
        show()
        return
    pv = (c - b) / (b - a)
    say("p = " + fmt(pv))
    q = b - pv * a
    say("q = " + fmt(b) + " - " + p(pv) + "*" + p(a) + " = " + fmt(q))
    say("u_(n+1) = " + fmt(pv) + "u_n + " + p(q))
    if abs(pv) < 1:
        say("Limit L = q/(1-p) = " + fmt(q / (1 - pv)))
    show()


# ---------------- nth term from terms ----------------

def polyd(cs, var="n"):
    # cs = coefficients, highest power first
    s = ""
    k = len(cs) - 1
    for c in cs:
        s += term(c, k, var)
        k -= 1
    if s == "":
        return "0"
    return s[3:] if s.startswith(" + ") else "-" + s[3:]


def nth():
    v = readln("Terms (commas):\n").strip()
    try:
        t = [parseQ(x) for x in v.split(",") if x.strip() != ""]
    except Exception:
        echo("Use numbers/fractions")
        return
    if len(t) < 3:
        echo("Give at least 3 terms")
        return
    say("Terms: " + ", ".join([str(x) for x in t]))
    rows = [t]
    while len(rows[-1]) > 1:
        r = rows[-1]
        rows.append([r[i + 1] - r[i] for i in range(len(r) - 1)])
        if all([x.eq(rows[-1][0]) for x in rows[-1]]):
            break
    last = rows[-1]
    deg = len(rows) - 1
    for i in range(1, len(rows)):
        say("diff " + str(i) + ": " + ", ".join([str(x) for x in rows[i]]))
    const = len(last) >= 2 and all([x.eq(last[0]) for x in last])
    if const and deg == 1:
        d = last[0]
        a = t[0]
        say("1st diff constant ->")
        say("arithmetic, d = " + str(d))
        c = a - d
        say("u_n = a + (n-1)d")
        say("    = " + polyd([d, c]))
    elif const and deg == 2:
        A = last[0].over(2)
        say("2nd diff constant -> quadratic: an^2 + bn + c")
        say("2a = " + str(last[0]) + " -> a = " + str(A))
        r = [t[i] - A.times((i + 1) * (i + 1)) for i in range(len(t))]
        say("u_n - an^2: " + ", ".join([str(x) for x in r]))
        B = r[1] - r[0]
        C = r[0] - B
        say("that is linear: b = " + str(B) + ", c = " + str(C))
        say("u_n = " + polyd([A, B, C]))
    elif const and deg == 3:
        A = last[0].over(6)
        say("3rd diff constant ->")
        say("cubic: 6a = " + str(last[0]) + ", a = " + str(A))
        r = [t[i] - A.times((i + 1) ** 3) for i in range(len(t))]
        say("u_n - an^3: " + ", ".join([str(x) for x in r]))
        d1 = [r[i + 1] - r[i] for i in range(len(r) - 1)]
        Bq = (d1[1] - d1[0]).over(2)
        r2 = [r[i] - Bq.times((i + 1) * (i + 1)) for i in range(len(r))]
        Bl = r2[1] - r2[0]
        C = r2[0] - Bl
        say("u_n = " + polyd([A, Bq, Bl, C]))
    else:
        if not t[0].zero() and not t[1].zero():
            r = t[1].over(t[0])
            okg = True
            for i in range(len(t) - 1):
                if t[i].zero() or not t[i + 1].over(t[i]).eq(r):
                    okg = False
            if okg:
                say("Constant ratio r = " + str(r))
                say("geometric: u_n = " + str(t[0]) + "x(" + str(r) + ")^(n-1)")
                show()
                return
        say("No simple pattern found")
        say("(give more terms?)")
    show()


# ---------------- binomial expansion ----------------

def term(c, k, var="x"):
    # " + 3/2 x^2" pieces
    if c.zero():
        return ""
    neg = c.n < 0
    ca = Q(abs(c.n), c.d)
    if k == 0:
        body = str(ca)
    else:
        cs = "" if ca.eq(1) else str(ca)
        if ca.d != 1:
            cs = "(" + cs + ")"
        body = cs + var + ("" if k == 1 else "^" + str(k))
    return (" - " if neg else " + ") + body


def poly_str(cs):
    s = ""
    for k in range(len(cs)):
        s += term(cs[k], k)
    if s == "":
        return "0"
    if s.startswith(" + "):
        s = s[3:]
    else:
        s = "-" + s[3:]
    return s


def ex(q):
    # exponent text: 4, (-2), (1/2)
    if q.isint() and q.n >= 0:
        return str(q)
    return "(" + str(q) + ")"


def xp(r):
    return "" if r == 0 else ("x" if r == 1 else "x^" + str(r))


def br(q):
    return str(q) if (q.isint() and not q.neg()) else "(" + str(q) + ")"


def binomial():
    echo("BINOMIAL (a + bx)^n")
    a = numQ("a = ")
    b = numQ("b = ")
    n = numQ("n (e.g. 5, -2, 1/2) = ")
    posint = n.isint() and n.n >= 0
    if posint:
        K = n.n + 1
        if K > 9:
            K = kit.whole("Terms wanted [4] = ", 1, 12, 4)
    else:
        K = kit.whole("Terms wanted [4] = ", 1, 12, 4)
    say("(" + poly_str([a, b]) + ")^" + ex(n))
    pre = None
    if posint:
        say("n positive integer: finite")
        say("Term r: nCr a^(n-r)(bx)^r")
        cs = []
        C = Q(1)
        for r in range(K):
            if r > 0:
                C = C.times(n.n - r + 1).over(r)
            coef = C.times(a.pw(n.n - r)).times(b.pw(r))
            bx = poly_str([Q(0), b])
            say(" r=" + str(r) + ": " + str(n.n) + "C" + str(r) + " * " + br(a) + "^" + str(n.n - r) + " * (" + bx + ")^" + str(r))
            say("     = " + str(C) + " * " + br(a.pw(n.n - r)) + " * " + br(b.pw(r)) + xp(r) + " = " + poly_str([Q(0)] * r + [coef]))
            cs.append(coef)
    else:
        if a.zero():
            say("a = 0: not a series in x")
            show()
            return
        say("n not a positive integer:")
        say("infinite series, need form")
        say("(1 + kx)^n")
        k = b.over(a)
        if not a.eq(1):
            say("Take out a: " + str(a) + "^" + ex(n) + "(" + poly_str([Q(1), k]) + ")^" + ex(n))
            rt = qroot(a, n.d)
            if rt is not None:
                pre = rt.pw(n.n)
                say(" " + str(a) + "^" + ex(n) + " = " + str(pre))
            else:
                say(" (" + str(a) + "^" + ex(n) + " stays as a factor)")
        say("(1+y)^n = 1 + ny + n(n-1)/2! y^2")
        say("  + n(n-1)(n-2)/3! y^3 ...")
        say("with y = " + poly_str([Q(0), k]))
        cs = []
        C = Q(1)
        fact = 1
        for r in range(K):
            if r > 0:
                C = C.times(n - Q(r - 1))
                fact *= r
            num_s = "".join(["(" + str(n - Q(j)) + ")" for j in range(r)]) or "1"
            coef = C.over(fact).times(k.pw(r))
            say(" r=" + str(r) + ": " + num_s + "/" + str(r) + "!")
            say("     * (" + poly_str([Q(0), k]) + ")^" + str(r) + " = " + poly_str([Q(0)] * r + [coef]))
            cs.append(coef)
        say("Valid for |" + poly_str([Q(0), k]) + "| < 1")
        if not k.zero():
            lim = Q(abs(k.d), abs(k.n))
            say(" i.e. |x| < " + str(lim))
    if pre is not None:
        say("Multiply by " + str(pre) + ":")
        say(" " + str(pre) + "(" + poly_str(cs) + " + ...)")
        cs = [c.times(pre) for c in cs]
    say("RESULT:")
    res = poly_str(cs)
    if (not posint) and pre is None and not a.eq(1):
        res = str(a) + "^" + ex(n) + "(" + res + " + ...)"
    elif not posint:
        res += " + ..."
    say(res)
    show()
    x = num("Estimate: x value (blank skip) ", True)
    if x is not None:
        tot = 0.0
        for k in range(len(cs)):
            tot += cs[k].f() * x ** k
        if (not posint) and pre is None and not a.eq(1):
            tot *= a.f() ** n.f()
        say("Substitute x = " + fmt(x) + ":")
        say(" approx = " + fmt(tot))
        exact = (a.f() + b.f() * x) ** n.f()
        say(" exact  = " + fmt(exact))
        if exact != 0:
            say(" % error = " + kit.fmt(100 * abs(tot - exact) / abs(exact), 4) + "%")
        show()


def main():
    kit.ANG = "rad"
    kit.menu("== SEQUENCES ==", [("Arithmetic (a, d)", ap_given),
                                 ("Arithmetic 2 terms", ap_two),
                                 ("Arithmetic: find n", ap_findn),
                                 ("Geometric (a, r)", gp_given),
                                 ("Geometric: 2 terms", gp_two),
                                 ("Geometric find n", gp_findn),
                                 ("Sum to infinity", gp_inf),
                                 ("Sigma notation", sigma),
                                 ("Recurrence", recur),
                                 ("Recurrence p, q", recur_pq),
                                 ("Find nth term", nth),
                                 ("Binomial (a+bx)^n", binomial)])


kit.start(main)   # menu.py and test.py start tools themselves
