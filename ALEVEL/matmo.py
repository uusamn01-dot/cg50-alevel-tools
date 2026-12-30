# matmo.py - materials, momentum, work/energy/power (OCR B)
import math
try:
    from ALEVEL import kit
    from ALEVEL import form
    from ALEVEL.kit import (num, say, show, fmt, sig)
    from ALEVEL.kit import echo, readln
except ImportError:
    import kit
    import form
    from kit import num, say, show, fmt, sig
    from kit import echo, readln

VARS = {
    "F": ("force", "N"), "A": ("area", "m^2"), "stress": ("stress", "Pa"),
    "strain": ("strain", "-"), "E": ("Young modulus", "Pa"),
    "x": ("extension", "m"), "L": ("original length", "m"),
    "k": ("stiffness", "N/m"), "Es": ("energy stored", "J"),
    "p": ("momentum", "kg m/s"), "m": ("mass", "kg"),
    "v": ("final velocity", "m/s"), "u": ("initial velocity", "m/s"),
    "t": ("time", "s"), "m1": ("mass 1", "kg"), "m2": ("mass 2", "kg"),
    "u1": ("velocity 1 before", "m/s"), "u2": ("velocity 2 before", "m/s"),
    "v1": ("velocity 1 after", "m/s"), "v2": ("velocity 2 after", "m/s"),
    "Ek": ("kinetic energy", "J"), "Ep": ("grav PE", "J"),
    "h": ("height", "m"), "W": ("work done", "J"), "s": ("distance", "m"),
    "theta": ("angle", "deg"), "P": ("power", "W"),
    "eff": ("efficiency", "%"), "Pin": ("power in", "W"),
    "Pout": ("useful power out", "W"),
}

SECTIONS = [
    ("Materials", [
        ("Stress", "stress = F/A"),
        ("Strain", "strain = x/L"),
        ("Young modulus", "E = stress/strain"),
        ("Young (direct)", "E = F*L/(A*x)"),
        ("Hooke's law", "F = k*x"),
        ("Energy (Fx)", "Es = 1/2*F*x"),
        ("Energy (kx^2)", "Es = 1/2*k*x^2")]),
    ("Momentum", [
        ("Momentum", "p = m*v"),
        ("Impulse", "F*t = m*v - m*u"),
        ("Collision", "m1*u1 + m2*u2 = m1*v1 + m2*v2")]),
    ("Energy & power", [
        ("Kinetic energy", "Ek = 1/2*m*v^2"),
        ("KE from momentum", "Ek = p^2/(2*m)"),
        ("Grav PE", "Ep = m*g*h"),
        ("Work done", "W = F*s*cosd(theta)"),
        ("Power", "P = W/t"),
        ("Power (Fv)", "P = F*v"),
        ("Efficiency", "eff = Pout/Pin*100")]),
]


def elastic():
    echo("Collision: elastic or not?")
    m1 = num("m1 = ")
    u1 = num("u1 = ")
    m2 = num("m2 = ")
    u2 = num("u2 = ")
    v1 = num("v1 = ")
    v2 = num("v2 = ")
    pb = m1 * u1 + m2 * u2
    pa = m1 * v1 + m2 * v2
    say("Momentum before = m1 u1 + m2 u2")
    say(" = " + fmt(m1) + "*" + kit.p(u1) + " + " + fmt(m2) + "*" + kit.p(u2) + " = " + fmt(pb))
    say("Momentum after = m1 v1 + m2 v2")
    say(" = " + fmt(m1) + "*" + kit.p(v1) + " + " + fmt(m2) + "*" + kit.p(v2) + " = " + fmt(pa))
    if abs(pb - pa) > 1e-6 * (1 + abs(pb)):
        say(" NOT conserved - check data")
    kb = 0.5 * m1 * u1 ** 2 + 0.5 * m2 * u2 ** 2
    ka = 0.5 * m1 * v1 ** 2 + 0.5 * m2 * v2 ** 2
    say("KE before = 1/2 m1 u1^2 + 1/2 m2 u2^2")
    say(" = 0.5*" + fmt(m1) + "*" + kit.p(u1) + "^2 + 0.5*" + fmt(m2) + "*" + kit.p(u2) + "^2 = " + fmt(kb) + " J")
    say("KE after = 1/2 m1 v1^2 + 1/2 m2 v2^2")
    say(" = 0.5*" + fmt(m1) + "*" + kit.p(v1) + "^2 + 0.5*" + fmt(m2) + "*" + kit.p(v2) + "^2 = " + fmt(ka) + " J")
    if abs(kb - ka) <= 1e-6 * (1 + kb):
        say("KE conserved: ELASTIC")
    else:
        say("KE lost = " + fmt(kb - ka) + " J")
        say(" (" + sig(100 * (kb - ka) / kb) + "%): INELASTIC")
    show()


def forces():
    k = kit.choose("FORCES", ["Resolve F into parts", "Parts -> resultant",
                              "Add several forces", "Weight on a slope"])
    if k == 1:
        F = num("force F (N) = ")
        th = num("angle to horizontal (deg) = ")
        r = kit.rad(th)
        say("Resolve (cos for the side NEXT")
        say(" to the angle, sin for opposite):")
        say("Horizontal: Fx = F cos(theta)")
        say(" = " + fmt(F) + " cos " + fmt(th) + " = " + sig(F * math.cos(r)) + " N")
        say("Vertical: Fy = F sin(theta)")
        say(" = " + fmt(F) + " sin " + fmt(th) + " = " + sig(F * math.sin(r)) + " N")
        say("Check: sqrt(Fx^2 + Fy^2) = " + sig(F) + " N")
    elif k == 2:
        X = num("horizontal part Fx (N) = ")
        Y = num("vertical part Fy (N) = ")
        R = math.sqrt(X * X + Y * Y)
        say("Pythagoras: F = sqrt(Fx^2 + Fy^2)")
        say(" = sqrt(" + kit.p(X) + "^2 + " + kit.p(Y) + "^2)")
        say(" = " + sig(R) + " N")
        say("Angle: tan(theta) = Fy/Fx")
        say(" theta = tan^-1(" + fmt(Y) + "/" + kit.p(X) + ")")
        say(" = " + sig(kit.deg(kit.atan2(Y, X))) + " deg above +x")
    elif k == 3:
        n = kit.whole("how many forces = ", 1, 8)
        X = 0.0
        Y = 0.0
        say("(angles anticlockwise from +x)")
        for i in range(n):
            v = kit.numsn("F" + str(i + 1) + " size,angle = ", 2)
            r = kit.rad(v[1])
            cx, cy = v[0] * math.cos(r), v[0] * math.sin(r)
            say("F" + str(i + 1) + ": " + fmt(v[0]) + "cos" + fmt(v[1]) + " = " + fmt(cx))
            say("     " + fmt(v[0]) + "sin" + fmt(v[1]) + " = " + fmt(cy))
            X += cx
            Y += cy
        say("Sum: X = " + fmt(X) + ", Y = " + fmt(Y))
        R = math.sqrt(X * X + Y * Y)
        say("Resultant = sqrt(X^2 + Y^2)")
        say(" = " + sig(R) + " N")
        say(" at " + sig(kit.deg(kit.atan2(Y, X))) + " deg from +x")
        if R < 1e-9 * (1 + abs(X) + abs(Y)):
            say("Resultant 0: EQUILIBRIUM")
    else:
        m = num("mass m (kg) = ")
        th = num("slope angle (deg) = ")
        g = form.CONST["g"][0]
        W = m * g
        r = kit.rad(th)
        say("Weight W = mg = " + fmt(m) + " * " + fmt(g) + " = " + fmt(W) + " N")
        say("Down the slope: W sin(theta)")
        say(" = " + fmt(W) + " sin " + fmt(th) + " = " + sig(W * math.sin(r)) + " N")
        say("Into the slope: W cos(theta)")
        say(" = " + fmt(W) + " cos " + fmt(th) + " = " + sig(W * math.cos(r)) + " N")
        say(" (= normal reaction if nothing")
        say(" else pushes into the slope)")
    show()


def rebound():
    echo("REBOUND off a wall/floor")
    echo("+ = the way it first moves")
    m = num("mass m (kg) = ")
    u = num("speed before (m/s) = ")
    k = kit.choose("You also know:", ["rebound speed", "force + contact time",
                                      "impulse (N s)", "% of KE lost"])
    if k == 1:
        v = num("rebound speed (m/s) = ")
    elif k in (2, 3):
        if k == 2:
            F = num("force F (N) = ")
            t = num("contact time t (s) = ")
            I = F * t
            say("Impulse = F t = " + fmt(F) + " * " + fmt(t) + " = " + fmt(I) + " N s")
        else:
            I = num("impulse (N s) = ")
        say("Impulse = change in momentum")
        say(" Ft = m(-v) - m u   (rebound is -)")
        say(" so size: Ft = m(u + v)")
        say(" v = Ft/m - u = " + fmt(I) + "/" + fmt(m) + " - " + fmt(u))
        v = I / m - u
        say("REBOUND SPEED v = " + sig(v) + " m/s")
        if v < 0:
            say("(negative: it didn't rebound -")
            say(" check the numbers)")
    else:
        f = num("% of KE lost = ")
        say("KE after = (1 - " + fmt(f) + "/100) KE before")
        say(" 1/2 m v^2 = " + fmt(1 - f / 100) + " * 1/2 m u^2")
        v = u * math.sqrt(1 - f / 100)
        say(" v = u sqrt(" + fmt(1 - f / 100) + ") = " + sig(v) + " m/s")
    say("Momentum before = m u = " + fmt(m * u))
    say("Momentum after = -m v = " + fmt(-m * v))
    dp = m * (u + v)
    say("Change in momentum = m(v + u)")
    say(" = " + fmt(m) + "(" + fmt(v) + " + " + fmt(u) + ") = " + sig(dp) + " kg m/s")
    say(" (away from the wall)")
    kb, ka = 0.5 * m * u * u, 0.5 * m * v * v
    say("KE before = 1/2 m u^2 = " + sig(kb) + " J")
    say("KE after = 1/2 m v^2 = " + sig(ka) + " J")
    say("KE lost = " + sig(kb - ka) + " J")
    if k == 1:
        show()
        t = num("contact time for force (s) [skip] = ", True)
        if t:
            say("Force = change in momentum/time")
            say(" = " + fmt(dp) + "/" + fmt(t) + " = " + sig(dp / t) + " N")
    show()


def collide():
    echo("COLLISION: + = to the right,")
    echo("type - for left-moving")
    k = kit.choose("Find:", ["v2 (v1 known)", "v1 (v2 known)", "Stick together",
                             "Explosion from rest"])
    if k == 4:
        m1 = num("m1 (kg) = ")
        m2 = num("m2 (kg) = ")
        v1 = num("v1 after (m/s) = ")
        say("Total momentum before = 0")
        say(" 0 = m1 v1 + m2 v2")
        v2 = -m1 * v1 / m2
        say(" v2 = -m1 v1/m2 = -" + fmt(m1) + "*" + kit.p(v1) + "/" + fmt(m2))
        say("v2 = " + sig(v2) + " m/s" + (" (opposite way)" if v2 * v1 < 0 else ""))
        E = 0.5 * m1 * v1 * v1 + 0.5 * m2 * v2 * v2
        say("KE released = " + sig(E) + " J")
        show()
        return
    m1 = num("m1 (kg) = ")
    u1 = num("u1 before (m/s) = ")
    m2 = num("m2 (kg) = ")
    u2 = num("u2 before (m/s) = ")
    P = m1 * u1 + m2 * u2
    say("Momentum is conserved:")
    say(" m1 u1 + m2 u2 = m1 v1 + m2 v2")
    say("Before: " + fmt(m1) + "*" + kit.p(u1) + " + " + fmt(m2) + "*" + kit.p(u2))
    say(" = " + fmt(P) + " kg m/s")
    if k == 3:
        v = P / (m1 + m2)
        say("Together: (m1 + m2) v = " + fmt(P))
        say(" v = " + fmt(P) + "/" + fmt(m1 + m2) + " = " + sig(v) + " m/s")
        v1 = v2 = v
    elif k == 1:
        v1 = num("v1 after (m/s) = ")
        v2 = (P - m1 * v1) / m2
        say(fmt(P) + " = " + fmt(m1) + "*" + kit.p(v1) + " + " + fmt(m2) + " v2")
        say(" v2 = (" + fmt(P) + " - " + fmt(m1 * v1) + ")/" + fmt(m2))
        say("v2 = " + sig(v2) + " m/s")
    else:
        v2 = num("v2 after (m/s) = ")
        v1 = (P - m2 * v2) / m1
        say(fmt(P) + " = " + fmt(m1) + " v1 + " + fmt(m2) + "*" + kit.p(v2))
        say(" v1 = (" + fmt(P) + " - " + fmt(m2 * v2) + ")/" + fmt(m1))
        say("v1 = " + sig(v1) + " m/s")
    say("(- means moving left)")
    kb = 0.5 * m1 * u1 ** 2 + 0.5 * m2 * u2 ** 2
    ka = 0.5 * m1 * v1 ** 2 + 0.5 * m2 * v2 ** 2
    say("KE before = " + sig(kb) + " J, after = " + sig(ka) + " J")
    if abs(kb - ka) <= 1e-6 * (1 + kb):
        say("KE conserved: ELASTIC")
    elif ka > kb:
        say("KE gained: impossible unless")
        say(" energy was released (explosion)")
    else:
        say("KE lost " + sig(kb - ka) + " J: INELASTIC")
    show()


def main():
    form.topic("MOMENTUM/FORCES", VARS, SECTIONS, [("Elastic check", elastic),
                                                       ("Forces + parts", forces),
                                                       ("Rebound", rebound),
                                                       ("Collision: find v", collide)])


kit.start(main)   # menu.py and test.py start tools themselves
