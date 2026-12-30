# space.py - special relativity, redshift, Hubble's law (OCR B)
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
    "gamma": ("relativistic factor", "-"), "v": ("speed", "m/s"),
    "t": ("time measured (moving clock)", "s"),
    "t0": ("proper time", "s"), "E": ("total energy", "J"),
    "E0": ("rest energy", "J"), "m": ("rest mass", "kg"),
    "z": ("redshift", "-"), "lam": ("observed wavelength", "m"),
    "lam0": ("emitted wavelength", "m"), "H0": ("Hubble constant", "/s"),
    "d": ("distance", "m"), "age": ("age of universe", "s"),
}

SECTIONS = [
    ("Relativity", [
        ("Gamma", "gamma = 1/sqrt(1 - v^2/c^2)"),
        ("Time dilation", "t = gamma*t0"),
        ("Total energy", "E = gamma*m*c^2"),
        ("Rest energy", "E0 = m*c^2")]),
    ("Redshift", [
        ("From wavelengths", "z = (lam - lam0)/lam0"),
        ("From speed", "z = v/c")]),
    ("Hubble", [
        ("Hubble's law", "v = H0*d"),
        ("Age estimate", "age = 1/H0")]),
]

MPC = 3.086e22
YEAR = 3.16e7


def hubble_units():
    echo("H0 in km/s/Mpc -> /s, and age")
    H = num("H0 (km/s/Mpc) [70] = ", True) or 70.0
    say("H0 = " + fmt(H) + " km/s/Mpc")
    say(" km -> m: * 1000")
    say(" Mpc -> m: / 3.086E22")
    Hs = H * 1000 / MPC
    say(" H0 = " + fmt(H) + " * 1000/3.086E22")
    say("    = " + fmt(Hs) + " /s")
    age = 1 / Hs
    say("Age ~ 1/H0 = " + fmt(age) + " s")
    say(" = " + fmt(age) + "/3.16E7 years")
    say(" = " + sig(age / YEAR) + " years")
    show()


def main():
    form.topic("SPACE", VARS, SECTIONS, [("H0 units + age", hubble_units)])


kit.start(main)   # menu.py and test.py start tools themselves
