import io
import math
from datetime import datetime, timedelta, timezone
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

# Seed berantai: 29 Rajab 1448 H = 18 Jan 2027 (mencakup 1448 H, 1449 H, dan seluruh 2028 M)
SEED_2027_TO_2028 = {
    "hijri_month_idx": 6,       # Rajab
    "hijri_year": 1448,
    "prev_tgl_29": datetime(2026, 12, 20),
    "seed_tgl_29": datetime(2027, 1, 18),
}

# ==============================================================================
# 2. KONSTANTA & INTI ALGORITMA KLASIK MOONCALC 6.0 (DR. MONZUR AHMED, OCT 2001)
#    Persis sesuai spesifikasi README.TXT / README.PDF MoonCalc 6.0
# ==============================================================================
MOON_RADIUS_KM = 1737.8          # Diameter = 3475.6 km (README Bagian 9)
EARTH_RADIUS_KM = 6378.14        # Standar Meeus / Duffett-Smith
SYNODIC_MONTH_DAYS = 29.530589   # 29d 12h 44m 2.9s (README Bagian 9)

MC6_DEFAULT_OPTIONS = {
    "criterion": 12,             # 12 = Yallop 1997/8 (Default MoonCalc 6.0)
    "yallop_time_mode": "BT",    # "SS" (Sunset), "BT" (Best Time), "-5" (Sun -5 deg)
    "topocentric": True,         # [T]opocentric (Default: True)
    "refraction": True,          # Refraction correction (Default: True)
    "apparent_sunset": True,     # [A]pparent sunset (Default: True)
    "temperature_c": 25.0,       # 25 Celsius (README 3.10.14)
    "pressure_mb": 1010.0,       # 1010 mb (README 3.10.15)
}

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

def format_tanggal_id(dt: datetime) -> str:
    return f"{HARI_ID[dt.weekday()]}, {dt.day:02d} {BULAN_ID[dt.month]} {dt.year}"

def format_tanggal_tanpa_hari(dt: datetime) -> str:
    return f"{dt.day:02d} {BULAN_ID[dt.month]} {dt.year}"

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
    dms_str = f"{'-' if sign == '-' else ''}{d:02d}° {m:02d}' {s:05.2f}\""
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

def delta_t_mooncalc6(year_decimal: float) -> float:
    """Tabel & ekstrapolasi Delta T era rilis MoonCalc 6.0 (Oct 2001, Meeus 1991 / MICA)."""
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
    C = ((1.914600 - 0.004817 * T - 0.000014 * T * T) * math.sin(Mr)
         + (0.019993 - 0.000101 * T) * math.sin(2 * Mr)
         + 0.000290 * math.sin(3 * Mr))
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
    sum_b += (-2235 * math.sin(d2r(Lp)) + 382 * math.sin(d2r(A3)) + 175 * math.sin(d2r(A1 - F))
              + 175 * math.sin(d2r(A1 + F)) + 127 * math.sin(d2r(Lp - Mp)) - 115 * math.sin(d2r(Lp + Mp)))

    omega = norm360(125.04452 - 1934.136261 * T)
    dpsi = (-17.20 * math.sin(d2r(omega)) - 1.32 * math.sin(d2r(2 * norm360(280.4665 + 36000.7698 * T)))) / 3600.0
    deps = (9.20 * math.cos(d2r(omega)) + 0.57 * math.cos(d2r(2 * norm360(280.4665 + 36000.7698 * T)))) / 3600.0
    lam = norm360(Lp + sum_l / 1e6 + dpsi)
    beta = sum_b / 1e6
    dist_km = 385000.56 + sum_r / 1000.0

    eps0 = 23.0 + 26.0 / 60.0 + (21.448 - 46.8150 * T - 0.00059 * T2 + 0.001813 * T3) / 3600.0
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

def find_sunset_jd_ut(year, month, day, lat_deg, lon_deg, tz_hours, elev_m=0.0,
                      apparent=True, topocentric=True, temp_c=25.0, pressure_mb=1010.0) -> float:
    jd_ut = gregorian_to_jd(year, month, day + (18.0 - tz_hours) / 24.0)
    dt_sec = delta_t_mooncalc6(year + (month - 0.5) / 12.0)
    for _ in range(15):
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
        jd_ut -= err / (dh_djd if abs(dh_djd) >= 30.0 else -180.0)
    return jd_ut

def find_moonset_jd_ut(jd_sunset_ut, lat_deg, lon_deg, elev_m=0.0,
                       apparent=True, topocentric=True, temp_c=25.0, pressure_mb=1010.0) -> float:
    yr, mo, _ = jd_to_gregorian(jd_sunset_ut)
    dt_sec = delta_t_mooncalc6(yr + (mo - 0.5) / 12.0)
    jd_ut = jd_sunset_ut
    for _ in range(18):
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
        jd_ut -= err / (dh_djd if abs(dh_djd) >= 30.0 else -180.0)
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

def compute_mooncalc6_point(pt: dict, obs_date: datetime, jde_conj: float,
                            force_0_mdpl: bool = True, options: dict = None) -> dict:
    opt = dict(MC6_DEFAULT_OPTIONS)
    if options:
        opt.update(options)
    elev = 0.0 if force_0_mdpl else float(pt.get("elev", 0.0))
    tz_h = int(pt.get("tz", 7))
    zona = pt.get("zona", {7: "WIB", 8: "WITA", 9: "WIT"}.get(tz_h, f"UTC+{tz_h}"))

    jd_ss = find_sunset_jd_ut(
        obs_date.year, obs_date.month, obs_date.day, pt["lat"], pt["lon"], tz_h, elev,
        apparent=opt["apparent_sunset"], topocentric=opt["topocentric"],
        temp_c=opt["temperature_c"], pressure_mb=opt["pressure_mb"],
    )
    jd_ms = find_moonset_jd_ut(
        jd_ss, pt["lat"], pt["lon"], elev,
        apparent=opt["apparent_sunset"], topocentric=opt["topocentric"],
        temp_c=opt["temperature_c"], pressure_mb=opt["pressure_mb"],
    )
    lag_min = (jd_ms - jd_ss) * 1440.0 if jd_ms else 0.0
    jd_bt = jd_ss + (4.0 / 9.0) * (lag_min / 1440.0) if lag_min > 0 else jd_ss

    dt_sec = delta_t_mooncalc6(obs_date.year + (obs_date.month - 0.5) / 12.0)
    jd_conj_ut = jde_conj - dt_sec / 86400.0
    jde_ss = jd_ss + dt_sec / 86400.0

    s_geo = sun_geocentric(jde_ss)
    m_geo = moon_geocentric(jde_ss)
    s_hz = equ_to_horiz_topo(s_geo["ra"], s_geo["dec"], s_geo["hp_deg"], s_geo["sd_deg"],
                             jd_ss, pt["lat"], pt["lon"], elev, opt["topocentric"], opt["refraction"],
                             opt["temperature_c"], opt["pressure_mb"])
    m_hz = equ_to_horiz_topo(m_geo["ra"], m_geo["dec"], m_geo["hp_deg"], m_geo["sd_deg"],
                             jd_ss, pt["lat"], pt["lon"], elev, opt["topocentric"], opt["refraction"],
                             opt["temperature_c"], opt["pressure_mb"])

    # Best Time untuk Yallop q-value
    jde_bt = jd_bt + dt_sec / 86400.0
    s_bt, m_bt = sun_geocentric(jde_bt), moon_geocentric(jde_bt)
    s_g_bt = equ_to_horiz_topo(s_bt["ra"], s_bt["dec"], s_bt["hp_deg"], s_bt["sd_deg"], jd_bt, pt["lat"], pt["lon"], 0.0, False, False)
    m_g_bt = equ_to_horiz_topo(m_bt["ra"], m_bt["dec"], m_bt["hp_deg"], m_bt["sd_deg"], jd_bt, pt["lat"], pt["lon"], 0.0, False, False)
    arcv_bt = m_g_bt["alt_unrefracted"] - s_g_bt["alt_unrefracted"]

    elong_geo = angular_separation(m_geo["ra"], m_geo["dec"], s_geo["ra"], s_geo["dec"])
    elong_topo = angular_separation(m_hz["ra"], m_hz["dec"], s_hz["ra"], s_hz["dec"])
    width_arcmin = (m_hz["sd_deg"] * 60.0) * (1.0 - math.cos(d2r(elong_topo)))
    yallop = evaluate_yallop_q(arcv_bt, width_arcmin)

    after_ijtimak = jd_ss > jd_conj_ut
    mabims_ok = after_ijtimak and (m_hz["alt"] >= 3.0) and (elong_geo >= 6.4)
    dt_ss_loc = jd_to_datetime(jd_ss) + timedelta(hours=tz_h)

    _, hm_d, hm_m, hm_s, hm_dms = split_dms(m_hz["alt"])
    _, eg_d, eg_m, eg_s, eg_dms = split_dms(elong_geo)
    _, et_d, et_m, et_s, et_dms = split_dms(elong_topo)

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
        "Status_MABIMS": "MEMENUHI" if mabims_ok else "BELUM MEMENUHI",
    }

# ==============================================================================
# 3. REKAP BERANTAI MOONCALC 6.0 (1448 H & 2028 M) SIAP COPAS BLANKO KEMENAG
# ==============================================================================
def generate_mooncalc_kemenag_all(
    points_list: list = None,
    force_0_mdpl: bool = True,
    options: dict = None,
    with_dms_symbols: bool = False,
):
    if points_list is None:
        points_list = COASTAL_POINTS_0MDPL

    curr_idx = SEED_2027_TO_2028["hijri_month_idx"]
    curr_year = SEED_2027_TO_2028["hijri_year"]
    curr_tgl_29 = SEED_2027_TO_2028["seed_tgl_29"]

    rows_1448 = []
    rows_2028 = []
    all_details = []

    for _ in range(30):
        if curr_tgl_29.year > 2028:
            break

        yr_dec = curr_tgl_29.year + (curr_tgl_29.month - 0.5) / 12.0 + curr_tgl_29.day / 365.25
        k_est = round((yr_dec - 2000.0) * 12.3685)
        jde_approx = 2451550.09765 + SYNODIC_MONTH_DAYS * k_est
        jde_conj = find_conjunction_jde(jde_approx)
        jd_29_noon = gregorian_to_jd(curr_tgl_29.year, curr_tgl_29.month, curr_tgl_29.day + 0.5)
        if jde_conj > jd_29_noon + 14.0:
            jde_conj = find_conjunction_jde(jde_approx - SYNODIC_MONTH_DAYS)
        elif jde_conj < jd_29_noon - 14.0:
            jde_conj = find_conjunction_jde(jde_approx + SYNODIC_MONTH_DAYS)

        dt_sec = delta_t_mooncalc6(curr_tgl_29.year + (curr_tgl_29.month - 0.5) / 12.0)
        jd_conj_ut = jde_conj - dt_sec / 86400.0
        dt_conj_wib = jd_to_datetime(jd_conj_ut) + timedelta(hours=7)

        next_idx = (curr_idx + 1) % 12
        next_year = curr_year + (1 if next_idx == 0 else 0)
        next_m_kemenag = KEMENAG_MONTH_NAMES[next_idx]
        target_bulan = f"{next_m_kemenag} {next_year} H"

        month_pts = []
        for pt in points_list:
            row_pt = compute_mooncalc6_point(pt, curr_tgl_29, jde_conj, force_0_mdpl, options)
            row_pt["Bulan_Kemenag"] = target_bulan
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

        # Format 21 kolom (C s.d. W) untuk Sheet '2028'
        cells_21 = [
            "Moon Calc", ijtimak_hari, ijtimak_tgl, ijtimak_jam, tgl_29_str,
            low_pt["Markaz_Pesisir"], *lh, *leg,
            high_pt["Markaz_Pesisir"], *hh, *heg,
            awal_hari, awal_tgl,
        ]
        # Format 26 kolom (C s.d. AB) untuk Sheet 'Rmdn,Sywl,Zul 1448'
        cells_26 = [
            "Moon Calc", ijtimak_hari, ijtimak_tgl, ijtimak_jam,
            low_pt["Markaz_Pesisir"], *lh, *let, *leg,
            high_pt["Markaz_Pesisir"], *hh, *het, *heg,
            awal_hari, awal_tgl,
        ]

        rec = {
            "Bulan_Kemenag": target_bulan,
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

        if next_year == 1448 and next_idx in (8, 9, 11):  # Ramadhan, Syawal, Zulhijah 1448 H
            rows_1448.append(rec)
        if tgl_1_next.year == 2028:
            rows_2028.append(rec)

        all_details.extend(month_pts)
        curr_tgl_29 = tgl_1_next + timedelta(days=28)
        curr_idx = next_idx
        curr_year = next_year

    return rows_1448, rows_2028, all_details

# ==============================================================================
# 4. PERHITUNGAN 4 GERHANA TAHUN 2028 M (BESSELIAN / MEEUS CH. 52)
# ==============================================================================
def _besselian_eclipse_details(k: float, is_solar: bool) -> dict:
    T = k / 1236.85
    T2, T3, T4 = T * T, T ** 3, T ** 4
    JDE = 2451550.09766 + 29.530588861 * k + 0.00015437 * T2 - 0.000000150 * T3 + 0.00000000073 * T4
    E = 1.0 - 0.002516 * T - 0.0000074 * T2
    E2 = E * E
    M = d2r(norm360(2.5534 + 29.10535670 * k - 0.0000014 * T2 - 0.00000011 * T3))
    Mp = d2r(norm360(201.5643 + 385.81693528 * k + 0.0107582 * T2 + 0.00001238 * T3 - 0.000000058 * T4))
    F = d2r(norm360(160.7108 + 390.67050284 * k - 0.0016118 * T2 - 0.00000227 * T3 + 0.000000011 * T4))
    Omega = d2r(norm360(124.7746 - 1.56375588 * k + 0.0020672 * T2 + 0.00000215 * T3))

    F1 = F - 0.02665 * math.sin(Omega)
    A1 = d2r(norm360(299.77 + 0.107408 * k - 0.009173 * T2))

    if is_solar:
        JDE_max = (JDE - 0.4075 * math.sin(Mp) + 0.1721 * E * math.sin(M)
                   + 0.0161 * math.sin(2 * Mp) - 0.0097 * math.sin(2 * F1)
                   + 0.0073 * E * math.sin(Mp - M) - 0.0050 * E * math.sin(Mp + M)
                   - 0.0023 * math.sin(Mp - 2 * F1) + 0.0021 * E * math.sin(2 * M)
                   + 0.0012 * math.sin(Mp + 2 * F1) + 0.0006 * E * math.sin(2 * Mp + M)
                   - 0.0004 * math.sin(3 * Mp) - 0.0003 * E * math.sin(M + 2 * F1)
                   + 0.0003 * math.sin(A1) - 0.0002 * E * math.sin(M - 2 * F1)
                   - 0.0002 * E * math.sin(2 * Mp - M) - 0.0002 * math.sin(Omega))
    else:
        JDE_max = (JDE - 0.4065 * math.sin(Mp) + 0.1727 * E * math.sin(M)
                   + 0.0161 * math.sin(2 * Mp) - 0.0097 * math.sin(2 * F1)
                   + 0.0073 * E * math.sin(Mp - M) - 0.0050 * E * math.sin(Mp + M)
                   - 0.0023 * math.sin(Mp - 2 * F1) + 0.0021 * E * math.sin(2 * M)
                   + 0.0012 * math.sin(Mp + 2 * F1) + 0.0006 * E * math.sin(2 * Mp + M)
                   - 0.0004 * math.sin(3 * Mp) - 0.0003 * E * math.sin(M + 2 * F1)
                   + 0.0003 * math.sin(A1) - 0.0002 * E * math.sin(M - 2 * F1)
                   - 0.0002 * E * math.sin(2 * Mp - M) - 0.0002 * math.sin(Omega))

    P = (0.2070 * E * math.sin(M) + 0.0024 * E * math.sin(2 * M) - 0.0392 * math.sin(Mp)
         + 0.0116 * math.sin(2 * Mp) - 0.0073 * E * math.sin(Mp + M)
         + 0.0067 * E * math.sin(Mp - M) + 0.0118 * math.sin(2 * F1))
    Q = (5.2207 - 0.0048 * E * math.cos(M) + 0.0020 * E * math.cos(2 * M)
         - 0.3299 * math.cos(Mp) - 0.0060 * E * math.cos(Mp + M) + 0.0041 * E * math.cos(Mp - M))
    W = abs(math.cos(F1))
    gamma = (P * math.cos(F1) + Q * math.sin(F1)) * (1.0 - 0.0048 * W)
    u = (0.0059 + 0.0046 * E * math.cos(M) - 0.0182 * math.cos(Mp)
         + 0.0004 * math.cos(2 * Mp) - 0.0005 * math.cos(M + Mp))

    yr_est = 2000.0 + (JDE_max - 2451545.0) / 365.25
    jd_max_ut = JDE_max - delta_t_mooncalc6(yr_est) / 86400.0
    dt_max_wib = jd_to_datetime(jd_max_ut) + timedelta(hours=7)

    if is_solar:
        mag = (1.5433 + u - abs(gamma)) / (0.5461 + 2.0 * u)
        semi_dur_min = (60.0 / 0.546) * math.sqrt(max(0.0, (1.5433 + u) ** 2 - gamma ** 2))
        t_start = dt_max_wib - timedelta(minutes=semi_dur_min)
        t_end = dt_max_wib + timedelta(minutes=semi_dur_min)
        return {
            "t_p1": t_start, "t_u1": None, "t_u2": None, "t_max": dt_max_wib,
            "t_u3": None, "t_u4": None, "t_p4": t_end, "mag": round(mag, 4),
        }
    else:
        mag_pen = (1.5573 + u - abs(gamma)) / 0.5450
        mag_umb = (1.0128 - u - abs(gamma)) / 0.5450
        n = 0.5458 + 0.0400 * math.cos(Mp)
        t_p_min = (60.0 / n) * math.sqrt(max(0.0, (1.5573 + u) ** 2 - gamma ** 2))
        t_u_min = (60.0 / n) * math.sqrt(max(0.0, (1.0128 - u) ** 2 - gamma ** 2)) if mag_umb > 0 else 0.0
        t_tot_min = (60.0 / n) * math.sqrt(max(0.0, (0.4678 - u) ** 2 - gamma ** 2)) if mag_umb >= 1.0 else 0.0
        return {
            "t_p1": dt_max_wib - timedelta(minutes=t_p_min),
            "t_u1": dt_max_wib - timedelta(minutes=t_u_min) if mag_umb > 0 else None,
            "t_u2": dt_max_wib - timedelta(minutes=t_tot_min) if mag_umb >= 1.0 else None,
            "t_max": dt_max_wib,
            "t_u3": dt_max_wib + timedelta(minutes=t_tot_min) if mag_umb >= 1.0 else None,
            "t_u4": dt_max_wib + timedelta(minutes=t_u_min) if mag_umb > 0 else None,
            "t_p4": dt_max_wib + timedelta(minutes=t_p_min),
            "mag": round(mag_umb if mag_umb > 0 else mag_pen, 4),
        }

def generate_eclipses_2028_mooncalc() -> list:
    """4 Gerhana Tahun 2028 M (lunasi k=347, 347.5, 353, 353.5)."""
    events = [
        ("1. Gerhana Matahari Cincin (26 Januari 2028)", 347.0, True),
        ("2. Gerhana Bulan Sebagian (06 Juli 2028)", 352.5, False),
        ("3. Gerhana Matahari Total (22 Juli 2028)", 353.0, True),
        ("4. Gerhana Bulan Total (31 Desember 2028 - 01 Januari 2029)", 358.5, False),
    ]
    out = []
    for title, k_val, is_sol in events:
        d = _besselian_eclipse_details(k_val, is_sol)
        fmt_dt = lambda x: f"{HARI_ID[x.weekday()]}, {format_tanggal_tanpa_hari(x)} {x.strftime('%H:%M:%S WIB')}" if x else "-"
        cells_gerhana = [
            "Moon Calc",
            fmt_dt(d["t_p1"]),
            fmt_dt(d["t_u1"]),
            fmt_dt(d["t_u2"]),
            fmt_dt(d["t_max"]),
            fmt_dt(d["t_u3"]),
            fmt_dt(d["t_u4"]),
            fmt_dt(d["t_p4"]),
            d["mag"],
        ]
        out.append({
            "Peristiwa": title,
            "P1_Kontak1": cells_gerhana[1],
            "U1_Sebagian_Mulai": cells_gerhana[2],
            "U2_Total_Mulai": cells_gerhana[3],
            "Puncak_Gerhana": cells_gerhana[4],
            "U3_Total_Akhir": cells_gerhana[5],
            "U4_Sebagian_Akhir": cells_gerhana[6],
            "P4_Kontak_Akhir": cells_gerhana[7],
            "Magnitudo": d["mag"],
            "Cells": cells_gerhana,
            "TSV_From_C": "\t".join(str(x) for x in cells_gerhana),
            "TSV_From_D": "\t".join(str(x) for x in cells_gerhana[1:]),
        })
    return out

# ==============================================================================
# 5. INJEKSI OTOMATIS KE FILE BLANKO RESMI KEMENAG (.XLSX)
# ==============================================================================
def fill_kemenag_blanko_xlsx(blanko_bytes: bytes, rows_1448: list, rows_2028: list, eclipses_2028: list) -> bytes:
    wb = openpyxl.load_workbook(io.BytesIO(blanko_bytes))

    if "2028" in wb.sheetnames:
        ws28 = wb["2028"]
        mc_rows = [r for r in range(1, ws28.max_row + 1) if str(ws28.cell(r, 3).value or "").strip().lower() == "moon calc"]
        for idx, r_idx in enumerate(mc_rows):
            if idx < len(rows_2028):
                for offset, val in enumerate(rows_2028[idx]["Cells_21"]):
                    ws28.cell(r_idx, 3 + offset).value = val

    if "Rmdn,Sywl,Zul 1448" in wb.sheetnames:
        ws48 = wb["Rmdn,Sywl,Zul 1448"]
        mc_rows = [r for r in range(1, ws48.max_row + 1) if str(ws48.cell(r, 3).value or "").strip().lower() == "moon calc"]
        for idx, r_idx in enumerate(mc_rows):
            if idx < len(rows_1448):
                for offset, val in enumerate(rows_1448[idx]["Cells_26"]):
                    ws48.cell(r_idx, 3 + offset).value = val

    if "Gerhana" in wb.sheetnames:
        wsg = wb["Gerhana"]
        mc_rows = [r for r in range(1, wsg.max_row + 1) if str(wsg.cell(r, 3).value or "").strip().lower() == "moon calc"]
        for idx, r_idx in enumerate(mc_rows):
            if idx < len(eclipses_2028):
                for offset, val in enumerate(eclipses_2028[idx]["Cells"]):
                    wsg.cell(r_idx, 3 + offset).value = val

    out = io.BytesIO()
    wb.save(out)
    out.seek(0)
    return out.getvalue()
