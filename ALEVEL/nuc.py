# nuc.py - radioactivity and binding energy (OCR B)
try:
    from ALEVEL import kit
except ImportError:
    import kit
import math
try:
    from ALEVEL import form
    from ALEVEL.kit import (num, nums, say, show, fmt, choose)
    from ALEVEL.kit import echo, readln
except ImportError:
    import form
    from kit import num, nums, say, show, fmt, choose
    from kit import echo, readln

VARS = {
    "N": ("nuclei left", "-"), "N0": ("nuclei at start", "-"),
    "lam": ("decay constant", "/s"), "t": ("time", "s"),
    "T12": ("half-life", "s"), "A": ("activity", "Bq"),
    "A0": ("starting activity", "Bq"), "E": ("energy", "J"),
    "m": ("mass", "kg"), "dm": ("mass defect", "kg"),
}

SECTIONS = [
    ("Decay", [
        ("Activity", "A = lam*N"),
        ("Nuclei left", "N = N0*e^(-lam*t)"),
        ("Activity left", "A = A0*e^(-lam*t)"),
        ("Half-life", "T12 = ln(2)/lam"),
        ("Half-lives form", "N = N0*(1/2)^(t/T12)")]),
    ("Mass-energy", [
        ("E = mc^2", "E = m*c^2"),
        ("From mass defect", "E = dm*c^2")]),
]

MP = 1.007276   # proton mass (u)
MN = 1.008665   # neutron mass (u)
MH = 1.007825   # hydrogen atom mass (u)
UMEV = 931.5    # 1 u in MeV


def binding():
    echo("Binding energy of a nucleus")
    Z = kit.whole("protons Z = ", 1, 120)
    A = kit.whole("nucleon number A = ", 1, 300)
    kind = choose("Mass given is:", ["Nucleus mass (u)", "Atom mass (u)"])
    M = num("mass (u) = ")
    Nn = A - Z
    say("Z = " + str(Z) + ", N = A - Z = " + str(Nn))
    pm = MP if kind == 1 else MH
    lab = "proton" if kind == 1 else "H atom"
    say("Mass of separate parts:")
    say(" " + str(Z) + " * " + fmt(pm, 7) + " (" + lab + ")")
    say(" + " + str(Nn) + " * " + fmt(MN, 7) + " (neutron)")
    parts = Z * pm + Nn * MN
    say(" = " + fmt(parts, 8) + " u")
    dm = parts - M
    say("Mass defect = " + fmt(parts, 8) + " - " + fmt(M, 8))
    say(" = " + fmt(dm, 6) + " u")
    BE = dm * UMEV
    say("Binding energy = dm * 931.5")
    say(" = " + fmt(dm, 6) + " * 931.5 = " + fmt(BE, 5) + " MeV")
    say(" = " + fmt(BE * 1.6e-13) + " J")
    if A:
        say("Per nucleon = " + fmt(BE, 5) + "/" + str(A))
        say(" = " + fmt(BE / A, 4) + " MeV per nucleon")
    show()


def reaction():
    echo("Energy released in a reaction")
    echo("(masses in u, commas)")
    b = nums("masses BEFORE: ")
    a = nums("masses AFTER: ")
    mb = sum(b)
    ma = sum(a)
    say("Total before = " + " + ".join([fmt(x, 8) for x in b]))
    say(" = " + fmt(mb, 8) + " u")
    say("Total after = " + " + ".join([fmt(x, 8) for x in a]))
    say(" = " + fmt(ma, 8) + " u")
    dm = mb - ma
    say("Mass lost = " + fmt(dm, 6) + " u")
    say("Energy = " + fmt(dm, 6) + " * 931.5 MeV")
    say(" = " + fmt(dm * UMEV, 5) + " MeV")
    say(" = " + fmt(dm * 1.661e-27 * 9e16) + " J")
    if dm < 0:
        say("Negative: energy must be")
        say("SUPPLIED, not released.")
    show()


def model():
    echo("Iterative decay: dN = -lam N dt")
    N0 = num("N0 = ")
    lam = num("decay constant lam (/s) = ")
    dt = num("time step dt (s) = ")
    n = kit.whole("number of steps = ", 1, 2000)
    form.iterate("radioactive decay", "N", "", N0, dt, n, "-lam N",
                 lambda N: -lam * N, lambda t: N0 * math.exp(-lam * t))


def main():
    form.topic("NUCLEAR", VARS, SECTIONS, [("Binding energy", binding),
                                           ("Reaction energy", reaction),
                                           ("Iterative model", model)])


kit.start(main)   # menu.py and test.py start tools themselves
