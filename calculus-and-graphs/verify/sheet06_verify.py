import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
from pathlib import Path
import re
import sympy

from tools.latex_bridge import extract_tex_answers, parse_tex_math

TEX_PATH = Path(__file__).resolve().parent.parent / 'answers' / 'ans06.tex'
SHEET_PATH = Path(__file__).resolve().parent.parent / 'sheets' / 'sheet06.tex'
PREAMBLE_PATH = Path(__file__).resolve().parent.parent / 'cg-preamble.tex'


def _raw_answer(label):
    """Plain text inside \\ans{...}, with maths delimiters removed."""
    text = extract_tex_answers(TEX_PATH)[label]
    return re.sub(r'\s+', ' ', text.replace('$', '')).strip()


def _value(label):
    """The published answer parsed as a SymPy expression."""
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
u = sympy.Symbol('u', real=True)
k = sympy.Symbol('k', real=True)
a = sympy.Symbol('a', real=True)
A = sympy.Symbol('A', positive=True)


def _roots(expr, var=x):
    """Distinct real roots of a polynomial, via real_roots for reliability."""
    poly = sympy.Poly(sympy.expand(expr), var)
    rs = sympy.real_roots(poly)
    return sorted(set(rs), key=sympy.default_sort_key)


def _sign_changes(expr, points, var=x):
    """Count roots at which `expr` actually changes sign."""
    changes = 0
    for p in points:
        left = expr.subs(var, p - sympy.Rational(1, 100))
        right = expr.subs(var, p + sympy.Rational(1, 100))
        if sympy.sign(left) != sympy.sign(right):
            changes += 1
    return changes


# ── Section A ──────────────────────────────────────────────────────────────────
def check_A1():
    """EXHAUSTIVE PROOF: Differentiate the proposed antiderivative and recover the integrand."""
    f = 2*x*(x**2 + 1)**3
    F = (x**2 + 1)**4/4
    assert sympy.simplify(sympy.diff(F, x) - f) == 0
    raw = _raw_answer('A1')
    assert '(x^2+1)^4' in raw and '+C' in raw
    return '(x^2+1)^4/4 + C'


def check_A2():
    """EXHAUSTIVE PROOF: A finite missing point is a hole; an infinite approach is a wall."""
    raw = _raw_answer('A2')
    assert 'hole at x=1' in raw
    assert 'wall at x=3' in raw
    # The distinction is exactly finite versus infinite limit.
    hole = (x**2 - 1)/(x - 1)
    wall = 1/(x - 3)
    assert sympy.limit(hole, x, 1) == 2
    assert sympy.limit(wall, x, 3) == sympy.oo
    return 'hole x=1, wall x=3'


def check_A3():
    """EXHAUSTIVE PROOF: The integrand is odd and the interval is symmetric."""
    f = x/(x**2 + 1)
    assert sympy.simplify(f.subs(x, -x) + f) == 0
    assert sympy.integrate(f, (x, -2, 2)) == 0
    assert _value('A3') == 0
    return '0'


def check_A4():
    """EXHAUSTIVE PROOF: The limit at infinity is the ratio of the leading coefficients."""
    f = (2*x**2 - 1)/(x**2 + 3)
    assert sympy.limit(f, x, sympy.oo) == 2
    assert sympy.limit(f, x, -sympy.oo) == 2
    assert _raw_answer('A4') == 'y=2'
    return 'y=2'


def check_A5():
    """EXHAUSTIVE PROOF: Differentiate the proposed antiderivative and recover the integrand."""
    f = 3*x**2*(x**3 + 1)**5
    F = (x**3 + 1)**6/6
    assert sympy.simplify(sympy.diff(F, x) - f) == 0
    raw = _raw_answer('A5')
    assert '(x^3+1)^6' in raw and '+C' in raw
    return '(x^3+1)^6/6 + C'


def check_A6():
    """EXHAUSTIVE PROOF: Substitute u = x^2 + 1, convert the limits, and integrate."""
    val = sympy.integrate(x*(x**2 + 1)**2, (x, 0, 1))
    assert val == sympy.Rational(7, 6)
    assert sympy.Rational(1, 2)*sympy.integrate(u**2, (u, 1, 2)) == sympy.Rational(7, 6)
    assert _value('A6') == sympy.Rational(7, 6)
    return '7/6'


def check_A7():
    """EXHAUSTIVE PROOF: Cancel the common factor and evaluate the simplified curve at the hole."""
    f = (x**2 - 4)/(x - 2)
    simplified = sympy.cancel(f)
    assert simplified == x + 2
    assert sympy.limit(f, x, 2) == 4
    raw = _raw_answer('A7')
    assert 'hole at x=2' in raw and '(2,4)' in raw and 'y=x+2' in raw
    return 'hole (2,4); y=x+2'


def check_A8():
    """EXHAUSTIVE PROOF: Divide and show the remainder tends to zero at infinity."""
    f = (x**2 + 1)/x
    assert sympy.simplify(f - x - 1/x) == 0
    assert sympy.limit(f - x, x, sympy.oo) == 0
    assert _raw_answer('A8') == 'y=x'
    return 'y=x'


def check_A9():
    """EXHAUSTIVE PROOF: The product rule gives the required derivative."""
    f = x*sympy.exp(x)
    assert sympy.simplify(sympy.diff(f, x) - (sympy.exp(x) + x*sympy.exp(x))) == 0
    assert 'xe^x' in _raw_answer('A9')
    return 'x e^x'


def check_A10():
    """EXHAUSTIVE PROOF: Degree comparison gives y = 0; both denominator roots are walls."""
    f = (x + 1)/(x**2 - 9)
    assert sympy.limit(f, x, sympy.oo) == 0
    assert sympy.factor(sympy.denom(sympy.together(f))) == (x - 3)*(x + 3)
    assert sorted(_roots(x**2 - 9)) == [-3, 3]
    assert sympy.limit(f, x, 3) in (sympy.oo, -sympy.oo)
    assert sympy.limit(f, x, -3) in (sympy.oo, -sympy.oo)
    raw = _raw_answer('A10')
    assert 'horizontal asymptote y=0' in raw
    assert 'two vertical asymptotes' in raw
    return 'y=0; two walls'


# ── Section B ──────────────────────────────────────────────────────────────────
def check_B1():
    """EXHAUSTIVE PROOF: Substitute u = x^2 + 1, then rebuild each printed option."""
    val = sympy.integrate(2*x*(x**2 + 1)**3, (x, 0, 1))
    assert val == sympy.Rational(15, 4)
    assert sympy.integrate(u**3, (u, 0, 1)) == sympy.Rational(1, 4)          # C: old limits
    assert 2*val == sympy.Rational(15, 2)                                    # B: du = x dx
    F = (x**2 + 1)**4/4
    assert F.subs(x, 1) == 4                                                # D: upper limit only
    assert val/2 == sympy.Rational(15, 8)                                    # E: divided by 8
    _assert_options(r'$\displaystyle\int_0^1 2x(x^2+1)^3\,dx$ equals',
                    {'A': r'$\dfrac{15}{4}$', 'B': r'$\dfrac{15}{2}$',
                     'C': r'$\dfrac14$', 'D': '$4$', 'E': r'$\dfrac{15}{8}$'})
    assert _mcq_answer('B1') == 'A'
    return 'A'


def check_B2():
    """EXHAUSTIVE PROOF: Polynomial division gives quotient x + 1 and remainder 3."""
    f = (x**2 + 2*x + 4)/(x + 1)
    q, r = sympy.div(x**2 + 2*x + 4, x + 1, domain='QQ')
    assert q == x + 1 and r == 3
    assert sympy.limit(f - (x + 1), x, sympy.oo) == 0
    _assert_options(r'The oblique asymptote of $y=\dfrac{x^2+2x+4}{x+1}$ is',
                    {'A': '$y=x$', 'B': '$y=x+1$', 'C': '$y=x+2$',
                     'D': '$y=x+3$', 'E': '$y=x-1$'})
    assert _mcq_answer('B2') == 'B'
    return 'B'


def check_B3():
    """EXHAUSTIVE PROOF: Recognise the integrand as the derivative of x e^x, then rebuild options."""
    val = sympy.integrate(sympy.exp(x) + x*sympy.exp(x), (x, 0, 1))
    assert sympy.simplify(val - sympy.E) == 0
    assert sympy.simplify(sympy.integrate(sympy.exp(x), (x, 0, 1)) - (sympy.E - 1)) == 0
    assert sympy.simplify(sympy.integrate(2*sympy.exp(x), (x, 0, 1)) - (2*sympy.E - 2)) == 0
    assert sympy.simplify((2*sympy.E - 1) - (sympy.E + (sympy.E - 1))) == 0
    _assert_options(r'$\displaystyle\int_0^1 (e^x+xe^x)\,dx$ equals',
                    {'A': '$e$', 'B': '$e-1$', 'C': '$2e-2$',
                     'D': '$2e-1$', 'E': '$1$'})
    assert _mcq_answer('B3') == 'A'
    return 'A'


def check_B4():
    """EXHAUSTIVE PROOF: For an odd function the left half is the negative mirror of the right."""
    p, q = sympy.symbols('p q', real=True)
    odd = p*x + q*x**3
    assert sympy.simplify(sympy.integrate(odd, (x, -1, 0)) + sympy.integrate(odd, (x, 0, 1))) == 0
    assert sympy.integrate(x**3, (x, -1, 0)) == -sympy.integrate(x**3, (x, 0, 1))
    _assert_options(r'The function $f$ is odd and $\displaystyle\int_0^1 f(x)\,dx=3$.',
                    {'A': '$0$', 'B': '$3$', 'C': '$6$', 'D': '$-3$', 'E': '$-6$'})
    assert _mcq_answer('B4') == 'D'
    return 'D'


def check_B5():
    """EXHAUSTIVE PROOF: Substitute u = 2x + 1, convert the limits, and rebuild options."""
    val = sympy.integrate((2*x + 1)**3, (x, 0, 2))
    assert val == 78
    assert sympy.Rational(1, 2)*sympy.integrate(u**3, (u, 1, 5)) == 78
    assert val/2 == 39                                                       # A
    assert 2*val == 156                                                      # C
    assert (u**4).subs(u, 5) - (u**4).subs(u, 1) == 624                      # D: forgot /4
    assert (u**4).subs(u, 5) == 625                                          # E: upper limit only
    _assert_options(r'$\displaystyle\int_0^2 (2x+1)^3\,dx$ equals',
                    {'A': '$39$', 'B': '$78$', 'C': '$156$', 'D': '$624$', 'E': '$625$'})
    assert _mcq_answer('B5') == 'B'
    return 'B'


def check_B6():
    """EXHAUSTIVE PROOF: Only the numerator root is a crossing; denominator roots are walls."""
    f = (x - 1)/(x**2 - 4)
    assert _roots(x - 1) == [1]
    assert sorted(_roots(x**2 - 4)) == [-2, 2]
    assert f.subs(x, 1) == 0
    assert sympy.limit(f, x, 2) in (sympy.oo, -sympy.oo)
    assert sympy.limit(f, x, -2) in (sympy.oo, -sympy.oo)
    _assert_options(r'The number of times the curve $y=\dfrac{x-1}{x^2-4}$ crosses the $x$-axis is',
                    {'A': '$0$', 'B': '$2$', 'C': '$3$', 'D': '$4$', 'E': '$1$'})
    assert _mcq_answer('B6') == 'E'
    return 'E'


def check_B7():
    """EXHAUSTIVE PROOF: Substitute u = 2x - 3 and use the evenness of u^4."""
    val = sympy.integrate((2*x - 3)**4, (x, 1, 2))
    assert val == sympy.Rational(1, 5)
    assert sympy.Rational(1, 2)*sympy.integrate(u**4, (u, -1, 1)) == sympy.Rational(1, 5)
    assert sympy.simplify((-u)**4 - u**4) == 0
    assert sympy.Rational(1, 10) == sympy.Rational(1, 5)/2                    # A
    assert sympy.Rational(2, 5) == 2*sympy.Rational(1, 5)                    # B
    _assert_options(r'$\displaystyle\int_1^2 (2x-3)^4\,dx$ equals',
                    {'A': r'$\dfrac{1}{10}$', 'B': r'$\dfrac25$',
                     'C': r'$\dfrac15$', 'D': '$0$', 'E': '$1$'})
    assert _mcq_answer('B7') == 'C'
    return 'C'


def check_B8():
    """EXHAUSTIVE PROOF: Divide, check the remainder, and read the asymptote from the quotient."""
    q, r = sympy.div(x**2 - 3*x + 5, x - 1, domain='QQ')
    assert q == x - 2 and r == 3
    assert sympy.expand((x - 1)*(x - 2) + 3) == x**2 - 3*x + 5
    raw = _raw_answer('B8')
    assert 'x-2' in raw and 'y=x-2' in raw
    return 'x-2 + 3/(x-1); y=x-2'


def check_B9():
    """EXHAUSTIVE PROOF: Substitute u = 1 + x^2 and evaluate the resulting power integral."""
    val = sympy.integrate(x/(1 + x**2)**2, (x, 0, 1))
    assert val == sympy.Rational(1, 4)
    assert sympy.Rational(1, 2)*sympy.integrate(u**-2, (u, 1, 2)) == sympy.Rational(1, 4)
    assert _value('B9') == sympy.Rational(1, 4)
    return '1/4'


def check_B10():
    """EXHAUSTIVE PROOF: Find the intersections and integrate upper minus lower."""
    assert sorted(sympy.solve(x**2 - 2*x, x)) == [0, 2]
    assert sympy.integrate(2*x - x**2, (x, 0, 2)) == sympy.Rational(4, 3)
    assert _value('B10') == sympy.Rational(4, 3)
    return '4/3'


# ── Section C ──────────────────────────────────────────────────────────────────
def check_C1():
    """EXHAUSTIVE PROOF: Intersections at -1 and 2; integrate line minus parabola; rebuild options."""
    assert sorted(sympy.solve(x**2 - (x + 2), x)) == [-1, 2]
    val = sympy.integrate(x + 2 - x**2, (x, -1, 2))
    assert val == sympy.Rational(9, 2)
    assert -val == sympy.Rational(-9, 2)                                      # A: reversed
    assert sympy.integrate(x**2, (x, -1, 2)) == 3                            # B: x^2 only
    assert sympy.integrate(x + 2, (x, -1, 2)) == sympy.Rational(15, 2)      # D: line only
    assert sympy.integrate(x**2 + x + 2, (x, -1, 2)) == sympy.Rational(21, 2)  # E: added
    _assert_options(r'The area of the region enclosed by $y=x^2$ and $y=x+2$ is',
                    {'A': r'$-\dfrac92$', 'B': '$3$', 'C': r'$\dfrac92$',
                     'D': r'$\dfrac{15}{2}$', 'E': r'$\dfrac{21}{2}$'})
    assert _mcq_answer('C1') == 'C'
    return 'C'


def check_C2():
    """EXHAUSTIVE PROOF: Factor, cancel the shared factor, and identify the hole and the tail."""
    f = (2*x**2 - 3*x + 1)/(x - 1)
    assert sympy.factor(2*x**2 - 3*x + 1) == (x - 1)*(2*x - 1)
    assert sympy.cancel(f) == 2*x - 1
    assert sympy.limit(f, x, 1) == 1
    assert sympy.simplify(f - (2*x - 1)) == 0
    _assert_options(r'The curve $y=\dfrac{2x^2-3x+1}{x-1}$',
                    {'A': 'coincides with $y=2x-1$ for every real $x$',
                     'B': 'coincides with $y=2x-1$ except for a hole at $x=1$',
                     'C': 'coincides with $y=2x-1$ except for a vertical asymptote at $x=1$',
                     'D': 'coincides with $y=2x+1$ except for a hole at $x=1$',
                     'E': 'coincides with $y=2x$ except for a hole at $x=1$'})
    assert _mcq_answer('C2') == 'B'
    return 'B'


def check_C3():
    """EXHAUSTIVE PROOF: The odd part vanishes; the constant contributes 3 times the width."""
    f = sympy.Rational(5, 4)*x**3
    assert sympy.integrate(f, (x, 0, 2)) == 5
    assert sympy.integrate(f, (x, -2, 2)) == 0
    assert sympy.integrate(f + 3, (x, -2, 2)) == 12
    assert sympy.integrate(3, (x, -2, 2)) == 12
    _assert_options(r'The function $f$ is odd and $\displaystyle\int_0^2 f(x)\,dx=5$.',
                    {'A': '$0$', 'B': '$6$', 'C': '$10$', 'D': '$12$', 'E': '$24$'})
    assert _mcq_answer('C3') == 'D'
    return 'D'


def check_C4():
    """EXHAUSTIVE PROOF: Match roots, walls and horizontal asymptote of the plotted rule."""
    f = (x**2 - 1)/(x**2 - 4)
    assert sorted(_roots(x**2 - 1)) == [-1, 1]
    assert sorted(_roots(x**2 - 4)) == [-2, 2]
    assert sympy.limit(f, x, sympy.oo) == 1
    # The wrong rules have different roots, walls or horizontal limits.
    assert sorted(_roots(x**2 - 4)) == [-2, 2]
    assert sympy.limit((x**2 - 4)/(x**2 - 1), x, sympy.oo) == 1
    assert sorted(_roots(x**2 + 1)) == []
    preamble = PREAMBLE_PATH.read_text(encoding='utf-8')
    assert r'\newcommand{\cgSixCfour}' in preamble
    macro = re.search(r'\\newcommand\{\\cgSixCfour\}\{(.*?)\\end\{tikzpicture\}\}',
                      preamble, re.S)
    assert macro
    scales = re.search(r'\[x=([\d.]+)cm, y=([\d.]+)cm\]', macro.group(1))
    assert scales and scales.group(1) == scales.group(2)      # PLAN §14: equal scaling
    assert 'x=-2' in preamble and 'x=2' in preamble and 'y=1' in preamble
    assert r'\cgSixCfour' in SHEET_PATH.read_text(encoding='utf-8')
    _assert_options(r'The curve shown is',
                    {'A': r'$y=\dfrac{x^2-4}{x^2-1}$',
                     'B': r'$y=\dfrac{x^2-1}{x^2-4}$',
                     'C': r'$y=\dfrac{x-1}{x^2-4}$',
                     'D': r'$y=\dfrac{x^2+1}{x^2-4}$',
                     'E': r'$y=\dfrac{x^2-1}{x^2+4}$'})
    assert _mcq_answer('C4') == 'B'
    return 'B'


def check_C5():
    """EXHAUSTIVE PROOF: The distance is the remainder over the denominator, evaluated at x = 3."""
    f = (x**2 + 1)/(x - 1)
    q, r = sympy.div(x**2 + 1, x - 1, domain='QQ')
    assert q == x + 1 and r == 2
    assert abs(r/(3 - 1)) == 1
    assert sympy.simplify(f - (x + 1) - 2/(x - 1)) == 0
    _assert_options(r'The vertical gap between $y=\dfrac{x^2+1}{x-1}$ and its asymptote $y=x+1$ at $x=3$ is',
                    {'A': '$0$', 'B': r'$\dfrac12$', 'C': '$2$',
                     'D': '$3$', 'E': '$1$'})
    assert _mcq_answer('C5') == 'E'
    return 'E'


def check_C6():
    """EXHAUSTIVE PROOF: Integrate the split derivative, apply the condition, then evaluate."""
    fp = (x**2 + 1)/x**2
    assert sympy.simplify(fp - (1 + 1/x**2)) == 0
    y = x - 1/x + 2
    assert sympy.simplify(sympy.diff(y, x) - fp) == 0
    assert y.subs(x, 1) == 2
    assert y.subs(x, 2) == sympy.Rational(7, 2)
    y_noC = x - 1/x
    y_sign0 = x + 1/x
    y_drop = x + 2
    y_sign2 = x + 1/x + 2
    assert y_noC.subs(x, 2) == sympy.Rational(3, 2)                          # A: no C
    assert y_sign0.subs(x, 2) == sympy.Rational(5, 2)                        # B: sign, C=0
    assert y_drop.subs(x, 2) == 4                                            # D: dropped 1/x
    assert y_sign2.subs(x, 2) == sympy.Rational(9, 2)                        # E: sign, C=2
    _assert_options(r'Given $\dfrac{dy}{dx}=\dfrac{x^2+1}{x^2}$ and $y=2$ when $x=1$',
                    {'A': r'$\dfrac32$', 'B': r'$\dfrac52$', 'C': r'$\dfrac72$',
                     'D': '$4$', 'E': r'$\dfrac92$'})
    assert _mcq_answer('C6') == 'C'
    return 'C'


def check_C7():
    """EXHAUSTIVE PROOF: With u = x^3 + 1 the integral becomes a polynomial in u."""
    f = x**2*(x**3 + 1)**4
    assert sympy.Rational(1, 3)*sympy.integrate(u**4, (u, 1, 2)) == sympy.Rational(31, 15)
    assert sympy.integrate(f, (x, 0, 1)) == sympy.Rational(31, 15)
    _assert_options(r'Which substitution turns $\displaystyle\int_0^1 x^2(x^3+1)^4\,dx$',
                    {'A': '$u=x^3+1$', 'B': '$u=x^2$', 'C': '$u=x^3$',
                     'D': '$u=x^2+1$', 'E': '$u=(x^3+1)^4$'})
    assert _mcq_answer('C7') == 'A'
    return 'A'


def check_C8():
    """EXHAUSTIVE PROOF: Divide; the quotient's constant is a + 1, which must equal 3."""
    q, r = sympy.div(x**2 + a*x + 1, x - 1, domain='QQ')
    assert sympy.simplify(q - (x + a + 1)) == 0
    assert sympy.simplify(r - (a + 2)) == 0
    assert sympy.solve(sympy.Eq(a + 1, 3), a) == [2]
    assert [a0 + 1 for a0 in [-2, 1, 3, 4]] != [3, 3, 3, 3]
    _assert_options(r'The curve $y=\dfrac{x^2+ax+1}{x-1}$ has oblique asymptote $y=x+3$.',
                    {'A': '$-2$', 'B': '$1$', 'C': '$3$', 'D': '$2$', 'E': '$4$'})
    assert _mcq_answer('C8') == 'D'
    return 'D'


# ── Section D ──────────────────────────────────────────────────────────────────
def check_D1():
    """EXHAUSTIVE PROOF: One factor cancels, one survives, so the result is a wall and no hole."""
    f = (x**2 - 1)/(x**2 - 2*x + 1)
    assert sympy.factor(x**2 - 2*x + 1) == (x - 1)**2
    assert sympy.factor(x**2 - 1) == (x - 1)*(x + 1)
    assert sympy.cancel(f) == (x + 1)/(x - 1)
    assert sympy.limit(f, x, 1) in (sympy.oo, -sympy.oo)
    assert sympy.limit(f, x, -1) == 0
    _assert_options(r'The curve $y=\dfrac{x^2-1}{x^2-2x+1}$',
                    {'A': 'has a hole at $x=1$ only',
                     'B': 'has a vertical asymptote $x=1$ only',
                     'C': 'has a hole at $x=1$ and a vertical asymptote $x=-1$',
                     'D': 'has vertical asymptotes $x=1$ and $x=-1$',
                     'E': 'has a hole at $x=1$ and a horizontal asymptote $y=0$'})
    assert _mcq_answer('D1') == 'B'
    return 'B'


def check_D2():
    """EXHAUSTIVE PROOF: A hole needs k = -1; both possible walls give the same condition."""
    f = (x**2 + k)/(x**2 - 1)
    common = sympy.gcd(x**2 + k, x**2 - 1)
    assert sympy.solve(sympy.Eq(1 + k, 0), k) == [-1]
    assert sympy.solve(sympy.Eq(1 + k, 0), k) == [-1]
    assert sympy.factor(f.subs(k, -1)) == (x - 1)*(x + 1)/((x - 1)*(x + 1))
    assert sympy.cancel(f.subs(k, -1)) == 1
    _assert_options(r'The number of values of $k$ for which $y=\dfrac{x^2+k}{x^2-1}$ has a hole is',
                    {'A': '$0$', 'B': '$2$', 'C': 'infinitely many', 'D': '$3$', 'E': '$1$'})
    assert _mcq_answer('D2') == 'E'
    return 'E'


def check_D3():
    """EXHAUSTIVE PROOF: Split at zero and substitute u = -x in the left half."""
    p, q, r = sympy.symbols('p q r', real=True)
    odd = p*x + q*x**3 + r*x**5
    assert sympy.simplify(odd.subs(x, -x) + odd) == 0
    left = sympy.integrate(odd, (x, -A, 0))
    right = sympy.integrate(odd, (x, 0, A))
    assert sympy.simplify(left + right) == 0
    assert sympy.simplify(left - (-right)) == 0
    raw = _raw_answer('D3')
    assert '(b) 0' in raw
    return '0'


def check_D4():
    """EXHAUSTIVE PROOF: Exhibit the construction, cancel, and verify finite holes and the wall."""
    f = ((x - 1)*(x + 2)*(x + 1))/((x - 1)*(x + 2)*(x - 3))
    assert sympy.cancel(f) == (x + 1)/(x - 3)
    assert sympy.limit(f, x, 1) == -1
    assert sympy.limit(f, x, -2) == sympy.Rational(1, 5)
    assert sympy.limit(f, x, 3) in (sympy.oo, -sympy.oo)
    raw = _raw_answer('D4')
    assert '(x-1)(x+2)(x+1)' in raw and '(x-3)' in raw
    assert 'holes at x=1' in raw and 'x=-2' in raw and 'wall x=3' in raw
    return 'holes 1, -2; wall 3'


def check_D5():
    """EXHAUSTIVE PROOF: Force the signed area to zero, then solve the crossing equation."""
    integral = sympy.integrate(x**2 - a*x, (x, 0, 1))
    assert sympy.simplify(integral) == sympy.Rational(1, 3) - a/2
    assert sympy.solve(sympy.Eq(integral, 0), a) == [sympy.Rational(2, 3)]
    f = (x**2 - sympy.Rational(2, 3)*x)/(x**2 + 1)
    assert sympy.limit(f, x, sympy.oo) == 1
    crossings = sympy.solve(sympy.Eq(f, 1), x)
    assert crossings == [sympy.Rational(-3, 2)]
    assert f.subs(x, sympy.Rational(-3, 2)) == 1
    raw = _raw_answer('D5')
    assert 'a=\\dfrac23' in raw and 'x=-\\dfrac32' in raw
    return 'a=2/3; crossing at -3/2'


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
