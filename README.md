# quantum-explain

**Read any quantum circuit in plain English.**

OpenQASM is the common format for quantum circuits, and it is unreadable to most people who have to sign off on quantum work. `quantum-explain` recognises well known patterns (Bell pairs, GHZ states, superposition layers, the quantum Fourier transform, Grover search, teleportation) and narrates the rest step by step.

```bash
pip install git+https://github.com/devsoniclk/quantum-explain
quantum-explain examples/teleport.qasm
quantum-explain circuit.qasm --format markdown > EXPLAINED.md
```

```
WHAT IT DOES
  * Teleportation style: measurement results decide later corrections, moving a state from one qubit to another.
STEP BY STEP
   3. Apply controlled NOT: control q[1], target q[2].
   8. Only if the earlier measurement says so: apply NOT (flips 0 and 1) to q[2].
```

Pattern recognition is heuristic: it describes structure, not proven function. Flat OpenQASM 2 and 3 only (custom gate definitions are not expanded). MIT licensed, no dependencies.
