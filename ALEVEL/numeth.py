# numeth.py - numerical methods (A level Maths Y2), every step shown
# Uses cas.py to read f(x) and find f'(x). Angles in radians.
try:
    from ALEVEL import kit
    from ALEVEL import cas
    from ALEVEL.kit import (say, show, fmt, choose, num, settings)
    from ALEVEL.cas import (get_expr, pr, der, val, simp)
    from ALEVEL.kit import echo, readln
except ImportError:
    import kit
    import cas
    from kit import say, show, fmt, choose, num, settings
    from cas import get_expr, pr, der, val, simp
    from kit import echo, readln

TOL = [1e-6]


def f_in():
    e = get_expr("f(x) = ")
    cas.MAINV[0] = "x"
    return simp(e)


def F(e, x):
    y = val(e, "x", x)
    if y is None:
        raise ValueError("f undefined at x = " + fmt(x, 6))
    return y


def signchange():
    e = f_in()
    a = num("a = ")
    b = num("b = ")
    fa = F(e, a)
    fb = F(e, b)
    say("f(x) = " + pr(e))
    say("f(" + fmt(a, 8) + ") = " + fmt(fa, 6))
    say("f(" + fmt(b, 8) + ") = " + fmt(fb, 6))
    bad = None
    for i in range(1, 50):
        x = a + (b - a) * i / 50
        y = val(e, "x", x)
        if y is None or abs(y) > 1e9:
            bad = x
            break
    if bad is not None:
        say("f is NOT continuous on the")
        say("interval (asymptote near " + fmt(bad, 4) + "),")
        say("so a sign change does not prove a root here!")
    elif fa * fb < 0:
        say("Change of sign, and f is")
        say("continuous on [" + fmt(a, 8) + ", " + fmt(b, 8) + "], so")
        say("there is a root in between.")
    elif fa * fb > 0:
        say("No sign change: an even number of roots (maybe 0) in this interval.")
    else:
        say("f is 0 at an end: that IS a root")
    show()


def accuracy():
    echo("Show a root is r to n d.p.")
    e = f_in()
    r = num("claimed root r = ")
    n = kit.whole("decimal places n = ", 1, 10)
    h = 0.5 * 10 ** (-n)
    a = r - h
    b = r + h
    fa = F(e, a)
    fb = F(e, b)
    say("Bounds: r -/+ 0.5x10^-" + str(n))
    say(" [" + fmt(a, n + 3) + ", " + fmt(b, n + 3) + "]")
    say("f(" + fmt(a, n + 3) + ") = " + fmt(fa, 5))
    say("f(" + fmt(b, n + 3) + ") = " + fmt(fb, 5))
    if fa * fb < 0:
        say("Sign change and f continuous, so the root lies in this")
        say("interval: root = " + fmt(r, n + 1) + " to " + str(n) + " d.p.")
    else:
        say("No sign change: the root is")
        say("NOT " + fmt(r, n + 1) + " to " + str(n) + " d.p.")
    show()


def bisect():
    e = f_in()
    a = num("a = ")
    b = num("b = ")
    n = kit.whole("max steps [10] = ", 1, 60, 10)
    fa = F(e, a)
    fb = F(e, b)
    if fa * fb > 0:
        echo("f(a), f(b) same sign - pick an interval with a sign change")
        return
    say("Interval bisection:")
    say(" a | b | mid | f(mid)")
    for i in range(n):
        m = (a + b) / 2
        fm = F(e, m)
        say(" " + fmt(a, 7) + " | " + fmt(b, 7) + " | " + fmt(m, 7) + " | " + fmt(fm, 4))
        if fm == 0:
            break
        if fa * fm < 0:
            b = m
        else:
            a, fa = m, fm
    say("Root lies in [" + fmt(a, 8) + ", " + fmt(b, 8) + "]")
    say(" ~ " + fmt((a + b) / 2, 7))
    show()


def newton():
    e = f_in()
    d = der(e, "x")
    say("f(x) = " + pr(e))
    say("f'(x) = " + pr(d))
    say("x(n+1) = x(n) - f(x(n))/f'(x(n))")
    show()
    x = num("x0 = ")
    n = kit.whole("max iterations [8] = ", 1, 50, 8)
    for i in range(n):
        fx = F(e, x)
        dx = val(d, "x", x)
        if dx is None or abs(dx) < 1e-12:
            say("x" + str(i) + " = " + fmt(x, 8) + ": f'(x) = 0")
            say("FAILS: the tangent is flat, so it never meets the x-axis.")
            say("Try a different x0.")
            show()
            return
        nx = x - fx / dx
        say("x" + str(i + 1) + " = " + fmt(x, 8) + " - (" + fmt(fx, 6) + ")/(" + fmt(dx, 6) + ")")
        say("    = " + fmt(nx, 9))
        if abs(nx) > 1e8:
            say("Diverging - Newton-Raphson fails from this x0.")
            show()
            return
        if abs(nx - x) < TOL[0]:
            x = nx
            say("Converged: root ~ " + fmt(x, 9))
            show()
            return
        x = nx
    say("Not converged after " + str(n) + " steps:")
    say(" last value " + fmt(x, 9))
    say("(oscillating or slow - try another starting value)")
    show()


def fixed():
    echo("Rearrange f(x)=0 as x = g(x)")
    g = get_expr("g(x) = ")
    cas.MAINV[0] = "x"
    x = num("x0 = ")
    n = kit.whole("iterations [10] = ", 1, 100, 10)
    dg = der(g, "x")
    say("x(n+1) = " + pr(g))
    seq = [x]
    for i in range(n):
        y = val(g, "x", x)
        if y is None:
            say("g undefined at x" + str(i) + " - fails")
            show()
            return
        say("x" + str(i + 1) + " = g(" + fmt(x, 8) + ") = " + fmt(y, 9))
        seq.append(y)
        if abs(y) > 1e8:
            say("Diverging.")
            break
        if abs(y - x) < TOL[0]:
            x = y
            break
        x = y
    gd = val(dg, "x", x)
    say("g'(x) = " + pr(dg))
    if gd is not None:
        say("|g'(" + fmt(x, 6) + ")| = " + fmt(abs(gd), 4))
        if abs(gd) < 1:
            say("< 1: converges to a root")
            say("~ " + fmt(x, 9))
            say("Diagram: " + ("STAIRCASE (g' > 0)" if gd > 0 else "COBWEB (g' < 0)"))
        else:
            say(">= 1: this rearrangement")
            say("DIVERGES near the root - try another rearrangement.")
    show()


def set_tol():
    TOL[0] = num("stop when change < ")


def main():
    kit.ANG = "rad"
    kit.menu("== NUMERICAL METHODS ==", [("Sign change", signchange),
                                         ("Root to n d.p.", accuracy),
                                         ("Interval bisection", bisect),
                                         ("Newton-Raphson", newton),
                                         ("Fixed-point x=g(x)", fixed)],
             lambda: [("Tolerance " + fmt(TOL[0]), set_tol)])


kit.start(main)   # menu.py and test.py start tools themselves
