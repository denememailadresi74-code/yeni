#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BERZAH SERVİSİ — FastAPI uygulaması.
Render.com Web Service olarak dağıtım için tasarlandı (bkz. render.yaml).

Uçlar:
  GET  /                        WEB ARAYÜZÜ (tek dosya, derleme gerektirmez)
  GET  /healthz                 sağlık kontrolü
  GET  /api                     servis kartviziti (JSON)
  POST /api/v1/full             HER ŞEY (v2 + 66-74 + 16 deneme + kadim + HD)
  POST /api/v1/berzah2          yalnız v2 kütle motoru (KD/AD/B)
  POST /api/v1/kabzbast         yalnız 66-74 (Kabz/Bast v1)
  POST /api/v1/deneme           yalnız 16 deneme modülü
  POST /api/v1/kadim            İsim Tecellîsi + Kadim Lab + Hüviyet Mührü
  POST /api/v1/hd               Human Design
  POST /api/v1/ai-context       mevcut Astro Pro AI sohbetine kanıt kartları
"""
from __future__ import annotations
import os
import time

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse

from .schemas import BirthInput
from .astro import build_chart, jd_to_iso
from .engine_mass import full_v2
from .engine_kabzbast import run_kabzbast
from .modules_deneme import run_all_deneme
from .modules_kadim import isim_tecellisi, kadim_lab, huviyet_muhru
from .module_hd import human_design

VERSION = "BERZAH Servisi v2.4 · Mercü'l-Bahreyn"

app = FastAPI(
    title="BERZAH Servisi",
    version="2.0.0",
    description=("Kütle motoru (KD/AD/Berzah) + Kabz/Bast v1 (modül 66-74) + "
                 "16 deneme modülü + Kadim Arap–Osmanlı katmanı + Human Design. "
                 "Astro Pro v9.2.4'ten ayrıştırılmış, bağımsız hesap mikroservisi."))

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"],
                   allow_headers=["*"])


def _chart(inp: BirthInput):
    try:
        return build_chart(inp.year, inp.month, inp.day, inp.hour, inp.minute,
                           inp.lat, inp.lng, inp.tz_name, inp.tz_offset,
                           label=inp.name, house_system=inp.house_system)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Harita kurulamadı: {e}")


@app.get("/healthz")
def healthz():
    return {"ok": True, "service": VERSION, "ts": time.time()}


_STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")


@app.get("/", response_class=HTMLResponse)
def arayuz():
    """Web arayüzü. Dosya yoksa servis kartvizitine düşer."""
    index = os.path.join(_STATIC, "index.html")
    if os.path.isfile(index):
        return FileResponse(index, media_type="text/html; charset=utf-8")
    return HTMLResponse("<h1>BERZAH Servisi</h1><p>Arayüz dosyası bulunamadı. "
                        "API için <a href='/docs'>/docs</a>.</p>")


@app.get("/api")
def root():
    return {"service": VERSION,
            "arayuz": "/",
            "endpoints": ["/api/v1/full", "/api/v1/berzah2", "/api/v1/kabzbast",
                          "/api/v1/deneme", "/api/v1/kadim", "/api/v1/hd",
                          "/api/v1/ai-context", "/docs"],
            "not": "POST gövdesi için /docs içindeki BirthInput şemasına bakın."}


@app.post("/api/v1/tz-check")
def api_tz_check(inp: BirthInput):
    """
    Hesaplamadan ÖNCE saat dilimini ve koordinatı doğrula.
    Arayüz bunu canlı çağırır; kullanıcı UTC ofsetini ve yaz saati durumunu
    haritayı kurmadan görür. Sessiz saat dilimi hatasının panzehri budur.
    """
    import datetime as dt
    from .astro import resolve_tz
    try:
        when = dt.datetime(inp.year, inp.month, inp.day, inp.hour, inp.minute)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=f"Geçersiz tarih/saat: {e}")
    try:
        off, kaynak = resolve_tz(inp.lat, inp.lng, when, inp.tz_name, inp.tz_offset)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    utc = when - dt.timedelta(hours=off)
    uyarilar = []
    if kaynak.startswith("⚠"):
        uyarilar.append(kaynak)
    if abs(inp.lat) > 66.5:
        uyarilar.append("Kutup dairesi ötesi — Placidus tanımsız, Whole Sign kullanılacak.")
    # Boylam ile saat dilimi tutarlılığı: 1 saat = 15° boylam
    beklenen = inp.lng / 15.0
    if abs(beklenen - off) > 3.0:
        uyarilar.append(
            f"Boylam {inp.lng:.2f}° güneş saati olarak UTC{beklenen:+.1f} demek, "
            f"ama seçilen dilim UTC{off:+.1f}. Koordinat ile saat dilimi uyuşmuyor "
            "olabilir — doğu/batı işaretini kontrol edin.")
    return {"yerel_saat": when.strftime("%d.%m.%Y %H:%M"),
            "utc_ofseti": off,
            "utc_karsiligi": utc.strftime("%d.%m.%Y %H:%M") + " UTC",
            "kaynak": kaynak,
            "enlem": inp.lat, "boylam": inp.lng,
            "uyarilar": uyarilar}


@app.post("/api/v1/berzah2")
def api_berzah2(inp: BirthInput):
    ch = _chart(inp)
    return {"girdi": {"an": jd_to_iso(ch.jd_ut), "tz": ch.tz_offset, "tz_kaynak": ch.tz_source},
            "berzah_v2": full_v2(ch)}


@app.post("/api/v1/kabzbast")
def api_kabzbast(inp: BirthInput):
    ch = _chart(inp)
    return {"girdi": {"an": jd_to_iso(ch.jd_ut), "tz": ch.tz_offset, "tz_kaynak": ch.tz_source},
            "kabzbast_v1": run_kabzbast(ch, days=inp.days, sr_year=inp.sr_year)}


@app.post("/api/v1/deneme")
def api_deneme(inp: BirthInput):
    ch = _chart(inp)
    return {"girdi": {"an": jd_to_iso(ch.jd_ut), "tz": ch.tz_offset, "tz_kaynak": ch.tz_source},
            "deneme": run_all_deneme(ch, months=inp.months)}


@app.post("/api/v1/kadim")
def api_kadim(inp: BirthInput):
    ch = _chart(inp)
    den = run_all_deneme(ch, months=inp.months)
    v2 = full_v2(ch)
    out = {"kadim_lab": kadim_lab(ch),
           "huviyet_muhru": huviyet_muhru(ch, den, v2)}
    if inp.isim:
        out["isim_tecellisi"] = isim_tecellisi(ch, inp.isim, inp.anne)
    return {"girdi": {"an": jd_to_iso(ch.jd_ut)}, "kadim": out}


@app.post("/api/v1/hd")
def api_hd(inp: BirthInput):
    ch = _chart(inp)
    return {"girdi": {"an": jd_to_iso(ch.jd_ut)}, "human_design": human_design(ch)}


@app.post("/api/v1/full")
def api_full(inp: BirthInput):
    ch = _chart(inp)
    v2 = full_v2(ch)
    kb = run_kabzbast(ch, days=inp.days, sr_year=inp.sr_year)
    den = run_all_deneme(ch, months=inp.months)
    kad = {"kadim_lab": kadim_lab(ch),
           "huviyet_muhru": huviyet_muhru(ch, den, v2)}
    if inp.isim:
        kad["isim_tecellisi"] = isim_tecellisi(ch, inp.isim, inp.anne)
    return {"servis": VERSION,
            "girdi": {"ad": inp.name, "an": jd_to_iso(ch.jd_ut),
                      "tz": ch.tz_offset, "tz_kaynak": ch.tz_source,
                      "ev_sistemi": ch.house_system},
            "berzah_v2": v2,
            "kabzbast_v1_m66_74": kb,
            "deneme_modulleri": den,
            "kadim_katman": kad,
            "human_design": human_design(ch)}


@app.post("/api/v1/ai-context")
def api_ai_context(inp: BirthInput):
    """Mevcut Astro Pro AI sohbet katmanına verilecek kompakt kanıt kartları."""
    ch = _chart(inp)
    v2 = full_v2(ch)
    kb = run_kabzbast(ch, days=inp.days, sr_year=inp.sr_year)
    cards = []

    def add(cid, baslik, satirlar):
        cards.append({"id": f"BERZAH-{cid}", "family": "İcat · BERZAH Modeli",
                      "baslik": baslik, "kanit": satirlar})

    b = v2.get("berzah")
    if b:
        add("V2-CEKIRDEK", "Kütle Motoru — KD/AD/Berzah",
            [f"KD {v2['KD']['konum']} (ev {v2['KD']['ev']}) · AD {v2['AD']['konum']}",
             f"Berzah {b['konum']} ev {b['ev']} · {b['tur']} · asimetri {b['asimetri']}",
             f"İki deniz: {b['iki_deniz']['a']} ↔ {b['iki_deniz']['b']}",
             f"Çatalın cümlesi: {b['catalin_cumlesi']}",
             f"Berzah hamlesi: {b['berzah_hamlesi']}"])
    if v2.get("kurtarici"):
        k = v2["kurtarici"][0]
        add("KURTARICI", "Altın Açı Kapısı (137.508°)",
            [f"{k['gezegen']} KD'ye {k['aci']}° — talimat bu gezegenden yazılır"])
    add("KABZBAST", "Kabz/Bast Ekseni (m66-67)",
        [kb["m66_67_kabz_bast"]["eksen"]["kutup"],
         f"Σκ·m = {kb['m66_67_kabz_bast']['eksen']['net_egrilik']}"])
    if kb["m68_einstein_rosen"]:
        br = kb["m68_einstein_rosen"][0]
        add("KOPRU", "Birincil Einstein–Rosen Köprüsü (m68)", [br["cumle"]])
    add("GECIT", "Tayy-i Mekân Pencereleri (m74)",
        [f"{w['tarih']} S={w['gecit_skoru']} C={w['C']} ρ/ρc={w['rho_orani']}"
         for w in kb["m74_gecit"]["pencereler"][:5]] or ["pencere yok"])
    add("528HZ", "528 Hz Harmonik İmza (m71)",
        [f"Kök ton {kb['m71_528hz']['kok_ton']} = {kb['m71_528hz']['kok_hz']} Hz"])
    return {"kartlar": cards,
            "sistem_notu": ("Model dili semboliktir; 'kara delik/LQC/528Hz' "
                            "fiziksel nedensellik iddiası değildir. Kartları "
                            "danışan diline çevirirken ölçülü konuş.")}
