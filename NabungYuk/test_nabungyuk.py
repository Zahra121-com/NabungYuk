import os
import tempfile
import unittest
from datetime import date

from nabungyuk import hitung, penyimpanan, validasi
from nabungyuk.algoritma import cari_biner, cari_teks, jumlah_rekursif, urut_gelembung
from nabungyuk.model import Setoran, Target


class TestAlgoritma(unittest.TestCase):
    def test_cari_biner(self):
        data = [1, 3, 5, 7, 9]
        for i, nilai in enumerate(data):
            self.assertEqual(cari_biner(data, nilai, lambda x: x), i)
        self.assertEqual(cari_biner(data, 4, lambda x: x), -1)
        self.assertEqual(cari_biner([], 1, lambda x: x), -1)

    def test_urut_gelembung(self):
        data = [5, 2, 9, 1, 5]
        self.assertEqual(urut_gelembung(data, lambda x: x), [1, 2, 5, 5, 9])
        self.assertEqual(urut_gelembung(data, lambda x: x, turun=True), [9, 5, 5, 2, 1])
        self.assertEqual(data, [5, 2, 9, 1, 5])

    def test_urut_gelembung_berhenti_dini(self):
        # Data yang sudah terurut cukup satu putaran (4 perbandingan x 2 pemanggilan).
        panggilan = []
        urut_gelembung([1, 2, 3, 4, 5], lambda x: panggilan.append(x) or x)
        self.assertEqual(len(panggilan), 8)

    def test_urut_gelembung_stabil(self):
        data = [("b", 1), ("a", 1), ("c", 0)]
        self.assertEqual(urut_gelembung(data, lambda x: x[1]), [("c", 0), ("b", 1), ("a", 1)])

    def test_jumlah_rekursif(self):
        self.assertEqual(jumlah_rekursif([]), 0)
        self.assertEqual(jumlah_rekursif([1, 2, 3, 4, 5]), 15)
        self.assertEqual(jumlah_rekursif(list(range(3000))), sum(range(3000)))


class TestPencarian(unittest.TestCase):
    def test_cari_teks(self):
        data = ["Laptop", "Sepatu Lari", "laptop gaming"]
        self.assertEqual(cari_teks(data, "LAPTOP", lambda x: x), ["Laptop", "laptop gaming"])
        self.assertEqual(cari_teks(data, "  ", lambda x: x), data)
        self.assertEqual(cari_teks(data, "hp", lambda x: x), [])


class TestHitung(unittest.TestCase):
    def test_riwayat(self):
        a = Setoran(1, 1000, date(2026, 12, 1), "a")
        b = Setoran(1, 2000, date(2026, 12, 3), "b")
        c = Setoran(1, 3000, date(2026, 12, 3), "c")
        lain = Setoran(2, 500, date(2026, 12, 2))
        hasil = hitung.riwayat([a, b, lain, c], 1)
        self.assertEqual([x.catatan for x in hasil], ["c", "b", "a"])
        self.assertEqual(hitung.riwayat([a], 9), [])

    def test_total_semua_args(self):
        self.assertEqual(hitung.total_semua(), 0)
        self.assertEqual(hitung.total_semua(100, 200, 300), 600)
        self.assertEqual(hitung.total_semua(*[1, 2, 3]), 6)

    def test_saring_target_kwargs(self):
        laptop = Target(1, "Laptop", 1000, date(2027, 1, 1))
        sepatu = Target(2, "Sepatu", 500, date(2027, 1, 1))
        setoran = [Setoran(2, 500)]  # sepatu sudah tercapai
        semua = [laptop, sepatu]
        self.assertEqual(hitung.saring_target(semua, setoran), semua)
        self.assertEqual(hitung.saring_target(semua, setoran, kata="lap"), [laptop])
        self.assertEqual(hitung.saring_target(semua, setoran, status="tercapai"), [sepatu])
        self.assertEqual(hitung.saring_target(semua, setoran, status="belum"), [laptop])
        with self.assertRaises(ValueError):
            hitung.saring_target(semua, setoran, warna="merah")
        with self.assertRaises(ValueError):
            hitung.saring_target(semua, setoran, status="entah")

    def test_urutkan_target(self):
        a = Target(1, "Buku", 900, date(2027, 3, 1))
        b = Target(2, "Anting", 300, date(2027, 1, 1))
        c = Target(3, "Casing", 600, date(2027, 2, 1))
        setoran = [Setoran(1, 450), Setoran(2, 30)]  # progres: a 0.5, b 0.1, c 0.0
        urut = lambda kunci, turun=False: [t.id for t in hitung.urutkan_target([a, b, c], setoran, kunci, turun)]
        self.assertEqual(urut("Tenggat"), [2, 3, 1])
        self.assertEqual(urut("Nama"), [2, 1, 3])
        self.assertEqual(urut("Nominal", True), [1, 3, 2])
        self.assertEqual(urut("Progres"), [3, 2, 1])
        with self.assertRaises(ValueError):
            hitung.urutkan_target([a], setoran, "Warna")

    def test_sisa_uang_dan_hari(self):
        self.assertEqual(hitung.sisa_uang(1000, 400), 600)
        self.assertEqual(hitung.sisa_uang(1000, 1500), 0)
        hari_ini = date(2026, 12, 21)
        self.assertEqual(hitung.sisa_hari(date(2026, 12, 31), hari_ini), 10)
        self.assertEqual(hitung.teks_sisa_hari(date(2026, 12, 31), hari_ini), "10 hari lagi")
        self.assertEqual(hitung.teks_sisa_hari(date(2026, 12, 21), hari_ini), "tenggat hari ini")
        self.assertEqual(hitung.teks_sisa_hari(date(2026, 12, 18), hari_ini), "lewat 3 hari")

    def test_ubah_nominal(self):
        self.assertEqual(validasi.ubah_nominal("1.500.000"), 1500000)
        for salah in ("abc", "", "0", "-5"):
            with self.assertRaises(ValueError):
                validasi.ubah_nominal(salah)

    def test_ubah_tanggal(self):
        self.assertEqual(validasi.ubah_tanggal("2027-03-01"), date(2027, 3, 1))
        self.assertEqual(validasi.ubah_tanggal("2027/03/01"), date(2027, 3, 1))
        with self.assertRaises(ValueError):
            validasi.ubah_tanggal("besok")

    def test_rupiah_dan_persen(self):
        self.assertEqual(hitung.rupiah(1500000), "Rp1.500.000")
        self.assertEqual(hitung.persen(500, 1000), 0.5)
        self.assertEqual(hitung.persen(2000, 1000), 1.0)

    def test_terkumpul(self):
        setoran = [Setoran(1, 250), Setoran(1, 250), Setoran(2, 100)]
        self.assertEqual(hitung.terkumpul(setoran, 1), 500)

    def test_per_hari(self):
        self.assertEqual(hitung.per_hari(1000, 0, date(2026, 12, 31), date(2026, 12, 21)), 100)
        self.assertEqual(hitung.per_hari(1000, 1000, date(2026, 12, 31), date(2026, 12, 21)), 0)
        self.assertEqual(hitung.per_hari(1000, 400, date(2026, 12, 1), date(2026, 12, 21)), 600)

    def test_streak(self):
        setoran = [Setoran(1, 1, date(2026, 11, d)) for d in (17, 18, 19)]
        self.assertEqual(hitung.streak(setoran, date(2026, 11, 19)), 3)
        self.assertEqual(hitung.streak(setoran, date(2026, 11, 22)), 0)
        self.assertTrue(hitung.sudah_nabung(setoran, date(2026, 11, 19)))
        self.assertFalse(hitung.sudah_nabung(setoran, date(2026, 11, 20)))


class TestModel(unittest.TestCase):
    def test_target_tidak_valid(self):
        with self.assertRaises(ValueError):
            Target(1, "  ", 1000, date(2027, 1, 1))
        with self.assertRaises(ValueError):
            Target(1, "Laptop", 0, date(2027, 1, 1))
        with self.assertRaises(ValueError):
            Setoran(1, -5)

    def test_pemisah_dibersihkan(self):
        self.assertEqual(Target(1, "Lap|top", 10, date(2027, 1, 1)).nama, "Lap/top")


class TestPenyimpanan(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "data.txt")

    def test_simpan_lalu_muat(self):
        targets = [Target(1, "Laptop", 8000000, date(2027, 3, 1))]
        setoran = [Setoran(1, 20000, date(2026, 11, 18), "uang jajan")]
        penyimpanan.simpan(targets, setoran, self.path)
        t, s = penyimpanan.muat(self.path)
        self.assertEqual((t[0].nama, t[0].tenggat), ("Laptop", date(2027, 3, 1)))
        self.assertEqual((s[0].nominal, s[0].catatan), (20000, "uang jajan"))

    def test_file_belum_ada(self):
        self.assertEqual(penyimpanan.muat(self.path), ([], []))

    def test_file_rusak_tidak_crash(self):
        with open(self.path, "wb") as f:
            f.write(b"\xff\xfe\x00\xff")  # bukan teks UTF-8 yang valid
        self.assertEqual(penyimpanan.muat(self.path), ([], []))

    def test_baris_rusak_dilewati(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("TARGET|1|Laptop|8000000|2027/03/01\nSAMPAH\nTARGET|x|Rusak|abc|kemarin\nSETOR|1|2026-11-19|15000\n")
        t, s = penyimpanan.muat(self.path)
        self.assertEqual((len(t), len(s)), (1, 1))
        self.assertEqual(t[0].tenggat, date(2027, 3, 1))

    def test_urut_id_dan_setoran_tanpa_target_dibuang(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("TARGET|3|C|10|2027-01-01\nTARGET|1|A|10|2027-01-01\nSETOR|1|2026-11-19|5\nSETOR|99|2026-11-19|5\n")
        t, s = penyimpanan.muat(self.path)
        self.assertEqual([x.id for x in t], [1, 3])
        self.assertEqual([x.target_id for x in s], [1])


if __name__ == "__main__":
    unittest.main()
