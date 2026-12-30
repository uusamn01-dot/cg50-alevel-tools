# grav.py - circular motion, gravitational fields and orbits (OCR B)
try:
    from ALEVEL import kit
except ImportError:
    import kit
import math
try:
    from ALEVEL import form
    from ALEVEL.kit import (num, say, show, fmt, sig)
    from ALEVEL.kit import echo, readln
except ImportError:
    import form
    from kit import num, say, show, fmt, sig
    from kit import echo, readln

VARS = {
    "v": ("speed", "m/s"), "r": ("radius/distance", "m"),
    "w": ("angular speed", "rad/s"), "T": ("period", "s"),
    "a": ("centripetal accel", "m/s^2"), "F": ("force", "N"),
    "m": ("mass", "kg"), "M": ("central mass", "kg"),
    "g": ("field strength", "N/kg"), "Vg": ("grav potential", "J/kg"),
    "Ep": ("grav potential energy", "J"), "ve": ("escape speed", "m/s"),
}

SECTIONS = [
    ("Circular motion", [
        ("Speed (w)", "v = w*r"),
        ("Speed (T)", "v = 2*pi*r/T"),
        ("Angular speed", "w = 2*pi/T"),
        ("Accel (v)", "a = v^2/r"),
        ("Accel (w)", "a = w^2*r"),
        ("Force (v)", "F = m*v^2/r"),
        ("Force (w)", "F = m*w^2*r")]),
    ("Gravity", [
        ("Newton's law", "F = G*M*m/r^2"),
        ("Field strength", "g = G*M/r^2"),
        ("Potential", "Vg = -G*M/r"),
        ("Potential energy", "Ep = -G*M*m/r"),
        ("Escape speed", "ve = sqrt(2*G*M/r)")]),
    ("Orbits", [
        ("Orbital speed", "v = sqrt(G*M/r)"),
        ("Kepler's 3rd law", "T^2 = 4*pi^2*r^3/(G*M)"),
        ("Period from speed", "T = 2*pi*r/v")]),
]


def geo():
    echo("Geostationary")
    M = num("Planet mass M [5.97e24] = ", True) or 5.97e24
    R = num("Planet radius [6.37e6] = ", True) or 6.37e6
    T = num("Period T (s) [86400] = ", True) or 86400.0
    G = form.CONST["G"][0]
    say("Gravity provides the centripetal force:")
    say(" GMm/r^2 = m w^2 r, w = 2pi/T")
    say(" so r^3 = GMT^2/(4pi^2)")
    r3 = G * M * T * T / (4 * math.pi ** 2)
    say(" r^3 = " + fmt(G) + " * " + fmt(M) + " * " + kit.p(T) + "^2/(4pi^2)")
    say("     = " + fmt(r3))
    r = r3 ** (1.0 / 3)
    say(" r = cube root = " + fmt(r) + " m")
    say("Height above surface:")
    say(" h = r - R = " + fmt(r) + " - " + fmt(R))
    say("   = " + fmt(r - R) + " m = " + sig((r - R) / 1000) + " km")
    v = 2 * math.pi * r / T
    say("Orbital speed v = 2pi r/T = " + sig(v) + " m/s")
    show()


def move():
    echo("Energy to move mass m from radius r1 to r2 (or launch)")
    M = num("M (kg) = ")
    m = num("m (kg) = ")
    r1 = num("r1 (m) = ")
    r2 = num("r2 (m) = ")
    G = form.CONST["G"][0]
    say("dEp = GMm(1/r1 - 1/r2)")
    say(" = " + fmt(G) + " * " + fmt(M) + " * " + fmt(m))
    say("   x (1/" + fmt(r1) + " - 1/" + fmt(r2) + ")")
    d = G * M * m * (1 / r1 - 1 / r2)
    say(" = " + fmt(d) + " J")
    say("ANSWER " + sig(d) + " J " + ("needed" if d > 0 else "released"))
    show()


def height():
    echo("Field at height h above surface")
    M = num("M (kg) = ")
    R = num("planet radius R (m) = ")
    h = num("height h (m) = ")
    G = form.CONST["G"][0]
    r = R + h
    say("r = R + h = " + fmt(R) + " + " + fmt(h) + " = " + fmt(r))
    g = G * M / r ** 2
    say("g = GM/r^2 = " + fmt(G) + " * " + fmt(M) + "/" + kit.p(r) + "^2")
    say("  = " + fmt(g) + " N/kg = " + sig(g) + " N/kg")
    g0 = G * M / R ** 2
    say("(surface g = " + fmt(g0) + ", ratio " + fmt(g / g0) + ")")
    show()


def angular():
    k = kit.choose("Omega (w) from:", ["rev per minute", "rev per second (f)",
                                           "period T", "angle in a time", "v and r"])
    if k == 1:
        n = num("rev per minute = ")
        f = n / 60
        say("f = rpm/60 = " + fmt(n) + "/60 = " + fmt(f) + " Hz")
        w = 2 * math.pi * f
        say("w = 2 pi f = " + sig(w) + " rad/s")
    elif k == 2:
        f = num("f (rev/s, Hz) = ")
        w = 2 * math.pi * f
        say("w = 2 pi f = 2pi * " + fmt(f) + " = " + sig(w) + " rad/s")
    elif k == 3:
        T = num("period T (s) = ")
        w = 2 * math.pi / T
        say("w = 2 pi/T = 2pi/" + fmt(T) + " = " + sig(w) + " rad/s")
    elif k == 4:
        a = num("angle (deg) = ")
        t = num("time (s) = ")
        r = kit.rad(a)
        say("angle in rad = deg * pi/180 = " + fmt(r))
        w = r / t
        say("w = angle/time = " + fmt(r) + "/" + fmt(t) + " = " + sig(w) + " rad/s")
    else:
        v = num("speed v (m/s) = ")
        rr = num("radius r (m) = ")
        w = v / rr
        say("w = v/r = " + fmt(v) + "/" + fmt(rr) + " = " + sig(w) + " rad/s")
    T = 2 * math.pi / w
    say("T = 2 pi/w = " + sig(T) + " s, f = " + sig(1 / T) + " Hz")
    if k != 5:
        show()
    r = num("radius r (m) [skip] = ", True) if k != 5 else rr
    if r:
        v = w * r
        a = w * w * r
        say("v = w r = " + fmt(w) + " * " + fmt(r) + " = " + sig(v) + " m/s")
        say("a = w^2 r = " + sig(a) + " m/s^2 (to centre)")
        show()
        m = num("mass m (kg) [skip] = ", True)
        if m:
            say("F = m w^2 r = " + fmt(m) + " * " + fmt(a) + " = " + sig(m * a) + " N")
    show()


def main():
    form.topic("GRAVITY", VARS, SECTIONS, [("Geostationary", geo),
                                           ("Orbit energy", move),
                                           ("g at a height", height),
                                           ("Angular velocity", angular)])


kit.start(main)   # menu.py and test.py start tools themselves
