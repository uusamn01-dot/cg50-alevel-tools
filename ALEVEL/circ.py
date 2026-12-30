# circ.py - circuits (OCR B): formulas, internal resistance,
# potential dividers and a Kirchhoff loop solver
try:
    from ALEVEL import kit
    from ALEVEL import form
    from ALEVEL import lin
    from ALEVEL.kit import (num, say, show, fmt, sig)
    from ALEVEL.kit import echo, readln
except ImportError:
    import kit
    import form
    import lin
    from kit import num, say, show, fmt, sig
    from kit import echo, readln

VARS = {
    "V": ("p.d.", "V"), "I": ("current", "A"), "R": ("resistance", "ohm"),
    "P": ("power", "W"), "Q": ("charge", "C"), "t": ("time", "s"),
    "W": ("energy", "J"), "G": ("conductance", "S"),
    "Rt": ("total resistance", "ohm"), "R1": ("resistor 1", "ohm"),
    "R2": ("resistor 2", "ohm"), "R3": ("resistor 3 (0 if none)", "ohm"),
    "Vin": ("supply p.d.", "V"), "Vout": ("output p.d.", "V"),
    "emf": ("emf", "V"), "r": ("internal resistance", "ohm"),
    "rho": ("resistivity", "ohm m"), "L": ("length", "m"),
    "A": ("cross-section area", "m^2"), "n": ("carrier density", "/m^3"),
    "vd": ("drift speed", "m/s"), "sig": ("conductivity", "S/m"),
}

SECTIONS = [
    ("Basics", [
        ("Ohm's law", "V = I*R"),
        ("Power (IV)", "P = I*V"),
        ("Power (I^2R)", "P = I^2*R"),
        ("Power (V^2/R)", "P = V^2/R"),
        ("Charge", "Q = I*t"),
        ("Energy", "W = V*I*t"),
        ("Conductance", "G = 1/R")]),
    ("Combinations", [
        ("Series", "Rt = R1 + R2 + R3"),
        ("Parallel (2)", "1/Rt = 1/R1 + 1/R2"),
        ("Parallel (3)", "1/Rt = 1/R1 + 1/R2 + 1/R3")]),
    ("Potential divider", [
        ("Output p.d.", "Vout = Vin*R2/(R1 + R2)")]),
    ("emf & internal r", [
        ("emf", "emf = I*(R + r)"),
        ("Terminal p.d.", "V = emf - I*r")]),
    ("Materials", [
        ("Resistivity", "R = rho*L/A"),
        ("Conductivity", "G = sig*A/L"),
        ("Drift speed", "I = n*A*vd*qe")]),
]


def two_readings():
    echo("emf and r from two (V, I)")
    V1 = num("V1 = ")
    I1 = num("I1 = ")
    V2 = num("V2 = ")
    I2 = num("I2 = ")
    say("V = emf - Ir for each reading:")
    say(" " + fmt(V1) + " = emf - " + fmt(I1) + "r  (1)")
    say(" " + fmt(V2) + " = emf - " + fmt(I2) + "r  (2)")
    say("(1) - (2):")
    say(" " + fmt(V1 - V2) + " = " + fmt(I2 - I1) + "r")
    r = (V1 - V2) / (I2 - I1)
    say(" r = " + fmt(r) + " ohm")
    e = V1 + I1 * r
    say("emf = V1 + I1 r = " + fmt(V1) + " + " + fmt(I1) + " * " + fmt(r))
    say("    = " + fmt(e) + " V")
    say("(On a V-I graph: gradient = -r, y-intercept = emf)")
    show()


def divider_r2():
    echo("Divider: find R2 for a Vout")
    Vin = num("Vin = ")
    Vout = num("Vout (across R2) = ")
    R1 = num("R1 = ")
    say("Vout = Vin R2/(R1 + R2)")
    say("Multiply out:")
    say(" Vout(R1 + R2) = Vin R2")
    say(" Vout R1 = R2(Vin - Vout)")
    say(" R2 = Vout R1/(Vin - Vout)")
    say("    = " + fmt(Vout) + " * " + fmt(R1) + "/(" + fmt(Vin) + " - " + fmt(Vout) + ")")
    R2 = Vout * R1 / (Vin - Vout)
    say("    = " + fmt(R2) + " ohm = " + sig(R2) + " ohm")
    show()


def kirchhoff():
    echo("KIRCHHOFF: give each loop a clockwise current. emf that pushes clockwise = +")
    n = kit.whole("loops (2-3) = ", 2, 3)
    names = ["I1", "I2", "I3"][:n]
    E = []
    Rs = []
    for i in range(n):
        E.append(num("loop " + str(i + 1) + " emf total = "))
        Rs.append(num("loop " + str(i + 1) + " total R = "))
    sh = {}
    for i in range(n):
        for j in range(i + 1, n):
            sh[(i, j)] = num("R shared by loops " + str(i + 1) + "&" + str(j + 1) + " = ")
    say("Kirchhoff's 2nd law per loop:")
    say(" sum of emf = sum of IR")
    say(" (shared R carries I_i - I_j)")
    A = []
    for i in range(n):
        row = []
        for j in range(n):
            if i == j:
                row.append(Rs[i])
            else:
                row.append(-sh[(min(i, j), max(i, j))])
        A.append(row)
    x = lin.solve(A, E, names)
    if x is None:
        show()
        return
    say("Loop currents:")
    for i in range(n):
        xi = x[i] if isinstance(x[i], float) else x[i].f()
        say(" " + names[i] + " = " + sig(xi) + " A")
    for (i, j) in sh:
        if sh[(i, j)]:
            a = x[i] if isinstance(x[i], float) else x[i].f()
            b = x[j] if isinstance(x[j], float) else x[j].f()
            say("Shared R(" + str(i + 1) + str(j + 1) + "): I = " + names[i] + " - " + names[j] + " = " + sig(a - b) + " A")
            say(" p.d. = IR = " + sig((a - b) * sh[(i, j)]) + " V")
    say("(negative = flows the other way)")
    show()


def main():
    form.topic("CIRCUITS", VARS, SECTIONS, [("emf,r: 2 readings", two_readings),
                                            ("Divider: find R2", divider_r2),
                                            ("Kirchhoff solver", kirchhoff)])


kit.start(main)   # menu.py and test.py start tools themselves
