import unittest
import hashlib
import json

from kryptos import analizar, cambio, fecha

class TestKryptos(unittest.TestCase):

    def evaluar(self, dato):
        raw = json.dumps(dato).encode()
        return analizar(raw, hashlib.sha256(raw).hexdigest())

    def test_precision(self):
        self.assertEqual(str(cambio("3","2")), "-100/3")

    def test_colapso(self):
        self.assertEqual(cambio("100","1"), -99)

    def test_base_cero(self):
        with self.assertRaises(ValueError):
            cambio("0","1")

    def test_infinito(self):
        with self.assertRaises(ValueError):
            cambio("100","Infinity")

    def test_negativo(self):
        with self.assertRaises(ValueError):
            cambio("100","-1")

    def test_alteracion(self):
        with self.assertRaises(ValueError):
            analizar(b"{}", "0"*64)

    def test_zona_horaria(self):
        with self.assertRaises(ValueError):
            fecha("2026-12-14T12:00:00")

    def test_insuficiencia(self):
        r = self.evaluar({})
        self.assertEqual(r["suficiencia"], "INSUFICIENTE")

    def test_politica(self):
        r = self.evaluar({})
        self.assertFalse(r["publicacion"])
        self.assertFalse(r["accion_automatica"])
        self.assertTrue(r["revision_humana"])

    def test_no_atribucion(self):
        r = self.evaluar({})
        self.assertEqual(r["fraude"], "NO_DETERMINADO")

if __name__ == "__main__":
    unittest.main()
