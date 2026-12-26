# Source record and verification boundaries

The calculations refer to Virgil Waters, [VMS, 30 September 2025](https://doi.org/10.5281/zenodo.17239587), record 17239587. The institute labels the two electromagnetism documents v1, 22 September 2025. Page numbers below count PDF pages from one.

## Primary texts

The files fetched from the institute matched the archived copies byte for byte on 26 December 2026. The digests below are SHA-256. No publisher PDFs are redistributed here.

### Electromagnetism Math Appendix

[Zenodo file](https://zenodo.org/records/17239587/files/Electromagnetism_Math_Appendix.pdf) · [Institute edition](https://vms-institute.org/theory/electromagnetism-math-appendix/) · [LaTeX](https://vms-institute.org/theory/latex/electromagnetism-math-appendix.tex)

`d022b13e33f5368eb5b582022fc93392a5332fc2a8666f19eb1d3f6fa6778085` (221,804 bytes)

| Page | Location | Use in this audit |
| --- | --- | --- |
| 1 | Symbol registry | Signature, index positions, charge current, vacuum constants |
| 2 | §0 and §1 | Lower-index field components, potential, units, current |
| 3 | §1, first display and observer equations | Tensor divergence, Gauss law and the radial numerical example |
| 3 | §2, Eq. (2-1) | Mixed-index force with the first index raised |
| 4 | §2, Eqs. (2-2) and (2-3) | Claimed force and power in the laboratory |
| 4 | §2, Eqs. (2-4) through (2-7) | Independent Lagrangian route and field definitions |

The signs used for the metric, the observer components, the final Maxwell equation and Eq. (2-1) also appear in the institute's LaTeX source. The calculation accepts the displayed inhomogeneous Maxwell equation. It does not depend on how an earlier differential-form variation is typeset.

### Electromagnetism Math Walk-Through

[Zenodo file](https://zenodo.org/records/17239587/files/Electromagnetism_Math_Walkthrough.pdf) · [Institute edition](https://vms-institute.org/theory/electromagnetism-math-walkthrough/)

`90d047e50eb3bf3b68ff7f815a072d5f1dba3e477ad592c6dc56eba00b628dd2` (135,429 bytes)

Page 3, §§1–2, gives the laboratory Gauss equation, the static potential and radial field of a point source, and the force on a charge. This fixes the meaning of the force direction even though a quoted scalar magnitude alone is insensitive to sign.

## Comparisons

- D. Tong, [Electromagnetism, Chapter 5](https://www.damtp.cam.ac.uk/user/tong/em/em4.pdf). Sections 5.1 and 5.4, particularly Eqs. (5.23) and (5.25), exhibit a consistent positive-time signature convention.
- S. J. Ling, J. Sanny and W. Moebs, *University Physics*, Vol. 2, OpenStax, [§5.3](https://openstax.org/books/university-physics-volume-2/pages/5-3-coulombs-law) and [§6.2](https://openstax.org/books/university-physics-volume-2/pages/6-2-explaining-gausss-law). These provide the standard direction and flux comparisons.
- G. Westberg, [Further mathematical errors and repair obstructions in the published VMS framework](https://doi.org/10.5281/zenodo.23656880), §7.2. This earlier objection concerns variation of the Bridge action. The [institute's response](https://doi.org/10.5281/zenodo.24839643), item 8, distinguishes displayed sign discrepancies from downstream failures. The signed force in the present calculation follows from the final equations in the electromagnetism appendix.
- [Challenge rules and public entries](https://vms-institute.org/challenge/), checked 26 December 2026. The posted entries and the cited prior analyses were used to check overlap. No exhaustive priority claim is made.

## What the checks establish

| Check | Scope |
| --- | --- |
| `audit.py` | Component contractions, exact rational examples, comparison of lab and tensor paths, SI magnitude |
| `test_audit.py` | Sign-sensitive reference cases, grid and derivative tests, smooth charge density, limits and controls |
| `force.smt2` queries 1–4 | General component and power identities over the reals for subluminal velocities |
| Queries 5–8 | Consequences of the integrated Maxwell equation and coupling signs for nonzero source and probe charges |
| Queries 9–12 | One electric potential component and nonzero consistency examples under each repair |

The solver input takes the integrated source equation as an assumption. The derivation of that equation, extension to three spatial coordinates, calculus and interpretation are in [the note](force-audit.pdf). The first ten queries do not assume either proposed repair. The two final queries check existence of examples, with the full sign argument given in §5 of the note.

The optional solver dependencies are pinned in [requirements.txt](requirements.txt). The proof queries can also be read directly or run from the command line using `z3 force.smt2` and `cvc5 --incremental force.smt2`.
