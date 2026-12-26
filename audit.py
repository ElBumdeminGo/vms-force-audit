"""Exact checks of the sign of the force in the VMS electromagnetism appendix.

Units c = 1, except in coulomb_si(). Components are ordered (t, x, y, z).
Use only integers or fractions as inputs. No data files or packages required.
"""
from decimal import Decimal, localcontext
from fractions import Fraction as R
from math import isqrt


def dot(u, v):
    return sum(a * b for a, b in zip(u, v, strict=True))


def cross(u, v):
    x, y, z = u
    a, b, c = v
    return y * c - z * b, z * a - x * c, x * b - y * a


def metric(time=-1):
    """Diagonal of both the metric and its inverse."""
    if time not in (-1, 1):
        raise ValueError("time must be -1 or +1")
    return time, -time, -time, -time


def registered(E, B):
    """F with both indices down, as defined on pp. 1-2."""
    x, y, z = E
    a, b, c = B
    return ((0, x, y, z), (-x, 0, -c, b),
            (-y, c, 0, -a), (-z, -b, a, 0))


def from_potential(grad, time=-1):
    """Build F_ab = d_a A_b - d_b A_a from grad[a][b] = d_a A^b."""
    g = metric(time)
    return tuple(tuple(g[b] * grad[a][b] - g[a] * grad[b][a]
                       for b in range(4)) for a in range(4))


def lab_fields(grad):
    """Lab definitions used in the appendix on p. 4."""
    E = tuple(-grad[i][0] - grad[0][i] for i in (1, 2, 3))
    B = (grad[2][3] - grad[3][2], grad[3][1] - grad[1][3],
         grad[1][2] - grad[2][1])
    return E, B


def source_column(F, time=-1):
    """The three F^{i0} in the source equation. Raise both indices."""
    g = metric(time)
    return tuple(g[i] * g[0] * F[i][0] for i in (1, 2, 3))


def tensor_rate(F, v, q=1, time=-1):
    """Eq. (2-1). Multiply F^a_b by u^b / gamma = (1,v)."""
    if dot(v, v) >= 1:
        raise ValueError("a massive probe must have |v| < 1")
    g = metric(time)
    return tuple(q * g[i] * dot(row, (1, *v)) for i, row in enumerate(F))


def lab_rate(E, B, v, q=1):
    """The target of the split, Eqs. (2-2) and (2-3), power first."""
    return (q * dot(E, v),
            *(q * (e + b) for e, b in zip(E, cross(v, B), strict=True)))


def euler_rate(grad, v, q=1):
    """Independent path from Eqs. (2-4) to (2-7) without using F or cross().

    d p_i/dt = q (v_j d_i A^j - d_i Phi - (d_t + v_j d_j) A^i).
    """
    indices = (1, 2, 3)
    force = []
    for i in indices:
        dL = dot(v, grad[i][1:]) - grad[i][0]
        advected = grad[0][i] + sum(v[j-1] * grad[j][i] for j in indices)
        force.append(q * (dL - advected))
    return dot(v, force), *force


def smooth_source(x, a=1, time=-1):
    """An exact static radial source. epsilon_0 = 1 in this example only.

    Set A_0 = a/sqrt(1+r^2), A_i = 0. This realizes the printed source
    and component equations. The additional lab-potential definition is
    compared separately, since the full set is inconsistent for nonzero E.
    """
    r2 = dot(x, x)
    h = isqrt(1 + r2)
    if h*h != 1 + r2:
        raise ValueError("choose an integer point with integral sqrt(1+r^2)")
    # A^0 = g^00 A_0. Only spatial derivatives of A^0 are nonzero.
    grad = ((0, 0, 0, 0),) + tuple((-time * R(a * t, h**3), 0, 0, 0) for t in x)
    F = from_potential(grad, time)
    D = source_column(F, time)
    # Trace of the Jacobian of D from its three Cartesian derivatives.
    div = sum(R(a, h**3) - R(3 * a * t*t, h**5) for t in x)
    return grad, F, D, div


def coulomb_si():
    """Force magnitude in N using ONLY the input digits on p. 3."""
    with localcontext() as ctx:
        ctx.prec = 32
        e = Decimal("1.602176634e-19")
        eps = Decimal("8.8541878128e-12")
        r = Decimal("1e-9")
        pi = Decimal("3.141592653589793238462643383279502884")
        return e**2 / (4 * pi * eps * r**2)


def check(condition, label):
    if not condition:
        raise ArithmeticError(label)


def vector(values):
    return "(" + ", ".join(map(str, values)) + ")"


def main():
    zero = (0, 0, 0)
    grad, F, D, rho = smooth_source((2, 2, 4))
    check(F == registered(D, zero), "field components")
    check(rho == R(3, 3125), "source density")
    check(lab_fields(grad)[0] == tuple(-d for d in D), "potential check")
    cov = tensor_rate(F, zero)[1:]
    lab = lab_rate(D, zero, zero)[1:]
    check(cov == tuple(-d for d in lab) and cov != lab, "rest probe")
    print("Smooth source at x = (2, 2, 4), a = q = 1")
    print("  rho =", rho, "   F^(i0) =", vector(D))
    print("  force from (2-1)           ", vector(cov))
    print("  force from (2-2), E = F_0i ", vector(lab))
    print("  E from the same potential  ", vector(lab_fields(grad)[0]))

    # One local first derivative array exercises all six field components.
    G = ((0, 1, -2, 3), (4, 0, -1, 2), (5, 3, 0, -1), (6, 4, -2, 0))
    v = (R(1, 3), R(-1, 4), R(1, 5))
    E, B = lab_fields(G)
    target = lab_rate(E, B, v)
    check(target == euler_rate(G, v), "particle Lagrangian")
    raw = tensor_rate(registered(E, B), v)
    check(raw == tuple(-x for x in target), "moving probe")
    print("Moving probe (power, force x, y, z)")
    print("  tensor with registry       ", vector(raw))
    print("  lab and Euler-Lagrange     ", vector(target))
    for t in (-1, 1):
        field = from_potential(G, t)
        check(tensor_rate(field, v, time=t) == target, "consistent conventions")
        check(source_column(field, t) == tuple(t * e for e in E), "source sign")
    print("Both consistent convention controls agree with the lab law.")
    f = coulomb_si()
    print("Like elementary charges, separation 1 nm, outward positive")
    print(f"  printed source + (2-1)     {-f:+.9E} N")
    print(f"  Gauss + (2-2)              {f:+.9E} N")
    print("PASS: the mismatch is reproduced. This is a calculation, not a measurement.")


if __name__ == "__main__":
    main()
