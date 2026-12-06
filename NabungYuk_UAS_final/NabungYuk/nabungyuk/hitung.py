import math  
from datetime import date, timedelta  

from .algoritma import cari_teks, jumlah_rekursif, urut_gelembung


def rupiah(angka):
    return "Rp" + f"{angka:,}".replace(",", ".")


def total_semua(*nominal):
    return jumlah_rekursif(list(nominal))


def terkumpul(setoran, target_id):
    return total_semua(*[s.nominal for s in setoran if s.target_id == target_id])


def riwayat(setoran, target_id):
    milik = [s for s in setoran if s.target_id == target_id]
    milik.reverse()
    return urut_gelembung(milik, lambda s: s.tanggal, turun=True)


def persen(kumpul, nominal):
    """Persentase pencapaian (0.0 sampai 1.0, tidak lebih dari 1)."""
    return min(kumpul / nominal, 1.0)


def sisa_uang(nominal, kumpul):
    return max(nominal - kumpul, 0)


def sisa_hari(tenggat, hari_ini=None):
    """Selisih hari dari hari ini sampai tenggat (negatif bila terlewat)."""
    hari_ini = hari_ini or date.today()
    return (tenggat - hari_ini).days


def teks_sisa_hari(tenggat, hari_ini=None):
    n = sisa_hari(tenggat, hari_ini)
    if n > 0:
        return f"{n} hari lagi"
    if n == 0:
        return "tenggat hari ini"
    return f"lewat {-n} hari"


def per_hari(nominal, kumpul, tenggat, hari_ini=None):
    sisa = sisa_uang(nominal, kumpul)
    hari = sisa_hari(tenggat, hari_ini)
    if hari <= 0:
        return sisa
    return math.ceil(sisa / hari)


def sudah_nabung(setoran, hari_ini=None):
    hari_ini = hari_ini or date.today()
    return any(s.tanggal == hari_ini for s in setoran)


def streak(setoran, hari_ini=None):
    hari_ini = hari_ini or date.today()
    tanggal = {s.tanggal for s in setoran}
    hari = hari_ini if hari_ini in tanggal else hari_ini - timedelta(days=1)
    jumlah = 0
    while hari in tanggal:
        jumlah += 1
        hari -= timedelta(days=1)
    return jumlah


def saring_target(targets, setoran, **filter):
   
    tak_dikenal = set(filter) - {"kata", "status"}
    if tak_dikenal:
        raise ValueError(f"Filter tidak dikenal: {', '.join(sorted(tak_dikenal))}")
    status = filter.get("status", "semua")
    if status not in ("semua", "belum", "tercapai"):
        raise ValueError("Status harus 'semua', 'belum', atau 'tercapai'")

    hasil = cari_teks(targets, filter.get("kata", ""), lambda t: t.nama)
    if status == "semua":
        return hasil
    tercapai = lambda t: sisa_uang(t.nominal, terkumpul(setoran, t.id)) == 0
    return [t for t in hasil if tercapai(t) == (status == "tercapai")]


def urutkan_target(targets, setoran, kunci="Tenggat", turun=False):
    progres = {t.id: persen(terkumpul(setoran, t.id), t.nominal) for t in targets}
    pengambil = {
        "Tenggat": lambda t: t.tenggat,
        "Nama": lambda t: t.nama.lower(),
        "Nominal": lambda t: t.nominal,
        "Progres": lambda t: progres[t.id],
    }
    if kunci not in pengambil:
        raise ValueError(f"Kolom urut tidak dikenal: {kunci}")
    return urut_gelembung(targets, pengambil[kunci], turun)
