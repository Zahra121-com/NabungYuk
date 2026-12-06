from datetime import datetime


def ubah_tanggal(teks):
    try:
        return datetime.strptime(teks.strip().replace("/", "-"), "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("Tanggal harus berformat YYYY-MM-DD, contoh 2027-03-01") from None


def ubah_nominal(teks):
    try:
        angka = int(teks.replace(".", "").replace(",", "").strip())
    except ValueError:
        raise ValueError("Nominal harus berupa angka, contoh 1500000") from None
    if angka <= 0:
        raise ValueError("Nominal harus lebih dari 0")
    return angka
