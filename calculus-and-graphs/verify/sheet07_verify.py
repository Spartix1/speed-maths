import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
from pathlib import Path
import re
import sympy

from tools.latex_bridge import extract_tex_answers, parse_tex_math

TEX_PATH = Path(__file__).resolve().parent.parent / 'answers' / 'ans07.tex'
SHEET_PATH = Path(__file__).resolve().parent.parent / 'sheets' / 'sheet07.tex'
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
b = sympy.Symbol('b', real=True)
p = sympy.Symbol('p', real=True)
q = sympy.Symbol('q', real=True)
r = sympy.Symbol('r', real=True)
A = sympy.Symbol('A', positive=True)


def _roots(expr, var=x):
    """Distinct real roots of a polynomial, via real_roots for reliability."""
    poly = sympy.Poly(sympy.expand(expr), var)
    rs = sympy.real_roots(poly)
    return sorted(set(rs), key=sympy.default_sort_key)


def _count_roots(expr, var=x):
    """Number of distinct real roots of a polynomial."""
    return len(_roots(expr, var))


def _sign_changes(expr, points, var=x):
    """Count roots at which `expr` actually changes sign."""
    changes = 0
    for pt in points:
        left = expr.subs(var, pt - sympy.Rational(1, 100))
        right = expr.subs(var, pt + sympy.Rational(1, 100))
        if sympy.sign(left) != sympy.sign(right):
            changes += 1
    return changes


# ── Section A ──────────────────────────────────────────────────────────────────
def check_A1():
    """EXHAUSTIVE PROOF: Integrate the linear function over the stated interval."""
    val = sympy.integrate(6*x, (x, 1, 2))
    assert val == 9
    assert sympy.integrate(6*x, (x, 0, 1)) == 3
    assert _value('A1') == 9
    return '9'


def check_A2():
    """EXHAUSTIVE PROOF: Differentiate twice, then substitute x = -1."""
    f = x**3
    assert sympy.diff(f, x) == 3*x**2
    assert sympy.diff(f, x, 2) == 6*x
    assert sympy.diff(f, x, 2).subs(x, -1) == -6
    assert _value('A2') == -6
    return '-6'


def check_A3():
    """EXHAUSTIVE PROOF: Antidifferentiate and evaluate at both limits."""
    F = x**3 - 2*x**2
    assert sympy.diff(F, x) == 3*x**2 - 4*x
    assert F.subs(x, 2) - F.subs(x, 0) == 0
    assert _value('A3') == 0
    return '0'


def check_A4():
    """EXHAUSTIVE PROOF: The discriminant is negative, so no real root exists."""
    disc = sympy.discriminant(x**2 + 2*x + 5, x)
    assert disc == -16
    assert disc < 0
    assert _roots(x**2 + 2*x + 5) == []
    assert sympy.expand((x + 1)**2 + 4) == x**2 + 2*x + 5
    raw = _raw_answer('A4')
    assert '0 real roots' in raw
    return '0 real roots'


def check_A5():
    """EXHAUSTIVE PROOF: Differentiate the quartic twice and evaluate at 1."""
    f = x**4 - 2*x**3 + x**2
    fp = sympy.diff(f, x)
    fpp = sympy.diff(f, x, 2)
    assert sympy.expand(fp) == 4*x**3 - 6*x**2 + 2*x
    assert sympy.expand(fpp) == 12*x**2 - 12*x + 2
    assert fpp.subs(x, 1) == 2
    assert _value('A5') == 2
    return '2'


def check_A6():
    """EXHAUSTIVE PROOF: Build the line through both points and solve f' = 0."""
    slope = sympy.Rational(2 - (-2), 2 - 0)
    line = -2 + slope*x
    assert sympy.simplify(line - (2*x - 2)) == 0
    assert sympy.solve(line, x) == [1]
    assert _value('A6') == 1
    return '1'


def check_A7():
    """EXHAUSTIVE PROOF: The second derivative is positive, so the curve is convex."""
    f = 1/x
    fpp = sympy.diff(f, x, 2)
    assert sympy.simplify(fpp - 2/x**3) == 0
    assert all(fpp.subs(x, v) > 0 for v in [1, sympy.Rational(3, 2), 2, 3])
    raw = _raw_answer('A7')
    assert 'over-estimate' in raw
    return 'over-estimate'


def check_A8():
    """EXHAUSTIVE PROOF: For concave-down f, the tangent lies at or above the curve."""
    f = -x**2
    assert sympy.diff(f, x, 2) == -2
    tangent = f.subs(x, a) + sympy.diff(f, x).subs(x, a)*(x - a)
    gap = sympy.simplify(f - tangent)
    assert sympy.factor(gap) == -(x - a)**2
    assert sympy.solve(sympy.Eq(gap, 0), x) == [a]
    raw = _raw_answer('A8')
    assert 'above' in raw
    return 'above the curve'


def check_A9():
    """EXHAUSTIVE PROOF: Subtract the lower curve from the upper and integrate."""
    assert sympy.simplify((x - x**3).subs(x, sympy.Rational(1, 2))) > 0
    val = sympy.integrate(x - x**3, (x, 0, 1))
    assert val == sympy.Rational(1, 4)
    assert sympy.integrate(x, (x, 0, 1)) == sympy.Rational(1, 2)
    assert sympy.integrate(x**3, (x, 0, 1)) == sympy.Rational(1, 4)
    assert _value('A9') == sympy.Rational(1, 4)
    return '1/4'


def check_A10():
    """EXHAUSTIVE PROOF: Equal degrees give the ratio of leading coefficients."""
    f = (3*x**2 + 1)/(x**2 - 2)
    assert sympy.limit(f, x, sympy.oo) == 3
    assert sympy.limit(f, x, -sympy.oo) == 3
    assert sympy.limit(f - 3, x, sympy.oo) == 0
    raw = _raw_answer('A10')
    assert 'y=3' in raw
    return 'y=3'


# ── Section B ──────────────────────────────────────────────────────────────────
def check_B1():
    """EXHAUSTIVE PROOF: Split the modulus, solve both branches, and rebuild each count."""
    sols = sympy.solve(sympy.Eq(sympy.Abs(x**2 - 4), 5), x)
    assert sorted(sols) == [-3, 3]
    assert len(sols) == 2
    assert _count_roots(x**2 - 4 - 5) == 2                 # +5 branch
    assert _count_roots(x**2 - 4 + 5) == 0                 # -5 branch
    assert len([s for s in sols if s > 0]) == 1            # B: positive root only
    assert _count_roots(x**2 - 4 - 5) + 1 == 3             # C: one spurious root
    assert len([s for s in sols if s > 0]) + 3 == 4        # E: sign-slip on -5 branch
    _assert_options(r'How many distinct real solutions does $|x^2-4|=5$ have?',
                    {'A': '$0$', 'B': '$1$', 'C': '$3$', 'D': '$2$', 'E': '$4$'})
    assert _mcq_answer('B1') == 'D'
    return 'D'


def check_B2():
    """EXHAUSTIVE PROOF: Average rate equals instantaneous rate; rebuild every decoy."""
    f = x**2
    avg = sympy.simplify((f.subs(x, 3) - f.subs(x, 1))/(3 - 1))
    assert avg == 4
    sol = sympy.solve(sympy.Eq(sympy.diff(f, x), avg), x)
    assert sol == [2]
    assert sympy.solve(sympy.Eq(2*x, 2), x) == [1]          # B: average x-value
    assert sympy.solve(sympy.Eq(2*x, 5), x) == [sympy.Rational(5, 2)]  # C: average f-value
    assert sympy.diff(f, x).subs(x, 3) == 6                 # D: right endpoint
    assert sympy.solve(sympy.Eq(2*x, sympy.Rational(8, 3)), x) == [sympy.Rational(4, 3)]  # E
    _assert_options(r'For $f(x)=x^2$ on the interval $[1,3]$',
                    {'A': '$2$', 'B': '$1$', 'C': r'$\dfrac52$', 'D': '$3$', 'E': r'$\dfrac43$'})
    assert _mcq_answer('B2') == 'A'
    return 'A'


def check_B3():
    """EXHAUSTIVE PROOF: Factor f', test the sign on each interval, and rebuild the wrong unions."""
    f = x**3 - 6*x**2 + 9*x
    fp = sympy.factor(sympy.diff(f, x))
    assert sympy.expand(fp) == sympy.expand(3*(x - 1)*(x - 3))
    assert fp.subs(x, 0) > 0 and fp.subs(x, 2) < 0 and fp.subs(x, 4) > 0
    assert sympy.solve(sympy.Eq(fp, 0), x) == [1, 3]
    assert fp.subs(x, sympy.Rational(3, 2)) < 0
    assert fp.subs(x, sympy.Rational(1, 2)) > 0
    _assert_options(r'The function $f(x)=x^3-6x^2+9x$ is decreasing exactly when',
                    {'A': '$x<1$', 'B': '$x>3$', 'C': '$x<1$ or $x>3$',
                     'D': '$0<x<3$', 'E': '$1<x<3$'})
    assert _mcq_answer('B3') == 'E'
    return 'E'


def check_B4():
    """EXHAUSTIVE PROOF: Subtract the tangent from the curve and integrate the square."""
    f = x**2
    tangent = f.subs(x, 1) + sympy.diff(f, x).subs(x, 1)*(x - 1)
    assert sympy.expand(tangent) == 2*x - 1
    diff = sympy.expand(f - tangent)
    assert sympy.expand(diff) == sympy.expand((x - 1)**2)
    val = sympy.integrate(diff, (x, 0, 1))
    assert val == sympy.Rational(1, 3)
    assert sympy.integrate(x - x**2, (x, 0, 1)) == sympy.Rational(1, 6)       # A: chord
    assert sympy.integrate(x - (2*x - 1), (x, 0, 1)) == sympy.Rational(1, 2)  # C: swapped
    assert sympy.integrate(1 - x**2, (x, 0, 1)) == sympy.Rational(2, 3)       # D: y=1
    assert sympy.Rational(1, 3) + sympy.Rational(1, 2) == sympy.Rational(5, 6)  # E: added
    _assert_options(r'The region bounded by $y=x^2$, its tangent at $x=1$, and the $y$-axis has area',
                    {'A': r'$\dfrac16$', 'B': r'$\dfrac13$', 'C': r'$\dfrac12$',
                     'D': r'$\dfrac23$', 'E': r'$\dfrac56$'})
    assert _mcq_answer('B4') == 'B'
    return 'B'


def check_B5():
    """EXHAUSTIVE PROOF: Use linearity and rebuild each coefficient slip."""
    If, Ig = sympy.Integer(5), sympy.Integer(3)
    val = 2*If - 3*Ig
    assert val == 1
    assert 3*Ig - 2*If == -1                                # A: swapped coefficients
    assert 2*If - 2*Ig == 4                                 # B: used 2g
    assert 2*If - Ig == 7                                   # C: subtracted g once
    assert 2*If + 3*Ig == 19                                # D: added
    _assert_options(r'Given $\displaystyle\int_0^2 f(x)\,dx=5$',
                    {'A': '$-1$', 'B': '$4$', 'C': '$7$', 'D': '$19$', 'E': '$1$'})
    assert _mcq_answer('B5') == 'E'
    return 'E'


def check_B6():
    """EXHAUSTIVE PROOF: product rule plus chain rule at x = 1; rebuild every
    wrong gradient (no product rule, first term only, dropped denominator,
    divided by x^2+3)."""
    f = x*sympy.sqrt(x**2 + 3)
    fp = sympy.simplify(sympy.diff(f, x))
    assert sympy.simplify(fp - (2*x**2 + 3)/sympy.sqrt(x**2 + 3)) == 0
    assert fp.subs(x, 1) == sympy.Rational(5, 2)
    assert sympy.simplify((x*sympy.diff(sympy.sqrt(x**2 + 3), x)).subs(x, 1)) \
        == sympy.Rational(1, 2)                                        # B: no product rule
    assert sympy.sqrt(x**2 + 3).subs(x, 1) == 2                        # C: first term only
    assert (2*x**2 + 3).subs(x, 1) == 5                                # D: dropped denominator
    assert ((2*x**2 + 3)/(x**2 + 3)).subs(x, 1) == sympy.Rational(5, 4)  # E: wrong divisor
    _assert_options(r'The gradient of $y=x\sqrt{x^2+3}$ at $x=1$ is',
                    {'A': r'$\dfrac52$', 'B': r'$\dfrac12$', 'C': '$2$',
                     'D': '$5$', 'E': r'$\dfrac54$'})
    assert _mcq_answer('B6') == 'A'
    return 'A'


def check_B7():
    """EXHAUSTIVE PROOF: substitute u = x^2+x, change the limits, integrate u^2;
    rebuild every wrong value (old limits, dropped x^2 term, doubled, no /3)."""
    f = (2*x + 1)*(x**2 + x)**2
    assert sympy.expand(f) == 2*x**5 + 5*x**4 + 4*x**3 + x**2
    u = x**2 + x
    assert sympy.diff(u, x) == 2*x + 1
    val = sympy.integrate(f, (x, 0, 1))
    assert val == sympy.Rational(8, 3)
    t = sympy.Symbol('t')
    assert sympy.integrate(t**2, (t, 0, 1)) == sympy.Rational(1, 3)     # A: old limits
    assert sympy.integrate(sympy.expand(f) - x**2, (x, 0, 1)) \
        == sympy.Rational(7, 3)                                        # B: dropped x^2 term
    assert 2*val == sympy.Rational(16, 3)                              # D: doubled
    assert 3*val == 8                                                  # E: no /3
    _assert_options(r'$\displaystyle\int_0^1 (2x+1)(x^2+x)^2\,dx$ equals',
                    {'A': r'$\dfrac13$', 'B': r'$\dfrac73$', 'C': r'$\dfrac83$',
                     'D': r'$\dfrac{16}{3}$', 'E': '$8$'})
    assert _mcq_answer('B7') == 'C'
    return 'C'


def check_B8():
    """EXHAUSTIVE PROOF: Positive derivative gives uniqueness; a sign change gives existence."""
    f = x**3 + 4*x - 3
    fp = sympy.diff(f, x)
    assert sympy.simplify(fp - (3*x**2 + 4)) == 0
    assert all(fp.subs(x, v) > 0 for v in [-10, -1, 0, 1, 10])
    assert f.subs(x, 0) == -3 and f.subs(x, 1) == 2
    assert f.subs(x, 0) < 0 < f.subs(x, 1)
    assert _count_roots(f) == 1
    raw = _raw_answer('B8')
    assert 'exactly one real root' in raw
    return 'exactly one real root'


def check_B9():
    """EXHAUSTIVE PROOF: leading coefficient 2 fixes f' up to nothing, then f(0) fixes C.
    Also shows that without the leading-coefficient condition the answer is not unique."""
    fp = 6*(x + 1)*(x - 2)
    f = sympy.integrate(fp, x) + 3
    assert sympy.expand(sympy.diff(f, x)) == sympy.expand(fp)
    assert sympy.expand(f) == 2*x**3 - 3*x**2 - 12*x + 3
    assert sympy.Poly(f, x).LC() == 2
    assert f.subs(x, 0) == 3
    assert sorted(sympy.solve(sympy.Eq(sympy.diff(f, x), 0), x)) == [-1, 2]
    # the same stationary points and f(0)=3 for any k: the stem needs the LC condition
    for k in (1, 3, 6):
        g = sympy.integrate(k*(x + 1)*(x - 2), x) + 3
        assert sorted(sympy.solve(sympy.Eq(sympy.diff(g, x), 0), x)) == [-1, 2]
        assert g.subs(x, 0) == 3
        if k != 6:
            assert sympy.expand(g) != sympy.expand(f)
    raw = _raw_answer('B9')
    assert '2x^3-3x^2-12x+3' in raw
    return '2x^3-3x^2-12x+3'


def check_B10():
    """EXHAUSTIVE PROOF: Split at the root and add the two absolute areas."""
    assert _roots(x**2 - 4) == [-2, 2]
    left = sympy.integrate(4 - x**2, (x, 0, 2))
    right = sympy.integrate(x**2 - 4, (x, 2, 3))
    assert left == sympy.Rational(16, 3)
    assert right == sympy.Rational(7, 3)
    assert left + right == sympy.Rational(23, 3)
    assert sympy.integrate(x**2 - 4, (x, 0, 3)) == -3
    assert _value('B10') == sympy.Rational(23, 3)
    return '23/3'


# ── Section C ──────────────────────────────────────────────────────────────────
def check_C1():
    """EXHAUSTIVE PROOF: Turning values decide the three-root window; test both endpoints."""
    f = x**3 - 6*x**2 + 9*x
    fp = sympy.factor(sympy.diff(f, x))
    assert sympy.expand(fp) == sympy.expand(3*(x - 1)*(x - 3))
    assert f.subs(x, 1) == 4 and f.subs(x, 3) == 0
    assert sympy.diff(f, x, 2).subs(x, 1) == -6
    assert sympy.diff(f, x, 2).subs(x, 3) == 6
    assert _count_roots(f - 2) == 3
    assert _count_roots(f) == 2                              # k = 0: touching endpoint
    assert _count_roots(f - 4) == 2                          # k = 4: touching endpoint
    assert _count_roots(f + 1) == 1                          # k = -1: below the minimum
    _assert_options(r'The equation $x^3-6x^2+9x=k$ has three distinct real roots exactly when',
                    {'A': r'$0\leq k\leq 4$', 'B': '$0<k<4$',
                     'C': '$k<0$ or $k>4$', 'D': '$k>4$', 'E': '$0<k<3$'})
    assert _mcq_answer('C1') == 'B'
    return 'B'


def check_C2():
    """EXHAUSTIVE PROOF: A positive quadratic is positive for all x iff its discriminant is negative."""
    disc = sympy.discriminant(x**2 - 2*a*x + 4, x)
    assert sympy.expand(disc) == 4*a**2 - 16
    assert sympy.solve(sympy.Eq(disc, 0), a) == [-2, 2]
    sol = sympy.solveset(disc < 0, a, domain=sympy.S.Reals)
    assert sol == sympy.Interval.open(-2, 2)
    # Endpoint a = 2 gives a double root, so the quadratic is 0 there, not > 0.
    assert sympy.factor((x**2 - 4*x + 4)) == (x - 2)**2
    assert (x**2 - 4*x + 4).subs(x, 2) == 0
    _assert_options(r'The inequality $x^2-2ax+4>0$ holds for every real $x$ exactly when',
                    {'A': '$a<-2$ or $a>2$', 'B': r'$-2\leq a\leq 2$',
                     'C': '$a>2$', 'D': '$-2<a<2$', 'E': '$-4<a<4$'})
    assert _mcq_answer('C2') == 'D'
    return 'D'


def check_C3():
    """EXHAUSTIVE PROOF: tangent at x = 1 to x^3-x^2, factor the difference and
    integrate across both intersections; rebuild every wrong area."""
    f = x**3 - x**2
    tangent = f.subs(x, 1) + sympy.diff(f, x).subs(x, 1)*(x - 1)
    assert sympy.expand(tangent) == x - 1
    diff = sympy.expand(f - tangent)
    assert diff == x**3 - x**2 - x + 1
    assert sympy.factor(diff) == (x - 1)**2*(x + 1)
    assert sorted(sympy.solve(diff, x)) == [-1, 1]
    val = sympy.integrate(diff, (x, -1, 1))
    assert val == sympy.Rational(4, 3)
    assert sympy.integrate(diff, (x, 0, 1)) == sympy.Rational(5, 12)    # B: lower limit 0
    assert val/2 == sympy.Rational(2, 3)                                # C: halved
    assert sympy.integrate(diff, (x, -1, 0)) == sympy.Rational(11, 12)  # D: lower-limit value
    _assert_options(r'The area of the region enclosed by $y=x^3-x^2$ and its tangent at $x=1$ is',
                    {'A': '$0$', 'B': r'$\dfrac{5}{12}$', 'C': r'$\dfrac23$',
                     'D': r'$\dfrac{11}{12}$', 'E': r'$\dfrac43$'})
    assert _mcq_answer('C3') == 'E'
    return 'E'


def check_C4():
    """EXHAUSTIVE PROOF: Solve f' = 9 and check both contacts, plus the stationary decoys."""
    f = x**3 - 3*x**2 + 2
    fp = sympy.diff(f, x)
    assert sympy.expand(fp) == 3*x**2 - 6*x
    contacts = sympy.solve(sympy.Eq(fp, 9), x)
    assert sorted(contacts) == [-1, 3]
    assert fp.subs(x, 3) == 9 and fp.subs(x, -1) == 9
    assert sorted(sympy.solve(sympy.Eq(fp, 0), x)) == [0, 2]   # D: stationary points
    t3 = f.subs(x, 3) + 9*(x - 3)
    tm1 = f.subs(x, -1) + 9*(x + 1)
    assert sympy.expand(t3) == 9*x - 25
    assert sympy.expand(tm1) == 9*x + 7
    _assert_options(r'The tangents to $y=x^3-3x^2+2$ with gradient $9$ touch the curve at',
                    {'A': '$x=3$ only', 'B': '$x=-1$ only',
                     'C': '$x=3$ or $x=-1$', 'D': '$x=0$ or $x=2$',
                     'E': '$x=3$ or $x=0$'})
    assert _mcq_answer('C4') == 'C'
    return 'C'


def check_C5():
    """EXHAUSTIVE PROOF: Factor f, locate the touching point, and refute line 4 twice."""
    f = x**3 - 3*x + 2
    assert sympy.factor(f) == (x - 1)**2*(x + 2)
    assert _roots(f) == [-2, 1]
    assert _count_roots(f) == 2
    assert f.subs(x, 1) == 0 and sympy.diff(f, x).subs(x, 1) == 0
    assert f.subs(x, 2) > 0 and f.subs(x, 10) > 0
    assert _sign_changes(f, [-2]) == 1
    assert _sign_changes(f, [1]) == 0
    _assert_options(r'Let $f(x)=x^3-3x+2$.',
                    {'A': 'line 1', 'B': 'line 2', 'C': 'line 3',
                     'D': 'line 4', 'E': 'there is no flaw'})
    assert _mcq_answer('C5') == 'D'
    return 'D'


def check_C6():
    """EXHAUSTIVE PROOF: Build the cubic from its turning x-values and both heights."""
    def turning(f):
        pts = sympy.solve(sympy.diff(f, x), x)
        return [(pt, f.subs(x, pt), sympy.diff(f, x, 2).subs(x, pt)) for pt in pts]
    correct = x**3 - 3*x**2 + 3
    assert sorted(turning(correct), key=lambda z: z[0]) == [
        (0, 3, -6), (2, -1, 6)]
    assert turning(x**3 - 3*x**2 + 2)[0][1] == 2            # B: max 2
    assert turning(x**3 - 6*x**2 + 9*x)[0][0] == 1           # C: turns at 1,3
    assert turning(x**3 - 3*x**2 - 3)[0][1] == -3            # D: max -3
    e = turning(x**3 + 3*x**2 + 3)
    assert sorted(e, key=lambda z: z[0]) == [(-2, 7, -6), (0, 3, 6)]  # E: min at 0
    _assert_options(r'Which cubic has a local maximum at $(0,3)$ and a local minimum at $(2,-1)$?',
                    {'A': '$y=x^3-3x^2+3$', 'B': '$y=x^3-3x^2+2$',
                     'C': '$y=x^3-6x^2+9x$', 'D': '$y=x^3-3x^2-3$',
                     'E': '$y=x^3+3x^2+3$'})
    assert _mcq_answer('C6') == 'A'
    return 'A'


def check_C7():
    """EXHAUSTIVE PROOF: Build the tangent, impose the point, and keep the degenerate root."""
    tangent = 3*a**2*x - 2*a**3
    assert sympy.expand(tangent.subs(x, 1)) == 3*a**2 - 2*a**3
    assert sympy.expand(sympy.factor(3*a**2 - 2*a**3)) == sympy.expand(a**2*(3 - 2*a))
    assert sympy.solve(sympy.Eq(3*a**2 - 2*a**3, 0), a) == [0, sympy.Rational(3, 2)]
    assert tangent.subs(a, 0) == 0
    assert sympy.expand(tangent.subs(a, sympy.Rational(3, 2))) == sympy.Rational(27, 4)*x - sympy.Rational(27, 4)
    assert tangent.subs({a: sympy.Rational(3, 2), x: 1}) == 0
    _assert_options(r'The tangent to $y=x^3$ at $x=a$ passes through $(1,0)$',
                    {'A': '$a=0$ only', 'B': r'$a=\dfrac32$ only',
                     'C': r'$a=0$ or $a=\dfrac32$', 'D': '$a=1$ only',
                     'E': 'there is no real $a$'})
    assert _mcq_answer('C7') == 'C'
    return 'C'


def check_C8():
    """EXHAUSTIVE PROOF: Recover each panel's function and match roots, touches and intercepts."""
    preamble = PREAMBLE_PATH.read_text(encoding='utf-8')
    sheet = SHEET_PATH.read_text(encoding='utf-8')
    for name in 'ABCDE':
        assert r'\newcommand{\cgSevenCsix' + name + '}' in preamble
        assert r'\cgSevenCsix' + name in sheet
    assert r'\cgSevenCsixA' in preamble and r'0.25*((\x*\x-1)*(\x*\x-4))' in preamble
    assert r'\cgSevenCsixB' in preamble and r'(\x*\x-1)*(\x*\x-1)' in preamble
    assert r'\cgSevenCsixC' in preamble and r'((\x*\x-4)*(\x*\x-4))/16' in preamble
    assert r'\cgSevenCsixD' in preamble and r'1-(\x*\x*\x*\x)/4' in preamble
    assert r'\cgSevenCsixE' in preamble and r'(\x*\x*(\x*\x-2))/2' in preamble
    assert r'\textbf{A}' in sheet and r'\textbf{E}' in sheet
    panels = {
        'A': (x**2 - 1)*(x**2 - 4)/4,
        'B': (x**2 - 1)**2,
        'C': (x**2 - 4)**2/16,
        'D': 1 - x**4/4,
        'E': x**2*(x**2 - 2)/2,
    }
    assert _roots(panels['A']) == [-2, -1, 1, 2]
    assert _roots(panels['B']) == [-1, 1]
    assert _roots(panels['C']) == [-2, 2]
    assert _roots(panels['D']) == [-sympy.sqrt(2), sympy.sqrt(2)]
    assert set(_roots(panels['E'])) == {-sympy.sqrt(2), 0, sympy.sqrt(2)}
    assert panels['A'].subs(x, 0) == 1
    assert panels['B'].subs(x, 0) == 1
    assert panels['C'].subs(x, 0) == 1
    assert panels['D'].subs(x, 0) == 1
    assert panels['E'].subs(x, 0) == 0
    # B is the only panel with y-intercept 1 whose distinct roots are exactly +-1.
    matches = [name for name, f in panels.items()
               if f.subs(x, 0) == 1 and _roots(f) == [-1, 1]]
    assert matches == ['B']
    assert sympy.diff(panels['B'], x).subs(x, 0) == 0
    assert panels['B'].subs(x, 0) == 1
    assert _mcq_answer('C8') == 'B'
    return 'B'


# ── Section D ──────────────────────────────────────────────────────────────────
def check_D1():
    """EXHAUSTIVE PROOF: Two positive u-values give four roots; test both boundaries."""
    def count(kval):
        return _count_roots(x**4 - 2*x**2 - kval)
    assert count(sympy.Rational(-1, 2)) == 4
    assert count(-1) == 2                                    # endpoint: u-values coincide
    assert count(0) == 3                                     # endpoint: u = 0 gives one x
    assert count(1) == 2
    assert count(sympy.Rational(-3, 2)) == 0
    sols = sympy.solve(sympy.Eq(u**2 - 2*u - k, 0), u)
    assert set(sols) == {1 - sympy.sqrt(k + 1), 1 + sympy.sqrt(k + 1)}
    cond = sympy.reduce_inequalities([1 - sympy.sqrt(k + 1) > 0, k > -1], k)
    assert cond.subs(k, sympy.Rational(-1, 2)) == True
    assert cond.subs(k, -1) == False and cond.subs(k, 0) == False
    _assert_options(r'The equation $x^4-2x^2=k$ has four distinct real roots exactly when',
                    {'A': '$-1<k<0$', 'B': r'$-1\leq k\leq 0$',
                     'C': '$0<k<1$', 'D': '$k<-1$', 'E': '$-1<k<1$'})
    assert _mcq_answer('D1') == 'A'
    return 'A'


def check_D2():
    """EXHAUSTIVE PROOF: Set the inner input equal to the old maximum's x-coordinate."""
    assert sympy.solve(sympy.Eq(2*x - 4, 2), x) == [3]
    assert sympy.solve(sympy.Eq(2*(x - 4), 2), x) == [5]      # A: shift before scaling
    old_x, old_y = sympy.Integer(2), sympy.Integer(5)
    assert old_x + 4 == 6                                    # B: ignored the factor 2
    assert sympy.solve(sympy.Eq(2*x, 2), x) == [1]            # C: sign slip
    assert 2*old_y == 10                                     # E: doubled height
    _assert_options(r'The function $f$ has a local maximum at $(2,5)$',
                    {'A': '$(5,5)$', 'B': '$(6,5)$', 'C': '$(1,5)$',
                     'D': '$(3,5)$', 'E': '$(3,10)$'})
    assert _mcq_answer('D2') == 'D'
    return 'D'


def check_D3():
    """EXHAUSTIVE PROOF: All three turning values are negative, so each outer branch crosses once."""
    g = x**4 - 2*x**2 - 1
    gp = sympy.factor(sympy.diff(g, x))
    assert gp == 4*x*(x - 1)*(x + 1)
    assert g.subs(x, -1) == -2 and g.subs(x, 0) == -1 and g.subs(x, 1) == -2
    assert max(g.subs(x, -1), g.subs(x, 0), g.subs(x, 1)) < 0
    assert sympy.limit(g, x, sympy.oo) == sympy.oo
    assert sympy.limit(g, x, -sympy.oo) == sympy.oo
    assert _count_roots(g) == 2
    roots = _roots(g)
    assert all(sympy.simplify(rt**2 - (1 + sympy.sqrt(2))) == 0 for rt in roots)
    assert len(roots) == 2 and sympy.simplify(roots[0] + roots[1]) == 0
    assert all(sympy.simplify(rt**2 - (1 + sympy.sqrt(2))) == 0 for rt in roots)
    raw = _raw_answer('D3')
    assert 'exactly two' in raw and r'1+\sqrt2' in raw
    return 'two roots: +-sqrt(1+sqrt2)'


def check_D4():
    """EXHAUSTIVE PROOF: Integrate k(x^3-x), impose both heights, and verify three turns."""
    f = 3*(x**2 - 1)**2
    assert sympy.expand(f) == 3*x**4 - 6*x**2 + 3
    fp = sympy.factor(sympy.diff(f, x))
    assert fp == 12*x*(x - 1)*(x + 1)
    assert sorted(sympy.solve(sympy.Eq(fp, 0), x)) == [-1, 0, 1]
    assert f.subs(x, 0) == 3
    assert f.subs(x, 1) == 0 and f.subs(x, -1) == 0
    assert sympy.diff(f, x, 2).subs(x, 0) == -12
    assert sympy.diff(f, x, 2).subs(x, 1) == 24
    assert sympy.diff(f, x, 2).subs(x, -1) == 24
    raw = _raw_answer('D4')
    assert '3(x^2-1)^2' in raw and '3x^4-6x^2+3' in raw
    return '3(x^2-1)^2'


def check_D5():
    """EXHAUSTIVE PROOF: Expand the midpoint-chord gap and the trapezium error symbolically."""
    m = (a + b)/2
    fm = p*m**2 + q*m + r
    avg = (p*a**2 + q*a + r + p*b**2 + q*b + r)/2
    gap = sympy.factor(sympy.simplify(fm - avg))
    assert sympy.simplify(gap - (-p*(b - a)**2/4)) == 0
    T = (b - a)*(p*a**2 + q*a + r + p*b**2 + q*b + r)/2
    I = sympy.integrate(p*x**2 + q*x + r, (x, a, b))
    err = sympy.factor(sympy.simplify(T - I))
    assert sympy.simplify(err - p*(b - a)**3/6) == 0
    assert sympy.simplify(err - p*(b - a)**3/6) == 0
    # For p < 0 and b > a the error is strictly negative.
    sample = err.subs({p: -2, q: 3, r: 1, a: 0, b: 2})
    assert sample == sympy.Rational(-8, 3)
    assert sample < 0
    assert T.subs({p: -2, q: 3, r: 1, a: 0, b: 2}) < I.subs({p: -2, q: 3, r: 1, a: 0, b: 2})
    raw = _raw_answer('D5')
    assert 'p(b-a)^3' in raw and 'underestimates' in raw
    return 'error p(b-a)^3/6 < 0'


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
