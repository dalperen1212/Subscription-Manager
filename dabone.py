import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import webbrowser
from datetime import datetime

class AbonelikUygulamasi:
    def __init__(self, root):
        self.root = root
        self.root.title("Abonelik Yöneticisi")
        self.root.geometry("900x600")

        self.baglanti = sqlite3.connect("abonelikler.db")
        self.imlec = self.baglanti.cursor()
        self.tablo_olustur()


        self.panel_sol = tk.Frame(root, padx=10, pady=10)
        self.panel_sol.pack(side=tk.LEFT, fill=tk.Y)

        tk.Label(self.panel_sol, text="Abonelik Ekle", font=("Arial", 14, "bold")).pack(pady=10)

        self.ekle_etiket("Uygulama Adı:")
        self.entry_ad = tk.Entry(self.panel_sol)
        self.entry_ad.pack(fill=tk.X)

        self.ekle_etiket("Fiyat (TL):")
        self.entry_fiyat = tk.Entry(self.panel_sol)
        self.entry_fiyat.pack(fill=tk.X)

        self.ekle_etiket("Bitiş/Yenileme Tarihi (GG.AA.YYYY):")
        self.entry_tarih = tk.Entry(self.panel_sol)
        self.entry_tarih.pack(fill=tk.X)

        self.ekle_etiket("Kullanılan Hesap (Email):")
        self.entry_hesap = tk.Entry(self.panel_sol)
        self.entry_hesap.pack(fill=tk.X)

        self.ekle_etiket("Yönetim Linki (İptal URL'si):")
        self.entry_url = tk.Entry(self.panel_sol)
        self.entry_url.pack(fill=tk.X)

        tk.Button(self.panel_sol, text="Kaydet", command=self.kayit_ekle, bg="#4CAF50", fg="white").pack(pady=15, fill=tk.X)
        tk.Button(self.panel_sol, text="Seçileni Sil", command=self.kayit_sil, bg="#F44336", fg="white").pack(pady=5, fill=tk.X)
        tk.Button(self.panel_sol, text="Yönetim Sayfasına Git", command=self.linki_ac, bg="#2196F3", fg="white").pack(pady=5, fill=tk.X)


        self.panel_sag = tk.Frame(root, padx=10, pady=10)
        self.panel_sag.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)


        sutunlar = ("ID", "Ad", "Fiyat", "Tarih", "Hesap", "URL")
        self.agac = ttk.Treeview(self.panel_sag, columns=sutunlar, show="headings")
        
        self.agac.heading("ID", text="ID")
        self.agac.heading("Ad", text="Uygulama")
        self.agac.heading("Fiyat", text="Fiyat")
        self.agac.heading("Tarih", text="Yenileme Tarihi")
        self.agac.heading("Hesap", text="Hesap")
        self.agac.heading("URL", text="Link")


        self.agac.column("ID", width=30)
        self.agac.column("Ad", width=150)
        self.agac.column("Fiyat", width=80)
        self.agac.column("Tarih", width=100)
        self.agac.column("Hesap", width=150)
        self.agac.column("URL", width=0, stretch=tk.NO) # URL gizli kalsın, butonla açılsın

        self.agac.pack(fill=tk.BOTH, expand=True)


        self.lbl_toplam = tk.Label(self.panel_sag, text="Toplam Aylık Gider: 0 TL", font=("Arial", 12, "bold"), fg="red", anchor="e")
        self.lbl_toplam.pack(pady=10, fill=tk.X)

        self.listele()

    def ekle_etiket(self, metin):
        tk.Label(self.panel_sol, text=metin, anchor="w").pack(fill=tk.X, pady=(10, 0))

    def tablo_olustur(self):
        self.imlec.execute("""
            CREATE TABLE IF NOT EXISTS abonelikler (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ad TEXT,
                fiyat REAL,
                tarih TEXT,
                hesap TEXT,
                url TEXT
            )
        """)
        self.baglanti.commit()

    def kayit_ekle(self):
        try:
            fiyat = float(self.entry_fiyat.get())
            datetime.strptime(self.entry_tarih.get(), '%d.%m.%Y')
            
            self.imlec.execute("INSERT INTO abonelikler (ad, fiyat, tarih, hesap, url) VALUES (?, ?, ?, ?, ?)",
                               (self.entry_ad.get(), fiyat, self.entry_tarih.get(), self.entry_hesap.get(), self.entry_url.get()))
            self.baglanti.commit()
            
            self.entry_ad.delete(0, tk.END)
            self.entry_fiyat.delete(0, tk.END)
            self.entry_tarih.delete(0, tk.END)
            self.entry_hesap.delete(0, tk.END)
            self.entry_url.delete(0, tk.END)
            
            self.listele()
        except ValueError:
            messagebox.showerror("Hata", "Lütfen fiyatı sayı, tarihi GG.AA.YYYY formatında girin.")

    def kayit_sil(self):
        secili = self.agac.selection()
        if secili:
            id_num = self.agac.item(secili)['values'][0]
            self.imlec.execute("DELETE FROM abonelikler WHERE id=?", (id_num,))
            self.baglanti.commit()
            self.listele()

    def linki_ac(self):
        secili = self.agac.selection()
        if secili:
            url = self.agac.item(secili)['values'][5]
            if url:
                webbrowser.open(url)
            else:
                messagebox.showinfo("Bilgi", "Bu kayıt için link girilmemiş.")
        else:
            messagebox.showwarning("Uyarı", "Lütfen listeden bir abonelik seçin.")

    def listele(self):
        for i in self.agac.get_children():
            self.agac.delete(i)
            
        toplam = 0
        self.imlec.execute("SELECT * FROM abonelikler")
        veriler = self.imlec.fetchall()
        
        for veri in veriler:
            self.agac.insert("", tk.END, values=veri)
            toplam += veri[2] 

        self.lbl_toplam.config(text=f"Toplam Aylık Gider: {toplam:.2f} TL")

if __name__ == "__main__":
    root = tk.Tk()
    app = AbonelikUygulamasi(root)
    root.mainloop()
