from tkinter import messagebox

import customtkinter as ctk

from . import hitung, penyimpanan
from .algoritma import cari_teks, urut_gelembung
from .model import Setoran, Target
from .validasi import ubah_nominal, ubah_tanggal

BG = "#FAFAF7"
KRIM = "#F2F5EF"
SAGE_MUDA = "#C7D3C1"
SAGE = "#A8B5A0"
SAGE_TUA = "#5F7A58"
TEKS = "#3B4A38"

KOLOM_URUT = ["Tenggat", "Nama", "Nominal", "Progres"]
STATUS = {"Semua": "semua", "Belum tercapai": "belum", "Tercapai": "tercapai"}


def label(induk, teks, **opsi):
    return ctk.CTkLabel(induk, text=teks, text_color=opsi.pop("text_color", TEKS), **opsi)


def tombol(induk, teks, perintah, warna=SAGE, teks_warna=TEKS, **opsi):
    return ctk.CTkButton(induk, text=teks, command=perintah, fg_color=warna,
                         hover_color=SAGE_MUDA, text_color=teks_warna, **opsi)


def menu(induk, nilai, perintah, **opsi):
    return ctk.CTkOptionMenu(induk, values=nilai, command=perintah, fg_color=SAGE,
                             button_color=SAGE_TUA, button_hover_color=SAGE_TUA,
                             text_color=TEKS, dropdown_fg_color=KRIM,
                             dropdown_text_color=TEKS, dropdown_hover_color=SAGE_MUDA, **opsi)


class Dialog(ctk.CTkToplevel):
    def __init__(self, induk, judul, kolom, aksi):
        super().__init__(induk)
        self.title(judul)
        self.geometry(f"360x{100 + 75 * len(kolom)}")
        self.configure(fg_color=BG)
        self.aksi = aksi
        self.after(100, self.grab_set)

        self.isian = []
        for teks, contoh in kolom:
            label(self, teks, anchor="w").pack(fill="x", padx=24, pady=(14, 0))
            entri = ctk.CTkEntry(self, placeholder_text=contoh, fg_color=KRIM,
                                 border_color=SAGE_MUDA, text_color=TEKS)
            entri.pack(fill="x", padx=24)
            self.isian.append(entri)
        tombol(self, "Simpan", self.simpan).pack(pady=20)

    def simpan(self):
        try:
            self.aksi([e.get() for e in self.isian])
        except ValueError as galat:
            messagebox.showwarning("Oops", str(galat), parent=self)
            return
        self.destroy()


class Riwayat(ctk.CTkToplevel):
    LEBAR = (40, 100, 120)
    PENGAMBIL = {
        "Tanggal": lambda s: s.tanggal,
        "Nominal": lambda s: s.nominal,
        "Catatan": lambda s: s.catatan.lower(),
    }

    def __init__(self, induk, target, setoran):
        super().__init__(induk)
        self.title(f"Riwayat: {target.nama}")
        self.geometry("520x560")
        self.configure(fg_color=BG)
        self.after(100, self.grab_set)

        self.data = hitung.riwayat(setoran, target.id)
        self.kunci, self.turun = "Tanggal", True

        total = hitung.total_semua(*[s.nominal for s in self.data])
        label(self, target.nama, font=("Georgia", 20, "bold"), text_color=SAGE_TUA).pack(pady=(18, 0))
        label(self, f"{len(self.data)} setoran  |  total {hitung.rupiah(total)}").pack(pady=(0, 10))

        self.cari = ctk.CTkEntry(self, placeholder_text="Cari tanggal atau catatan...",
                                 fg_color=KRIM, border_color=SAGE_MUDA, text_color=TEKS)
        self.cari.pack(fill="x", padx=16, pady=(0, 8))
        self.cari.bind("<KeyRelease>", lambda e: self.isi_tabel())

        self.buat_kepala()
        self.isi = ctk.CTkScrollableFrame(self, fg_color=BG)
        self.isi.pack(fill="both", expand=True, padx=12)
        tombol(self, "Tutup", self.destroy).pack(pady=16)
        self.isi_tabel()

    def buat_kepala(self):
        kepala = ctk.CTkFrame(self, fg_color="transparent")
        kepala.pack(fill="x", padx=16)
        kepala.grid_columnconfigure(3, weight=1)
        label(kepala, "No", width=self.LEBAR[0], anchor="w",
              font=("Georgia", 13, "bold")).grid(row=0, column=0, padx=6)
        self.judul = {}
        for kol, nama in enumerate(self.PENGAMBIL, start=1):
            opsi = {"width": self.LEBAR[kol]} if kol < 3 else {}
            self.judul[nama] = tombol(kepala, nama, lambda n=nama: self.urut_ke(n),
                                      SAGE_MUDA, height=28, **opsi)
            self.judul[nama].grid(row=0, column=kol, padx=2, sticky="ew" if kol == 3 else "w")

    def urut_ke(self, kunci):
        if kunci == self.kunci:
            self.turun = not self.turun
        else:
            self.kunci, self.turun = kunci, False
        self.isi_tabel()

    def isi_tabel(self):
        for w in self.isi.winfo_children():
            w.destroy()
        for nama, tombol_judul in self.judul.items():
            tanda = (" v" if self.turun else " ^") if nama == self.kunci else ""
            tombol_judul.configure(text=nama + tanda)

        hasil = cari_teks(self.data, self.cari.get(),
                          lambda s: f"{s.tanggal:%d-%m-%Y} {s.catatan}")
        hasil = urut_gelembung(hasil, self.PENGAMBIL[self.kunci], self.turun)
        if not hasil:
            pesan = "Belum ada setoran." if not self.data else "Tidak ada setoran yang cocok."
            label(self.isi, pesan).pack(pady=30)
        for nomor, s in enumerate(hasil, start=1):
            self.baris_tabel(nomor, s)

    def baris_tabel(self, nomor, s):
        baris = ctk.CTkFrame(self.isi, fg_color=KRIM if nomor % 2 else BG, corner_radius=6)
        baris.pack(fill="x", pady=1)
        baris.grid_columnconfigure(3, weight=1)
        isi = (str(nomor), f"{s.tanggal:%d-%m-%Y}", hitung.rupiah(s.nominal), s.catatan or "-")
        for kol, teks in enumerate(isi):
            opsi = {"width": self.LEBAR[kol]} if kol < 3 else {}
            label(baris, teks, anchor="w", **opsi).grid(
                row=0, column=kol, padx=6, pady=4, sticky="ew" if kol == 3 else "w")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("light")
        self.title("NabungYuk")
        self.geometry("520x700")
        self.configure(fg_color=BG)
        self.targets, self.setoran = penyimpanan.muat()
        self.turun = False
        self.buat_layout()
        self.tampilkan()

    def buat_layout(self):
        judul = label(self, "NabungYuk", font=("Georgia", 28, "bold"), text_color=SAGE_TUA)
        judul.pack(pady=(18, 0))

        self.info = label(self, "")
        self.info.pack()

        self.banner = ctk.CTkLabel(self, text="", corner_radius=10, height=38, text_color=TEKS)
        self.banner.pack(fill="x", padx=16, pady=10)

        self.cari = ctk.CTkEntry(self, placeholder_text="Cari target...", fg_color=KRIM,
                                 border_color=SAGE_MUDA, text_color=TEKS)
        self.cari.pack(fill="x", padx=16, pady=(0, 8))
        self.cari.bind("<KeyRelease>", lambda e: self.tampilkan())

        kontrol = ctk.CTkFrame(self, fg_color="transparent")
        kontrol.pack(fill="x", padx=16, pady=(0, 8))
        label(kontrol, "Urutkan:").pack(side="left")
        self.menu_urut = menu(kontrol, KOLOM_URUT, lambda _: self.tampilkan(), width=100)
        self.menu_urut.set("Tenggat")
        self.menu_urut.pack(side="left", padx=4)
        self.tombol_arah = tombol(kontrol, "Naik", self.balik_arah, width=60)
        self.tombol_arah.pack(side="left")
        self.menu_status = menu(kontrol, list(STATUS), lambda _: self.tampilkan(), width=130)
        self.menu_status.set("Semua")
        self.menu_status.pack(side="right")

        self.daftar = ctk.CTkScrollableFrame(self, fg_color=BG)
        self.daftar.pack(fill="both", expand=True, padx=12)

        tombol(self, "+ Tambah Target", self.form_target, height=40).pack(fill="x", padx=16, pady=16)

    def balik_arah(self):
        self.turun = not self.turun
        self.tombol_arah.configure(text="Turun" if self.turun else "Naik")
        self.tampilkan()

    def tampilkan(self):
        for w in self.daftar.winfo_children():
            w.destroy()
        self.perbarui_status()

        hasil = hitung.saring_target(self.targets, self.setoran,
                                     kata=self.cari.get(), status=STATUS[self.menu_status.get()])
        hasil = hitung.urutkan_target(hasil, self.setoran, self.menu_urut.get(), self.turun)
        if not hasil:
            pesan = "Belum ada target." if not self.targets else "Tidak ada target yang cocok."
            label(self.daftar, pesan).pack(pady=30)
        for t in hasil:
            self.kartu(t)

    def perbarui_status(self):
        total = hitung.total_semua(*[s.nominal for s in self.setoran])
        self.info.configure(
            text=f"Streak: {hitung.streak(self.setoran)} hari berturut-turut"
                 f"  |  Total terkumpul: {hitung.rupiah(total)}")
        if hitung.sudah_nabung(self.setoran):
            self.banner.configure(text="Mantap, hari ini kamu sudah nabung!", fg_color=SAGE_MUDA)
        else:
            self.banner.configure(text="Kamu belum nabung hari ini. Yuk catat sekarang!", fg_color=SAGE)

    def kartu(self, t):
        kumpul = hitung.terkumpul(self.setoran, t.id)
        p = hitung.persen(kumpul, t.nominal)

        k = ctk.CTkFrame(self.daftar, fg_color=KRIM, corner_radius=12)
        k.pack(fill="x", padx=6, pady=6)
        label(k, t.nama, font=("Georgia", 17, "bold")).pack(anchor="w", padx=14, pady=(12, 0))
        label(k, f"{hitung.rupiah(kumpul)} dari {hitung.rupiah(t.nominal)} ({p * 100:.0f}%)").pack(anchor="w", padx=14)

        bar = ctk.CTkProgressBar(k, progress_color=SAGE_TUA, fg_color=SAGE_MUDA)
        bar.set(p)
        bar.pack(fill="x", padx=14, pady=8)

        self.info_sisa(k, t, kumpul)
        self.tombol_kartu(k, t)

    def info_sisa(self, k, t, kumpul):
        sisa = hitung.sisa_uang(t.nominal, kumpul)
        if sisa == 0:
            label(k, "Target tercapai, selamat!", text_color=SAGE_TUA,
                  font=("Georgia", 13, "bold")).pack(anchor="w", padx=14)
            return
        harian = hitung.rupiah(hitung.per_hari(t.nominal, kumpul, t.tenggat))
        label(k, f"Tinggal {hitung.rupiah(sisa)} lagi  |  {hitung.teks_sisa_hari(t.tenggat)}",
              font=("Georgia", 13, "bold")).pack(anchor="w", padx=14)
        label(k, f"Tenggat {t.tenggat:%d-%m-%Y}  |  Tabung {harian}/hari").pack(anchor="w", padx=14)

    def tombol_kartu(self, k, t):
        baris = ctk.CTkFrame(k, fg_color="transparent")
        baris.pack(fill="x", padx=10, pady=12)
        tombol(baris, "Catat Nabung", lambda: self.form_setor(t), width=120).pack(side="left", padx=3)
        tombol(baris, "Riwayat", lambda: Riwayat(self, t, self.setoran), width=90).pack(side="left", padx=3)
        tombol(baris, "Hapus", lambda: self.hapus(t), SAGE_TUA, "white", width=70).pack(side="right", padx=3)

    def simpan(self):
        penyimpanan.simpan(self.targets, self.setoran)
        self.tampilkan()

    def form_target(self):
        def aksi(v):
            baru_id = max([t.id for t in self.targets], default=0) + 1
            self.targets.append(Target(baru_id, v[0], ubah_nominal(v[1]), ubah_tanggal(v[2])))
            self.simpan()

        Dialog(self, "Tambah Target", [("Mau beli apa?", "Laptop"),
                                       ("Target nominal (Rp)", "8000000"),
                                       ("Tenggat (YYYY-MM-DD)", "2027-03-01")], aksi)

    def form_setor(self, t):
        def aksi(v):
            self.setoran.append(Setoran(t.id, ubah_nominal(v[0]), catatan=v[1]))
            self.simpan()

        Dialog(self, f"Catat Nabung: {t.nama}", [("Nominal hari ini (Rp)", "15000"),
                                                 ("Catatan (opsional)", "sisa uang jajan")], aksi)

    def hapus(self, t):
        if messagebox.askyesno("Hapus", f"Hapus target '{t.nama}' beserta setorannya?"):
            self.targets.remove(t)
            self.setoran = [s for s in self.setoran if s.target_id != t.id]
            self.simpan()
