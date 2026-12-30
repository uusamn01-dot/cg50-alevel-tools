# shm.py - simple harmonic motion (OCR B). Angles in RADIANS here.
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
    "x": ("displacement", "m"), "A": ("amplitude", "m"),
    "w": ("angular freq omega", "rad/s"), "f": ("frequency", "Hz"),
    "T": ("period", "s"), "t": ("time", "s"), "v": ("velocity", "m/s"),
    "a": ("acceleration", "m/s^2"), "vmax": ("max speed", "m/s"),
    "amax": ("max acceleration", "m/s^2"), "k": ("spring constant", "N/m"),
    "m": ("mass", "kg"), "L": ("pendulum length", "m"),
    "E": ("total energy", "J"), "Ek": ("kinetic energy", "J"),
    "Ep": ("potential energy", "J"), "A0": ("starting amplitude", "m"),
    "tau": ("damping time constant", "s"),
}

SECTIONS = [
    ("omega, f, T", [
        ("omega from f", "w = 2*pi*f"),
        ("omega from T", "w = 2*pi/T"),
        ("Period", "T = 1/f")]),
    ("x, v, a", [
        ("x (starts at A)", "x = A*cos(w*t)"),
        ("x (starts at 0)", "x = A*sin(w*t)"),
        ("v (starts at A)", "v = -A*w*sin(w*t)"),
        ("Defining equation", "a = -w^2*x"),
        ("Max speed", "vmax = A*w"),
        ("Max acceleration", "amax = A*w^2"),
        ("v at displacement x", "v = w*sqrt(A^2 - x^2)")]),
    ("Oscillators", [
        ("Mass-spring", "T = 2*pi*sqrt(m/k)"),
        ("Pendulum", "T = 2*pi*sqrt(L/g)")]),
    ("Energy", [
        ("Total energy", "E = 1/2*k*A^2"),
        ("Total (from vmax)", "E = 1/2*m*vmax^2"),
        ("Kinetic", "Ek = 1/2*m*v^2"),
        ("Potential (spring)", "Ep = 1/2*k*x^2")]),
    ("Damping", [
        ("Exponential decay", "A = A0*e^(-t/tau)")]),
]


def at_time():
    echo("x, v, a at a time t")
    echo("(x = A cos wt, starts at +A)")
    A = num("A (m) = ")
    f = num("f (Hz) = ")
    t = num("t (s) = ")
    w = 2 * math.pi * f
    ph = w * t
    say("w = 2 pi f = 2 pi * " + fmt(f) + " = " + fmt(w) + " rad/s")
    say("wt = " + fmt(w) + " * " + fmt(t) + " = " + fmt(ph) + " rad")
    say("(calculator in RADIANS)")
    x = A * math.cos(ph)
    v = -A * w * math.sin(ph)
    a = -w * w * x
    say("x = A cos(wt) = " + fmt(A) + " cos(" + fmt(ph) + ")")
    say("  = " + fmt(x) + " m")
    say("v = -Aw sin(wt)")
    say("  = -" + fmt(A) + " * " + fmt(w) + " sin(" + fmt(ph) + ")")
    say("  = " + fmt(v) + " m/s")
    say("a = -w^2 x = -" + kit.p(w) + "^2 * " + kit.p(x))
    say("  = " + fmt(a) + " m/s^2")
    say("Max: vmax = Aw = " + sig(A * w) + ", amax = Aw^2 = " + sig(A * w * w))
    show()


def model():
    echo("Iterative SHM model (mass-spring)")
    k = num("k (N/m) = ")
    m = num("m (kg) = ")
    x = num("start displacement x0 (m) = ")
    v = num("start velocity (m/s) [0] = ", True) or 0.0
    dt = num("time step dt (s) = ")
    n = kit.whole("number of steps = ", 1, 2000)
    say("Each step:")
    say(" a = -(k/m) x")
    say(" v_new = v + a dt")
    say(" x_new = x + v_new dt")
    say(" k/m = " + fmt(k / m) + ", dt = " + fmt(dt))
    say(" t | x | v | a")
    every = max(1, n // 12)
    t = 0.0
    x0 = x
    for i in range(n + 1):
        a = -(k / m) * x
        if i % every == 0 or i == n:
            say(" " + fmt(t, 3) + " | " + fmt(x) + " | " + fmt(v) + " | " + fmt(a))
        if i < n:
            v += a * dt
            x += v * dt
            t += dt
    w = math.sqrt(k / m)
    say("Exact x = x0 cos(wt) at t=" + fmt(t) + ":")
    say(" " + fmt(x0 * math.cos(w * t)))
    say("Period T = 2pi sqrt(m/k) = " + fmt(2 * math.pi / w) + " s")
    show()


def resonance():
    say("Resonance:")
    say(" Driving frequency = natural frequency -> energy transfer is greatest, amplitude max.")
    say(" Natural f = 1/(2pi) sqrt(k/m)")
    say(" More damping: lower, wider peak, peak shifts slightly below the natural frequency.")
    say("Damping: amplitude falls exponentially A = A0 e^(-t/tau)")
    say(" (use Damping in the menu)")
    show()


def graph():
    echo("SHM FROM A GRAPH")
    echo("(displacement against TIME)")
    k = kit.choose("Read off:", ["time for n cycles", "peak to next peak",
                                 "time for half a cycle"])
    if k == 1:
        n = num("number of full cycles n = ")
        t = num("time they take (s) = ")
        T = t / n
        say("T = time/n = " + fmt(t) + "/" + fmt(n) + " = " + sig(T) + " s")
    elif k == 2:
        t1 = num("time of one peak (s) = ")
        t2 = num("time of next peak (s) = ")
        T = t2 - t1
        say("T = " + fmt(t2) + " - " + fmt(t1) + " = " + sig(T) + " s")
    else:
        h = num("half-cycle time (s) = ")
        T = 2 * h
        say("T = 2 * " + fmt(h) + " = " + sig(T) + " s")
    say("Period T = time for ONE full")
    say(" oscillation: peak to next peak,")
    say(" like a wavelength but on a time")
    say(" axis (zero crossings: every T/2)")
    f = 1 / T
    w = 2 * math.pi / T
    say("f = 1/T = " + sig(f) + " Hz")
    say("w = 2pi/T = " + sig(w) + " rad/s")
    show()
    A = num("amplitude A (m) [skip] = ", True)
    if A:
        say("A = height of a peak from the")
        say(" middle line (NOT peak to trough)")
        say("vmax = Aw = " + sig(A * w) + " m/s")
        say(" (where the graph is steepest,")
        say(" at x = 0)")
        say("amax = Aw^2 = " + sig(A * w * w) + " m/s^2")
        say(" (at the peaks, x = +-A)")
        show()
        st = kit.choose("Graph starts at:", ["0 going up (sine)", "a peak (cosine)"])
        say("x = " + fmt(A) + (" sin(" if st == 1 else " cos(") + fmt(w) + "t)")
    show()


def main():
    form.topic("SHM", VARS, SECTIONS, [("x, v, a at time t", at_time),
                                       ("Iterative model", model),
                                       ("Resonance notes", resonance),
                                       ("Period from graph", graph)])


kit.start(main)   # menu.py and test.py start tools themselves
