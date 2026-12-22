import json
import os
import tempfile
import unittest
from fan_controller import (
    izracunaj_brzinu_ventilatora,
    moja_glavna_funkcija,
    prethodna_greska_po_formatu,
)
import pandas as pd
import warnings

class TestFanController(unittest.TestCase):
    def setUp(self):
        warnings.filterwarnings(
            "ignore",
            message="Passing more than 2 positional arguments.*",
            category=DeprecationWarning
        )



class TestFuzzyFanController(unittest.TestCase):

    def setUp(self):
        # Brišemo prethodnu grešku pre svakog testa da bi prvi fajl imao promenu 0.0
        prethodna_greska_po_formatu.clear()


    # ==========================================================================
    # DEO 1: UNIT TESTOVI FAZI LOGIKE (8 testova)
    # ==========================================================================
    def test_01_prehladno_ventilator_ugasen(self):
        brzina = izracunaj_brzinu_ventilatora(
            16.0, 22.0, t_vlaznost=50.0, t_promena_greske=0.0
        )
        self.assertEqual(brzina, 0.0)

    def test_02_ekstremno_toplo_maksimalna_brzina(self):
        brzina = izracunaj_brzinu_ventilatora(
            35.0, 20.0, t_vlaznost=50.0, t_promena_greske=0.0
        )
        self.assertGreater(brzina, 75.0)

    def test_03_idealni_uslovi_ugasen(self):
        brzina = izracunaj_brzinu_ventilatora(
            22.0, 22.0, t_vlaznost=45.0, t_promena_greske=0.0
        )
        self.assertEqual(brzina, 0.0)

    def test_04_monotonost_po_temperaturi(self):
        brzina_blago_toplo = izracunaj_brzinu_ventilatora(
            25.0, 22.0, t_vlaznost=50.0, t_promena_greske=0.0
        )
        brzina_veoma_toplo = izracunaj_brzinu_ventilatora(
            32.0, 22.0, t_vlaznost=50.0, t_promena_greske=0.0
        )
        self.assertGreater(brzina_veoma_toplo, brzina_blago_toplo)

    def test_05_monotonost_po_vlaznosti(self):
        brzina_suvo = izracunaj_brzinu_ventilatora(
            26.0, 22.0, t_vlaznost=20.0, t_promena_greske=0.0
        )
        brzina_vlazno = izracunaj_brzinu_ventilatora(
            26.0, 22.0, t_vlaznost=90.0, t_promena_greske=0.0
        )
        self.assertGreater(brzina_vlazno, brzina_suvo)

    def test_06_efekat_naglog_zagrevanja(self):
        brzina_opada = izracunaj_brzinu_ventilatora(
            26.0, 22.0, t_vlaznost=50.0, t_promena_greske=2.5
        )
        brzina_raste = izracunaj_brzinu_ventilatora(
            26.0, 22.0, t_vlaznost=50.0, t_promena_greske=-3.0
        )
        self.assertGreater(brzina_raste, brzina_opada + 15.0)

    def test_07_preventivna_reakcija_na_nultoj_gresci(self):
        brzina = izracunaj_brzinu_ventilatora(
            22.0, 22.0, t_vlaznost=45.0, t_promena_greske=-3.0
        )
        self.assertGreater(brzina, 35.0)

    def test_08_ekstremni_ulazi_van_opsega(self):
        brzina_min = izracunaj_brzinu_ventilatora(
            -50.0, 22.0, t_vlaznost=-20.0, t_promena_greske=50.0
        )
        brzina_max = izracunaj_brzinu_ventilatora(
            100.0, 22.0, t_vlaznost=150.0, t_promena_greske=-50.0
        )
        self.assertTrue(0.0 <= brzina_min <= 100.0)
        self.assertTrue(0.0 <= brzina_max <= 100.0)

    # ==========================================================================
    # DEO 2: TESTOVI PARSIRANJA RAZLIČITIH FORMATA FAJLOVA (7 testova)
    # ==========================================================================
    def test_09_parsiranje_csv_zarez_i_tacka_zarez(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            # 1. Standardni CSV sa zarezom
            csv_zarez = os.path.join(tmpdir, "test1.csv")
            with open(csv_zarez, "w", encoding="utf-8") as f:
                f.write("trenutna,zeljena,vlaznost\n28.0,22.0,60.0\n")

            brzina1, t_tr1, t_zel1, vl1, prom1 = moja_glavna_funkcija(
                csv_zarez
            )
            self.assertEqual((t_tr1, t_zel1, vl1, prom1), (28.0, 22.0, 60.0, 0.0))
            self.assertTrue(0.0 <= brzina1 <= 100.0)

            # 2. Evropski CSV sa tačka-zarezom (testira i praćenje promene greške!)
            csv_tacka_zarez = os.path.join(tmpdir, "test2.csv")
            with open(csv_tacka_zarez, "w", encoding="utf-8") as f:
                f.write("trenutna;zeljena;vlaznost\n25.0;22.0;55.0\n")

            brzina2, t_tr2, t_zel2, vl2, prom2 = moja_glavna_funkcija(
                csv_tacka_zarez
            )
            # Prethodna greška je bila -6.0, nova je -3.0 -> promena = -3.0 - (-6.0) = +3.0
            self.assertEqual((t_tr2, t_zel2, vl2, prom2), (25.0, 22.0, 55.0, 3.0))

    def test_10_parsiranje_json_kompletan_i_bez_vlaznosti(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            json_putanja = os.path.join(tmpdir, "test.json")
            with open(json_putanja, "w", encoding="utf-8") as f:
                json.dump({"trenutna": 30.0, "zeljena": 21.0, "vlaznost": 70.0}, f)

            brzina, t_tr, t_zel, vl, prom = moja_glavna_funkcija(json_putanja)
            self.assertEqual((t_tr, t_zel, vl, prom), (30.0, 21.0, 70.0, 0.0))

            # JSON bez ključa 'vlaznost' (mora da uzme podrazumevanu vrednost 44.0)
            json_bez_vl = os.path.join(tmpdir, "test_bez_vl.json")
            with open(json_bez_vl, "w", encoding="utf-8") as f:
                json.dump({"trenutna": 21.0, "zeljena": 21.0}, f)

            _, _, _, vl_default, prom2 = moja_glavna_funkcija(json_bez_vl)
            self.assertEqual(vl_default, 44.0)
            self.assertEqual(prom2, 5.5)

    def test_11_parsiranje_txt_formata(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            txt_putanja = os.path.join(tmpdir, "test.txt")
            with open(txt_putanja, "w", encoding="utf-8") as f:
                f.write("26.5   22.0   48.5\n")

            brzina, t_tr, t_zel, vl, prom = moja_glavna_funkcija(txt_putanja)
            self.assertEqual((t_tr, t_zel, vl, prom), (26.5, 22.0, 48.5, 0.0))
            self.assertGreater(brzina, 0.0)

    def test_12_parsiranje_excel_xlsx_formata(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            xlsx_putanja = os.path.join(tmpdir, "test.xlsx")
            df = pd.DataFrame(
                {"trenutna": [29.0], "zeljena": [20.0], "vlaznost": [80.0]}
            )
            df.to_excel(xlsx_putanja, index=False)

            brzina, t_tr, t_zel, vl, prom = moja_glavna_funkcija(xlsx_putanja)
            self.assertEqual((t_tr, t_zel, vl, prom), (29.0, 20.0, 80.0, 0.0))
            self.assertGreater(brzina, 70.0)

    def test_13_konzistentnost_rezultata_kroz_sve_formate(self):
        """Isti ulazni podaci u CSV, JSON, TXT i XLSX moraju dati IDENTIČNU brzinu."""
        with tempfile.TemporaryDirectory() as tmpdir:
            t_tr, t_zel, vl = 27.4, 21.8, 63.2

            p_csv = os.path.join(tmpdir, "isti.csv")
            with open(p_csv, "w", encoding="utf-8") as f:
                f.write(f"trenutna,zeljena,vlaznost\n{t_tr},{t_zel},{vl}\n")

            p_json = os.path.join(tmpdir, "isti.json")
            with open(p_json, "w", encoding="utf-8") as f:
                json.dump({"trenutna": t_tr, "zeljena": t_zel, "vlaznost": vl}, f)

            p_txt = os.path.join(tmpdir, "isti.txt")
            with open(p_txt, "w", encoding="utf-8") as f:
                f.write(f"{t_tr} {t_zel} {vl}")

            p_xlsx = os.path.join(tmpdir, "isti.xlsx")
            pd.DataFrame(
                {"trenutna": [t_tr], "zeljena": [t_zel], "vlaznost": [vl]}
            ).to_excel(p_xlsx, index=False)

            b_csv = moja_glavna_funkcija(p_csv)[0]
            b_json = moja_glavna_funkcija(p_json)[0]
            b_txt = moja_glavna_funkcija(p_txt)[0]
            b_xlsx = moja_glavna_funkcija(p_xlsx)[0]

            self.assertAlmostEqual(b_csv, b_json, places=5)
            self.assertAlmostEqual(b_csv, b_txt, places=5)
            self.assertAlmostEqual(b_csv, b_xlsx, places=5)

    def test_14_prazan_csv_izbacuje_gresku(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            prazan_csv = os.path.join(tmpdir, "prazan.csv")
            with open(prazan_csv, "w", encoding="utf-8") as f:
                f.write("trenutna,zeljena,vlaznost\n")  # Samo zaglavlje

            with self.assertRaises(ValueError):
                moja_glavna_funkcija(prazan_csv)

    def test_15_neispravan_sadrzaj_izbacuje_gresku(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            los_csv = os.path.join(tmpdir, "los.csv")
            with open(los_csv, "w", encoding="utf-8") as f:
                f.write("trenutna,zeljena,vlaznost\nnije_broj,22.0,50.0\n")

            with self.assertRaises(ValueError):
                moja_glavna_funkcija(los_csv)


if __name__ == "__main__":
    unittest.main(verbosity=2)



