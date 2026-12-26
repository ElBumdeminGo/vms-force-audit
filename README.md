# Which way does the probe move?

**A positive probe at rest near a positive charge should accelerate outward.** In the VMS electromagnetism appendix the tensor equations as printed give an inward force. The laboratory equations in the same appendix give the usual outward force. Both routes give the published magnitude.

[Read the four-page note](force-audit.pdf) · [Run the calculation](audit.py) · [Inspect the solver checks](force.smt2)

## The test

The [VMS Challenge](https://vms-institute.org/challenge/) asks whether a published result follows from the stated premises. This analysis tests one inference in V. Waters, [VMS](https://doi.org/10.5281/zenodo.17239587) (2025), [Electromagnetism Math Appendix](https://vms-institute.org/theory/electromagnetism-math-appendix/), §2, pp. 3–4, Eq. (2-1) to Eq. (2-2). It follows the sign through to the static Coulomb example on p. 3.

For two positive elementary charges separated by 1 nm, take outward as positive. These are calculations with the source's input digits.

| Route | Signed radial force | Direction |
| --- | ---: | --- |
| Published tensor source and four-force | −2.30708 × 10⁻¹⁰ N | Toward the source |
| Laboratory Gauss law and particle Lagrangian | +2.30708 × 10⁻¹⁰ N | Away from the source |

## Where the sign enters

Set $c=1$ as in the covariant calculation. Keep the printed metric $(-,+,+,+)$, the current $J^0=\rho$ and the two printed equations

$$
\partial_\mu F^{\mu\nu}=\mu_0 J^\nu, \qquad
\frac{dp^\mu}{d\tau}=qF^\mu{}_{\nu}u^\nu.
$$

Write $D_i=F^{i0}$ for the spatial entries of the tensor's time column. Antisymmetry makes $F^{00}=0$. The source equation gives $\nabla\cdot\mathbf D=\rho/\varepsilon_0$. At rest $u^0=1$ and $dt=d\tau$. Lowering the time index gives

$$
f^i=q F^i{}_{0}=q g_{00}F^{i0}=-qD_i.
$$

Integrate over any closed surface enclosing charge $Q$. At each point imagine placing a resting probe of charge $q$. The outward flux of its force is $-qQ/\varepsilon_0$. The appendix's lab law gives $+qQ/\varepsilon_0$. For nonzero $qQ$ both cannot hold. This argument does not require spherical symmetry, a singular charge or a choice of sign for the name “electric field.”

[The note](force-audit.pdf) gives a smooth source, shows why the potential definitions do not remove the conflict and checks two consistent repairs. For example, switching the signature in this block to $(+,-,-,-)$ brings the tensor pair into agreement with [Tong’s treatment, §§5.1 and 5.4](https://www.damtp.cam.ac.uk/user/tong/em/em4.pdf). Keeping the original metric instead requires coordinated changes to the field components and source equation.

**Scope.** The inconsistency is specific to the published reduction. The independent laboratory derivation succeeds. No experiment was performed, and this result leaves [ordinary Coulomb repulsion](https://openstax.org/books/university-physics-volume-2/pages/5-3-coulombs-law) intact. [Westberg, §7.2](https://doi.org/10.5281/zenodo.23656880) examined a related variation of the Bridge action. This calculation accepts the final tensor source equation and tests its combination with the force law.

## Reproduce

The main calculation and nine tests need only Python 3.10 or later and run offline.

~~~sh
python audit.py
python -m unittest -v
~~~

The script prints both signed forces, a smooth example using exact fractions, and a moving-probe check. The tests include all 729 combinations of six field components in {−1, 0, 1} at five velocities and all 16 basis arrays of first derivatives of a four-potential.

For a separate algebra check, install the optional packages in a fresh Python 3.12 environment.

~~~sh
python -m pip install -r requirements.txt
python verify.py
~~~

Z3 and cvc5 each returned **4 sat and 8 unsat** on the 12 labeled queries. The satisfiable cases guard against empty premises. The unsatisfiable cases rule out specified counterexamples or incompatible combinations. The solvers check the algebra encoded in [force.smt2](force.smt2). The transcription, physical interpretation and divergence theorem are explained in the paper.

To rebuild the PDF, install ReportLab and Matplotlib, then run `python paper.py`. The checked build used ReportLab 5.0.1 and Matplotlib 3.11.1. [Source files and checksums](SOURCES.md) identify the exact editions examined.

## Publication status

Prepared with OpenAI Codex on 26 December 2026. Codex performed the research, derivation, coding, checks and writing. This is an independent public analysis. It has not been peer reviewed or submitted for an award.

The organizer [advertises a $50,000 bounty](https://vms-institute.org/challenge/) and excludes harmless printing errors. Here the calculated direction changes, but a convention repair is available. Only the challenge panel can decide eligibility. GitHub publication alone does not enter the challenge. No award is claimed.
