# quad.py - quadratics, inequalities, discriminant problems,
# simultaneous equations and surds (A level Maths Y1)
try:
    from ALEVEL import kit
    from ALEVEL import cas
    from ALEVEL import lin
    from ALEVEL.kit import say, show, choose, settings
    from ALEVEL.frac import (Q, ask, quad_roots, sqrt_txt, ptxt)
    from ALEVEL.cas import (get_expr, pr, simp, subst, V, N, expandp)
    from ALEVEL.kit import echo, readln
except ImportError:
    import kit
    import cas
    import lin
    from kit import say, show, choose, settings
    from frac import Q, ask, quad_roots, sqrt_txt, ptxt
    from cas import get_expr, pr, simp, subst, V, N, expandp
    from kit import echo, readln

OPS = ["< 0", "<= 0", "> 0", ">= 0"]


def sq(q):
    return (" - " + str(q.ab())) if q.neg() else (" + " + str(q))


def qtxt(a, b, c, v="x"):
    return ptxt([a, b, c], v)


def m_quad():
    a, b, c = ask("a = "), ask("b = "), ask("c = ")
    say(qtxt(a, b, c) + " = 0")
    say("Discriminant:")
    quad_roots(a, b, c, "x", say)
    D = b.times(b) - Q(4).times(a).times(c)
    say("So " + ("two real roots" if not D.neg() and not D.zero() else ("one repeated root" if D.zero() else "no real roots")))
    say("")
    say("Complete the square:")
    p = b.over(a.times(2))
    q = c - b.times(b).over(a.times(4))
    pre = "" if a.eq(1) else ("-" if a.eq(-1) else (str(a) if a.isint() else "(" + str(a) + ")"))
    say(" " + pre + ("(" if pre else "") + qtxt(Q(1), b.over(a), Q(0)) + (")" if pre else "") + sq(c))
    say(" = " + pre + "(x" + sq(p) + ")^2" + sq(q))
    say("Turning point: (" + str(p.negate()) + ", " + str(q) + ")")
    say(" " + ("minimum" if not a.neg() else "maximum") + " (a " + (">" if not a.neg() else "<") + " 0)")
    say("Line of symmetry x = " + str(p.negate()))
    say("y-intercept (0, " + str(c) + ")")
    show()


def m_ineq():
    a, b, c = ask("a = "), ask("b = "), ask("c = ")
    op = OPS[choose("Solve " + qtxt(a, b, c), OPS) - 1]
    say("Solve " + qtxt(a, b, c) + " " + op)
    rs = solve_ineq(a, b, c, op)
    say("ANSWER: " + rs)
    show()


def solve_ineq(a, b, c, op, v="x"):
    if a.neg():
        say("Multiply by -1 (flips sign):")
        a, b, c = a.negate(), b.negate(), c.negate()
        op = {"< 0": "> 0", "<= 0": ">= 0", "> 0": "< 0", ">= 0": "<= 0"}[op]
        say(" " + qtxt(a, b, c, v) + " " + op)
    say("Critical values (= 0):")
    rs = quad_roots(a, b, c, v, say)
    eq = "=" in op
    lt = "<" in op
    if not rs:
        say("No roots: the U-shaped curve is always above the axis")
        return ("all real " + v) if not lt else "no solutions"
    if len(rs) == 1:
        r = "%.6g" % rs[0]
        say("Touches the axis at " + v + " = " + r)
        if lt:
            return (v + " = " + r) if eq else "no solutions"
        return ("all real " + v) if eq else (v + " != " + r)
    r1, r2 = "%.6g" % rs[0], "%.6g" % rs[1]
    say("U-shaped (a > 0): below the axis BETWEEN the roots, above")
    say("OUTSIDE them")
    s = "<=" if eq else "<"
    if lt:
        return r1 + " " + s + " " + v + " " + s + " " + r2
    g = ">=" if eq else ">"
    return v + " " + s + " " + r1 + " or " + v + " " + g + " " + r2


def m_disc():
    echo("ax^2 + bx + c with k in it,")
    echo("e.g. a = k, b = 4, c = k - 3")
    A = get_expr("a = ")
    B = get_expr("b = ")
    C = get_expr("c = ")
    kind = choose("Condition:", ["2 distinct roots", "Equal roots",
                                 "No real roots", "Real roots (any)"])
    op = {1: "> 0", 2: "= 0", 3: "< 0", 4: ">= 0"}[kind]
    cas.MAINV[0] = "k"
    D = simp(cas.add([cas.pw(B, N(2)), cas.mul([N(-4), A, C])]))
    say("Discriminant b^2 - 4ac " + op)
    say(" (" + pr(B) + ")^2 - 4(" + pr(A) + ")(" + pr(C) + ") " + op)
    p = expandp(D, "k")
    if p is None or any([k[1] != 1 or k[0] > 2 or k[0] < 0 for k in p]):
        say("Not a quadratic in k")
        show()
        return
    a = p.get((2, 1), Q(0))
    b = p.get((1, 1), Q(0))
    c = p.get((0, 1), Q(0))
    say(" " + qtxt(a, b, c, "k") + " " + op)
    if op == "= 0":
        if a.zero():
            say(" k = " + str(c.negate().over(b)))
        else:
            quad_roots(a, b, c, "k", say)
    elif a.zero():
        r = c.negate().over(b)
        say(" linear: critical k = " + str(r))
        flip = b.neg()
        sgn = op[0]
        if flip:
            sgn = "<" if sgn == ">" else ">"
        say("ANSWER: k " + sgn + ("=" if "=" in op else "") + " " + str(r))
    else:
        say("ANSWER: " + solve_ineq(a, b, c, {"> 0": "> 0", "< 0": "< 0", ">= 0": ">= 0"}[op], "k"))
    show()


def m_simlin():
    n = int(choose("Unknowns:", ["2 (x, y)", "3 (x, y, z)"]) + 1)
    names = ["x", "y", "z"][:n]
    A = []
    b = []
    for i in range(n):
        echo("Equation " + str(i + 1) + ": coefficients then answer")
        row = [ask(" " + nm + " coefficient = ") for nm in names]
        A.append(row)
        b.append(ask(" = "))
    sol = lin.solve(A, b, names)
    if sol:
        say("SOLUTION: " + ", ".join([names[i] + " = " + str(sol[i]) for i in range(n)]))
    show()


def m_linquad():
    echo("Linear: write as y = ... or x = ...")
    s = readln("Linear (e.g. y = 5 - x): ").strip().replace(" ", "")
    if "=" not in s or s[0] not in "xy":
        echo("Start with y = or x =")
        return
    sv = s[0]
    other = "x" if sv == "y" else "y"
    cas.MAINV[0] = other
    lexpr = simp(cas.parse(s.split("=", 1)[1]))
    q = readln("Curve (e.g. x^2+y^2=13): ").strip()
    if "=" not in q:
        echo("Needs =")
        return
    L, R = q.split("=", 1)
    curve = simp(cas.add([cas.parse(L), cas.neg(cas.parse(R))]))
    say("Substitute " + sv + " = " + pr(lexpr) + " into")
    say(" " + q)
    e = simp(subst(curve, sv, lexpr))
    p = expandp(e, other)
    if p is None or any([k[1] != 1 or k[0] > 2 or k[0] < 0 for k in p]):
        say("Didn't give a quadratic")
        show()
        return
    a = p.get((2, 1), Q(0))
    b = p.get((1, 1), Q(0))
    c = p.get((0, 1), Q(0))
    say(" " + qtxt(a, b, c, other) + " = 0")
    if a.zero():
        if b.zero():
            say(" no solution")
            show()
            return
        rs = [c.negate().over(b).f()]
        say(" " + other + " = " + str(c.negate().over(b)))
    else:
        rs = quad_roots(a, b, c, other, say)
        if not rs:
            say("No real roots: the line and curve do NOT meet")
    if len(rs) == 1 and not a.zero():
        say("One solution: line is a TANGENT")
    for r in rs:
        yv = cas.ev(lexpr, {other: r})
        say(" " + other + " = " + ("%.6g" % r) + " -> " + sv + " = " + pr(lexpr) + " = " + ("%.6g" % yv))
    show()


def m_surd():
    echo("Rationalise a/(b + c sqrt(d))")
    a, b, c, d = ask("a = "), ask("b = "), ask("c = "), ask("d = ")
    rt = ("" if c.eq(1) else str(c)) + "sqrt(" + str(d) + ")"
    say(str(a) + "/(" + str(b) + " + " + rt + ")")
    say("Multiply top and bottom by the")
    say("conjugate (" + str(b) + " - " + rt + "):")
    den = b.times(b) - c.times(c).times(d)
    say(" bottom = " + str(b) + "^2 - (" + rt + ")^2")
    say("   = " + str(b.times(b)) + " - " + str(c.times(c).times(d)) + " = " + str(den))
    say(" top = " + str(a) + "(" + str(b) + " - " + rt + ")")
    p, q = a.times(b).over(den), a.negate().times(c).over(den)
    say("ANSWER: " + str(p) + sq(q) + " sqrt(" + str(d) + ")")
    show()


def main():
    kit.menu("== QUADRATICS ==", [("Solve, complete sq", m_quad),
                                  ("Inequality", m_ineq),
                                  ("Discriminant (k)", m_disc),
                                  ("Simultaneous eqns", m_simlin),
                                  ("Line meets curve", m_linquad),
                                  ("Rationalise surd", m_surd)])


kit.start(main)   # menu.py and test.py start tools themselves
