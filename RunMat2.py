# RunMat2.py - RUN-MATRIX 2.0: every A level tool in one Casio-style app.
# Needs the PythonExtra add-in. Keep this file next to the ALEVEL folder.
# F1 Physics  F2 Maths  F3 Calculator  F4 History  F5 Settings  F6 Help
# Arrows move, EXE opens, EXIT goes back, MENU leaves.
try:
    from ALEVEL import kit
    from ALEVEL import rm2
except ImportError:
    import kit
    import rm2
kit.AUTO = False
if kit.PKG:
    from ALEVEL import start
else:
    import start

TABS = ["PHYS", "MATHS", "CALC", "HIST", "SET", "HELP"]
HELP = ["RUN-MATRIX 2.0 KEYS",
        "Arrows: move. EXE: open/next.",
        "EXIT: back a level. MENU: leave.",
        "F1 Physics, F2 Maths, F3 Calculator,",
        "F4 History of answers, F5 Settings,",
        "F6 this help.",
        "TYPING:",
        "^ power, x^2 square, SHIFT x^2 root,",
        "fraction key or divide = a/b,",
        "x10^x = E (6.63E-34), (-) = minus,",
        "SHIFT x10^x = pi, SHIFT ln = e^(,",
        "ln, log, sin, cos, tan open a bracket,",
        "brackets close themselves.",
        "ALPHA then a key = its red letter",
        " (ALPHA divide = t).",
        "F1-F6 while typing: x t pi e , ANS",
        "DEL deletes, AC/ON clears (twice =",
        " back), UP recalls an earlier entry.",
        "WORKING: UP/DOWN scroll, EXE next",
        " page then done, F1 back to top.",
        "Brackets are coloured in pairs;",
        " answers are blue."]


def run_tab(ui, tab):
    if tab == 1 or tab == 2:
        items = start.PHYS if tab == 1 else start.MATHS
        sel = 0
        while True:
            ui.title = "RUN-MATRIX 2.0  " + ("PHYSICS" if tab == 1 else "MATHS")
            k = ui.menu(ui.title, [x[0] for x in items], TABS, sel, tab)
            if k < 0:
                return -k
            if k == 0:
                return 0
            sel = k - 1
            ui.title = items[k - 1][0].upper()
            try:
                start.run(items[k - 1][0], items[k - 1][1])
            except kit.Home:
                pass
            ui.notes = []
    if tab == 3:
        ui.title = "CALCULATOR"
        try:
            start.calc()
        except (KeyboardInterrupt, kit.Home):
            pass
        return 1
    if tab == 4:
        while True:
            ui.title = "HISTORY"
            if not ui.hist:
                ui.view(["No answers yet.", "Open a tool and solve something;",
                         "its working is kept here."], False)
                return 1
            names = [str(len(ui.hist) - i) + " " + h[0] for i, h in enumerate(reversed(ui.hist))]
            k = ui.menu("HISTORY", names, TABS, 0, 4)
            if k <= 0:
                return -k if k < 0 else 1
            t, lines = ui.hist[len(ui.hist) - k]
            ui.title = t
            ui.view(lines, False)
    if tab == 5:
        ui.title = "SETTINGS"
        opts = ["Symbols: " + ("Casio (x, root, pi)" if rm2.SYM[0] else "plain text"),
                "Sig figs: " + str(kit.SF), "Angles: " + ("degrees" if kit.ANG == "deg" else "radians")]
        k = ui.menu("SETTINGS", opts, TABS, 0, 5)
        if k < 0:
            return -k
        if k == 1:
            rm2.SYM[0] = not rm2.SYM[0]
        elif k == 2:
            try:
                kit.SF = kit.whole("sig figs (2-10) = ", 2, 10, 4)
            except KeyboardInterrupt:
                pass
        elif k == 3:
            kit.ANG = "rad" if kit.ANG == "deg" else "deg"
        return 5 if k else 1
    ui.title = "HELP"
    ui.view(HELP, False, True)
    return 1


def main():
    ui = rm2.UI()
    kit.UI[0] = ui
    kit.PAGE = 6
    tab = 1
    while tab:
        try:
            tab = run_tab(ui, tab)
        except kit.Home:
            tab = 1
        except KeyboardInterrupt:
            tab = 1
    kit.UI[0] = None


main()
