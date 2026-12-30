# expo.py - exponentials and logarithms (A level Maths)
import math
try:
    from ALEVEL import kit
    from ALEVEL.kit import (say, show, fmt, choose, num, settings)
    from ALEVEL.frac import Q, ask, quad_roots, ptxt
    from ALEVEL.kit import echo, readln
except ImportError:
    import kit
    from kit import say, show, fmt, choose, num, settings
    from frac import Q, ask, quad_roots, ptxt
    from kit import echo, readln


def f6(x):
    return fmt(x, 6)


def base_in(prompt):
    while True:
        s = readln(prompt).strip().lower()
        if s in ("e", ""):
            return math.e, "e"
        try:
            v = kit.evals(s)
            if v > 0 and abs(v - 1) > 1e-12:
                return v, f6(v)
        except Exception:
            pass
        echo("Base must be positive, not 1")


def lx(p, q, v="x"):
    # 2x - 1, x + 1, -x: a linear expression as you'd write it
    return ts([(p, v), (q, "")])


def ts(terms):
    # sum of coefficient * text, signs tidied: 2ln3 - ln5
    out = ""
    for c, t in terms:
        if abs(c) < 1e-15:
            continue
        m = abs(c)
        ms = "" if (abs(m - 1) < 1e-15 and t) else f6(m)
        out += (" - " if c < 0 else " + ") + ms + t
    if out == "":
        return "0"
    return out[3:] if out.startswith(" + ") else "-" + out[3:]


def ex6(x):
    # 1/9 = 0.111111 when the answer is a simple fraction
    try:
        from ALEVEL.frac import frac_of
    except ImportError:
        from frac import frac_of
    q = frac_of(x, 1000)
    if abs(q.f() - x) < 1e-9 and not q.isint():
        return str(q) + " = " + f6(x)
    return f6(x)


def bs(a):
    # show the base: e stays as e
    return "e" if abs(a - math.e) < 1e-12 else f6(a)


def lg(b):
    return "ln" if b == "e" else "log" + b


def m_power():
    echo("Solve a^(px + q) = b")
    a = num("a = ")
    p = num("p [1] = ", True) or 1.0
    q = num("q [0] = ", True) or 0.0
    b = num("b = ")
    say(bs(a) + "^(" + lx(p, q) + ") = " + f6(b))
    if b <= 0:
        say("a^... is always positive:")
        say("no solution")
        show()
        return
    say("Take ln of both sides:")
    say(" (" + lx(p, q) + ") ln " + bs(a) + " = ln " + f6(b))
    say(" " + lx(p, q) + " = ln " + f6(b) + "/ln " + bs(a))
    r = math.log(b) / math.log(a)
    say("   = " + f6(math.log(b)) + "/" + f6(math.log(a)) + " = " + f6(r))
    x = (r - q) / p
    if q:
        say(" " + lx(p, 0) + " = " + f6(r) + (" + " if q < 0 else " - ") + f6(abs(q)) + " = " + f6(r - q))
    if p != 1:
        say(" x = " + f6(r - q) + "/" + kit.p(p))
    say(" x = " + f6(x))
    show()


def m_two():
    echo("Solve a^(px + q) = c^(rx + s)")
    a, p, q = num("a = "), num("p = "), num("q = ")
    c, r, s = num("c = "), num("r = "), num("s = ")
    la, lc = math.log(a), math.log(c)
    say("Take ln:")
    say(" (" + lx(p, q) + ")ln" + f6(a) + " = (" + lx(r, s) + ")ln" + f6(c))
    say(" ln" + f6(a) + " = " + f6(la) + ", ln" + f6(c) + " = " + f6(lc))
    A = p * la - r * lc
    B = s * lc - q * la
    say("Collect x terms:")
    say(" x(" + ts([(p, "ln" + f6(a)), (-r, "ln" + f6(c))]) + ") = " + ts([(s, "ln" + f6(c)), (-q, "ln" + f6(a))]))
    say(" x(" + f6(A) + ") = " + f6(B))
    if abs(A) < 1e-12:
        say("No unique solution")
    else:
        say(" x = " + f6(B / A))
    show()


def m_hidden():
    echo("A a^(2x) + B a^x + C = 0")
    a = num("a (or e) = ", False, {"e": math.e})
    A, B, C = ask("A = "), ask("B = "), ask("C = ")
    say("Let y = " + f6(a) + "^x, so " + f6(a) + "^(2x) = y^2:")
    say(" " + ptxt([A, B, C], "y") + " = 0")
    ys = quad_roots(A, B, C, "y", say)
    xs = []
    for y in ys:
        if y <= 0:
            say("y = " + f6(y) + ": a^x > 0, REJECT")
            continue
        x = math.log(y) / math.log(a)
        say("y = " + f6(y) + ": x = ln " + f6(y) + "/ln " + f6(a) + " = " + f6(x))
        xs.append(x)
    say("SOLUTIONS: " + (", ".join([f6(x) for x in xs]) if xs else "none"))
    show()


def m_logeq():
    k = choose("Form:", ["log(px + q) = k", "log(px+q) + log(rx+s) = k",
                         "log(px+q) - log(rx+s) = k"])
    while True:
        try:
            bv, bs = base_in("base (number, or e) [e] = ")
            if bv > 0 and abs(bv - 1) > 1e-12:
                break
        except Exception:
            pass
        echo("Base must be positive, not 1")
    p, q = ask("p = "), ask("q = ")
    r, s = (ask("r = "), ask("s = ")) if k > 1 else (Q(0), Q(1))
    kk = num("k = ")
    L = lg(bs)
    rhs = bv ** kk
    A1 = "(" + ptxt([p, q]) + ")"
    A2 = "(" + ptxt([r, s]) + ")"
    if A1 == "(x)":
        A1 = "x"
    xs = []
    if k == 1:
        say(L + A1 + " = " + f6(kk))
        say("Undo the log: " + A1 + " = " + bs + "^" + f6(kk) + " = " + f6(rhs))
        if p.zero():
            say(" no x in the log: nothing to solve")
            show()
            return
        xs = [(rhs - q.f()) / p.f()]
        say(" x = (" + f6(rhs) + " - " + str(q) + ")/" + str(p) + " = " + f6(xs[0]))
    elif k == 2:
        say(L + A1 + " + " + L + A2 + " = " + f6(kk))
        say("log a + log b = log(ab):")
        say(" " + L + "(" + A1 + A2 + ") = " + f6(kk))
        say(" " + A1 + A2 + " = " + bs + "^" + f6(kk) + " = " + f6(rhs))
        a2 = p.times(r)
        b2 = p.times(s) + q.times(r)
        c2 = q.times(s).f() - rhs
        try:
            from ALEVEL.frac import frac_of
        except ImportError:
            from frac import frac_of
        cq = frac_of(c2, 100000)
        say("Expand: " + ptxt([a2, b2, cq]) + " = 0")
        if not a2.zero():
            xs = quad_roots(a2, b2, cq, "x", say)
        elif not b2.zero():
            xs = [cq.negate().over(b2).f()]
            say(" x = " + f6(xs[0]))
    else:
        say(L + A1 + " - " + L + A2 + " = " + f6(kk))
        say("log a - log b = log(a/b):")
        say(" " + A1 + "/" + A2 + " = " + f6(rhs))
        say(" " + A1 + " = " + f6(rhs) + A2)
        den = p.f() - rhs * r.f()
        if abs(den) < 1e-12:
            say(" no solution")
        else:
            xs = [(rhs * s.f() - q.f()) / den]
            say(" x(" + str(p) + " - " + f6(rhs * r.f()) + ") = " + f6(rhs * s.f()) + " - " + str(q))
            say(" x = " + f6(xs[0]))
    good = []
    for x in xs:
        ok = p.f() * x + q.f() > 0 and (k == 1 or r.f() * x + s.f() > 0)
        say("Check x = " + f6(x) + ": log arguments " + ("positive OK" if ok else "NOT positive - reject"))
        if ok:
            good.append(x)
    say("ANSWER: " + (", ".join(["x = " + ex6(x) for x in good]) if good else "no valid solution"))
    show()


def m_combine():
    echo("Combine c1 log(n1) + c2 log(n2)...")
    bv, bs = base_in("base [e] = ")
    n = kit.whole("number of terms = ", 1, 10)
    try:
        from ALEVEL.frac import frac_of
    except ImportError:
        from frac import frac_of
    L = lg(bs)
    prod = 1.0
    top = []
    bot = []
    for i in range(n):
        c = num("coefficient " + str(i + 1) + " (e.g. 2, -1) = ")
        while True:
            v = num("inside log " + str(i + 1) + " = ")
            if v > 0:
                break
            echo("Must be positive")
        w = v ** abs(c)
        if c != 1:
            say(" " + f6(c) + " " + L + " " + f6(v) + " = " + L + " " + kit.p(v) + "^" + kit.p(c) + " = " + L + " " + ex6(v ** c).split(" = ")[0])
        prod *= v ** c
        (top if c > 0 else bot).append(ex6(w).split(" = ")[0])
    say("log a + log b = log(ab)")
    if bot:
        say("log a - log b = log(a/b), so:")
    t = " * ".join(top) or "1"
    b = " * ".join(bot)
    say(" = " + L + "(" + t + ("/(" + b + ")" if len(bot) > 1 else ("/" + b if bot else "")) + ")")
    say(" = " + L + " " + ex6(prod).split(" = ")[0])
    say(" = " + f6(math.log(prod) / math.log(bv)))
    show()


def m_change():
    echo("log_a(b) by change of base")
    a = num("a = ")
    b = num("b = ")
    say("log_a b = ln b / ln a")
    say(" = ln " + f6(b) + "/ln " + f6(a))
    say(" = " + f6(math.log(b)) + "/" + f6(math.log(a)) + " = " + f6(math.log(b) / math.log(a)))
    show()


def m_model():
    k = choose("Model:", ["N = A e^(kt)", "N = A b^t"])
    t1, N1 = num("t1 = "), num("N1 = ")
    t2, N2 = num("t2 = "), num("N2 = ")
    if k == 1:
        say("N1 = A e^(k t1), N2 = A e^(k t2)")
        say("Divide: e^(k(t2 - t1)) = N2/N1")
        say(" k(" + f6(t2 - t1) + ") = ln(" + f6(N2) + "/" + f6(N1) + ") = " + f6(math.log(N2 / N1)))
        kk = math.log(N2 / N1) / (t2 - t1)
        say(" k = " + f6(kk))
        A = N1 / math.exp(kk * t1)
        say("A = N1/e^(k t1) = " + f6(N1) + "/e^(" + f6(kk * t1) + ") = " + f6(A))
        say("MODEL: N = " + f6(A) + " e^(" + f6(kk) + "t)")
        Nf = lambda t: A * math.exp(kk * t)
        tf = lambda N: math.log(N / A) / kk
        rate = "dN/dt = kN"
    else:
        say("Divide: b^(t2 - t1) = N2/N1")
        b = (N2 / N1) ** (1 / (t2 - t1))
        say(" b = (" + f6(N2 / N1) + ")^(1/" + f6(t2 - t1) + ") = " + f6(b))
        A = N1 / b ** t1
        say("A = N1/b^t1 = " + f6(A))
        say("MODEL: N = " + f6(A) + " * " + f6(b) + "^t")
        kk = math.log(b)
        Nf = lambda t: A * b ** t
        tf = lambda N: math.log(N / A) / math.log(b)
        rate = "dN/dt = N ln b"
    show()
    while True:
        c = choose("Use model:", ["N at time t", "t when N = X", "Rate at time t",
                                  "Half-life/doubling", "Notes for 'model'"], True)
        if c == 0:
            return
        if c == 1:
            t = num("t = ")
            say("N(" + f6(t) + ") = " + f6(Nf(t)))
        elif c == 2:
            X = num("X = ")
            say("Solve N = " + f6(X) + " using logs:")
            say(" t = " + f6(tf(X)))
        elif c == 3:
            t = num("t = ")
            say(rate + " = " + f6(kk) + " * " + f6(Nf(t)) + " = " + f6(kk * Nf(t)))
        elif c == 4:
            if kk == 0:
                say("k = 0: N never changes")
            else:
                say(("Doubling" if kk > 0 else "Half-life") + ": N = " + ("2A" if kk > 0 else "A/2"))
                say(" e^(kt) = " + ("2" if kk > 0 else "1/2") + ", kt = " + ("ln 2" if kk > 0 else "-ln 2"))
                say(" t = ln 2/" + f6(abs(kk)) + " = " + f6(math.log(2) / abs(kk)))
        else:
            for t in ["A = the starting value", " (t = 0, e^0 = 1)",
                      "k > 0 growth, k < 0 decay", "dN/dt = kN: rate of change",
                      " is proportional to N",
                      "Limits: can't grow for ever",
                      " (space, food, resources);",
                      " only fits the data range;",
                      " real counts are whole numbers",
                      "Better model: one that levels",
                      " off, e.g. N = A - Be^(-kt)"]:
                say(t)
        show()


def m_loglin():
    k = choose("Straight line of:", ["ln y against x", "log y against x",
                                     "log y against log x"])
    base = "ln" if k == 1 else "log"
    if k == 3:
        if choose("Logs used:", ["log base 10", "ln"]) == 2:
            base = "ln"
    X = "x" if k < 3 else base + " x"
    Y = base + " y"
    g = choose("You know:", ["gradient + intercept", "two points on line"])
    if g == 1:
        m = num("gradient = ")
        c = num("intercept (" + Y + " at " + X + " = 0) = ")
    else:
        p1 = kit.numsn("point 1 (" + X + "," + Y + ") = ", 2)
        p2 = kit.numsn("point 2 (" + X + "," + Y + ") = ", 2)
        m = (p2[1] - p1[1]) / (p2[0] - p1[0])
        say("gradient = (" + f6(p2[1]) + " - " + kit.p(p1[1]) + ")/(" + f6(p2[0]) + " - " + kit.p(p1[0]) + ")")
        say("  = " + f6(m))
        c = p1[1] - m * p1[0]
        say("intercept: c = " + f6(p1[1]) + " - " + kit.p(m) + " * " + kit.p(p1[0]))
        say("  = " + f6(c))
    say("Line: " + Y + " = " + f6(m) + " " + X + " + " + kit.p(c))
    up = (lambda z: math.exp(z)) if base == "ln" else (lambda z: 10 ** z)
    upt = "e^" if base == "ln" else "10^"
    if k == 1:
        say("y = Ae^(kx) -> ln y = ln A + kx")
        say("Compare: k = gradient = " + f6(m))
        A = up(c)
        say(" ln A = " + f6(c) + ", A = e^" + kit.p(c) + " = " + f6(A))
        say("MODEL: y = " + f6(A) + " e^(" + f6(m) + "x)")
        f = lambda x: A * math.exp(m * x)
    elif k == 2:
        say("y = ab^x -> log y = log a + x log b")
        a = up(c)
        b = up(m)
        say(" log a = " + f6(c) + ", a = 10^" + kit.p(c) + " = " + f6(a))
        say(" log b = " + f6(m) + ", b = 10^" + kit.p(m) + " = " + f6(b))
        say("MODEL: y = " + f6(a) + " * " + f6(b) + "^x")
        f = lambda x: a * b ** x
    else:
        say("y = ax^n -> " + base + " y = " + base + " a + n " + base + " x")
        a = up(c)
        say(" n = gradient = " + f6(m))
        say(" " + base + " a = " + f6(c) + ", a = " + upt + kit.p(c) + " = " + f6(a))
        say("MODEL: y = " + f6(a) + " x^" + kit.p(m))
        f = lambda x: a * x ** m
    show()
    while True:
        u = choose("Use model:", ["y at a value of x", "x when y = Y"], True)
        if u == 0:
            return
        if u == 1:
            x = num("x = ")
            say("y = " + f6(f(x)))
        else:
            Yv = num("Y = ")
            lo, hi = -1e6, 1e6
            if k == 3:
                lo = 0.0
            # model is monotonic: solve by logs
            if k == 1:
                say("e^(kx) = Y/A: x = ln(Y/A)/k")
                x = math.log(Yv / A) / m
            elif k == 2:
                say("b^x = Y/a: x = log(Y/a)/log b")
                x = math.log(Yv / a) / math.log(b)
            else:
                say("x^n = Y/a: x = (Y/a)^(1/n)")
                x = (Yv / a) ** (1 / m)
            say(" x = " + f6(x))
        show()


def main():
    kit.ANG = "rad"
    kit.menu("== EXP & LOGS ==", [("a^(px+q) = b", m_power),
                                  ("a^.. = c^..", m_two),
                                  ("Hidden quadratic", m_hidden),
                                  ("Log equations", m_logeq),
                                  ("Combine logs", m_combine),
                                  ("Change of base", m_change),
                                  ("Growth/decay", m_model),
                                  ("Log graph -> model", m_loglin)])


kit.start(main)   # menu.py and test.py start tools themselves
