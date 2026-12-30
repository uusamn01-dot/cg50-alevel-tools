# cap.py - capacitors and exponential decay (OCR B)
try:
    from ALEVEL import kit
except ImportError:
    import kit
import math
try:
    from ALEVEL import form
    from ALEVEL.kit import num
    from ALEVEL.kit import echo, readln
except ImportError:
    import form
    from kit import num
    from kit import echo, readln

VARS = {
    "Q": ("charge", "C"), "C": ("capacitance", "F"), "V": ("p.d.", "V"),
    "W": ("energy stored", "J"), "Q0": ("initial charge", "C"),
    "V0": ("initial/supply p.d.", "V"), "I": ("current", "A"),
    "I0": ("initial current", "A"), "R": ("resistance", "ohm"),
    "t": ("time", "s"), "tau": ("time constant", "s"),
    "T12": ("half-time", "s"), "Ct": ("total capacitance", "F"),
    "C1": ("capacitor 1", "F"), "C2": ("capacitor 2", "F"),
    "C3": ("capacitor 3 (0 if none)", "F"), "epsr": ("relative permittivity", "-"),
    "A": ("plate area", "m^2"), "d": ("plate separation", "m"),
}

SECTIONS = [
    ("Q, V, energy", [
        ("Charge", "Q = C*V"),
        ("Energy (QV)", "W = 1/2*Q*V"),
        ("Energy (CV^2)", "W = 1/2*C*V^2"),
        ("Energy (Q^2/C)", "W = 1/2*Q^2/C"),
        ("Current", "I = Q/t"),
        ("Parallel plates", "C = eps0*epsr*A/d")]),
    ("Discharging", [
        ("Charge", "Q = Q0*e^(-t/(R*C))"),
        ("p.d.", "V = V0*e^(-t/(R*C))"),
        ("Current", "I = I0*e^(-t/(R*C))"),
        ("Initial current", "I0 = V0/R"),
        ("Time constant", "tau = R*C"),
        ("Half-time", "T12 = ln(2)*R*C")]),
    ("Charging", [
        ("Charge", "Q = Q0*(1 - e^(-t/(R*C)))"),
        ("p.d.", "V = V0*(1 - e^(-t/(R*C)))"),
        ("Current", "I = I0*e^(-t/(R*C))")]),
    ("Combinations", [
        ("Parallel", "Ct = C1 + C2 + C3"),
        ("Series (2)", "1/Ct = 1/C1 + 1/C2")]),
]


def model():
    echo("Iterative discharge:")
    echo("dQ = -(Q/RC) dt each step")
    Q0 = num("Q0 (or V0) = ")
    R = num("R (ohm) = ")
    C = num("C (F) = ")
    dt = num("time step dt (s) = ")
    n = kit.whole("number of steps = ", 1, 2000)
    RC = R * C
    form.iterate("capacitor discharge", "Q", "", Q0, dt, n, "-Q/RC",
                 lambda q: -q / RC, lambda t: Q0 * math.exp(-t / RC))


def main():
    form.topic("CAPACITORS", VARS, SECTIONS, [("Iterative model", model)])


kit.start(main)   # menu.py and test.py start tools themselves
