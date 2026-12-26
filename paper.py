"""Build the four-page research note with ReportLab and Matplotlib.

Run 'python paper.py' after installing reportlab and matplotlib.
The reproduction checks in audit.py are independent of these dependencies.
"""
from datetime import datetime, timezone
import os
from pathlib import Path
from xml.sax.saxutils import escape

import matplotlib as mpl
from matplotlib.font_manager import FontProperties
from matplotlib.mathtext import MathTextParser
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

BASE = Path(__file__).resolve().parent
W, H = A4
L = 51
R = W - L
WIDTH = R-L
INK = "#162D41"
SUB = "#405769"
TEAL = "#00665F"
RED = "#A83E21"
LINE = "#C8D5DA"
PALE = "#EFF5F5"
fontdir = Path(mpl.get_data_path()) / "fonts/ttf"
for font in fontdir.glob("*.ttf"):
    if font.name.startswith(("STIX", "DejaVuSans")):
        pdfmetrics.registerFont(TTFont(font.stem, str(font)))
body = "STIXGeneral"
sans = "DejaVuSans"
bold = "DejaVuSans-Bold"
mono = "DejaVuSansMono"
pdfmetrics.registerFontFamily(body, normal=body, bold="STIXGeneralBol",
                              italic="STIXGeneralItalic", boldItalic="STIXGeneralBolIta")
mpl.rcParams["mathtext.fontset"] = "stix"
parser = MathTextParser("path")
# Pin the release day so the same code and fonts give stable PDF metadata.
os.environ.setdefault("SOURCE_DATE_EPOCH", str(int(datetime(2026, 12, 26, tzinfo=timezone.utc).timestamp())))
c = Canvas(str(BASE/"force-audit.pdf"), pagesize=A4, invariant=1)
c.setTitle("Which way does the probe move? A signed-force test of VMS")
c.setAuthor("Independent analysis prepared with OpenAI Codex")
c.setSubject("Electromagnetism, observer split, Coulomb force and signature conventions")


def box(x, y, w, h, color):
    c.setFillColor(HexColor(color))
    c.rect(x, H-y-h, w, h, fill=1, stroke=0)


def line(x, y, X, Y, color=LINE, width=.7):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(width)
    c.line(x, H-y, X, H-Y)


def text(x, y, value, font=sans, size=10, color=INK, align="left"):
    c.setFont(font, size)
    c.setFillColor(HexColor(color))
    draw = {"left":c.drawString, "right":c.drawRightString, "center":c.drawCentredString}
    draw[align](x, H-y, value)


def page(n, section):
    global y
    c.bookmarkPage(f"p{n}")
    c.addOutlineEntry(section, f"p{n}")
    text(L, 36, "ELECTROMAGNETISM    /    RESEARCH NOTE", bold, 8.4, TEAL)
    text(R, 36, "26 DEC 2026     /     v1.0", mono, 8.5, SUB, "right")
    line(L, 46, R, 46)
    line(L, H-49, R, H-49)
    text(L, H-31, "VMS    /    SIGNED FORCE TEST", bold, 8, SUB)
    text(R, H-31, f"{n}   /   4", mono, 8.5, SUB, "right")
    y = 66
    if n != 1:
        text(L, y+19, section, bold, 20)
        y += 38


def finish():
    print("End of text at", round(y, 1), "pt")
    if y > H-51:
        raise ValueError("Page overflow")
    c.showPage()


def para(value, size=12.2, leading=15.8, after=9, color=INK, left=0):
    global y
    p = Paragraph(value, ParagraphStyle("text", fontName=body, fontSize=size,
                  leading=leading, textColor=HexColor(color)))
    w, h = p.wrap(WIDTH-left, 800)
    p.drawOn(c, L+left, H-y-h)
    y += h+after


def head(value):
    global y
    text(L, y+14, value, bold, 11.4, TEAL)
    y += 23


def eq(value, number="", size=15, after=10):
    global y
    layout = parser.parse("$"+value+"$", dpi=72, prop=FontProperties(size=size))
    if layout.width > WIDTH-40:
        raise ValueError(value)
    x = (W-layout.width)/2
    base = H-y-(layout.height-layout.depth)-2
    c.setFillColor(HexColor(INK))
    for font, fs, cp, *_, dx, dy in layout.glyphs:
        c.setFont(Path(font.fname).stem, fs)
        c.drawString(x+dx, base+dy, chr(cp))
    for dx, dy, w, h in layout.rects:
        c.rect(x+dx, base+dy, w, h, stroke=0, fill=1)
    if number:
        text(R, y+layout.height/2+5, "("+str(number)+")", mono, 9, SUB, "right")
    y += layout.height+after+2


def link(label, url):
    return f'<link color="{TEAL}" href="{escape(url)}"><u>{label}</u></link>'


def figure():
    global y
    box(L, y, WIDTH, 132, PALE)
    text(L+15, y+19, "FORCE ON THE RIGHT-HAND CHARGE", bold, 8.3, SUB)
    text(R-15, y+19, "1 nm separation", sans, 8.7, SUB, "right")
    for yy, label, direction, color in [(y+52, "Tensor equations", -1, RED),
                                        (y+99, "Laboratory law", 1, TEAL)]:
        text(L+15, yy-4, label, bold, 10.3)
        text(L+15, yy+11, "Inward" if direction == -1 else "Outward", sans, 9, color)
        line(L+175, yy, L+368, yy, LINE, 1)
        for x in (L+175, L+368):
            c.setFillColor(HexColor(INK))
            c.circle(x,H-yy,10,stroke=0,fill=1)
            line(x-4,yy,x+4,yy,"#FFFFFF",1.4)
            line(x,yy-4,x,yy+4,"#FFFFFF",1.4)
        x0 = L+368
        x1 = x0+direction*95
        line(x0+direction*15,yy,x1,yy,color,2.5)
        for d in (-1,1):
            line(x1,yy,x1-direction*8,yy+d*5,color,2.2)
    y += 143


page(1, "The signed Coulomb test")
text(L, 90, "Which way does the probe move?", bold, 23.5)
text(L, 115, "A signed-force test of the VMS Maxwell and Lorentz equations", sans, 13, TEAL)
y = 134
para("<b>Abstract.</b> Can the tensor equations in Waters (2025) reproduce the stated "
     "Coulomb force for a positive test charge at rest near a positive source? With the "
     "published metric, they give an inward force. The stated laboratory law gives an "
     "outward force. Both have the same magnitude. The conflict occurs in the spatial "
     "projection of the four-force and persists when the field is eliminated using "
     "the source equation. A consistent choice of conventions restores repulsion. "
     "Independent calculations from the particle Lagrangian and Gauss’s law agree "
     "with the laboratory result. Section 6 describes the checks.")
figure()
head("1   The step under test")
para("This note tests the inference from Eq. (2-1) to Eq. (2-2) in §2 of the "
     "<i>Electromagnetism Math Appendix</i> [1], pp. 3-4, v1, 22 September 2025. "
     "The result being tested is the signed force in the static example on p. 3, "
     "also given in the <i>Math Walk-Through</i> [2], §2, Boxes 3 and 4.")
para("Use the appendix’s covariant units <i>c</i> = 1. Write the metric as "
     "diag(<i>s</i>, −<i>s</i>, −<i>s</i>, −<i>s</i>), with <b><i>s</i> = −1</b> "
     "on p. 1. In this note <i>q</i> denotes the probe charge and <i>Q</i> the source. "
     "Set the positive radial direction away from the source. The printed equations are")
eq(r"\partial_\mu F^{\mu\nu}=\mu_0 J^\nu,\qquad "
   r"\frac{dp^\mu}{d\tau}=q F^\mu{}_\nu u^\nu .",1)
para("At the instant the probe is at rest, the time component of its four-velocity "
     "is one and proper time agrees with lab time. Lowering the second index therefore gives")
eq(r"f^i=\frac{dp^i}{dt}=q F^i{}_{0}=s\,q F^{i0}=-q F^{i0}.",2)
para("The time component of the source equation fixes the outward flux of "
     "<i>F</i><super>i0</super>. In spherical symmetry this fixes the sign at every "
     "point on the sphere. Restoring SI units gives the two radial forces")
eq(r"f_r^{\,\rm tensor}=-\frac{qQ}{4\pi\varepsilon_0 r^2},\qquad "
   r"f_r^{\,\rm lab}=+\frac{qQ}{4\pi\varepsilon_0 r^2}.",3)
para("For two positive elementary charges 1 nm apart, the results are −2.30708 and "
     "+2.30708 in units of 10<super>−10</super> N. The scalar magnitude printed in [1] "
     "is correct. The direction distinguishes the two calculations.",after=0)
finish()
page(2, "Why the direction is fixed")
head("2   Eliminate the electric-field convention")
para("Let <i>D</i> denote the spatial column with components <i>F</i><super>i0</super>, "
     "unrelated to the material displacement field. For the moment keep <i>c</i> = 1, "
     "so that the vacuum constants satisfy μ<sub>0</sub> = 1/ε<sub>0</sub>. "
     "Antisymmetry makes the time-time component zero. With the four-current "
     "on p. 2 of [1], the first equation in (1) gives")
eq(r"\nabla\!\cdot\!\mathbf{D}=\rho/\varepsilon_0,\qquad "
   r"\oint_{\partial V}\mathbf{D}\cdot d\mathbf{a}=Q/\varepsilon_0 .",4)
para("Take outward normals. At each surface point consider the instantaneous force on "
     "the same type of resting probe, with negligible back reaction. This defines a "
     "function of position, without a physical shell of probes. Applying (2) pointwise gives")
eq(r"\oint_{\partial V}\mathbf{f}_{\rm tensor}\cdot d\mathbf{a}"
   r"=s\,qQ/\varepsilon_0,\qquad "
   r"\oint_{\partial V}\mathbf{f}_{\rm lab}\cdot d\mathbf{a}=qQ/\varepsilon_0 .",5)
para("The right-hand equality uses the observer Gauss law in [1], §1, and Eq. (2-2). "
     "For nonzero <i>qQ</i> the fluxes disagree even without spherical symmetry. "
     "Only the reduction to (3) uses radial symmetry. In SI the factors of <i>c</i> "
     "from the source and the resting four-velocity combine to give "
     "μ<sub>0</sub><i>c</i><super>2</super> = 1/ε<sub>0</sub>, with the same sign.")
head("3   A smooth source with an exact value")
para("The result does not require a singular point source. In scaled units set "
     "ε<sub>0</sub> = 1, choose <i>a</i> positive, and put "
     "<i>h</i> = (1 + |<b>x</b>|<super>2</super>)<super>1/2</super>. "
     "Take the static covector potential and zero spatial current given by")
eq(r"A_0=a/h,\quad A_i=0,\quad F=dA,\quad "
   r"D_i=F^{i0}=a x_i/h^3,\quad \rho=\nabla\cdot\mathbf{D}=3a/h^5 .",6,14)
para("Indeed the divergence is 3<i>a</i>/<i>h</i><super>3</super> − "
     "3<i>a</i>|<b>x</b>|<super>2</super>/<i>h</i><super>5</super>. "
     "The spatial source equations vanish, the current is conserved, and "
     "<i>dF</i> = 0. The field can be made arbitrarily weak by scaling <i>a</i>. "
     "At <b>x</b> = (2, 2, 4) with <i>a</i> = <i>q</i> = 1, <i>h</i> = 5 and "
     "ρ = 3/3125. The registry sets <b>E</b> = <b>D</b>.")
eq(r"\mathbf{f}_{(2-1)}=(-2,-2,-4)/125,\qquad "
   r"\mathbf{f}_{(2-2)}=(2,2,4)/125 .",7,14)
para("A radial integration checks the total source without relying on a delta function. "
     "For any sphere of radius <i>R</i> centered on the origin, the two fluxes in (5) "
     "have equal magnitude because the enclosed charge is")
eq(r"Q(R)=4\pi a\int_0^R\frac{3r^2\,dr}{(1+r^2)^{5/2}}"
   r"=\frac{4\pi a R^3}{(1+R^2)^{3/2}}>0 \quad (R>0).",size=14)
para("Differentiating the last expression recovers the integrand including its constant "
     "factor. The total charge tends to 4π<i>a</i> as the radius tends to infinity.")
para("<b>Scope of this example.</b> It realizes the tensor source, the exact two-form "
     "and the registry assignments. It cannot satisfy the additional laboratory "
     "potential definition at the same time. Section 4 shows the incompatibility "
     "directly. Equation (5) already rules out a simultaneous nonzero-charge "
     "solution, regardless of how the potential is constructed.",after=0)
finish()

page(3, "Checks on conventions and repairs")
head("4   Check the full observer split")
para("The registry in [1], pp. 1-2, gives the lower-index components below. "
     "Write the four-velocity divided by its time component as (1, <b>v</b>). "
     "This cancels the factor relating proper time to lab time.")
eq(r"F_{0i}=E_i,\qquad F_{ij}=-\epsilon_{ijk}B_k,\qquad "
   r"F^i{}_{0}=s E_i,\qquad F^i{}_{j}=s\epsilon_{ijk}B_k .",8,14)
eq(r"\left(\frac{dp^0}{dt},\frac{d\mathbf{p}}{dt}\right)"
   r"=s q\,(\mathbf{v}\cdot\mathbf{E},\,\mathbf{E}+\mathbf{v}\times\mathbf{B}).",9)
para("Thus the power term carries the same sign as the force. Four-force orthogonality "
     "alone cannot detect the reversal, since it holds after multiplying the entire "
     "four-force by −1. The rest case needs no spatial orientation convention for "
     "the magnetic field.")
para("We can also start from the potential. Lower the index of the printed "
     "potential (Φ, <b>A</b>) before evaluating <i>F</i> = <i>dA</i>. "
     "Using the laboratory definitions on p. 4 of [1] gives")
eq(r"F_{0i}=-s(\partial_t A^i+\partial_i\Phi)=sE_i,"
   r"\qquad F_{ij}=-s\epsilon_{ijk}B_k .",10,14)
para("For <i>s</i> = −1 these are the negatives of the registry components. Using "
     "(10) restores the expected force for a prescribed field, but the printed "
     "source equation then yields the wrong Gauss sign. Keeping both definitions "
     "would force the fields to vanish. Gauge transformations do not change <i>F</i>.")
head("5   Which changes restore consistency?")
para("Let <i>m</i> and <i>l</i> multiply the right sides of the source and four-force "
     "equations (1), respectively. The ratio of the two nonzero signed fluxes is "
     "<i>s l m</i>. Replacing the tensor by its negative flips both couplings when "
     "translated consistently, leaving that product unchanged.")
rows = [
    ("Equations", "s", "m", "l", "F₀ᵢ / Eᵢ", "Flux ratio"),
    ("Published combination", "−1", "+1", "+1", "+1", "−1"),
    ("Change the metric", "+1", "+1", "+1", "+1", "+1"),
    ("Keep the metric, use (10)", "−1", "−1", "+1", "−1", "+1"),
]
for j, row in enumerate(rows):
    if j == 0:
        box(L,y,WIDTH,23,INK)
    elif j % 2:
        box(L,y,WIDTH,23,PALE)
    for k, (pos, value) in enumerate(zip([9,230,276,322,380,452], row)):
        color = "#FFFFFF" if not j else (RED if j==1 and k==5 else INK)
        text(L+pos,y+15,value,bold if j==0 else sans,9,color,"left" if k==0 else "center")
    y += 23
line(L, y, R, y)
y += 11
para("The component column is a sign coefficient, read for nonzero electric field. "
     "Both repairs apply locally to this equation set. The first uses the convention "
     "in [3]. The second changes the field components and source sign together while "
     "keeping the original metric. Neither requires a fitted parameter.")
para("<b>Completeness within these sign choices.</b> With the printed potential "
     "and laboratory definitions fixed, (10) forces the electric coefficient to "
     "equal <i>s</i>. For a nonzero source, Gauss’s law then requires <i>m</i> = <i>s</i>. "
     "Finally <i>s l m</i> = 1 forces <i>l</i> = 1. These are precisely the two "
     "consistent rows. The classification concerns this block of equations alone.",after=0)
finish()
page(4, "Independent checks and sources")
head("6   What else was checked")
para("<b>Particle Lagrangian.</b> For the lab Lagrangian in [1], Eqs. (2-4) to (2-7), "
     "the velocity derivative gives mechanical momentum plus <i>q</i><b>A</b>. "
     "Euler-Lagrange differentiation, with spatial components of the lab potential "
     "written as <i>A</i><super>i</super>, then gives")
eq(r"\dot p^i=q[-\partial_i\Phi-\partial_t A^i+v^j(\partial_i A^j-\partial_j A^i)]"
   r"=q(\mathbf{E}+\mathbf{v}\times\mathbf{B})_i .",11,13.4)
para("This independent route agrees with [3]. The Python tests check all 16 basis "
     "arrays of first derivatives of the four-potential and a mixed array. They also "
     "check 729 electric and magnetic field pairs at five velocities. The sign reversal "
     "holds across this grid, including cases where both rates vanish.")
para("<b>Electrostatic calibration check.</b> The lab Gauss law integrated over a "
     "sphere gives 4π<i>r</i><super>2</super><i>E</i><sub>r</sub> = "
     "<i>Q</i>/ε<sub>0</sub>. Multiplying by the probe charge gives the usual "
     "outward force for like charges [4]. The numerical example uses only the "
     "input digits in [1], p. 3, with <i>e</i> = 1.602176634 × 10<super>−19</super> C "
     "and ε<sub>0</sub> = 8.8541878128 × 10<super>−12</super> F/m. "
     "It tests no new measurement or calibration anchor.")
para("<b>Computer checks.</b> The companion file force.smt2 gives 12 real-arithmetic "
     "queries. Z3 and cvc5 agree on all four satisfiable controls and eight "
     "unsatisfiable systems. They check finite algebra after translation, including "
     "the flux signs. The calculus, source interpretation and transcription remain "
     "separate parts of the argument.")
head("7   Interpretation and prior work")
para("Westberg [5] tested a source-action variation in the Bridge. The test here accepts "
     "the final inhomogeneous Maxwell equation and asks which way the probe accelerates. "
     "The laboratory calculation succeeds independently. The tensor-to-lab implication "
     "fails as printed. This is a repairable inconsistency in the specified derivation. "
     "It does not falsify classical electrodynamics or every implementation of VMS.")
para("OpenAI Codex performed the research, derivation, programming, testing and writing. "
     "This independent note has no external referee decision. It is separate from a "
     "formal entry in the "+link("VMS Challenge","https://vms-institute.org/challenge/")+".",11.3,14.3,8,SUB)
head("References")
def ref(i, value):
    text(L,y+10.1,"["+str(i)+"]",mono,8.3,TEAL)
    para(value,10.7,13.1,5,left=23)

ref(1,"V. Waters (2025), "+link("VMS, Zenodo, 30 September 2025","https://doi.org/10.5281/zenodo.17239587")+
    ", doi:10.5281/zenodo.17239587. "+link("Electromagnetism Math Appendix",
    "https://zenodo.org/records/17239587/files/Electromagnetism_Math_Appendix.pdf")+", pp. 1-4.")
ref(2,"V. Waters (2025), "+link("Electromagnetism Math Walk-Through",
    "https://zenodo.org/records/17239587/files/Electromagnetism_Math_Walkthrough.pdf")+
    ", same record, §§1-2, especially p. 3.")
ref(3,"D. Tong, "+link("Electromagnetism, §5",
    "https://www.damtp.cam.ac.uk/user/tong/em/em4.pdf")+
    ", University of Cambridge. See the metric in §5.1 and Eqs. (5.23), (5.25).")
ref(4,"S. J. Ling, J. Sanny and W. Moebs, University Physics, Vol. 2, OpenStax, "+
    link("§5.3","https://openstax.org/books/university-physics-volume-2/pages/5-3-coulombs-law")+
    " and "+link("§6.2","https://openstax.org/books/university-physics-volume-2/pages/6-2-explaining-gausss-law")+".")
ref(5,"G. Westberg (2026), §7.2, "+link("Further mathematical errors and repair obstructions in the published VMS framework",
    "https://doi.org/10.5281/zenodo.23656880")+".")
finish()
c.save()
