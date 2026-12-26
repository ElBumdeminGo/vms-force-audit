"""Run the same SMT-LIB file with two independently developed solvers."""
from pathlib import Path
import re

import cvc5
import z3


def cvc5_run(text):
    tm = cvc5.TermManager()
    solver = cvc5.Solver(tm)
    solver.setOption("incremental", "true")
    parser = cvc5.InputParser(solver)
    parser.setStringInput(cvc5.InputLanguage.SMT_LIB_2_6, text, "force.smt2")
    manager = parser.getSymbolManager()
    answers = []
    while True:
        command = parser.nextCommand()
        if command.isNull():
            break
        result = command.invoke(solver, manager).strip()
        if result:
            answers.append(result)
    return solver.getVersion().decode(), answers


def z3_run(text):
    ctx = z3.Context()
    answers = z3.Z3_eval_smtlib2_string(ctx.ref(), text).strip().splitlines()
    return z3.get_version_string(), answers


def main():
    text = Path(__file__).with_name("force.smt2").read_text(encoding="utf-8")
    cases = re.findall(r"^; EXPECT (sat|unsat) \| (.*)$", text, re.MULTILINE)
    if len(cases) != 12 or len(cases) != text.count("(check-sat)"):
        raise ValueError("Expected 12 annotated queries")
    expected = [result for result, _ in cases]
    for name, run in (("Z3", z3_run), ("cvc5", cvc5_run)):
        version, actual = run(text)
        if actual != expected:
            raise RuntimeError(f"{name} returned {actual}, expected {expected}")
        print(f"{name} {version} confirmed {len(actual)} queries")
    for i, (result, title) in enumerate(cases, 1):
        print(f"{i:2d}  {result:5s}  {title}")


if __name__ == "__main__":
    main()
