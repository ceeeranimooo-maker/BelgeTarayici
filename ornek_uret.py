"""Bilinen köşelerle tekrarlanabilir, sentetik belge testleri."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import cv2 as cv
import numpy as np

KLASOR = Path(__file__).parent / "ornekler"
VAKALAR = {
    "plan": [[260,40],[805,114],[878,987],[175,913]],
    "golge": [[106,127],[806,32],[876,906],[274,996]],
    "soluk": [[260,40],[805,114],[878,987],[175,913]]
}


def sayfa():
    im = Image.new("RGB", (800,1000), "#faf9f5")
    d = ImageDraw.Draw(im)
    def yaz(x,y,s,b=28,renk="#142f48",kalin=False):
        font = ImageFont.truetype("arialbd.ttf" if kalin else "arial.ttf",b)
        d.text((x,y),s,fill=renk,font=font)

    yaz(60,55,"CJAKWO     /     STÜDYO",26,"#00685f",True)
    yaz(616,55,"NO.  014",24)
    d.line((60,108,740,108),"#142f48",5)
    yaz(60,146,"Kayıt planı",65,kalin=True)
    yaz(60,246,"Perşembe    /    17 Aralık    /    Ankara",29)
    d.rectangle((60,335,740,411),"#143a4d")
    for x,s in [(80,"Saat"),(243,"İşlem"),(590,"Süre")]:
        yaz(x,355,s,28,"white",True)
    for i,(saat,islem,sure) in enumerate([("10.00","Melodi kaydı","45 dk"),("10.45","Davul ve bas","30 dk"),
            ("11.15","Vokal denemesi","60 dk"),("12.15","Miks kontrolü","30 dk"),("12.45","WAV çıktısı","15 dk")]):
        y = 434+i*80
        for x,s in [(80,saat),(243,islem),(590,sure)]:
            yaz(x,y,s)
        d.line((60,y+56,740,y+56),"#789398",2)
    yaz(60,887,"Oturum süresi",28,kalin=True)
    yaz(590,887,"3 saat",28,"#00685f",True)
    return cv.cvtColor(np.asarray(im),cv.COLOR_RGB2BGR)


if __name__ == "__main__":
    rng = np.random.default_rng(17)
    for ad, koseler in VAKALAR.items():
        matris = cv.getPerspectiveTransform(np.float32([[0,0],[799,0],[799,999],[0,999]]),np.float32(koseler))
        zemin = (231,232,234) if ad=="soluk" else (86,64,45)
        kare = cv.warpPerspective(sayfa(),matris,(1024,1024),borderValue=zemin)
        if ad=="golge":
            kare = kare*np.linspace(0.53,1,1024)[None,:,None]
        kare = np.clip(kare+rng.normal(0,2,(1024,1024,1)),0,255).astype("uint8")
        (KLASOR/(ad+".jpg")).write_bytes(cv.imencode(".jpg",kare)[1].tobytes())


