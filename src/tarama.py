"""Tek sayfa üzerinde çalışan klasik OpenCV işlemleri."""
import cv2 as cv
import numpy as np


def sirala(noktalar):
    """Köşeleri merkez etrafında sırala. İlk köşe sol üste en yakın olandır."""
    p = np.float32(noktalar).reshape(4, 2)
    fark = p - p.mean(axis=0)
    p = p[np.argsort(np.arctan2(fark[:, 1], fark[:, 0]))]
    p = np.roll(p, -int(p.sum(axis=1).argmin()), axis=0)
    if not cv.isContourConvex(p) or cv.contourArea(p) < 400:
        raise ValueError("Dört farklı köşeyi belgenin dış sınırına yerleştir.")
    return p


def ara_adimlar(resim):
    h, w = resim.shape[:2]
    oran = min(1, 1200 / max(h, w))
    kucuk = cv.resize(resim, (round(w*oran), round(h*oran)), interpolation=cv.INTER_AREA)
    gri = cv.cvtColor(kucuk, cv.COLOR_BGR2GRAY)
    yumusak = cv.GaussianBlur(gri, (5, 5), 0)
    kenar = cv.Canny(yumusak, 75, 200)
    kapali = cv.morphologyEx(kenar, cv.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    return gri, yumusak, kenar, kapali


def belge_bul(resim):
    maske = ara_adimlar(resim)[-1]
    h, w = maske.shape
    konturlar, _ = cv.findContours(maske, cv.RETR_LIST, cv.CHAIN_APPROX_SIMPLE)
    for c in sorted(konturlar, key=cv.contourArea, reverse=True):
        alan = cv.contourArea(c) / (h*w)
        if alan < 0.12:
            break
        if alan > 0.98:
            continue
        cevre = cv.arcLength(c, True)
        for oran in (0.015, 0.025, 0.04):
            p = cv.approxPolyDP(c, oran*cevre, True)
            if len(p) == 4 and cv.isContourConvex(p) and cv.contourArea(p) >= 0.12*h*w:
                boyut = np.array([resim.shape[1]/w, resim.shape[0]/h])
                return sirala(p.reshape(4, 2) * boyut)
    return None


def duzelt(resim, noktalar):
    p = sirala(noktalar)
    a, b, c, d = p
    en = round(max(np.linalg.norm(a-b), np.linalg.norm(d-c)))
    boy = round(max(np.linalg.norm(a-d), np.linalg.norm(b-c)))
    if min(en, boy) < 20:
        raise ValueError("Seçilen alan çok dar.")
    hedef = np.float32([[0, 0], [en-1, 0], [en-1, boy-1], [0, boy-1]])
    matris = cv.getPerspectiveTransform(p, hedef)
    return cv.warpPerspective(resim, matris, (en, boy))


def filtre(resim, mod, sabit=11):
    if mod == "Renkli":
        return resim
    gri = cv.cvtColor(resim, cv.COLOR_BGR2GRAY)
    if mod == "Gri":
        return gri
    if mod == "Kontrast":
        return cv.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(gri)
    return cv.adaptiveThreshold(gri, 255, cv.ADAPTIVE_THRESH_GAUSSIAN_C,
                                cv.THRESH_BINARY, 31, int(sabit))
