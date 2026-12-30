# mech.py - A level Maths mechanics with full working
# Slopes and friction, pulleys, towing, ladders, beams, forces,
# variable acceleration (calculus), vectors F = ma.
try:
    from ALEVEL import kit
except ImportError:
    import kit
import math
try:
    from ALEVEL import lin
    from ALEVEL.kit import (say, show, fmt, choose, num, nums, settings)
    from ALEVEL.kit import echo, readln
except ImportError:
    import lin
    from kit import say, show, fmt, choose, num, nums, settings
    from kit import echo, readln

G = [9.8]


def f6(x):
    return fmt(x, 5)


def g():
    return G[0]


def rad(d):
    return kit.rad(d)


def cs(a):
    # (cos a, sin a) in degrees, exact at 0, 90, 180, 270
    r = a % 360
    if r in (0, 90, 180, 270):
        return {0: (1.0, 0.0), 90: (0.0, 1.0), 180: (-1.0, 0.0), 270: (0.0, -1.0)}[r]
    return math.cos(rad(a)), math.sin(rad(a))


# ---------------- slopes ----------------

def m_slope():
    m = num("mass m (kg) = ")
    th = num("slope angle (deg) = ")
    mu = num("mu (0 = smooth) = ")
    P = num("extra force P (N) [0] = ", True) or 0.0
    d = 1
    if P:
        d = choose("P acts:", ["up the slope", "down the slope",
                               "horizontally (into slope)"])
    s, c = math.sin(rad(th)), math.cos(rad(th))
    W = m * g()
    say("Weight mg = " + f6(m) + " * " + f6(g()) + " = " + f6(W) + " N")
    say("Resolve perpendicular to slope:")
    Pp = 0.0
    Pn = 0.0
    if P:
        if d == 1:
            Pp = P
        elif d == 2:
            Pp = -P
        else:
            Pp = P * c
            Pn = P * s
            say(" P components: along " + f6(P) + "cos" + f6(th) + " = " + f6(Pp))
            say("   into slope " + f6(P) + "sin" + f6(th) + " = " + f6(Pn))
    R = W * c + Pn
    say(" R = mg cos" + f6(th) + (" + P sin" + f6(th) if Pn else "") + " = " + f6(R) + " N")
    Fmax = mu * R
    say("Max friction = mu R = " + f6(mu) + " * " + f6(R) + " = " + f6(Fmax) + " N")
    down = W * s
    say("Weight down slope = mg sin" + f6(th) + " = " + f6(down) + " N")
    net = Pp - down
    if P:
        say("Without friction, net force up")
        say(" slope = " + f6(Pp) + " - " + f6(down) + " = " + f6(net) + " N")
    if abs(net) <= Fmax + 1e-12:
        say(f6(abs(net)) + " <= " + f6(Fmax) + ": friction can")
        say("hold it - stays at REST")
        say(" (friction = " + f6(abs(net)) + " N, " + ("up" if net < 0 else "down") + " slope)")
        if abs(abs(net) - Fmax) < 1e-9:
            say(" limiting equilibrium")
    else:
        way = "up" if net > 0 else "down"
        say(f6(abs(net)) + " > " + f6(Fmax) + ": it MOVES " + way)
        say("Friction acts " + ("down" if net > 0 else "up") + " the slope:")
        Fr = abs(net) - Fmax
        say(" F = ma: " + f6(abs(net)) + " - " + f6(Fmax) + " = " + f6(m) + "a")
        a = Fr / m
        say(" a = " + f6(Fr) + "/" + f6(m) + " = " + f6(a) + " m/s^2 " + way + " slope")
    show()


def m_slope_P():
    m = num("mass m (kg) = ")
    th = num("slope angle (deg) = ")
    mu = num("mu = ")
    d = choose("P acts:", ["parallel to slope", "horizontally"])
    way = choose("About to move:", ["UP the slope", "DOWN the slope"])
    s, c = math.sin(rad(th)), math.cos(rad(th))
    W = m * g()
    sg = 1 if way == 1 else -1
    say("Limiting: friction = mu R, acting")
    say(" " + ("down" if way == 1 else "up") + " the slope")
    if d == 1:
        say("Perpendicular: R = mg cos" + f6(th) + " = " + f6(W * c))
        say("Parallel: P = mg sin" + f6(th) + (" + " if sg > 0 else " - ") + "mu R")
        P = W * s + sg * mu * W * c
        say(" P = " + f6(W * s) + (" + " if sg > 0 else " - ") + f6(mu * W * c) + " = " + f6(P) + " N")
    else:
        say("Perpendicular: R = mg cos" + f6(th) + " + P sin" + f6(th))
        say("Parallel: P cos" + f6(th) + " = mg sin" + f6(th) + (" + " if sg > 0 else " - ") + "mu R")
        say("Substitute R:")
        say(" P(cos - " + ("" if sg > 0 else "-") + "mu sin) = mg(sin " + ("+" if sg > 0 else "-") + " mu cos)")
        den = c - sg * mu * s
        P = W * (s + sg * mu * c) / den
        say(" P = " + f6(W) + "(" + f6(s) + ("+" if sg > 0 else "-") + f6(mu * c) + ")/(" + f6(den) + ")")
        say("   = " + f6(P) + " N")
    if P < 0:
        say("(negative: no push needed - it would move by itself)")
    show()


# ---------------- connected particles ----------------

def m_pulley():
    k = choose("Set-up:", ["Both hanging", "One on table",
                           "One on slope", "Car + trailer"])
    if k == 4:
        return towing()
    if k == 1:
        m1 = num("heavier mass m1 = ")
        m2 = num("lighter mass m2 = ")
        say("m1: " + f6(m1) + "g - T = " + f6(m1) + "a  (1)")
        say("m2: T - " + f6(m2) + "g = " + f6(m2) + "a  (2)")
        say("(1)+(2): (" + f6(m1) + " - " + f6(m2) + ")g = (" + f6(m1) + " + " + f6(m2) + ")a")
        a = (m1 - m2) * g() / (m1 + m2)
        say(" a = " + f6(a) + " m/s^2")
        T = m2 * (g() + a)
        say("T = m2(g + a) = " + f6(m2) + "(" + f6(g()) + " + " + f6(a) + ") = " + f6(T) + " N")
        say("Force on pulley = 2T = " + f6(2 * T) + " N")
    else:
        m1 = num("mass on " + ("table" if k == 2 else "slope") + " m1 = ")
        m2 = num("hanging mass m2 = ")
        mu = num("mu = ")
        th = 0.0 if k == 2 else num("slope angle (deg) = ")
        s, c = math.sin(rad(th)), math.cos(rad(th))
        R = m1 * g() * c
        say("R = m1 g" + (" cos" + f6(th) if k == 3 else "") + " = " + f6(R) + " N")
        F = mu * R
        say("Max friction mu R = " + f6(F) + " N")
        drive = m2 * g() - m1 * g() * s
        say("Driving force = m2 g" + (" - m1 g sin" + f6(th) if k == 3 else "") + " = " + f6(drive) + " N")
        if drive <= F:
            say(f6(drive) + " <= " + f6(F) + ": system stays at rest")
            show()
            return
        say("Moves: hanging mass falls")
        say("m2: " + f6(m2) + "g - T = " + f6(m2) + "a  (1)")
        say("m1: T - " + (f6(m1) + "g sin" + f6(th) + " - " if k == 3 else "") + f6(F) + " = " + f6(m1) + "a  (2)")
        a = (drive - F) / (m1 + m2)
        say("(1)+(2): " + f6(drive - F) + " = " + f6(m1 + m2) + "a")
        say(" a = " + f6(a) + " m/s^2")
        T = m2 * (g() - a)
        say("T = m2(g - a) = " + f6(T) + " N")
        if k == 2:
            say("Pulley force = T sqrt2 = " + f6(T * math.sqrt(2)) + " N (45 deg)")
    show()


def towing():
    M = num("car mass = ")
    m = num("trailer mass = ")
    D = num("driving force D = ")
    R1 = num("resistance on car = ")
    R2 = num("resistance on trailer = ")
    say("Whole system: D - R1 - R2 = (M + m)a")
    say(" " + f6(D) + " - " + f6(R1) + " - " + f6(R2) + " = " + f6(M + m) + "a")
    a = (D - R1 - R2) / (M + m)
    say(" a = " + f6(a) + " m/s^2")
    say("Trailer alone: T - R2 = m a")
    T = R2 + m * a
    say(" T = " + f6(R2) + " + " + f6(m) + " * " + f6(a) + " = " + f6(T) + " N")
    say("(check car: D - R1 - T = " + f6(D - R1 - T) + " = Ma = " + f6(M * a) + ")")
    show()


# ---------------- ladders and beams ----------------

def m_ladder():
    echo("Uniform ladder, smooth wall, rough ground")
    L = num("length L = ")
    m = num("ladder mass m = ")
    M = num("person mass (0 none) = ")
    find = choose("Find:", ["least mu (angle given)", "least angle (mu given)",
                            "how far up person can go"])
    th = num("angle with ground (deg) = ") if find != 2 else None
    mu = num("mu = ") if find != 1 else None
    d = num("person's distance up ladder = ") if (M and find != 3) else 0.0
    say("Forces: R up at foot, F friction towards wall, S from wall")
    say("Vertical: R = " + ("(m + M)g = (" + f6(m) + " + " + f6(M) + ")" if M else "mg = " + f6(m)) + " * " + f6(g()) + " = " + f6((m + M) * g()) + " N")
    say("Horizontal: F = S")
    say("Moments about the foot:")
    say(" S L sin(th) = mg(L/2)cos(th)" + (" + Mg d cos(th)" if M else ""))
    R = (m + M) * g()
    if find == 1:
        t = rad(th)
        S = (m * g() * L / 2 + M * g() * d) * math.cos(t) / (L * math.sin(t))
        say(" S * " + f6(L) + " sin" + f6(th) + " = " + f6(m * g()) + " * " + f6(L / 2) + " cos" + f6(th) +
            (" + " + f6(M * g()) + " * " + f6(d) + " cos" + f6(th) if M else ""))
        say(" " + f6(L * math.sin(t)) + " S = " + f6((m * g() * L / 2 + M * g() * d) * math.cos(t)))
        say(" S = " + f6(S) + " N = F")
        say("Need F <= mu R: mu >= F/R = " + f6(S) + "/" + f6(R))
        say(" least mu = " + f6(S / R))
    elif find == 2:
        say("Limiting: F = mu R = " + f6(mu * R))
        k = (m * g() * L / 2 + M * g() * d) / (L * mu * R)
        say(" tan(th) = (mg L/2 + Mg d)/(L mu R) = " + f6(k))
        say(" least angle = " + f6(kit.deg(math.atan(k))) + " deg")
    else:
        t = rad(th)
        say("Limiting: S = F = mu R = " + f6(mu * R))
        dd = (mu * R * L * math.sin(t) - m * g() * L / 2 * math.cos(t)) / (M * g() * math.cos(t))
        say(" Mg d cos = mu R L sin - mg(L/2)cos")
        say(" d = " + f6(dd) + (" (reaches the top)" if dd >= L else ""))
    show()


def m_beam():
    L = num("beam length = ")
    m = num("beam mass = ")
    cg = num("beam centre of mass from left [L/2] = ", True)
    if cg is None:
        cg = L / 2
    s1 = num("support 1 position = ")
    s2 = num("support 2 position = ")
    n = kit.whole("number of point loads = ", 0, 10)
    loads = [(m, cg)]
    for i in range(n):
        while True:
            v = nums("load " + str(i + 1) + " mass,position: ")
            if len(v) == 2:
                break
            echo("Type both, e.g. 2,5")
        loads.append((v[0], v[1]))
    tot = sum([w for w, x in loads]) * g()
    say("Total weight = " + f6(tot) + " N")
    say("Moments about support 1 (x = " + f6(s1) + "):")
    mom = 0.0
    for w, x in loads:
        say(" " + f6(w) + "g * " + kit.p(x - s1) + " = " + f6(w * g() * (x - s1)))
        mom += w * g() * (x - s1)
    R2 = mom / (s2 - s1)
    say(" R2 * " + f6(s2 - s1) + " = " + f6(mom) + " -> R2 = " + f6(R2) + " N")
    R1 = tot - R2
    say("Vertical: R1 = " + f6(tot) + " - " + f6(R2) + " = " + f6(R1) + " N")
    if R1 < 0 or R2 < 0:
        say("A negative reaction means the beam would TILT - not possible")
    show()


# ---------------- forces ----------------

def m_forces():
    k = choose("Find:", ["Resultant", "2 unknown forces (equilibrium)"])
    n = kit.whole("number of known forces = ", 1, 10)
    fs = []
    for i in range(n):
        v = nums("force " + str(i + 1) + " magnitude,angle: ")
        fs.append((v[0], v[1]))
    say("(angles anticlockwise from +x)")
    X = 0.0
    Y = 0.0
    for F, a in fs:
        c_, s_ = cs(a)
        cx, cy = F * c_, F * s_
        say(" " + f6(F) + " at " + f6(a) + ": (" + f6(cx) + ", " + f6(cy) + ")")
        X += cx
        Y += cy
    say("Sum: X = " + f6(X) + ", Y = " + f6(Y))
    if k == 1:
        Rm = math.sqrt(X * X + Y * Y)
        say("Resultant = sqrt(X^2 + Y^2) = " + f6(Rm) + " N")
        say(" direction " + f6(kit.deg(kit.atan2(Y, X))) + " deg from +x")
    else:
        a1 = num("unknown P angle = ")
        a2 = num("unknown Q angle = ")
        say("Equilibrium: components sum to 0")
        A = [[cs(a1)[0], cs(a2)[0]], [cs(a1)[1], cs(a2)[1]]]
        sol = lin.solve(A, [-X, -Y], ["P", "Q"], ["(x)", "(y)"])
        if sol and any([(v.f() if hasattr(v, "f") else v) < 0 for v in sol]):
            say("(negative = the force acts the opposite way)")
    show()


def m_vec():
    echo("Resultant force F = (X, Y) N")
    X = num("X = ")
    Y = num("Y = ")
    m = num("mass m = ")
    say("F = ma: a = F/m = (" + f6(X / m) + ", " + f6(Y / m) + ")")
    a = math.sqrt(X * X + Y * Y) / m
    say("|a| = " + f6(a) + " m/s^2, direction " + f6(kit.deg(kit.atan2(Y, X))) + " deg")
    t = num("time t for velocity (blank skip) = ", True)
    if t is not None:
        ux = num("u x = ")
        uy = num("u y = ")
        vx, vy = ux + X / m * t, uy + Y / m * t
        say("v = u + at = (" + f6(ux) + " + " + f6(X / m) + "*" + f6(t) + ", " + f6(uy) + " + " + f6(Y / m) + "*" + f6(t) + ")")
        say(" = (" + f6(vx) + ", " + f6(vy) + "), speed " + f6(math.sqrt(vx * vx + vy * vy)))
    show()


# ---------------- variable acceleration ----------------

def m_varacc():
    try:
        from ALEVEL import cas
        from ALEVEL.frac import Q
    except ImportError:
        import cas
        from frac import Q
    k = choose("Given:", ["s(t) displacement", "v(t) velocity", "a(t) acceleration"])
    e = cas.get_expr(["s", "v", "a"][k - 1] + "(t) = ")
    cas.MAINV[0] = "t"
    e = cas.simp(e)
    T = cas.V("t")

    def integ(f, label, c0_name):
        p = cas.expandp(f, "t")
        if p is None:
            say("Only polynomials here - use integ.py for other functions")
            return None
        parts = []
        for kk in p:
            n = Q(kk[0], kk[1]) + Q(1)
            parts.append(cas.mul([cas.N(p[kk].over(n)), cas.pw(T, cas.N(n))]))
        F = cas.simp(cas.add(parts))
        say(label + " = int " + cas.pr(f) + " dt = " + cas.pr(F) + " + c")
        t0 = num("known time t = ")
        v0 = num("value of " + c0_name + " then = ")
        c = v0 - cas.ev(F, {"t": t0})
        say(" " + c0_name + "(" + f6(t0) + ") = " + f6(v0) + ": c = " + f6(c))
        return cas.simp(cas.add([F, cas.N(cas.frac_of(c, 100000))]))
    if k == 1:
        s = e
        v = cas.der(s, "t")
        say("v = ds/dt = " + cas.pr(v))
        a = cas.der(v, "t")
        say("a = dv/dt = " + cas.pr(a))
    elif k == 2:
        v = e
        a = cas.der(v, "t")
        say("a = dv/dt = " + cas.pr(a))
        show()
        s = integ(v, "s", "s")
    else:
        a = e
        show()
        v = integ(a, "v", "v")
        show()
        s = integ(v, "s", "s") if v is not None else None
    if v is None:
        show()
        return
    if s is not None:
        say("s = " + cas.pr(s))
    say("v = " + cas.pr(v) + ",  a = " + cas.pr(a))
    rs = [r for r in cas.nroots(lambda t: cas.val(v, "t", t), 0, 100, 800) if r >= 0]
    if rs:
        say("v = 0 (instantaneous rest) at")
        say(" t = " + ", ".join([f6(r) for r in rs]))
    show()
    while True:
        c = choose("Next:", ["Values at time t", "Distance t1 to t2"], True)
        if c == 0:
            return
        if c == 1:
            t = num("t = ")
            if s is not None:
                say("s = " + f6(cas.ev(s, {"t": t})))
            say("v = " + f6(cas.ev(v, {"t": t})) + ", a = " + f6(cas.ev(a, {"t": t})))
        elif s is not None:
            t1 = num("t1 = ")
            t2 = num("t2 = ")
            pts = [t1] + [r for r in rs if t1 < r < t2] + [t2]
            tot = 0.0
            say("Split where v = 0 (changes direction):")
            for i in range(len(pts) - 1):
                d = cas.ev(s, {"t": pts[i + 1]}) - cas.ev(s, {"t": pts[i]})
                say(" s(" + f6(pts[i + 1]) + ") - s(" + f6(pts[i]) + ") = " + f6(d))
                tot += abs(d)
            say("Distance travelled = " + f6(tot) + " m")
        show()


def set_g():
    G[0] = 9.81 if G[0] == 9.8 else 9.8


def main():
    kit.ANG = "deg"
    kit.menu(lambda: "== MECHANICS g=" + fmt(G[0]) + " ==",
             [("Slope: moves?", m_slope),
              ("Slope: force P", m_slope_P),
              ("Pulleys / towing", m_pulley), ("Ladder", m_ladder),
              ("Beam on supports", m_beam),
              ("Forces", m_forces),
              ("F = ma (vectors)", m_vec),
              ("Variable accel", m_varacc)],
             [("g: 9.8 <-> 9.81", set_g)])


kit.start(main)   # menu.py and test.py start tools themselves
