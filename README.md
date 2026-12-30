# CG50 A Level tools

Maths and physics tools for the Casio fx-CG50 calculator, written in MicroPython. They show every line of working, not just the answer.

I use them for lessons and homework, not exams.

## What it covers

- **Maths:** algebra, quadratics, partial fractions, functions, coordinate geometry, trigonometry, sequences, exponentials, differentiation, integration, numerical methods, statistics and mechanics
- **Physics:** SUVAT and projectiles, circuits, capacitors, waves, gases, simple harmonic motion, gravitational and electric fields, nuclear physics, uncertainties and log graphs

You can type maths in as you'd write it, such as `20*sin(30)` or `3/2`.

## How it works

| File | What it does |
|---|---|
| `menu.py` | Start here: opens the menu |
| `RunMat2.py` | A version with its own Casio style interface (needs the PythonExtra add-in) |
| `ALEVEL/core.py` | Reads, simplifies, rearranges and prints algebra |
| `ALEVEL/cas.py` | Algebra system built on `core.py` |
| `ALEVEL/kit.py` | Shared input, output and formatting |
| `ALEVEL/frac.py` | Exact fractions |
| `ALEVEL/test.py` | 272 self-checks covering the tools |

It all has to run on a calculator, so each tool is its own file and is loaded only when needed.

## Install

1. Connect the calculator by USB and choose USB Flash.
2. Copy `menu.py` and the `ALEVEL` folder to its main folder.
3. Eject it safely, then open `menu.py` in the Python app.

## Run the self-test on a computer

```
python3 -c "from ALEVEL import kit; kit.AUTO = False; from ALEVEL import test; test.main()"
```

## How it was made

Built with AI coding tools. I chose what it should cover and how it should work, and I use it on my own calculator.
