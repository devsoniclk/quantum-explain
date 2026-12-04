import os, unittest
from quantum_explain.explain import explain
from quantum_explain.parse import parse

EX = os.path.join(os.path.dirname(__file__), "..", "examples")


def rd(n):
    return open(os.path.join(EX, n)).read()


class T(unittest.TestCase):
    def test_bell(self):
        r = explain(parse(rd("bell.qasm")))
        self.assertTrue(any("Bell pair" in p for p in r["patterns"]))
        self.assertIn("2 qubits", r["summary"])
        self.assertEqual(sum("Measure" in s for s in r["steps"]), 2)

    def test_ghz_qasm3(self):
        src = "OPENQASM 3.0; qubit[4] q; h q[0]; cx q[0], q[1]; cx q[1], q[2]; cx q[2], q[3];"
        self.assertTrue(any("GHZ state: 4" in p for p in explain(parse(src))["patterns"]))

    def test_teleport(self):
        r = explain(parse(rd("teleport.qasm")))
        self.assertTrue(any("Teleportation" in p for p in r["patterns"]))
        self.assertTrue(any(s.startswith("Only if") for s in r["steps"]))

    def test_qft3(self):
        src = """OPENQASM 2.0; qreg q[3]; h q[0]; cp(pi/2) q[1],q[0]; cp(pi/4) q[2],q[0];
                 h q[1]; cp(pi/2) q[2],q[1]; h q[2]; swap q[0],q[2];"""
        self.assertTrue(any("Fourier" in p for p in explain(parse(src))["patterns"]))

    def test_no_entanglement_and_repeat(self):
        r = explain(parse("OPENQASM 2.0; qreg q[1]; x q[0]; x q[0]; x q[0];"))
        self.assertIn("no entanglement", r["summary"])
        self.assertEqual(r["steps"], ["Apply NOT (flips 0 and 1) to q[0] (x3)."])


if __name__ == "__main__":
    unittest.main()
