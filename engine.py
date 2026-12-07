import math
from datetime import datetime, timedelta, timezone
import numpy as np
import streamlit as st
from skyfield.api import load, wgs84
from skyfield import almanac

# Muat timescale dan epemeris dasar JPL DE421
ts = load.timescale()
eph_de421 = load('de421.bsp')


@st.cache_resource
def get_ephemeris(kode: str):
    """Memuat epemeris Skyfield secara efisien dan ter-cache."""
    if kode == "de430":
        return load('de430.bsp')
    if kode == "de440s":
        return load('de440s.bsp')
    return eph_de421


DAFTAR_ALGORITMA = [
    "MoonCalc 6.0 Classic (Meeus + ΔT 2001)",
    "JPL DE430 (Standar IAU / No. 24)",
    "JPL DE421 (Modern IERS ΔT)",
    "JPL DE440s (Ephemeris Terkini NASA)",
    "Ephemeris / Meeus Modern (Irsyadul Murid / WinHisab)",
    "Klasik Newcomb (1895) + E.W. Brown (1919)",
]

NAMA_HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Ahad"]
NAMA_BULAN_MASEHI = [
    "", "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember"
]


def format_tanggal_id(dt_obj: datetime) -> str:
    return f"{dt_obj.day} {NAMA_BULAN_MASEHI[dt_obj.month]} {dt_obj.year}"


def format_hari_id(dt_obj: datetime) -> str:
    return NAMA_HARI[dt_obj.weekday()]


def split_dms(deg: float) -> tuple:
    """Memecah derajat desimal menjadi 3 kolom terpisah (derajat, menit, detik) ala Kemenag."""
    val = float(deg)
    neg = val < 0
    val = abs(val)
    d = int(val)
    m_full = (val - d) * 60.0
    m = int(m_full)
    s = round((m_full - m) * 60.0, 1)
    if s >= 60.0:
        s = 0.0
        m += 1
    if m >= 60:
        m = 0
        d += 1
    d_str = f"-{d}" if neg else f"{d}"
    return d_str, m, s


def deg_to_dms(deg: float, is_azimuth: bool = False) -> str:
    """Konversi derajat desimal ke teks (±DD° MM′ SS.S″)."""
    val = float(deg)
    if is_azimuth:
        val = val % 360.0
        sign = ""
    else:
        sign = "-" if val < 0 else "+"
        val = abs(val)
    d = int(val)
    m_full = (val - d) * 60.0
    m = int(m_full)
    s = (m_full - m) * 60.0
    return f"{sign}{d:02d}° {m:02d}′ {s:04.1f}″"


def ra_to_hms(ra_hours: float) -> str:
    """Konversi Asensio Rekta (jam) ke format HHj MMm SS.Sd."""
    val = float(ra_hours) % 24.0
    h = int(val)
    m_full = (val - h) * 60.0
    m = int(m_full)
    s = (m_full - m) * 60.0
    return f"{h:02d}j {m:02d}m {s:04.1f}d"


def ekstrak_waktu(t_arr, ev_arr, target_ev: int) -> list:
    """Mengambil daftar objek Time secara aman baik berbentuk skalar maupun array."""
    if getattr(t_arr, 'shape', ()) == ():
        return [t_arr] if int(ev_arr) == target_ev else []
    return [t_arr[i] for i in range(len(t_arr)) if int(ev_arr[i]) == target_ev]


def hitung_dip_derajat(elevasi_m: float) -> float:
    """Kerendahan ufuk (dip) dalam derajat berdasarkan elevasi pengamat (meter)."""
    if elevasi_m <= 0:
        return 0.0
    return 1.76 * math.sqrt(elevasi_m) / 60.0


def evaluasi_kriteria(alt_topo: float, arcv_geo: float, elong_geo: float,
                      lebar_sabit_arcmin: float, lag_menit: float, umur_jam: float) -> dict:
    """Evaluasi visibilitas hilal: Neo-MABIMS, Wujudul Hilal, Yallop, Odeh, dan Babylonian."""
    qablal_ghurub = umur_jam > 0.0
    imkan_mabims = qablal_ghurub and (alt_topo >= 3.0) and (elong_geo >= 6.4)
    wujud = (alt_topo > 0.0) and qablal_ghurub

    w = lebar_sabit_arcmin
    arcv_yallop = 11.8371 - 6.3226 * w + 0.7319 * (w ** 2) - 0.1018 * (w ** 3)
    q = (arcv_geo - arcv_yallop) / 10.0

    if q > 0.216:
        kat_yallop = "A (Mudah terlihat mata telanjang)"
    elif q > -0.014:
        kat_yallop = "B (Terlihat kondisi atmosfer cerah)"
    elif q > -0.160:
        kat_yallop = "C (Perlu alat bantu optik dahulu)"
    elif q > -0.232:
        kat_yallop = "D (Hanya terlihat dengan teleskop)"
    elif q > -0.293:
        kat_yallop = "E (Tidak terlihat teleskop konvensional)"
    else:
        kat_yallop = "F (Di bawah limit Danjon / Mustahil)"

    arcv_odeh = -0.1018 * (w ** 3) + 0.7319 * (w ** 2) - 6.3226 * w + 7.1651
    v_odeh = arcv_geo - arcv_odeh
    if v_odeh >= 5.65:
        kat_odeh = "A (Mata telanjang)"
    elif v_odeh >= 2.00:
        kat_odeh = "B (Optik / Mata telanjang kondisi ideal)"
    elif v_odeh >= -0.96:
        kat_odeh = "C (Hanya dengan alat bantu optik)"
    else:
        kat_odeh = "D (Tidak terlihat)"

    babylonian = (umur_jam > 24.0) and (lag_menit > 48.0)

    return {
        "Neo_MABIMS": "IMKAN RUKYAT" if imkan_mabims else "BELUM IMKAN",
        "Wujudul_Hilal": "WUJUD" if wujud else "BELUM WUJUD",
        "Yallop_q": round(float(q), 3),
        "Yallop_Status": kat_yallop,
        "Odeh_V": round(float(v_odeh), 3),
        "Odeh_Status": kat_odeh,
        "Babylonian": "Terlihat" if babylonian else "Tidak Terlihat",
    }


# ==============================================================================
# MESIN JPL SKYFIELD (DE421, DE430 & DE440s)
# ==============================================================================
def _cari_fase_apsis_skyfield(eph, t_ref):
    earth, moon = eph['earth'], eph['moon']
    t0 = ts.tt_jd(t_ref.tt - 16)
    t1 = ts.tt_jd(t_ref.tt + 16)

    f_conj = almanac.oppositions_conjunctions(eph, moon)
    times, events = almanac.find_discrete(t0, t1, f_conj)
    ijtimak_list = ekstrak_waktu(times, events, 1)
    purnama_list = ekstrak_waktu(times, events, 0)

    t_ijtimak = min(ijtimak_list, key=lambda ti: abs(ti.tt - t_ref.tt)) if ijtimak_list else None
    t_purnama = min(purnama_list, key=lambda ti: abs(ti.tt - t_ref.tt)) if purnama_list else None

    jd_grid = np.linspace(t_ref.tt - 15.0, t_ref.tt + 15.0, 2881)
    t_grid = ts.tt_jd(jd_grid)
    dists = earth.at(t_grid).observe(moon).distance().km
    idx_min = int(np.argmin(dists))
    idx_max = int(np.argmax(dists))

    return {
        "ijtimak": t_ijtimak,
        "purnama": t_purnama,
        "perigee": t_grid[idx_min],
        "perigee_km": float(dists[idx_min]),
        "apogee": t_grid[idx_max],
        "apogee_km": float(dists[idx_max]),
    }


def _ukur_skyfield_seketika(eph, observer, t_obj, tekan_mbar: float, dip_deg: float = 0.0):
    earth, sun, moon = eph['earth'], eph['sun'], eph['moon']
    astro_sun = observer.at(t_obj).observe(sun).apparent()
    astro_moon = observer.at(t_obj).observe(moon).apparent()

    alt_s, az_s, dist_s = astro_sun.altaz(temperature_C=10.0, pressure_mbar=tekan_mbar)
    alt_m, az_m, dist_m = astro_moon.altaz(temperature_C=10.0, pressure_mbar=tekan_mbar)
    ra_s, dec_s, _ = astro_sun.radec()
    ra_m, dec_m, _ = astro_moon.radec()

    alt_s_app = float(alt_s.degrees) + dip_deg
    alt_m_app = float(alt_m.degrees) + dip_deg

    alt_s_noref, _, _ = astro_sun.altaz(pressure_mbar=0.0)
    alt_m_noref, _, _ = astro_moon.altaz(pressure_mbar=0.0)
    hp_moon = math.degrees(math.asin(6378.14 / float(dist_m.km)))
    hp_sun = math.degrees(math.asin(6378.14 / float(dist_s.km)))
    alt_m_geo = float(alt_m_noref.degrees) + hp_moon * math.cos(math.radians(float(alt_m_noref.degrees)))
    alt_s_geo = float(alt_s_noref.degrees) + hp_sun * math.cos(math.radians(float(alt_s_noref.degrees)))
    arcv_geo = alt_m_geo - alt_s_geo

    geo_sun = earth.at(t_obj).observe(sun).apparent()
    geo_moon = earth.at(t_obj).observe(moon).apparent()
    elong_geo = float(geo_sun.separation_from(geo_moon).degrees)
    elong_topo = float(astro_sun.separation_from(astro_moon).degrees)

    sd_moon_arcmin = math.degrees(math.asin(1737.4 / float(dist_m.km))) * 60.0
    iluminasi_persen = 50.0 * (1.0 - math.cos(math.radians(elong_topo)))
    lebar_sabit_arcmin = sd_moon_arcmin * (1.0 - math.cos(math.radians(elong_topo)))

    return {
        "alt_s": alt_s_app,
        "az_s": float(az_s.degrees),
        "ra_s": float(ra_s.hours),
        "dec_s": float(dec_s.degrees),
        "alt_m": alt_m_app,
        "az_m": float(az_m.degrees),
        "ra_m": float(ra_m.hours),
        "dec_m": float(dec_m.degrees),
        "rel_alt": alt_m_app - alt_s_app,
        "rel_az": float((az_m.degrees - az_s.degrees + 180.0) % 360.0 - 180.0),
        "arcv_geo": arcv_geo,
        "elong_geo": elong_geo,
        "elong_topo": elong_topo,
        "sd_moon_arcmin": sd_moon_arcmin,
        "iluminasi_persen": iluminasi_persen,
        "lebar_sabit_arcmin": lebar_sabit_arcmin,
        "dist_moon_km": float(dist_m.km),
    }


def _hisab_lengkap_skyfield(kode_eph: str, label_algo: str, nama: str, lat: float, lon: float,
                            elev_m: float, tz_jam: float, dt_pilihan: datetime, refraksi: bool) -> dict:
    eph = get_ephemeris(kode_eph)
    earth, sun, moon = eph['earth'], eph['sun'], eph['moon']
    topos = wgs84.latlon(lat, lon, elevation_m=elev_m)
    observer = earth + topos
    tz = timezone(timedelta(hours=tz_jam))
    tekanan = 1010.0 if refraksi else 0.0
    dip = hitung_dip_derajat(elev_m)

    dt_lokal_user = dt_pilihan.replace(tzinfo=tz)
    t_user = ts.from_datetime(dt_lokal_user)
    pos_user = _ukur_skyfield_seketika(eph, observer, t_user, tekanan, dip)
    fase_apsis = _cari_fase_apsis_skyfield(eph, t_user)
    t_ijtimak = fase_apsis["ijtimak"]
    umur_user = float((t_user.tt - t_ijtimak.tt) * 24.0) if t_ijtimak is not None else 0.0

    dt_awal = datetime(dt_pilihan.year, dt_pilihan.month, dt_pilihan.day, 0, 0, 0, tzinfo=tz)
    dt_akhir = dt_awal + timedelta(days=1)
    t0, t1 = ts.from_datetime(dt_awal), ts.from_datetime(dt_akhir)

    alt_horizon_deg = -(0.2667 + (0.5667 if refraksi else 0.0) + dip)

    f_sun = almanac.risings_and_settings(eph, sun, topos, horizon_degrees=alt_horizon_deg)
    ts_ev, s_ev = almanac.find_discrete(t0, t1, f_sun)
    sunrises = ekstrak_waktu(ts_ev, s_ev, 1)
    sunsets = ekstrak_waktu(ts_ev, s_ev, 0)
    t_sunrise = sunrises[0] if sunrises else None
    t_ghurub = sunsets[0] if sunsets else None

    f_moon = almanac.risings_and_settings(eph, moon, topos, horizon_degrees=alt_horizon_deg)
    tm_ev, m_ev = almanac.find_discrete(t0, ts.tt_jd(t1.tt + 0.5), f_moon)
    moonrises = [tm for tm in ekstrak_waktu(tm_ev, m_ev, 1) if tm.tt <= t1.tt]
    moonsets = ekstrak_waktu(tm_ev, m_ev, 0)
    t_moonrise = moonrises[0] if moonrises else None

    if t_ghurub is not None:
        ms_after = [tm for tm in moonsets if tm.tt >= t_ghurub.tt]
        t_moonset = ms_after[0] if ms_after else (moonsets[0] if moonsets else None)
    else:
        t_moonset = moonsets[0] if moonsets else None

    lag_menit = float((t_moonset.tt - t_ghurub.tt) * 1440.0) if (t_ghurub is not None and t_moonset is not None) else 0.0

    if t_ghurub is not None:
        pos_ghurub = _ukur_skyfield_seketika(eph, observer, t_ghurub, tekanan, dip)
        umur_ghurub = float((t_ghurub.tt - t_ijtimak.tt) * 24.0) if t_ijtimak is not None else 0.0
        kriteria_ghurub = evaluasi_kriteria(
            alt_topo=pos_ghurub["alt_m"],
            arcv_geo=pos_ghurub["arcv_geo"],
            elong_geo=pos_ghurub["elong_geo"],
            lebar_sabit_arcmin=pos_ghurub["lebar_sabit_arcmin"],
            lag_menit=lag_menit,
            umur_jam=umur_ghurub,
        )

        jd_scan = np.linspace(t_ghurub.tt, t_ghurub.tt + (90.0 / 1440.0), 181)
        t_scan = ts.tt_jd(jd_scan)
        alt_sun_scan, _, _ = observer.at(t_scan).observe(sun).apparent().altaz(pressure_mbar=0.0)
        idx_min5 = int(np.argmin(np.abs(alt_sun_scan.degrees - (-5.0))))
        t_sun_min5 = t_scan[idx_min5]
        pos_min5 = _ukur_skyfield_seketika(eph, observer, t_sun_min5, tekanan, dip)

        offset_best_min = (4.0 / 9.0) * lag_menit if lag_menit > 0 else 20.0
        t_best = ts.tt_jd(t_ghurub.tt + (offset_best_min / 1440.0))
        pos_best = _ukur_skyfield_seketika(eph, observer, t_best, tekanan, dip)
    else:
        pos_ghurub, umur_ghurub = pos_user, umur_user
        kriteria_ghurub = evaluasi_kriteria(0, 0, 0, 0, 0, 0)
        t_sun_min5, pos_min5 = t_user, pos_user
        t_best, pos_best = t_user, pos_user

    fmt_tgl = lambda t_obj: t_obj.astimezone(tz).strftime("%Y-%m-%d %H:%M:%S") if t_obj is not None else "-"
    fmt_jam = lambda t_obj: t_obj.astimezone(tz).strftime("%H:%M:%S") if t_obj is not None else "-"

    return {
        "meta": {
            "Algoritma": label_algo,
            "Kota": nama,
            "Lintang": lat,
            "Bujur": lon,
            "Elevasi_m": elev_m,
            "Zona_Waktu": f"UTC+{int(tz_jam)}",
            "Refraksi": "ON" if refraksi else "OFF",
            "JD_User": round(float(t_user.ut1), 5),
            "Delta_T_Detik": round(float(t_user.delta_t), 2),
            "Waktu_Pilihan": fmt_tgl(t_user),
            "Sunrise": fmt_jam(t_sunrise),
            "Ghurub": fmt_jam(t_ghurub),
            "Moonrise": fmt_jam(t_moonrise),
            "Moonset": fmt_jam(t_moonset),
            "Lag_Menit": round(lag_menit, 2),
            "Ijtimak": fmt_tgl(t_ijtimak),
            "Purnama": fmt_tgl(fase_apsis["purnama"]),
            "Perigee": f"{fmt_tgl(fase_apsis['perigee'])} ({fase_apsis['perigee_km']:,.0f} km)",
            "Apogee": f"{fmt_tgl(fase_apsis['apogee'])} ({fase_apsis['apogee_km']:,.0f} km)",
        },
        "layar1_user": {**pos_user, "umur_jam": round(umur_user, 2)},
        "layar2_ghurub": {**pos_ghurub, "umur_jam": round(umur_ghurub, 2), **kriteria_ghurub},
        "layar3_min5": {
            "waktu_min5": fmt_jam(t_sun_min5),
            "pos_min5": pos_min5,
            "waktu_best": fmt_jam(t_best),
            "pos_best": pos_best,
        },
    }


# ==============================================================================
# MESIN ANALITIK: JEAN MEEUS (MOONCALC 6.0 / EPHEMERIS) & NEWCOMB-BROWN (1895/1919)
# ==============================================================================
# 60 suku periodik lengkap Chapront ELP-2000/82 (Jean Meeus Ch. 47, Tabel 47.A)
_ELP_LR = [
    (0, 0, 1, 0, 6288774, -20905355), (2, 0, -1, 0, 1274027, -3699111),
    (2, 0, 0, 0, 658314, -2955968), (0, 0, 2, 0, 213618, -569925),
    (0, 1, 0, 0, -185116, 48888), (0, 0, 0, 2, -114332, -3149),
    (2, 0, -2, 0, 58793, 246158), (2, -1, -1, 0, 57066, -152138),
    (2, 0, 1, 0, 53322, -170733), (2, -1, 0, 0, 45758, -204586),
    (0, 1, -1, 0, -40923, -129620), (1, 0, 0, 0, -34720, 108743),
    (0, 1, 1, 0, -30383, 104755), (2, 0, 0, -2, 15327, 10321),
    (0, 0, 1, 2, -12528, 0), (0, 0, 1, -2, 10980, 79661),
    (4, 0, -1, 0, 10675, -34782), (0, 0, 3, 0, 10034, -23210),
    (4, 0, -2, 0, 8548, -21636), (2, 1, -1, 0, -7888, 24208),
    (2, 1, 0, 0, -6766, 30824), (1, 0, -1, 0, -5163, -8379),
    (1, 1, 0, 0, 4987, -16675), (2, -1, 1, 0, 4036, -12831),
    (2, 0, 2, 0, 3994, -10445), (4, 0, 0, 0, 3861, -11650),
    (2, 0, -3, 0, 3665, 14403), (0, 1, -2, 0, -2689, -7003),
    (2, 0, -1, 2, -2602, 0), (2, -1, -2, 0, 2390, 10056),
    (1, 0, 1, 0, -2348, -6322), (2, -2, 0, 0, 2236, -9884),
    (0, 1, 2, 0, -2120, 5751), (0, 2, 0, 0, -2069, 0),
    (2, -2, -1, 0, 2048, -4950), (2, 0, 1, -2, -1773, 4130),
    (2, 0, 0, 2, -1595, 0), (4, -1, -1, 0, 1215, -3958),
    (0, 0, 2, 2, -1110, 0), (3, 0, -1, 0, -892, 3258),
    (2, 1, 1, 0, -810, 2616), (4, -1, -2, 0, 759, -1897),
    (0, 2, -1, 0, -713, -2117), (2, 2, -1, 0, -700, 2354),
    (2, 1, -2, 0, 691, 0), (2, -1, 0, -2, 596, 0),
    (4, 0, 1, 0, 549, -1423), (0, 0, 4, 0, 537, -1117),
    (4, -1, 0, 0, 520, -1571), (1, 0, -2, 0, -487, -1739),
    (2, 1, 0, -2, -399, 0), (0, 0, 2, -2, -381, -4421),
    (1, 1, 1, 0, 351, 0), (3, 0, -2, 0, -340, 0),
    (4, 0, -3, 0, 330, 0), (2, -1, 2, 0, 327, 0),
    (0, 2, 1, 0, -323, 1165), (1, 1, -1, 0, 299, 0),
    (2, 0, 3, 0, 294, 0), (2, 0, -1, -2, 0, 8752),
]

# 60 suku periodik lengkap lintang bulan (Jean Meeus Ch. 47, Tabel 47.B)
_ELP_B = [
    (0, 0, 0, 1, 5128122), (0, 0, 1, 1, 280602), (0, 0, 1, -1, 277693),
    (2, 0, 0, -1, 173237), (2, 0, -1, 1, 55413), (2, 0, -1, -1, 46271),
    (2, 0, 0, 1, 32573), (0, 0, 2, 1, 17198), (2, 0, 1, -1, 9266),
    (0, 0, 2, -1, 8822), (2, -1, 0, -1, 8216), (2, 0, -2, -1, 4324),
    (2, 0, 1, 1, 4200), (2, 1, 0, -1, -3359), (2, -1, -1, 1, 2463),
    (2, -1, 0, 1, 2211), (2, -1, -1, -1, 2065), (0, 1, -1, -1, -1870),
    (4, 0, -1, -1, 1828), (0, 1, 0, 1, -1794), (0, 0, 0, 3, -1749),
    (0, 1, -1, 1, -1565), (1, 0, 0, 1, -1491), (0, 1, 1, 1, -1475),
    (0, 1, 1, -1, -1410), (0, 1, 0, -1, -1344), (1, 0, 0, -1, -1335),
    (0, 0, 3, 1, 1107), (4, 0, 0, -1, 1021), (4, 0, -1, 1, 833),
    (0, 0, 1, -3, 777), (4, 0, -2, 1, 671), (2, 0, 0, -3, 607),
    (2, 0, 2, -1, 596), (2, -1, 1, -1, 491), (2, 0, -2, 1, -451),
    (0, 0, 3, -1, 439), (2, 0, 2, 1, 422), (2, 0, -3, -1, 421),
    (2, 1, -1, 1, -366), (2, 1, 0, 1, -351), (4, 0, 0, 1, 331),
    (2, -1, 1, 1, 315), (2, -2, 0, -1, 302), (0, 0, 1, 3, -283),
    (2, 1, 1, -1, -229), (1, 1, 0, -1, 223), (1, 1, 0, 1, 223),
    (0, 1, -2, -1, -220), (2, 1, -1, -1, -220), (1, 0, 1, 1, -185),
    (2, -1, -2, -1, 181), (0, 1, 2, 1, -177), (4, 0, -2, -1, 176),
    (4, -1, -1, -1, 166), (1, 0, 1, -1, -164), (4, 0, 1, -1, 132),
    (1, 0, -1, -1, -119), (4, -1, 0, -1, 115), (2, -2, 0, 1, 107),
]


def _jd_from_utc(dt_utc: datetime) -> float:
    y, m = dt_utc.year, dt_utc.month
    d = dt_utc.day + (dt_utc.hour + (dt_utc.minute + (dt_utc.second + dt_utc.microsecond / 1e6) / 60.0) / 60.0) / 24.0
    if m <= 2:
        y -= 1
        m += 12
    a = int(y // 100)
    b = 2 - a + int(a // 4)
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d + b - 1524.5


def _utc_from_jd(jd: float) -> datetime:
    jd_plus = jd + 0.5
    z = int(jd_plus)
    f = jd_plus - z
    if z < 2299161:
        a = z
    else:
        alpha = int((z - 1867216.25) / 36524.25)
        a = z + 1 + alpha - int(alpha // 4)
    b = a + 1524
    c = int((b - 122.1) / 365.25)
    d = int(365.25 * c)
    e = int((b - d) / 30.6001)
    day_float = b - d - int(30.6001 * e) + f
    day = int(day_float)
    month = e - 1 if e < 14 else e - 13
    year = c - 4716 if month > 2 else c - 4715
    rem_sec = round((day_float - day) * 86400.0)
    return datetime(year, month, day, tzinfo=timezone.utc) + timedelta(seconds=rem_sec)


def _delta_t_sec(jd_ut: float, mode_analitik: str) -> float:
    if mode_analitik == "mooncalc_2001":
        # Polinomial klasik era 2001 (MoonCalc 6.0 / Stephenson & Morrison / Meeus)
        t = (jd_ut - 2451545.0) / 365.25
        return 63.86 + 0.3345 * t + 0.0221 * (t ** 2)
    if mode_analitik == "newcomb_brown":
        # Rumus klasik Spencer Jones / Clemence era Newcomb-Brown (epoch 1900.0)
        t1900 = (jd_ut - 2415020.0) / 36525.0
        return 24.349 + 72.318 * t1900 + 29.950 * (t1900 ** 2)
    return float(ts.ut1_jd(jd_ut).delta_t)


def _newcomb_brown_ecliptic(jde: float) -> dict:
    """Teori Matahari Simon Newcomb (1895) + Teori Bulan E.W. Brown (1919)."""
    t = (jde - 2415020.0) / 36525.0
    t2 = t * t
    t3 = t2 * t

    l_sun = (279.69668 + 36000.76892 * t + 0.0003025 * t2) % 360.0
    m_sun = (358.47583 + 35999.04975 * t - 0.000150 * t2 - 0.0000033 * t3) % 360.0
    m_sun_rad = math.radians(m_sun)
    ecc = 0.01675104 - 0.0000418 * t - 0.000000126 * t2
    c_sun = (
        (1.919460 - 0.004789 * t - 0.000014 * t2) * math.sin(m_sun_rad)
        + (0.020094 - 0.000100 * t) * math.sin(2.0 * m_sun_rad)
        + 0.000293 * math.sin(3.0 * m_sun_rad)
    )
    sun_true_lon = (l_sun + c_sun) % 360.0
    sun_true_anom = math.radians(m_sun + c_sun)
    r_sun_au = (1.0000002 * (1.0 - ecc * ecc)) / (1.0 + ecc * math.cos(sun_true_anom))
    omega = 259.18 - 1934.142 * t
    omega_rad = math.radians(omega)
    sun_app_lon = (sun_true_lon - 0.00569 - 0.00479 * math.sin(omega_rad)) % 360.0

    l_rad = math.radians(l_sun)
    d_psi = (-17.2327 * math.sin(omega_rad) - 1.2729 * math.sin(2.0 * l_rad)) / 3600.0
    d_eps = (9.2100 * math.cos(omega_rad) + 0.5522 * math.cos(2.0 * l_rad)) / 3600.0
    eps0 = 23.452294 - 0.0130125 * t - 0.00000164 * t2 + 0.000000503 * t3
    eps = eps0 + d_eps

    lp = (270.434164 + 481267.883142 * t - 0.001133 * t2 + 0.0000019 * t3) % 360.0
    mp = (296.104608 + 477198.849108 * t + 0.009192 * t2 + 0.0000144 * t3) % 360.0
    d_arg = (350.737486 + 445267.114217 * t - 0.001436 * t2 + 0.0000019 * t3) % 360.0
    f_arg = (11.250889 + 483202.025150 * t - 0.003211 * t2 - 0.0000003 * t3) % 360.0

    mp_r = math.radians(mp)
    d_r = math.radians(d_arg)
    f_r = math.radians(f_arg)

    dl_sec = (
        22639.55 * math.sin(mp_r)
        + 4586.45 * math.sin(2.0 * d_r - mp_r)
        + 2369.91 * math.sin(2.0 * d_r)
        + 769.02 * math.sin(2.0 * mp_r)
        - 668.14 * math.sin(m_sun_rad)
        - 411.61 * math.sin(2.0 * f_r)
        + 211.66 * math.sin(2.0 * d_r - 2.0 * mp_r)
        + 205.96 * math.sin(2.0 * d_r - m_sun_rad - mp_r)
        + 191.95 * math.sin(2.0 * d_r + mp_r)
        + 165.15 * math.sin(2.0 * d_r - m_sun_rad)
        + 147.69 * math.sin(mp_r - m_sun_rad)
        - 125.15 * math.sin(d_r)
        - 109.67 * math.sin(mp_r + m_sun_rad)
        - 55.17 * math.sin(2.0 * d_r - 2.0 * f_r)
        - 45.10 * math.sin(mp_r + 2.0 * f_r)
        + 39.53 * math.sin(mp_r - 2.0 * f_r)
        + 36.12 * math.sin(3.0 * mp_r)
    )
    moon_lon = (lp + dl_sec / 3600.0 + d_psi) % 360.0

    db_sec = (
        18461.40 * math.sin(f_r)
        + 1010.18 * math.sin(mp_r + f_r)
        + 999.70 * math.sin(f_r - mp_r)
        + 623.66 * math.sin(2.0 * d_r - f_r)
        + 199.49 * math.sin(2.0 * d_r - mp_r + f_r)
        + 166.58 * math.sin(2.0 * d_r - mp_r - f_r)
        + 117.26 * math.sin(2.0 * d_r + f_r)
        + 61.91 * math.sin(2.0 * mp_r + f_r)
        + 33.36 * math.sin(2.0 * d_r - m_sun_rad - f_r)
        + 31.76 * math.sin(2.0 * mp_r - f_r)
    )
    moon_lat = db_sec / 3600.0

    hp_sec = (
        3422.70
        + 186.54 * math.cos(mp_r)
        + 34.31 * math.cos(2.0 * d_r - mp_r)
        + 28.23 * math.cos(2.0 * d_r)
        + 10.17 * math.cos(2.0 * mp_r)
        + 3.09 * math.cos(2.0 * d_r + mp_r)
    )
    moon_dist_km = 6378.14 / math.sin(math.radians(hp_sec / 3600.0))

    return {
        "sun_lon": sun_app_lon,
        "sun_dist_km": r_sun_au * 149597870.7,
        "moon_lon": moon_lon,
        "moon_lat": moon_lat,
        "moon_dist_km": moon_dist_km,
        "eps": eps,
        "d_psi": d_psi,
    }


def _meeus_ecliptic(jde: float) -> dict:
    """Menghitung koordinat ekliptika Matahari & Bulan menggunakan Jean Meeus (1998)."""
    t = (jde - 2451545.0) / 36525.0
    t2 = t * t
    t3 = t2 * t
    t4 = t3 * t

    l0 = (280.46646 + 36000.76983 * t + 0.0003032 * t2) % 360.0
    m_sun = (357.52911 + 35999.05029 * t - 0.0001537 * t2) % 360.0
    m_sun_rad = math.radians(m_sun)
    ecc = 0.016708634 - 0.000042037 * t - 0.0000001267 * t2
    c_sun = (
        (1.914602 - 0.004817 * t - 0.000014 * t2) * math.sin(m_sun_rad)
        + (0.019993 - 0.000101 * t) * math.sin(2.0 * m_sun_rad)
        + 0.000289 * math.sin(3.0 * m_sun_rad)
    )
    sun_true_lon = (l0 + c_sun) % 360.0
    sun_true_anom = math.radians(m_sun + c_sun)
    r_sun_au = (1.000001018 * (1.0 - ecc * ecc)) / (1.0 + ecc * math.cos(sun_true_anom))
    omega = 125.04 - 1934.136 * t
    omega_rad = math.radians(omega)
    sun_app_lon = (sun_true_lon - 0.00569 - 0.00478 * math.sin(omega_rad)) % 360.0

    lp_nut = math.radians(218.3165 + 481267.8813 * t)
    l0_rad = math.radians(l0)
    d_psi = (-17.20 * math.sin(omega_rad) - 1.32 * math.sin(2.0 * l0_rad) - 0.23 * math.sin(2.0 * lp_nut) + 0.21 * math.sin(2.0 * omega_rad)) / 3600.0
    d_eps = (9.20 * math.cos(omega_rad) + 0.57 * math.cos(2.0 * l0_rad) + 0.10 * math.cos(2.0 * lp_nut) - 0.09 * math.cos(2.0 * omega_rad)) / 3600.0
    eps0 = 23.43929111 - (46.8150 * t + 0.00059 * t2 - 0.001813 * t3) / 3600.0
    eps = eps0 + d_eps

    lp = (218.3164477 + 481267.88123421 * t - 0.0015786 * t2 + t3 / 538841.0 - t4 / 65194000.0) % 360.0
    d_arg = (297.8501921 + 445267.1114034 * t - 0.0018819 * t2 + t3 / 545868.0 - t4 / 113065000.0) % 360.0
    m_arg = (357.5291092 + 35999.0502909 * t - 0.0001536 * t2 + t3 / 24490000.0) % 360.0
    mp_arg = (134.9633964 + 477198.8675055 * t + 0.0087414 * t2 + t3 / 69699.0 - t4 / 14712000.0) % 360.0
    f_arg = (93.2720950 + 483202.0175233 * t - 0.0036539 * t2 - t3 / 3526000.0 + t4 / 863310000.0) % 360.0

    a1 = math.radians(119.75 + 131.849 * t)
    a2 = math.radians(53.09 + 479264.290 * t)
    a3 = math.radians(313.45 + 481266.484 * t)
    e_corr = 1.0 - 0.002516 * t - 0.0000074 * t2

    sum_l, sum_r = 0.0, 0.0
    for cd, cm, cmp, cf, cl, cr in _ELP_LR:
        arg = math.radians(cd * d_arg + cm * m_arg + cmp * mp_arg + cf * f_arg)
        mult = (e_corr ** abs(cm)) if cm != 0 else 1.0
        sum_l += cl * mult * math.sin(arg)
        sum_r += cr * mult * math.cos(arg)

    sum_l += 3958.0 * math.sin(a1) + 1962.0 * math.sin(math.radians(lp - f_arg)) + 318.0 * math.sin(a2)

    sum_b = 0.0
    for cd, cm, cmp, cf, cb in _ELP_B:
        arg = math.radians(cd * d_arg + cm * m_arg + cmp * mp_arg + cf * f_arg)
        mult = (e_corr ** abs(cm)) if cm != 0 else 1.0
        sum_b += cb * mult * math.sin(arg)

    sum_b += (
        -2235.0 * math.sin(math.radians(lp))
        + 382.0 * math.sin(a3)
        + 175.0 * math.sin(a1 - math.radians(f_arg))
        + 175.0 * math.sin(a1 + math.radians(f_arg))
        + 127.0 * math.sin(math.radians(lp - mp_arg))
        - 115.0 * math.sin(math.radians(lp + mp_arg))
    )

    moon_lon = (lp + sum_l / 1e6 + d_psi) % 360.0
    moon_lat = sum_b / 1e6
    moon_dist_km = 385000.56 + sum_r / 1000.0

    return {
        "sun_lon": sun_app_lon,
        "sun_dist_km": r_sun_au * 149597870.7,
        "moon_lon": moon_lon,
        "moon_lat": moon_lat,
        "moon_dist_km": moon_dist_km,
        "eps": eps,
        "d_psi": d_psi,
    }


def _hitung_ekliptika_analitik(jde: float, mode_analitik: str) -> dict:
    if mode_analitik == "newcomb_brown":
        return _newcomb_brown_ecliptic(jde)
    return _meeus_ecliptic(jde)


def _ecliptic_to_equatorial(lon_deg: float, lat_deg: float, eps_deg: float) -> tuple:
    lam = math.radians(lon_deg)
    bet = math.radians(lat_deg)
    eps = math.radians(eps_deg)
    ra_rad = math.atan2(math.sin(lam) * math.cos(eps) - math.tan(bet) * math.sin(eps), math.cos(lam))
    dec_rad = math.asin(math.sin(bet) * math.cos(eps) + math.cos(bet) * math.sin(eps) * math.sin(lam))
    ra_hours = (math.degrees(ra_rad) % 360.0) / 15.0
    dec_deg = math.degrees(dec_rad)
    return ra_hours, dec_deg


def _ukur_analitik_seketika(jd_ut: float, lat: float, lon: float, elev_m: float,
                            refraksi: bool, mode_analitik: str) -> dict:
    dt_sec = _delta_t_sec(jd_ut, mode_analitik)
    jde = jd_ut + dt_sec / 86400.0
    ecl = _hitung_ekliptika_analitik(jde, mode_analitik)

    ra_s, dec_s = _ecliptic_to_equatorial(ecl["sun_lon"], 0.0, ecl["eps"])
    ra_m, dec_m = _ecliptic_to_equatorial(ecl["moon_lon"], ecl["moon_lat"], ecl["eps"])

    t_ut = (jd_ut - 2451545.0) / 36525.0
    gmst = (280.46061837 + 360.98564736629 * (jd_ut - 2451545.0) + 0.000387933 * (t_ut ** 2) - (t_ut ** 3) / 38710000.0) % 360.0
    gast = (gmst + ecl["d_psi"] * math.cos(math.radians(ecl["eps"]))) % 360.0

    phi = math.radians(lat)
    u_ang = math.atan(0.99664719 * math.tan(phi))
    rho_sin = 0.99664719 * math.sin(u_ang) + (elev_m / 6378140.0) * math.sin(phi)
    rho_cos = math.cos(u_ang) + (elev_m / 6378140.0) * math.cos(phi)
    dip = hitung_dip_derajat(elev_m)

    def to_topo_altaz(ra_h, dec_d, dist_km):
        hp_rad = math.asin(6378.14 / dist_km)
        sin_pi = math.sin(hp_rad)
        h_deg = (gast + lon - ra_h * 15.0) % 360.0
        h_rad = math.radians(h_deg)
        dec_rad = math.radians(dec_d)

        d_alpha = math.atan2(
            -rho_cos * sin_pi * math.sin(h_rad),
            math.cos(dec_rad) - rho_cos * sin_pi * math.cos(h_rad),
        )
        h_prime = h_rad - d_alpha
        dec_prime = math.atan2(
            (math.sin(dec_rad) - rho_sin * sin_pi) * math.cos(d_alpha),
            math.cos(dec_rad) - rho_cos * sin_pi * math.cos(h_rad),
        )

        sin_h0 = math.sin(phi) * math.sin(dec_prime) + math.cos(phi) * math.cos(dec_prime) * math.cos(h_prime)
        alt_geom = math.degrees(math.asin(max(-1.0, min(1.0, sin_h0))))
        az_rad = math.atan2(
            math.sin(h_prime),
            math.cos(h_prime) * math.sin(phi) - math.tan(dec_prime) * math.cos(phi),
        )
        az_deg = (math.degrees(az_rad) + 180.0) % 360.0

        # Tinggi Mar'i pusat piringan (toposentrik + refraksi Bennett + dip)
        alt_app = alt_geom + dip
        if refraksi and alt_geom > -2.0:
            r_arcmin = 1.02 / math.tan(math.radians(alt_geom + 10.3 / (alt_geom + 5.11)))
            alt_app += (r_arcmin / 60.0)

        sin_h_geo = math.sin(phi) * math.sin(dec_rad) + math.cos(phi) * math.cos(dec_rad) * math.cos(h_rad)
        alt_geo = math.degrees(math.asin(max(-1.0, min(1.0, sin_h_geo))))
        return alt_app, alt_geom, az_deg, alt_geo

    alt_s, alt_s_geom, az_s, alt_s_geo = to_topo_altaz(ra_s, dec_s, ecl["sun_dist_km"])
    alt_m, alt_m_geom, az_m, alt_m_geo = to_topo_altaz(ra_m, dec_m, ecl["moon_dist_km"])

    # Elongasi Geosentris bola sejati
    cos_el_geo = (
        math.sin(math.radians(dec_s)) * math.sin(math.radians(dec_m))
        + math.cos(math.radians(dec_s)) * math.cos(math.radians(dec_m)) * math.cos(math.radians((ra_s - ra_m) * 15.0))
    )
    elong_geo = math.degrees(math.acos(max(-1.0, min(1.0, cos_el_geo))))

    # Elongasi Toposentris sejati (sebelum refraksi)
    cos_el_topo = (
        math.sin(math.radians(alt_s_geom)) * math.sin(math.radians(alt_m_geom))
        + math.cos(math.radians(alt_s_geom)) * math.cos(math.radians(alt_m_geom)) * math.cos(math.radians(az_m - az_s))
    )
    elong_topo = math.degrees(math.acos(max(-1.0, min(1.0, cos_el_topo))))

    sd_sun_deg = math.degrees(math.asin(696000.0 / ecl["sun_dist_km"]))
    sd_moon_arcmin = math.degrees(math.asin(1737.4 / ecl["moon_dist_km"])) * 60.0
    iluminasi_persen = 50.0 * (1.0 - math.cos(math.radians(elong_topo)))
    lebar_sabit_arcmin = sd_moon_arcmin * (1.0 - math.cos(math.radians(elong_topo)))

    return {
        "alt_s": alt_s,
        "alt_s_geom": alt_s_geom,
        "sd_sun_deg": sd_sun_deg,
        "az_s": az_s,
        "ra_s": ra_s,
        "dec_s": dec_s,
        "alt_m": alt_m,
        "alt_m_geom": alt_m_geom,
        "az_m": az_m,
        "ra_m": ra_m,
        "dec_m": dec_m,
        "rel_alt": alt_m - alt_s,
        "rel_az": (az_m - az_s + 180.0) % 360.0 - 180.0,
        "arcv_geo": alt_m_geo - alt_s_geo,
        "elong_geo": elong_geo,
        "elong_topo": elong_topo,
        "sd_moon_arcmin": sd_moon_arcmin,
        "iluminasi_persen": iluminasi_persen,
        "lebar_sabit_arcmin": lebar_sabit_arcmin,
        "dist_moon_km": ecl["moon_dist_km"],
        "delta_t": dt_sec,
    }


def _cari_ijtimak_analitik(jd_ref: float, mode_analitik: str) -> float:
    def diff_lon(jd_val):
        dt_s = _delta_t_sec(jd_val, mode_analitik)
        ecl = _hitung_ekliptika_analitik(jd_val + dt_s / 86400.0, mode_analitik)
        return (ecl["moon_lon"] - ecl["sun_lon"] + 180.0) % 360.0 - 180.0

    grid = np.linspace(jd_ref - 15.0, jd_ref + 15.0, 61)
    vals = [diff_lon(g) for g in grid]
    kandidat = []
    for i in range(len(grid) - 1):
        if vals[i] <= 0.0 and vals[i + 1] >= 0.0 and (vals[i + 1] - vals[i]) < 90.0:
            a, b = float(grid[i]), float(grid[i + 1])
            for _ in range(28):
                mid = 0.5 * (a + b)
                if diff_lon(mid) < 0.0:
                    a = mid
                else:
                    b = mid
            kandidat.append(0.5 * (a + b))
    if not kandidat:
        return jd_ref
    return min(kandidat, key=lambda x: abs(x - jd_ref))


def _cari_terbit_terbenam_analitik(jd_start_ut: float, jd_end_ut: float, lat: float, lon: float,
                                  elev_m: float, refraksi: bool, mode_analitik: str,
                                  benda: str, is_rising: bool, target_alt: float = None):
    """Mencari waktu terbit/terbenam standar MoonCalc 6.0 (piringan atas menyentuh ufuk tampak)."""
    n_step = 48
    grid = np.linspace(jd_start_ut, jd_end_ut, n_step + 1)
    dip = hitung_dip_derajat(elev_m)

    def eval_fn(jd_val: float) -> float:
        pos = _ukur_analitik_seketika(jd_val, lat, lon, elev_m, refraksi, mode_analitik)
        if target_alt is not None:
            key_alt = "alt_s" if benda == "sun" else "alt_m"
            return pos[key_alt] - target_alt
        if benda == "sun":
            # Apparent Sunset/Sunrise MoonCalc 6.0: h_geom = -(34' + SD_sun + dip)
            ref_h = (34.0 / 60.0) if refraksi else 0.0
            return pos["alt_s_geom"] + ref_h + pos["sd_sun_deg"] + dip
        # Moonrise/Moonset: piringan atas bulan menyentuh ufuk tampak
        sd_m_deg = pos["sd_moon_arcmin"] / 60.0
        return pos["alt_m"] + sd_m_deg + dip

    vals = [eval_fn(float(g)) for g in grid]
    for i in range(n_step):
        cond = (vals[i] <= 0.0 and vals[i + 1] >= 0.0) if is_rising else (vals[i] >= 0.0 and vals[i + 1] <= 0.0)
        if cond:
            a, b = float(grid[i]), float(grid[i + 1])
            for _ in range(25):
                mid = 0.5 * (a + b)
                val_mid = eval_fn(mid)
                if (val_mid <= 0.0) if is_rising else (val_mid >= 0.0):
                    a = mid
                else:
                    b = mid
            return 0.5 * (a + b)
    return None


def _hisab_lengkap_analitik(mode_analitik: str, label_algo: str, nama: str, lat: float, lon: float,
                            elev_m: float, tz_jam: float, dt_pilihan: datetime, refraksi: bool) -> dict:
    tz = timezone(timedelta(hours=tz_jam))
    dt_lokal_user = dt_pilihan.replace(tzinfo=tz)
    jd_user = _jd_from_utc(dt_lokal_user.astimezone(timezone.utc))

    pos_user = _ukur_analitik_seketika(jd_user, lat, lon, elev_m, refraksi, mode_analitik)
    jd_ijtimak = _cari_ijtimak_analitik(jd_user, mode_analitik)
    umur_user = (jd_user - jd_ijtimak) * 24.0

    grid_30 = np.linspace(jd_user - 15.0, jd_user + 15.0, 1441)
    dists_m, elong_purnama = [], []
    for g in grid_30:
        ecl_g = _hitung_ekliptika_analitik(float(g) + pos_user["delta_t"] / 86400.0, mode_analitik)
        dists_m.append(ecl_g["moon_dist_km"])
        elong_purnama.append(abs(((ecl_g["moon_lon"] - ecl_g["sun_lon"]) % 360.0) - 180.0))

    idx_min_d = int(np.argmin(dists_m))
    idx_max_d = int(np.argmax(dists_m))
    idx_purnama = int(np.argmin(elong_purnama))

    dt_awal_lokal = datetime(dt_pilihan.year, dt_pilihan.month, dt_pilihan.day, 0, 0, 0, tzinfo=tz)
    jd_0 = _jd_from_utc(dt_awal_lokal.astimezone(timezone.utc))
    jd_1 = jd_0 + 1.0

    jd_sunrise = _cari_terbit_terbenam_analitik(jd_0, jd_1, lat, lon, elev_m, refraksi, mode_analitik, "sun", True)
    jd_ghurub = _cari_terbit_terbenam_analitik(jd_0, jd_1, lat, lon, elev_m, refraksi, mode_analitik, "sun", False)
    jd_moonrise = _cari_terbit_terbenam_analitik(jd_0, jd_1, lat, lon, elev_m, refraksi, mode_analitik, "moon", True)

    start_ms = jd_ghurub if jd_ghurub is not None else jd_0
    jd_moonset = _cari_terbit_terbenam_analitik(start_ms, start_ms + 0.6, lat, lon, elev_m, refraksi, mode_analitik, "moon", False)
    if jd_moonset is None:
        jd_moonset = _cari_terbit_terbenam_analitik(jd_0, jd_1, lat, lon, elev_m, refraksi, mode_analitik, "moon", False)

    lag_menit = ((jd_moonset - jd_ghurub) * 1440.0) if (jd_ghurub is not None and jd_moonset is not None) else 0.0

    if jd_ghurub is not None:
        pos_ghurub = _ukur_analitik_seketika(jd_ghurub, lat, lon, elev_m, refraksi, mode_analitik)
        umur_ghurub = (jd_ghurub - jd_ijtimak) * 24.0
        kriteria_ghurub = evaluasi_kriteria(
            alt_topo=pos_ghurub["alt_m"],
            arcv_geo=pos_ghurub["arcv_geo"],
            elong_geo=pos_ghurub["elong_geo"],
            lebar_sabit_arcmin=pos_ghurub["lebar_sabit_arcmin"],
            lag_menit=lag_menit,
            umur_jam=umur_ghurub,
        )

        jd_scan = np.linspace(jd_ghurub, jd_ghurub + (90.0 / 1440.0), 91)
        alt_s_list = [_ukur_analitik_seketika(float(g), lat, lon, elev_m, False, mode_analitik)["alt_s_geom"] for g in jd_scan]
        idx_min5 = int(np.argmin(np.abs(np.array(alt_s_list) - (-5.0))))
        jd_min5 = float(jd_scan[idx_min5])
        pos_min5 = _ukur_analitik_seketika(jd_min5, lat, lon, elev_m, refraksi, mode_analitik)

        offset_best_min = (4.0 / 9.0) * lag_menit if lag_menit > 0 else 20.0
        jd_best = jd_ghurub + (offset_best_min / 1440.0)
        pos_best = _ukur_analitik_seketika(jd_best, lat, lon, elev_m, refraksi, mode_analitik)
    else:
        pos_ghurub, umur_ghurub = pos_user, umur_user
        kriteria_ghurub = evaluasi_kriteria(0, 0, 0, 0, 0, 0)
        jd_min5, pos_min5 = jd_user, pos_user
        jd_best, pos_best = jd_user, pos_user

    fmt_tgl = lambda jd_val: _utc_from_jd(jd_val).astimezone(tz).strftime("%Y-%m-%d %H:%M:%S") if jd_val is not None else "-"
    fmt_jam = lambda jd_val: _utc_from_jd(jd_val).astimezone(tz).strftime("%H:%M:%S") if jd_val is not None else "-"

    return {
        "meta": {
            "Algoritma": label_algo,
            "Kota": nama,
            "Lintang": lat,
            "Bujur": lon,
            "Elevasi_m": elev_m,
            "Zona_Waktu": f"UTC+{int(tz_jam)}",
            "Refraksi": "ON" if refraksi else "OFF",
            "JD_User": round(jd_user, 5),
            "Delta_T_Detik": round(pos_user["delta_t"], 2),
            "Waktu_Pilihan": fmt_tgl(jd_user),
            "Sunrise": fmt_jam(jd_sunrise),
            "Ghurub": fmt_jam(jd_ghurub),
            "Moonrise": fmt_jam(jd_moonrise),
            "Moonset": fmt_jam(jd_moonset),
            "Lag_Menit": round(lag_menit, 2),
            "Ijtimak": fmt_tgl(jd_ijtimak),
            "Purnama": fmt_tgl(float(grid_30[idx_purnama])),
            "Perigee": f"{fmt_tgl(float(grid_30[idx_min_d]))} ({dists_m[idx_min_d]:,.0f} km)",
            "Apogee": f"{fmt_tgl(float(grid_30[idx_max_d]))} ({dists_m[idx_max_d]:,.0f} km)",
        },
        "layar1_user": {**pos_user, "umur_jam": round(umur_user, 2)},
        "layar2_ghurub": {**pos_ghurub, "umur_jam": round(umur_ghurub, 2), **kriteria_ghurub},
        "layar3_min5": {
            "waktu_min5": fmt_jam(jd_min5),
            "pos_min5": pos_min5,
            "waktu_best": fmt_jam(jd_best),
            "pos_best": pos_best,
        },
    }


# ==============================================================================
# ROUTER MULTI-ALGORITMA
# ==============================================================================
def hisab_lengkap_markaz(nama: str, lat: float, lon: float, elev_m: float, tz_jam: float,
                         dt_pilihan: datetime, refraksi: bool = True,
                         algoritma: str = "MoonCalc 6.0 Classic (Meeus + ΔT 2001)") -> dict:
    """Memanggil mesin hisab sesuai algoritma yang dipilih pengguna."""
    if algoritma.startswith("MoonCalc 6.0"):
        return _hisab_lengkap_analitik("mooncalc_2001", algoritma, nama, lat, lon, elev_m, tz_jam, dt_pilihan, refraksi)
    if algoritma.startswith("JPL DE430"):
        return _hisab_lengkap_skyfield("de430", algoritma, nama, lat, lon, elev_m, tz_jam, dt_pilihan, refraksi)
    if algoritma.startswith("JPL DE440s"):
        return _hisab_lengkap_skyfield("de440s", algoritma, nama, lat, lon, elev_m, tz_jam, dt_pilihan, refraksi)
    if algoritma.startswith("Ephemeris / Meeus"):
        return _hisab_lengkap_analitik("meeus_modern", algoritma, nama, lat, lon, elev_m, tz_jam, dt_pilihan, refraksi)
    if algoritma.startswith("Klasik Newcomb"):
        return _hisab_lengkap_analitik("newcomb_brown", algoritma, nama, lat, lon, elev_m, tz_jam, dt_pilihan, refraksi)
    return _hisab_lengkap_skyfield("de421", algoritma, nama, lat, lon, elev_m, tz_jam, dt_pilihan, refraksi)


def hisab_ghurub(nama: str, lat: float, lon: float, elev_m: float, tz_jam: float,
                 tahun: int, bulan: int, tanggal: int, refraksi: bool = True,
                 algoritma: str = "MoonCalc 6.0 Classic (Meeus + ΔT 2001)") -> dict:
    """Ringkasan baris tunggal saat Ghurub untuk pemindaian massal Indonesia."""
    dt_ref = datetime(tahun, bulan, tanggal, 18, 0, 0)
    res = hisab_lengkap_markaz(nama, lat, lon, elev_m, tz_jam, dt_ref, refraksi, algoritma)
    m = res["meta"]
    g = res["layar2_ghurub"]

    return {
        "Kota": nama,
        "Lintang": lat,
        "Bujur": lon,
        "Elev_m": int(elev_m),
        "Waktu_Ijtimak": m["Ijtimak"],
        "Ghurub": m["Ghurub"],
        "Moonset": m["Moonset"],
        "Lag_Mnt": m["Lag_Menit"],
        "Tinggi_Deg": round(g["alt_m"], 4),
        "Tinggi_DMS": deg_to_dms(g["alt_m"]),
        "Elongasi_Deg": round(g["elong_geo"], 4),
        "Elongasi_DMS": deg_to_dms(g["elong_geo"]),
        "Az_Matahari": deg_to_dms(g["az_s"], is_azimuth=True),
        "Az_Bulan": deg_to_dms(g["az_m"], is_azimuth=True),
        "Umur_Jam": g["umur_jam"],
        "Sabit_Arcmin": round(g["lebar_sabit_arcmin"], 3),
        "Neo_MABIMS": g["Neo_MABIMS"],
        "Wujudul_Hilal": g["Wujudul_Hilal"],
        "Yallop_q": g["Yallop_q"],
        "Yallop": g["Yallop_Status"],
        "Odeh_V": g["Odeh_V"],
    }


def komparasi_semua_algoritma(nama: str, lat: float, lon: float, elev_m: float, tz_jam: float,
                               tahun: int, bulan: int, tanggal: int, refraksi: bool = True) -> list:
    """Menjalankan seluruh 6 algoritma berdampingan pada 1 markaz & tanggal untuk analisis perbedaan."""
    dt_ref = datetime(tahun, bulan, tanggal, 18, 0, 0)
    hasil = []
    ref_alt = None
    ref_elg = None

    for algo in DAFTAR_ALGORITMA:
        res = hisab_lengkap_markaz(nama, lat, lon, elev_m, tz_jam, dt_ref, refraksi, algo)
        m = res["meta"]
        g = res["layar2_ghurub"]
        if ref_alt is None:
            ref_alt = g["alt_m"]
            ref_elg = g["elong_geo"]

        selisih_alt_dtk = round((g["alt_m"] - ref_alt) * 3600.0, 2)
        selisih_elg_dtk = round((g["elong_geo"] - ref_elg) * 3600.0, 2)

        hasil.append({
            "Algoritma": algo,
            "Delta_T_Dtk": m["Delta_T_Detik"],
            "Waktu_Ijtimak": m["Ijtimak"],
            "Ghurub": m["Ghurub"],
            "Moonset": m["Moonset"],
            "Lag_Mnt": m["Lag_Menit"],
            "Tinggi_DMS": deg_to_dms(g["alt_m"]),
            "Tinggi_Deg": round(g["alt_m"], 4),
            "Selisih_Tinggi_Dtk": selisih_alt_dtk,
            "Elongasi_DMS": deg_to_dms(g["elong_geo"]),
            "Elongasi_Deg": round(g["elong_geo"], 4),
            "Selisih_Elong_Dtk": selisih_elg_dtk,
            "Neo_MABIMS": g["Neo_MABIMS"],
            "Yallop_q": g["Yallop_q"],
        })
    return hasil


def susun_baris_rekap_kemenag(nama_bulan: str, tgl_29: datetime, daftar_markaz: list,
                              refraksi: bool = True, algoritma: str = "MoonCalc 6.0 Classic (Meeus + ΔT 2001)") -> dict:
    """Menyusun 1 baris rekap persis sesuai kolom Google Sheet Sinkronisasi Kemenag."""
    hasil_kota = [
        hisab_ghurub(nama, lat, lon, elev, tz_lokal, tgl_29.year, tgl_29.month, tgl_29.day, refraksi, algoritma)
        for nama, lat, lon, elev, tz_lokal in daftar_markaz
    ]

    terendah = min(hasil_kota, key=lambda x: x["Tinggi_Deg"])
    tertinggi = max(hasil_kota, key=lambda x: x["Tinggi_Deg"])
    ada_imkan = any(x["Neo_MABIMS"] == "IMKAN RUKYAT" for x in hasil_kota)

    # Konversi waktu ijtimak ke WIB (UTC+7) secara konsisten untuk kolom IJTIMAK_JAM_WIB
    kota_wib = next((x for x in hasil_kota if round(x["Bujur"] / 15.0) == 7), hasil_kota[0])
    dt_ijtimak_wib = datetime.strptime(kota_wib["Waktu_Ijtimak"], "%Y-%m-%d %H:%M:%S")
    dt_awal_bulan = tgl_29 + timedelta(days=1 if ada_imkan else 2)

    t_low_d, t_low_m, t_low_s = split_dms(terendah["Tinggi_Deg"])
    e_low_d, e_low_m, e_low_s = split_dms(terendah["Elongasi_Deg"])

    t_high_d, t_high_m, t_high_s = split_dms(tertinggi["Tinggi_Deg"])
    e_high_d, e_high_m, e_high_s = split_dms(tertinggi["Elongasi_Deg"])

    return {
        "BULAN": nama_bulan,
        "ALGORITMA": algoritma,
        "IJTIMAK_HARI": format_hari_id(dt_ijtimak_wib),
        "IJTIMAK_TANGGAL": format_tanggal_id(dt_ijtimak_wib),
        "IJTIMAK_JAM_WIB": dt_ijtimak_wib.strftime("%H:%M:%S"),
        "TANGGAL_29": f"{format_hari_id(tgl_29)}, {format_tanggal_id(tgl_29)}",
        "TERENDAH_LOKASI": terendah["Kota"],
        "TERENDAH_TINGGI_DEG": t_low_d,
        "TERENDAH_TINGGI_MNT": t_low_m,
        "TERENDAH_TINGGI_DTK": t_low_s,
        "TERENDAH_ELONG_DEG": e_low_d,
        "TERENDAH_ELONG_MNT": e_low_m,
        "TERENDAH_ELONG_DTK": e_low_s,
        "TERTINGGI_LOKASI": tertinggi["Kota"],
        "TERTINGGI_TINGGI_DEG": t_high_d,
        "TERTINGGI_TINGGI_MNT": t_high_m,
        "TERTINGGI_TINGGI_DTK": t_high_s,
        "TERTINGGI_ELONG_DEG": e_high_d,
        "TERTINGGI_ELONG_MNT": e_high_m,
        "TERTINGGI_ELONG_DTK": e_high_s,
        "AWAL_BULAN_HARI": format_hari_id(dt_awal_bulan),
        "AWAL_BULAN_TANGGAL": format_tanggal_id(dt_awal_bulan),
        "STATUS_MABIMS": "IMKAN" if ada_imkan else "BELUM IMKAN (Istikmal)",
    }


def hitung_gerhana_tahunan(tahun: int, tz_jam: float = 7.0) -> list:
    """Mendeteksi daftar Gerhana Matahari & Gerhana Bulan sepanjang tahun (Menu 8 MoonCalc)."""
    earth, sun, moon = eph_de421['earth'], eph_de421['sun'], eph_de421['moon']
    tz = timezone(timedelta(hours=tz_jam))
    t0 = ts.utc(tahun, 1, 1)
    t1 = ts.utc(tahun, 12, 31, 23, 59)

    f_conj = almanac.oppositions_conjunctions(eph_de421, moon)
    times, events = almanac.find_discrete(t0, t1, f_conj)

    daftar = []
    for i in range(len(events)):
        ti = times[i]
        ev = int(events[i])
        g_sun = earth.at(ti).observe(sun).apparent()
        g_moon = earth.at(ti).observe(moon).apparent()

        if ev == 1:
            sep = float(g_sun.separation_from(g_moon).degrees)
            if sep < 1.58:
                jenis = "Gerhana Matahari (Sentral: Total/Cincin)" if sep < 0.98 else "Gerhana Matahari Sebagian"
                daftar.append({
                    "Tanggal_Waktu": ti.astimezone(tz).strftime("%Y-%m-%d %H:%M:%S") + f" (UTC+{int(tz_jam)})",
                    "Jenis_Gerhana": jenis,
                    "Separasi_Geosentris_Deg": round(sep, 4),
                })
        else:
            vec_anti_sun = -g_sun.position.au
            vec_moon = g_moon.position.au
            cos_ang = np.dot(vec_anti_sun, vec_moon) / (np.linalg.norm(vec_anti_sun) * np.linalg.norm(vec_moon))
            sep_umbra = math.degrees(math.acos(np.clip(cos_ang, -1.0, 1.0)))
            if sep_umbra < 1.60:
                if sep_umbra < 0.45:
                    jenis = "Gerhana Bulan Total"
                elif sep_umbra < 1.02:
                    jenis = "Gerhana Bulan Sebagian"
                else:
                    jenis = "Gerhana Bulan Penumbra"
                daftar.append({
                    "Tanggal_Waktu": ti.astimezone(tz).strftime("%Y-%m-%d %H:%M:%S") + f" (UTC+{int(tz_jam)})",
                    "Jenis_Gerhana": jenis,
                    "Separasi_Geosentris_Deg": round(sep_umbra, 4),
                })
    return daftar
