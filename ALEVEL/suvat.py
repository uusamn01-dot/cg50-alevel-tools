# SUVAT solver for the fx-CG50 (Casio MicroPython 1.9.4)
# Every line of working is shown. A level Physics + Maths mechanics.
# Inputs accept maths: 3/2, sqrt(2), 20*sin(30), -g
# sin/cos/tan here use DEGREES. g = gravity setting.

from math import sqrt, atan, asin, acos, log, pi

try:
    from ALEVEL import kit
    from ALEVEL.kit import rad as radians, deg as degrees, atan2
    from ALEVEL.kit import (say, show, fmt, sig, p, choose)
    from ALEVEL.kit import echo, readln
except ImportError:
    import kit
    from kit import rad as radians, deg as degrees, atan2
    from kit import say, show, fmt, sig, p, choose
    from kit import echo, readln

G = [9.81]   # gravity: 9.81 physics, 9.8 maths (Settings)


def num(prompt, blank=False):
    return kit.num(prompt, blank, {"g": G[0]})


def dsin(d):
    from math import sin
    return sin(radians(d))


# ---------------- 1D constant acceleration ----------------

NAMES = "suvat"
UNIT = {"s": "m", "u": "m/s", "v": "m/s", "a": "m/s^2", "t": "s"}
EQ = {"s": "v = u + at",
      "a": "s = (u+v)t/2",
      "v": "s = ut + 1/2 at^2",
      "u": "s = vt - 1/2 at^2",
      "t": "v^2 = u^2 + 2as"}


def sg(x, tail=""):
    # " + 3t" / " - 3t" style term, empty if zero
    if x == 0:
        return ""
    if x < 0:
        return " - " + fmt(-x) + tail
    return " + " + fmt(x) + tail


def quad(A, B, C, var):
    # solve A var^2 + B var + C = 0 with working, return real roots
    say("Quadratic in " + var + ":")
    say(" " + fmt(A) + var + "^2" + sg(B, var) + sg(C) + " = 0")
    if abs(A) < 1e-12:
        if abs(B) < 1e-12:
            say(" No solution (no " + var + " term)")
            return []
        r = -C / B
        say(" Linear: " + var + " = " + fmt(-C) + "/" + p(B) + " = " + fmt(r))
        return [r]
    D = B * B - 4 * A * C
    say(" b^2-4ac = " + p(B) + "^2 - 4*" + p(A) + "*" + p(C))
    say("         = " + fmt(D))
    if D < -1e-12:
        say(" b^2-4ac < 0: no real solution - this value is never reached.")
        return []
    if D < 0:
        D = 0
    rD = sqrt(D)
    say(" " + var + " = (-b +/- sqrt(b^2-4ac))/2a")
    say("   = (" + fmt(-B) + " +/- " + fmt(rD) + ")/" + p(2 * A))
    r1 = (-B + rD) / (2 * A)
    r2 = (-B - rD) / (2 * A)
    if D == 0:
        say(" " + var + " = " + fmt(r1) + " (repeated)")
        return [r1]
    say(" " + var + " = " + fmt(r1) + " or " + fmt(r2))
    return [r1, r2]


NONLIN = (("v", "t"), ("u", "t"), ("t", "v"), ("t", "u"))


def solve_eq(miss, X, k):
    # solve the equation without 'miss' for X, showing the result
    r = solve_raw(miss, X, k)
    if (miss, X) not in NONLIN and len(r) == 1:
        say(" " + X + " = " + fmt(r[0]) + " " + UNIT[X])
    return r


def solve_raw(miss, X, k):
    # solve the equation that has no 'miss' for X. k = knowns. Returns list
    s = k.get("s")
    u = k.get("u")
    v = k.get("v")
    a = k.get("a")
    t = k.get("t")
    say("Find " + X + ": no " + miss + " -> use")
    say(" " + EQ[miss])
    try:
        if miss == "s":  # v = u + at
            if X == "v":
                say(" v = " + p(u) + " + " + p(a) + "*" + p(t))
                return [u + a * t]
            if X == "u":
                say(" u = v - at")
                say("   = " + p(v) + " - " + p(a) + "*" + p(t))
                return [v - a * t]
            if X == "a":
                say(" a = (v - u)/t")
                say("   = (" + p(v) + " - " + p(u) + ")/" + p(t))
                return [(v - u) / t]
            if X == "t":
                say(" t = (v - u)/a")
                say("   = (" + p(v) + " - " + p(u) + ")/" + p(a))
                return [(v - u) / a]
        if miss == "a":  # s = (u+v)t/2
            if X == "s":
                say(" s = (" + p(u) + " + " + p(v) + ")x" + p(t) + "/2")
                return [(u + v) * t / 2]
            if X == "u":
                say(" u = 2s/t - v")
                say("   = 2*" + p(s) + "/" + p(t) + " - " + p(v))
                return [2 * s / t - v]
            if X == "v":
                say(" v = 2s/t - u")
                say("   = 2*" + p(s) + "/" + p(t) + " - " + p(u))
                return [2 * s / t - u]
            if X == "t":
                say(" t = 2s/(u + v)")
                say("   = 2*" + p(s) + "/(" + p(u) + " + " + p(v) + ")")
                return [2 * s / (u + v)]
        if miss == "v":  # s = ut + 1/2at^2
            if X == "s":
                say(" s = " + p(u) + "*" + p(t) + " + 0.5*" + p(a) + "*" + p(t) + "^2")
                return [u * t + 0.5 * a * t * t]
            if X == "u":
                say(" u = (s - 1/2 at^2)/t")
                say("   = (" + p(s) + " - 0.5*" + p(a) + "*" + p(t) + "^2)/" + p(t))
                return [(s - 0.5 * a * t * t) / t]
            if X == "a":
                say(" a = 2(s - ut)/t^2")
                say("   = 2(" + p(s) + " - " + p(u) + "*" + p(t) + ")/" + p(t) + "^2")
                return [2 * (s - u * t) / (t * t)]
            if X == "t":
                say(" " + fmt(s) + " = " + p(u) + "t + 0.5*" + p(a) + "t^2")
                return quad(0.5 * a, u, -s, "t")
        if miss == "u":  # s = vt - 1/2at^2
            if X == "s":
                say(" s = " + p(v) + "*" + p(t) + " - 0.5*" + p(a) + "*" + p(t) + "^2")
                return [v * t - 0.5 * a * t * t]
            if X == "v":
                say(" v = (s + 1/2 at^2)/t")
                say("   = (" + p(s) + " + 0.5*" + p(a) + "*" + p(t) + "^2)/" + p(t))
                return [(s + 0.5 * a * t * t) / t]
            if X == "a":
                say(" a = 2(vt - s)/t^2")
                say("   = 2(" + p(v) + "*" + p(t) + " - " + p(s) + ")/" + p(t) + "^2")
                return [2 * (v * t - s) / (t * t)]
            if X == "t":
                say(" " + fmt(s) + " = " + p(v) + "t - 0.5*" + p(a) + "t^2")
                return quad(0.5 * a, -v, s, "t")
        if miss == "t":  # v^2 = u^2 + 2as
            if X == "v":
                w = u * u + 2 * a * s
                say(" v^2 = " + p(u) + "^2 + 2*" + p(a) + "*" + p(s))
                say("     = " + fmt(w))
                if w < -1e-12:
                    say(" v^2 < 0: impossible - this s is never reached")
                    return []
                r = sqrt(max(w, 0))
                say(" v = +/-sqrt(" + fmt(w) + ") = +/-" + fmt(r))
                return [r, -r] if r > 0 else [0.0]
            if X == "u":
                w = v * v - 2 * a * s
                say(" u^2 = v^2 - 2as")
                say("     = " + p(v) + "^2 - 2*" + p(a) + "*" + p(s))
                say("     = " + fmt(w))
                if w < -1e-12:
                    say(" u^2 < 0: impossible")
                    return []
                r = sqrt(max(w, 0))
                say(" u = +/-sqrt(" + fmt(w) + ") = +/-" + fmt(r))
                return [r, -r] if r > 0 else [0.0]
            if X == "a":
                say(" a = (v^2 - u^2)/2s")
                say("   = (" + p(v) + "^2 - " + p(u) + "^2)/(2*" + p(s) + ")")
                return [(v * v - u * u) / (2 * s)]
            if X == "s":
                say(" s = (v^2 - u^2)/2a")
                say("   = (" + p(v) + "^2 - " + p(u) + "^2)/(2*" + p(a) + ")")
                return [(v * v - u * u) / (2 * a)]
    except ZeroDivisionError:
        say(" Division by zero - this")
        say(" equation can't give " + X)
        say(" with these values.")
        return []
    return []


def resid(d):
    s, u, v, a, t = d["s"], d["u"], d["v"], d["a"], d["t"]
    sc = 1 + abs(s) + abs(u) + abs(v) + abs(a) + abs(t)
    r = [v - (u + a * t),
         s - (u + v) * t / 2,
         s - (u * t + 0.5 * a * t * t),
         s - (v * t - 0.5 * a * t * t),
         (v * v - (u * u + 2 * a * s)) / sc]
    m = 0
    for x in r:
        if abs(x) > m:
            m = abs(x)
    return m / sc


def suvat():
    echo("SUVAT (constant a)")
    echo("+ = your chosen way")
    echo("EXE alone = unknown")
    echo("(-g can be typed)")
    k = {}
    for c in NAMES:
        x = num(c + " (" + UNIT[c] + ") = ", True)
        if x is not None:
            k[c] = x
    if len(k) < 3:
        echo("Need at least 3 values.")
        return
    unk = [c for c in NAMES if c not in k]
    say("Known: " + ", ".join([c + "=" + fmt(k[c]) for c in NAMES if c in k]))
    if not unk:
        say("Nothing to find.")
        e = resid(k)
        say("Check: values " + ("agree." if e < 1e-6 else "DON'T agree!"))
        show()
        return
    sols = []
    if len(unk) == 1:
        X = unk[0]
        if X == "t":
            order = ["s", "a"]
        elif X in ("u", "v"):
            order = ["s", "a", "v" if X == "u" else "u"]
        else:
            order = ["t", "s", "a", "u", "v"]
        cs = []
        for m in order:
            if m != X:
                cs = solve_eq(m, X, k)
                if cs:
                    break
        for c in cs:
            if X == "t" and c < -1e-9:
                say("Reject t=" + fmt(c) + " (t<0)")
                continue
            d = dict(k)
            d[X] = c
            sols.append(d)
        if sols and resid(sols[0]) > 1e-6:
            say("Warning: your 4 values don't all agree - check the question data.")
    else:
        X, Y = unk[0], unk[1]
        cx = solve_eq(Y, X, k)
        say("")
        cy = solve_eq(X, Y, k)
        for name, lst in ((X, cx), (Y, cy)):
            if name == "t":
                for c in lst:
                    if c < -1e-9:
                        say("Reject t=" + fmt(c) + " (t<0)")
        pairs = []
        for x in cx:
            for y in cy:
                if (X == "t" and x < -1e-9) or (Y == "t" and y < -1e-9):
                    continue
                d = dict(k)
                d[X] = x
                d[Y] = y
                pairs.append(d)
        if len(pairs) > 1:
            say("")
            say("Match the answers up - check each in v = u + at:")
        for d in pairs:
            ok = resid(d) < 1e-6
            if len(pairs) > 1:
                say(" " + X + "=" + fmt(d[X]) + ", " + Y + "=" + fmt(d[Y]) + ":")
                say("  u+at = " + fmt(d["u"] + d["a"] * d["t"]) +
                    (" = v  OK" if ok else " != v  reject"))
            if ok:
                sols.append(d)
    if not sols:
        say("No valid solution found.")
        show()
        return
    say("")
    i = 1
    for d in sols:
        if len(sols) > 1:
            say("Solution " + str(i) + ":")
        for c in unk:
            say(" " + c + " = " + sig(d[c]) + " " + UNIT[c] + " (3sf)")
        i += 1
    if len(sols) == 2 and "t" in unk:
        say("Two times: the object passes this point twice")
        say("(e.g. on the way up and back down).")
    show()


# ---------------- projectiles ----------------

def projectile():
    echo("PROJECTILE (up = +)")
    U = num("Launch speed U (m/s) = ")
    th = num("Angle above horiz (deg)\n(negative = below) = ")
    h = num("Launch height above\nlanding level (m) [0] = ", True)
    if h is None:
        h = 0.0
    from math import sin, cos
    r = radians(th)
    ux = U * cos(r)
    uy = U * sin(r)
    say("Resolve the launch velocity:")
    say(" ux = Ucos(th) = " + fmt(U) + "cos" + fmt(th))
    say("    = " + fmt(ux) + " m/s")
    say(" uy = Usin(th) = " + fmt(U) + "sin" + fmt(th))
    say("    = " + fmt(uy) + " m/s")
    say("Horizontal: a=0, x = ux t")
    say("Vertical: a = -g = -" + fmt(G[0]))
    say("")
    if uy > 0:
        tu = uy / G[0]
        H = uy * uy / (2 * G[0])
        say("Max height: at top vy=0")
        say(" v^2=u^2+2as: 0=uy^2-2gH")
        say(" H = uy^2/2g = " + p(uy) + "^2/(2*" + fmt(G[0]) + ")")
        say("   = " + fmt(H) + " m above launch")
        if h != 0:
            say("   = " + fmt(H + h) + " m above landing")
        say(" t to top = uy/g = " + fmt(tu) + " s")
    else:
        say("uy <= 0: it never rises, max height = launch point.")
    say("")
    say("Time of flight: lands at")
    say(" vertical s = " + p(-h) + " m")
    say(" s = uy t - 1/2 g t^2")
    say(" " + fmt(-h) + " = " + p(uy) + "t - " + fmt(G[0] / 2) + "t^2")
    roots = quad(G[0] / 2, -uy, -h, "t")
    pos = [x for x in roots if x > 1e-9]
    if not pos:
        say("No landing time found.")
        show()
        return
    T = max(pos)
    for x in roots:
        if x <= 1e-9 and abs(x) > 1e-9:
            say(" Reject t=" + fmt(x) + " (t<0)")
    say(" Time of flight T = " + fmt(T) + " s")
    R = ux * T
    say("")
    say("Range = ux T = " + p(ux) + "*" + p(T))
    say("      = " + fmt(R) + " m")
    vy = uy - G[0] * T
    say("")
    say("Impact velocity:")
    say(" vx = ux = " + fmt(ux))
    say(" vy = uy - gT = " + p(uy) + " - " + fmt(G[0]) + "*" + p(T))
    say("    = " + fmt(vy))
    sp = sqrt(ux * ux + vy * vy)
    say(" speed = sqrt(vx^2+vy^2) = " + fmt(sp))
    if abs(ux) > 1e-12:
        ang = degrees(atan(abs(vy) / abs(ux)))
        say(" angle = atan(|vy|/vx)")
        say("   = " + fmt(ang) + " deg " + ("below" if vy < 0 else "above") + " horiz")
    say("")
    say("ANSWERS (3sf):")
    if uy > 0:
        say(" max height " + sig(H + h) + " m (ground)")
    say(" flight time " + sig(T) + " s")
    say(" range " + sig(R) + " m")
    say(" impact speed " + sig(sp) + " m/s")
    show()
    # optional extras
    while True:
        k = choose("Extra?", ["Position at time t", "Time/height at x",
                              "Done"])
        if k == 3:
            return
        if k == 1:
            t = num("t (s) = ")
            x = ux * t
            y = uy * t - 0.5 * G[0] * t * t
            vyt = uy - G[0] * t
            say("At t = " + fmt(t) + " s:")
            say(" x = ux t = " + fmt(x) + " m")
            say(" y = uy t - 1/2gt^2")
            say("   = " + p(uy) + "*" + p(t) + " - " + fmt(G[0] / 2) + "*" + p(t) + "^2")
            say("   = " + fmt(y) + " m (from launch)")
            say(" vy = uy - gt = " + fmt(vyt))
            say(" speed = " + fmt(sqrt(ux * ux + vyt * vyt)) + " m/s")
            if abs(ux) > 1e-12:
                say(" direction " + fmt(degrees(atan(abs(vyt) / abs(ux)))) + " deg " + ("below" if vyt < 0 else "above"))
            show()
        if k == 2:
            x = num("horizontal x (m) = ")
            if abs(ux) < 1e-12:
                echo("ux = 0, never moves sideways")
                continue
            t = x / ux
            y = uy * t - 0.5 * G[0] * t * t
            say("t = x/ux = " + fmt(x) + "/" + p(ux) + " = " + fmt(t) + " s")
            say("y = uy t - 1/2 g t^2")
            say("  = " + fmt(y) + " m (from launch)")
            show()


def proj_reverse():
    echo("PROJECTILE - level ground")
    echo("R = U^2 sin(2th)/g")
    k = choose("Find:", ["U from R and angle", "Angle from R and U"])
    if k == 1:
        R = num("Range R (m) = ")
        th = num("Angle (deg) = ")
        s2 = dsin(2 * th)
        say("R = U^2 sin(2th)/g")
        say("U^2 = Rg/sin(2th)")
        say("    = " + fmt(R) + "*" + fmt(G[0]) + "/sin(" + fmt(2 * th) + ")")
        if s2 <= 0:
            say("sin(2th) <= 0: impossible")
            show()
            return
        U2 = R * G[0] / s2
        say("    = " + fmt(U2))
        say("U = " + fmt(sqrt(U2)) + " m/s")
        say("ANSWER U = " + sig(sqrt(U2)) + " m/s (3sf)")
    else:
        R = num("Range R (m) = ")
        U = num("Speed U (m/s) = ")
        say("sin(2th) = Rg/U^2")
        q = R * G[0] / (U * U)
        say("  = " + fmt(R) + "*" + fmt(G[0]) + "/" + fmt(U) + "^2 = " + fmt(q))
        if q > 1:
            say(">1: range too far for this speed. Max range")
            say("= U^2/g = " + fmt(U * U / G[0]) + " m (45 deg)")
            show()
            return
        a2 = degrees(asin(q))
        say("2th = " + fmt(a2) + " or 180-" + fmt(a2))
        say("th = " + fmt(a2 / 2) + " or " + fmt(90 - a2 / 2) + " deg")
        say("(two angles give the same range: they add to 90)")
    show()


# ---------------- vector SUVAT (Maths Y2) ----------------

def vec():
    echo("VECTOR SUVAT (i, j)")
    echo("v = u + at")
    echo("r = r0 + ut + 1/2 a t^2")
    ux = num("u  i = ")
    uy = num("u  j = ")
    ax = num("a  i = ")
    ay = num("a  j = ")
    x0 = num("r0 i [0] = ", True) or 0.0
    y0 = num("r0 j [0] = ", True) or 0.0
    t = num("t = ")
    vx = ux + ax * t
    vy = uy + ay * t
    say("v = u + at")
    say(" = (" + fmt(ux) + "i + " + p(uy) + "j)")
    say("  + " + p(t) + "(" + fmt(ax) + "i + " + p(ay) + "j)")
    say(" = " + fmt(vx) + "i + " + p(vy) + "j")
    rx = x0 + ux * t + 0.5 * ax * t * t
    ry = y0 + uy * t + 0.5 * ay * t * t
    say("r = r0 + ut + 1/2 at^2")
    say(" i: " + p(x0) + " + " + p(ux) + "*" + p(t) + " + 0.5*" + p(ax) + "*" + p(t) + "^2")
    say("    = " + fmt(rx))
    say(" j: " + p(y0) + " + " + p(uy) + "*" + p(t) + " + 0.5*" + p(ay) + "*" + p(t) + "^2")
    say("    = " + fmt(ry))
    say("r = " + fmt(rx) + "i + " + p(ry) + "j")
    sp = sqrt(vx * vx + vy * vy)
    say("speed = |v| = sqrt(" + p(vx) + "^2+" + p(vy) + "^2)")
    say("      = " + fmt(sp))
    if sp > 0:
        ang = degrees(atan2(vy, vx))
        say("direction = " + fmt(ang) + " deg")
        say(" from +i (anticlockwise)")
        b = (90 - ang) % 360
        say("bearing (j=north) = " + fmt(b))
    say("dist from r0 = " + fmt(sqrt((rx - x0) ** 2 + (ry - y0) ** 2)))
    show()


def hlaunch():
    echo("HORIZONTAL LAUNCH (off a table,")
    echo("cliff...): starts with uy = 0")
    h = num("height it falls h (m) = ")
    x = num("horizontal distance (m)\n[blank if speed known] = ", True)
    U = None
    if x is None:
        U = num("launch speed (m/s) = ")
    g = G[0]
    say("VERTICAL (down +): u = 0, s = " + fmt(h) + ",")
    say(" a = " + fmt(g) + ", find t")
    say(" s = ut + 1/2 at^2 -> " + fmt(h) + " = 1/2 * " + fmt(g) + " t^2")
    t = sqrt(2 * h / g)
    say(" t = sqrt(2h/g) = sqrt(2*" + fmt(h) + "/" + fmt(g) + ")")
    say("   = " + fmt(t) + " s")
    say("HORIZONTAL: a = 0, constant speed")
    if U is None:
        U = x / t
        say(" u = x/t = " + fmt(x) + "/" + fmt(t) + " = " + fmt(U) + " m/s")
    else:
        x = U * t
        say(" x = ut = " + fmt(U) + " * " + fmt(t) + " = " + fmt(x) + " m")
    vy = g * t
    say("Vertical speed at landing:")
    say(" v = u + at = 0 + " + fmt(g) + " * " + fmt(t))
    say("   = " + fmt(vy) + " m/s")
    say(" (or v^2 = 2gh = " + fmt(2 * g * h) + ")")
    v = sqrt(U * U + vy * vy)
    say("Final speed (Pythagoras):")
    say(" v = sqrt(" + fmt(U) + "^2 + " + fmt(vy) + "^2)")
    say("FINAL SPEED = " + sig(v) + " m/s")
    say("Angle below horizontal:")
    say(" tan^-1(" + fmt(vy) + "/" + fmt(U) + ") = " + sig(degrees(atan2(vy, U))) + " deg")
    say("Launch speed = " + sig(U) + " m/s, time = " + sig(t) + " s")
    say("Check (energy): v^2 = u^2 + 2gh")
    show()


def set_g():
    k = choose("g:", ["9.81 (physics)", "9.8 (maths)", "Custom"])
    G[0] = 9.81 if k == 1 else (9.8 if k == 2 else num("g = "))


def main():
    kit.ANG = "deg"
    kit.menu(lambda: "== SUVAT ==  g=" + fmt(G[0]),
             [("s u v a t (1D)", suvat), ("Projectile", projectile),
              ("Find U or angle", proj_reverse),
              ("Vector SUVAT (i,j)", vec),
              ("Horizontal launch", hlaunch)],
             lambda: [("Gravity g = " + fmt(G[0]), set_g)])


kit.start(main)   # menu.py and test.py start tools themselves
