
import os

from .algoritma import cari_biner, urut_gelembung
from .model import Setoran, Target
from .validasi import ubah_tanggal

FILE_DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.txt")


def _baca_baris(bagian):
    if bagian[0] == "TARGET":
        return Target(int(bagian[1]), bagian[2], int(bagian[3]), ubah_tanggal(bagian[4]))
    if bagian[0] == "SETOR":
        catatan = bagian[4] if len(bagian) > 4 else ""
        return Setoran(int(bagian[1]), int(bagian[3]), ubah_tanggal(bagian[2]), catatan)
    return None


def muat(path=FILE_DATA):
    targets, setoran = [], []
    try:
        with open(path, "r", encoding="utf-8") as f:
            for baris in f:
                try:
                    data = _baca_baris(baris.strip().split("|"))
                except (ValueError, IndexError):
                    print("Baris dilewati:", baris.strip())
                    continue
                if isinstance(data, Target):
                    targets.append(data)
                elif isinstance(data, Setoran):
                    setoran.append(data)
    except FileNotFoundError:
        print("File data belum ada, memulai dengan data kosong.")
        return [], []
    except UnicodeDecodeError:
        print("File data rusak dan tidak bisa dibaca, memulai dengan data kosong.")
        return [], []

    targets = urut_gelembung(targets, lambda t: t.id)
    setoran = [s for s in setoran if cari_biner(targets, s.target_id, lambda t: t.id) != -1]
    return targets, setoran


def simpan(targets, setoran, path=FILE_DATA):
    with open(path, "w", encoding="utf-8") as f:
        for t in targets:
            f.write(f"TARGET|{t.id}|{t.nama}|{t.nominal}|{t.tenggat}\n")
        for s in setoran:
            f.write(f"SETOR|{s.target_id}|{s.tanggal}|{s.nominal}|{s.catatan}\n")
