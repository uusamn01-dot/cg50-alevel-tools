# units.py - unit conversions and data-sheet constants
try:
    from ALEVEL import kit
except ImportError:
    import kit
import math
try:
    from ALEVEL.kit import (num, say, show, fmt, choose, settings, CONST)
except ImportError:
    from kit import num, say, show, fmt, choose, settings, CONST

PRE = [("T", 1e12), ("G", 1e9), ("M", 1e6), ("k", 1e3), ("(none)", 1.0),
       ("c", 1e-2), ("m", 1e-3), ("u (micro)", 1e-6), ("n", 1e-9),
       ("p", 1e-12), ("f", 1e-15)]

CONV = [
    ("eV -> J", "eV", "J", 1.60e-19),
    ("MeV -> J", "MeV", "J", 1.60e-13),
    ("u -> kg", "u", "kg", 1.661e-27),
    ("u -> MeV/c^2", "u", "MeV", 931.5),
    ("km/h -> m/s", "km/h", "m/s", 1 / 3.6),
    ("kWh -> J", "kWh", "J", 3.6e6),
    ("year -> s", "yr", "s", 3.16e7),
    ("light year -> m", "ly", "m", 9.46e15),
    ("parsec -> m", "pc", "m", 3.086e16),
    ("AU -> m", "AU", "m", 1.496e11),
    ("deg -> rad", "deg", "rad", math.pi / 180),
    ("atm -> Pa", "atm", "Pa", 1.013e5),
]


def prefixes():
    names = [p[0] for p in PRE]
    a = choose("From prefix:", names)
    x = num("value = ")
    b = choose("To prefix:", names)
    fa = PRE[a - 1][1]
    fb = PRE[b - 1][1]
    say(fmt(x) + " " + PRE[a - 1][0])
    say(" = " + fmt(x) + " * " + fmt(fa) + " (base units)")
    say(" = " + fmt(x * fa))
    say(" / " + fmt(fb) + " = " + fmt(x * fa / fb) + " " + PRE[b - 1][0])
    show()


def convert():
    k = choose("Convert:", [c[0] for c in CONV])
    lab, u1, u2, f = CONV[k - 1]
    d = choose("Direction:", [u1 + " -> " + u2, u2 + " -> " + u1])
    x = num("value = ")
    if d == 1:
        say(fmt(x) + " " + u1 + " * " + fmt(f, 6))
        say(" = " + fmt(x * f, 6) + " " + u2)
    else:
        say(fmt(x) + " " + u2 + " / " + fmt(f, 6))
        say(" = " + fmt(x / f, 6) + " " + u1)
    show()


def temps():
    k = choose("Convert:", ["deg C -> K", "K -> deg C"])
    x = num("value = ")
    if k == 1:
        say(fmt(x) + " + 273 = " + fmt(x + 273) + " K")
    else:
        say(fmt(x) + " - 273 = " + fmt(x - 273) + " deg C")
    show()


def consts():
    for k in CONST:
        v, d, u = CONST[k]
        say(k + ": " + d + " = " + fmt(v) + " " + u)
    show()


def main():
    kit.menu("== UNITS ==", [("SI prefixes", prefixes),
                             ("Unit conversions", convert),
                             ("Temperature", temps), ("Constants list", consts)])


kit.start(main)   # menu.py and test.py start tools themselves
