# elec.py - electric fields, magnetic forces, induction (OCR B)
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
    "F": ("force", "N"), "Q": ("charge 1", "C"), "q": ("charge (particle)", "C"),
    "r": ("distance / radius", "m"), "E": ("field strength", "V/m"),
    "V": ("potential / p.d.", "V"), "d": ("plate separation", "m"),
    "W": ("work / energy", "J"), "m": ("mass", "kg"), "v": ("speed", "m/s"),
    "B": ("flux density", "T"), "I": ("current", "A"), "L": ("length", "m"),
    "theta": ("angle", "deg"), "f": ("frequency", "Hz"),
    "phi": ("flux", "Wb"), "A": ("area", "m^2"), "N": ("turns", "-"),
    "link": ("flux linkage", "Wb turns"), "emf": ("induced emf", "V"),
    "dphi": ("change in flux", "Wb"), "dt": ("time taken", "s"),
    "w": ("angular speed", "rad/s"), "emf0": ("peak emf", "V"),
    "VP": ("primary V", "V"), "VS": ("secondary V", "V"),
    "NP": ("primary turns", "-"), "NS": ("secondary turns", "-"),
    "IP": ("primary I", "A"), "IS": ("secondary I", "A"),
    "eff": ("efficiency", "%"),
}

SECTIONS = [
    ("Electric fields", [
        ("Coulomb's law", "F = kC*Q*q/r^2"),
        ("Radial field", "E = kC*Q/r^2"),
        ("Radial potential", "V = kC*Q/r"),
        ("Uniform field", "E = V/d"),
        ("Force on charge", "F = E*q"),
        ("Energy gained", "W = q*V"),
        ("Accelerated by V", "1/2*m*v^2 = q*V")]),
    ("Magnetic forces", [
        ("Force on charge", "F = B*q*v"),
        ("Force on wire", "F = B*I*L*sind(theta)"),
        ("Circle radius", "r = m*v/(B*q)"),
        ("Cyclotron freq", "f = B*q/(2*pi*m)"),
        ("Velocity selector", "E = B*v")]),
    ("Induction", [
        ("Flux", "phi = B*A*cosd(theta)"),
        ("Flux linkage", "link = N*phi"),
        ("Faraday's law", "emf = N*dphi/dt"),
        ("Moving rod", "emf = B*L*v"),
        ("Generator peak", "emf0 = N*B*A*w")]),
    ("Transformers", [
        ("Turns ratio", "VS/VP = NS/NP"),
        ("Ideal power", "VP*IP = VS*IS"),
        ("Efficiency", "eff = VS*IS/(VP*IP)*100")]),
]


def chain():
    echo("Particle accelerated through V then enters a B field")
    q = num("charge q (C) [1.6e-19] = ", True) or 1.60e-19
    m = num("mass m (kg) [9.11e-31] = ", True) or 9.11e-31
    V = num("accelerating p.d. V = ")
    B = num("flux density B (T) = ")
    say("1) Energy gained: qV = 1/2 m v^2")
    Ek = q * V
    say(" qV = " + fmt(q) + " * " + fmt(V) + " = " + fmt(Ek) + " J")
    v = math.sqrt(2 * Ek / m)
    say(" v = sqrt(2qV/m) = sqrt(2 * " + fmt(Ek) + "/" + fmt(m) + ")")
    say("   = " + fmt(v) + " m/s")
    if v > 0.1 * 3e8:
        say(" (v > 0.1c: relativity matters!)")
    say("2) Bqv = mv^2/r so r = mv/(Bq)")
    r = m * v / (B * q)
    say(" r = " + fmt(m) + " * " + fmt(v) + "/(" + fmt(B) + " * " + fmt(q) + ")")
    say("   = " + fmt(r) + " m = " + sig(r) + " m")
    T = 2 * math.pi * m / (B * q)
    say("3) Period T = 2pi m/(Bq) = " + sig(T) + " s")
    show()


def main():
    form.topic("FIELDS", VARS, SECTIONS, [("Accelerate + B", chain)])


kit.start(main)   # menu.py and test.py start tools themselves
