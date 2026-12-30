# coord.py - straight lines, circles and vectors (A level Maths)
# Exact fractions and surds where possible.
try:
    from ALEVEL import kit
except ImportError:
    import kit
import math
try:
    from ALEVEL import lin
    from ALEVEL.kit import (say, show, fmt, choose, settings)
    from ALEVEL.frac import (Q, ask, sqrt_txt, quad_roots, ptxt, gcd)
    from ALEVEL.kit import echo, readln
except ImportError:
    import lin
    from kit import say, show, fmt, choose, settings
    from frac import Q, ask, sqrt_txt, quad_roots, ptxt, gcd
    from kit import echo, readln


def pt(prompt):
    x = ask(prompt + " x = ")
    y = ask(prompt + " y = ")
    return x, y


def P(p):
    return "(" + str(p[0]) + ", " + str(p[1]) + ")"


def sq(q):
    # " + 3" / " - 3" / "" for a term after something
    if q.zero():
        return ""
    return (" - " + str(q.ab())) if q.neg() else (" + " + str(q))


def term(co, var, first):
    if co == 0:
        return ""
    mag = "" if (abs(co) == 1 and var) else str(abs(co))
    if first:
        return ("-" if co < 0 else "") + mag + var
    return (" - " if co < 0 else " + ") + mag + var


def line_txt(m, c):
    # y = mx + c, and ax + by + d = 0 with whole numbers
    s = "y = " + ptxt([m, c])
    L = m.d * c.d // gcd(m.d, c.d)
    a, b, d = m.times(L).n, -L, c.times(L).n
    if a < 0 or (a == 0 and b < 0):
        a, b, d = -a, -b, -d
    g = gcd(gcd(a, b), d)
    if g > 1:
        a, b, d = a // g, b // g, d // g
    t = term(a, "x", True)
    t += term(b, "y", t == "")
    t += term(d, "", t == "")
    return s, t + " = 0"


def bra(v, q):
    # (x - a) written with the right sign
    return "(" + v + sq(q.negate()) + ")" if not q.zero() else v


def through(p, m):
    c = p[1] - m.times(p[0])
    ms = str(m)
    if m.neg() or m.d != 1:
        ms = "(" + ms + ")"
    say(" y" + sq(p[1].negate()) + " = " + ms + bra("x", p[0]))
    a, b = line_txt(m, c)
    say(" " + a)
    say("   or " + b)
    return c


def m_two_points():
    A = pt("A")
    B = pt("B")
    dx, dy = B[0] - A[0], B[1] - A[1]
    say("A" + P(A) + ", B" + P(B))
    M = ((A[0] + B[0]).over(2), (A[1] + B[1]).over(2))
    say("Midpoint = ((x1+x2)/2, (y1+y2)/2) = " + P(M))
    d2 = dx.times(dx) + dy.times(dy)
    say("Distance = sqrt((" + str(dx) + ")^2 + (" + str(dy) + ")^2)")
    say(" = sqrt(" + str(d2) + ") = " + sqrt_txt(d2) + " = " + fmt(math.sqrt(d2.f()), 6))
    if dx.zero():
        say("Vertical line: x = " + str(A[0]))
        say("Perpendicular bisector: y = " + str(M[1]))
        show()
        return
    m = dy.over(dx)
    say("Gradient = (y2-y1)/(x2-x1) = " + str(dy) + "/" + str(dx) + " = " + str(m))
    say("Line AB:")
    through(A, m)
    if m.zero():
        say("Perpendicular bisector: x = " + str(M[0]))
    else:
        mp = Q(-1).over(m)
        say("Perpendicular gradient = -1/m = " + str(mp))
        say("Perpendicular bisector:")
        through(M, mp)
    show()


def m_point_grad():
    p = pt("point")
    k = choose("Line:", ["given gradient", "parallel to line",
                         "perpendicular"])
    m = ask("gradient m = ")
    if k == 3:
        say("Perpendicular: m' = -1/" + str(m) + " = " + str(Q(-1).over(m)))
        m = Q(-1).over(m)
    say("Through " + P(p) + " with gradient " + str(m) + ":")
    through(p, m)
    show()


def m_intersect():
    echo("Lines as ax + by = c")
    rows, rhs = [], []
    for i in range(2):
        a = ask("line " + str(i + 1) + " a = ")
        b = ask("        b = ")
        c = ask("        c = ")
        rows.append([a, b])
        rhs.append(c)
    s = lin.solve(rows, rhs, ["x", "y"])
    if s:
        say("Meet at (" + str(s[0]) + ", " + str(s[1]) + ")")
    else:
        say("Parallel lines (or the same line)")
    show()


def circle_from(D, E, F):
    # x^2 + y^2 + Dx + Ey + F = 0 -> centre, radius with working
    say("Complete the square:")
    a, b = D.negate().over(2), E.negate().over(2)
    say(" " + bra("x", a) + "^2" + sq(a.times(a).negate()) + " + " + bra("y", b) + "^2" + sq(b.times(b).negate()) + sq(F) + " = 0")
    r2 = a.times(a) + b.times(b) - F
    say(" " + bra("x", a) + "^2 + " + bra("y", b) + "^2 = " + str(r2))
    if not r2.neg() and not r2.zero():
        say("Centre (" + str(a) + ", " + str(b) + "), radius sqrt(" + str(r2) + ") = " + sqrt_txt(r2))
    else:
        say("r^2 <= 0: not a real circle")
    return a, b, r2


def m_circle_eq():
    echo("x^2 + y^2 + Dx + Ey + F = 0")
    D = ask("D = ")
    E = ask("E = ")
    F = ask("F = ")
    circle_from(D, E, F)
    show()


def m_circle_make():
    k = choose("Circle from:", ["centre + point", "diameter ends", "three points"])
    if k == 1:
        c = pt("centre")
        p = pt("point")
        r2 = (p[0] - c[0]).times(p[0] - c[0]) + (p[1] - c[1]).times(p[1] - c[1])
        say("r^2 = (" + str(p[0] - c[0]) + ")^2 + (" + str(p[1] - c[1]) + ")^2 = " + str(r2))
    elif k == 2:
        A = pt("A")
        B = pt("B")
        c = ((A[0] + B[0]).over(2), (A[1] + B[1]).over(2))
        say("Centre = midpoint = " + P(c))
        r2 = (A[0] - c[0]).times(A[0] - c[0]) + (A[1] - c[1]).times(A[1] - c[1])
        say("r^2 = distance to A squared = " + str(r2))
    else:
        pts = [pt("P" + str(i + 1)) for i in range(3)]
        say("x^2 + y^2 + Dx + Ey + F = 0 through each:")
        rows, rhs = [], []
        for (x, y) in pts:
            rows.append([x, y, Q(1)])
            rhs.append((x.times(x) + y.times(y)).negate())
        s = lin.solve(rows, rhs, ["D", "E", "F"])
        if not s:
            say("Points are in a straight line")
            show()
            return
        a, b, r2 = circle_from(s[0], s[1], s[2])
        c = (a, b)
    say("Equation: " + bra("x", c[0]) + "^2 + " + bra("y", c[1]) + "^2 = " + str(r2))
    say(" radius = " + sqrt_txt(r2))
    show()


def m_tangent():
    c = pt("centre")
    p = pt("point on circle")
    dx, dy = p[0] - c[0], p[1] - c[1]
    say("Radius gradient = " + str(dy) + "/" + str(dx))
    if dx.zero():
        say("Radius vertical -> tangent horizontal")
        say(" y = " + str(p[1]))
    elif dy.zero():
        say("Radius horizontal -> tangent vertical")
        say(" x = " + str(p[0]))
    else:
        m = dy.over(dx)
        say(" = " + str(m) + ", tangent is perpendicular:")
        ms = str(m) if (m.isint() and not m.neg()) else "(" + str(m) + ")"
        r_ = str(Q(-1).over(m))
        say(" m = -1/" + ms + ("" if ("-1/" + ms) == r_ else " = " + r_))
        through(p, Q(-1).over(m))
    show()


def m_line_circle():
    echo("Line y = mx + c and circle")
    echo("(x - a)^2 + (y - b)^2 = r^2")
    m = ask("m = ")
    c = ask("c = ")
    a = ask("a = ")
    b = ask("b = ")
    r2 = ask("r^2 = ")
    say("Substitute y = " + ptxt([m, c]) + ":")
    say(" " + bra("x", a) + "^2 + (" + ptxt([m, c - b]) + ")^2 = " + str(r2))
    A = Q(1) + m.times(m)
    B = Q(-2).times(a) + Q(2).times(m).times(c - b)
    C = a.times(a) + (c - b).times(c - b) - r2
    say(" " + ptxt([A, B, C]) + " = 0")
    D = B.times(B) - Q(4).times(A).times(C)
    say("Discriminant = " + str(D) + ": " + ("2 points (crosses)" if not D.neg() and not D.zero() else ("TANGENT (1 point)" if D.zero() else "no intersection")))
    xs = quad_roots(A, B, C, "x", say)
    for x in xs:
        say(" x = " + fmt(x, 6) + " -> y = " + fmt(m.f() * x + c.f(), 6))
    show()


def root_txt(m2):
    # sqrt(169) = 13, sqrt(80) = 4sqrt(5) = 8.944
    t = sqrt_txt(m2)
    v = fmt(math.sqrt(m2.f()), 6)
    out = "sqrt(" + str(m2) + ")"
    if t != out:
        out += " = " + t
    if t != v:
        out += " = " + v
    return out


def m_vectors():
    k = choose("Vectors:", ["Magnitude, unit", "A to B (AB, distance)",
                            "Point dividing AB in m:n", "Are a, b parallel?",
                            "Angles with axes", "Collinear A, B, C?",
                            "Parallelogram: D", "Angle in triangle"])
    try:
        from ALEVEL.frac import parseQ
    except ImportError:
        from frac import parseQ
    names = ["i", "j", "k"]
    dim = [0]

    def vin(lab):
        # one line: 3,-4 (2D) or 3,-4,12 (3D)
        while True:
            s = readln(lab + " (e.g. 3,-4,12) = ").strip()
            try:
                v = [parseQ(t) for t in s.replace(" ", "").split(",")]
                if len(v) in (2, 3) and (dim[0] == 0 or len(v) == dim[0]):
                    dim[0] = len(v)
                    return v
            except Exception:
                pass
            echo("Type " + ("2 or 3" if dim[0] == 0 else str(dim[0])) + " numbers with commas")

    def vt(v):
        out = ""
        for x, nm in zip(v, names):
            if x.zero():
                continue
            m = x.ab()
            ms = "" if m.eq(1) else (str(m) if m.isint() else "(" + str(m) + ")")
            out += (" - " if x.neg() else " + ") + ms + nm
        if out == "":
            return "0"
        return out[3:] if out.startswith(" + ") else "-" + out[3:]
    if k == 1:
        v = vin("a")
        m2 = sum([x.times(x) for x in v], Q(0))
        say("|a| = sqrt(" + " + ".join(["(" + str(x) + ")^2" for x in v]) + ")")
        say(" = " + root_txt(m2))
        say("Unit vector = a/|a| = (" + vt(v) + ")/" + sqrt_txt(m2))
        if len(v) == 2:
            say("Direction " + fmt(kit.deg(kit.atan2(v[1].f(), v[0].f())), 6) + " deg from i")
    elif k == 2:
        A = vin("A")
        B = vin("B")
        d = [b - a for a, b in zip(A, B)]
        say("AB = b - a = " + vt(d))
        m2 = sum([x.times(x) for x in d], Q(0))
        say("|AB| = " + root_txt(m2))
    elif k == 3:
        A = vin("A")
        B = vin("B")
        mm = ask("m = ")
        nn = ask("n = ")
        t = mm.over(mm + nn)
        say("OP = OA + (m/(m+n)) AB, m/(m+n) = " + str(t))
        p = [a + t.times(b - a) for a, b in zip(A, B)]
        say(" = " + vt(p))
    elif k == 5:
        v = vin("a")
        m2 = sum([x.times(x) for x in v], Q(0))
        L = math.sqrt(m2.f())
        say("|a| = " + root_txt(m2))
        for x, nm in zip(v, ["x", "y", "z"]):
            c = x.f() / L
            say("cos(th_" + nm + ") = " + str(x) + "/" + sqrt_txt(m2) + " = " + fmt(c, 6))
            say(" th_" + nm + " = " + fmt(kit.deg(math.acos(c)), 4) + " deg")
    elif k == 6:
        A = vin("A")
        B = vin("B")
        C = vin("C")
        ab = [b - a for a, b in zip(A, B)]
        bc = [c - b for b, c in zip(B, C)]
        say("AB = " + vt(ab))
        say("BC = " + vt(bc))
        ks = [y.over(x) for x, y in zip(ab, bc) if not x.zero()]
        par = ks and all([k_.eq(ks[0]) for k_ in ks]) and all([(not y.zero()) or x.zero() for x, y in zip(ab, bc)])
        if par:
            say("BC = " + str(ks[0]) + " AB: parallel, and they")
            say("share point B, so A, B, C are")
            say("COLLINEAR (on one straight line)")
        else:
            say("BC is not a multiple of AB:")
            say("NOT collinear")
    elif k == 7:
        A = vin("A")
        B = vin("B")
        C = vin("C")
        say("ABCD: AD = BC (opposite sides)")
        say(" d = a + (c - b)")
        D = [a + c - b for a, b, c in zip(A, B, C)]
        say("D = " + vt(D) + "  (" + ", ".join([str(x) for x in D]) + ")")
    elif k == 8:
        A = vin("A")
        B = vin("B")
        C = vin("C")

        def d2(P, R):
            return sum([(r - p).times(r - p) for p, r in zip(P, R)], Q(0))
        c2, b2, a2 = d2(A, B), d2(A, C), d2(B, C)
        say("Sides: AB = " + root_txt(c2) + ",")
        say(" AC = " + root_txt(b2) + ", BC = " + root_txt(a2))
        say("Cosine rule for angle A:")
        say(" cos A = (AB^2 + AC^2 - BC^2)")
        say("        /(2 AB AC)")
        cA = (c2.f() + b2.f() - a2.f()) / (2 * math.sqrt(c2.f() * b2.f()))
        say(" = (" + str(c2) + " + " + str(b2) + " - " + str(a2) + ")/(2 * " + fmt(math.sqrt(c2.f()), 5) + " * " + fmt(math.sqrt(b2.f()), 5) + ")")
        say(" = " + fmt(cA, 6))
        Ad = kit.deg(math.acos(max(-1.0, min(1.0, cA))))
        say("ANGLE A = " + fmt(Ad, 5) + " deg")
        ar = 0.5 * math.sqrt(c2.f() * b2.f()) * math.sin(math.acos(max(-1.0, min(1.0, cA))))
        say("Area = 1/2 AB AC sin A = " + fmt(ar, 5))
    else:
        a = vin("a")
        b = vin("b")
        ks = [y.over(x) for x, y in zip(a, b) if not x.zero()]
        par = ks and all([k_.eq(ks[0]) for k_ in ks]) and all([(not y.zero()) or x.zero() for x, y in zip(a, b)])
        say("Compare b/a component by component:")
        say(" " + ", ".join([str(y) + "/" + (str(x) if not x.neg() else "(" + str(x) + ")") for x, y in zip(a, b) if not x.zero()]))
        if par:
            k0 = ks[0]
            say("PARALLEL: b = " + ("" if k0.eq(1) else ("-" if k0.eq(-1) else (str(k0) if k0.isint() else "(" + str(k0) + ")"))) + "a")
        else:
            say("NOT parallel (ratios differ)")
    show()


def main():
    kit.menu("== COORDINATES ==", [("Two points", m_two_points),
                                   ("Line from point", m_point_grad),
                                   ("Two lines meet", m_intersect),
                                   ("Circle equation", m_circle_eq),
                                   ("Make a circle", m_circle_make),
                                   ("Tangent to circle", m_tangent),
                                   ("Line meets circle", m_line_circle),
                                   ("Vectors", m_vectors)])


kit.start(main)   # menu.py and test.py start tools themselves
