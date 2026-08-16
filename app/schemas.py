#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pydantic şemaları — istek/yanıt doğrulama."""
from __future__ import annotations
from typing import Optional
from pydantic import BaseModel, Field


class BirthInput(BaseModel):
    name: str = Field("Danışan", description="Etiket / danışan adı")
    year: int = Field(..., ge=1800, le=2200)
    month: int = Field(..., ge=1, le=12)
    day: int = Field(..., ge=1, le=31)
    hour: int = Field(..., ge=0, le=23)
    minute: int = Field(..., ge=0, le=59)
    lat: float = Field(..., ge=-90, le=90)
    lng: float = Field(..., ge=-180, le=180)
    tz_name: Optional[str] = Field(None, description="IANA saat dilimi, ör. Europe/Istanbul")
    tz_offset: Optional[float] = Field(None, description="UTC ofseti saat; verilirse tz_name'i ezer")
    house_system: str = Field("P", description="P=Placidus K=Koch W=WholeSign R=Regiomontanus")
    sr_year: Optional[int] = Field(None, description="Solar Return yılı (kabz/bast köprü testi)")
    months: int = Field(18, ge=6, le=48, description="Takvim modülleri ufku (ay)")
    days: int = Field(365, ge=90, le=730, description="Sıçrama takvimi ufku (gün)")
    isim: Optional[str] = Field(None, description="İsim Tecellîsi için nüfus imlâsıyla tam ad")
    anne: Optional[str] = Field(None, description="Anne adı (ebced'e eklenir)")
