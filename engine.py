import math
import datetime
from typing import Dict, List, Tuple, Optional

# ==============================================================================
# KONSTANTA & DATA 24 MARKAZ PESISIR INDONESIA (KEMENAG RI)
# ==============================================================================
MARKAZ_24: List[Dict] = [
    {"kode": "01", "nama": "Sabang (Lhoknga)", "zona": "WIB", "lat": 5.4667, "lon": 95.2333, "elev": 10.0, "tz": 7},
    {"kode": "02", "nama": "Medan (Belawan)", "zona": "WIB", "lat": 3.7833, "lon": 98.6833, "elev": 5.0, "tz": 7},
    {"kode": "03", "nama": "Padang (Pantai Padang)", "zona": "WIB", "lat": -0.9500, "lon": 100.3500, "elev": 5.0, "tz": 7},
    {"kode": "04", "nama": "Pekanbaru (Dumai)", "zona": "WIB", "lat": 1.6833, "lon": 101.4500, "elev": 5.0, "tz": 7},
    {"kode": "05", "nama": "Tanjungpinang (Bintan)", "zona": "WIB", "lat": 0.9167, "lon": 104.4500, "elev": 10.0, "tz": 7},
    {"kode": "06", "nama": "Jambi (Kuala Tungkal)", "zona": "WIB", "lat": -0.8167, "lon": 103.4667, "elev": 5.0, "tz": 7},
    {"kode": "07", "nama": "Palembang (Sungsang)", "zona": "WIB", "lat": -2.3667, "lon": 104.9333, "elev": 5.0, "tz": 7},
    {"kode": "08", "nama": "Pangkalpinang (Tanjung Kalian)", "zona": "WIB", "lat": -2.0667, "lon": 105.1333, "elev": 10.0, "tz": 7},
    {"kode": "09", "nama": "Bengkulu (Pantai Panjang)", "zona": "WIB", "lat": -3.8000, "lon": 102.2500, "elev": 5.0, "tz": 7},
    {"kode": "10", "nama": "Bandar Lampung (Kalianda)", "zona": "WIB", "lat": -5.7500, "lon": 105.5833, "elev": 10.0, "tz": 7},
    {"kode": "11", "nama": "Serang (Anyer)", "zona": "WIB", "lat": -6.0667, "lon": 105.8833, "elev": 5.0, "tz": 7},
    {"kode": "12", "nama": "Jakarta (Ancol)", "zona": "WIB", "lat": -6.1167, "lon": 106.8500, "elev": 5.0, "tz": 7},
    {"kode": "13", "nama": "Pelabuhan Ratu (Sukabumi)", "zona": "WIB", "lat": -6.9833, "lon": 106.5500, "elev": 10.0, "tz": 7},
    {"kode": "14", "nama": "Semarang (Marina)", "zona": "WIB", "lat": -6.9500, "lon": 110.3833, "elev": 5.0, "tz": 7},
    {"kode": "15", "nama": "Yogyakarta (Parangkusumo)", "zona": "WIB", "lat": -8.0167, "lon": 110.3167, "elev": 10.0, "tz": 7},
    {"kode": "16", "nama": "Surabaya (Kenjeran / Condrodipo)", "zona": "WIB", "lat": -7.2333, "lon": 112.8000, "elev": 10.0, "tz": 7},
    {"kode": "17", "nama": "Pontianak (Pantai Jungkat)", "zona": "WIB", "lat": 0.0667, "lon": 109.1833, "elev": 5.0, "tz": 7},
    {"kode": "18", "nama": "Palangkaraya (Kuala Pembuang)", "zona": "WIB", "lat": -3.3833, "lon": 112.5500, "elev": 5.0, "tz": 7},
    {"kode": "19", "nama": "Banjarmasin (Takisung)", "zona": "WITA", "lat": -3.8667, "lon": 114.6167, "elev": 5.0, "tz": 8},
    {"kode": "20", "nama": "Samarinda (Balikpapan)", "zona": "WITA", "lat": -1.2667, "lon": 116.8333, "elev": 10.0, "tz": 8},
    {"kode": "21", "nama": "Denpasar (Kuta)", "zona": "WITA", "lat": -8.7167, "lon": 115.1667, "elev": 5.0, "tz": 8},
    {"kode": "22", "nama": "Mataram (Loang Baloq)", "zona": "WITA", "lat": -8.6000, "lon": 116.0667, "elev": 5.0, "tz": 8},
    {"kode": "23", "nama": "Kupang (Oesapa)", "zona": "WITA", "lat": -10.1500, "lon": 123.6333, "elev": 10.0, "tz": 8},
    {"kode": "24", "nama": "Makassar (Losari) & Jayapura", "zona": "WIT", "lat": -2.5333, "lon": 140.7167, "elev": 10.0, "tz": 9},
]

HIJRI_MONTH_NAMES = [
    "Muharram",
    "Safar",
    "Rabiulawal",
    "Rabiulakhir",
    "Jumadilawal",
    "Jumadilakhir",
    "Rajab",
    "Syaban",
    "Ramadhan",
    "Syawal",
    "Zulkaidah",
    "Zulhijah",
]

HARI_ID = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Ahad"]
BULAN_ID = [
    "", "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember"
]

MC6_DEFAULT_OPTIONS = {
    "use_refraction": True,
    "pressure_mbar": 1010.0,
    "temp_c": 28.0,
    "use_dip": True,
    "use_sd_sunset": True,
    "moon_limb": "center",  # "center", "upper", "lower"
}


# ==============================================================================
# 1. FUNGSI KONVERSI WAKTU, SUDUT & ASTRONOMI DASAR (MOON CALCULATOR v6.0)
# ==============================================================================
def _ensure_datetime(d) -> datetime.datetime:
    if isinstance(d, datetime.datetime):
        return d
    if isinstance(d, datetime.date):
        return datetime.datetime(d.year, d.month, d.day, 0, 0, 0)
    raise ValueError(f"Format tanggal tidak dikenali: {d}")


def deg_to_dms_str(deg: float, signed: bool = True) -> str:
    sign = "-" if deg < 0 else ("+" if signed else "")
    val = abs(deg)
    d = int(val)
    m_float = (val - d) * 60.0
    m = int(m_float)
    s = (m_float - m) * 60.0
    if s >= 59.995:
        s = 0.0
        m += 1
    if m >= 60:
        m = 0
        d += 1
    return f"{sign}{d:02d}° {m:02d}' {s:05.2f}\""


def hours_to_hms_str(hours: float) -> str:
    h_wrap = hours % 24.0
    h = int(h_wrap)
    m_float = (h_wrap - h) * 60.0
    m = int(m_float)
    s = (m_float - m) * 60.0
    if s >= 59.995:
        s = 0.0
        m += 1
    if m >= 60:
        m = 0
        h = (h + 1) % 24
    return f"{h:02d}:{m:02d}:{s:05.2f}"


def format_tanggal_id(dt: datetime.datetime) -> str:
    return f"{dt.day:02d} {BULAN_ID[dt.month]} {dt.year}"


def gregorian_to_jd(year: int, month: int, day: float) -> float:
    if month <= 2:
        year -= 1
        month += 12
    a = year // 100
    b = 2 - a + (a // 4)
    return math.floor(365.25 * (year + 4716)) + math.floor(30.6001 * (month + 1)) + day + b - 1524.5


def jd_to_datetime_utc(jd: float) -> datetime.datetime:
    jd_plus = jd + 0.5
    z = int(math.floor(jd_plus))
    f = jd_plus - z
    if z < 2299161:
        a = z
    else:
        alpha = int(math.floor((z - 1867216.25) / 36524.25))
        a = z + 1 + alpha - (alpha // 4)
    b = a + 1524
    c = int(math.floor((b - 122.1) / 365.25))
    d = int(math.floor(365.25 * c))
    e = int(math.floor((b - d) / 30.6001))
    day_decimal = b - d - int(math.floor(30.6001 * e)) + f
    day = int(math.floor(day_decimal))
    frac_day = day_decimal - day
    month = e - 1 if e < 14 else e - 13
    year = c - 4716 if month > 2 else c - 4715

    total_seconds = round(frac_day * 86400.0)
    base_dt = datetime.datetime(year, month, day, 0, 0, 0) + datetime.timedelta(seconds=total_seconds)
    return base_dt


def delta_t_seconds(year: float) -> float:
    t = (year - 2000.0) / 100.0
    if 2005 <= year <= 2050:
        u = year - 2000.0
        return 62.92 + 0.32217 * u + 0.005589 * (u ** 2)
    return 64.0 + 62.0 * t + 32.0 * (t ** 2)


def _norm_deg(x: float) -> float:
    return x % 360.0


def _sin_d(x: float) -> float:
    return math.sin(math.radians(x))


def _cos_d(x: float) -> float:
    return math.cos(math.radians(x))


def _tan_d(x: float) -> float:
    return math.tan(math.radians(x))


def _asin_d(x: float) -> float:
    return math.degrees(math.asin(max(-1.0, min(1.0, x))))


def _acos_d(x: float) -> float:
    return math.degrees(math.acos(max(-1.0, min(1.0, x))))


def _atan2_d(y: float, x: float) -> float:
    return math.degrees(math.atan2(y, x))


# ==============================================================================
# 2. EPHEMERIS MATAHARI, BULAN, IJTIMAK & GHURUB (MOONCALC v6.0 / MEEUS)
# ==============================================================================
def sun_geocentric(jde: float) -> Dict[str, float]:
    T = (jde - 2451545.0) / 36525.0
    L0 = _norm_deg(280.46646 + 36000.76983 * T + 0.0003032 * T * T)
    M = _norm_deg(357.52911 + 35999.05029 * T - 0.0001537 * T * T)
    e = 0.016708634 - 0.000042037 * T - 0.0000001267 * T * T
    C = (
        (1.914602 - 0.004817 * T - 0.000014 * T * T) * _sin_d(M)
        + (0.019993 - 0.000101 * T) * _sin_d(2 * M)
        + 0.000289 * _sin_d(3 * M)
    )
    true_lon = L0 + C
    nu = M + C
    R = (1.000001018 * (1 - e * e)) / (1 + e * _cos_d(nu))
    omega = 125.04 - 1934.136 * T
    app_lon = _norm_deg(true_lon - 0.00569 - 0.00478 * _sin_d(omega))
    eps0 = 23.0 + (26.0 + (21.448 - T * (46.8150 + T * (0.00059 - T * 0.001813))) / 60.0) / 60.0
    eps = eps0 + 0.00256 * _cos_d(omega)
    ra = _norm_deg(_atan2_d(_cos_d(eps) * _sin_d(app_lon), _cos_d(app_lon)))
    dec = _asin_d(_sin_d(eps) * _sin_d(app_lon))
    sd_deg = (959.63 / R) / 3600.0
    hp_deg = (8.794 / R) / 3600.0
    return {
        "lon": app_lon,
        "ra": ra,
        "dec": dec,
        "R": R,
        "sd": sd_deg,
        "hp": hp_deg,
        "eps": eps,
        "omega": omega,
    }


def moon_geocentric(jde: float) -> Dict[str, float]:
    T = (jde - 2451545.0) / 36525.0
    Lp = _norm_deg(218.3164477 + 481267.88123421 * T - 0.0015786 * T * T + (T ** 3) / 538841.0 - (T ** 4) / 65194000.0)
    D = _norm_deg(297.8501921 + 445267.1114034 * T - 0.0018819 * T * T + (T ** 3) / 545868.0 - (T ** 4) / 113065000.0)
    M = _norm_deg(357.5291092 + 35999.0502909 * T - 0.0001536 * T * T + (T ** 3) / 24490000.0)
    Mp = _norm_deg(134.9633964 + 477198.8675055 * T + 0.0087414 * T * T + (T ** 3) / 69699.0 - (T ** 4) / 14712000.0)
    F = _norm_deg(93.2720950 + 483202.0175233 * T - 0.0036539 * T * T - (T ** 3) / 3526000.0 + (T ** 4) / 863310000.0)

    A1 = _norm_deg(119.75 + 131.849 * T)
    A2 = _norm_deg(53.09 + 479264.290 * T)
    A3 = _norm_deg(313.45 + 481266.484 * T)
    E = 1.0 - 0.002516 * T - 0.0000074 * T * T

    l_terms = [
        (0, 0, 1, 0, 6288774),
        (2, 0, -1, 0, 1274027),
        (2, 0, 0, 0, 658314),
        (0, 0, 2, 0, 213618),
        (0, 1, 0, 0, -185116),
        (0, 0, 0, 2, -114332),
        (2, 0, -2, 0, 58793),
        (2, -1, -1, 0, 57066),
        (2, 0, 1, 0, 53322),
        (2, -1, 0, 0, 45758),
        (0, 1, -1, 0, -40923),
        (1, 0, 0, 0, -34720),
        (0, 1, 1, 0, -30383),
        (2, 0, 0, -2, 15327),
        (0, 0, 1, 2, -12528),
        (0, 0, 1, -2, 10980),
        (4, 0, -1, 0, 10675),
        (0, 0, 3, 0, 10034),
        (4, 0, -2, 0, 8548),
        (2, 1, -1, 0, -7888),
        (2, 1, 0, 0, -6766),
        (1, 0, -1, 0, -5163),
        (1, 1, 0, 0, 4987),
        (2, -1, 1, 0, 4036),
    ]
    r_terms = [
        (0, 0, 1, 0, -20905355),
        (2, 0, -1, 0, -3699111),
        (2, 0, 0, 0, -2955968),
        (0, 0, 2, 0, -569925),
        (0, 1, 0, 0, 48888),
        (0, 0, 0, 2, -3149),
        (2, 0, -2, 0, 246158),
        (2, -1, -1, 0, -152138),
        (2, 0, 1, 0, -170733),
        (2, -1, 0, 0, -204586),
        (0, 1, -1, 0, -129620),
        (1, 0, 0, 0, 108743),
        (0, 1, 1, 0, 104755),
        (2, 0, 0, -2, 10321),
        (0, 0, 1, -2, 79661),
        (4, 0, -1, 0, -34782),
        (0, 0, 3, 0, -23210),
        (4, 0, -2, 0, -21636),
        (2, 1, -1, 0, 24208),
        (2, 1, 0, 0, 30824),
    ]
    b_terms = [
        (0, 0, 0, 1, 5128122),
        (0, 0, 1, 1, 280602),
        (0, 0, 1, -1, 277693),
        (2, 0, 0, -1, 173237),
        (2, 0, -1, 1, 55413),
        (2, 0, -1, -1, 46271),
        (2, 0, 0, 1, 32573),
        (0, 0, 2, 1, 17198),
        (2, 0, 1, -1, 9266),
        (0, 0, 2, -1, 8822),
        (2, -1, 0, -1, 8216),
        (2, 0, -2, -1, 4324),
        (2, 0, 1, 1, 4200),
    ]

    sum_l = 0.0
    for d_c, m_c, mp_c, f_c, coeff in l_terms:
        factor = (E ** abs(m_c)) if m_c != 0 else 1.0
        sum_l += coeff * factor * _sin_d(d_c * D + m_c * M + mp_c * Mp + f_c * F)
    sum_l += 3958 * _sin_d(A1) + 1962 * _sin_d(Lp - F) + 318 * _sin_d(A2)

    sum_r = 0.0
    for d_c, m_c, mp_c, f_c, coeff in r_terms:
        factor = (E ** abs(m_c)) if m_c != 0 else 1.0
        sum_r += coeff * factor * _cos_d(d_c * D + m_c * M + mp_c * Mp + f_c * F)

    sum_b = 0.0
    for d_c, m_c, mp_c, f_c, coeff in b_terms:
        factor = (E ** abs(m_c)) if m_c != 0 else 1.0
        sum_b += coeff * factor * _sin_d(d_c * D + m_c * M + mp_c * Mp + f_c * F)
    sum_b += -2235 * _sin_d(Lp) + 382 * _sin_d(A3) + 175 * _sin_d(A1 - F) + 175 * _sin_d(A1 + F)

    omega = 125.04452 - 1934.136261 * T
    nut_lon = (-17.20 * _sin_d(omega) - 1.32 * _sin_d(2 * Lp)) / 3600.0
    lon = _norm_deg(Lp + sum_l / 1e6 + nut_lon)
    lat = sum_b / 1e6
    dist_km = 385000.56 + sum_r / 1000.0

    eps0 = 23.0 + (26.0 + (21.448 - T * (46.8150 + T * (0.00059 - T * 0.001813))) / 60.0) / 60.0
    eps = eps0 + 0.00256 * _cos_d(omega)

    ra = _norm_deg(_atan2_d(_sin_d(lon) * _cos_d(eps) - _tan_d(lat) * _sin_d(eps), _cos_d(lon)))
    dec = _asin_d(_sin_d(lat) * _cos_d(eps) + _cos_d(lat) * _sin_d(eps) * _sin_d(lon))
    hp_deg = _asin_d(6378.14 / dist_km)
    sd_deg = 0.272481 * hp_deg

    return {
        "lon": lon,
        "lat": lat,
        "ra": ra,
        "dec": dec,
        "dist_km": dist_km,
        "hp": hp_deg,
        "sd": sd_deg,
    }


def greenwich_apparent_sidereal_time_deg(jd_ut: float, jde: float) -> float:
    T = (jd_ut - 2451545.0) / 36525.0
    gmst = _norm_deg(
        280.46061837
        + 360.98564736629 * (jd_ut - 2451545.0)
        + 0.000387933 * T * T
        - (T ** 3) / 38710000.0
    )
    Te = (jde - 2451545.0) / 36525.0
    omega = 125.04452 - 1934.136261 * Te
    nut_lon = (-17.20 * _sin_d(omega)) / 3600.0
    eps = 23.439291 - 0.0130042 * Te
    return _norm_deg(gmst + nut_lon * _cos_d(eps))


def topocentric_alt_az(ra_deg: float, dec_deg: float, hp_deg: float, jd_ut: float, jde: float, lat: float, lon: float, elev: float) -> Tuple[float, float]:
    gast = greenwich_apparent_sidereal_time_deg(jd_ut, jde)
    lst = _norm_deg(gast + lon)
    H = _norm_deg(lst - ra_deg)
    if H > 180.0:
        H -= 360.0

    u = math.atan(0.99664719 * _tan_d(lat))
    rho_sin_phi = 0.99664719 * math.sin(u) + (elev / 6378140.0) * _sin_d(lat)
    rho_cos_phi = math.cos(u) + (elev / 6378140.0) * _cos_d(lat)

    sin_pi = _sin_d(hp_deg)
    delta_ra = _atan2_d(
        -rho_cos_phi * sin_pi * _sin_d(H),
        _cos_d(dec_deg) - rho_cos_phi * sin_pi * _cos_d(H),
    )
    ra_topo = _norm_deg(ra_deg + delta_ra)
    H_topo = _norm_deg(lst - ra_topo)
    if H_topo > 180.0:
        H_topo -= 360.0

    dec_topo = _atan2_d(
        (_sin_d(dec_deg) - rho_sin_phi * sin_pi) * _cos_d(delta_ra),
        _cos_d(dec_deg) - rho_cos_phi * sin_pi * _cos_d(H),
    )

    sin_h_topo = _sin_d(lat) * _sin_d(dec_topo) + _cos_d(lat) * _cos_d(dec_topo) * _cos_d(H_topo)
    h_topo = _asin_d(sin_h_topo)

    y_az_t = _sin_d(H_topo)
    x_az_t = _cos_d(H_topo) * _sin_d(lat) - _tan_d(dec_topo) * _cos_d(lat)
    az_topo = _norm_deg(_atan2_d(y_az_t, x_az_t) + 180.0)
    return h_topo, az_topo


def atmospheric_refraction_deg(h_deg: float, pressure_mbar: float = 1010.0, temp_c: float = 28.0) -> float:
    if h_deg < -3.0:
        return 0.0
    r_arcmin = 1.0 / _tan_d(h_deg + 7.31 / (h_deg + 4.4))
    r_arcmin += 0.0013515
    pt_factor = (pressure_mbar / 1010.0) * (283.0 / (273.0 + temp_c))
    return (r_arcmin * pt_factor) / 60.0


def find_sunset_jd_ut(obs_date: datetime.datetime, lat: float, lon: float, elev: float, opt: dict) -> float:
    tz_est = lon / 15.0
    jd_0h = gregorian_to_jd(obs_date.year, obs_date.month, float(obs_date.day))
    jd_guess = jd_0h + (18.0 - tz_est) / 24.0

    dt_sec = delta_t_seconds(obs_date.year + (obs_date.month - 0.5) / 12.0)

    target_h = 0.0
    if opt.get("use_sd_sunset", True):
        target_h -= 0.2666
    if opt.get("use_refraction", True):
        target_h -= 0.5667
    if opt.get("use_dip", True) and elev > 0:
        target_h -= 0.0293 * math.sqrt(elev)

    jd_cur = jd_guess
    for _ in range(6):
        jde = jd_cur + dt_sec / 86400.0
        sun = sun_geocentric(jde)
        h_cur, _ = topocentric_alt_az(sun["ra"], sun["dec"], sun["hp"], jd_cur, jde, lat, lon, elev)
        eps_jd = 1.0 / 1440.0
        sun_p = sun_geocentric(jde + eps_jd)
        h_p, _ = topocentric_alt_az(sun_p["ra"], sun_p["dec"], sun_p["hp"], jd_cur + eps_jd, jde + eps_jd, lat, lon, elev)
        dh_djd = (h_p - h_cur) / eps_jd
        if abs(dh_djd) < 1e-6:
            break
        jd_cur = jd_cur - (h_cur - target_h) / dh_djd
    return jd_cur


def _find_conjunction_near_date(obs_date: datetime.datetime, opt: dict) -> Tuple[float, datetime.datetime, float]:
    jd_center = gregorian_to_jd(obs_date.year, obs_date.month, float(obs_date.day) + 0.5)
    dt_sec = delta_t_seconds(obs_date.year + (obs_date.month - 0.5) / 12.0)
    jde = jd_center + dt_sec / 86400.0

    for _ in range(12):
        s = sun_geocentric(jde)
        m = moon_geocentric(jde)
        diff = ((m["lon"] - s["lon"] + 180.0) % 360.0) - 180.0
        if abs(diff) < 1e-7:
            break
        jde -= diff / 12.190749
    jd_ut_conj = jde - dt_sec / 86400.0
    dt_utc_conj = jd_to_datetime_utc(jd_ut_conj)
    return jde, dt_utc_conj, jd_ut_conj


def compute_mooncalc6_point(pt: dict, obs_date: datetime.datetime, jde_conj: float, force_0_mdpl: bool, opt: dict) -> dict:
    elev = 0.0 if force_0_mdpl else float(pt.get("elev", 0.0))
    lat = float(pt["lat"])
    lon = float(pt["lon"])
    tz = int(pt.get("tz", round(lon / 15.0)))

    jd_sunset_ut = find_sunset_jd_ut(obs_date, lat, lon, elev, opt)
    dt_sec = delta_t_seconds(obs_date.year + (obs_date.month - 0.5) / 12.0)
    jde_sunset = jd_sunset_ut + dt_sec / 86400.0

    sun = sun_geocentric(jde_sunset)
    moon = moon_geocentric(jde_sunset)

    h_sun_topo, az_sun_topo = topocentric_alt_az(sun["ra"], sun["dec"], sun["hp"], jd_sunset_ut, jde_sunset, lat, lon, elev)
    h_moon_topo, az_moon_topo = topocentric_alt_az(moon["ra"], moon["dec"], moon["hp"], jd_sunset_ut, jde_sunset, lat, lon, elev)

    refr_m = atmospheric_refraction_deg(h_moon_topo, opt.get("pressure_mbar", 1010.0), opt.get("temp_c", 28.0)) if opt.get("use_refraction", True) else 0.0
    dip_deg = (0.0293 * math.sqrt(elev)) if (opt.get("use_dip", True) and elev > 0) else 0.0

    limb = opt.get("moon_limb", "center")
    limb_corr = 0.0
    if limb == "upper":
        limb_corr = moon["sd"]
    elif limb == "lower":
        limb_corr = -moon["sd"]

    h_moon_app = h_moon_topo + refr_m + dip_deg + limb_corr

    cos_el_geo = _sin_d(sun["dec"]) * _sin_d(moon["dec"]) + _cos_d(sun["dec"]) * _cos_d(moon["dec"]) * _cos_d(moon["ra"] - sun["ra"])
    el_geo = _acos_d(cos_el_geo)

    cos_el_topo = _sin_d(h_sun_topo) * _sin_d(h_moon_topo) + _cos_d(h_sun_topo) * _cos_d(h_moon_topo) * _cos_d(az_moon_topo - az_sun_topo)
    el_topo = _acos_d(cos_el_topo)

    umur_jam = (jde_sunset - jde_conj) * 24.0

    arcv = h_moon_topo - h_sun_topo
    daz = abs(((az_moon_topo - az_sun_topo + 180.0) % 360.0) - 180.0)
    arcl = _acos_d(_cos_d(arcv) * _cos_d(daz))
    sd_arcmin = moon["sd"] * 60.0
    w_arcmin = sd_arcmin * (1.0 - _cos_d(arcl))

    q_val = (arcv - (11.8371 - 6.3226 * w_arcmin + 0.7319 * (w_arcmin ** 2) - 0.1018 * (w_arcmin ** 3))) / 10.0
    v_val = arcv - (7.1651 - 6.3226 * w_arcmin + 0.7319 * (w_arcmin ** 2) - 0.1018 * (w_arcmin ** 3))

    if q_val > 0.216:
        y_zona = "A: Mudah mata telanjang"
    elif q_val > -0.014:
        y_zona = "B: Mata telanjang (cerah)"
    elif q_val > -0.160:
        y_zona = "C: Butuh alat optik dulu"
    elif q_val > -0.232:
        y_zona = "D: Hanya alat optik"
    elif q_val > -0.293:
        y_zona = "E: Tidak terlihat optik"
    else:
        y_zona = "F: Di bawah batas Danjon"

    if v_val >= 5.65:
        o_zona = "A: Mata telanjang"
    elif v_val >= 2.00:
        o_zona = "B: Optik / mata tajam"
    elif v_val >= -0.96:
        o_zona = "C: Alat optik saja"
    else:
        o_zona = "D: Tidak terlihat"

    dt_sunset_utc = jd_to_datetime_utc(jd_sunset_ut)
    dt_sunset_lokal = dt_sunset_utc + datetime.timedelta(hours=tz)
    lag_min = h_moon_app * 4.0 / max(0.3, _cos_d(lat))

    return {
        "Kode": pt["kode"],
        "Markaz_Pesisir": pt["nama"],
        "Zona": pt.get("zona", f"UTC{tz:+d}"),
        "Lintang": round(lat, 4),
        "Bujur": round(lon, 4),
        "Elevasi_m": elev,
        "Ghurub_Lokal": dt_sunset_lokal.strftime("%H:%M:%S"),
        "h_MoonCalc_Deg": round(h_moon_app, 4),
        "h_MoonCalc_DMS": deg_to_dms_str(h_moon_app, signed=True),
        "h_Topo_Deg": round(h_moon_topo, 4),
        "Az_Bulan_Deg": round(az_moon_topo, 3),
        "Az_Matahari_Deg": round(az_sun_topo, 3),
        "El_Geo_Deg": round(el_geo, 4),
        "El_Geo_DMS": deg_to_dms_str(el_geo, signed=False),
        "El_Topo_Deg": round(el_topo, 4),
        "El_Topo_DMS": deg_to_dms_str(el_topo, signed=False),
        "Umur_Hilal_Jam": round(umur_jam, 2),
        "Lag_Menit": round(lag_min, 1),
        "Yallop_q": round(q_val, 3),
        "Yallop_Zona": y_zona,
        "Odeh_V": round(v_val, 3),
        "Odeh_Zona": o_zona,
    }


# ==============================================================================
# 3. GENERATOR KALENDER MULTI-TAHUN (2025 - 2040 M)
# ==============================================================================
def _gregorian_to_approx_hijri(dt: datetime.datetime) -> Tuple[int, int]:
    jd = gregorian_to_jd(dt.year, dt.month, float(dt.day))
    l = int(jd - 1948440 + 10632)
    n = (l - 1) // 10631
    l = l - 10631 * n + 354
    j = ((10985 - l) // 5316) * ((50 * l) // 17719) + (l // 5670) * ((43 * l) // 15238)
    l = l - ((30 - j) // 15) * ((17719 * j) // 50) - (j // 16) * ((15238 * j) // 43) + 29
    m = (24 * l) // 709
    y = 30 * n + j - 30
    return int(y), int(m)


def generate_mooncalc_range(
    start_year: int = 2025,
    end_year: int = 2040,
    force_0_mdpl: bool = True,
    options: dict = None,
) -> Tuple[List[dict], List[dict]]:
    opt = dict(MC6_DEFAULT_OPTIONS)
    if options:
        opt.update(options)

    jd_start = gregorian_to_jd(start_year - 1, 11, 1.0)
    jd_end = gregorian_to_jd(end_year + 1, 2, 28.0)

    conjunctions = []
    jd_scan = jd_start
    while jd_scan <= jd_end:
        dt_probe = jd_to_datetime_utc(jd_scan)
        jde_c, dt_utc_c, jd_ut_c = _find_conjunction_near_date(dt_probe, opt)
        if not conjunctions or abs(jd_ut_c - conjunctions[-1][2]) > 20.0:
            conjunctions.append((jde_c, dt_utc_c, jd_ut_c))
        jd_scan += 29.530588853

    all_records = []
    all_details = []

    for jde_c, dt_utc_c, jd_ut_c in conjunctions:
        dt_wib_c = dt_utc_c + datetime.timedelta(hours=7)
        obs_date = datetime.datetime(dt_wib_c.year, dt_wib_c.month, dt_wib_c.day)

        h_year, h_month = _gregorian_to_approx_hijri(obs_date + datetime.timedelta(days=2))
        bulan_nama = f"{HIJRI_MONTH_NAMES[h_month - 1]} {h_year} H"

        detail_pts = []
        imkan_count = 0
        wujud_count = 0
        max_h_pt = None
        min_h_pt = None

        for pt in MARKAZ_24:
            res = compute_mooncalc6_point(pt, obs_date, jde_c, force_0_mdpl, opt)
            res["Bulan_Kemenag"] = bulan_nama
            res["Tahun_Masehi"] = obs_date.year
            res["Tahun_Hijriah"] = h_year
            detail_pts.append(res)

            if res["Umur_Hilal_Jam"] > 0 and res["h_MoonCalc_Deg"] > 0:
                wujud_count += 1
            if res["Umur_Hilal_Jam"] > 0 and res["h_MoonCalc_Deg"] >= 3.0 and res["El_Geo_Deg"] >= 6.4:
                imkan_count += 1

            if max_h_pt is None or res["h_MoonCalc_Deg"] > max_h_pt["h_MoonCalc_Deg"]:
                max_h_pt = res
            if min_h_pt is None or res["h_MoonCalc_Deg"] < min_h_pt["h_MoonCalc_Deg"]:
                min_h_pt = res

        if imkan_count > 0:
            status_mabims = f"IMKAN RUKYAT ({imkan_count}/24 markaz memenuhi)"
            awal_mabims_dt = obs_date + datetime.timedelta(days=1)
        else:
            status_mabims = "ISTIKMAL (Belum memenuhi IR MABIMS)"
            awal_mabims_dt = obs_date + datetime.timedelta(days=2)

        if wujud_count > 0:
            awal_wh_dt = obs_date + datetime.timedelta(days=1)
            status_wh = f"WUJUD ({wujud_count}/24 markaz)"
        else:
            awal_wh_dt = obs_date + datetime.timedelta(days=2)
            status_wh = "ISTIKMAL WH"

        if (start_year - 1) <= awal_mabims_dt.year <= (end_year + 1):
            all_details.extend(detail_pts)
            all_records.append({
                "Tahun_Masehi": awal_mabims_dt.year,
                "Tahun_Hijriah": h_year,
                "Bulan_Index": h_month,
                "Bulan_Kemenag": bulan_nama,
                "Ijtimak_Hari": HARI_ID[dt_wib_c.weekday()],
                "Ijtimak_Tanggal": format_tanggal_id(dt_wib_c),
                "Ijtimak_Jam": dt_wib_c.strftime("%H:%M:%S WIB"),
                "Tanggal_29": format_tanggal_id(obs_date),
                "Tanggal_29_DT": obs_date,
                "h_Min_DMS": min_h_pt["h_MoonCalc_DMS"],
                "h_Max_DMS": max_h_pt["h_MoonCalc_DMS"],
                "Markaz_Max": max_h_pt["Markaz_Pesisir"],
                "El_Geo_Max": max_h_pt["El_Geo_DMS"],
                "Umur_Max_Jam": max_h_pt["Umur_Hilal_Jam"],
                "Status_MABIMS": status_mabims,
                "Awal_Bulan_Hari": HARI_ID[awal_mabims_dt.weekday()],
                "Awal_Bulan_Tanggal": format_tanggal_id(awal_mabims_dt),
                "Status_WH": status_wh,
                "Awal_WH_Tanggal": format_tanggal_id(awal_wh_dt),
            })

    return all_records, all_details


# ==============================================================================
# 4. PETA VISIBILITAS HILAL (POLIGON / KONTUR ZONA HALUS + GRID EVALUASI)
# ==============================================================================
def _classify_hilal_point_for_map(res: dict, criterion: str):
    h_top = res["h_MoonCalc_Deg"]
    el_g = res["El_Geo_Deg"]
    el_t = res["El_Topo_Deg"]
    q_val = res["Yallop_q"]
    v_val = res["Odeh_V"]
    umur = res["Umur_Hilal_Jam"]

    if criterion.startswith("MABIMS"):
        if umur <= 0 or h_top <= 0:
            return 0, -2.0, "Bulan di bawah ufuk / belum ijtimak"
        if h_top >= 3.0 and el_g >= 6.4:
            return 2, min(h_top, 12.0), "Memenuhi IR MABIMS (Alt ≥ 3° & Elo ≥ 6.4°)"
        return 1, h_top - 3.0, "Wujud belum imkan (0° < h < 3° atau Elo < 6.4°)"
    if criterion.startswith("Wujudul Hilal"):
        if umur > 0 and h_top > 0:
            return 2, min(h_top, 12.0), "Memenuhi Wujudul Hilal (Sudah ijtimak & h > 0°)"
        return 0, h_top, "Bulan di bawah ufuk / belum ijtimak"
    if criterion.startswith("Yallop"):
        if q_val > 0.216:
            return 3, q_val, "Zona A: Mudah terlihat mata telanjang (q > 0.216)"
        if q_val > -0.014:
            return 2, q_val, "Zona B: Terlihat jika langit cerah (q > -0.014)"
        if q_val > -0.232:
            return 1, q_val, "Zona C/D: Memerlukan alat optik (q > -0.232)"
        return 0, q_val, "Zona E/F: Tidak terlihat (q ≤ -0.232)"
    if criterion.startswith("Odeh"):
        if v_val >= 5.65:
            return 3, v_val, "Zona A: Mata telanjang (V ≥ 5.65)"
        if v_val >= 2.00:
            return 2, v_val, "Zona B: Optik / mata tajam (V ≥ 2.00)"
        if v_val >= -0.96:
            return 1, v_val, "Zona C: Alat optik saja (V ≥ -0.96)"
        return 0, v_val, "Zona D: Tidak terlihat (V < -0.96)"
    if umur <= 0 or h_top <= 0:
        return 0, -2.0, "Bulan di bawah ufuk / belum ijtimak"
    if h_top >= 5.0 and el_t >= 8.0:
        return 2, min(h_top, 12.0), "Memenuhi Turki 2016 (h ≥ 5° & El.Topo ≥ 8°)"
    return 1, h_top - 5.0, "Wujud belum memenuhi Turki 2016"


def compute_hilal_visibility_grid(
    obs_date,
    criterion: str = "MABIMS (3° & 6.4°)",
    region: str = "Global (Seluruh Dunia)",
    force_0_mdpl: bool = True,
    options: dict = None,
) -> list:
    obs_date = _ensure_datetime(obs_date)
    opt = dict(MC6_DEFAULT_OPTIONS)
    if options:
        opt.update(options)
    jde_conj, _, _ = _find_conjunction_near_date(obs_date, opt)

    if region == "Global (Seluruh Dunia)":
        lat_min, lat_max, lat_step = -60, 60, 4
        lon_min, lon_max, lon_step = -180, 180, 6
    else:
        lat_min, lat_max, lat_step = -12, 8, 1
        lon_min, lon_max, lon_step = 94, 142, 1.5

    grid_rows = []
    lat_val = float(lat_min)
    while lat_val <= lat_max + 1e-6:
        lon_val = float(lon_min)
        while lon_val <= lon_max + 1e-6:
            tz_h = int(round(lon_val / 15.0))
            pt = {
                "kode": f"G_{lat_val:.1f}_{lon_val:.1f}",
                "nama": f"({lat_val:.1f}°, {lon_val:.1f}°)",
                "lat": lat_val,
                "lon": lon_val,
                "elev": 0.0,
                "tz": tz_h,
            }
            res = compute_mooncalc6_point(pt, obs_date, jde_conj, force_0_mdpl, opt)
            tier, score, status_lbl = _classify_hilal_point_for_map(res, criterion)
            grid_rows.append({
                "Lintang": round(lat_val, 2),
                "Bujur": round(lon_val, 2),
                "h_MoonCalc_Deg": res["h_MoonCalc_Deg"],
                "h_MoonCalc_DMS": res["h_MoonCalc_DMS"],
                "El_Geo_Deg": res["El_Geo_Deg"],
                "El_Topo_Deg": res["El_Topo_Deg"],
                "Umur_Hilal_Jam": res["Umur_Hilal_Jam"],
                "Yallop_q": res["Yallop_q"],
                "Odeh_V": res["Odeh_V"],
                "Tier": tier,
                "Score": round(score, 3),
                "Status_Kriteria": status_lbl,
            })
            lon_val += lon_step
        lat_val += lat_step
    return grid_rows


def compute_hilal_visibility_bands(
    obs_date,
    criterion: str = "MABIMS (3° & 6.4°)",
    region: str = "Global (Seluruh Dunia)",
    force_0_mdpl: bool = True,
    options: dict = None,
) -> dict:
    obs_date = _ensure_datetime(obs_date)
    opt = dict(MC6_DEFAULT_OPTIONS)
    if options:
        opt.update(options)
    jde_conj, _, _ = _find_conjunction_near_date(obs_date, opt)

    if region == "Global (Seluruh Dunia)":
        lat_min, lat_max, lat_step = -60, 60, 2
        lon_min, lon_max, lon_step = -180.0, 180.0, 2.0
    else:
        lat_min, lat_max, lat_step = -12, 8, 1
        lon_min, lon_max, lon_step = 94.0, 142.0, 1.0

    tier_spans = {0: [], 1: [], 2: [], 3: []}
    for lat in range(lat_min, lat_max + 1, lat_step):
        lat_f = float(lat)
        cur_tier = None
        span_start = None
        lon_f = lon_min
        while lon_f <= lon_max + 1e-6:
            tz_h = int(round(lon_f / 15.0))
            pt = {"kode": "B", "nama": "B", "lat": lat_f, "lon": lon_f, "elev": 0.0, "tz": tz_h}
            res = compute_mooncalc6_point(pt, obs_date, jde_conj, force_0_mdpl, opt)
            tier, _, _ = _classify_hilal_point_for_map(res, criterion)
            if cur_tier is None:
                cur_tier = tier
                span_start = lon_f
            elif tier != cur_tier:
                tier_spans[cur_tier].append((lat_f, span_start, lon_f))
                cur_tier = tier
                span_start = lon_f
            lon_f += lon_step
        if cur_tier is not None and span_start is not None:
            tier_spans[cur_tier].append((lat_f, span_start, lon_max))

    half_lat = lat_step / 2.0
    polygons = {0: [], 1: [], 2: [], 3: []}
    for t_id, spans in tier_spans.items():
        if not spans:
            continue
        used = [False] * len(spans)
        for i, (lat_i, s_i, e_i) in enumerate(spans):
            if used[i]:
                continue
            chain = [(lat_i, s_i, e_i)]
            used[i] = True
            cur_lat = lat_i
            for j in range(i + 1, len(spans)):
                if used[j]:
                    continue
                lat_j, s_j, e_j = spans[j]
                if abs((lat_j - cur_lat) - lat_step) < 1e-6 and max(s_j, chain[-1][1]) <= min(e_j, chain[-1][2]):
                    chain.append((lat_j, s_j, e_j))
                    used[j] = True
                    cur_lat = lat_j
            lats_poly, lons_poly = [], []
            for idx_c, (lt, s_lon, e_lon) in enumerate(chain):
                if idx_c == 0:
                    lats_poly.append(max(-85.0, lt - half_lat))
                    lons_poly.append(s_lon)
                lats_poly.append(lt)
                lons_poly.append(s_lon)
                if idx_c == len(chain) - 1:
                    lats_poly.append(min(85.0, lt + half_lat))
                    lons_poly.append(s_lon)
            for idx_c in range(len(chain) - 1, -1, -1):
                lt, s_lon, e_lon = chain[idx_c]
                if idx_c == len(chain) - 1:
                    lats_poly.append(min(85.0, lt + half_lat))
                    lons_poly.append(e_lon)
                lats_poly.append(lt)
                lons_poly.append(e_lon)
                if idx_c == 0:
                    lats_poly.append(max(-85.0, lt - half_lat))
                    lons_poly.append(e_lon)
            lats_poly.append(lats_poly[0])
            lons_poly.append(lons_poly[0])
            polygons[t_id].append({"lats": lats_poly, "lons": lons_poly})

    return polygons


# ==============================================================================
# 5. KATALOG GERHANA MATAHARI & BULAN (MEEUS CH. 54)
# ==============================================================================
def _bessel_eclipse_elements(k: float) -> dict:
    T = k / 1236.85
    jde = (
        2451550.09766
        + 29.530588861 * k
        + 0.00015437 * (T ** 2)
        - 0.000000150 * (T ** 3)
        + 0.00000000073 * (T ** 4)
    )
    M = _norm_deg(2.5534 + 29.10535670 * k - 0.0000014 * (T ** 2))
    Mp = _norm_deg(201.5643 + 385.81693528 * k + 0.0107582 * (T ** 2) + 0.00001238 * (T ** 3))
    F = _norm_deg(160.7108 + 390.67050284 * k - 0.0016118 * (T ** 2) - 0.00000227 * (T ** 3))
    omega = _norm_deg(124.7746 - 1.56375588 * k + 0.0020672 * (T ** 2))
    E = 1.0 - 0.002516 * T - 0.0000074 * (T ** 2)

    F1 = F - 0.02665 * _sin_d(omega)
    A1 = _norm_deg(299.77 + 0.107408 * k - 0.009173 * (T ** 2))

    jde_max = (
        jde
        - 0.4075 * _sin_d(Mp)
        + 0.1721 * E * _sin_d(M)
        + 0.0161 * _sin_d(2 * Mp)
        - 0.0097 * _sin_d(2 * F1)
        + 0.0073 * E * _sin_d(Mp - M)
        - 0.0050 * E * _sin_d(Mp + M)
        - 0.0023 * _sin_d(Mp - 2 * F1)
        + 0.0021 * E * _sin_d(2 * M)
        + 0.0012 * _sin_d(Mp + 2 * F1)
        + 0.0006 * E * _sin_d(2 * Mp + M)
        - 0.0004 * _sin_d(3 * Mp)
        - 0.0003 * E * _sin_d(M + 2 * F1)
        + 0.0003 * _sin_d(A1)
    )

    P = (
        0.2070 * E * _sin_d(M)
        + 0.0024 * E * _sin_d(2 * M)
        - 0.0392 * _sin_d(Mp)
        + 0.0116 * _sin_d(2 * Mp)
        - 0.0073 * E * _sin_d(Mp + M)
        + 0.0067 * E * _sin_d(Mp - M)
        + 0.0118 * _sin_d(2 * F1)
    )
    Q = (
        5.2207
        - 0.0048 * E * _cos_d(M)
        + 0.0020 * E * _cos_d(2 * M)
        - 0.3299 * _cos_d(Mp)
        - 0.0060 * E * _cos_d(Mp + M)
        + 0.0041 * E * _cos_d(Mp - M)
    )
    W = abs(_cos_d(F1))
    gamma = (P * _cos_d(F1) + Q * _sin_d(F1)) * (1.0 - 0.0048 * W)
    u = (
        0.0059
        + 0.0046 * E * _cos_d(M)
        - 0.0182 * _cos_d(Mp)
        + 0.0004 * _cos_d(2 * Mp)
        - 0.0005 * _cos_d(M + Mp)
    )
    return {"jde_max": jde_max, "gamma": gamma, "u": u, "F1": F1}


def generate_eclipses_for_year(year: int) -> List[dict]:
    k_start = math.floor((year - 2000.0) * 12.3685) - 2
    k_end = math.ceil((year + 1.0 - 2000.0) * 12.3685) + 2
    results = []

    for k_int in range(k_start, k_end + 1):
        el_s = _bessel_eclipse_elements(float(k_int))
        abs_g = abs(el_s["gamma"])
        u = el_s["u"]
        if abs_g <= 1.5433 + u:
            dt_sec = delta_t_seconds(year + 0.5)
            jd_ut = el_s["jde_max"] - dt_sec / 86400.0
            dt_wib = jd_to_datetime_utc(jd_ut) + datetime.timedelta(hours=7)
            if dt_wib.year == year:
                if abs_g < 0.9972:
                    if u < 0:
                        jenis = "Gerhana Matahari Total (GMT)"
                    elif u > 0.0047:
                        jenis = "Gerhana Matahari Cincin (GMC)"
                    else:
                        jenis = "Gerhana Matahari Hibrida (GMH)"
                else:
                    jenis = "Gerhana Matahari Sebagian (GMS)"
                mag = max(0.0, (1.5433 + u - abs_g) / (0.5461 + 2 * u))
                results.append({
                    "Tahun": year,
                    "Kategori": "Matahari",
                    "Jenis_Gerhana": jenis,
                    "Hari": HARI_ID[dt_wib.weekday()],
                    "Tanggal": format_tanggal_id(dt_wib),
                    "Puncak_WIB": dt_wib.strftime("%H:%M:%S WIB"),
                    "Gamma": round(el_s["gamma"], 4),
                    "Magnitudo": round(mag, 3),
                })

        el_m = _bessel_eclipse_elements(float(k_int) + 0.5)
        abs_gm = abs(el_m["gamma"])
        um = el_m["u"]
        mag_penumbra = (1.5573 + um - abs_gm) / 0.5450
        mag_umbra = (1.0128 - um - abs_gm) / 0.5450
        if mag_penumbra > 0:
            dt_sec = delta_t_seconds(year + 0.5)
            jd_ut = el_m["jde_max"] - dt_sec / 86400.0
            dt_wib = jd_to_datetime_utc(jd_ut) + datetime.timedelta(hours=7)
            if dt_wib.year == year:
                if mag_umbra >= 1.0:
                    jenis = "Gerhana Bulan Total (GBT)"
                    mag_show = mag_umbra
                elif mag_umbra > 0.0:
                    jenis = "Gerhana Bulan Sebagian (GBS)"
                    mag_show = mag_umbra
                else:
                    jenis = "Gerhana Bulan Penumbra (GBP)"
                    mag_show = mag_penumbra
                results.append({
                    "Tahun": year,
                    "Kategori": "Bulan",
                    "Jenis_Gerhana": jenis,
                    "Hari": HARI_ID[dt_wib.weekday()],
                    "Tanggal": format_tanggal_id(dt_wib),
                    "Puncak_WIB": dt_wib.strftime("%H:%M:%S WIB"),
                    "Gamma": round(el_m["gamma"], 4),
                    "Magnitudo": round(mag_show, 3),
                })

    return results
