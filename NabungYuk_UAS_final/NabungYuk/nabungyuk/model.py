from datetime import date  

def bersihkan(teks):
    return str(teks).replace("|", "/").strip()


class Target:
    def __init__(self, id_target, nama, nominal, tenggat):

        nama = bersihkan(nama)
        if not nama:
            raise ValueError("Nama target tidak boleh kosong")
        if nominal <= 0:
            raise ValueError("Nominal harus lebih dari 0")
        self.id = id_target
        self.nama = nama
        self.nominal = nominal
        self.tenggat = tenggat


class Setoran:

    def __init__(self, target_id, nominal, tanggal=None, catatan=""):
       
        if nominal <= 0:
            raise ValueError("Nominal harus lebih dari 0")
        self.target_id = target_id
        self.nominal = nominal
        self.tanggal = tanggal or date.today()
        self.catatan = bersihkan(catatan)
