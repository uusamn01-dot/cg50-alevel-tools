# waves.py - waves, superposition, refraction, lenses, quantum (OCR B)
try:
    from ALEVEL import kit
    from ALEVEL import form
except ImportError:
    import kit
    import form
import math
say = form.say
show = form.show
num = kit.num
fmt = kit.fmt
sig = kit.sig

VARS = {
    "I": ("intensity out", "W/m^2"), "I0": ("intensity in", "W/m^2"),
    "v": ("wave speed", "m/s"), "f": ("frequency", "Hz"),
    "lam": ("wavelength", "m"), "T": ("period", "s"),
    "dphi": ("phase difference", "rad"), "pd": ("path difference", "m"),
    "n": ("order / harmonic", "-"), "d": ("slit/line spacing", "m"),
    "theta": ("angle", "deg"), "x": ("fringe spacing", "m"),
    "L": ("distance / length", "m"), "n1": ("refractive index 1", "-"),
    "n2": ("refractive index 2", "-"), "i": ("angle of incidence", "deg"),
    "r": ("angle of refraction", "deg"), "ri": ("refractive index", "-"),
    "C": ("critical angle", "deg"), "uo": ("object distance", "m"),
    "vi": ("image distance", "m"), "fl": ("focal length", "m"),
    "P": ("lens power", "D"), "M": ("magnification", "-"),
    "E": ("photon energy", "J"), "phi": ("work function", "J"),
    "Ek": ("max kinetic energy", "J"), "Vs": ("stopping p.d.", "V"),
    "p": ("momentum", "kg m/s"), "m": ("mass", "kg"),
}

SECTIONS = [
    ("Waves", [
        ("Wave equation", "v = f*lam"),
        ("Period", "T = 1/f"),
        ("Phase difference", "dphi = 2*pi*pd/lam"),
        ("Constructive", "pd = n*lam")]),
    ("Superposition", [
        ("Diffraction grating", "n*lam = d*sind(theta)"),
        ("Double slit", "lam = x*d/L"),
        ("Standing wave", "lam = 2*L/n")]),
    ("Refraction", [
        ("Snell's law", "n1*sind(i) = n2*sind(r)"),
        ("Index from speed", "ri = c/v"),
        ("Critical angle", "sind(C) = 1/ri")]),
    ("Lenses (OCR B)", [
        ("Lens equation", "1/vi = 1/uo + 1/fl"),
        ("Power", "P = 1/fl"),
        ("Magnification", "M = vi/uo")]),
    ("Quantum", [
        ("Photon (f)", "E = h*f"),
        ("Photon (lam)", "E = h*c/lam"),
        ("Photoelectric", "h*f = phi + Ek"),
        ("Stopping p.d.", "Ek = qe*Vs"),
        ("de Broglie (p)", "lam = h/p"),
        ("de Broglie (mv)", "lam = h/(m*v)")]),
    ("Polarisation", [
        ("Malus's law", "I = I0*cosd(theta)^2")]),
]


def notes():
    form.say("OCR B lens sign convention:")
    form.say(" 1/v = 1/u + 1/f")
    form.say(" u is NEGATIVE for a real")
    form.say(" object (left of the lens),")
    form.say(" v positive for a real image.")
    form.say("eV <-> J: x or / 1.60E-19")
    form.show()


def polar():
    kit.echo("ROTATING POLARISER")
    kit.echo("1st filter fixed, 2nd turns")
    k = kit.choose("Light at the start:", ["unpolarised", "already polarised"])
    S = num("intensity at start [1] = ", True) or 1.0
    if k == 1:
        I0 = S / 2
        say("Unpolarised -> 1st filter: half")
        say(" gets through: I0 = " + fmt(S) + "/2 = " + fmt(I0))
    else:
        I0 = S
    say("Malus: I = I0 cos^2(theta), theta =")
    say(" angle between the filter axes")
    for a in range(0, 361, 45):
        say(" " + str(a) + " deg: I = " + fmt(I0 * math.cos(kit.rad(a)) ** 2, 3))
    for t in ["DESCRIBE: as the 2nd filter turns,",
              " I falls smoothly from MAX (axes",
              " parallel, 0 deg) to ZERO (crossed,",
              " 90 deg), back to MAX at 180 deg,",
              " zero at 270, max at 360.",
              "2 maxima + 2 minima per turn: I",
              " repeats every 180 deg (half turn).",
              "Light is a transverse wave: only",
              " the part along the axis passes."]:
        say(t)
    show()
    r = num("turns per second [skip] = ", True)
    if r:
        say("Brightness repeats every half turn:")
        say(" period = 1/(2 * " + fmt(r) + ") = " + sig(1 / (2 * r)) + " s")
        show()
    a = num("angle to check (deg) [skip] = ", True)
    if a is not None:
        c = math.cos(kit.rad(a))
        say("I = " + fmt(I0) + " cos^2(" + fmt(a) + ")")
        say(" = " + fmt(I0) + " * " + fmt(c * c) + " = " + sig(I0 * c * c))
    show()


def photo():
    kit.echo("PHOTOELECTRIC EFFECT")
    k = kit.choose("Light given as:", ["wavelength (m)", "frequency (Hz)",
                                       "photon energy (eV)"])
    h = form.CONST["h"][0]
    c = form.CONST["c"][0]
    e = form.CONST["qe"][0]
    if k == 1:
        lam = num("wavelength (m) e.g. 400e-9 = ")
        E = h * c / lam
        say("E = hc/lam = " + fmt(h) + " * " + fmt(c) + "/" + fmt(lam))
    elif k == 2:
        f = num("frequency (Hz) = ")
        E = h * f
        say("E = hf = " + fmt(h) + " * " + fmt(f))
    else:
        E = num("photon energy (eV) = ") * e
    say(" = " + fmt(E) + " J = " + fmt(E / e) + " eV")
    u = kit.choose("Work function in:", ["eV", "J"])
    phi = num("work function phi = ")
    if u == 1:
        phi = phi * e
        say("phi = " + fmt(phi / e) + " eV * 1.60E-19 = " + fmt(phi) + " J")
    f0 = phi / h
    say("Threshold f0 = phi/h = " + sig(f0) + " Hz")
    say(" (threshold lam = hc/phi = " + sig(h * c / phi) + " m)")
    if E < phi:
        say("E < phi: NO electrons emitted,")
        say(" however bright the light is.")
        show()
        return
    Ek = E - phi
    say("hf = phi + Ek(max):")
    say(" Ek = " + fmt(E) + " - " + fmt(phi))
    say(" = " + sig(Ek) + " J = " + sig(Ek / e) + " eV")
    say("Stopping p.d. Vs = Ek/e = " + sig(Ek / e) + " V")
    me = form.CONST["me"][0]
    say("Max speed: v = sqrt(2Ek/me)")
    say(" = " + sig(math.sqrt(2 * Ek / me)) + " m/s")
    say("Brighter light: MORE electrons,")
    say(" same max Ek (one photon each).")
    show()


def main():
    form.topic("WAVES & QUANTUM", VARS, SECTIONS, [("Sign/eV notes", notes),
                                                    ("Polariser rotating", polar),
                                                    ("Photoelectric (eV)", photo)])


kit.start(main)   # menu.py and test.py start tools themselves
