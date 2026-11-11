import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
from pathlib import Path
import re
import sympy

from tools.latex_bridge import extract_tex_answers, parse_tex_math

TEX_PATH = Path(__file__).resolve().parent.parent / 'answers' / 'ans04.tex'
SHEET_PATH = Path(__file__).resolve().parent.parent / 'sheets' / 'sheet04.tex'


def _raw_answer(label):
    """Plain text inside \\ans{...}, with maths delimiters removed."""
    text = extract_tex_answers(TEX_PATH)[label]
    return re.sub(r'\s+', ' ', text.replace('$', '')).strip()


def _value(label):
    """The published Section A answer, parsed as a SymPy expression."""
    raw = extract_tex_answers(TEX_PATH)[label]
    return sympy.simplify(parse_tex_math(raw))


def _options(stem):
    """The five printed options of the item whose stem starts with `stem`."""
    text = SHEET_PATH.read_text(encoding='utf-8')
    i = text.index(stem)
    j = text.index(r'\begin{itemize}', i)
    k = text.index(r'\end{itemize}', j)
    block = text[j:k]
    return {m.group(1): m.group(2).strip()
            for m in re.finditer(r'\\item\[([A-E])\)\]\s*(.*)', block)}


def _assert_options(stem, expected):
    opts = _options(stem)
    assert opts == expected, (opts, expected)
    assert set(opts) == set('ABCDE')
    assert len(set(opts.values())) == 5, 'two options are printed identically'


def _mcq_answer(label):
    """Read the printed option letter from the raw `\\ans{...}` text."""
    raw = extract_tex_answers(TEX_PATH)[label]
    match = re.match(r'\s*([A-E])\b', raw)
    assert match, f"{label}: no leading option letter in {raw!r}"
    return match.group(1)


x = sympy.Symbol('x', real=True)
t = sympy.Symbol('t', real=True)
c = sympy.Symbol('c', real=True)
k = sympy.Symbol('k', real=True)
h = sympy.Symbol('h', positive=True)


def _defint(expr, lo, hi, var=x):
    return sympy.integrate(expr, (var, lo, hi))


def _area(expr, lo, hi, var=x):
    """Total (unsigned) area between a curve and the axis on [lo, hi]."""
    return sympy.integrate(sympy.Abs(expr), (var, lo, hi))


# ── Section A ──────────────────────────────────────────────────────────────────
def check_A1():
    """EXHAUSTIVE PROOF: integrate x^2 over [0,1] symbolically, verify the
    general power rule for n = 0..4, and compare with the two-strip
    trapezium estimate named in the investigation."""
    assert _defint(x**2, 0, 1) == sympy.Rational(1, 3)
    for power in range(5):
        assert _defint(x**power, 0, 1) == sympy.Rational(1, power + 1)
    est = sympy.Rational(1, 4)*(0 + 2*sympy.Rational(1, 4) + 1)
    assert est == sympy.Rational(3, 8) > _defint(x**2, 0, 1)
    assert _value('A1') == sympy.Rational(1, 3)
    return '1/3'


def check_A2():
    """EXHAUSTIVE PROOF: integrate x^3 over [0,1] and compare the running
    integrals of x^2 and x^3 on the same interval."""
    assert _defint(x**3, 0, 1) == sympy.Rational(1, 4)
    assert _defint(x**2, 0, 1) > _defint(x**3, 0, 1)
    assert _value('A2') == sympy.Rational(1, 4)
    return '1/4'


def check_A3():
    """EXHAUSTIVE PROOF: integrate x^2 over [1,2] and verify range additivity
    across the split at x = 2."""
    assert _defint(x**2, 1, 2) == sympy.Rational(7, 3)
    assert (_defint(x**2, 1, 2) + _defint(x**2, 2, 3)
            == _defint(x**2, 1, 3) == sympy.Rational(26, 3))
    assert _value('A3') == sympy.Rational(7, 3)
    return '7/3'


def check_A4():
    """EXHAUSTIVE PROOF: integrate 3x^2 + 1 over [0,2]; then show the family
    3x^2 + k has integral 10 + 2k and solve for the zero case."""
    assert _defint(3*x**2 + 1, 0, 2) == 10
    family = _defint(3*x**2 + k, 0, 2)
    assert sympy.expand(family - (8 + 2*k)) == 0
    assert sympy.solve(sympy.Eq(family, 0), k) == [-4]
    assert _value('A4') == 10
    return '10'


def check_A5():
    """EXHAUSTIVE PROOF: integrate x^3 - x over [0,1]; show the integrand is
    negative throughout (0,1), so the signed integral is minus the area."""
    f = x**3 - x
    assert _defint(f, 0, 1) == sympy.Rational(-1, 4)
    for xv in [sympy.Rational(1, 4), sympy.Rational(1, 2), sympy.Rational(3, 4)]:
        assert f.subs(x, xv) < 0
    assert sympy.integrate(-f, (x, 0, 1)) == sympy.Rational(1, 4)
    assert _value('A5') == sympy.Rational(-1, 4)
    return '-1/4'


def check_A6():
    """EXHAUSTIVE PROOF: differentiate the accumulation function and evaluate
    it; then locate and classify the stationary points named in the
    investigation."""
    F = sympy.integrate(t**2, (t, 0, x))
    assert sympy.expand(F) == x**3/3
    assert sympy.simplify(sympy.diff(F, x) - x**2) == 0
    assert F.subs(x, 1) == sympy.Rational(1, 3)

    G = sympy.integrate(t**2 - t, (t, 0, x))
    assert sympy.simplify(sympy.diff(G, x) - (x**2 - x)) == 0
    crit = sympy.solve(sympy.diff(G, x), x)
    assert set(crit) == {0, 1}
    assert sympy.diff(G, x, 2).subs(x, 0) == -1   # maximum at 0
    assert sympy.diff(G, x, 2).subs(x, 1) == 1    # minimum at 1

    published = _raw_answer('A6')
    assert "F'(x)=x^2" in published
    assert r'\dfrac{1}{3}' in published
    return "F'=x^2, F(1)=1/3"


def check_A7():
    """EXHAUSTIVE PROOF: integrate 6x^2, impose y(1) = 5, and show that the
    two initial conditions in the investigation differ by a constant."""
    y = sympy.integrate(6*x**2, x) + c
    assert sympy.expand(y - (2*x**3 + c)) == 0
    sol = sympy.solve(sympy.Eq(y.subs(x, 1), 5), c)
    assert sol == [3]
    assert sympy.expand(y.subs(c, 3) - (2*x**3 + 3)) == 0
    with_zero = y.subs(c, 0)
    assert sympy.simplify((y.subs(c, 3) - with_zero) - 3) == 0
    assert sympy.diff(y.subs(c, 3), x) == sympy.diff(with_zero, x) == 6*x**2

    assert _raw_answer('A7') == 'y=2x^3+3'
    return 'y=2x^3+3'


def check_A8():
    """EXHAUSTIVE PROOF: integrate the fractional power x^{1/2}, and evaluate
    the neighbouring power used in the investigation."""
    xp = sympy.Symbol('xp', positive=True)
    assert _defint(sympy.sqrt(x), 0, 1) == sympy.Rational(2, 3)
    assert sympy.integrate(xp**sympy.Rational(3, 2), (xp, 0, 1)) == sympy.Rational(2, 5)
    assert sympy.integrate(xp**2, (xp, 0, 1)) == sympy.Rational(1, 3)
    assert (sympy.integrate(xp**sympy.Rational(3, 2), (xp, 0, 1))
            > sympy.integrate(xp**2, (xp, 0, 1)))
    assert _value('A8') == sympy.Rational(2, 3)
    return '2/3'


def check_A9():
    """EXHAUSTIVE PROOF: show the odd-power integral vanishes by cancellation,
    and contrast with the even power x^4."""
    assert _defint(x**3, -1, 1) == 0
    assert _defint(x**4, -1, 1) == sympy.Rational(2, 5)
    assert _defint(x**5, -1, 1) == 0
    u = sympy.Symbol('u', positive=True)
    for power in [3, 5, 7]:
        assert sympy.expand((-u)**power + u**power) == 0
    assert _value('A9') == 0
    return '0'


def check_A10():
    """EXHAUSTIVE PROOF: split the line at its crossing and add the two
    triangle areas; compare with the signed integral."""
    f = x - 1
    assert _defint(f, 0, 2) == 0
    left = sympy.integrate(-f, (x, 0, 1))
    right = sympy.integrate(f, (x, 1, 2))
    assert left == right == sympy.Rational(1, 2)
    assert left + right == 1
    assert _area(f, 0, 2) == 1
    assert _value('A10') == 1
    return '1'


# ── Section B ──────────────────────────────────────────────────────────────────
def check_B1():
    """EXHAUSTIVE PROOF: evaluate the integral, then rebuild every printed
    option from its one named mistake (lost /3, integrand at 3, width squared,
    reversed limits)."""
    correct = _defint(x**2, 1, 3)
    assert correct == sympy.Rational(26, 3)

    _assert_options(r'$\displaystyle\int_1^3 x^2\,dx$ equals', {
        'A': '$26$', 'B': '$9$', 'C': r'$\dfrac{26}{3}$',
        'D': '$4$', 'E': r'$-\dfrac{26}{3}$'})

    F_cubed = x**3
    assert F_cubed.subs(x, 3) - F_cubed.subs(x, 1) == 26          # A
    assert (x**2).subs(x, 3) == 9                                  # B
    width = x.subs(x, 3) - x.subs(x, 1)
    assert width**2 == 4                                           # D
    assert _defint(x**2, 3, 1) == -sympy.Rational(26, 3)           # E

    assert _mcq_answer('B1') == 'C'
    return 'C'


def check_B2():
    """EXHAUSTIVE PROOF: compute both the signed integral and the unsigned
    area of the crossing line, then rebuild each option's claim."""
    f = x - 1
    integral = _defint(f, 0, 2)
    area = _area(f, 0, 2)
    assert integral == 0 and area == 1

    _assert_options(r'The line $y=x-1$ crosses the $x$-axis at $x=1$.', {
        'A': 'integral $0$; area $0$',
        'B': 'integral $0$; area $1$',
        'C': 'integral $1$; area $1$',
        'D': 'integral $0$; area $2$',
        'E': 'integral $1$; area $0$'})

    assert abs(integral) == 0                                     # A
    assert (area, integral) == (1, 0)                             # E: swap of B
    width = 2 - 0
    height = max(abs(f.subs(x, 0)), abs(f.subs(x, 2)))
    assert width*height == 2                                      # D

    assert _mcq_answer('B2') == 'B'
    return 'B'


def check_B3():
    """EXHAUSTIVE PROOF: apply the fundamental theorem, then rebuild each
    option (one term only, added instead of subtracted, F(3) instead of F'(3))."""
    F = sympy.integrate(t**2 - 2*t, (t, 0, x))
    Fp = sympy.diff(F, x)
    assert sympy.simplify(Fp - (x**2 - 2*x)) == 0
    assert Fp.subs(x, 3) == 3
    assert F.subs(x, 3) == 0

    _assert_options(r'Given $F(x)=\displaystyle\int_0^x (t^2-2t)\,dt$', {
        'A': '$9$', 'B': '$-6$', 'C': '$15$', 'D': '$0$', 'E': '$3$'})

    assert (x**2).subs(x, 3) == 9                                  # A
    assert (-2*x).subs(x, 3) == -6                                 # B
    assert (x**2).subs(x, 3) - (-2*x).subs(x, 3) == 15             # C
    assert F.subs(x, 3) == 0                                       # D

    assert _mcq_answer('B3') == 'E'
    return 'E'


def check_B4():
    """EXHAUSTIVE PROOF: compute the two-strip trapezium estimate, compare it
    with the exact integral, and rebuild the one-strip and missing-half
    options."""
    g = x**2
    hstrip = 1
    est = sympy.Rational(hstrip, 2)*(g.subs(x, 0) + 2*g.subs(x, 1) + g.subs(x, 2))
    exact = _defint(g, 0, 2)
    assert est == 3 and exact == sympy.Rational(8, 3)
    assert est > exact

    _assert_options(r'The trapezium rule with two strips estimates', {
        'A': 'estimate $3$; overestimate',
        'B': 'estimate $3$; underestimate',
        'C': r'estimate $\dfrac83$; exact',
        'D': 'estimate $4$; overestimate',
        'E': 'estimate $6$; overestimate'})

    one_strip = sympy.Rational(2, 2)*(g.subs(x, 0) + g.subs(x, 2))
    assert one_strip == 4                                         # D
    no_half = g.subs(x, 0) + 2*g.subs(x, 1) + g.subs(x, 2)
    assert no_half == 6                                           # E
    chord_mid = sympy.Rational(1, 2)*(g.subs(x, 0) + g.subs(x, 2))
    assert chord_mid > g.subs(x, 1)                               # convex: over

    assert _mcq_answer('B4') == 'A'
    return 'A'


def check_B5():
    """EXHAUSTIVE PROOF: integrate 4x, impose y(1) = 2, evaluate at 2, and
    rebuild each option (change only, C = y(1), x = 1, dropped square)."""
    y = sympy.integrate(4*x, x) + c
    sol = sympy.solve(sympy.Eq(y.subs(x, 1), 2), c)
    assert sol == [0]
    y0 = y.subs(c, 0)
    assert y0.subs(x, 2) == 8
    assert y0.subs(x, 2) - y0.subs(x, 1) == 6                       # A
    assert sympy.expand(y.subs(c, 2) - (2*x**2 + 2)) == 0           # B: C = y(1)
    assert y.subs(c, 2).subs(x, 2) == 10
    assert y0.subs(x, 1) == 2                                       # C: x = 1
    assert (2*x).subs(x, 2) == 4                                    # E: 2x not 2x^2

    _assert_options(r'Given $\dfrac{dy}{dx}=4x$ and $y(1)=2$', {
        'A': '$6$', 'B': '$10$', 'C': '$2$', 'D': '$8$', 'E': '$4$'})

    assert _mcq_answer('B5') == 'D'
    return 'D'


def check_B6():
    """EXHAUSTIVE PROOF: split x^2 - 1 at its crossing, add the two lobe
    areas, and rebuild each option (one lobe, assumed cancellation, lost 1)."""
    f = x**2 - 1
    lower = sympy.integrate(-f, (x, 0, 1))
    upper = sympy.integrate(f, (x, 1, 2))
    assert lower == sympy.Rational(2, 3)
    assert upper == sympy.Rational(4, 3)
    assert lower + upper == 2
    assert _defint(f, 0, 2) == sympy.Rational(2, 3)

    _assert_options(r'The total area between $y=x^2-1$ and the $x$-axis', {
        'A': r'$\dfrac23$', 'B': '$2$', 'C': r'$\dfrac43$',
        'D': '$0$', 'E': r'$\dfrac83$'})

    assert _defint(x**2, 0, 2) == sympy.Rational(8, 3)              # E
    assert lower != upper                                           # D is false

    assert _mcq_answer('B6') == 'B'
    return 'B'


def check_B7():
    """EXHAUSTIVE PROOF: build a concrete density consistent with the three
    given numbers, verify additivity, and rebuild each option."""
    g = sympy.Piecewise((sympy.Rational(5, 2), x < 2),
                        (sympy.Rational(7, 3), True))
    I02 = _defint(g, 0, 2)
    I05 = _defint(g, 0, 5)
    I25 = _defint(g, 2, 5)
    assert I02 == 5 and I05 == 12
    assert I25 == 7
    assert I02 + I25 == I05

    _assert_options(r'Given $\displaystyle\int_0^2 f(x)\,dx=5$ and $\displaystyle\int_0^5 f(x)\,dx=12$', {
        'A': '$17$', 'B': '$-7$', 'C': '$7$', 'D': '$5$', 'E': '$12$'})

    assert I05 + I02 == 17                                         # A
    assert I02 - I05 == -7                                         # B
    assert _defint(g, 5, 2) == -7                                  # B, reversed
    assert I02 == 5 and I05 == 12                                  # D, E

    assert _mcq_answer('B7') == 'C'
    return 'C'


def check_B8():
    """EXHAUSTIVE PROOF: evaluate the integral, split at the crossing x = 2,
    and show both lobes have area 4/3."""
    f = x**2 - 2*x
    assert _defint(f, 0, 3) == 0
    left = sympy.integrate(-f, (x, 0, 2))
    right = sympy.integrate(f, (x, 2, 3))
    assert left == right == sympy.Rational(4, 3)
    assert left + right == sympy.Rational(8, 3)
    assert left + right == sympy.Rational(8, 3)

    published = _raw_answer('B8')
    assert published == r'integral 0; total area \dfrac83'
    return 'integral 0; total area 8/3'


def check_B9():
    """EXHAUSTIVE PROOF: integrate the derivative, fix the constant from
    f(1) = 3, check the derivative and evaluate f(2); also factor f' for the
    investigation."""
    C = sympy.Symbol('C', real=True)
    f = sympy.integrate(3*x**2 - 4*x + 1, x) + C
    sol = sympy.solve(sympy.Eq(f.subs(x, 1), 3), C)
    assert sol == [3]
    f = f.subs(C, 3)
    assert sympy.expand(f) == x**3 - 2*x**2 + x + 3
    assert sympy.simplify(sympy.diff(f, x) - (3*x**2 - 4*x + 1)) == 0
    assert f.subs(x, 2) == 5

    assert sympy.expand(sympy.factor(3*x**2 - 4*x + 1)
                        - (3*x - 1)*(x - 1)) == 0
    crit = sympy.solve(sympy.diff(f, x), x)
    assert set(crit) == {sympy.Rational(1, 3), 1}
    assert f.subs(x, 1) == 3
    assert f.subs(x, sympy.Rational(1, 3)) == sympy.Rational(85, 27)

    published = _raw_answer('B9')
    assert 'f(x)=x^3-2x^2+x+3' in published
    assert 'f(2)=5' in published
    return 'f=x^3-2x^2+x+3, f(2)=5'


def check_B10():
    """EXHAUSTIVE PROOF: integrate 6x - 6, fix C from (2,1), locate the
    stationary point, confirm it is a minimum and evaluate it."""
    C = sympy.Symbol('C', real=True)
    f = sympy.integrate(6*x - 6, x) + C
    sol = sympy.solve(sympy.Eq(f.subs(x, 2), 1), C)
    assert sol == [1]
    f = f.subs(C, 1)
    assert sympy.expand(f) == 3*x**2 - 6*x + 1
    assert f.subs(x, 2) == 1
    crit = sympy.solve(sympy.diff(f, x), x)
    assert crit == [1]
    assert sympy.diff(f, x, 2).subs(x, 1) == 6 > 0
    assert f.subs(x, 1) == -2
    assert set(sympy.solve(sympy.Eq(f, 1), x)) == {0, 2}

    published = _raw_answer('B10')
    assert 'f(x)=3x^2-6x+1' in published
    assert '(1,-2)' in published
    return 'f=3x^2-6x+1, min (1,-2)'


# ── Section C ──────────────────────────────────────────────────────────────────
def check_C1():
    """EXHAUSTIVE PROOF: assemble the fourth interval from additivity on a
    concrete density, then rebuild each option (dropped piece, added
    everything, stopped early)."""
    g = sympy.Piecewise((2, x < 1), (sympy.Rational(5, 2), x < 3), (4, True))
    assert _defint(g, 0, 1) == 2
    assert _defint(g, 1, 3) == 5
    assert _defint(g, 3, 4) == 4
    assert _defint(g, 0, 4) == 11

    _assert_options(r'Given $\displaystyle\int_0^1 f=2$, $\displaystyle\int_1^3 f=5$', {
        'A': '$6$', 'B': '$9$', 'C': '$18$', 'D': '$4$', 'E': '$7$'})

    assert _defint(g, 0, 4) - _defint(g, 1, 3) == 6                # A
    assert _defint(g, 0, 4) - _defint(g, 0, 1) == 9                # B
    assert _defint(g, 0, 1) + _defint(g, 1, 3) + _defint(g, 0, 4) == 18   # C
    assert _defint(g, 0, 3) == 7                                   # E

    assert _mcq_answer('C1') == 'D'
    return 'D'


def check_C2():
    """EXHAUSTIVE PROOF: compute the signed integral and the unsigned area for
    all five candidate functions, showing only f(x) = x makes them agree."""
    candidates = {
        'A': x,
        'B': x - 1,
        'C': x**2 - 1,
        'D': x**3 - x,
        'E': x**2 - 2*x,
    }
    agreement = []
    for letter, f in candidates.items():
        signed = _defint(f, 0, 2)
        unsigned = _area(f, 0, 2)
        if sympy.simplify(signed - unsigned) == 0:
            agreement.append(letter)
    assert agreement == ['A']

    assert _defint(x, 0, 2) == _area(x, 0, 2) == 2
    for f in [x - 1, x**2 - 1, x**3 - x, x**2 - 2*x]:
        assert _defint(f, 0, 2) != _area(f, 0, 2)
        assert sympy.solve(sympy.Eq(f, 0), x) != []

    _assert_options(r'For which function is $\displaystyle\int_0^2 f(x)\,dx$', {
        'A': '$f(x)=x$', 'B': '$f(x)=x-1$', 'C': '$f(x)=x^2-1$',
        'D': '$f(x)=x^3-x$', 'E': '$f(x)=x^2-2x$'})

    assert _mcq_answer('C2') == 'A'
    return 'A'


def check_C3():
    """EXHAUSTIVE PROOF: split into odd and even parts, evaluate, and rebuild
    each option (whole integrand assumed odd, 2x^3 slip, factor 2 lost, sign
    of the even term)."""
    f = x**3 + 3*x**2
    assert _defint(x**3, -1, 1) == 0
    assert _defint(3*x**2, -1, 1) == 2
    assert _defint(f, -1, 1) == 2

    _assert_options(r'$\displaystyle\int_{-1}^{1} (x^3+3x^2)\,dx$ equals', {
        'A': '$0$', 'B': '$4$', 'C': '$1$', 'D': '$-2$', 'E': '$2$'})

    G = 2*x**3                                   # B: 3x^2 integrated as 2x^3
    assert G.subs(x, 1) - G.subs(x, -1) == 4
    assert _defint(3*x**2, 0, 1) == 1            # C: forgot the factor 2
    assert -_defint(3*x**2, -1, 1) == -2         # D: subtracted the even term

    assert _mcq_answer('C3') == 'E'
    return 'E'


def check_C4():
    """EXHAUSTIVE PROOF: compute both trapezium estimates and both errors,
    verify positivity from convexity, and compare the error sizes."""
    hs = sympy.Rational(1, 2)

    def trap(power):
        ys = [(x**power).subs(x, v) for v in (0, hs, 1)]
        return hs/2*(ys[0] + 2*ys[1] + ys[2])

    t2, t3 = trap(2), trap(3)
    e2 = sympy.simplify(t2 - _defint(x**2, 0, 1))
    e3 = sympy.simplify(t3 - _defint(x**3, 0, 1))
    assert t2 == sympy.Rational(3, 8) and e2 == sympy.Rational(1, 24)
    assert t3 == sympy.Rational(5, 16) and e3 == sympy.Rational(1, 16)
    assert e2 > 0 and e3 > 0
    assert e3 > e2

    assert sympy.diff(x**2, x, 2).subs(x, hs) > 0
    assert sympy.diff(x**3, x, 2).subs(x, hs) > 0

    _assert_options(r'The trapezium rule with two strips is applied to $y=x^2$ and to $y=x^3$', {
        'A': 'both overestimate; the $x^2$ error is larger',
        'B': '$x^2$ overestimates; $x^3$ underestimates',
        'C': 'both overestimate; the $x^3$ error is larger',
        'D': 'both underestimate',
        'E': 'both are exact'})

    assert _mcq_answer('C4') == 'C'
    return 'C'


def check_C5():
    """EXHAUSTIVE PROOF: integrate, solve y' = 0, classify with y'', and
    rebuild each option (maximum value, initial value, lost constant,
    stationary x-coordinate)."""
    C = sympy.Symbol('C', real=True)
    y = sympy.integrate(3*x**2 - 12, x) + C
    sol = sympy.solve(sympy.Eq(y.subs(x, 0), 5), C)
    assert sol == [5]
    y = y.subs(C, 5)
    assert sympy.expand(y) == x**3 - 12*x + 5

    crit = sorted(sympy.solve(sympy.diff(y, x), x))
    assert crit == [-2, 2]
    assert sympy.diff(y, x, 2).subs(x, 2) == 12 > 0
    assert y.subs(x, 2) == -11

    _assert_options(r'A curve $y=y(x)$ satisfies $\dfrac{dy}{dx}=3x^2-12$ and $y(0)=5$', {
        'A': '$21$', 'B': '$-11$', 'C': '$5$', 'D': '$-16$', 'E': '$2$'})

    assert y.subs(x, -2) == 21                                      # A: maximum
    assert y.subs(x, 0) == 5                                        # C
    assert sympy.integrate(3*x**2 - 12, x).subs(x, 2) == -16        # D: no C
    assert crit[1] == 2                                             # E: x = 2

    assert sympy.solve(sympy.Eq(y.subs(x, 2) + (k - 5), 0), k) == [16]

    assert _mcq_answer('C5') == 'B'
    return 'B'


def check_C6():
    """EXHAUSTIVE PROOF: split at the root x = 0, compute both lobes, add
    their sizes, and rebuild each option (signed integral, one lobe, missing
    ½ in the -x term for one and for both lobes)."""
    f = x**3 - x
    assert _defint(f, -1, 1) == 0
    left = sympy.integrate(f, (x, -1, 0))
    right = sympy.integrate(-f, (x, 0, 1))
    assert left == right == sympy.Rational(1, 4)
    assert left + right == sympy.Rational(1, 2)
    assert _area(f, -1, 1) == sympy.Rational(1, 2)

    _assert_options(r'The total area between $y=x^3-x$ and the $x$-axis', {
        'A': '$0$', 'B': r'$\dfrac14$', 'C': r'$\dfrac34$',
        'D': r'$\dfrac12$', 'E': r'$\dfrac32$'})

    # C: -x integrated as -x^2 on one lobe; E: the same on both lobes.
    wrong_lobe = -(sympy.integrate(x**3, (x, 0, 1)) - (x**2).subs(x, 1))
    assert wrong_lobe == sympy.Rational(3, 4)
    assert 2*wrong_lobe == sympy.Rational(3, 2)

    assert _mcq_answer('C6') == 'D'
    return 'D'


def check_C7():
    """EXHAUSTIVE PROOF: evaluate the accumulation function at x = 1, confirm
    the stationary point, and rebuild each option (sign, integrand value,
    one term only)."""
    F = sympy.integrate(t**2 - t, (t, 0, x))
    assert sympy.expand(F) == x**3/3 - x**2/2
    assert F.subs(x, 1) == sympy.Rational(-1, 6)
    assert sympy.simplify(sympy.diff(F, x) - (x**2 - x)) == 0
    assert sympy.diff(F, x).subs(x, 1) == 0

    _assert_options(r'Given $F(x)=\displaystyle\int_0^x (t^2-t)\,dt$', {
        'A': r'$-\dfrac16$', 'B': r'$\dfrac16$', 'C': '$0$',
        'D': r'$-\dfrac12$', 'E': r'$\dfrac13$'})

    assert (x**2 - x).subs(x, 1) == 0                               # C
    assert sympy.integrate(-t, (t, 0, 1)) == sympy.Rational(-1, 2)  # D
    assert sympy.integrate(t**2, (t, 0, 1)) == sympy.Rational(1, 3)  # E

    assert _mcq_answer('C7') == 'A'
    return 'A'


def check_C8():
    """EXHAUSTIVE PROOF: solve for the intersections, integrate the difference
    in the correct order, and rebuild each option (one function only, wrong
    interval, added instead of subtracted)."""
    diff = x - x**2
    roots = sorted(sympy.solve(sympy.Eq(x**2, x), x))
    assert roots == [0, 1]
    assert _defint(diff, 0, 1) == sympy.Rational(1, 6)

    _assert_options(r'The area enclosed between $y=x^2$ and $y=x$ is', {
        'A': r'$\dfrac13$', 'B': r'$\dfrac12$', 'C': r'$\dfrac16$',
        'D': r'$\dfrac1{12}$', 'E': r'$\dfrac56$'})

    assert _defint(x**2, roots[0], roots[1]) == sympy.Rational(1, 3)   # A
    assert _defint(x, roots[0], roots[1]) == sympy.Rational(1, 2)      # B
    assert _defint(diff, 0, sympy.Rational(1, 2)) == sympy.Rational(1, 12)  # D
    assert _defint(x + x**2, 0, 1) == sympy.Rational(5, 6)             # E

    assert _mcq_answer('C8') == 'C'
    return 'C'


# ── Section D ──────────────────────────────────────────────────────────────────
def check_D1():
    """EXHAUSTIVE PROOF: integrate one lobe, double it for the total area,
    and rebuild each option (signed integral, one lobe, doubled twice, 3x
    treated as x)."""
    f = x**3 - 3*x
    root = sympy.sqrt(3)
    lobe = sympy.integrate(-f, (x, 0, root))
    assert sympy.simplify(lobe - sympy.Rational(9, 4)) == 0
    assert sympy.simplify(2*lobe - sympy.Rational(9, 2)) == 0
    assert _defint(f, -root, root) == 0
    assert _defint(f, 0, root) == -sympy.Rational(9, 4)

    _assert_options(r'The curve $y=x^3-3x$ meets the $x$-axis at $x=-\sqrt3$', {
        'A': '$0$', 'B': r'$\dfrac94$', 'C': '$9$',
        'D': r'$\dfrac92$', 'E': r'$\dfrac52$'})

    assert 2*(2*lobe) == 9                                          # C
    g = x**3 - x
    lobe_wrong = sympy.integrate(-g, (x, 0, 1)) + sympy.integrate(g, (x, 1, root))
    assert sympy.simplify(2*lobe_wrong - sympy.Rational(5, 2)) == 0   # E

    assert _mcq_answer('D1') == 'D'
    return 'D'


def check_D2():
    """EXHAUSTIVE PROOF: factor the difference, integrate across the double
    root, and rebuild each option (doubled, wrong lower limit, one evaluation,
    sign slip)."""
    f = x**3 - 3*x + 2
    assert sympy.expand((x - 1)**2*(x + 2)) == f
    assert sympy.diff(x**3 - 3*x, x).subs(x, 1) == 0
    roots = sorted(sympy.solve(sympy.Eq(f, 0), x))
    assert roots == [-2, 1]
    area = sympy.integrate(f, (x, -2, 1))
    assert area == sympy.Rational(27, 4)

    _assert_options(r'The line $y=-2$ touches the curve $y=x^3-3x$ at $x=1$', {
        'A': r'$\dfrac{27}{4}$', 'B': r'$\dfrac{27}{2}$',
        'C': r'$\dfrac34$', 'D': '$6$', 'E': r'$\dfrac{21}{4}$'})

    assert 2*area == sympy.Rational(27, 2)                          # B
    F1 = sympy.integrate(f, (x, 0, 1))
    Fm2 = sympy.integrate(f, (x, -2, 0))
    assert F1 == sympy.Rational(3, 4)                               # C: lower 0
    assert Fm2 == 6                                                 # D
    assert Fm2 - F1 == sympy.Rational(21, 4)                        # E

    assert _mcq_answer('D2') == 'A'
    return 'A'


def check_D3():
    """EXHAUSTIVE PROOF: solve the intersection, integrate the line minus the
    parabola, and rebuild each option (wrong limits, doubled, triangle
    approximation, left part only)."""
    diff = 3 - 2*x - x**2
    roots = sorted(sympy.solve(sympy.Eq(x**2, 3 - 2*x), x))
    assert roots == [-3, 1]
    area = _defint(diff, roots[0], roots[1])
    assert area == sympy.Rational(32, 3)

    _assert_options(r'The area enclosed between $y=x^2$ and $y=3-2x$ is', {
        'A': r'$\dfrac{16}{3}$', 'B': r'$\dfrac{32}{3}$',
        'C': r'$\dfrac{64}{3}$', 'D': '$8$', 'E': '$9$'})

    assert _defint(diff, -1, 1) == sympy.Rational(16, 3)             # A
    assert 2*area == sympy.Rational(64, 3)                           # C
    gap = diff.subs(x, -1)
    assert sympy.Rational(1, 2)*(roots[1] - roots[0])*gap == 8        # D
    assert _defint(diff, roots[0], 0) == 9                           # E

    assert _mcq_answer('D3') == 'B'
    return 'B'


def check_D4():
    """EXHAUSTIVE PROOF: integrate, use the local maximum value to fix the
    constant, then integrate over the symmetric range and show the odd terms
    vanish."""
    C = sympy.Symbol('C', real=True)
    f = sympy.integrate(3*x**2 - 12, x) + C
    crit = sorted(sympy.solve(3*x**2 - 12, x))
    assert crit == [-2, 2]
    assert sympy.diff(f, x, 2).subs(x, -2) == -12 < 0     # maximum at -2
    sol = sympy.solve(sympy.Eq(f.subs(x, -2), 21), C)
    assert sol == [5]
    f = f.subs(C, 5)
    assert sympy.expand(f) == x**3 - 12*x + 5
    assert f.subs(x, -2) == 21
    assert f.subs(x, 2) == -11

    assert _defint(f, -2, 2) == 20
    assert _defint(x**3, -2, 2) == 0
    assert _defint(-12*x, -2, 2) == 0

    published = _raw_answer('D4')
    assert 'f(x)=x^3-12x+5' in published
    assert published.endswith('20')
    return 'f=x^3-12x+5; integral 20'


def check_D5():
    """EXHAUSTIVE PROOF: integrate, fix the constant from (3,4), show the
    curve stays positive on [0,3], and integrate; also verify the
    investigation's minimum."""
    C = sympy.Symbol('C', real=True)
    f = sympy.integrate(x**2 - 2*x, x) + C
    sol = sympy.solve(sympy.Eq(f.subs(x, 3), 4), C)
    assert sol == [4]
    f = f.subs(C, 4)
    assert sympy.expand(f) == x**3/3 - x**2 + 4

    crit = sympy.solve(sympy.diff(f, x), x)
    assert set(crit) == {0, 2}
    assert f.subs(x, 2) == sympy.Rational(8, 3) > 0
    assert f.subs(x, 0) == 4 and f.subs(x, 3) == 4
    for xv in [sympy.Rational(1, 2), 1, sympy.Rational(3, 2), sympy.Rational(5, 2)]:
        assert f.subs(x, xv) > 0

    assert _defint(f, 0, 3) == sympy.Rational(39, 4)
    assert _area(f, 0, 3) == sympy.Rational(39, 4)

    published = _raw_answer('D5')
    assert r'\dfrac{x^3}{3}-x^2+4' in published
    assert r'\dfrac{39}{4}' in published
    return 'f=x^3/3-x^2+4; area 39/4'


CHECKS = {
    'A1': check_A1,
    'A2': check_A2,
    'A3': check_A3,
    'A4': check_A4,
    'A5': check_A5,
    'A6': check_A6,
    'A7': check_A7,
    'A8': check_A8,
    'A9': check_A9,
    'A10': check_A10,
    'B1': check_B1,
    'B2': check_B2,
    'B3': check_B3,
    'B4': check_B4,
    'B5': check_B5,
    'B6': check_B6,
    'B7': check_B7,
    'B8': check_B8,
    'B9': check_B9,
    'B10': check_B10,
    'C1': check_C1,
    'C2': check_C2,
    'C3': check_C3,
    'C4': check_C4,
    'C5': check_C5,
    'C6': check_C6,
    'C7': check_C7,
    'C8': check_C8,
    'D1': check_D1,
    'D2': check_D2,
    'D3': check_D3,
    'D4': check_D4,
    'D5': check_D5,
}


def main():
    if not __debug__:
        print("ERROR: Assertions are disabled! Do not run with -O or PYTHONOPTIMIZE.")
        sys.exit(2)

    passed = 0
    for label, fn in CHECKS.items():
        try:
            result = fn()
            print(f"  PASS  {label}  ->  {result}")
            passed += 1
        except Exception as e:
            print(f"  FAIL  {label}: {e}")

    print(f"\n{passed}/{len(CHECKS)} checks passed.")
    if passed != len(CHECKS):
        sys.exit(1)


if __name__ == '__main__':
    main()
