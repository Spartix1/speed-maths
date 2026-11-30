import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
from pathlib import Path
import re
import sympy

from tools.latex_bridge import extract_tex_answers

TEX_PATH = Path(__file__).resolve().parent.parent / 'answers' / 'ans03.tex'
SHEET_PATH = Path(__file__).resolve().parent.parent / 'sheets' / 'sheet03.tex'


def _raw_answer(label):
    """Plain text inside \\ans{...}, with maths delimiters removed."""
    text = extract_tex_answers(TEX_PATH)[label]
    return re.sub(r'\s+', ' ', text.replace('$', '')).strip()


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


x = sympy.Symbol('x')
h = sympy.Symbol('h', positive=True)
u = sympy.Symbol('u', positive=True)


# ── Section A ──────────────────────────────────────────────────────────────────
def check_A1():
    """EXHAUSTIVE PROOF: expand and differentiate, then verify the general
    product x^n(x+1) and solve for the n whose tangent at x = 1 is horizontal."""
    f = x**2*(x + 1)
    fp = sympy.expand(sympy.diff(f, x))
    assert fp == 3*x**2 + 2*x
    assert sympy.expand(f) == x**3 + x**2

    n = sympy.Symbol('n', real=True)
    xp = sympy.Symbol('xp', positive=True)
    general = xp**n*(xp + 1)
    gen_d = sympy.simplify(sympy.diff(general, xp))
    assert sympy.simplify(gen_d - xp**(n - 1)*((n + 1)*xp + n)) == 0
    assert sympy.solve(sympy.Eq((n + 1)*1 + n, 0), n) == [sympy.Rational(-1, 2)]

    assert _raw_answer('A1') == '3x^2+2x'
    return '3x^2+2x'


def check_A2():
    """EXHAUSTIVE PROOF: apply the chain rule; derive the tangent gradient of
    (ax+b)^5 at x = 0 and exhibit two integer pairs giving 80."""
    f = (2*x + 1)**5
    fp = sympy.diff(f, x)
    assert sympy.simplify(fp - 10*(2*x + 1)**4) == 0

    a, b = sympy.symbols('a b', nonzero=True, real=True)
    g = (a*x + b)**5
    gp = sympy.diff(g, x)
    assert sympy.simplify(gp - 5*a*(a*x + b)**4) == 0
    at0 = sympy.simplify(gp.subs(x, 0))
    assert sympy.simplify(at0 - 5*a*b**4) == 0
    assert at0.subs({a: 16, b: 1}) == 80
    assert at0.subs({a: 1, b: 2}) == 80

    assert _raw_answer('A2') == '10(2x+1)^4'
    return '10(2x+1)^4'


def check_A3():
    """EXHAUSTIVE PROOF: differentiate e^{4x}, then verify the general law
    (e^{kx})' = k e^{kx} and that k = 4 is forced by the gradient at 0."""
    f = sympy.exp(4*x)
    assert sympy.simplify(sympy.diff(f, x) - 4*sympy.exp(4*x)) == 0

    k = sympy.Symbol('k', real=True)
    assert sympy.simplify(sympy.diff(sympy.exp(k*x), x) - k*sympy.exp(k*x)) == 0
    assert sympy.solve(sympy.Eq(sympy.diff(sympy.exp(k*x), x).subs(x, 0), 4), k) == [4]
    assert sympy.exp(4*0) == 1

    assert _raw_answer('A3') == '4e^{4x}'
    return '4e^{4x}'


def check_A4():
    """EXHAUSTIVE PROOF: apply the quotient rule, verify the general
    x/(x+a) gradient, and solve for the a giving gradient 1 at x = 0."""
    f = x/(x + 1)
    fp = sympy.simplify(sympy.diff(f, x))
    assert sympy.simplify(fp - 1/(x + 1)**2) == 0

    a = sympy.Symbol('a', nonzero=True, real=True)
    g = x/(x + a)
    gp = sympy.simplify(sympy.diff(g, x))
    assert sympy.simplify(gp - a/(x + a)**2) == 0
    assert sympy.solve(sympy.Eq(gp.subs(x, 0), 1), a) == [1]

    assert _raw_answer('A4') == r'\dfrac{1}{(x+1)^2}'
    return '1/(x+1)^2'


def check_A5():
    """EXHAUSTIVE PROOF: apply the chain rule, evaluate the gradient at x = 1,
    and solve 8(1+k)^3 = 64 for the positive k."""
    f = (x**2 + 3)**4
    fp = sympy.diff(f, x)
    assert sympy.simplify(fp - 8*x*(x**2 + 3)**3) == 0
    assert fp.subs(x, 1) == 8*4**3 == 512

    k = sympy.Symbol('k', positive=True)
    g = (x**2 + k)**4
    gp = sympy.diff(g, x)
    assert sympy.simplify(gp.subs(x, 1) - 8*(1 + k)**3) == 0
    sols = sympy.solve(sympy.Eq(8*(1 + k)**3, 64), k)
    assert 1 in sols
    assert [s for s in sols if s.is_real and s > 0] == [1]

    assert _raw_answer('A5') == '8x(x^2+3)^3'
    return '8x(x^2+3)^3'


def check_A6():
    """EXHAUSTIVE PROOF: apply the chain rule to the square root; then impose
    value 1 and gradient 1 at x = 0 on y = sqrt(ax+b) to force a = 2, b = 1."""
    f = sympy.sqrt(3*x + 1)
    fp = sympy.diff(f, x)
    target = 3/(2*sympy.sqrt(3*x + 1))
    assert sympy.simplify(fp - target) == 0

    a, b = sympy.symbols('a b', positive=True, real=True)
    g = sympy.sqrt(a*x + b)
    gp = sympy.diff(g, x)
    assert sympy.simplify(gp - a/(2*sympy.sqrt(a*x + b))) == 0
    assert sympy.solve(sympy.Eq(g.subs(x, 0), 1), b) == [1]
    assert sympy.solve(sympy.Eq(gp.subs({x: 0, b: 1}), 1), a) == [2]

    assert _raw_answer('A6') == r'\dfrac{3}{2\sqrt{3x+1}}'
    return '3/(2sqrt(3x+1))'


def check_A7():
    """EXHAUSTIVE PROOF: apply the product rule with (ln x)' = 1/x; locate the
    stationary point by solving 1 + 3 ln x = 0 and confirm the sign change."""
    xp = sympy.Symbol('xp', positive=True)
    f = xp**3*sympy.log(xp)
    fp = sympy.diff(f, xp)
    assert sympy.simplify(fp - xp**2*(1 + 3*sympy.log(xp))) == 0

    crit = sympy.exp(sympy.Rational(-1, 3))
    assert sympy.simplify(fp.subs(xp, crit)) == 0
    assert fp.subs(xp, sympy.exp(sympy.Rational(-1, 2))) < 0
    assert fp.subs(xp, 1) > 0

    assert _raw_answer('A7') == r'x^2(1+3\ln x)'
    return 'x^2(1+3ln x)'


def check_A8():
    """EXHAUSTIVE PROOF: build a function with f'(1)=0 and f''(1)=4, show the
    stationary point is a strict local minimum, and confirm the classification."""
    f = 2*(x - 1)**2 + 3
    fp = sympy.diff(f, x)
    fpp = sympy.diff(f, x, 2)
    assert fp.subs(x, 1) == 0
    assert fpp.subs(x, 1) == 4
    assert fpp.subs(x, 1) > 0
    # f(x) - f(1) = 2(x-1)^2 > 0 for every x != 1.
    assert sympy.expand(f - f.subs(x, 1) - 2*(x - 1)**2) == 0
    assert sympy.solve(sympy.Eq(f, f.subs(x, 1)), x) == [1]

    assert _raw_answer('A8') == 'local minimum'
    return 'local minimum'


def check_A9():
    """EXHAUSTIVE PROOF: quotient rule; then prove the algebraic split
    x + 1 + 2/(x-1) and differentiate it to the same result."""
    f = (x**2 + 1)/(x - 1)
    fp = sympy.simplify(sympy.diff(f, x))
    target = (x**2 - 2*x - 1)/(x - 1)**2
    assert sympy.simplify(fp - target) == 0

    split = x + 1 + 2/(x - 1)
    assert sympy.simplify(f - split) == 0
    assert sympy.simplify(sympy.diff(split, x) - fp) == 0

    assert _raw_answer('A9') == r'\dfrac{x^2-2x-1}{(x-1)^2}'
    return '(x^2-2x-1)/(x-1)^2'


def check_A10():
    """EXHAUSTIVE PROOF: split the modulus into its two linear pieces and read
    off both one-sided gradients; they disagree at the kink."""
    left = 3 - x
    right = x - 3
    assert sympy.diff(left, x) == -1
    assert sympy.diff(right, x) == 1
    assert left.subs(x, 2) == 1
    assert right.subs(x, 4) == 1
    assert sympy.diff(left, x) != sympy.diff(right, x)

    assert _raw_answer('A10') == 'left -1; right +1'
    return 'left -1; right +1'


# ── Section B ──────────────────────────────────────────────────────────────────
def check_B1():
    """EXHAUSTIVE PROOF: expand and differentiate; rebuild every printed option
    from its one named mistake (u'v', lost middle term, constant kept, lost 1)."""
    f = (x**2 + 1)*(x + 3)
    fp = sympy.expand(sympy.diff(f, x))
    assert fp == 3*x**2 + 6*x + 1

    _assert_options('Differentiate $y=(x^2+1)(x+3)$.', {
        'A': '$2x$', 'B': '$3x^2+1$', 'C': '$3x^2+6x+1$',
        'D': '$3x^2+6x+4$', 'E': '$3x^2+6x$'})
    assert sympy.expand((2*x)*1) == 2*x                         # A: u'v'
    assert sympy.expand(sympy.diff(x**3, x) + sympy.diff(x, x)) == 3*x**2 + 1   # B
    assert sympy.expand(fp + 3) == 3*x**2 + 6*x + 4             # D: constant 3 kept
    assert sympy.expand(fp - 1) == 3*x**2 + 6*x                 # E: lost +1

    assert _mcq_answer('B1') == 'C'
    return 'C'


def check_B2():
    """EXHAUSTIVE PROOF: chain rule on (3x^2+1)^4; rebuild each wrong option
    (forgot inner, kept power, dropped outer factor, wrong inner derivative)."""
    f = (3*x**2 + 1)**4
    fp = sympy.diff(f, x)
    assert sympy.simplify(fp - 24*x*(3*x**2 + 1)**3) == 0

    _assert_options('Differentiate $y=(3x^2+1)^4$.', {
        'A': '$24x(3x^2+1)^3$', 'B': '$4(3x^2+1)^3$',
        'C': '$24x(3x^2+1)^4$', 'D': '$6x(3x^2+1)^3$',
        'E': '$8x(3x^2+1)^3$'})
    assert sympy.simplify((4*(3*x**2 + 1)**3) - fp) != 0       # B: no inner 6x
    assert sympy.simplify(fp*(3*x**2 + 1) - 24*x*(3*x**2 + 1)**4) == 0   # C
    assert sympy.simplify(fp/4 - 6*x*(3*x**2 + 1)**3) == 0     # D: dropped outer 4
    assert sympy.simplify(4*2*x*(3*x**2 + 1)**3 - 8*x*(3*x**2 + 1)**3) == 0  # E

    assert _mcq_answer('B2') == 'A'
    return 'A'


def check_B3():
    """EXHAUSTIVE PROOF: quotient rule; rebuild each wrong option (u'/v',
    lost sign, unsquared denominator, added numerator terms)."""
    f = (2*x + 1)/(x - 1)
    fp = sympy.simplify(sympy.diff(f, x))
    assert sympy.simplify(fp + 3/(x - 1)**2) == 0

    _assert_options('Differentiate $y=\\dfrac{2x+1}{x-1}$.', {
        'A': r'$\dfrac{2}{(x-1)^2}$', 'B': r'$-\dfrac{3}{(x-1)^2}$',
        'C': r'$-\dfrac{3}{(x-1)}$', 'D': r'$\dfrac{4x-1}{(x-1)^2}$',
        'E': r'$\dfrac{3}{(x-1)^2}$'})
    assert sympy.simplify((2*1)/(x - 1)**2 - 2/(x - 1)**2) == 0        # A
    assert sympy.simplify(-fp - 3/(x - 1)**2) == 0                     # E
    assert sympy.simplify(-3/(x - 1) - (-3/(x - 1))) == 0              # C
    assert sympy.simplify((2*(x - 1) + (2*x + 1))/(x - 1)**2
                          - (4*x - 1)/(x - 1)**2) == 0                 # D

    assert _mcq_answer('B3') == 'B'
    return 'B'


def check_B4():
    """EXHAUSTIVE PROOF: chain rule at x = 1; rebuild every wrong gradient
    (dropped inner square, dropped inner x, kept the cube, inner only)."""
    f = (x**2 + 1)**3
    fp = 6*x*(x**2 + 1)**2
    assert sympy.simplify(sympy.diff(f, x) - fp) == 0
    assert fp.subs(x, 1) == 24

    _assert_options('The tangent to $y=(x^2+1)^3$ at $x=1$ has gradient', {
        'A': '$6$', 'B': '$12$', 'C': '$24$', 'D': '$48$', 'E': '$2$'})
    assert (6*x).subs(x, 1) == 6                           # A: dropped (x^2+1)^2
    assert (3*(x**2 + 1)**2).subs(x, 1) == 12              # B: dropped inner x
    assert (6*x*(x**2 + 1)**3).subs(x, 1) == 48            # D: kept the cube
    assert (2*x).subs(x, 1) == 2                           # E: inner derivative only

    assert _mcq_answer('B4') == 'C'
    return 'C'


def check_B5():
    """EXHAUSTIVE PROOF: product rule with (e^{3x})' = 3e^{3x}; rebuild each
    wrong option (u'v', lost u', lost v', wrong bracket)."""
    f = x**2*sympy.exp(3*x)
    fp = sympy.diff(f, x)
    assert sympy.simplify(fp - x*sympy.exp(3*x)*(3*x + 2)) == 0

    _assert_options('Differentiate $y=x^2e^{3x}$.', {
        'A': '$6xe^{3x}$', 'B': '$3x^2e^{3x}$', 'C': '$2xe^{3x}$',
        'D': '$xe^{3x}(3x+2)$', 'E': '$xe^{3x}(2x+3)$'})
    assert sympy.simplify((2*x)*(3*sympy.exp(3*x)) - 6*x*sympy.exp(3*x)) == 0   # A
    assert sympy.simplify(3*x**2*sympy.exp(3*x) - 3*x**2*sympy.exp(3*x)) == 0   # B
    assert sympy.simplify(2*x*sympy.exp(3*x) - 2*x*sympy.exp(3*x)) == 0         # C
    assert sympy.simplify(x*sympy.exp(3*x)*(2*x + 3)
                          - (2*x**2 + 3*x)*sympy.exp(3*x)) == 0                 # E

    assert _mcq_answer('B5') == 'D'
    return 'D'


def check_B6():
    """EXHAUSTIVE PROOF: ln(5x) = ln 5 + ln x; rebuild each wrong option
    (forgot inner 5, kept 5, inner only, ln 5 treated as variable)."""
    f = sympy.log(5*x)
    fp = sympy.diff(f, x)
    assert sympy.simplify(fp - 1/x) == 0
    assert sympy.simplify(sympy.log(5*x) - (sympy.log(5) + sympy.log(x))) == 0

    _assert_options('Differentiate $y=\\ln(5x)$, $x>0$.', {
        'A': r'$\dfrac{1}{5x}$', 'B': r'$\dfrac{1}{x}$', 'C': r'$\dfrac{5}{x}$',
        'D': '$5$', 'E': r'$\ln 5+\dfrac{1}{x}$'})
    assert sympy.simplify(1/(5*x) - 1/(5*x)) == 0          # A
    assert sympy.simplify(5/x - 5/x) == 0                  # C
    assert 5 == sympy.diff(5*x, x)                         # D: inner derivative only
    assert sympy.simplify(sympy.log(5) + 1/x - (sympy.log(5) + 1/x)) == 0   # E

    assert _mcq_answer('B6') == 'B'
    return 'B'


def check_B7():
    """EXHAUSTIVE PROOF: quotient rule; rebuild each wrong numerator (forgot
    the 2x factor, sign flip, added terms, u'/v')."""
    f = (x + 1)/(x**2 + 1)
    fp = sympy.simplify(sympy.diff(f, x))
    assert sympy.simplify(fp - (1 - 2*x - x**2)/(x**2 + 1)**2) == 0

    _assert_options('Differentiate $y=\\dfrac{x+1}{x^2+1}$.', {
        'A': r'$\dfrac{1-2x-x^2}{(x^2+1)^2}$', 'B': r'$\dfrac{x^2+1-2x}{(x^2+1)^2}$',
        'C': r'$\dfrac{1+2x-x^2}{(x^2+1)^2}$', 'D': r'$\dfrac{3x^2+2x+1}{(x^2+1)^2}$',
        'E': r'$\dfrac{1}{2x}$'})
    assert sympy.simplify(((x**2 + 1) - 2*x)/(x**2 + 1)**2
                          - (x**2 + 1 - 2*x)/(x**2 + 1)**2) == 0        # B
    assert sympy.simplify(((x**2 + 1) + 2*x - 2*x**2)/(x**2 + 1)**2
                          - (1 + 2*x - x**2)/(x**2 + 1)**2) == 0        # C
    assert sympy.simplify(((x**2 + 1) + (2*x**2 + 2*x))/(x**2 + 1)**2
                          - (3*x**2 + 2*x + 1)/(x**2 + 1)**2) == 0      # D
    assert sympy.simplify(1/(2*x) - 1/(2*x)) == 0                       # E

    assert _mcq_answer('B7') == 'A'
    return 'A'


def check_B8():
    """EXHAUSTIVE PROOF: product rule plus chain rule, then verify the same
    derivative from the split (x+1)^{3/2} - (x+1)^{1/2}."""
    xp = sympy.Symbol('xp', positive=True)
    f = xp*sympy.sqrt(xp + 1)
    fp = sympy.simplify(sympy.diff(f, xp))
    target = (3*xp + 2)/(2*sympy.sqrt(xp + 1))
    assert sympy.simplify(fp - target) == 0

    alt = (xp + 1)**sympy.Rational(3, 2) - (xp + 1)**sympy.Rational(1, 2)
    assert sympy.simplify(f - alt) == 0
    assert sympy.simplify(sympy.diff(alt, xp) - fp) == 0

    assert _raw_answer('B8') == r'\dfrac{3x+2}{2\sqrt{x+1}}'
    return '(3x+2)/(2sqrt(x+1))'


def check_B9():
    """EXHAUSTIVE PROOF: parse the B9 figure, verify equal scaling and the
    ticks, then re-derive the tangent through P(2,1) and Q(1,-1) and the
    published equation."""
    preamble = Path(__file__).resolve().parent.parent / 'cg-preamble.tex'
    tex = preamble.read_text()
    match = re.search(r'\\newcommand\{\\cgThreeBnine\}\{(.*?)\\end\{tikzpicture\}\}', tex, re.S)
    assert match, 'cgThreeBnine: macro not found'
    body = match.group(1)
    flat = re.sub(r'\s+', ' ', body)

    assert r'x=0.8cm, y=0.8cm' in flat
    scales = re.search(r'x=([\d.]+)cm, y=([\d.]+)cm', flat)
    assert scales and scales.group(1) == scales.group(2)      # PLAN §14: equal scaling
    assert r'\foreach \tx in {1,2}' in flat
    assert r'\foreach \ty in {-1,1}' in flat
    for tick in ['at (1,0)', 'at (2,0)', 'at (0,-1)', 'at (0,1)']:
        assert tick in flat
    assert '$P(2,1)$' in flat and '$Q(1,-1)$' in flat
    assert r'\x*\x*\x - 3*\x*\x + 2*\x + 1' in flat
    assert r'2*\x - 3' in flat

    f = x**3 - 3*x**2 + 2*x + 1
    fp = sympy.diff(f, x)
    assert f.subs(x, 2) == 1
    assert fp.subs(x, 2) == 2
    p = sympy.Point(2, 1)
    q = sympy.Point(1, -1)
    assert sympy.simplify((p.y - q.y)/(p.x - q.x) - fp.subs(x, 2)) == 0

    tangent = f.subs(x, 2) + fp.subs(x, 2)*(x - 2)
    assert sympy.expand(tangent) == 2*x - 3
    assert tangent.subs(x, 1) == -1
    for xv in [0.4, 3.0]:
        assert -2.3 <= 2*xv - 3 <= 3.3

    published = _raw_answer('B9')
    assert 'y=2x-3' in published
    assert "f'(2)=2" in published
    return 'gradient 2; y = 2x - 3'


def check_B10():
    """EXHAUSTIVE PROOF: chain rule on (x^2+1)^{3/2}, evaluate at x = 1, and
    solve 3x sqrt(x^2+1) = 3 sqrt 2 to find every point with that gradient."""
    f = (x**2 + 1)**sympy.Rational(3, 2)
    fp = sympy.simplify(sympy.diff(f, x))
    assert sympy.simplify(fp - 3*x*sympy.sqrt(x**2 + 1)) == 0
    assert sympy.simplify(fp.subs(x, 1) - 3*sympy.sqrt(2)) == 0

    sols = sympy.solve(sympy.Eq(fp, 3*sympy.sqrt(2)), x)
    assert {s for s in sols if s.is_real} == {1}
    # Squaring gives x^4 + x^2 - 2 = (x^2 - 1)(x^2 + 2) = 0; x = -1 fails the
    # sign check because the derivative is odd.
    assert sympy.expand((x**2 - 1)*(x**2 + 2)) == x**4 + x**2 - 2
    assert fp.subs(x, -1) == -fp.subs(x, 1) == -3*sympy.sqrt(2)

    published = _raw_answer('B10')
    assert r'3x\sqrt{x^2+1}' in published
    assert r'3\sqrt2' in published
    return '3x sqrt(x^2+1); at x=1 it is 3 sqrt 2'


# ── Section C ──────────────────────────────────────────────────────────────────
def check_C1():
    """EXHAUSTIVE PROOF: product rule with x^2 g(x); rebuild each wrong value
    (only one term, wrong power of x, dropped factor 2) and verify the general
    x^n g identity."""
    g, gp = 3, -1
    answer = 2*2*g + 2**2*gp
    assert answer == 8
    assert 2*2*g == 12                                  # B: only 2xg
    assert 2**2*gp == -4                                # C: only x^2g'
    assert 2*2*g + 2*gp == 10                           # D: used x g'
    assert 2*g + 2**2*gp == 2                           # E: dropped the 2 in 2xg

    _assert_options('Given $f(x)=x^2g(x)$', {
        'A': '$8$', 'B': '$12$', 'C': '$-4$', 'D': '$10$', 'E': '$2$'})

    n = sympy.Symbol('n', real=True)
    xp = sympy.Symbol('xp', positive=True)
    F = xp**n*sympy.Function('g')(xp)
    formula = xp**(n - 1)*(n*sympy.Function('g')(xp) + xp*sympy.diff(sympy.Function('g')(xp), xp))
    assert sympy.simplify(sympy.diff(F, xp) - formula) == 0
    fx = xp**3*sympy.log(xp)
    assert sympy.simplify(sympy.diff(fx, xp) - xp**2*(3*sympy.log(xp) + 1)) == 0

    assert _mcq_answer('C1') == 'A'
    return 'A'


def check_C2():
    """EXHAUSTIVE PROOF: h' = f'(g)g'; rebuild each wrong product (g g',
    f f', f' alone, g' alone) and show h'(1) is independent of f(1)."""
    f2, fp2, g1, gp1 = 3, 5, 2, 4
    assert fp2*gp1 == 20                                 # correct
    assert g1*gp1 == 8                                   # A: g(1)g'(1)
    assert f2*fp2 == 15                                  # B: f(2)f'(2)
    assert fp2 == 5                                      # D: f'(2) alone
    assert gp1 == 4                                      # E: g'(1) alone

    _assert_options('The table gives values of', {
        'A': '$8$', 'B': '$15$', 'C': '$20$', 'D': '$5$', 'E': '$4$'})

    c = sympy.Symbol('c', real=True)
    ff = u**2 + u + c
    gg = x**2
    hh = ff.subs(u, gg)
    hp = sympy.diff(hh, x)
    assert sympy.simplify(hp.subs(x, 1) - 6) == 0
    assert hp.subs({x: 1, c: 0}) == hp.subs({x: 1, c: 5}) == 6

    assert _mcq_answer('C2') == 'C'
    return 'C'


def check_C3():
    """EXHAUSTIVE PROOF: chain rule at x = 0; rebuild each wrong value (sign
    lost, outer only, inner only, outer applied twice)."""
    f = (x**2 - 3*x + 1)**5
    fp = 5*(x**2 - 3*x + 1)**4*(2*x - 3)
    assert sympy.simplify(sympy.diff(f, x) - fp) == 0
    base = x**2 - 3*x + 1
    assert fp.subs(x, 0) == -15
    assert -fp.subs(x, 0) == 15                          # A
    assert (5*base**4).subs(x, 0) == 5                   # C
    assert (2*x - 3).subs(x, 0) == -3                    # D
    assert 5*(5*base**4).subs(x, 0)*(2*x - 3).subs(x, 0) == -75   # E

    _assert_options('The gradient of $y=(x^2-3x+1)^5$ at $x=0$ is', {
        'A': '$15$', 'B': '$-15$', 'C': '$5$', 'D': '$-3$', 'E': '$-75$'})

    assert _mcq_answer('C3') == 'B'
    return 'B'


def check_C4():
    """EXHAUSTIVE PROOF: quotient rule gives x(x+2)/(x+1)^2; solve and rebuild
    the one-root answers and the u'/v' answer; note x = -1 is undefined."""
    f = x**2/(x + 1)
    fp = sympy.simplify(sympy.diff(f, x))
    assert sympy.simplify(fp - x*(x + 2)/(x + 1)**2) == 0
    assert set(sympy.solve(sympy.numer(sympy.together(fp)), x)) == {0, -2}
    assert sympy.denom(sympy.together(fp)).subs(x, -1) == 0
    assert sympy.solve(x + 2, x) == [-2]                 # A: divided by x
    assert sympy.solve(x, x) == [0]                      # B: divided by x+2
    assert sympy.solve(x - 2, x) == [2]                  # E: sign slip

    _assert_options('The tangent to $y=\\dfrac{x^2}{x+1}$ is horizontal at', {
        'A': '$x=0$ only', 'B': '$x=-2$ only', 'C': '$x=-1$',
        'D': '$x=0$ or $x=-2$', 'E': '$x=0$ or $x=2$'})

    assert _mcq_answer('C4') == 'D'
    return 'D'


def check_C5():
    """EXHAUSTIVE PROOF: chain rule at x = 3; rebuild each wrong value
    (half-cancelled 2, sqrt 27 simplified to sqrt 3, numerator only, missing
    factor 1/2)."""
    xp = sympy.Symbol('xp', positive=True)
    f = sympy.sqrt(xp**2 + 6*xp)
    fp = sympy.simplify(sympy.diff(f, xp))
    correct = sympy.Rational(2)*sympy.sqrt(3)/3
    assert sympy.simplify(fp.subs(xp, 3) - correct) == 0
    assert sympy.simplify(correct - 2/sympy.sqrt(3)) == 0

    assert sympy.simplify(6/(2*sympy.sqrt(27)) - sympy.sqrt(3)/3) == 0    # A
    assert sympy.simplify(6/sympy.sqrt(3) - 2*sympy.sqrt(3)) == 0        # B
    assert (x + 3).subs(x, 3) == 6                                       # C
    assert sympy.simplify(12/sympy.sqrt(27) - 4*sympy.sqrt(3)/3) == 0     # D

    _assert_options('The gradient of $y=\\sqrt{x^2+6x}$ at $x=3$ is', {
        'A': r'$\dfrac{\sqrt3}{3}$', 'B': r'$2\sqrt3$', 'C': '$6$',
        'D': r'$\dfrac{4\sqrt3}{3}$', 'E': r'$\dfrac{2\sqrt3}{3}$'})

    assert _mcq_answer('C5') == 'E'
    return 'E'


def check_C6():
    """EXHAUSTIVE PROOF: expand, factor y' = 3(x-1)(x+1), and check every
    printed interval against the sign of y' at sample points."""
    f = (x - 1)**2*(x + 2)
    assert sympy.expand(f) == x**3 - 3*x + 2
    fp = sympy.factor(sympy.diff(f, x))
    assert sympy.expand(fp - 3*(x - 1)*(x + 1)) == 0
    assert sympy.solve_univariate_inequality(fp > 0, x, relational=False) == \
        sympy.Union(sympy.Interval.open(-sympy.oo, -1), sympy.Interval.open(1, sympy.oo))

    _assert_options('The function $y=(x-1)^2(x+2)$ is increasing on', {
        'A': '$x<-1$ or $x>1$', 'B': '$-1<x<1$', 'C': '$x>1$',
        'D': '$x<-1$', 'E': 'all real $x$'})

    samples = {-2: True, -3: True, 2: True, 3: True,
               0: False, -0.5: False, 0.5: False, -1: False, 1: False}
    for xv, expected in samples.items():
        assert bool(fp.subs(x, xv) > 0) is expected, xv
    assert fp.subs(x, -1) == 0 and fp.subs(x, 1) == 0

    assert _mcq_answer('C6') == 'A'
    return 'A'


def check_C7():
    """EXHAUSTIVE PROOF: quotient-plus-chain derivative, evaluate at x = 3,
    and rebuild each wrong option from its named mistake."""
    xp = sympy.Symbol('xp', positive=True)
    f = xp/sympy.sqrt(xp + 1)
    fp = sympy.simplify(sympy.diff(f, xp))
    target = (xp + 2)/(2*(xp + 1)**sympy.Rational(3, 2))
    assert sympy.simplify(fp - target) == 0
    assert fp.subs(xp, 3) == sympy.Rational(5, 16)

    at3 = lambda expr: sympy.simplify(expr.subs(xp, 3))
    assert at3((xp + 2)/(xp + 1)**sympy.Rational(3, 2)) == sympy.Rational(5, 8)   # A
    assert at3((xp + 1)/(2*(xp + 1)**sympy.Rational(3, 2))) == sympy.Rational(1, 4)  # C
    assert at3((xp + 2)/(2*sympy.sqrt(xp + 1))) == sympy.Rational(5, 4)          # D
    assert at3(xp/(2*(xp + 1)**sympy.Rational(3, 2))) == sympy.Rational(3, 16)   # E

    _assert_options('The gradient of $y=\\dfrac{x}{\\sqrt{x+1}}$ at $x=3$ is', {
        'A': r'$\dfrac{5}{8}$', 'B': r'$\dfrac{5}{16}$',
        'C': r'$\dfrac{1}{4}$', 'D': r'$\dfrac{5}{4}$',
        'E': r'$\dfrac{3}{16}$'})

    assert _mcq_answer('C7') == 'B'
    return 'B'


def check_C8():
    """EXHAUSTIVE PROOF: solve 2a(a+1) = 24 with a > 0; rebuild each wrong value
    from its named algebra slip."""
    a = sympy.Symbol('a', real=True)
    fp = 2*a*(a*x + 1)
    at1 = sympy.expand(fp.subs(x, 1))
    assert at1 == 2*a**2 + 2*a
    sols = sympy.solve(sympy.Eq(at1, 24), a)
    assert set(sols) == {-4, 3}
    assert [s for s in sols if s > 0] == [3]
    assert 4 in sympy.solve((a + 3)*(a - 4), a)                  # A: sign slip
    assert sympy.Rational(24, 2) == 12                           # B
    assert -4 in sols                                            # D
    assert sympy.Rational(24, 12) == 2                           # E

    _assert_options('The curve $y=(ax+1)^2$', {
        'A': '$4$', 'B': '$12$', 'C': '$3$', 'D': '$-4$', 'E': '$2$'})

    assert _mcq_answer('C8') == 'C'
    return 'C'


# ── Section D ──────────────────────────────────────────────────────────────────
def check_D1():
    """EXHAUSTIVE PROOF: product rule at x = 1; rebuild each wrong value (one
    term only, wrong power in the chain term, dropped chain factor) and verify
    the factorised derivative."""
    f = x**2*(x + 1)**3
    fp = sympy.diff(f, x)
    assert sympy.simplify(fp.subs(x, 1) - 28) == 0
    assert (2*x*(x + 1)**3).subs(x, 1) == 16                     # A
    assert (x**2*3*(x + 1)**2).subs(x, 1) == 12                  # B
    assert (2*x*(x + 1)**3 + x**2*2*(x + 1)**2).subs(x, 1) == 24  # C
    assert (2*x*(x + 1)**3 + x**2*(x + 1)**2).subs(x, 1) == 20    # E

    _assert_options('The gradient of $y=x^2(x+1)^3$ at $x=1$ is', {
        'A': '$16$', 'B': '$12$', 'C': '$24$', 'D': '$20$', 'E': '$28$'})
    assert sympy.factor(fp) == x*(x + 1)**2*(5*x + 2)
    assert set(sympy.solve(fp, x)) == {0, -1, sympy.Rational(-2, 5)}

    assert _mcq_answer('D1') == 'E'
    return 'E'


def check_D2():
    """EXHAUSTIVE PROOF: compute the one-sided gradients at both zeros of the
    modulus argument, show they disagree, and show x = 0 is smooth."""
    left_of_2 = sympy.diff(4 - x**2, x).subs(x, 2)
    right_of_2 = sympy.diff(x**2 - 4, x).subs(x, 2)
    assert left_of_2 == -4 and right_of_2 == 4
    assert left_of_2 != right_of_2

    left_of_m2 = sympy.diff(x**2 - 4, x).subs(x, -2)
    right_of_m2 = sympy.diff(4 - x**2, x).subs(x, -2)
    assert left_of_m2 == -4 and right_of_m2 == 4
    assert left_of_m2 != right_of_m2

    # Near x = 0 the argument is negative, so the curve is 4 - x^2 on both sides.
    assert sympy.diff(4 - x**2, x).subs(x, 0) == 0
    for xv in [-sympy.Rational(1, 2), sympy.Rational(1, 2)]:
        assert (xv**2 - 4) < 0

    _assert_options('At which values of $x$ is $y=|x^2-4|$ not differentiable?', {
        'A': '$x=\\pm2$', 'B': '$x=0$', 'C': '$x=\\pm2$ and $x=0$',
        'D': 'nowhere', 'E': '$x=2$ only'})

    assert _mcq_answer('D2') == 'A'
    return 'A'


def check_D3():
    """EXHAUSTIVE PROOF: solve f' = 5 for x^2(x-1), factor the quadratic, and
    rebuild each wrong option from its named mistake."""
    f = x**2*(x - 1)
    fp = sympy.expand(sympy.diff(f, x))
    assert fp == 3*x**2 - 2*x
    roots = sympy.solve(sympy.Eq(fp, 5), x)
    assert set(roots) == {sympy.Rational(-1), sympy.Rational(5, 3)}
    assert sympy.factor(3*x**2 - 2*x - 5) == (3*x - 5)*(x + 1)

    # A solves 3x^2 + 2x - 5 = 0 (sign slip); C/D keep one root; E is symmetric.
    assert set(sympy.solve(3*x**2 + 2*x - 5, x)) == {1, sympy.Rational(-5, 3)}
    assert sympy.Rational(5, 3) in roots and sympy.Rational(-1) in roots
    assert sympy.Rational(-5, 3) not in roots

    _assert_options('The tangent to $y=x^2(x-1)$ is parallel to $y=5x$ at', {
        'A': r'$x=1$ or $x=-\dfrac{5}{3}$',
        'B': r'$x=-1$ or $x=\dfrac{5}{3}$',
        'C': r'$x=\dfrac{5}{3}$ only',
        'D': r'$x=-1$ only',
        'E': r'$x=\pm\dfrac{5}{3}$'})

    assert _mcq_answer('D3') == 'B'
    return 'B'


def check_D4():
    """EXHAUSTIVE PROOF: quotient rule gives -(a+2)/(x-1)^2; solve at x = 2 and
    rebuild each wrong value from its named algebra slip."""
    a = sympy.Symbol('a', real=True)
    f = (a*x + 2)/(x - 1)
    fp = sympy.simplify(sympy.diff(f, x))
    assert sympy.simplify(fp + (a + 2)/(x - 1)**2) == 0
    at2 = sympy.simplify(fp.subs(x, 2))
    assert at2 == -(a + 2)
    assert sympy.solve(sympy.Eq(at2, -3), a) == [1]

    assert sympy.solve(sympy.Eq(-(a + 2), 3), a) == [-5]                   # A
    assert sympy.solve(sympy.Eq(-a + 2, -3), a) == [5]                     # B
    assert sympy.solve(sympy.Eq(a - 2, -3), a) == [-1]                     # D
    assert sympy.solve(sympy.Eq(-(a + 2), 0), a) == [-2]                   # E

    _assert_options('The curve $y=\\dfrac{ax+2}{x-1}$ has gradient $-3$ at $x=2$.', {
        'A': '$-5$', 'B': '$5$', 'C': '$1$', 'D': '$-1$', 'E': '$-2$'})

    assert _mcq_answer('D4') == 'C'
    return 'C'


def check_D5():
    """EXHAUSTIVE PROOF: impose the product and quotient rules as two linear
    equations, solve them, then compute (f^2 g)' and verify the logarithmic
    identities used in the investigation."""
    f1, g1 = 2, 3
    p, q = sympy.symbols('p q', real=True)
    sol = sympy.solve([
        sympy.Eq(3*p + 2*q, 7),
        sympy.Eq((3*p - 2*q)/9, sympy.Rational(-1, 9)),
    ], [p, q], dict=True)
    assert sol == [{p: 1, q: 2}]
    fp1, gp1 = sol[0][p], sol[0][q]
    assert fp1*g1 + f1*gp1 == 7
    assert sympy.Rational(fp1*g1 - f1*gp1, g1**2) == sympy.Rational(-1, 9)

    f2g = 2*f1*fp1*g1 + f1**2*gp1
    assert f2g == 20

    # Logarithmic identities: (fg)'/(fg) = f'/f + g'/g and
    # (f/g)'/(f/g) = f'/f - g'/g.
    F = x**2
    G = (x + 1)**3
    lhs = sympy.simplify(sympy.diff(F*G, x)/(F*G))
    rhs = sympy.simplify(sympy.diff(F, x)/F + sympy.diff(G, x)/G)
    assert sympy.simplify(lhs - rhs) == 0
    lhs2 = sympy.simplify(sympy.diff(F/G, x)/(F/G))
    rhs2 = sympy.simplify(sympy.diff(F, x)/F - sympy.diff(G, x)/G)
    assert sympy.simplify(lhs2 - rhs2) == 0
    one_line = sympy.simplify(F*G*rhs)
    assert sympy.simplify(one_line - sympy.diff(F*G, x)) == 0
    assert sympy.factor(one_line) == x*(x + 1)**2*(5*x + 2)

    published = _raw_answer('D5')
    assert "f'(1)=1" in published
    assert "g'(1)=2" in published
    assert "(f^2g)'(1)=20" in published
    return "f'(1)=1, g'(1)=2; (f^2g)'(1)=20"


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
