def cari_biner(data, kunci, ambil):
    kiri, kanan = 0, len(data) - 1
    while kiri <= kanan:
        tengah = (kiri + kanan) // 2
        nilai = ambil(data[tengah])
        if nilai == kunci:
            return tengah
        if nilai < kunci:
            kiri = tengah + 1     
        else:
            kanan = tengah - 1    
    return -1


def urut_gelembung(data, ambil, turun=False):
   
    hasil = list(data)
    for i in range(len(hasil) - 1):
        tertukar = False
        for j in range(len(hasil) - 1 - i):
            a, b = ambil(hasil[j]), ambil(hasil[j + 1])
            if (a < b) if turun else (a > b):
                hasil[j], hasil[j + 1] = hasil[j + 1], hasil[j]
                tertukar = True
        if not tertukar:  
            break
    return hasil


def jumlah_rekursif(angka):

    if not angka:                  
        return 0
    if len(angka) == 1:          
        return angka[0]
    tengah = len(angka) // 2
    return jumlah_rekursif(angka[:tengah]) + jumlah_rekursif(angka[tengah:])


def cari_teks(data, kata, ambil):
    kata = kata.strip().lower()
    if not kata:
        return list(data)
    return [d for d in data if kata in ambil(d).lower()]
