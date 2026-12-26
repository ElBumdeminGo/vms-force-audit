"""Independent controls and counterexamples. Run python -m unittest -v."""
from decimal import Decimal
from fractions import Fraction as R
from itertools import product
import unittest

import audit as a

REST = (0, 0, 0)
VELOCITIES = (REST, (R(2, 3), 0, 0), (0, R(-1, 4), 0),
              (0, 0, R(3, 7)), (R(-2, 5), R(1, 2), R(1, 3)))


def neg(v):
    return tuple(-x for x in v)


class ForceTests(unittest.TestCase):
    def test_signed_rest_force_not_just_magnitude(self):
        # Positive source and positive probe to its right.
        F = a.registered((1, 0, 0), REST)
        self.assertEqual(a.source_column(F), (1, 0, 0))
        self.assertEqual(a.tensor_rate(F, REST), (0, -1, 0, 0))
        self.assertEqual(a.lab_rate((1, 0, 0), REST, REST), (0, 1, 0, 0))
        self.assertEqual(a.tensor_rate(F, REST, q=-1), (0, 1, 0, 0))

    def test_magnetic_orientation(self):
        # v along x, B along z. x cross z = -y.
        v = (R(1, 2), 0, 0)
        B = (0, 0, 4)
        self.assertEqual(a.lab_rate(REST, B, v), (0, 0, -2, 0))
        self.assertEqual(a.tensor_rate(a.registered(REST, B), v), (0, 0, 2, 0))

    def test_six_component_grid_and_power(self):
        for fields in product((-1, 0, 1), repeat=6):
            E, B = fields[:3], fields[3:]
            F = a.registered(E, B)
            for v in VELOCITIES:
                target = a.lab_rate(E, B, v)
                actual = a.tensor_rate(F, v)
                self.assertEqual(actual, neg(target))
                self.assertEqual(actual[0], a.dot(v, actual[1:]))
                self.assertEqual(a.tensor_rate(F, v, time=1), target)

    def test_field_derivatives_and_lagrangian(self):
        # Test each basis element of d_mu A^nu, then a dense combination.
        gradients = [tuple(tuple(int(4*i+j == n) for j in range(4))
                           for i in range(4)) for n in range(16)]
        gradients.append(((1, 0, 2, 6), (-3, 1, 0, 1),
                          (5, 4, -9, 0), (0, 2, 3, -1)))
        for grad in gradients:
            E, B = a.lab_fields(grad)
            self.assertEqual(a.from_potential(grad, time=1), a.registered(E, B))
            self.assertEqual(a.from_potential(grad), a.registered(neg(E), neg(B)))
            for v in VELOCITIES:
                law = a.lab_rate(E, B, v, q=-3)
                self.assertEqual(a.euler_rate(grad, v, q=-3), law)
                for s in (-1, 1):
                    F = a.from_potential(grad, time=s)
                    self.assertEqual(a.tensor_rate(F, v, q=-3, time=s), law)
                    self.assertEqual(a.source_column(F, time=s), E if s == 1 else neg(E))

    def test_smooth_source(self):
        for x in [(2, 2, 4), (1, 1, 1), (-2, 4, -2), (0, 0, 0)]:
            for strength in (R(1, 17), R(-2, 3)):
                grad, F, D, rho = a.smooth_source(x, strength)
                h = a.isqrt(1 + sum(xi * xi for xi in x))
                self.assertEqual(D, tuple(strength * xi / h**3 for xi in x))
                self.assertEqual(rho, 3 * strength / h**5)
                self.assertEqual(a.lab_fields(grad), (neg(D), REST))
                self.assertEqual(a.tensor_rate(F, REST)[1:], neg(D))

    def test_equal_and_opposite_flux(self):
        # On a sphere the common factor 4*pi cancels. kQ=7, q=2.
        for r in (1, 3, 10**6):
            E = (R(7, r*r), 0, 0)
            F = a.registered(E, REST)
            self.assertEqual(r*r * a.tensor_rate(F, REST, q=2)[1], -14)
            self.assertEqual(r*r * a.lab_rate(E, REST, REST, q=2)[1], 14)

    def test_si_scale(self):
        f = a.coulomb_si()
        self.assertEqual(f.quantize(Decimal("1e-12")), Decimal("2.31e-10"))
        self.assertTrue(Decimal("2.30707755e-10") < f < Decimal("2.30707756e-10"))

    def test_zero_charge_and_zero_field(self):
        for v in VELOCITIES:
            self.assertEqual(a.tensor_rate(a.registered(REST, REST), v), (0,)*4)
            self.assertEqual(a.tensor_rate(a.registered((1, 2, 3), REST), v, 0), (0,)*4)

    def test_domain(self):
        with self.assertRaises(ValueError):
            a.tensor_rate(a.registered(REST, REST), (1, 0, 0))
        with self.assertRaises(ValueError):
            a.metric(0)
        with self.assertRaises(ValueError):
            a.smooth_source((1, 1, 0))


if __name__ == "__main__":
    unittest.main()
