"""Akıllı Belge Tarayıcı • Yusuf Karabulut"""
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
import cv2 as cv
import numpy as np
from PIL import Image, ImageOps, ImageTk
from src.tarama import belge_bul, duzelt, filtre

DIZIN = Path(__file__).resolve().parent
LACIVERT, PANEL, YESIL, SOLUK = "#102536", "#193448", "#6DE1BB", "#B4CADA"


def oku(yol):
    with Image.open(yol) as im:
        rgb = ImageOps.exif_transpose(im).convert("RGB")
        rgb.thumbnail((3200, 3200))
        if min(rgb.size) < 50:
            raise ValueError("Görsel çok küçük.")
        return cv.cvtColor(np.asarray(rgb), cv.COLOR_RGB2BGR)


def pil(kare):
    if kare.ndim == 3:
        kare = cv.cvtColor(kare, cv.COLOR_BGR2RGB)
    return Image.fromarray(kare)


def kaydet(kare, yol):
    if Path(yol).suffix.lower() not in (".png", ".jpg", ".jpeg", ".pdf"):
        raise ValueError("PNG, JPG veya PDF seç.")
    pil(kare).convert("RGB").save(yol, quality=95, resolution=200.0)


class Tarayici:
    def __init__(self, root):
        self.root = root
        root.title("Akıllı Belge Tarayıcı   /   Yusuf Karabulut")
        root.geometry("1120x710")
        root.minsize(830, 570)
        root.configure(bg=LACIVERT)
        root.option_add("*Font", "{Segoe UI} 10")
        self.mod = tk.StringVar(value="Siyah beyaz")
        self.c = tk.IntVar(value=11)
        self.durum = tk.StringVar()
        self.secili = self.son = self.resim = None
        ust = tk.Frame(root, bg=LACIVERT)
        ust.pack(fill="x", padx=22, pady=16)
        tk.Label(ust, text="Belge Tarayıcı", font=("Segoe UI", 19, "bold"),
                 fg="white", bg=LACIVERT).pack(side="left", padx=(0, 22))
        self.dugme(ust, "Dosya aç", self.ac, True)
        self.dugme(ust, "Webcam", self.kamera)
        self.dugme(ust, "Örnek yükle", lambda: self.yukle(DIZIN/"ornekler"/"plan.jpg"))
        self.dugme(ust, "Farklı kaydet", self.disari, True, "right")

        alt = tk.Frame(root, bg=PANEL)
        alt.pack(fill="x", side="bottom")
        tk.Label(alt, textvariable=self.durum, bg=PANEL, fg=YESIL,
                 anchor="w").pack(fill="x", padx=22, pady=10)
        bar = tk.Frame(root, bg=LACIVERT)
        bar.pack(fill="x", side="bottom", padx=18, pady=12)
        self.dugme(bar, "Yeniden bul", self.bul)
        self.dugme(bar, "90° döndür", self.dondur)
        for m in ("Renkli", "Gri", "Kontrast", "Siyah beyaz"):
            tk.Radiobutton(bar, text=m, variable=self.mod, value=m, command=self.goster,
                           bg=LACIVERT, fg="white", selectcolor=PANEL,
                           activebackground=PANEL, activeforeground=YESIL).pack(side="left")
        tk.Label(bar, text="Eşik C", bg=LACIVERT, fg=SOLUK).pack(side="left", padx=4)
        tk.Scale(bar, from_=1, to=25, variable=self.c, orient="horizontal", length=108,
                 bg=LACIVERT, fg="white", troughcolor=PANEL, highlightthickness=0,
                 command=lambda _: self.goster()).pack(side="left")
        govde = tk.Frame(root, bg=LACIVERT)
        govde.pack(fill="both", expand=True, padx=16)
        self.sol, self.sag = [self.alan(govde, t) for t in
                             ("01    Kaynak   /   Köşeleri sürükle", "02    Tarama önizlemesi")]
        self.sol.bind("<Button-1>", self.sec)
        self.sol.bind("<B1-Motion>", self.tasi)
        self.sol.bind("<ButtonRelease-1>", self.birak)
        self.sol.bind("<Configure>", lambda _: self.ciz())
        self.sag.bind("<Configure>", lambda _: self.goster())
        self.yukle(DIZIN/"ornekler"/"plan.jpg")

    def dugme(self, yer, ad, islem, vurgu=False, taraf="left"):
        tk.Button(yer, text=ad, command=islem, relief="flat", cursor="hand2",
                  bg=YESIL if vurgu else PANEL, fg=LACIVERT if vurgu else "white",
                  padx=12, pady=6, bd=0).pack(side=taraf, padx=4)

    def alan(self, yer, baslik):
        kutu = tk.Frame(yer, bg=PANEL, width=1)
        kutu.pack(side="left", expand=True, fill="both", padx=6)
        tk.Label(kutu, text=baslik, fg=SOLUK, bg=PANEL,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=14, pady=9)
        tuval = tk.Canvas(kutu, bg="#0A1C29", highlightthickness=0, width=1, height=1)
        tuval.pack(fill="both", expand=True)
        return tuval

    def ac(self):
        yol = filedialog.askopenfilename(filetypes=[("Görseller", "*.png *.jpg *.jpeg *.bmp *.webp")])
        if yol:
            self.yukle(yol)

    def yukle(self, yol):
        try:
            self.resim = oku(yol)
            self.bul()
        except (OSError, ValueError, cv.error) as hata:
            messagebox.showerror("Dosya açılamadı", str(hata))

    def kamera(self):
        cap = cv.VideoCapture(0)
        if not cap.isOpened():
            cap.release()
            messagebox.showwarning("Webcam", "Kamera açılamadı. İzinleri kontrol et veya dosya aç.")
            return
        pencere = tk.Toplevel(self.root)
        pencere.title("Webcam • Belgenin tamamını kadraja al")
        ekran = tk.Label(pencere)
        ekran.pack()
        pencere.grab_set()

        def kapat():
            cap.release()
            pencere.destroy()

        def cek():
            self.resim = ekran.kare.copy()
            kapat()
            self.bul()

        def izle():
            if not pencere.winfo_exists():
                return
            ok, kare = cap.read()
            if not ok:
                kapat()
                messagebox.showwarning("Webcam", "Görüntü alınamadı.")
                return
            ekran.kare = kare
            im = pil(kare)
            im.thumbnail((800, 480))
            ekran.foto = ImageTk.PhotoImage(im)
            ekran.config(image=ekran.foto)
            pencere.after(40, izle)

        tk.Button(pencere, text="Fotoğraf çek", command=cek).pack(fill="x")
        pencere.protocol("WM_DELETE_WINDOW", kapat)
        izle()

    def bul(self):
        self.donus = 0
        self.noktalar = belge_bul(self.resim)
        if self.noktalar is None:
            h, w = self.resim.shape[:2]
            self.noktalar = np.float32([[.1,.1],[.9,.1],[.9,.9],[.1,.9]]) * [w-1,h-1]
            self.durum.set("Belge bulunamadı. Dört noktayı elle yerleştir.")
        else:
            self.durum.set("Dört köşe bulundu. Gerekirse yeşil noktaları taşı, ardından kaydet.")
        self.ciz()
        self.hesapla()

    def yerlestir(self, tuval, kare):
        w, h = tuval.winfo_width(), tuval.winfo_height()
        im = pil(kare)
        oran = min(max(1,w-24)/im.width, max(1,h-24)/im.height)
        boyut = (max(1, round(im.width*oran)), max(1, round(im.height*oran)))
        x, y = (w-boyut[0])//2, (h-boyut[1])//2
        tuval.delete("all")
        tuval.foto = ImageTk.PhotoImage(im.resize(boyut, Image.Resampling.BILINEAR))
        tuval.create_image(x, y, image=tuval.foto, anchor="nw")
        return oran, np.array([x, y])

    def ciz(self):
        if self.resim is None:
            return
        self.oran, self.konum = self.yerlestir(self.sol, self.resim)
        self.isaretle()

    def isaretle(self):
        self.sol.delete("secim")
        p = self.noktalar*self.oran + self.konum
        self.sol.create_polygon(*p.flatten(), outline=YESIL, fill="", width=3, tags="secim")
        for x, y in p:
            self.sol.create_oval(x-8,y-8,x+8,y+8,fill=YESIL,outline=LACIVERT,width=2,tags="secim")

    def sec(self, olay):
        uzaklik = np.linalg.norm(self.noktalar*self.oran+self.konum-[olay.x,olay.y], axis=1)
        self.secili = uzaklik.argmin() if uzaklik.min() < 24 else None

    def tasi(self, olay):
        if self.secili is not None:
            h, w = self.resim.shape[:2]
            yeni = ([olay.x,olay.y]-self.konum)/self.oran
            self.noktalar[self.secili] = np.clip(yeni, 0, [w-1,h-1])
            self.isaretle()

    def birak(self, olay):
        if self.secili is not None:
            self.secili = None
            self.durum.set("Elle seçim uygulandı. Önizlemeyi kontrol et.")
            self.hesapla()

    def hesapla(self):
        try:
            self.duz = duzelt(self.resim, self.noktalar)
        except ValueError as hata:
            self.duz = self.son = None
            self.sag.delete("all")
            self.durum.set(str(hata))
        self.goster()

    def dondur(self):
        self.donus = (self.donus+1) % 4
        self.goster()

    def goster(self):
        if getattr(self, "duz", None) is not None:
            self.son = filtre(self.duz, self.mod.get(), self.c.get())
            self.son = np.ascontiguousarray(np.rot90(self.son, -self.donus))
            self.yerlestir(self.sag, self.son)

    def disari(self):
        if self.son is None:
            return
        yol = filedialog.asksaveasfilename(defaultextension=".pdf",
                filetypes=[("PDF","*.pdf"),("PNG","*.png"),("JPEG","*.jpg")])
        if yol:
            try:
                kaydet(self.son, yol)
                self.durum.set("Kaydedildi • " + Path(yol).name)
            except (OSError, ValueError) as hata:
                messagebox.showerror("Kayıt hatası", str(hata))


if __name__ == "__main__":
    pencere = tk.Tk()
    Tarayici(pencere)
    pencere.mainloop()
