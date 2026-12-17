"""Çalıştırma: python -m unittest -v test_taramasi"""
import unittest
from tempfile import TemporaryDirectory
import numpy as np
from pathlib import Path
from PIL import Image
from app import oku, kaydet, DIZIN
from src.tarama import belge_bul, duzelt, filtre, sirala
from ornek_uret import VAKALAR


def ornek(ad):
    return oku(DIZIN/"ornekler"/(ad+".jpg"))


class TestTarama(unittest.TestCase):
    def test_tespit(self):
        for ad in ("plan","golge"):
            p = belge_bul(ornek(ad))
            np.testing.assert_allclose(p, VAKALAR[ad], atol=4)

    def test_soluk(self):
        im = ornek("soluk")
        self.assertIsNone(belge_bul(im))
        self.assertEqual(duzelt(im, VAKALAR["soluk"]).shape,(877,707,3))

    def test_gecersiz(self):
        self.assertIsNone(belge_bul(np.zeros((500,500,3), np.uint8)))
        with self.assertRaises(ValueError):
            sirala([[5,5],[5,5],[30,40],[10,20]])

    def test_siralama(self):
        p = np.array(VAKALAR["plan"])
        np.testing.assert_array_equal(sirala(p[[3,0,2,1]]),p)

    def test_modlar(self):
        im = ornek("golge")
        for mod in ("Gri","Kontrast","Siyah beyaz"):
            self.assertEqual(filtre(im,mod).ndim,2)
        np.testing.assert_array_equal(np.unique(filtre(im,"Siyah beyaz")),[0,255])
        self.assertTrue(np.array_equal(im,filtre(im,"Renkli")))

    def test_kayit(self):
        with TemporaryDirectory() as klasor:
            for uzanti in (".jpg",".png",".pdf"):
                yol = Path(klasor)/("Örnek çıktı"+uzanti)
                kaydet(ornek("plan"),yol)
                if uzanti==".pdf":
                    self.assertTrue(yol.read_bytes().startswith(b"%PDF-"))
                else:
                    with Image.open(yol) as im:
                        im.verify()


if __name__ == "__main__":
    unittest.main()

