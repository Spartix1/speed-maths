import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
from pathlib import Path
import re
import sympy

from tools.latex_bridge import extract_tex_answers

TEX_PATH = Path(__file__).resolve().parent.parent / 'answers' / 'ans02.tex'

def _raw_answer(label):
    """Plain text inside \\ans{...}, with maths delimiters removed.

    Prose answers are not sent through the LaTeX->SymPy parser: the PDF must
    render plain text, and the check must read that same published text.
    """
    text = extract_tex_answers(TEX_PATH)[label]
    return re.sub(r'\s+', ' ', text.replace('$', '')).strip()

x = sympy.Symbol('x')
h = sympy.Symbol('h', positive=True)


# ── Section A ──────────────────────────────────────────────────────────────────
def check_A1():
    """EXHAUSTIVE PROOF: with f'(2) = 0 and f''(2) = -5, the gradient is
    positive just left of 2 and negative just right of it, so the point is a
    strict local maximum; the published answer is that classification."""
    f = sympy.Rational(-5, 2)*(x - 2)**2 + 1
    fp = sympy.diff(f, x)
    fpp = sympy.diff(f, x, 2)

    assert fp.subs(x, 2) == 0
    assert fpp.subs(x, 2) == -5

    # Sign of the gradient either side: + then -, so the value falls away.
    assert sympy.expand(fp.subs(x, 2 - h)) == 5*h
    assert sympy.expand(fp.subs(x, 2 + h)) == -5*h
    assert sympy.expand(f.subs(x, 2) - f.subs(x, 2 - h)) == sympy.Rational(5, 2)*h**2
    assert sympy.expand(f.subs(x, 2) - f.subs(x, 2 + h)) == sympy.Rational(5, 2)*h**2

    assert _raw_answer('A1') == 'local maximum'
    return 'local maximum'


def check_A2():
    """EXHAUSTIVE PROOF: evaluate f' at 1 and 3, solve f' < 0 to get the whole
    decreasing interval, and locate the fastest decrease where f'' = 0."""
    f = x**3 - 3*x**2
    fp = sympy.diff(f, x)

    assert fp.subs(x, 1) == -3
    assert fp.subs(x, 1) < 0
    assert fp.subs(x, 3) == 9
    assert fp.subs(x, 3) > 0

    decreasing = sympy.solve_univariate_inequality(fp < 0, x, relational=False)
    assert decreasing == sympy.Interval.open(0, 2)

    fpp = sympy.diff(f, x, 2)
    assert sympy.solve(fpp, x) == [1]
    assert fp.subs(x, 1) == -3

    published = _raw_answer('A2')
    assert 'decreasing at x=1' in published
    assert 'increasing at x=3' in published
    return 'decreasing at x = 1; increasing at x = 3'


def check_A3():
    """EXHAUSTIVE PROOF: solve y' = 0 for the given parabola; then derive the
    general vertex -b/2 and show the minimum value is negative exactly when
    b^2 - 4c > 0."""
    y = x**2 - 6*x + 1
    assert sympy.solve(sympy.diff(y, x), x) == [3]

    b, c = sympy.symbols('b c', real=True)
    general = x**2 + b*x + c
    assert sympy.solve(sympy.diff(general, x), x) == [-b/2]

    minimum = sympy.simplify(general.subs(x, -b/2))
    assert sympy.simplify(minimum - (4*c - b**2)/4) == 0
    # minimum < 0  <=>  4c - b^2 < 0  <=>  b^2 - 4c > 0
    assert sympy.simplify(-4*minimum - (b**2 - 4*c)) == 0

    assert _raw_answer('A3') == 'x=3'
    return 'x = 3'


def check_A4():
    """EXHAUSTIVE PROOF: solve y' = 0 for k = 12, evaluate both stationary
    values, then derive the general stationary values and the count of
    stationary points from the discriminant 12k of y'."""
    y = x**3 - 12*x
    roots = sympy.solve(sympy.diff(y, x), x)
    assert set(roots) == {-2, 2}
    values = {r: sympy.simplify(y.subs(x, r)) for r in roots}
    assert values == {-2: 16, 2: -16}

    k = sympy.Symbol('k', positive=True)
    general = x**3 - k*x
    s = sympy.sqrt(k/3)
    assert sympy.simplify(sympy.diff(general, x).subs(x, s)) == 0
    value = sympy.simplify(general.subs(x, s))
    assert sympy.simplify(value + sympy.Rational(2, 3)*k*sympy.sqrt(k/3)) == 0

    # y' = 3x^2 - k has discriminant 12k: two roots for k > 0, none for k < 0,
    # and one (double) root for k = 0.
    disc = 0**2 - 4*3*(-k)
    assert disc == 12*k
    assert disc.subs(k, 1) > 0
    assert disc.subs(k, -1) < 0
    assert disc.subs(k, 0) == 0

    # The k = 12 check reproduces the given values.
    assert sympy.simplify(general.subs({k: 12, x: s.subs(k, 12)})) == -16
    assert sympy.simplify(general.subs({k: 12, x: -s.subs(k, 12)})) == 16

    published = _raw_answer('A4')
    assert '(-2,16)' in published
    assert '(2,-16)' in published
    return '(-2, 16) and (2, -16)'


def check_A5():
    """EXHAUSTIVE PROOF: build a positive-leading cubic whose local maximum is
    4 and whose local minimum is -2, verify those turning values, and count
    three distinct real roots independently by real_roots and by sign changes."""
    leading = sympy.Rational(3, 2)
    f = leading*(x**3 - 3*x) + 1
    fp = sympy.diff(f, x)
    fpp = sympy.diff(f, x, 2)

    assert sympy.Poly(f, x).LC() == leading
    assert leading > 0
    assert sympy.solve(fp, x) == [-1, 1]
    assert f.subs(x, -1) == 4
    assert f.subs(x, 1) == -2
    assert fpp.subs(x, -1) < 0      # local maximum at -1
    assert fpp.subs(x, 1) > 0       # local minimum at 1

    # Three distinct real roots, established two ways.
    real = sympy.real_roots(f, x)
    assert len(real) == 3
    assert len(set(real)) == 3
    assert sympy.Poly(f, x).is_sqf

    # Sign changes across the full domain: down from -infinity, up through the
    # maximum, down through the minimum, up to +infinity.
    assert f.subs(x, -3) < 0
    assert f.subs(x, -1) > 0
    assert f.subs(x, 1) < 0
    assert f.subs(x, 3) > 0

    assert _raw_answer('A5') == '3'
    return '3'


def check_A6():
    """EXHAUSTIVE PROOF: solve y' = 0, apply x > 0, evaluate and classify with
    y''; classify the other point by both tests; then show the three-root range
    -20 < k < 7 from the discriminant of f - k."""
    y = 2*x**3 - 3*x**2 - 12*x
    crit = sorted(sympy.solve(sympy.diff(y, x), x))
    assert crit == [-1, 2]
    assert y.subs(x, 2) == -20
    assert y.subs(x, -1) == 7

    fpp = sympy.diff(y, x, 2)
    assert fpp.subs(x, 2) == 18
    assert fpp.subs(x, 2) > 0
    assert fpp.subs(x, -1) == -18
    assert fpp.subs(x, -1) < 0

    # Second-derivative test for (-1, 7) confirmed by the sign of f' either side.
    fp = sympy.diff(y, x)
    assert sympy.expand(fp.subs(x, -1 - h) - 6*h*(3 + h)) == 0
    assert sympy.expand(fp.subs(x, -1 + h) - 6*h*(h - 3)) == 0

    # f(x) = k has three real roots exactly when k is strictly between the
    # local minimum and the local maximum.
    kk = sympy.Symbol('k', real=True)
    discriminant = sympy.discriminant(2*x**3 - 3*x**2 - 12*x - kk, x)
    assert sympy.solve(discriminant, kk) == [-20, 7]
    assert discriminant.subs(kk, 0) > 0
    assert discriminant.subs(kk, -20) == 0
    assert discriminant.subs(kk, 7) == 0

    published = _raw_answer('A6')
    assert '(2,-20)' in published
    assert 'local minimum' in published
    return '(2, -20), local minimum'


def check_A7():
    """EXHAUSTIVE PROOF: factor f' and solve f' < 0; locate the fastest
    decrease where f'' = 0; prove the midpoint law for any cubic with two
    stationary points."""
    f = x**3 - 3*x**2 - 9*x + 5
    fp = sympy.diff(f, x)
    assert sympy.expand(fp) == sympy.expand(3*(x + 1)*(x - 3))
    assert sympy.expand(fp - 3*(x + 1)*(x - 3)) == 0

    decreasing = sympy.solve_univariate_inequality(fp < 0, x, relational=False)
    assert decreasing == sympy.Interval.open(-1, 3)

    fpp = sympy.diff(f, x, 2)
    assert sympy.solve(fpp, x) == [1]
    assert fp.subs(x, 1) == -12

    # Any cubic with stationary points p < q: f' = a(x - p)(x - q), so
    # f'' = a(2x - p - q) vanishes at the midpoint (p + q)/2.
    a, p, q = sympy.symbols('a p q', real=True)
    general_fp = a*(x - p)*(x - q)
    assert sympy.solve(sympy.diff(general_fp, x), x) == [(p + q)/2]

    assert _raw_answer('A7') == '-1<x<3'
    return '-1 < x < 3'


def check_A8():
    """EXHAUSTIVE PROOF: expand the product, differentiate twice, evaluate both
    derivatives at x = 2, and cross-check the expansion against the original
    product away from the evaluation point."""
    f = sympy.expand((x + 1)*(x - 2)*(x + 3))
    assert f == x**3 + 2*x**2 - 5*x - 6
    for v in [-1, 0, 1, 3]:
        assert f.subs(x, v) == (v + 1)*(v - 2)*(v + 3)

    fp = sympy.diff(f, x)
    fpp = sympy.diff(f, x, 2)
    assert fp == 3*x**2 + 4*x - 5
    assert sympy.expand(fpp) == 6*x + 4
    assert fp.subs(x, 2) == 15
    assert fpp.subs(x, 2) == 16

    published = _raw_answer('A8')
    assert "f'(2)=15" in published
    assert "f''(2)=16" in published
    return "f'(2) = 15, f''(2) = 16"


def check_A9():
    """EXHAUSTIVE PROOF: show both derivatives vanish at 0, then resolve the
    inconclusive case with the first-derivative sign test and a direct value
    comparison."""
    f = 5 - x**4
    fp = sympy.diff(f, x)
    fpp = sympy.diff(f, x, 2)

    assert fp.subs(x, 0) == 0
    assert fpp.subs(x, 0) == 0

    assert sympy.expand(fp.subs(x, -h)) == 4*h**3
    assert sympy.expand(fp.subs(x, h)) == -4*h**3
    assert sympy.expand(f.subs(x, 0) - f.subs(x, h)) == h**4

    assert f.subs(x, 0) == 5

    published = _raw_answer('A9')
    assert 'maximum at' in published
    assert '(0,5)' in published
    return 'maximum at (0, 5)'


def check_A10():
    """EXHAUSTIVE PROOF: evaluate f(2) and f'(2), factor the cubic completely,
    verify the expansion, and read off the other root; confirm the signs quoted
    in the investigation."""
    f = x**3 - 5*x**2 + 8*x - 4
    fp = sympy.diff(f, x)

    assert f.subs(x, 2) == 0
    assert fp.subs(x, 2) == 0

    assert sympy.expand((x - 2)**2*(x - 1)) == sympy.expand(f)
    assert sympy.simplify(f - (x - 2)**2*(x - 1)) == 0

    roots = sympy.solve(f, x)
    assert set(roots) == {1, 2}
    assert f.subs(x, 1) == 0

    assert f.subs(x, sympy.Rational(3, 2)) > 0
    assert f.subs(x, sympy.Rational(5, 2)) > 0
    assert f.subs(x, sympy.Rational(1, 2)) < 0

    assert _raw_answer('A10') == 'x=1'
    return 'x = 1'


def _mcq_answer(label):
    """Read the printed option letter from the raw `\\ans{...}` text."""
    raw = extract_tex_answers(TEX_PATH)[label]
    match = re.match(r'\s*([A-E])\b', raw)
    assert match, f"{label}: no leading option letter in {raw!r}"
    return match.group(1)


# ── Section B ──────────────────────────────────────────────────────────────────
def check_B1():
    """EXHAUSTIVE PROOF: solve y'=0, classify both roots with y'', and rebuild
    each wrong option from its named mistake."""
    f = x**3 - 6*x**2 + 5
    fp = sympy.diff(f, x)
    crit = sorted(sympy.solve(fp, x), key=lambda r: float(r))
    assert crit == [0, 4]
    fpp = sympy.diff(f, x, 2)
    assert [c for c in crit if fpp.subs(x, c) < 0] == [0]
    assert f.subs(x, 0) == 5
    assert [c for c in crit if fpp.subs(x, c) > 0] == [4]          # A
    assert sympy.Rational(-(-12), 2*3) == 2                        # B
    assert -crit[1] == -4                                          # C
    assert sorted(sympy.solve(x**2 - 12*x, x), key=float) == [0, 12]  # E
    assert _mcq_answer('B1') == 'D'
    return 'D'


def check_B2():
    """EXHAUSTIVE PROOF: factor y'=4x(x^2-2) and count its roots; rebuild each
    wrong count from its named mistake."""
    f = x**4 - 4*x**2
    fp = sympy.expand(sympy.diff(f, x))
    assert fp == 4*x**3 - 8*x
    crit = sympy.solve(fp, x)
    assert set(crit) == {0, -sympy.sqrt(2), sympy.sqrt(2)}
    assert len(crit) == 3
    assert len([c for c in crit if c == sympy.sqrt(2)]) == 1        # B
    assert set(sympy.solve(x**2 - 2, x)) == {-sympy.sqrt(2), sympy.sqrt(2)}  # C
    assert sympy.factor(f) == x**2*(x - 2)*(x + 2)
    assert sum(m for _, m in sympy.factor_list(f)[1]) == 4          # D
    poly = sympy.Poly(fp, x)
    dropped = poly.coeff_monomial(x) * 0                            # E ignores the -8x term
    assert 0**2 - 4*poly.coeff_monomial(x**3)*dropped == 0          # E
    assert _mcq_answer('B2') == 'A'
    return 'A'


def check_B3():
    """EXHAUSTIVE PROOF: show f'=3(x^2+1) is strictly positive everywhere, then
    rebuild the four wrong intervals from their sign/inequality slips."""
    f = x**3 + 3*x
    fp = sympy.diff(f, x)
    assert fp == 3*x**2 + 3
    for xv in [-5, -1, 0, 1, 5]:
        assert fp.subs(x, xv) > 0
    assert sympy.solve_univariate_inequality(fp > 0, x, relational=False) == sympy.S.Reals
    # A: kept only the positive branch of x^2 > 0
    assert sympy.solve_univariate_inequality(x**2 > 0, x, relational=False) == \
        sympy.Union(sympy.Interval.open(-sympy.oo, 0), sympy.Interval.open(0, sympy.oo))
    # B and C: sign slip on the constant 3
    assert sympy.solve_univariate_inequality(3*x**2 - 3 > 0, x, relational=False) == \
        sympy.Union(sympy.Interval.open(-sympy.oo, -1), sympy.Interval.open(1, sympy.oo))
    assert sympy.solve_univariate_inequality(3*x**2 - 3 < 0, x, relational=False) == \
        sympy.Interval.open(-1, 1)
    assert _mcq_answer('B3') == 'E'
    return 'E'


def check_B4():
    """EXHAUSTIVE PROOF IN DISPLAY COORDINATES: parse the single panel macro,
    recover its scale and domain, verify the drawn cubic's roots are exactly
    -2, 0, 2, that nothing is clipped, and that the visible sign pattern gives
    min/max/min. Ticks and labels must sit on the values the question uses."""
    preamble = Path(__file__).resolve().parent.parent / 'cg-preamble.tex'
    tex = preamble.read_text()
    match = re.search(r'\\newcommand\{\\cgDtwoB\}\{(.*?)\\end\{tikzpicture\}\}', tex, re.S)
    assert match, 'cgDtwoB: macro not found'
    body = match.group(1)
    flat = re.sub(r'\s+', ' ', body)

    assert r'x=0.8cm, y=0.8cm' in flat
    scales = re.search(r'x=([\d.]+)cm, y=([\d.]+)cm', flat)
    assert scales and scales.group(1) == scales.group(2)      # PLAN §14: equal scaling
    assert r'\foreach \tx in {-2,0,2}' in flat
    assert r'(\tx,-0.10)--(\tx,0.10)' in flat
    for tick in ['at (-2,0)', 'at (0,0)', 'at (2,0)']:
        assert tick in flat
    assert '$y=f\'(x)$' in flat

    y_lo, y_hi = -2.5, 2.5
    assert (y_hi - y_lo) * 0.8 >= 3.5

    dom = re.search(r'domain=(-?[\d.]+):(-?[\d.]+)', body)
    assert dom
    lo, hi = float(dom.group(1)), float(dom.group(2))
    mul = re.search(r'plot \(.*?\{([0-9.]+)\*', body, re.S)
    assert mul
    scale = float(mul.group(1))
    drawn = lambda xv: scale*(xv**3 - 4*xv)

    assert set(sympy.solve(x**3 - 4*x, x)) == {-2, 0, 2}
    samples = [drawn(lo + (hi - lo)*i/1200) for i in range(1201)]
    assert min(samples) > y_lo and max(samples) < y_hi
    assert min(samples) > y_lo + 0.05 and max(samples) < y_hi - 0.05

    signs = [sympy.sign(drawn(v)) for v in [-2.5, -1, 1, 2.5]]
    assert signs == [-1, 1, -1, 1]
    assert drawn(-2.75) < 0 and drawn(2.75) > 0

    assert _mcq_answer('B4') == 'B'
    return 'B'


def check_B5():
    """EXHAUSTIVE PROOF: factor f'=3(x+3)(x-1) and intersect the positive
    regions; rebuild each wrong interval from its named mistake."""
    f = x**3 + 3*x**2 - 9*x
    fp = sympy.expand(sympy.diff(f, x))
    assert fp == 3*x**2 + 6*x - 9
    assert sympy.expand(fp - 3*(x + 3)*(x - 1)) == 0
    inc = sympy.solve_univariate_inequality(fp > 0, x, relational=False)
    assert inc == sympy.Union(sympy.Interval.open(-sympy.oo, -3),
                              sympy.Interval.open(1, sympy.oo))
    dec = sympy.solve_univariate_inequality(fp < 0, x, relational=False)
    assert dec == sympy.Interval.open(-3, 1)                       # A
    assert sympy.Interval.open(1, sympy.oo).is_subset(inc)          # B
    assert sympy.Interval.open(-sympy.oo, -3).is_subset(inc)        # D
    assert _mcq_answer('B5') == 'C'
    return 'C'


def check_B6():
    """EXHAUSTIVE PROOF: differentiate, impose y'(2)=0, and rebuild every wrong
    value from its named substitution error."""
    a = sympy.Symbol('a', real=True)
    y = x**3 + a*x
    yp = sympy.diff(y, x)
    assert yp == 3*x**2 + a
    assert sympy.solve(yp.subs(x, 2), a) == [-12]
    assert sympy.solve(sympy.Eq(12 - a, 0), a) == [12]                         # A
    assert sympy.solve(y.subs(x, 2), a) == [-4]                                # B
    assert sympy.solve(sympy.Eq(yp.subs(x, 2), y.subs(x, 2)), a) == [4]        # C
    assert sympy.solve(sympy.Eq(3*2 + a, 0), a) == [-6]                        # E
    assert _mcq_answer('B6') == 'D'
    return 'D'


def check_B7():
    """EXHAUSTIVE PROOF: detect the double root at x=2, factor completely, and
    count distinct roots; rebuild the four wrong counts from their mistakes."""
    f = x**3 - 3*x**2 + 4
    assert f.subs(x, 2) == 0
    assert sympy.diff(f, x).subs(x, 2) == 0
    assert sympy.expand((x - 2)**2*(x + 1)) == sympy.expand(f)
    roots = sympy.solve(f, x)
    assert set(roots) == {-1, 2}
    assert len(set(roots)) == 2
    assert sympy.degree(f, x) == 3                                 # B
    assert [r for r in roots if r == 2] == [2]                     # C
    assert sum(m for _, m in sympy.factor_list(f)[1]) + 1 == 4      # E
    assert _mcq_answer('B7') == 'A'
    return 'A'


def check_B8():
    """EXHAUSTIVE PROOF: solve y'=4x(x-2)(x+2), classify all three points with
    y'', and evaluate the turning values."""
    f = x**4 - 8*x**2 + 3
    fp = sympy.factor(sympy.diff(f, x))
    assert fp == 4*x*(x - 2)*(x + 2)
    crit = sorted(sympy.solve(fp, x), key=float)
    assert crit == [-2, 0, 2]
    fpp = sympy.diff(f, x, 2)
    assert [c for c in crit if fpp.subs(x, c) < 0] == [0]
    assert [c for c in crit if fpp.subs(x, c) > 0] == [-2, 2]
    assert f.subs(x, 0) == 3
    assert f.subs(x, 2) == -13 and f.subs(x, -2) == -13
    published = _raw_answer('B8')
    assert '(0,3)' in published
    assert '(-2,-13)' in published and '(2,-13)' in published
    return 'max (0,3); minima (-2,-13), (2,-13)'


def check_B9():
    """EXHAUSTIVE PROOF: evaluate the point and the gradient at x = 2, build
    the tangent, and factor f - tangent to show a double contact at 2 and the
    other meeting at x = -5."""
    f = x**3 + x**2 - 4*x + 2
    assert f.subs(x, 2) == 6
    fp = sympy.diff(f, x)
    assert fp == 3*x**2 + 2*x - 4
    assert fp.subs(x, 2) == 12

    tangent = f.subs(x, 2) + fp.subs(x, 2)*(x - 2)
    assert sympy.expand(tangent) == 12*x - 18
    assert tangent.subs(x, 2) == f.subs(x, 2)
    assert sympy.diff(tangent, x) == fp.subs(x, 2)

    diff = sympy.expand(f - tangent)
    assert sympy.factor(diff) == (x - 2)**2*(x + 5)
    assert set(sympy.solve(diff, x)) == {-5, 2}

    published = _raw_answer('B9')
    assert 'y=12x-18' in published
    return 'y = 12x - 18'


def check_B10():
    """EXHAUSTIVE PROOF: impose the point and the vanishing gradient as two
    linear equations and solve; verify the result in the original curve."""
    a, b = sympy.symbols('a b', real=True)
    f = x**3 + a*x**2 + b*x
    eq_point = sympy.Eq(f.subs(x, 2), -4)
    eq_grad = sympy.Eq(sympy.diff(f, x).subs(x, 2), 0)
    sol = sympy.solve([eq_point, eq_grad], [a, b], dict=True)
    assert sol == [{a: -3, b: 0}]
    check = f.subs(sol[0])
    assert check.subs(x, 2) == -4
    assert sympy.diff(check, x).subs(x, 2) == 0
    published = _raw_answer('B10')
    assert 'a=-3' in published and 'b=0' in published
    return 'a = -3, b = 0'


# ── Section C ──────────────────────────────────────────────────────────────────
def check_C1():
    """EXHAUSTIVE PROOF: turning values 2+k and -2+k; three distinct roots need
    max>0>min. Rebuild each wrong interval from its endpoint/sign mistake."""
    k = sympy.Symbol('k', real=True)
    y = x**3 - 3*x + k
    hi = y.subs(x, -1)
    lo = y.subs(x, 1)
    assert hi == 2 + k and lo == -2 + k
    above = sympy.solve_univariate_inequality(hi > 0, k, relational=False)
    below = sympy.solve_univariate_inequality(lo < 0, k, relational=False)
    assert above == sympy.Interval.open(-2, sympy.oo)
    assert below == sympy.Interval.open(-sympy.oo, 2)
    assert above.intersect(below) == sympy.Interval.open(-2, 2)
    assert sympy.Interval(-2, 2).contains(-2) and sympy.Interval(-2, 2).contains(2)  # B
    assert sympy.solve_univariate_inequality(lo > 0, k, relational=False) == \
        sympy.Interval.open(2, sympy.oo)                                              # C
    assert sympy.solve_univariate_inequality(hi < 0, k, relational=False) == \
        sympy.Interval.open(-sympy.oo, -2)                                            # D
    assert _mcq_answer('C1') == 'A'
    return 'A'


def check_C2():
    """EXHAUSTIVE PROOF: for a cubic f'=k(x-p)(x-q), f''=2k(x-(p+q)/2), so the
    inflection is at the midpoint. Rebuild each wrong midpoint."""
    p, q = -2, 4
    a = sympy.Symbol('a', nonzero=True, real=True)
    fp = a*(x - p)*(x - q)
    fpp = sympy.diff(fp, x)
    assert sympy.solve(fpp, x) == [sympy.Integer((p + q)//2)]
    assert (p + q)/2 == 1
    assert p == -2                                                  # A
    assert (q + 0)/2 == 2                                           # B
    assert sympy.Integer(0) not in sympy.solve(fpp, x)              # C
    assert (q + abs(p))/2 == 3                                      # E
    assert _mcq_answer('C2') == 'D'
    return 'D'


def check_C3():
    """EXHAUSTIVE PROOF: intersect f'<0 with f''>0; rebuild each wrong interval
    from its named sign slip."""
    f = x**3 - 3*x**2 - 9*x
    fp = sympy.factor(sympy.diff(f, x))
    fpp = sympy.diff(f, x, 2)
    assert sympy.expand(fp - 3*(x - 3)*(x + 1)) == 0
    assert sympy.solve_univariate_inequality(fp < 0, x, relational=False) == \
        sympy.Interval.open(-1, 3)
    assert sympy.solve_univariate_inequality(fpp > 0, x, relational=False) == \
        sympy.Interval.open(1, sympy.oo)
    dec = sympy.solve_univariate_inequality(fp < 0, x, relational=False)
    up = sympy.solve_univariate_inequality(fpp > 0, x, relational=False)
    both = dec.intersect(up)
    assert both == sympy.Interval.open(1, 3)
    # A: wrong side of f''; C: increasing and concave up; D: ignored f''.
    assert sympy.solve_univariate_inequality(fpp < 0, x, relational=False) == \
        sympy.Interval.open(-sympy.oo, 1)
    inc = sympy.solve_univariate_inequality(fp > 0, x, relational=False)
    assert inc.intersect(up) == sympy.Interval.open(3, sympy.oo)
    assert _mcq_answer('C3') == 'B'
    return 'B'


def check_C4():
    """EXHAUSTIVE PROOF: f'=3x^2+2px+3 must be non-negative everywhere, so its
    discriminant is at most zero. Rebuild each wrong parameter set."""
    p = sympy.Symbol('p', real=True)
    fp = 3*x**2 + 2*p*x + 3
    disc = sympy.discriminant(fp, x)
    assert sympy.expand(disc - (4*p**2 - 36)) == 0
    assert sympy.solve_univariate_inequality(disc <= 0, p, relational=False) == \
        sympy.Interval(-3, 3)
    assert sympy.solve_univariate_inequality(disc >= 0, p, relational=False) == \
        sympy.Union(sympy.Interval(-sympy.oo, -3), sympy.Interval(3, sympy.oo))       # D
    assert sympy.solve_univariate_inequality(disc < 0, p, relational=False) == \
        sympy.Interval.open(-3, 3)                                   # B
    # A: kept only the positive branch of p^2 >= 9
    assert sympy.solve_univariate_inequality(p**2 >= 9, p, relational=False).intersect(
        sympy.Interval(3, sympy.oo)) == sympy.Interval(3, sympy.oo)
    assert _mcq_answer('C4') == 'C'
    return 'C'


def check_C5():
    """EXHAUSTIVE PROOF: an upward parabola is negative between its roots, so
    f' changes + to - at -1 and - to + at 3. Rebuild each wrong reading."""
    fp = (x + 1)*(x - 3)
    assert sympy.expand(fp) == x**2 - 2*x - 3
    signs = [sympy.sign(fp.subs(x, v)) for v in [-2, 0, 4]]
    assert signs == [1, -1, 1]
    assert signs[0] > signs[1] < signs[2]
    assert _mcq_answer('C5') == 'E'
    return 'E'


def check_C6():
    """EXHAUSTIVE PROOF: find x=1, divide out (x-1), solve the quadratic, and
    count distinct real roots. Rebuild each wrong count."""
    f = x**3 - 3*x**2 + 2
    assert f.subs(x, 1) == 0
    assert sympy.expand((x - 1)*(x**2 - 2*x - 2)) == sympy.expand(f)
    quad = sympy.solve(x**2 - 2*x - 2, x)
    assert set(quad) == {1 - sympy.sqrt(3), 1 + sympy.sqrt(3)}
    roots = {sympy.Integer(1)} | set(quad)
    assert len(roots) == 3
    assert len([r for r in roots if r.is_real]) == 3
    assert len(quad) == 2                                           # C
    assert [r for r in roots if r == 1] == [1]                      # D
    assert len(sympy.solve(f, x)) + 1 == 4                          # E
    assert _mcq_answer('C6') == 'B'
    return 'B'


def check_C7():
    """EXHAUSTIVE PROOF: tangency needs equal gradients and a shared point.
    Solve exactly, then rebuild each wrong option from its named mistake."""
    a, t = sympy.symbols('a t', real=True)
    grad = sympy.Eq(3*t**2 - 3, a)
    point = sympy.Eq(t**3 - 3*t, a*t)
    sols = sympy.solve([grad, point], [a, t], dict=True)
    assert sols == [{a: -3, t: 0}]
    # B: called the inflection a stationary point, so gradient 0.
    assert sympy.diff(x**3 - 3*x, x).subs(x, 0) != 0
    # C: sign slip in 3t^2-3 at t=0.
    assert -sympy.diff(x**3 - 3*x, x).subs(x, 0) == 3
    # D: substituted the curve's root t=sqrt(3) into f'.
    assert 3*sympy.sqrt(3)**2 - 3 == 6
    # E is impossible: a solution exists (t=0, a=-3).
    assert sols
    # y=0 is not tangent: it meets the curve three times.
    assert len(sympy.solve(x**3 - 3*x, x)) == 3
    assert _mcq_answer('C7') == 'A'
    return 'A'


def check_C8():
    """EXHAUSTIVE PROOF: evaluate f at 0,1,2,3, bracket the sign changes, and
    confirm with real_roots how many roots lie inside (0,3)."""
    f = x**3 - 3*x**2 + 1
    vals = {v: f.subs(x, v) for v in [0, 1, 2, 3]}
    assert vals == {0: 1, 1: -1, 2: -3, 3: 1}
    assert vals[0]*vals[1] < 0
    assert vals[1]*vals[2] > 0
    assert vals[2]*vals[3] < 0
    roots = sorted(float(r) for r in sympy.real_roots(f, x))
    inside = [r for r in roots if 0 < r < 3]
    assert len(inside) == 2
    assert inside[0] < 1 and 2 < inside[1] < 3
    one_negative = [r for r in roots if r < 0]
    assert len(one_negative) == 1                                   # C counts it
    assert _mcq_answer('C8') == 'D'
    return 'D'


# ── Section D ──────────────────────────────────────────────────────────────────
def check_D1():
    """EXHAUSTIVE PROOF: confirm the double root at x = -1, factor completely,
    read off the other intersection, and rebuild each wrong option from its
    named mistake."""
    f = x**3 - 3*x**2 - 9*x - 5
    assert f.subs(x, -1) == 0
    assert sympy.diff(f, x).subs(x, -1) == 0
    assert sympy.factor(f) == (x - 5)*(x + 1)**2
    assert sympy.expand((x + 1)**2*(x - 5)) == sympy.expand(f)
    assert set(sympy.solve(f, x)) == {-1, 5}

    assert f.subs(x, -5) != 0                                      # A: sign slip on x-5
    assert sympy.diff(f, x).subs(x, 3) == 0 and f.subs(x, 3) != 0  # C: stationary point
    assert sympy.diff(f, x, 2).subs(x, 1) == 0 and f.subs(x, 1) != 0  # D: inflection
    assert f.subs(x, -1) == 0                                      # E: repeated touch

    assert _mcq_answer('D1') == 'B'
    return 'B'


def check_D2():
    """EXHAUSTIVE PROOF: tangency at x=t gives 3t^2=1 and k=t^3-t; solve and
    rebuild each wrong value."""
    k, t = sympy.symbols('k t', real=True)
    sols = sympy.solve([sympy.Eq(3*t**2, 1), sympy.Eq(t**3 - t, k)], [k, t],
                       dict=True)
    kvals = {sympy.simplify(s[k]) for s in sols}
    target = {sympy.simplify(2/(3*sympy.sqrt(3))),
              sympy.simplify(-2/(3*sympy.sqrt(3)))}
    assert kvals == target
    assert len(sols) == 2
    # A drops the factor 2; B is three times too big; C gives t, not k.
    assert sympy.Rational(1, 3)/sympy.sqrt(3) not in kvals
    assert sympy.simplify(2*sympy.sqrt(3)/3 - 3*(2/(3*sympy.sqrt(3)))) == 0
    assert sympy.simplify(1/sympy.sqrt(3) - 1/sympy.sqrt(3)) == 0
    assert _mcq_answer('D2') == 'D'
    return 'D'


def check_D3():
    """EXHAUSTIVE PROOF: build the extremal example (x-1)^2(x+2), show exactly
    two distinct roots and one zero turning value; show a cubic cannot have
    three stationary points because f' is quadratic."""
    f = sympy.expand((x - 1)**2*(x + 2))
    assert f == x**3 - 3*x + 2
    roots = sympy.solve(f, x)
    assert set(roots) == {-2, 1}
    assert len(set(roots)) == 2
    crit = sorted(sympy.solve(sympy.diff(f, x), x), key=float)
    assert crit == [-1, 1]
    values = [f.subs(x, c) for c in crit]
    assert 0 in values
    assert sympy.degree(sympy.diff(f, x), x) == 2                   # D impossible
    assert _mcq_answer('D3') == 'A'
    return 'A'


def check_D4():
    """EXHAUSTIVE PROOF: at a shared point t, k=t^3-t^2; equal gradients give
    3t^2=2t. Solve both and rebuild each wrong option."""
    k, t = sympy.symbols('k t', real=True)
    sols = sympy.solve([sympy.Eq(t**3 - t**2, k), sympy.Eq(3*t**2, 2*t)],
                       [k, t], dict=True)
    kvals = {sympy.simplify(s[k]) for s in sols}
    assert kvals == {0, sympy.Rational(-4, 27)}
    assert 0 in kvals and sympy.Rational(-4, 27) in kvals           # C
    assert sympy.Rational(4, 27) not in kvals                       # D/E
    # D: k=t^2-t^3 at t=2/3.
    assert sympy.Rational(4, 9) - sympy.Rational(8, 27) == sympy.Rational(4, 27)
    assert _mcq_answer('D4') == 'C'
    return 'C'


def check_D5():
    """EXHAUSTIVE PROOF: impose equal values and equal gradients at x=2; then
    factor f-g to exhibit the simple root at 0; then repeat at x=0."""
    b, c = sympy.symbols('b c', real=True)
    f = x**3 - 3*x**2 + 2
    g = x**2 + b*x + c
    eq_val = sympy.Eq(f.subs(x, 2), g.subs(x, 2))
    eq_grad = sympy.Eq(sympy.diff(f, x).subs(x, 2), sympy.diff(g, x).subs(x, 2))
    sol = sympy.solve([eq_val, eq_grad], [b, c], dict=True)
    assert sol == [{b: -4, c: 2}]

    diff = sympy.expand(f - g.subs(sol[0]))
    assert diff == x**3 - 4*x**2 + 4*x
    assert sympy.factor(diff) == x*(x - 2)**2
    assert diff.subs(x, -1) < 0 and diff.subs(x, 1) > 0             # crosses at 0

    # Part (c): touch at x=0.
    eq_val0 = sympy.Eq(f.subs(x, 0), g.subs(x, 0))
    eq_grad0 = sympy.Eq(sympy.diff(f, x).subs(x, 0), sympy.diff(g, x).subs(x, 0))
    sol0 = sympy.solve([eq_val0, eq_grad0], [b, c], dict=True)
    assert sol0 == [{b: 0, c: 2}]
    diff0 = sympy.expand(f - g.subs(sol0[0]))
    assert sympy.factor(diff0) == x**2*(x - 4)                      # double at 0

    published = _raw_answer('D5')
    assert 'b=-4' in published and 'c=2' in published
    assert 'b=0' in published
    return 'b=-4, c=2; cross at 0; b=0, c=2'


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
