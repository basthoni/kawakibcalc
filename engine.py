import io
import math
from datetime import date, datetime, timedelta, timezone
import openpyxl

# ==============================================================================
# 1. DATA REFERENSI 24 TITIK PESISIR EKSTREM INDONESIA (ELEVASI 0 MDPL)
# ==============================================================================
COASTAL_POINTS_0MDPL = [
    {"kode": "ID-01", "nama": "Pantai Lhoknga, Aceh Besar", "prov": "Aceh", "lat": 5.4586, "lon": 95.2422, "elev": 0.0, "tz": 7, "zona": "WIB"},
    {"kode": "ID-02", "nama": "Pantai Ulee Lheue, Banda Aceh", "prov": "Aceh", "lat": 5.5625, "lon": 95.2869, "elev": 0.0, "tz": 7, "zona": "WIB"},
    {"kode": "ID-03", "nama": "Pantai Iboih, Sabang", "prov": "Aceh", "lat": 5.8736, "lon": 95.2572, "elev": 0.0, "tz": 7, "zona": "WIB"},
    {"kode": "ID-04", "nama": "Pantai Air Manis, Padang", "prov": "Sumatera Barat", "lat": -0.9886, "lon": 100.3586, "elev": 0.0, "tz": 7, "zona": "WIB"},
    {"kode": "ID-05", "nama": "Pantai Panjang, Bengkulu", "prov": "Bengkulu", "lat": -3.8167, "lon": 102.2667, "elev": 0.0, "tz": 7, "zona": "WIB"},
    {"kode": "ID-06", "nama": "Pantai Tanjung Lesung, Pandeglang", "prov": "Banten", "lat": -6.4819, "lon": 105.6531, "elev": 0.0, "tz": 7, "zona": "WIB"},
    {"kode": "ID-07", "nama": "Pantai Anyer, Serang", "prov": "Banten", "lat": -6.0711, "lon": 105.8842, "elev": 0.0, "tz": 7, "zona": "WIB"},
    {"kode": "ID-08", "nama": "Pantai Pelabuhan Ratu, Sukabumi", "prov": "Jawa Barat", "lat": -6.9850, "lon": 106.5450, "elev": 0.0, "tz": 7, "zona": "WIB"},
    {"kode": "ID-09", "nama": "Pantai Pangandaran, Pangandaran", "prov": "Jawa Barat", "lat": -7.6961, "lon": 108.6533, "elev": 0.0, "tz": 7, "zona": "WIB"},
    {"kode": "ID-10", "nama": "Pantai Marina / Mangkang, Semarang", "prov": "Jawa Tengah", "lat": -6.9514, "lon": 110.3358, "elev": 0.0, "tz": 7, "zona": "WIB"},
    {"kode": "ID-11", "nama": "Pantai Ujungnegoro, Batang", "prov": "Jawa Tengah", "lat": -6.8936, "lon": 109.7828, "elev": 0.0, "tz": 7, "zona": "WIB"},
    {"kode": "ID-12", "nama": "Pantai Teleng Ria, Pacitan", "prov": "Jawa Timur", "lat": -8.2256, "lon": 111.0844, "elev": 0.0, "tz": 7, "zona": "WIB"},
    {"kode": "ID-13", "nama": "Pantai Boom, Tuban", "prov": "Jawa Timur", "lat": -6.8942, "lon": 112.0636, "elev": 0.0, "tz": 7, "zona": "WIB"},
    {"kode": "ID-14", "nama": "Pantai Plengkung / G-Land, Banyuwangi", "prov": "Jawa Timur", "lat": -8.7244, "lon": 114.3647, "elev": 0.0, "tz": 7, "zona": "WIB"},
    {"kode": "ID-15", "nama": "Pantai Kuta, Badung", "prov": "Bali", "lat": -8.7185, "lon": 115.1686, "elev": 0.0, "tz": 8, "zona": "WITA"},
    {"kode": "ID-16", "nama": "Pantai Ampenan, Mataram", "prov": "Nusa Tenggara Barat", "lat": -8.5736, "lon": 116.0717, "elev": 0.0, "tz": 8, "zona": "WITA"},
    {"kode": "ID-17", "nama": "Pantai Lasiana, Kupang", "prov": "Nusa Tenggara Timur", "lat": -10.1306, "lon": 123.6669, "elev": 0.0, "tz": 8, "zona": "WITA"},
    {"kode": "ID-18", "nama": "Pantai Nembrala, Rote Ndao", "prov": "Nusa Tenggara Timur", "lat": -10.8925, "lon": 122.8386, "elev": 0.0, "tz": 8, "zona": "WITA"},
    {"kode": "ID-19", "nama": "Pantai Losari, Makassar", "prov": "Sulawesi Selatan", "lat": -5.1436, "lon": 119.4075, "elev": 0.0, "tz": 8, "zona": "WITA"},
    {"kode": "ID-20", "nama": "Pantai Amal, Tarakan", "prov": "Kalimantan Utara", "lat": 3.2975, "lon": 117.6331, "elev": 0.0, "tz": 8, "zona": "WITA"},
    {"kode": "ID-21", "nama": "Pantai Malalayang, Manado", "prov": "Sulawesi Utara", "lat": 1.4589, "lon": 124.7881, "elev": 0.0, "tz": 8, "zona": "WITA"},
    {"kode": "ID-22", "nama": "Pulau Miangas, Talaud", "prov": "Sulawesi Utara", "lat": 5.5567, "lon": 126.5833, "elev": 0.0, "tz": 8, "zona": "WITA"},
    {"kode": "ID-23", "nama": "Pantai Natsepa, Ambon", "prov": "Maluku", "lat": -3.6214, "lon": 128.2939, "elev": 0.0, "tz": 9, "zona": "WIT"},
    {"kode": "ID-24", "nama": "Pantai Lampu Satu, Merauke", "prov": "Papua Selatan", "lat": -8.5089, "lon": 140.3769, "elev": 0.0, "tz": 9, "zona": "WIT"},
]

HIJRI_MONTH_NAMES = [
    "Muharram", "Safar", "Rabiul Awal", "Rabiul Akhir",
    "Jumadil Awal", "Jumadil Akhir", "Rajab", "Sya'ban",
    "Ramadhan", "Syawal", "Dzulqa'dah", "Dzulhijjah"
]

KEMENAG_MONTH_NAMES = [
    "Muharam", "Safar", "Rabiulawal", "Rabiulakhir",
    "Jumadilawal", "Jumadilakhir", "Rajab", "Syakban",
    "Ramadhan", "Syawal", "Zulkaidah", "Zulhijah"
]

HARI_ID = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Ahad"]
BULAN_ID = [
    "", "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember"
]

# Jangkar historis awal: 29 Rajab 1445 H = 10 Februari 2024 M
HISTORICAL_SEED = {
    "hijri_month_idx": 6,  # Rajab (0-based)
    "hijri_year": 1445,
    "seed_tgl_29": datetime(2024, 2, 10),
}

# ==============================================================================
# 2. KONSTANTA & INTI ALGORITMA KLASIK MOONCALC 6.0 (DR. MONZUR AHMED, OCT 2001)
# ==============================================================================
MOON_RADIUS_KM = 1737.8
EARTH_RADIUS_KM = 6378.14
SYNODIC_MONTH_DAYS = 29.530589

MC6_DEFAULT_OPTIONS = {
    "criterion": "MABIMS",
    "yallop_time_mode": "BT",
    "topocentric": True,
    "refraction": True,
    "apparent_sunset": True,
    "temperature_c": 25.0,
    "pressure_mb": 1010.0,
    "delta_t_mode": "MC6",
    "delta_t_custom": 69.5,
}

def _ensure_datetime(dt_obj) -> datetime:
    if isinstance(dt_obj, datetime):
        return dt_obj
    if isinstance(dt_obj, date):
        return datetime(dt_obj.year, dt_obj.month, dt_obj.day)
    return datetime.fromisoformat(str(dt_obj))

def d2r(d: float) -> float:
    return d * math.pi / 180.0

def r2d(r: float) -> float:
    return r * 180.0 / math.pi

def norm360(d: float) -> float:
    x = d % 360.0
    return x + 360.0 if x < 0 else x

def norm180(d: float) -> float:
    x = norm360(d)
    return x - 360.0 if x > 180.0 else x

def format_tanggal_id(dt) -> str:
    dt = _ensure_datetime(dt)
    return f"{HARI_ID[dt.weekday()]}, {dt.day:02d} {BULAN_ID[dt.month]} {dt.year}"

def format_tanggal_tanpa_hari(dt) -> str:
    dt = _ensure_datetime(dt)
    return f"{dt.day:02d} {BULAN_ID[dt.month]} {dt.year}"

def format_durasi_jam_menit(hours_val: float) -> str:
    if hours_val <= 0:
        return "-"
    total_sec = int(round(hours_val * 3600))
    h = total_sec // 3600
    m = (total_sec % 3600) // 60
    s = total_sec % 60
    return f"{h:02d}j {m:02d}m {s:02d}d"

def format_lat_lon_str(lat_deg: float, lon_deg: float) -> str:
    ns = "LU" if lat_deg >= 0 else "LS"
    ew = "BT" if lon_deg >= 0 else "BB"
    return f"{abs(lat_deg):.2f}° {ns}, {abs(lon_deg):.2f}° {ew}"

def split_dms(deg_val: float, sec_decimals: int = 2):
    sign = "-" if deg_val < 0 else "+"
    abs_val = abs(deg_val)
    d = int(abs_val)
    rem_m = (abs_val - d) * 60.0
    m = int(rem_m)
    s = round((rem_m - m) * 60.0, sec_decimals)
    if s >= 60.0:
        s -= 60.0
        m += 1
    if m >= 60:
        m -= 60
        d += 1
    if d == 0 and m == 0 and s == 0:
        sign = "+"
    signed_d = -d if (sign == "-" and d > 0) else d
    sign_prefix = "-" if sign == "-" else ""
    dms_str = f"{sign_prefix}{d:02d}° {m:02d}' {s:05.2f}''"
    return sign, signed_d, m, s, dms_str

def format_dms_cells(deg_val: float, with_symbols: bool = False):
    _, signed_d, m, s, _ = split_dms(deg_val, sec_decimals=2)
    if not with_symbols:
        return signed_d, m, round(s, 2)
    sign_str = "-" if deg_val < 0 and signed_d == 0 else ""
    d_str = f"{sign_str}{signed_d:02d}°" if signed_d < 0 else f"{signed_d:02d}°"
    m_str = f"{m:02d}'"
    s_str = f"{s:05.2f}''".replace(".", ",")
    return d_str, m_str, s_str

def gregorian_to_jd(year: int, month: int, day: float) -> float:
    y, m = year, month
    if m <= 2:
        y -= 1
        m += 12
    a = y // 100
    b = 2 - a + (a // 4) if (year > 1582 or (year == 1582 and (month > 10 or (month == 10 and day >= 15)))) else 0
    return math.floor(365.25 * (y + 4716)) + math.floor(30.6001 * (m + 1)) + day + b - 1524.5

def jd_to_gregorian(jd: float):
    jd0 = jd + 0.5
    z = math.floor(jd0)
    f = jd0 - z
    if z < 2299161:
        a = z
    else:
        alpha = math.floor((z - 1867216.25) / 36524.25)
        a = z + 1 + alpha - math.floor(alpha / 4)
    b = a + 1524
    c = math.floor((b - 122.1) / 365.25)
    d = math.floor(365.25 * c)
    e = math.floor((b - d) / 30.6001)
    day = b - d - math.floor(30.6001 * e) + f
    month = e - 1 if e < 14 else e - 13
    year = c - 4716 if month > 2 else c - 4715
    return int(year), int(month), day

def jd_to_datetime(jd: float) -> datetime:
    yr, mo, dy_f = jd_to_gregorian(jd)
    dy = int(dy_f)
    frac = dy_f - dy
    total_sec = round(frac * 86400.0)
    return datetime(yr, mo, dy, tzinfo=timezone.utc) + timedelta(seconds=total_sec)

def delta_t_mooncalc6(year_decimal: float, options: dict = None) -> float:
    if options and options.get("delta_t_mode") == "CUSTOM":
        return float(options.get("delta_t_custom", 69.5))
    table_1990_2001 = {
        1990: 56.86, 1991: 57.57, 1992: 58.31, 1993: 59.12,
        1994: 59.98, 1995: 60.78, 1996: 61.63, 1997: 62.29,
        1998: 62.97, 1999: 63.47, 2000: 63.83, 2001: 64.10,
    }
    yr_int = int(math.floor(year_decimal))
    if 1990 <= yr_int < 2001:
        frac = year_decimal - yr_int
        return table_1990_2001[yr_int] + frac * (table_1990_2001[yr_int + 1] - table_1990_2001[yr_int])
    t = (year_decimal - 2000.0) / 100.0
    if year_decimal >= 2001.0:
        return 64.10 + 68.0 * t + 25.3 * (t ** 2)
    return 102.0 + 102.0 * t + 25.3 * (t ** 2)

def sun_geocentric(jde: float) -> dict:
    T = (jde - 2451545.0) / 36525.0
    L0 = norm360(280.46645 + 36000.76983 * T + 0.0003032 * T * T)
    M = norm360(357.52910 + 35999.05030 * T - 0.0001559 * T * T - 0.00000048 * T * T * T)
    e = 0.016708617 - 0.000042037 * T - 0.0000001236 * T * T
    Mr = d2r(M)
    C = (
        (1.914600 - 0.004817 * T - 0.000014 * T * T) * math.sin(Mr)
        + (0.019993 - 0.000101 * T) * math.sin(2 * Mr)
        + 0.000290 * math.sin(3 * Mr)
    )
    true_lon = norm360(L0 + C)
    nu = norm360(M + C)
    R_au = (1.000001018 * (1.0 - e * e)) / (1.0 + e * math.cos(d2r(nu)))
    omega = norm360(125.04 - 1934.136 * T)
    app_lon = norm360(true_lon - 0.00569 - 0.00478 * math.sin(d2r(omega)))
    eps0 = 23.0 + 26.0 / 60.0 + (21.448 - 46.8150 * T - 0.00059 * T * T + 0.001813 * T * T * T) / 3600.0
    eps = eps0 + 0.00256 * math.cos(d2r(omega))
    lam_r, eps_r = d2r(app_lon), d2r(eps)
    ra = norm360(r2d(math.atan2(math.cos(eps_r) * math.sin(lam_r), math.cos(lam_r))))
    dec = r2d(math.asin(math.sin(eps_r) * math.sin(lam_r)))
    return {
        "lon": app_lon, "ra": ra, "dec": dec, "R_au": R_au,
        "dist_km": R_au * 149597870.0,
        "sd_deg": (959.63 / 3600.0) / R_au,
        "hp_deg": (8.794 / 3600.0) / R_au,
    }

_MOON_LR_TERMS = [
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
    (1, 0, 1, 0, -2348, 6322), (2, -2, 0, 0, 2236, -9884),
    (0, 1, 2, 0, -2120, 5751), (0, 2, 0, 0, -2069, 0),
    (2, -2, -1, 0, 2048, -4950), (2, 0, 1, -2, -1773, 4130),
    (2, 0, 0, 2, -1595, 0), (4, -1, -1, 0, 1215, -3958),
    (0, 0, 2, 2, -1110, 0), (3, 0, -1, 0, -892, 3258),
]

_MOON_B_TERMS = [
    (0, 0, 0, 1, 5128122), (0, 0, 1, 1, 280602), (0, 0, 1, -1, 277693),
    (2, 0, 0, -1, 173237), (2, 0, -1, 1, 55413), (2, 0, -1, -1, 46271),
    (2, 0, 0, 1, 32573), (0, 0, 2, 1, 17198), (2, 0, 1, -1, 9266),
    (0, 0, 2, -1, 8822), (2, -1, 0, -1, 8216), (2, 0, -2, -1, 4324),
    (2, 0, 1, 1, 4200), (2, 1, 0, -1, -3359), (2, -1, -1, 1, 2463),
    (2, -1, 0, 1, 2211), (2, -1, -1, -1, 2065), (0, 1, -1, -1, -1870),
    (4, 0, -1, -1, 1828), (0, 1, 0, 1, -1794),
]

def moon_geocentric(jde: float) -> dict:
    T = (jde - 2451545.0) / 36525.0
    T2, T3, T4 = T * T, T ** 3, T ** 4
    Lp = norm360(218.3164591 + 481267.88134236 * T - 0.0013268 * T2 + T3 / 538841.0 - T4 / 65194000.0)
    D = norm360(297.8502042 + 445267.1115168 * T - 0.0016300 * T2 + T3 / 545868.0 - T4 / 113065000.0)
    M = norm360(357.5291092 + 35999.0502909 * T - 0.0001536 * T2 + T3 / 24490000.0)
    Mp = norm360(134.9634114 + 477198.8676313 * T + 0.0089970 * T2 + T3 / 69699.0 - T4 / 14712000.0)
    F = norm360(93.2720993 + 483202.0175273 * T - 0.0034029 * T2 - T3 / 3526000.0 + T4 / 863310000.0)
    A1, A2, A3 = norm360(119.75 + 131.849 * T), norm360(53.09 + 479264.290 * T), norm360(313.45 + 481266.484 * T)
    E = 1.0 - 0.002516 * T - 0.0000074 * T2

    sum_l, sum_r = 0.0, 0.0
    for d, m, mp, f, cl, cr in _MOON_LR_TERMS:
        arg = d2r(d * D + m * M + mp * Mp + f * F)
        ef = 1.0 if abs(m) == 0 else (E if abs(m) == 1 else E * E)
        sum_l += cl * ef * math.sin(arg)
        sum_r += cr * ef * math.cos(arg)
    sum_l += 3958 * math.sin(d2r(A1)) + 1962 * math.sin(d2r(Lp - F)) + 318 * math.sin(d2r(A2))

    sum_b = 0.0
    for d, m, mp, f, cb in _MOON_B_TERMS:
        arg = d2r(d * D + m * M + mp * Mp + f * F)
        ef = 1.0 if abs(m) == 0 else (E if abs(m) == 1 else E * E)
        sum_b += cb * ef * math.sin(arg)
    sum_b += (
        -2235 * math.sin(d2r(Lp)) + 382 * math.sin(d2r(A3)) + 175 * math.sin(d2r(A1 - F))
        + 175 * math.sin(d2r(A1 + F)) + 127 * math.sin(d2r(Lp - Mp)) - 115 * math.sin(d2r(Lp + Mp))
    )

    omega = norm360(125.04452 - 1934.136261 * T)
    dpsi = (-17.20 * math.sin(d2r(omega)) - 1.32 * math.sin(d2r(2 * norm360(280.4665 + 36000.7698 * T)))) / 3600.0
    deps = (9.20 * math.cos(d2r(omega)) + 0.57 * math.cos(d2r(2 * norm360(280.4665 + 36000.7698 * T)))) / 3600.0
    lam = norm360(Lp + sum_l / 1e6 + dpsi)
    beta = sum_b / 1e6
    dist_km = 385000.56 + sum_r / 1000.0

    eps0 = 23.0 + 26.0 / 60.0 + (21.448 - 46.8150 * T - 0.00059 * T * T + 0.001813 * T3) / 3600.0
    eps = eps0 + deps
    lam_r, beta_r, eps_r = d2r(lam), d2r(beta), d2r(eps)
    ra = norm360(r2d(math.atan2(math.sin(lam_r) * math.cos(eps_r) - math.tan(beta_r) * math.sin(eps_r), math.cos(lam_r))))
    dec = r2d(math.asin(math.sin(beta_r) * math.cos(eps_r) + math.cos(beta_r) * math.sin(eps_r) * math.sin(lam_r)))
    return {
        "lon": lam, "lat": beta, "ra": ra, "dec": dec, "dist_km": dist_km,
        "hp_deg": r2d(math.asin(EARTH_RADIUS_KM / dist_km)),
        "sd_deg": r2d(math.asin(MOON_RADIUS_KM / dist_km)),
    }

def greenwich_apparent_sidereal_time(jd_ut: float) -> float:
    T = (jd_ut - 2451545.0) / 36525.0
    gmst = norm360(280.46061837 + 360.98564736629 * (jd_ut - 2451545.0) + 0.000387933 * T * T - (T ** 3) / 38710000.0)
    omega = norm360(125.04452 - 1934.136261 * T)
    dpsi = (-17.20 * math.sin(d2r(omega))) / 3600.0
    eps = 23.439291 - 0.0130042 * T
    return norm360(gmst + dpsi * math.cos(d2r(eps)))

def refraction_bennett(alt_deg: float, pressure_mb: float = 1010.0, temp_c: float = 25.0) -> float:
    if alt_deg < -2.0:
        return 0.0
    h = max(alt_deg, -1.0)
    r_arcmin = 1.0 / math.tan(d2r(h + 7.31 / (h + 4.4)))
    r_arcmin *= (pressure_mb / 1010.0) * (283.0 / (273.0 + temp_c))
    return r_arcmin / 60.0

def equ_to_horiz_topo(
    ra_deg: float, dec_deg: float, hp_deg: float, sd_deg: float,
    jd_ut: float, lat_deg: float, lon_deg: float, elev_m: float = 0.0,
    topocentric: bool = True, refraction: bool = True,
    temp_c: float = 25.0, pressure_mb: float = 1010.0,
) -> dict:
    gast = greenwich_apparent_sidereal_time(jd_ut)
    H = norm180(gast + lon_deg - ra_deg)
    lat_r, dec_r, H_r = d2r(lat_deg), d2r(dec_deg), d2r(H)

    if topocentric:
        f_flat = 1.0 / 298.257
        u = math.atan((1.0 - f_flat) * math.tan(lat_r))
        rho_sin_phi = (1.0 - f_flat) * math.sin(u) + (elev_m / 6378140.0) * math.sin(lat_r)
        rho_cos_phi = math.cos(u) + (elev_m / 6378140.0) * math.cos(lat_r)
        sin_pi = math.sin(d2r(hp_deg))
        denom = math.cos(dec_r) - rho_cos_phi * sin_pi * math.cos(H_r)
        d_ra = math.atan2(-rho_cos_phi * sin_pi * math.sin(H_r), denom)
        ra_topo = norm360(ra_deg + r2d(d_ra))
        H_topo_r = H_r - d_ra
        dec_topo_r = math.atan2((math.sin(dec_r) - rho_sin_phi * sin_pi) * math.cos(d_ra), denom)
        dec_topo = r2d(dec_topo_r)
        sin_h_geo = math.sin(lat_r) * math.sin(dec_r) + math.cos(lat_r) * math.cos(dec_r) * math.cos(H_r)
        sd_out = sd_deg * (1.0 + sin_h_geo * sin_pi)
    else:
        ra_topo, dec_topo, H_topo_r, dec_topo_r, sd_out = ra_deg, dec_deg, H_r, dec_r, sd_deg

    sin_alt = math.sin(lat_r) * math.sin(dec_topo_r) + math.cos(lat_r) * math.cos(dec_topo_r) * math.cos(H_topo_r)
    alt_unrefracted = r2d(math.asin(max(-1.0, min(1.0, sin_alt))))
    azi = norm360(r2d(math.atan2(
        math.sin(H_topo_r),
        math.cos(H_topo_r) * math.sin(lat_r) - math.tan(dec_topo_r) * math.cos(lat_r),
    )) + 180.0)
    alt_final = alt_unrefracted + (refraction_bennett(alt_unrefracted, pressure_mb, temp_c) if refraction else 0.0)
    return {
        "alt": alt_final, "alt_unrefracted": alt_unrefracted, "azi": azi,
        "ra": ra_topo, "dec": dec_topo, "sd_deg": sd_out,
        "lower_limb_alt": alt_final - sd_out,
    }

def find_conjunction_jde(jde_approx: float) -> float:
    jde = jde_approx
    for _ in range(15):
        s, m = sun_geocentric(jde), moon_geocentric(jde)
        diff = norm180(m["lon"] - s["lon"])
        if abs(diff) < 1e-8:
            break
        jde -= diff / 12.190749
    return jde

def _find_conjunction_near_date(dt_ref, options: dict = None):
    dt_ref = _ensure_datetime(dt_ref)
    jd_noon = gregorian_to_jd(dt_ref.year, dt_ref.month, dt_ref.day + 0.5)
    k_est = round((jd_noon - 2451550.09765) / SYNODIC_MONTH_DAYS)
    jde_conj = find_conjunction_jde(2451550.09765 + SYNODIC_MONTH_DAYS * k_est)
    if jde_conj > jd_noon + 14.0:
        jde_conj = find_conjunction_jde(2451550.09765 + SYNODIC_MONTH_DAYS * (k_est - 1))
    elif jde_conj < jd_noon - 14.0:
        jde_conj = find_conjunction_jde(2451550.09765 + SYNODIC_MONTH_DAYS * (k_est + 1))
    dt_sec = delta_t_mooncalc6(dt_ref.year + (dt_ref.month - 0.5) / 12.0, options)
    jd_conj_ut = jde_conj - dt_sec / 86400.0
    dt_conj_wib = jd_to_datetime(jd_conj_ut) + timedelta(hours=7)
    return jde_conj, jd_conj_ut, dt_conj_wib

def find_sunset_jd_ut(year, month, day, lat_deg, lon_deg, tz_hours, elev_m=0.0,
                      apparent=True, topocentric=True, temp_c=25.0, pressure_mb=1010.0, options=None) -> float:
    jd_min = gregorian_to_jd(year, month, day + (15.0 - tz_hours) / 24.0)
    jd_max = gregorian_to_jd(year, month, day + (21.0 - tz_hours) / 24.0)
    jd_ut = gregorian_to_jd(year, month, day + (18.0 - tz_hours) / 24.0)
    dt_sec = delta_t_mooncalc6(year + (month - 0.5) / 12.0, options)
    for _ in range(20):
        jde = jd_ut + dt_sec / 86400.0
        s = sun_geocentric(jde)
        if apparent:
            dip = 0.0321 * math.sqrt(max(0.0, elev_m))
            h_target = -(s["sd_deg"] + (34.0 / 60.0) * (pressure_mb / 1010.0) * (283.0 / (273.0 + temp_c)) + dip)
            hz = equ_to_horiz_topo(s["ra"], s["dec"], s["hp_deg"], s["sd_deg"], jd_ut, lat_deg, lon_deg, elev_m, topocentric, False)
            err = hz["alt_unrefracted"] - h_target
        else:
            hz = equ_to_horiz_topo(s["ra"], s["dec"], s["hp_deg"], s["sd_deg"], jd_ut, lat_deg, lon_deg, elev_m, False, False)
            err = hz["alt_unrefracted"]
        if abs(err) < 1e-6:
            break
        gast_now = greenwich_apparent_sidereal_time(jd_ut)
        H_now = d2r(norm180(gast_now + lon_deg - s["ra"]))
        dh_djd = -360.9856 * math.cos(d2r(lat_deg)) * math.cos(d2r(s["dec"])) * math.sin(H_now)
        step = err / (dh_djd if abs(dh_djd) >= 60.0 else -250.0)
        jd_ut = max(jd_min, min(jd_max, jd_ut - step))
    return jd_ut

def find_moonset_jd_ut(jd_sunset_ut, lat_deg, lon_deg, elev_m=0.0,
                       apparent=True, topocentric=True, temp_c=25.0, pressure_mb=1010.0, options=None) -> float:
    yr, mo, _ = jd_to_gregorian(jd_sunset_ut)
    dt_sec = delta_t_mooncalc6(yr + (mo - 0.5) / 12.0, options)
    jd_min = jd_sunset_ut - 0.25
    jd_max = jd_sunset_ut + 0.25
    jd_ut = jd_sunset_ut
    for _ in range(20):
        jde = jd_ut + dt_sec / 86400.0
        m = moon_geocentric(jde)
        hz = equ_to_horiz_topo(m["ra"], m["dec"], m["hp_deg"], m["sd_deg"], jd_ut, lat_deg, lon_deg, elev_m, topocentric, False)
        if apparent:
            dip = 0.0321 * math.sqrt(max(0.0, elev_m))
            h_target = -(hz["sd_deg"] + (34.0 / 60.0) * (pressure_mb / 1010.0) * (283.0 / (273.0 + temp_c)) + dip)
        else:
            h_target = 0.0
        err = hz["alt_unrefracted"] - h_target
        if abs(err) < 1e-6:
            break
        gast_now = greenwich_apparent_sidereal_time(jd_ut)
        H_now = d2r(norm180(gast_now + lon_deg - m["ra"]))
        dh_djd = -347.8 * math.cos(d2r(lat_deg)) * math.cos(d2r(m["dec"])) * math.sin(H_now)
        step = err / (dh_djd if abs(dh_djd) >= 60.0 else -250.0)
        jd_ut = max(jd_min, min(jd_max, jd_ut - step))
    return jd_ut

def angular_separation(ra1, dec1, ra2, dec2) -> float:
    d1, d2 = d2r(dec1), d2r(dec2)
    cos_d = math.sin(d1) * math.sin(d2) + math.cos(d1) * math.cos(d2) * math.cos(d2r(ra1 - ra2))
    return r2d(math.acos(max(-1.0, min(1.0, cos_d))))

def evaluate_yallop_q(arcv_yallop: float, width_arcmin: float) -> dict:
    w = width_arcmin
    q = (arcv_yallop - (11.8371 - 6.3226 * w + 0.7319 * (w ** 2) - 0.1018 * (w ** 3))) / 10.0
    if q > 0.216:
        return {"q": q, "zone": "A", "visible": True, "label": "A: Easily visible"}
    if q > -0.014:
        return {"q": q, "zone": "B", "visible": True, "label": "B: Visible (perfect sky)"}
    if q > -0.160:
        return {"q": q, "zone": "C", "visible": False, "label": "C: Optical aid needed"}
    if q > -0.232:
        return {"q": q, "zone": "D", "visible": False, "label": "D: Optical aid only"}
    if q > -0.293:
        return {"q": q, "zone": "E", "visible": False, "label": "E: Not visible"}
    return {"q": q, "zone": "F", "visible": False, "label": "F: Outside Danjon limit"}

def evaluate_odeh_v(arcv_topo: float, width_arcmin: float) -> dict:
    w = width_arcmin
    v = arcv_topo - (7.1651 - 6.3226 * w + 0.7319 * (w ** 2) - 0.1018 * (w ** 3))
    if v >= 5.65:
        return {"v": v, "zone": "A", "visible": True, "label": "A: Mata telanjang"}
    if v >= 2.00:
        return {"v": v, "zone": "B", "visible": True, "label": "B: Optik / mata tajam"}
    if v >= -0.96:
        return {"v": v, "zone": "C", "visible": False, "label": "C: Alat optik saja"}
    return {"v": v, "zone": "D", "visible": False, "label": "D: Tidak terlihat"}

def compute_mooncalc6_point(pt: dict, obs_date, jde_conj: float = None,
                            force_0_mdpl: bool = True, options: dict = None) -> dict:
    obs_date = _ensure_datetime(obs_date)
    opt = dict(MC6_DEFAULT_OPTIONS)
    if options:
        opt.update(options)
    if jde_conj is None:
        jde_conj, _, _ = _find_conjunction_near_date(obs_date, opt)
    elev = 0.0 if force_0_mdpl else float(pt.get("elev", 0.0))
    tz_h = int(pt.get("tz", round(pt["lon"] / 15.0)))
    zona = pt.get("zona", {7: "WIB", 8: "WITA", 9: "WIT"}.get(tz_h, f"UTC{tz_h:+d}"))

    jd_ss = find_sunset_jd_ut(
        obs_date.year, obs_date.month, obs_date.day, pt["lat"], pt["lon"], tz_h, elev,
        apparent=opt["apparent_sunset"], topocentric=opt["topocentric"],
        temp_c=opt["temperature_c"], pressure_mb=opt["pressure_mb"], options=opt,
    )
    jd_ms = find_moonset_jd_ut(
        jd_ss, pt["lat"], pt["lon"], elev,
        apparent=opt["apparent_sunset"], topocentric=opt["topocentric"],
        temp_c=opt["temperature_c"], pressure_mb=opt["pressure_mb"], options=opt,
    )
    lag_min = (jd_ms - jd_ss) * 1440.0 if jd_ms else 0.0
    jd_bt = jd_ss + (4.0 / 9.0) * (lag_min / 1440.0) if lag_min > 0 else jd_ss

    dt_sec = delta_t_mooncalc6(obs_date.year + (obs_date.month - 0.5) / 12.0, opt)
    jd_conj_ut = jde_conj - dt_sec / 86400.0
    jde_ss = jd_ss + dt_sec / 86400.0

    s_geo = sun_geocentric(jde_ss)
    m_geo = moon_geocentric(jde_ss)
    s_hz = equ_to_horiz_topo(
        s_geo["ra"], s_geo["dec"], s_geo["hp_deg"], s_geo["sd_deg"],
        jd_ss, pt["lat"], pt["lon"], elev, opt["topocentric"], opt["refraction"],
        opt["temperature_c"], opt["pressure_mb"],
    )
    m_hz = equ_to_horiz_topo(
        m_geo["ra"], m_geo["dec"], m_geo["hp_deg"], m_geo["sd_deg"],
        jd_ss, pt["lat"], pt["lon"], elev, opt["topocentric"], opt["refraction"],
        opt["temperature_c"], opt["pressure_mb"],
    )

    jde_bt = jd_bt + dt_sec / 86400.0
    s_bt, m_bt = sun_geocentric(jde_bt), moon_geocentric(jde_bt)
    s_g_bt = equ_to_horiz_topo(s_bt["ra"], s_bt["dec"], s_bt["hp_deg"], s_bt["sd_deg"], jd_bt, pt["lat"], pt["lon"], 0.0, False, False)
    m_g_bt = equ_to_horiz_topo(m_bt["ra"], m_bt["dec"], m_bt["hp_deg"], m_bt["sd_deg"], jd_bt, pt["lat"], pt["lon"], 0.0, False, False)
    arcv_bt = m_g_bt["alt_unrefracted"] - s_g_bt["alt_unrefracted"]

    arcv_topo = m_hz["alt_unrefracted"] - s_hz["alt_unrefracted"]
    elong_geo = angular_separation(m_geo["ra"], m_geo["dec"], s_geo["ra"], s_geo["dec"])
    elong_topo = angular_separation(m_hz["ra"], m_hz["dec"], s_hz["ra"], s_hz["dec"])
    width_arcmin = (m_hz["sd_deg"] * 60.0) * (1.0 - math.cos(d2r(elong_topo)))
    yallop = evaluate_yallop_q(arcv_bt, width_arcmin)
    odeh = evaluate_odeh_v(arcv_topo, width_arcmin)

    after_ijtimak = jd_ss > jd_conj_ut
    mabims_ok = after_ijtimak and (m_hz["alt"] >= 3.0) and (elong_geo >= 6.4)
    wujud_ok = after_ijtimak and (m_hz["alt"] > 0.0)
    dt_ss_loc = jd_to_datetime(jd_ss) + timedelta(hours=tz_h)

    _, _, _, _, hm_dms = split_dms(m_hz["alt"])
    _, _, _, _, eg_dms = split_dms(elong_geo)
    _, _, _, _, et_dms = split_dms(elong_topo)

    return {
        "Kode": pt.get("kode", "CUSTOM"),
        "Markaz_Pesisir": pt["nama"],
        "Provinsi": pt.get("prov", "-"),
        "Lintang": pt["lat"],
        "Bujur": pt["lon"],
        "Zona": zona,
        "Ghurub_Lokal": dt_ss_loc.strftime("%H:%M:%S"),
        "h_MoonCalc_Deg": round(m_hz["alt"], 4),
        "h_MoonCalc_DMS": hm_dms,
        "h_Lower_Deg": round(m_hz["lower_limb_alt"], 4),
        "El_Geo_Deg": round(elong_geo, 4),
        "El_Geo_DMS": eg_dms,
        "El_Topo_Deg": round(elong_topo, 4),
        "El_Topo_DMS": et_dms,
        "Umur_Hilal_Jam": round((jd_ss - jd_conj_ut) * 24.0, 2),
        "Lag_Menit": round(lag_min, 1),
        "Yallop_q": round(yallop["q"], 3),
        "Yallop_Zona": yallop["label"],
        "Odeh_V": round(odeh["v"], 3),
        "Odeh_Zona": odeh["label"],
        "Status_Wujud": "WUJUD" if wujud_ok else "BELUM WUJUD",
        "Status_MABIMS": "MEMENUHI" if mabims_ok else "BELUM MEMENUHI",
    }

# ==============================================================================
# 3. REKAP BERANTAI MULTI-TAHUN MOONCALC 6.0 (2024–2042 M / 1445–1464 H)
# ==============================================================================
def generate_mooncalc_range(
    start_masehi_year: int = 2025,
    end_masehi_year: int = 2035,
    points_list: list = None,
    force_0_mdpl: bool = True,
    options: dict = None,
    with_dms_symbols: bool = False,
):
    if points_list is None:
        points_list = COASTAL_POINTS_0MDPL

    curr_idx = HISTORICAL_SEED["hijri_month_idx"]
    curr_year = HISTORICAL_SEED["hijri_year"]
    curr_tgl_29 = HISTORICAL_SEED["seed_tgl_29"]

    all_records = []
    all_details = []

    max_iterations = (end_masehi_year - 2024 + 2) * 13
    for _ in range(max_iterations):
        jde_conj, jd_conj_ut, dt_conj_wib = _find_conjunction_near_date(curr_tgl_29, options)

        next_idx = (curr_idx + 1) % 12
        next_year = curr_year + (1 if next_idx == 0 else 0)
        next_m_kemenag = KEMENAG_MONTH_NAMES[next_idx]
        target_bulan = f"{next_m_kemenag} {next_year} H"

        need_compute = (start_masehi_year - 1) <= curr_tgl_29.year <= (end_masehi_year + 1)

        if need_compute:
            month_pts = []
            for pt in points_list:
                row_pt = compute_mooncalc6_point(pt, curr_tgl_29, jde_conj, force_0_mdpl, options)
                row_pt["Bulan_Kemenag"] = target_bulan
                row_pt["Hijri_Year"] = next_year
                row_pt["Hijri_Month_Idx"] = next_idx
                row_pt["Tanggal_29"] = format_tanggal_id(curr_tgl_29)
                month_pts.append(row_pt)

            any_mabims = any(r["Status_MABIMS"] == "MEMENUHI" for r in month_pts)
            tgl_1_next = curr_tgl_29 + timedelta(days=(1 if any_mabims else 2))

            low_pt = min(month_pts, key=lambda r: r["h_MoonCalc_Deg"])
            high_pt = max(month_pts, key=lambda r: r["h_MoonCalc_Deg"])

            ijtimak_hari = HARI_ID[dt_conj_wib.weekday()]
            ijtimak_tgl = format_tanggal_tanpa_hari(dt_conj_wib)
            ijtimak_jam = dt_conj_wib.strftime("%H:%M:%S WIB")
            tgl_29_str = format_tanggal_tanpa_hari(curr_tgl_29)
            awal_hari = HARI_ID[tgl_1_next.weekday()]
            awal_tgl = format_tanggal_tanpa_hari(tgl_1_next)

            lh = format_dms_cells(low_pt["h_MoonCalc_Deg"], with_dms_symbols)
            leg = format_dms_cells(low_pt["El_Geo_Deg"], with_dms_symbols)
            let = format_dms_cells(low_pt["El_Topo_Deg"], with_dms_symbols)

            hh = format_dms_cells(high_pt["h_MoonCalc_Deg"], with_dms_symbols)
            heg = format_dms_cells(high_pt["El_Geo_Deg"], with_dms_symbols)
            het = format_dms_cells(high_pt["El_Topo_Deg"], with_dms_symbols)

            cells_21 = [
                "Moon Calc", ijtimak_hari, ijtimak_tgl, ijtimak_jam, tgl_29_str,
                low_pt["Markaz_Pesisir"], *lh, *leg,
                high_pt["Markaz_Pesisir"], *hh, *heg,
                awal_hari, awal_tgl,
            ]
            cells_26 = [
                "Moon Calc", ijtimak_hari, ijtimak_tgl, ijtimak_jam,
                low_pt["Markaz_Pesisir"], *lh, *let, *leg,
                high_pt["Markaz_Pesisir"], *hh, *het, *heg,
                awal_hari, awal_tgl,
            ]

            rec = {
                "Bulan_Kemenag": target_bulan,
                "Hijri_Year": next_year,
                "Hijri_Month_Idx": next_idx,
                "Hijri_Month_Name": next_m_kemenag,
                "Masehi_Year": tgl_1_next.year,
                "Tanggal_29_DT": curr_tgl_29,
                "Awal_Bulan_DT": tgl_1_next,
                "Ijtimak_Hari": ijtimak_hari,
                "Ijtimak_Tanggal": ijtimak_tgl,
                "Ijtimak_Jam": ijtimak_jam,
                "Tanggal_29": tgl_29_str,
                "Terendah_Lokasi": low_pt["Markaz_Pesisir"],
                "Terendah_Tinggi_DMS": low_pt["h_MoonCalc_DMS"],
                "Terendah_ElGeo_DMS": low_pt["El_Geo_DMS"],
                "Terendah_ElTopo_DMS": low_pt["El_Topo_DMS"],
                "Tertinggi_Lokasi": high_pt["Markaz_Pesisir"],
                "Tertinggi_Tinggi_DMS": high_pt["h_MoonCalc_DMS"],
                "Tertinggi_ElGeo_DMS": high_pt["El_Geo_DMS"],
                "Tertinggi_ElTopo_DMS": high_pt["El_Topo_DMS"],
                "Awal_Bulan_Hari": awal_hari,
                "Awal_Bulan_Tanggal": awal_tgl,
                "Status_MABIMS": "IMKAN RUKYAT" if any_mabims else "ISTIKMAL (30 Hari)",
                "Cells_21": cells_21,
                "TSV_21_From_C": "\t".join(str(x) for x in cells_21),
                "TSV_21_From_D": "\t".join(str(x) for x in cells_21[1:]),
                "Cells_26": cells_26,
                "TSV_26_From_C": "\t".join(str(x) for x in cells_26),
                "TSV_26_From_D": "\t".join(str(x) for x in cells_26[1:]),
            }
            all_records.append(rec)
            all_details.extend(month_pts)
        else:
            mid_pt = points_list[9] if len(points_list) > 9 else points_list[0]
            low_pt = points_list[0]
            high_pt = points_list[-1]
            any_mabims = False
            for pt_chk in (low_pt, mid_pt, high_pt):
                r_chk = compute_mooncalc6_point(pt_chk, curr_tgl_29, jde_conj, force_0_mdpl, options)
                if r_chk["Status_MABIMS"] == "MEMENUHI":
                    any_mabims = True
                    break
            tgl_1_next = curr_tgl_29 + timedelta(days=(1 if any_mabims else 2))

        curr_tgl_29 = tgl_1_next + timedelta(days=28)
        curr_idx = next_idx
        curr_year = next_year

        if curr_tgl_29.year > end_masehi_year + 1:
            break

    return all_records, all_details

def generate_mooncalc_kemenag_all(
    points_list: list = None,
    force_0_mdpl: bool = True,
    options: dict = None,
    with_dms_symbols: bool = False,
):
    recs, dets = generate_mooncalc_range(2027, 2028, points_list, force_0_mdpl, options, with_dms_symbols)
    rows_1448 = [r for r in recs if r["Hijri_Year"] == 1448 and r["Hijri_Month_Idx"] in (8, 9, 11)]
    rows_2028 = [r for r in recs if r["Masehi_Year"] == 2028]
    return rows_1448, rows_2028, dets

# ==============================================================================
# 4. PETA VISIBILITAS HILAL GLOBAL / INDONESIA BERDASARKAN KRITERIA PILIHAN
# ==============================================================================
def compute_hilal_visibility_grid(
    obs_date,
    criterion: str = "MABIMS (3° & 6.4°)",
    region: str = "Indonesia & Asia Tenggara",
    force_0_mdpl: bool = True,
    options: dict = None,
) -> list:
    obs_date = _ensure_datetime(obs_date)
    opt = dict(MC6_DEFAULT_OPTIONS)
    if options:
        opt.update(options)
    jde_conj, jd_conj_ut, _ = _find_conjunction_near_date(obs_date, opt)

    if region == "Global (Seluruh Dunia)":
        lat_min, lat_max, lat_step = -60, 60, 10
        lon_min, lon_max, lon_step = -180, 180, 15
    else:
        lat_min, lat_max, lat_step = -12, 8, 2
        lon_min, lon_max, lon_step = 94, 142, 3

    grid_rows = []
    for lat in range(lat_min, lat_max + 1, lat_step):
        for lon in range(lon_min, lon_max + 1, lon_step):
            tz_h = int(round(lon / 15.0))
            pt = {"kode": f"G_{lat}_{lon}", "nama": f"({lat}°, {lon}°)", "lat": float(lat), "lon": float(lon), "elev": 0.0, "tz": tz_h}
            res = compute_mooncalc6_point(pt, obs_date, jde_conj, force_0_mdpl, opt)

            h_top = res["h_MoonCalc_Deg"]
            el_g = res["El_Geo_Deg"]
            el_t = res["El_Topo_Deg"]
            q_val = res["Yallop_q"]
            v_val = res["Odeh_V"]
            umur = res["Umur_Hilal_Jam"]

            if criterion.startswith("MABIMS"):
                if umur <= 0 or h_top <= 0:
                    tier, score, status_lbl = 0, -2.0, "0 - Istikmal (Di Bawah Ufuk / Sebelum Ijtimak)"
                elif h_top >= 3.0 and el_g >= 6.4:
                    tier, score, status_lbl = 2, min(h_top, 12.0), "2 - Memenuhi MABIMS (Tinggi ≥ 3° & Elongasi ≥ 6,4°)"
                else:
                    tier, score, status_lbl = 1, h_top - 3.0, "1 - Wujud Belum Imkan (0° < h < 3° atau El < 6,4°)"
            elif criterion.startswith("Wujudul Hilal"):
                if umur > 0 and h_top > 0:
                    tier, score, status_lbl = 2, min(h_top, 12.0), "2 - Wujudul Hilal (Sudah Ijtimak & h > 0°)"
                else:
                    tier, score, status_lbl = 0, h_top, "0 - Belum Wujud (h ≤ 0° atau Sebelum Ijtimak)"
            elif criterion.startswith("Yallop"):
                if q_val > 0.216:
                    tier, score, status_lbl = 3, q_val, "3 - Zona A (Mudah Terlihat Mata Telanjang)"
                elif q_val > -0.014:
                    tier, score, status_lbl = 2, q_val, "2 - Zona B (Terlihat Jika Langit Cerah)"
                elif q_val > -0.232:
                    tier, score, status_lbl = 1, q_val, "1 - Zona C/D (Perlu Alat Optik)"
                else:
                    tier, score, status_lbl = 0, q_val, "0 - Zona E/F (Tidak Terlihat)"
            elif criterion.startswith("Odeh"):
                if v_val >= 5.65:
                    tier, score, status_lbl = 3, v_val, "3 - Zona A (Mata Telanjang)"
                elif v_val >= 2.00:
                    tier, score, status_lbl = 2, v_val, "2 - Zona B (Optik / Mata Tajam)"
                elif v_val >= -0.96:
                    tier, score, status_lbl = 1, v_val, "1 - Zona C (Alat Optik Saja)"
                else:
                    tier, score, status_lbl = 0, v_val, "0 - Zona D (Tidak Terlihat)"
            else:  # Turki 2016 (h >= 5° dan Elongasi Toposentrik >= 8°)
                if umur <= 0 or h_top <= 0:
                    tier, score, status_lbl = 0, -2.0, "0 - Di Bawah Ufuk / Sebelum Ijtimak"
                elif h_top >= 5.0 and el_t >= 8.0:
                    tier, score, status_lbl = 2, min(h_top, 12.0), "2 - Memenuhi Turki 2016 (h ≥ 5° & El.Topo ≥ 8°)"
                else:
                    tier, score, status_lbl = 1, h_top - 5.0, "1 - Wujud Belum Memenuhi Turki 2016"

            grid_rows.append({
                "Lintang": lat,
                "Bujur": lon,
                "h_MoonCalc_Deg": h_top,
                "h_MoonCalc_DMS": res["h_MoonCalc_DMS"],
                "El_Geo_Deg": el_g,
                "El_Topo_Deg": el_t,
                "Umur_Hilal_Jam": umur,
                "Yallop_q": q_val,
                "Odeh_V": v_val,
                "Tier": tier,
                "Score": round(score, 3),
                "Status_Kriteria": status_lbl,
            })
    return grid_rows

# ==============================================================================
# 5. PENGISIAN ADAPTIF TEMPLATE EXCEL KEMENAG (SEMUA TAHUN & SEMUA FORMAT)
# ==============================================================================
def _write_cell_unmerged_safe(ws, row: int, col: int, value):
    for m_range in ws.merged_cells.ranges:
        if m_range.min_row <= row <= m_range.max_row and m_range.min_col <= col <= m_range.max_col:
            ws.cell(row=m_range.min_row, column=m_range.min_col).value = value
            return
    ws.cell(row=row, column=col).value = value

def _detect_is_26_col_sheet(ws, target_row: int) -> bool:
    for r_scan in range(max(1, target_row - 12), target_row):
        for c_scan in range(1, 20):
            v = ws.cell(row=r_scan, column=c_scan).value
            if isinstance(v, str) and "toposentrik" in v.lower():
                return True
    return False

def fill_kemenag_template_excel(
    template_bytes: bytes,
    points_list: list = None,
    force_0_mdpl: bool = True,
    options: dict = None,
    with_dms_symbols: bool = False,
    start_year: int = 2025,
    end_year: int = 2035,
    eclipses_list: list = None,
) -> bytes:
    all_recs, _ = generate_mooncalc_range(
        start_masehi_year=start_year,
        end_masehi_year=end_year,
        points_list=points_list,
        force_0_mdpl=force_0_mdpl,
        options=options,
        with_dms_symbols=with_dms_symbols,
    )
    map_all = {r["Bulan_Kemenag"].lower(): r for r in all_recs}
    wb = openpyxl.load_workbook(io.BytesIO(template_bytes))

    for sname in wb.sheetnames:
        ws = wb[sname]
        if "gerhana" in sname.lower() and eclipses_list:
            ecl_idx = 0
            for r_idx in range(1, ws.max_row + 1):
                val_c = ws.cell(row=r_idx, column=3).value
                if isinstance(val_c, str) and "moon" in val_c.lower() and "calc" in val_c.lower():
                    if ecl_idx < len(eclipses_list):
                        cells_g = eclipses_list[ecl_idx].get("Cells", [])
                        for offset, cell_val in enumerate(cells_g):
                            _write_cell_unmerged_safe(ws, r_idx, 3 + offset, cell_val)
                        ecl_idx += 1
            continue

        for r_idx in range(1, ws.max_row + 1):
            val_b = ws.cell(row=r_idx, column=2).value
            val_c = ws.cell(row=r_idx, column=3).value
            if isinstance(val_b, str) and isinstance(val_c, str):
                b_key = val_b.strip().lower()
                if b_key in map_all and "moon" in val_c.lower() and "calc" in val_c.lower():
                    is_26 = _detect_is_26_col_sheet(ws, r_idx)
                    cells = map_all[b_key]["Cells_26" if is_26 else "Cells_21"]
                    for offset, cell_val in enumerate(cells):
                        _write_cell_unmerged_safe(ws, r_idx, 3 + offset, cell_val)

    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()

export_kemenag_excel = fill_kemenag_template_excel
generate_kemenag_excel = fill_kemenag_template_excel

# ==============================================================================
# 6. PEMINDAI GERHANA GLOBAL (FORMAT PERSIS) & LOKAL OTOMATIS MULTI-TAHUN
# ==============================================================================
def _lookup_hijri_date_str(dt_wib: datetime, records_list: list) -> str:
    if not records_list:
        return "-"
    target_d = datetime(dt_wib.year, dt_wib.month, dt_wib.day)
    best_rec = None
    for r in records_list:
        if r["Awal_Bulan_DT"] <= target_d:
            best_rec = r
        else:
            break
    if best_rec is None:
        return "-"
    day_h = (target_d - best_rec["Awal_Bulan_DT"]).days + 1
    return f"{day_h:02d} {best_rec['Bulan_Kemenag']}"

def generate_eclipses_for_year(
    target_year: int = 2028,
    markaz: dict = None,
    options: dict = None,
    records_list: list = None,
) -> list:
    if markaz is None:
        markaz = COASTAL_POINTS_0MDPL[9]

    lat_m = float(markaz.get("lat", -6.9514))
    lon_m = float(markaz.get("lon", 110.3358))
    elev_m = float(markaz.get("elev", 0.0))
    tz_h = int(markaz.get("tz", 7))
    zona_str = markaz.get("zona", {7: "WIB", 8: "WITA", 9: "WIT"}.get(tz_h, f"UTC{tz_h:+d}"))

    k_center = (target_year - 2000) * 12.3685
    half_k_start = int(math.floor((k_center - 8) * 2))
    half_k_end = int(math.ceil((k_center + 20) * 2))

    results = []
    idx_counter = 1
    for hk in range(half_k_start, half_k_end + 1):
        k = hk / 2.0
        is_solar = (hk % 2 == 0)
        T = k / 1236.85
        T2, T3, T4 = T * T, T ** 3, T ** 4
        jde_mean = (
            2451550.09766 + 29.530588861 * k + 0.00015437 * T2
            - 0.000000150 * T3 + 0.00000000073 * T4
        )
        M = d2r(norm360(2.5534 + 29.10535670 * k - 0.0000014 * T2))
        Mp = d2r(norm360(201.5643 + 385.81693528 * k + 0.0107582 * T2))
        F = d2r(norm360(160.7108 + 390.67050284 * k - 0.0016118 * T2))
        Om = d2r(norm360(124.7746 - 1.56375588 * k + 0.0020672 * T2))
        E = 1.0 - 0.002516 * T - 0.0000074 * T2
        F1 = F - d2r(0.02665) * math.sin(Om)
        A1 = d2r(norm360(299.77 + 0.107408 * k - 0.009173 * T2))

        c_m = -0.4075 if is_solar else -0.4065
        c_s = 0.1721 if is_solar else 0.1727
        corr = (
            c_m * math.sin(Mp) + c_s * E * math.sin(M)
            + 0.0161 * math.sin(2 * Mp) - 0.0097 * math.sin(2 * F1)
            + 0.0073 * E * math.sin(Mp - M) - 0.0050 * E * math.sin(Mp + M)
            - 0.0023 * math.sin(Mp - 2 * F1) + 0.0021 * E * math.sin(2 * M)
            + 0.0012 * math.sin(Mp + 2 * F1) + 0.0006 * E * math.sin(2 * Mp + M)
            - 0.0004 * math.sin(3 * Mp) - 0.0003 * E * math.sin(M + 2 * F1)
            + 0.0003 * math.sin(A1) - 0.0002 * E * math.sin(M - 2 * F1)
            - 0.0002 * E * math.sin(2 * Mp - M) - 0.0002 * math.sin(Om)
        )
        jde_max = jde_mean + corr
        P = (
            0.2070 * E * math.sin(M) + 0.0024 * E * math.sin(2 * M)
            - 0.0392 * math.sin(Mp) + 0.0116 * math.sin(2 * Mp)
            - 0.0073 * E * math.sin(Mp + M) + 0.0067 * E * math.sin(Mp - M)
            + 0.0118 * math.sin(2 * F1)
        )
        Q = (
            5.2207 - 0.0048 * E * math.cos(M) + 0.0020 * E * math.cos(2 * M)
            - 0.3299 * math.cos(Mp) - 0.0060 * E * math.cos(Mp + M)
            + 0.0041 * E * math.cos(Mp - M)
        )
        W = abs(math.cos(F1))
        gamma = (P * math.cos(F1) + Q * math.sin(F1)) * (1.0 - 0.0048 * W)
        u = (
            0.0059 + 0.0046 * E * math.cos(M) - 0.0182 * math.cos(Mp)
            + 0.0004 * math.cos(2 * Mp) - 0.0005 * math.cos(M + Mp)
        )
        n_rate = 0.5458 + 0.0400 * math.cos(Mp)

        if is_solar:
            if abs(gamma) > (1.5433 + u):
                continue
        else:
            mag_pen_chk = (1.5573 + u - abs(gamma)) / 0.5450
            if mag_pen_chk <= 0.0:
                continue

        dt_sec = delta_t_mooncalc6(target_year + 0.5, options)
        jd_max_ut = jde_max - dt_sec / 86400.0
        dt_ut = jd_to_datetime(jd_max_ut)
        dt_wib = dt_ut + timedelta(hours=7)

        if dt_wib.year != target_year and dt_ut.year != target_year:
            continue

        saros_num = int((round(k) + 136) % 223) if is_solar else int((int(math.floor(k)) + 149) % 223)
        if saros_num <= 0:
            saros_num += 223

        def _body_pos_at_jd(jd_u: float):
            jde_u = jd_u + dt_sec / 86400.0
            body = sun_geocentric(jde_u) if is_solar else moon_geocentric(jde_u)
            hz = equ_to_horiz_topo(
                body["ra"], body["dec"], body["hp_deg"], body["sd_deg"],
                jd_u, lat_m, lon_m, elev_m, True, True, 25.0, 1010.0
            )
            _, _, _, _, alt_dms = split_dms(hz["alt"], 1)
            _, _, _, _, az_dms = split_dms(hz["azi"], 1)
            return hz["alt"], alt_dms, az_dms

        global_contacts = []
        local_contacts = []

        if not is_solar:
            kategori = "BULAN"
            mag_umbra = max(0.0, (1.0128 - u - abs(gamma)) / 0.5450)
            mag_penumbra = max(0.0, (1.5573 + u - abs(gamma)) / 0.5450)
            if mag_umbra >= 1.0:
                jenis = "Gerhana Bulan Total"
                mag_val = mag_umbra
            elif mag_umbra > 0.0:
                jenis = "Gerhana Bulan Sebagian"
                mag_val = mag_umbra
            else:
                jenis = "Gerhana Bulan Penumbra"
                mag_val = mag_penumbra

            t_pen = math.sqrt(max(0.0, (1.5573 + u) ** 2 - gamma ** 2)) / n_rate
            t_umb = math.sqrt(max(0.0, (1.0128 - u) ** 2 - gamma ** 2)) / n_rate if mag_umbra > 0 else 0.0
            t_tot = math.sqrt(max(0.0, (0.4678 - u) ** 2 - gamma ** 2)) / n_rate if abs(gamma) < (0.4678 - u) else 0.0

            dur_pen = format_durasi_jam_menit(2 * t_pen)
            dur_umb = format_durasi_jam_menit(2 * t_umb)
            dur_tot = format_durasi_jam_menit(2 * t_tot)
            koordinat_puncak = "-"

            phase_specs = [("P1 — Awal Penumbra", -t_pen)]
            if t_umb > 0:
                phase_specs.append(("U1 — Awal Sebagian", -t_umb))
            if t_tot > 0:
                phase_specs.append(("U2 — Awal Total", -t_tot))
            phase_specs.append(("Max — Puncak Gerhana", 0.0))
            if t_tot > 0:
                phase_specs.append(("U3 — Akhir Total", t_tot))
            if t_umb > 0:
                phase_specs.append(("U4 — Akhir Sebagian", t_umb))
            phase_specs.append(("P4 — Akhir Penumbra", t_pen))

            visible_phases = 0
            for label_p, offset_h in phase_specs:
                jd_p = jd_max_ut + offset_h / 24.0
                dt_p_ut = jd_to_datetime(jd_p)
                dt_p_wib = dt_p_ut + timedelta(hours=7)
                dt_p_wita = dt_p_ut + timedelta(hours=8)
                dt_p_wit = dt_p_ut + timedelta(hours=9)
                dt_p_loc = dt_p_ut + timedelta(hours=tz_h)

                global_contacts.append({
                    "Fase": label_p,
                    "Waktu_UT": dt_p_ut.strftime("%d/%m %H:%M:%S"),
                    "Waktu_WIB": dt_p_wib.strftime("%d/%m %H:%M:%S"),
                    "Waktu_WITA": dt_p_wita.strftime("%d/%m %H:%M:%S"),
                    "Waktu_WIT": dt_p_wit.strftime("%d/%m %H:%M:%S"),
                })

                alt_deg, alt_dms, az_dms = _body_pos_at_jd(jd_p)
                if alt_deg > -0.5:
                    visible_phases += 1
                local_contacts.append({
                    "Fase": label_p,
                    "Waktu_UT": dt_p_ut.strftime("%d/%m %H:%M:%S"),
                    "Waktu_Lokal": f"{dt_p_loc.strftime('%d/%m %H:%M:%S')} {zona_str}",
                    "Tinggi": alt_dms,
                    "Azimut": az_dms,
                    "Status": "Di Atas Ufuk (Teramati)" if alt_deg > -0.5 else "Di Bawah Ufuk",
                })

            id_vis_counts = []
            for p_id in COASTAL_POINTS_0MDPL:
                cnt_p = 0
                for _, off_h in phase_specs:
                    jd_chk = jd_max_ut + off_h / 24.0
                    m_chk = moon_geocentric(jd_chk + dt_sec / 86400.0)
                    hz_chk = equ_to_horiz_topo(m_chk["ra"], m_chk["dec"], m_chk["hp_deg"], m_chk["sd_deg"], jd_chk, p_id["lat"], p_id["lon"], 0.0, True, True)
                    if hz_chk["alt"] > -0.5:
                        cnt_p += 1
                id_vis_counts.append(cnt_p)

            if all(c == len(phase_specs) for c in id_vis_counts):
                vis_id = "TERAMATI PENUH DARI SELURUH INDONESIA"
                cakupan_global = "Asia (termasuk seluruh Indonesia), Australia, Eropa/Afrika atau Pasifik"
            elif any(c > 0 for c in id_vis_counts):
                vis_id = "Teramati Sebagian Fase dari Wilayah Indonesia"
                cakupan_global = "Sebagian Asia & Indonesia, Australia, Pasifik / Samudra Hindia"
            else:
                vis_id = "Tidak Teramati dari Indonesia (Bulan di bawah ufuk)"
                cakupan_global = "Amerika Utara, Amerika Selatan, Eropa Barat, Afrika Barat, Atlantik"

            if visible_phases == len(phase_specs):
                status_markaz = f"TERAMATI PENUH DI {markaz.get('nama', 'Markaz').upper()}"
            elif visible_phases > 0:
                status_markaz = f"TERAMATI SEBAGIAN DI {markaz.get('nama', 'Markaz').upper()} ({visible_phases}/{len(phase_specs)} fase)"
            else:
                status_markaz = f"TIDAK TERAMATI DI {markaz.get('nama', 'Markaz').upper()} (Bulan di bawah ufuk)"
        else:
            kategori = "MATAHARI"
            r_cent = 0.9972 - abs(u)
            if abs(gamma) < r_cent:
                if u < 0:
                    jenis = "Gerhana Matahari Total"
                    mag_val = 1.0 + abs(u)
                else:
                    jenis = "Gerhana Matahari Cincin"
                    mag_val = 1.0 - abs(u)
            elif abs(gamma) < 0.9972 + abs(u):
                jenis = "Gerhana Matahari Hibrida / Sentral"
                mag_val = 1.0
            else:
                jenis = "Gerhana Matahari Sebagian"
                mag_val = max(0.0, (1.5433 + u - abs(gamma)) / (0.5461 + 2.0 * u))

            mag_penumbra = max(0.0, (1.5433 + u - abs(gamma)) / (0.5461 + 2.0 * u))
            t_part = math.sqrt(max(0.0, (1.5433 + u) ** 2 - gamma ** 2)) / n_rate
            t_cent = math.sqrt(max(0.0, r_cent ** 2 - gamma ** 2)) / n_rate if abs(gamma) < r_cent else 0.0

            dur_pen = format_durasi_jam_menit(2 * t_part)
            dur_umb = format_durasi_jam_menit(2 * t_cent)
            dur_tot = dur_umb

            s_max = sun_geocentric(jde_max)
            gast_max = greenwich_apparent_sidereal_time(jd_max_ut)
            ge_lat = r2d(math.asin(max(-1.0, min(1.0, math.sin(d2r(s_max["dec"])) * math.sqrt(max(0.0, 1.0 - gamma ** 2)) + math.cos(d2r(s_max["dec"])) * gamma))))
            ge_lon = norm180(s_max["ra"] - gast_max)
            koordinat_puncak = format_lat_lon_str(ge_lat, ge_lon)

            phase_specs = [("P1 — Awal Sebagian Global", -t_part)]
            if t_cent > 0:
                phase_specs.append(("C1 — Awal Sentral Global", -t_cent))
            phase_specs.append(("Max — Puncak Gerhana Global", 0.0))
            if t_cent > 0:
                phase_specs.append(("C2 — Akhir Sentral Global", t_cent))
            phase_specs.append(("P4 — Akhir Sebagian Global", t_part))

            for label_p, offset_h in phase_specs:
                jd_p = jd_max_ut + offset_h / 24.0
                dt_p_ut = jd_to_datetime(jd_p)
                dt_p_wib = dt_p_ut + timedelta(hours=7)
                dt_p_wita = dt_p_ut + timedelta(hours=8)
                dt_p_wit = dt_p_ut + timedelta(hours=9)
                dt_p_loc = dt_p_ut + timedelta(hours=tz_h)

                global_contacts.append({
                    "Fase": label_p,
                    "Waktu_UT": dt_p_ut.strftime("%d/%m %H:%M:%S"),
                    "Waktu_WIB": dt_p_wib.strftime("%d/%m %H:%M:%S"),
                    "Waktu_WITA": dt_p_wita.strftime("%d/%m %H:%M:%S"),
                    "Waktu_WIT": dt_p_wit.strftime("%d/%m %H:%M:%S"),
                })

                alt_deg, alt_dms, az_dms = _body_pos_at_jd(jd_p)
                local_contacts.append({
                    "Fase": label_p,
                    "Waktu_UT": dt_p_ut.strftime("%d/%m %H:%M:%S"),
                    "Waktu_Lokal": f"{dt_p_loc.strftime('%d/%m %H:%M:%S')} {zona_str}",
                    "Tinggi": alt_dms,
                    "Azimut": az_dms,
                    "Status": "Matahari di Atas Ufuk" if alt_deg > 0 else "Malam / Di Bawah Ufuk",
                })

            id_hit_points = []
            for p_id in COASTAL_POINTS_0MDPL:
                s_chk = sun_geocentric(jde_max)
                hz_chk = equ_to_horiz_topo(s_chk["ra"], s_chk["dec"], s_chk["hp_deg"], s_chk["sd_deg"], jd_max_ut, p_id["lat"], p_id["lon"], 0.0, True, True)
                dist_deg = math.hypot(p_id["lat"] - ge_lat, norm180(p_id["lon"] - ge_lon))
                if hz_chk["alt"] > 0 and dist_deg < 42.0:
                    id_hit_points.append(p_id["nama"])

            if len(id_hit_points) >= 18:
                vis_id = "Teramati dari Mayoritas Wilayah Indonesia"
            elif len(id_hit_points) > 0:
                vis_id = f"Teramati Sebagian di Wilayah Indonesia ({len(id_hit_points)}/24 titik pesisir)"
            else:
                vis_id = f"Tidak Teramati dari Indonesia (Puncak di {koordinat_puncak})"

            cakupan_global = f"Puncak Sentral di sekitar {koordinat_puncak} (Radius penumbra global ±{int(round((1.5433+u)*6371))} km)"

            alt_max, _, _ = _body_pos_at_jd(jd_max_ut)
            dist_mkz = math.hypot(lat_m - ge_lat, norm180(lon_m - ge_lon))
            if alt_max > 0 and dist_mkz < 42.0:
                status_markaz = f"TERAMATI DI {markaz.get('nama', 'Markaz').upper()}"
            else:
                status_markaz = f"TIDAK TERAMATI DI {markaz.get('nama', 'Markaz').upper()} (Di luar jalur gerhana)"

        hari_wib = HARI_ID[dt_wib.weekday()]
        tgl_wib_tanpa_hari = format_tanggal_tanpa_hari(dt_wib)
        tgl_wib_full = format_tanggal_id(dt_wib)
        puncak_wib = dt_wib.strftime("%H:%M:%S WIB")
        puncak_ut = dt_ut.strftime("%H:%M:%S UT")
        hijriah_str = _lookup_hijri_date_str(dt_wib, records_list)

        cells_gerhana = [
            "Moon Calc",
            hari_wib,
            tgl_wib_tanpa_hari,
            puncak_wib,
            round(gamma, 4),
            round(mag_val, 3),
            vis_id,
        ]

        results.append({
            "Kode": f"G-{idx_counter:02d}",
            "Kategori": kategori,
            "Peristiwa": jenis,
            "Jenis_Gerhana": jenis,
            "Tanggal_Hijriah": hijriah_str,
            "Saros": saros_num,
            "Hari": hari_wib,
            "Tanggal": tgl_wib_tanpa_hari,
            "Tanggal_WIB": tgl_wib_full,
            "Puncak_Gerhana": puncak_wib,
            "Puncak_UT": puncak_ut,
            "Puncak_WIB": puncak_wib,
            "Puncak_WITA": (dt_ut + timedelta(hours=8)).strftime("%H:%M:%S WITA"),
            "Puncak_WIT": (dt_ut + timedelta(hours=9)).strftime("%H:%M:%S WIT"),
            "Gamma": round(gamma, 4),
            "Magnitudo": round(mag_val, 3),
            "Magnitudo_Penumbra": round(mag_penumbra, 3),
            "Durasi_Totalitas": dur_tot,
            "Durasi_Umbra": dur_umb,
            "Durasi_Penumbra": dur_pen,
            "Koordinat_Puncak": koordinat_puncak,
            "Cakupan_Global": cakupan_global,
            "Status_Markaz": status_markaz,
            "Kontak_Global": global_contacts,
            "Kontak_Lokal": local_contacts,
            "Kontak": local_contacts,
            "Visibilitas": vis_id,
            "Visibilitas_Indonesia": vis_id,
            "Keterangan": vis_id,
            "Cells": cells_gerhana,
            "TSV_From_C": "\t".join(str(x) for x in cells_gerhana),
            "TSV_From_D": "\t".join(str(x) for x in cells_gerhana[1:]),
        })
        idx_counter += 1

    return results

def generate_eclipses_2028_mooncalc(markaz: dict = None, *args, **kwargs) -> list:
    recs, _ = generate_mooncalc_range(2027, 2029)
    return generate_eclipses_for_year(2028, markaz=markaz, records_list=recs)
