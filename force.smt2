; Algebra behind the force audit. Run with z3 force.smt2 or cvc5 --incremental force.smt2
; Every "unsat" question asks for a counterexample to a stated identity
; or for simultaneous satisfaction of the incompatible nonzero-charge laws.
(set-logic QF_NRA)
(declare-const s Real) ; g_00
(declare-const q Real)
(declare-const Ex Real)
(declare-const Ey Real)
(declare-const Ez Real)
(declare-const Bx Real)
(declare-const By Real)
(declare-const Bz Real)
(declare-const x Real) ; v_x, v_y, v_z
(declare-const y Real)
(declare-const z Real)
(assert (or (= s (- 1)) (= s 1)))
(assert (< (+ (* x x) (* y y) (* z z)) 1))

; Lower-index F, exactly the six components of the registry.
(define-fun F01 () Real Ex)
(define-fun F02 () Real Ey)
(define-fun F03 () Real Ez)
(define-fun F12 () Real (- Bz))
(define-fun F13 () Real By)
(define-fun F23 () Real (- Bx))

; Eq. 2-1: row contraction with (1,v), raising the FIRST index.
(define-fun P () Real (* q s (+ (* F01 x) (* F02 y) (* F03 z))))
(define-fun X () Real (* q (- s) (+ (- F01) (* F12 y) (* F13 z))))
(define-fun Y () Real (* q (- s) (+ (- F02) (* (- F12) x) (* F23 z))))
(define-fun Z () Real (* q (- s) (+ (- F03) (* (- F13) x) (* (- F23) y))))
; Eqs. 2-2 and 2-3, written separately.
(define-fun pLab () Real (* q (+ (* x Ex) (* y Ey) (* z Ez))))
(define-fun xLab () Real (* q (+ Ex (- (* y Bz) (* z By)))))
(define-fun yLab () Real (* q (+ Ey (- (* z Bx) (* x Bz)))))
(define-fun zLab () Real (* q (+ Ez (- (* x By) (* y Bx)))))
(define-fun agree () Bool (and (= P pLab) (= X xLab) (= Y yLab) (= Z zLab)))

; EXPECT sat | The component premises admit a moving probe with nonzero work
(push 1)
(assert (and (= s (- 1)) (= q 1) (= Ex 1) (= (* 2 x) 1) (> pLab 0)))
(check-sat)
(pop 1)
; EXPECT unsat | The tensor rate equals s times the lab rate for all components
(push 1)
(assert (not (and (= P (* s pLab)) (= X (* s xLab))
                  (= Y (* s yLab)) (= Z (* s zLab)))))
(check-sat)
(pop 1)
; EXPECT unsat | The two paths cannot agree for a nonzero lab force at s=-1
(push 1)
(assert (= s (- 1)))
(assert agree)
(assert (not (and (= xLab 0) (= yLab 0) (= zLab 0))))
(check-sat)
(pop 1)
; EXPECT unsat | Four-force orthogonality survives either sign
(push 1)
(assert (not (= P (+ (* x X) (* y Y) (* z Z)))))
(check-sat)
(pop 1)

; Rest-probe flux. Q denotes Q_enclosed/epsilon_0. The divergence theorem
; supplies D = m Q. m and l are the source and force coupling signs.
(declare-const Q Real)
(declare-const m Real)
(declare-const l Real)
(declare-const D Real)
(assert (or (= m 1) (= m (- 1))))
(assert (or (= l 1) (= l (- 1))))
(assert (and (not (= q 0)) (not (= Q 0))))
(assert (= D (* m Q)))
(define-fun flux () Real (* q l s D))
(define-fun required () Real (* q Q))
; EXPECT sat | The printed source and force allow a nonzero inward flux
(push 1)
(assert (and (= s (- 1)) (= m 1) (= l 1) (= q 1) (= Q 1) (= flux (- 1))))
(check-sat)
(pop 1)
; EXPECT unsat | The printed pair cannot also have the required Coulomb flux
(push 1)
(assert (and (= s (- 1)) (= m 1) (= l 1) (= flux required)))
(check-sat)
(pop 1)
; EXPECT unsat | A common reversal of both field couplings cannot change the result
(push 1)
(assert (not (= flux (* q (- l) s (- m) Q))))
(check-sat)
(pop 1)
; EXPECT unsat | Nonzero flux agreement holds exactly when s*l*m = +1
(push 1)
(assert (not (= (= flux required) (= (* s l m) 1))))
(check-sat)
(pop 1)

; One potential component. a = d_0 A^1, b = d_1 A^0.
; The lab definition gives E = -a-b. Compute dA after lowering A.
(declare-const a Real)
(declare-const b Real)
(define-fun e () Real (- (+ a b)))
(define-fun dA01 () Real (- (* (- s) a) (* s b)))
; EXPECT unsat | F=dA implies F_01=s E for any first derivatives
(push 1)
(assert (not (= dA01 (* s e))))
(check-sat)
(pop 1)
; EXPECT unsat | Adding the potential definitions cannot restore the printed nonzero setup
(push 1)
(assert (and (= s (- 1)) (= dA01 e) (not (= e 0))))
(check-sat)
(pop 1)
; EXPECT sat | The opposite signature permits a nonzero consistent electric example
(push 1)
(assert (and (= s 1) (= m 1) (= l 1) (= flux required) (= dA01 e)
             (= e 1) (= Ex e) (= x 0) (= y 0) (= z 0) agree))
(check-sat)
(pop 1)
; EXPECT sat | Keeping s=-1 with flipped components and source permits the same rest force
; Here X is still computed with the registry convention, so -X is the rate for -F.
(push 1)
(assert (and (= s (- 1)) (= m (- 1)) (= l 1) (= flux required)
             (= dA01 (- e)) (= e 1) (= Ex e)
             (= x 0) (= y 0) (= z 0) (= (- X) xLab)))
(check-sat)
(pop 1)
