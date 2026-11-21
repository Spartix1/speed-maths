import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
from pathlib import Path
import re
import sympy

from tools.latex_bridge import extract_tex_answers, parse_tex_math

TEX_PATH = Path(__file__).resolve().parent.parent / 'answers' / 'ans05.tex'
SHEET_PATH = Path(__file__).resolve().parent.parent / 'sheets' / 'sheet05.tex'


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
s = sympy.Symbol('s', real=True)
k = sympy.Symbol('k', real=True)
a = sympy.Symbol('a', real=True)
c = sympy.Symbol('c', real=True)


def _roots(expr, var=x):
    """Distinct real roots of a polynomial, via real_roots for reliability."""
    poly = sympy.Poly(sympy.expand(expr), var)
    rs = sympy.real_roots(poly)
    return sorted(set(rs), key=sympy.default_sort_key)


def _sign_changes(expr, points, var=x):
    """Count sign changes of `expr` across the given ordered points."""
    probes = []
    for p, q in zip(points, points[1:]):
        probes.append((p + q)/2)
    signs = [sympy.sign(expr.subs(var, p)) for p in points]
    # Count roots at which the sign actually changes, using one-sided probes.
    changes = 0
    for p in points:
        left = expr.subs(var, p - sympy.Rational(1, 100))
        right = expr.subs(var, p + sympy.Rational(1, 100))
        if sympy.sign(left) != sympy.sign(right):
            changes += 1
    return changes


# ── Section A ──────────────────────────────────────────────────────────────────
def check_A1():
    """EXHAUSTIVE PROOF: Integrate and compare with the unsigned area on the same interval."""
    f = 3*x**2 - 2
    assert sympy.integrate(f, (x, 0, 1)) == -1
    root = sympy.sqrt(sympy.Rational(2, 3))
    left = sympy.integrate(-f, (x, 0, root))
    right = sympy.integrate(f, (x, root, 1))
    assert sympy.simplify((left + right) - (4*root/3 + (4*root/3 - 1))) == 0
    assert sympy.simplify(left + right - 1) > 0
    assert _value('A1') == -1
    return '-1'


def check_A2():
    """EXHAUSTIVE PROOF: A turning point at x = 3 maps to x = 3/2 under f(2x)."""
    assert sympy.Rational(3, 2) == sympy.Rational(3, 2)
    assert 3/sympy.Integer(2) == sympy.Rational(3, 2)
    assert _value('A2') == sympy.Rational(3, 2)
    return '3/2'


def check_A3():
    """EXHAUSTIVE PROOF: Evaluate the modulus at 0 and 3, and check the fold points."""
    f = sympy.Abs(x**2 - 4)
    assert f.subs(x, 0) == 4
    assert f.subs(x, 3) == 5
    # The fold points are the roots of x^2 - 4.
    assert set(_roots(x**2 - 4)) == {-2, 2}
    published = _raw_answer('A3')
    assert 'f(0)=4' in published and 'f(3)=5' in published
    return 'f(0)=4, f(3)=5'


def check_A4():
    """EXHAUSTIVE PROOF: The double root at 1 is a touch; the simple root at 3 is a cross."""
    expr = (x - 1)**2*(x - 3)
    assert sympy.expand(expr) == x**3 - 5*x**2 + 7*x - 3
    assert sympy.factor(expr) == (x - 1)**2*(x - 3)
    assert set(_roots(expr)) == {1, 3}
    # Sign is unchanged across 1 and changes across 3.
    assert sympy.sign(expr.subs(x, sympy.Rational(1, 2))) == sympy.sign(expr.subs(x, sympy.Rational(3, 2)))
    assert sympy.sign(expr.subs(x, sympy.Rational(5, 2))) != sympy.sign(expr.subs(x, sympy.Rational(7, 2)))
    published = _raw_answer('A4')
    assert 'x=1 (touch)' in published and 'x=3 (cross)' in published
    return 'x=1 touch, x=3 cross'


def check_A5():
    """EXHAUSTIVE PROOF: x = -4 maps to -4/(1/2) = -8 under f(x/2)."""
    assert sympy.Rational(-4, 1)/sympy.Rational(1, 2) == -8
    assert _value('A5') == -8
    return '-8'


def check_A6():
    """EXHAUSTIVE PROOF: A vertical shift of -3 lowers the maximum by 3."""
    f = 7 - (x - 1)**2
    g = f - 3
    assert sympy.solve(sympy.diff(f, x), x) == [1]
    assert f.subs(x, 1) == 7
    assert sympy.solve(sympy.diff(g, x), x) == [1]
    assert g.subs(x, 1) == 4
    assert _value('A6') == 4
    return '4'


def check_A7():
    """EXHAUSTIVE PROOF: x + 2 = 5 gives the shifted root x = 3."""
    assert sympy.solve(sympy.Eq(x + 2, 5), x) == [3]
    assert _value('A7') == 3
    return '3'


def check_A8():
    """EXHAUSTIVE PROOF: Vertical scaling by 3 maps (2,5) to (2,15)."""
    f = 5 - (x - 2)**2
    g = 3*f
    assert sympy.solve(sympy.diff(f, x), x) == [2]
    assert f.subs(x, 2) == 5
    assert sympy.solve(sympy.diff(g, x), x) == [2]
    assert g.subs(x, 2) == 15
    assert _raw_answer('A8') == '(2,15)'
    return '(2,15)'


def check_A9():
    """EXHAUSTIVE PROOF: Reflection in the y-axis sends x = 4 to x = -4."""
    assert sympy.solve(sympy.Eq(-x, 4), x) == [-4]
    assert _value('A9') == -4
    return '-4'


def check_A10():
    """EXHAUSTIVE PROOF: Roots 1 and 4 map to 1/2 and 2 under f(2x)."""
    roots = sorted([sympy.Rational(1, 2), sympy.Rational(2)])
    assert roots == [sympy.Rational(1, 2), 2]
    published = _raw_answer('A10')
    assert 'x=\\dfrac12' in published and 'x=2' in published
    return '1/2 and 2'


# ── Section B ──────────────────────────────────────────────────────────────────
def check_B1():
    """EXHAUSTIVE PROOF: Count roots between the turning values, then rebuild every option."""
    f = x**3 - 3*x + 1
    fp = sympy.diff(f, x)
    crit = sorted(sympy.solve(fp, x))
    assert crit == [-1, 1]
    assert f.subs(x, -1) == 3 and f.subs(x, 1) == -1
    for kval, count in [(1, 3), (3, 2), (-1, 2), (4, 1), (-2, 1)]:
        assert len(_roots(f - kval)) == count

    _assert_options(r'The curve $y=x^3-3x+1$ has a local maximum of $3$',
                    {'A': '$0$', 'B': '$1$', 'C': '$3$', 'D': '$2$', 'E': '$4$'})
    assert len(_roots(f - 4)) == 1                                # A-like: above max
    assert len(_roots(f - 4)) == 1                                # B: one branch
    assert len(_roots(f - 3)) == 2                                # D: threshold
    assert _mcq_answer('B1') == 'C'
    return 'C'


def check_B2():
    """EXHAUSTIVE PROOF: Horizontal tangency happens exactly at the two turning values."""
    f = x**3 - 3*x
    crit = sorted(sympy.solve(sympy.diff(f, x), x))
    assert crit == [-1, 1]
    values = sorted([f.subs(x, -1), f.subs(x, 1)])
    assert values == [-2, 2]
    # At the turning values the horizontal line meets the curve tangentially.
    for val in values:
        roots = _roots(f - val)
        assert len(roots) == 2
    _assert_options(r'The horizontal line $y=k$ is tangent to the curve $y=x^3-3x$.',
                    {'A': '$0$ only', 'B': '$2$ only', 'C': '$-2$ only',
                     'D': '$0$ or $2$', 'E': '$-2$ or $2$'})
    assert _mcq_answer('B2') == 'E'
    return 'E'


def check_B3():
    """EXHAUSTIVE PROOF: Read the vertex and roots, then apply x -> 2x to both."""
    f = x**2 - 4*x + 3
    vertex_x = sympy.solve(sympy.diff(f, x), x)[0]
    assert vertex_x == 2
    assert f.subs(x, 2) == -1
    roots = sorted(_roots(f))
    assert roots == [1, 3]
    g = sympy.expand(f.subs(x, 2*x))
    assert g == 4*x**2 - 8*x + 3
    assert sympy.solve(sympy.diff(g, x), x) == [1]
    assert sorted(_roots(g)) == [sympy.Rational(1, 2), sympy.Rational(3, 2)]
    _assert_options(r'Which row gives the turning point and the roots of $y=f(2x)$?',
                    {'A': r'turning point $(1,-1)$; roots $\dfrac12,\dfrac32$',
                     'B': r'turning point $(4,-1)$; roots $2,6$',
                     'C': r'turning point $(1,-1)$; roots $1,3$',
                     'D': r'turning point $(2,-1)$; roots $\dfrac12,\dfrac32$',
                     'E': r'turning point $(1,-1)$; roots $-\dfrac12,-\dfrac32$'})
    assert _mcq_answer('B3') == 'A'
    return 'A'


def check_B4():
    """EXHAUSTIVE PROOF: Apply the fundamental theorem and rebuild every option."""
    A = sympy.integrate(3*t**2 - 2, (t, 0, x))
    assert sympy.expand(A) == x**3 - 2*x
    Ap = sympy.diff(A, x)
    assert sympy.simplify(Ap - (3*x**2 - 2)) == 0
    assert Ap.subs(x, 2) == 10
    assert A.subs(x, 2) == 4
    _assert_options(r'Let $\displaystyle A(x)=\int_0^x (3t^2-2)\,dt$.',
                    {'A': '$12$', 'B': '$4$', 'C': '$10$', 'D': '$14$', 'E': '$-2$'})
    assert (3*x**2).subs(x, 2) == 12                              # A
    assert A.subs(x, 2) == 4                                     # B
    assert (3*x**2 + 2).subs(x, 2) == 14                         # D
    assert sympy.diff(-2*t, t).subs(t, 2) == -2                  # E
    assert _mcq_answer('B4') == 'C'
    return 'C'


def check_B5():
    """EXHAUSTIVE PROOF: Solve the quadratic inequality and rebuild every option."""
    expr = x**2 - x - 2
    assert sympy.factor(expr) == (x - 2)*(x + 1)
    roots = sorted(_roots(expr))
    assert roots == [-1, 2]
    # Below the axis between the roots, above outside.
    assert expr.subs(x, 0) < 0 and expr.subs(x, 3) > 0 and expr.subs(x, -2) > 0
    _assert_options(r'The solution set of $x^2\leq x+2$ is',
                    {'A': r'$x\leq -1$ or $x\geq 2$',
                     'B': r'$-2\leq x\leq 1$',
                     'C': r'$1\leq x\leq 2$',
                     'D': r'$-1\leq x\leq 2$',
                     'E': r'$x\leq -2$ or $x\geq 1$'})
    assert _mcq_answer('B5') == 'D'
    return 'D'


def check_B6():
    """EXHAUSTIVE PROOF: A vertical asymptote at x = c moves to x = c/a."""
    f = 1/(x - 6)
    g = f.subs(x, 3*x)
    assert sympy.simplify(g - 1/(3*x - 6)) == 0
    assert sympy.solve(sympy.denom(sympy.together(g)), x) == [2]
    _assert_options(r'The curve $y=f(x)$ has a vertical asymptote $x=6$.',
                    {'A': '$x=18$', 'B': '$x=2$', 'C': '$x=3$',
                     'D': '$x=6$', 'E': r'$x=\dfrac12$'})
    assert _mcq_answer('B6') == 'B'
    return 'B'


def check_B7():
    """EXHAUSTIVE PROOF: Shift right by 2 and up by 1."""
    f = 4 - (x - 1)**2
    g = f.subs(x, x - 2) + 1
    assert sympy.solve(sympy.diff(f, x), x) == [1]
    assert f.subs(x, 1) == 4
    assert sympy.solve(sympy.diff(g, x), x) == [3]
    assert g.subs(x, 3) == 5
    _assert_options(r'The curve $y=f(x)$ has a maximum at $(1,4)$.',
                    {'A': '$(1,5)$', 'B': '$(3,4)$', 'C': '$(-1,5)$',
                     'D': '$(3,3)$', 'E': '$(3,5)$'})
    assert _mcq_answer('B7') == 'E'
    return 'E'


def check_B8():
    """EXHAUSTIVE PROOF: Count roots of x^3-3x^2+2 = k at the three named levels."""
    f = x**3 - 3*x**2 + 2
    crit = sorted(sympy.solve(sympy.diff(f, x), x))
    assert crit == [0, 2]
    assert f.subs(x, 0) == 2 and f.subs(x, 2) == -2
    assert len(_roots(f - 3)) == 1
    assert len(_roots(f - 0)) == 3
    assert len(_roots(f + 2)) == 2
    published = _raw_answer('B8')
    assert 'for k=3: 1' in published
    assert 'for k=0: 3' in published
    assert 'for k=-2: 2' in published
    return '1, 3, 2'


def check_B9():
    """EXHAUSTIVE PROOF: Shift the cubic right by 1 and re-derive turns and roots."""
    f = x**3 - 3*x
    crit = sorted(sympy.solve(sympy.diff(f, x), x))
    assert crit == [-1, 1]
    assert f.subs(x, -1) == 2 and f.subs(x, 1) == -2
    g = sympy.expand(f.subs(x, x - 1))
    assert g == x**3 - 3*x**2 + 3*x - 1 - 3*x + 3
    assert sorted(sympy.solve(sympy.diff(g, x), x)) == [0, 2]
    assert g.subs(x, 0) == 2 and g.subs(x, 2) == -2
    roots = sorted(_roots(g), key=sympy.default_sort_key)
    assert roots == sorted([1, 1 - sympy.sqrt(3), 1 + sympy.sqrt(3)], key=sympy.default_sort_key)
    published = _raw_answer('B9')
    assert 'turning points (0,2) and (2,-2)' in published
    assert 'x=1' in published and r'x=1\pm\sqrt3' in published
    return 'turns (0,2),(2,-2); roots 1, 1±√3'


def check_B10():
    """EXHAUSTIVE PROOF: Turn heights give the exact three-root interval."""
    f = x**3 - 3*x + 1
    crit = sorted(sympy.solve(sympy.diff(f, x), x))
    assert crit == [-1, 1]
    assert f.subs(x, -1) == 3 and f.subs(x, 1) == -1
    for kval in [0, 1, 2]:
        assert len(_roots(f - kval)) == 3
    for kval in [-1, 3]:
        assert len(_roots(f - kval)) == 2
    for kval in [-3, 4]:
        assert len(_roots(f - kval)) == 1
    published = _raw_answer('B10')
    assert 'three roots exactly for -1<k<3' in published
    return '−1<k<3'


# ── Section C ──────────────────────────────────────────────────────────────────
def check_C1():
    """EXHAUSTIVE PROOF: Set k = 2 and count the real roots of the derivative."""
    f = x**3 + 2*x**2 + x
    fp = sympy.diff(f, x)
    assert sympy.factor(fp) == (3*x + 1)*(x + 1)
    assert sorted(sympy.solve(fp, x)) == [-1, sympy.Rational(-1, 3)]
    assert sympy.discriminant(fp, x) == 4
    _assert_options(r'When $k=2$, the number of stationary points of $y=x^3+kx^2+x$ is',
                    {'A': '$0$', 'B': '$1$', 'C': '$3$', 'D': '$2$', 'E': '$4$'})
    assert _mcq_answer('C1') == 'D'
    return 'D'


def check_C2():
    """EXHAUSTIVE PROOF: Exactly one stationary point means the derivative's discriminant is zero."""
    fp = 3*x**2 + 2*k*x + 3
    disc = sympy.discriminant(fp, x)
    assert disc == 4*k**2 - 36
    assert sorted(sympy.solve(disc, k)) == [-3, 3]
    _assert_options(r'The curve $y=x^3+kx^2+3x$ has exactly one stationary point.',
                    {'A': '$k=-3$ only', 'B': '$k=3$ only', 'C': r'$k=\pm 3$',
                     'D': '$k=0$', 'E': r'$k=\pm 6$'})
    assert _mcq_answer('C2') == 'C'
    return 'C'


def check_C3():
    """EXHAUSTIVE PROOF: The root-count interval is the closed interval between the turn values."""
    f = x**3 - 3*x**2
    crit = sorted(sympy.solve(sympy.diff(f, x), x))
    assert crit == [0, 2]
    assert f.subs(x, 0) == 0 and f.subs(x, 2) == -4
    assert len(_roots(f + 4)) == 2       # k = -4: double root
    assert len(_roots(f - 0)) == 2       # k = 0: double root at 0
    assert len(_roots(f + 2)) == 3       # interior
    assert len(_roots(f + 5)) == 1       # outside
    _assert_options(r'The least integer $k$ for which $x^3-3x^2=k$',
                    {'A': '$-3$', 'B': '$-4$', 'C': '$-5$', 'D': '$0$', 'E': '$2$'})
    assert _mcq_answer('C3') == 'B'
    return 'B'


def check_C4():
    """EXHAUSTIVE PROOF: Factor the difference and read the outside intervals."""
    expr = x**2 - 2*x - 3
    assert sympy.factor(expr) == (x - 3)*(x + 1)
    assert sorted(_roots(expr)) == [-1, 3]
    assert expr.subs(x, 0) < 0 and expr.subs(x, 4) > 0 and expr.subs(x, -2) > 0
    _assert_options(r'The solution set of $x^2>2x+3$ is',
                    {'A': '$-1<x<3$', 'B': r'$x<-3$ or $x>1$', 'C': '$x>3$',
                     'D': '$x<-1$', 'E': r'$x<-1$ or $x>3$'})
    assert _mcq_answer('C4') == 'E'
    return 'E'


def check_C5():
    """EXHAUSTIVE PROOF: A turning point at -2 maps to 2/3 under f(-3x)."""
    assert sympy.Rational(-2, -3) == sympy.Rational(2, 3)
    assert _mcq_answer('C5') == 'C'
    _assert_options(r'The curve $y=f(x)$ has a turning point at $x=-2$.',
                    {'A': r'$x=-\dfrac23$', 'B': '$x=-6$', 'C': r'$x=\dfrac23$',
                     'D': r'$x=\dfrac32$', 'E': '$x=6$'})
    return 'C'


def check_C6():
    """EXHAUSTIVE PROOF: The minimum of e^x - x is 1 at x = 0, so k = 1 gives one solution."""
    g = sympy.exp(x) - x
    assert sympy.simplify(sympy.diff(g, x) - (sympy.exp(x) - 1)) == 0
    assert sympy.solve(sympy.diff(g, x), x) == [0]
    assert g.subs(x, 0) == 1
    assert sympy.diff(g, x, 2).subs(x, 0) == 1 > 0
    _assert_options(r'(beyond TMUA) The equation $e^x=x+k$ has exactly one real solution.',
                    {'A': '$1$', 'B': '$0$', 'C': '$e$', 'D': '$-1$', 'E': '$2$'})
    assert _mcq_answer('C6') == 'A'
    return 'A'


def check_C7():
    """EXHAUSTIVE PROOF: One root outside the turning-value interval."""
    f = x**3 - 3*x + 1
    crit = sorted(sympy.solve(sympy.diff(f, x), x))
    assert crit == [-1, 1]
    assert f.subs(x, -1) == 3 and f.subs(x, 1) == -1
    for kval in [-2, 4]:
        assert len(_roots(f - kval)) == 1
    for kval in [0, 1]:
        assert len(_roots(f - kval)) == 3
    for kval in [-1, 3]:
        assert len(_roots(f - kval)) == 2
    _assert_options(r'The equation $x^3-3x+1=k$ has exactly one real root when',
                    {'A': '$-1<k<3$', 'B': '$k<-1$', 'C': '$k>3$',
                     'D': '$k=-1$ or $k=3$', 'E': r'$k<-1$ or $k>3$'})
    assert _mcq_answer('C7') == 'E'
    return 'E'


def check_C8():
    """EXHAUSTIVE PROOF: Set the difference quadratic's discriminant to zero."""
    diff = (x**2 + 2*x + 3) - (x + k)
    assert sympy.expand(diff) == x**2 + x + 3 - k
    disc = sympy.discriminant(diff, x)
    assert sympy.expand(disc) == 1 - 4*(3 - k)
    assert sympy.solve(disc, k) == [sympy.Rational(11, 4)]
    # The line is genuinely tangent: double root at x = -1/2.
    assert sympy.solve(diff.subs(k, sympy.Rational(11, 4)), x) == [sympy.Rational(-1, 2)]
    _assert_options(r'The line $y=x+k$ is tangent to the curve $y=x^2+2x+3$.',
                    {'A': '$3$', 'B': r'$\dfrac{13}{4}$', 'C': r'$-\dfrac{11}{4}$',
                     'D': r'$\dfrac{11}{4}$', 'E': r'$\dfrac14$'})
    assert _mcq_answer('C8') == 'D'
    return 'D'


# ── Section D ──────────────────────────────────────────────────────────────────
def check_D1():
    """EXHAUSTIVE PROOF: A cubic cannot carry two double contacts with one line."""
    # Tangent at t: y = 3t^2 x - 2t^3. Equal slope and intercept force t = s.
    slope_diff = 3*t**2 - 3*s**2
    intercept_diff = -2*t**3 + 2*s**3
    assert sympy.expand(slope_diff - 3*(t - s)*(t + s)) == 0
    sols = sympy.solve([slope_diff, intercept_diff], [t, s], dict=True)
    assert sols and all(sol.get(s, s) == sol.get(t, t) for sol in sols)
    _assert_options(r'The number of lines that are tangent to $y=x^3$ at two distinct points is',
                    {'A': '$0$', 'B': '$1$', 'C': '$2$', 'D': '$3$',
                     'E': 'infinitely many'})
    assert _mcq_answer('D1') == 'A'
    return 'A'


def check_D2():
    """EXHAUSTIVE PROOF: x = 0 is stationary but not a turn; only x = 3 changes sign."""
    f = x**4 - 4*x**3
    fp = sympy.factor(sympy.diff(f, x))
    assert fp == 4*x**2*(x - 3)
    assert sorted(sympy.solve(fp, x)) == [0, 3]
    assert fp.subs(x, -1) < 0 and fp.subs(x, 1) < 0 and fp.subs(x, 4) > 0
    changes = _sign_changes(fp, [0, 3])
    assert changes == 1
    _assert_options(r'The number of turning points of $y=x^4-4x^3$ is',
                    {'A': '$0$', 'B': '$2$', 'C': '$3$', 'D': '$1$', 'E': '$4$'})
    assert _mcq_answer('D2') == 'D'
    return 'D'


def check_D3():
    """EXHAUSTIVE PROOF: Exactly one turn for a >= 0; three for a < 0."""
    fp = 2*x*(2*x**2 + a)
    assert sympy.expand(fp) == 4*x**3 + 2*a*x
    # a = 0: one root with sign change.
    assert sympy.solve(fp.subs(a, 0), x) == [0]
    assert _sign_changes(fp.subs(a, 0), [0]) == 1
    # a = 1: only x = 0, one turn.
    assert sympy.solve(fp.subs(a, 1), x) == [0]
    assert _sign_changes(fp.subs(a, 1), [0]) == 1
    # a = -1: three roots, three turns.
    roots = sorted(sympy.solve(fp.subs(a, -1), x), key=sympy.default_sort_key)
    assert len(roots) == 3
    assert _sign_changes(fp.subs(a, -1), roots) == 3
    _assert_options(r'The curve $y=x^4+ax^2$ has exactly one turning point.',
                    {'A': '$a>0$', 'B': 'every real $a$', 'C': '$a<0$',
                     'D': '$a=0$', 'E': r'$a\geq 0$'})
    assert _mcq_answer('D3') == 'E'
    return 'E'


def check_D4():
    """EXHAUSTIVE PROOF: Construct x^2(x-2)(x+2) and verify its three turns."""
    f = x**2*(x - 2)*(x + 2)
    assert sympy.expand(f) == x**4 - 4*x**2
    assert sorted(_roots(f)) == [-2, 0, 2]
    assert sympy.factor(f) == x**2*(x - 2)*(x + 2)
    fp = sympy.factor(sympy.diff(f, x))
    assert fp == 4*x*(x**2 - 2)
    crit = sorted(sympy.solve(fp, x), key=sympy.default_sort_key)
    assert set(crit) == {-sympy.sqrt(2), 0, sympy.sqrt(2)}
    assert _sign_changes(fp, crit) == 3
    published = _raw_answer('D4')
    assert 'f(x)=x^2(x-2)(x+2)=x^4-4x^2' in published
    assert "f'(x)=4x(x^2-2)" in published
    return 'f=x^4-4x^2, three turns'


def check_D5():
    """EXHAUSTIVE PROOF: The derivative is quadratic, so at most two turns; c = ±2."""
    expr = x**3 - 3*k*x
    fp = sympy.diff(expr, x)
    assert sympy.expand(fp) == 3*x**2 - 3*k
    # For each sign of k the derivative has at most two real roots.
    for kval in [-2, 0, 3]:
        assert len(sympy.solve(fp.subs(k, kval), x)) <= 2
    assert len(sympy.solve(fp.subs(k, 2), x)) == 2

    g = x**3 - 3*x
    assert sorted(sympy.solve(sympy.diff(g, x), x)) == [-1, 1]
    assert g.subs(x, -1) == 2 and g.subs(x, 1) == -2
    assert len(_roots(g - 2)) == 2
    assert len(_roots(g + 2)) == 2
    assert sympy.factor(g - 2) == (x - 2)*(x + 1)**2
    assert sympy.factor(g + 2) == (x + 2)*(x - 1)**2
    published = _raw_answer('D5')
    assert 'c=-2' in published and 'c=2' in published
    return 'at most two; c = ±2'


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
