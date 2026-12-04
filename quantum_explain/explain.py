"""Recognise well-known patterns and narrate the rest gate by gate."""
from __future__ import annotations
from typing import List
from .parse import Circuit, Op

NAMES = {
    "h": "Hadamard (puts the qubit into an equal superposition of 0 and 1)",
    "x": "NOT (flips 0 and 1)", "y": "Y flip", "z": "phase flip",
    "s": "quarter turn of phase", "sdg": "reverse quarter turn of phase",
    "t": "eighth turn of phase (the costly non Clifford gate)", "tdg": "reverse eighth turn of phase",
    "rx": "rotation around X", "ry": "rotation around Y", "rz": "rotation around Z", "p": "phase shift", "u1": "phase shift",
    "u": "general single qubit rotation", "u3": "general single qubit rotation", "sx": "square root of NOT",
}
TWO = {"cx": "controlled NOT", "CX": "controlled NOT", "cz": "controlled phase flip", "cy": "controlled Y",
       "swap": "swap", "cp": "controlled phase", "cu1": "controlled phase", "crz": "controlled Z rotation",
       "rzz": "ZZ interaction", "ecr": "echoed cross resonance"}
THREE = {"ccx": "Toffoli (flips the target only if both controls are 1)", "cswap": "Fredkin (swaps two qubits if the control is 1)",
         "ccz": "doubly controlled phase flip"}


def q(x) -> str:
    return f"{x[0]}[{x[1]}]"


def _is(op: Op, *names) -> bool:
    return op.name in names


def patterns(c: Circuit) -> List[str]:
    ops = [o for o in c.ops if o.name not in ("barrier",)]
    found = []
    gates = [o for o in ops if o.name not in ("measure", "reset")]
    # Bell / GHZ: H on one qubit then a CX chain spreading from it
    if gates and _is(gates[0], "h"):
        ent, k = {gates[0].qubits[0]}, 1
        while k < len(gates) and _is(gates[k], "cx", "CX") and gates[k].qubits[0] in ent and gates[k].qubits[1] not in ent:
            ent.add(gates[k].qubits[1]); k += 1
        if len(ent) == 2:
            found.append("Bell pair: two qubits are entangled so that measuring one tells you the other.")
        elif len(ent) > 2:
            found.append(f"GHZ state: {len(ent)} qubits share one entangled state; all read 0 or all read 1.")
    # Uniform superposition layer
    hs = {o.qubits[0] for o in gates[: c.n] if _is(o, "h")}
    if c.n > 1 and len(hs) == c.n:
        found.append(f"Starts by putting all {c.n} qubits into superposition, so every one of the {2 ** c.n} inputs is explored at once.")
    # QFT: H followed by controlled phases with shrinking angles
    cps = [o for o in gates if _is(o, "cp", "cu1", "crz")]
    if cps and any(_is(o, "h") for o in gates) and len(cps) >= (c.n * (c.n - 1)) // 2 >= 1:
        found.append("Quantum Fourier transform: a ladder of Hadamards and shrinking controlled phases, the core of Shor's algorithm and phase estimation.")
    # Grover diffusion: H, X, multi controlled Z, X, H on all qubits
    if any(_is(o, "ccz", "mcz", "ccx", "mcx") for o in gates) and len(hs) == c.n and sum(_is(o, "x") for o in gates) >= c.n:
        found.append("Looks like Grover search: an oracle marks the answer and a diffusion step boosts its probability.")
    # Teleportation: measurements then conditional corrections
    if any(o.conditional for o in ops) and sum(o.name == "measure" for o in ops) >= 2:
        found.append("Teleportation style: measurement results decide later corrections, moving a state from one qubit to another.")
    return found


def narrate(c: Circuit) -> List[str]:
    lines, last = [], None
    for o in c.ops:
        if o.name == "measure":
            s = f"Measure {q(o.qubits[0])}, turning it into an ordinary 0 or 1."
        elif o.name == "reset":
            s = f"Reset {q(o.qubits[0])} to 0."
        elif len(o.qubits) == 1:
            d = NAMES.get(o.name, f"'{o.name}' gate")
            s = f"Apply {d} to {q(o.qubits[0])}" + (f" with angle {o.params}" if o.params else "") + "."
        elif len(o.qubits) == 2:
            d = TWO.get(o.name, f"two qubit '{o.name}' gate")
            s = f"Apply {d}: control {q(o.qubits[0])}, target {q(o.qubits[1])}" + (f", angle {o.params}" if o.params else "") + "."
        else:
            d = THREE.get(o.name, f"'{o.name}' gate")
            s = f"Apply {d} on " + ", ".join(q(x) for x in o.qubits) + "."
        if o.conditional:
            s = "Only if the earlier measurement says so: " + s[0].lower() + s[1:]
        if lines and s == last:
            lines[-1] = lines[-1].rstrip(".").split(" (x")[0] + f" (x{int(lines[-1].split('(x')[-1][:-2]) + 1 if '(x' in lines[-1] else 2})."
        else:
            lines.append(s)
        last = s
    return lines


def summary(c: Circuit) -> str:
    g = [o for o in c.ops if o.name not in ("measure", "reset")]
    two = sum(len(o.qubits) >= 2 for o in g)
    m = sum(o.name == "measure" for o in c.ops)
    return (f"{c.n} qubits, {len(g)} gates ({two} acting on more than one qubit), {m} measurements. "
            + ("Qubits interact, so entanglement is possible." if two else "No qubits interact, so there is no entanglement."))


def explain(c: Circuit) -> dict:
    return {"summary": summary(c), "patterns": patterns(c), "steps": narrate(c)}
