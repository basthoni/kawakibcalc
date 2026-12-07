import io
import math
from datetime import datetime, timedelta, timezone
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference

# ==============================================================================
# DATA REFERENSI 24 TITIK PESISIR EKSTREM INDONESIA (ELEVASI 0 MDPL)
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

HARI_ID = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Ahad"]
BULAN_ID = [
    "", "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember"
]

# Seed awal sebelum tahun 2028: 29 Jumadil Akhir 1449 H = Selasa, 28 Desember 2027
DEFAULT_SEED = {
    "hijri_month_idx": 5,       # 0-indexed: 5 = Jumadil Akhir
    "hijri_year": 1449,
    "prev_tgl_29": datetime(2027, 11, 28),
    "seed_tgl_29": datetime(2027, 12, 28),
}

# ==============================================================================
# UTILITAS KONVERSI SUDUT, WAKTU, DAN FORMAT KEMENAG
# ==============================================================================

def deg2rad(d: float) -> float:
    return d * math.pi / 180.0

def rad2deg(r: float) -> float:
    return r * 180.0 / math.pi

def norm360(d: float) -> float:
    return d % 360.0

def norm180(d: float) -> float:
    return (d + 180.0) % 360.0 - 180.0

def format_tanggal_id(dt: datetime) -> str:
    return f"{HARI_ID[dt.weekday()]}, {dt.day:02d} {BULAN_ID[dt.month]} {dt.year}"

def split_dms(deg_val: float, sec_decimals: int = 2):
    """Memecah derajat desimal menjadi (Tanda, D, M, S, string DMS) sesuai format Kemenag."""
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

def format_duration_hms(hours_val):
    if hours_val is None:
        return "-"
    sign = "-" if hours_val < 0 else ""
    tot_sec = round(abs(hours_val) * 3600.0)
    hh = tot_sec // 3600
    mm = (tot_sec % 3600) // 60
    ss = tot_sec % 60
    return f"{sign}{hh:02d}j {mm:02d}m {ss:02d}d"

def datetime_to_jd(dt_utc: datetime) -> float:
    if dt_utc.tzinfo is not None:
        dt_utc = dt_utc.astimezone(timezone.utc).replace(tzinfo=None)
    y, m = dt_utc.year, dt_utc.month
    day_frac = (
        dt_utc.day
        + dt_utc.hour / 24.0
        + dt_utc.minute / 1440.0
        + (dt_utc.second + dt_utc.microsecond / 1e6) / 86400.0
    )
    if m <= 2:
        y -= 1
        m += 12
    A = y // 100
    B = 2 - A + (A // 4)
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + day_frac + B - 1524.5

def jd_to_datetime(jd: float) -> datetime:
    jd += 0.5
    Z = int(jd)
    F = jd - Z
    if Z < 2299161:
        A = Z
    else:
        alpha = int((Z - 1867216.25) / 36524.25)
        A = Z + 1 + alpha - (alpha // 4)
    B = A + 1524
    C = int((B - 122.1) / 365.25)
    D = int(365.25 * C)
    E = int((B - D) / 30.6001)
    day_float = B - D - int(30.6001 * E) + F
    day = int(day_float)
    frac = day_float - day
    month = E - 1 if E < 14 else E - 13
    year = C - 4716 if month > 2 else C - 4715
    total_seconds = round(frac * 86400.0)
    return datetime(year, month, day, tzinfo=timezone.utc) + timedelta(seconds=total_seconds)

def delta_t_seconds(year_decimal: float) -> float:
    t = year_decimal - 2000.0
    return 62.92 + 0.32217 * t + 0.005589 * (t ** 2)

def jd_ut_to_jde(jd_ut: float) -> float:
    year_est = 2000.0 + (jd_ut - 2451545.0) / 365.25
    return jd_ut + delta_t_seconds(year_est) / 86400.0

# ==============================================================================
# INTI ALGORITMA EPHEMERIS JEAN MEEUS (ELP-2000/82 & VSOP87)
# ==============================================================================

def nutation_and_obliquity(T: float):
    T2, T3 = T * T, T * T * T
    Omega = deg2rad(norm360(125.04452 - 1934.136261 * T + 0.0020708 * T2 + T3 / 450000.0))
    L = deg2rad(norm360(280.4665 + 36000.7698 * T))
    Lp = deg2rad(norm360(218.3165 + 481267.8813 * T))
    dpsi = (-17.20 * math.sin(Omega) - 1.32 * math.sin(2 * L) - 0.23 * math.sin(2 * Lp) + 0.21 * math.sin(2 * Omega)) / 3600.0
    deps = (9.20 * math.cos(Omega) + 0.57 * math.cos(2 * L) + 0.10 * math.cos(2 * Lp) - 0.09 * math.cos(2 * Omega)) / 3600.0
    eps0 = (23 * 3600.0 + 26 * 60.0 + 21.448 - 46.8150 * T - 0.00059 * T2 + 0.001813 * T3) / 3600.0
    return dpsi, deps, eps0 + deps

def greenwich_apparent_sidereal_time(jd_ut: float, dpsi: float, eps: float) -> float:
    T = (jd_ut - 2451545.0) / 36525.0
    theta0 = (
        280.46061837
        + 360.98564736629 * (jd_ut - 2451545.0)
        + 0.000387933 * (T ** 2)
        - (T ** 3) / 38710000.0
    )
    return norm360(theta0 + dpsi * math.cos(deg2rad(eps)))

def solar_geocentric(jde: float) -> dict:
    T = (jde - 2451545.0) / 36525.0
    T2 = T * T
    L0 = norm360(280.46646 + 36000.76983 * T + 0.0003032 * T2)
    M = norm360(357.52911 + 35999.05029 * T - 0.0001537 * T2)
    e = 0.016708634 - 0.000042037 * T - 0.0000001267 * T2
    M_rad = deg2rad(M)
    C = (
        (1.914602 - 0.004817 * T - 0.000014 * T2) * math.sin(M_rad)
        + (0.019993 - 0.000101 * T) * math.sin(2 * M_rad)
        + 0.000289 * math.sin(3 * M_rad)
    )
    true_lon = norm360(L0 + C)
    R_au = (1.000001018 * (1.0 - e * e)) / (1.0 + e * math.cos(deg2rad(M + C)))
    Omega = deg2rad(norm360(125.04 - 1934.136 * T))
    app_lon = norm360(true_lon - 0.00569 - 0.00478 * math.sin(Omega))
    dpsi, deps, eps = nutation_and_obliquity(T)
    eps_r, lon_r = deg2rad(eps), deg2rad(app_lon)
    ra = norm360(rad2deg(math.atan2(math.cos(eps_r) * math.sin(lon_r), math.cos(lon_r))))
    dec = rad2deg(math.asin(math.sin(eps_r) * math.sin(lon_r)))
    return {
        "app_lon": app_lon,
        "ra": ra,
        "dec": dec,
        "dist_au": R_au,
        "hp": (8.794 / 3600.0) / R_au,
        "sd": (959.63 / 3600.0) / R_au,
        "eps": eps,
        "dpsi": dpsi,
    }

MOON_LR_TERMS = [
    (0,0,1,0,6288774,-20905355),(2,0,-1,0,1274027,-3699111),(2,0,0,0,658314,-2955968),
    (0,0,2,0,213618,-569925),(0,1,0,0,-185116,48888),(0,0,0,2,-114332,-3149),
    (2,0,-2,0,58793,246158),(2,-1,-1,0,57066,-152138),(2,0,1,0,53322,-170733),
    (2,-1,0,0,45758,-204586),(0,1,-1,0,-40923,-129620),(1,0,0,0,-34720,108743),
    (0,1,1,0,-30383,104755),(2,0,0,-2,15327,10321),(0,0,1,2,-12528,0),
    (0,0,1,-2,10980,79661),(4,0,-1,0,10675,-34782),(0,0,3,0,10034,-23210),
    (4,0,-2,0,8548,-21636),(2,1,-1,0,-7888,24208),(2,1,0,0,-6766,30824),
    (1,0,-1,0,-5163,-8379),(1,1,0,0,4987,-16675),(2,-1,1,0,4036,-12831),
    (2,0,2,0,3994,-10445),(4,0,0,0,3861,-11650),(2,0,-3,0,3665,14403),
    (0,1,-2,0,-2689,-7003),(2,0,-1,2,-2602,0),(2,-1,-2,0,2390,10056),
    (1,0,1,0,-2348,6322),(2,-2,0,0,2236,-9884),(0,1,2,0,-2120,5751),
    (0,2,0,0,-2069,0),(2,-2,-1,0,2048,-4950),(2,0,1,-2,-1773,4130),
    (2,0,0,2,-1595,0),(4,-1,-1,0,1215,-3958),(0,0,2,2,-1110,0),
    (3,0,-1,0,-892,3258),(2,1,1,0,-810,2616),(4,-1,-2,0,759,-1897),
    (0,2,-1,0,-713,-2117),(2,2,-1,0,-700,2354),(2,1,-2,0,691,0),
    (2,-1,0,-2,596,0),(4,0,1,0,549,-1423),(0,0,4,0,537,-1117),
    (4,-1,0,0,520,-1571),(1,0,-2,0,-487,-1739),(2,1,0,-2,-399,0),
    (0,0,2,-2,-381,-4421),(1,1,1,0,351,0),(3,0,-2,0,-340,0),
    (4,0,-3,0,330,0),(2,-1,2,0,327,0),(0,2,1,0,-323,1165),
    (1,1,-1,0,299,0),(2,0,3,0,294,0),(2,0,-1,-2,0,8752),
]

MOON_B_TERMS = [
    (0,0,0,1,5128122),(0,0,1,1,280602),(0,0,1,-1,277693),(2,0,0,-1,173237),
    (2,0,-1,1,55413),(2,0,-1,-1,46271),(2,0,0,1,32573),(0,0,2,1,17198),
    (2,0,1,-1,9266),(0,0,2,-1,8822),(2,-1,0,-1,8216),(2,0,-2,-1,4324),
    (2,0,1,1,4200),(2,1,0,-1,-3359),(2,-1,-1,1,2463),(2,-1,0,1,2211),
    (2,-1,-1,-1,2065),(0,1,-1,-1,-1870),(4,0,-1,-1,1828),(0,1,0,1,-1794),
    (0,0,0,3,-1749),(0,1,-1,1,-1565),(1,0,0,1,-1491),(0,1,1,1,-1475),
    (0,1,1,-1,-1410),(0,1,0,-1,-1344),(1,0,0,-1,-1335),(0,0,3,1,1107),
    (4,0,0,-1,1021),(4,0,-1,1,833),(0,0,1,-3,777),(4,0,-2,1,671),
    (2,0,0,-3,607),(2,0,2,-1,596),(2,-1,1,-1,491),(2,0,-2,1,-451),
    (0,0,3,-1,439),(2,0,2,1,422),(2,0,-3,-1,421),(2,1,-1,1,-366),
    (2,1,0,1,-351),(4,0,0,1,331),(2,-1,1,1,315),(2,-2,0,-1,302),
    (0,0,1,3,-283),(2,1,1,-1,-229),(1,1,0,-1,223),(1,1,0,1,223),
    (0,1,-2,-1,-220),(2,1,-1,-1,-220),(1,0,1,1,-185),(2,-1,-2,-1,181),
    (0,1,2,1,-177),(4,0,-2,-1,176),(4,-1,-1,-1,166),(1,0,1,-1,-164),
    (4,0,1,-1,132),(1,0,-1,-1,-119),(4,-1,0,-1,115),(2,-2,0,1,107),
]

def lunar_geocentric(jde: float) -> dict:
    T = (jde - 2451545.0) / 36525.0
    T2, T3, T4 = T * T, T ** 3, T ** 4
    Lp = norm360(218.3164477 + 481267.88123421 * T - 0.0015786 * T2 + T3 / 538841.0 - T4 / 65194000.0)
    D = norm360(297.8501921 + 445267.1114034 * T - 0.0018819 * T2 + T3 / 545868.0 - T4 / 113065000.0)
    M = norm360(357.5291092 + 35999.0502909 * T - 0.0001536 * T2 + T3 / 24490000.0)
    Mp = norm360(134.9633964 + 477198.8675055 * T + 0.0087414 * T2 + T3 / 69699.0 - T4 / 14712000.0)
    F = norm360(93.2720950 + 483202.0175233 * T - 0.0036539 * T2 - T3 / 3526000.0 + T4 / 863310000.0)
    A1 = deg2rad(norm360(119.75 + 131.849 * T))
    A2 = deg2rad(norm360(53.09 + 479264.290 * T))
    A3 = deg2rad(norm360(313.45 + 481266.484 * T))
    E = 1.0 - 0.002516 * T - 0.0000074 * T2
    E2 = E * E
    D_r, M_r, Mp_r, F_r, Lp_r = map(deg2rad, (D, M, Mp, F, Lp))

    sum_l, sum_r = 0.0, 0.0
    for d, m, mp, f, sl, sr in MOON_LR_TERMS:
        arg = d * D_r + m * M_r + mp * Mp_r + f * F_r
        mult = E if abs(m) == 1 else (E2 if abs(m) == 2 else 1.0)
        if sl:
            sum_l += sl * mult * math.sin(arg)
        if sr:
            sum_r += sr * mult * math.cos(arg)
    sum_l += 3958.0 * math.sin(A1) + 1962.0 * math.sin(Lp_r - F_r) + 318.0 * math.sin(A2)

    sum_b = 0.0
    for d, m, mp, f, sb in MOON_B_TERMS:
        arg = d * D_r + m * M_r + mp * Mp_r + f * F_r
        mult = E if abs(m) == 1 else (E2 if abs(m) == 2 else 1.0)
        sum_b += sb * mult * math.sin(arg)
    sum_b += (
        -2235.0 * math.sin(Lp_r) + 382.0 * math.sin(A3)
        + 175.0 * math.sin(A1 - F_r) + 175.0 * math.sin(A1 + F_r)
        + 127.0 * math.sin(Lp_r - Mp_r) - 115.0 * math.sin(Lp_r + Mp_r)
    )

    dpsi, deps, eps = nutation_and_obliquity(T)
    app_lon = norm360(Lp + sum_l / 1e6 + dpsi)
    lat = sum_b / 1e6
    dist_km = 385000.56 + sum_r / 1000.0
    lon_r, lat_r, eps_r = deg2rad(app_lon), deg2rad(lat), deg2rad(eps)
    ra = norm360(rad2deg(math.atan2(math.sin(lon_r) * math.cos(eps_r) - math.tan(lat_r) * math.sin(eps_r), math.cos(lon_r))))
    dec = rad2deg(math.asin(math.sin(lat_r) * math.cos(eps_r) + math.cos(lat_r) * math.sin(eps_r) * math.sin(lon_r)))
    hp_deg = rad2deg(math.asin(6378.14 / dist_km))
    sd_deg = 0.272481 * hp_deg
    return {
        "app_lon": app_lon,
        "lat": lat,
        "ra": ra,
        "dec": dec,
        "dist_km": dist_km,
        "hp": hp_deg,
        "sd": sd_deg,
    }

def true_new_moon_jd(k: int) -> float:
    T = k / 1236.85
    T2, T3, T4 = T * T, T ** 3, T ** 4
    JDE = 2451550.09766 + 29.530588861 * k + 0.00015437 * T2 - 0.000000150 * T3 + 0.00000000073 * T4
    E = 1.0 - 0.002516 * T - 0.0000074 * T2
    E2 = E * E
    M = deg2rad(norm360(2.5534 + 29.10535670 * k - 0.0000014 * T2 - 0.00000011 * T3))
    Mp = deg2rad(norm360(201.5643 + 385.81693528 * k + 0.0107582 * T2 + 0.00001238 * T3 - 0.000000058 * T4))
    F = deg2rad(norm360(160.7108 + 390.67050284 * k - 0.0016118 * T2 - 0.00000227 * T3 + 0.000000011 * T4))
    Omega = deg2rad(norm360(124.7746 - 1.56375588 * k + 0.0020672 * T2 + 0.00000215 * T3))
    A = [
        deg2rad(norm360(299.77 + 0.107408 * k - 0.009173 * T2)),
        deg2rad(norm360(251.88 + 0.016321 * k)),
        deg2rad(norm360(251.83 + 26.651886 * k)),
        deg2rad(norm360(349.42 + 36.412478 * k)),
        deg2rad(norm360(84.66 + 18.206239 * k)),
        deg2rad(norm360(141.74 + 53.303771 * k)),
        deg2rad(norm360(207.14 + 2.453732 * k)),
        deg2rad(norm360(154.84 + 7.306860 * k)),
        deg2rad(norm360(34.52 + 27.261239 * k)),
        deg2rad(norm360(207.19 + 0.121824 * k)),
        deg2rad(norm360(291.34 + 1.844379 * k)),
        deg2rad(norm360(161.72 + 24.198154 * k)),
        deg2rad(norm360(239.56 + 25.513099 * k)),
        deg2rad(norm360(331.55 + 3.592518 * k)),
    ]
    corr = (
        -0.40720 * math.sin(Mp) + 0.17241 * E * math.sin(M) + 0.01608 * math.sin(2 * Mp)
        + 0.01039 * math.sin(2 * F) + 0.00739 * E * math.sin(Mp - M) - 0.00514 * E * math.sin(Mp + M)
        + 0.00208 * E2 * math.sin(2 * M) - 0.00111 * math.sin(Mp - 2 * F) - 0.00057 * math.sin(Mp + 2 * F)
        + 0.00056 * E * math.sin(2 * Mp + M) - 0.00042 * math.sin(3 * Mp) + 0.00042 * E * math.sin(M + 2 * F)
        + 0.00038 * E * math.sin(M - 2 * F) - 0.00024 * E * math.sin(2 * Mp - M) - 0.00017 * math.sin(Omega)
        - 0.00007 * math.sin(Mp + 2 * M) + 0.00004 * math.sin(2 * Mp - 2 * F) + 0.00004 * math.sin(3 * M)
        + 0.00003 * math.sin(Mp + M - 2 * F) + 0.00003 * math.sin(2 * Mp + 2 * F)
        - 0.00003 * math.sin(Mp + M + 2 * F) + 0.00003 * math.sin(Mp - M + 2 * F)
        - 0.00002 * math.sin(Mp - M - 2 * F) - 0.00002 * math.sin(3 * Mp + M) + 0.00002 * math.sin(4 * Mp)
    )
    add_c = (
        0.000325 * math.sin(A[0]) + 0.000165 * math.sin(A[1]) + 0.000164 * math.sin(A[2])
        + 0.000126 * math.sin(A[3]) + 0.000110 * math.sin(A[4]) + 0.000062 * math.sin(A[5])
        + 0.000060 * math.sin(A[6]) + 0.000056 * math.sin(A[7]) + 0.000047 * math.sin(A[8])
        + 0.000042 * math.sin(A[9]) + 0.000040 * math.sin(A[10]) + 0.000037 * math.sin(A[11])
        + 0.000035 * math.sin(A[12]) + 0.000023 * math.sin(A[13])
    )
    JDE_true = JDE + corr + add_c
    year_est = 2000.0 + (JDE_true - 2451545.0) / 365.25
    return JDE_true - delta_t_seconds(year_est) / 86400.0

def geocentric_to_horizontal_and_topocentric(
    ra_deg: float, dec_deg: float, hp_deg: float,
    lat_obs: float, lon_obs: float, elev_m: float, gast_deg: float
) -> dict:
    """
    Menghitung Tinggi Hakiki Pusat Piringan dan Tinggi Mar'i Pusat Piringan.
    Untuk titik pesisir 0 mdpl, elev_m = 0.0 sehingga dip = 0.
    """
    phi = deg2rad(lat_obs)
    lst = norm360(gast_deg + lon_obs)
    H = deg2rad(norm180(lst - ra_deg))
    dec = deg2rad(dec_deg)

    # 1. Tinggi Hakiki Pusat Piringan (Geocentric Altitude)
    sin_h0 = math.sin(phi) * math.sin(dec) + math.cos(phi) * math.cos(dec) * math.cos(H)
    h_geo = rad2deg(math.asin(max(-1.0, min(1.0, sin_h0))))

    # 2. Paralaks Toposentris (Meeus Bab 40)
    u = math.atan(0.99664719 * math.tan(phi))
    rho_sin_phi = 0.99664719 * math.sin(u) + (elev_m / 6378140.0) * math.sin(phi)
    rho_cos_phi = math.cos(u) + (elev_m / 6378140.0) * math.cos(phi)
    sin_pi = math.sin(deg2rad(hp_deg))
    denom = math.cos(dec) - rho_cos_phi * sin_pi * math.cos(H)
    d_alpha = math.atan2(-rho_cos_phi * sin_pi * math.sin(H), denom)
    ra_topo = norm360(ra_deg + rad2deg(d_alpha))
    H_topo = H - d_alpha
    dec_topo = math.atan2((math.sin(dec) - rho_sin_phi * sin_pi) * math.cos(d_alpha), denom)

    sin_ht = math.sin(phi) * math.sin(dec_topo) + math.cos(phi) * math.cos(dec_topo) * math.cos(H_topo)
    h_topo_true = rad2deg(math.asin(max(-1.0, min(1.0, sin_ht))))
    az_south = rad2deg(math.atan2(math.sin(H_topo), math.cos(H_topo) * math.sin(phi) - math.tan(dec_topo) * math.cos(phi)))
    az_north = norm360(az_south + 180.0)

    # 3. Refraksi Atmosfer Bennett (Meeus Bab 16)
    h_ref_in = max(-1.0, h_topo_true)
    R_deg = (1.02 / math.tan(deg2rad(h_ref_in + 10.3 / (h_ref_in + 5.11)))) / 60.0

    # 4. Kerendahan Ufuk / Dip (0.0 derajat pada elevasi 0 mdpl)
    dip_deg = 0.0293 * math.sqrt(max(0.0, elev_m))

    # 5. Tinggi Hilal Mar'i Pusat Piringan (tanpa dikurangi maupun ditambah SD Bulan)
    h_mari_pusat = h_topo_true + R_deg - dip_deg

    return {
        "h_geo": h_geo,
        "h_topo_true": h_topo_true,
        "h_mari_pusat": h_mari_pusat,
        "az_north": az_north,
        "ra_topo": ra_topo,
        "dec_topo": rad2deg(dec_topo),
        "refraction": R_deg,
        "dip": dip_deg,
    }

def angular_separation_deg(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    r1, d1, r2, d2 = map(deg2rad, (ra1, dec1, ra2, dec2))
    cos_sep = math.sin(d1) * math.sin(d2) + math.cos(d1) * math.cos(d2) * math.cos(r1 - r2)
    return rad2deg(math.acos(max(-1.0, min(1.0, cos_sep))))

def moon_illumination_pct(el_geo_deg: float, sun_dist_au: float, moon_dist_km: float) -> float:
    psi = deg2rad(el_geo_deg)
    R_km = sun_dist_au * 149597870.7
    i = math.atan2(R_km * math.sin(psi), moon_dist_km - R_km * math.cos(psi))
    return ((1.0 + math.cos(i)) / 2.0) * 100.0

def find_sunset_utc(date_local: datetime, lat_obs: float, lon_obs: float, elev_m: float = 0.0) -> float:
    dip_deg = 0.0293 * math.sqrt(max(0.0, elev_m))
    target_h = -(50.0 / 60.0) - dip_deg
    local_noon_utc = (
        datetime(date_local.year, date_local.month, date_local.day, 12, 0, 0, tzinfo=timezone.utc)
        - timedelta(hours=lon_obs / 15.0)
    )
    jd_a = datetime_to_jd(local_noon_utc + timedelta(hours=4.0))
    jd_b = datetime_to_jd(local_noon_utc + timedelta(hours=8.0))

    def f(jd_u):
        jde = jd_ut_to_jde(jd_u)
        sun = solar_geocentric(jde)
        gast = greenwich_apparent_sidereal_time(jd_u, sun["dpsi"], sun["eps"])
        topo = geocentric_to_horizontal_and_topocentric(sun["ra"], sun["dec"], sun["hp"], lat_obs, lon_obs, elev_m, gast)
        return topo["h_topo_true"] - target_h

    fa = f(jd_a)
    for _ in range(40):
        jm = 0.5 * (jd_a + jd_b)
        fm = f(jm)
        if fa * fm <= 0:
            jd_b = jm
        else:
            jd_a = jm
            fa = fm
    return 0.5 * (jd_a + jd_b)

def find_moonset_utc(jd_sunset_ut: float, lat_obs: float, lon_obs: float, elev_m: float = 0.0):
    dip_deg = 0.0293 * math.sqrt(max(0.0, elev_m))
    target_h = -(34.0 / 60.0) - dip_deg

    def f(jd_u):
        jde = jd_ut_to_jde(jd_u)
        sun = solar_geocentric(jde)
        moon = lunar_geocentric(jde)
        gast = greenwich_apparent_sidereal_time(jd_u, sun["dpsi"], sun["eps"])
        topo = geocentric_to_horizontal_and_topocentric(moon["ra"], moon["dec"], moon["hp"], lat_obs, lon_obs, elev_m, gast)
        return topo["h_topo_true"] - target_h

    if f(jd_sunset_ut) <= 0:
        return None
    jd_a, jd_b = jd_sunset_ut, jd_sunset_ut + (3.0 / 24.0)
    fa = f(jd_a)
    if fa * f(jd_b) > 0:
        return None
    for _ in range(35):
        jm = 0.5 * (jd_a + jd_b)
        fm = f(jm)
        if fa * fm <= 0:
            jd_b = jm
        else:
            jd_a = jm
            fa = fm
    return 0.5 * (jd_a + jd_b)

# ==============================================================================
# PERHITUNGAN PER MARKAZ & RANTAI KALENDER HIJRIAH BERANTAI
# ==============================================================================

def build_new_moon_pool(target_year: int):
    k_base = round((target_year - 1.2 - 2000.0) * 12.3685)
    return [(k, true_new_moon_jd(k)) for k in range(k_base, k_base + 30)]

def find_chained_ijtimak(new_moons_pool, prev_tgl_29: datetime, curr_tgl_29: datetime):
    """Mengunci jendela pencarian ijtimak mulai prev_tgl_29 + 28 hari."""
    anchor_start = prev_tgl_29 + timedelta(days=28)
    jd_target = datetime_to_jd(datetime(curr_tgl_29.year, curr_tgl_29.month, curr_tgl_29.day, 12, 0, 0, tzinfo=timezone.utc))
    jd_min = datetime_to_jd(datetime(anchor_start.year, anchor_start.month, anchor_start.day, 0, 0, 0, tzinfo=timezone.utc)) - 1.5
    candidates = [(k, jd) for k, jd in new_moons_pool if jd >= jd_min]
    return min(candidates, key=lambda x: abs(x[1] - jd_target))

def compute_point_hisab(
    pt: dict,
    curr_tgl_29: datetime,
    jd_nm: float,
    bulan_hijriah_label: str,
    force_0_mdpl: bool = True
) -> dict:
    elev = 0.0 if force_0_mdpl else float(pt.get("elev", 0.0))
    tz_h = int(pt.get("tz", 7))
    zona = pt.get("zona", {7: "WIB", 8: "WITA", 9: "WIT"}.get(tz_h, f"UTC+{tz_h}"))

    dt_nm_utc = jd_to_datetime(jd_nm)
    dt_nm_loc = dt_nm_utc + timedelta(hours=tz_h)

    jd_gh = find_sunset_utc(curr_tgl_29, pt["lat"], pt["lon"], elev)
    dt_gh_utc = jd_to_datetime(jd_gh)
    dt_gh_loc = dt_gh_utc + timedelta(hours=tz_h)

    jde = jd_ut_to_jde(jd_gh)
    sun = solar_geocentric(jde)
    moon = lunar_geocentric(jde)
    gast = greenwich_apparent_sidereal_time(jd_gh, sun["dpsi"], sun["eps"])

    s_topo = geocentric_to_horizontal_and_topocentric(sun["ra"], sun["dec"], sun["hp"], pt["lat"], pt["lon"], elev, gast)
    m_topo = geocentric_to_horizontal_and_topocentric(moon["ra"], moon["dec"], moon["hp"], pt["lat"], pt["lon"], elev, gast)

    el_geo = angular_separation_deg(sun["ra"], sun["dec"], moon["ra"], moon["dec"])
    el_topo = angular_separation_deg(s_topo["ra_topo"], s_topo["dec_topo"], m_topo["ra_topo"], m_topo["dec_topo"])
    beda_az = m_topo["az_north"] - s_topo["az_north"]
    umur_jam = (jd_gh - jd_nm) * 24.0

    jd_ms = find_moonset_utc(jd_gh, pt["lat"], pt["lon"], elev)
    mukts_jam = (jd_ms - jd_gh) * 24.0 if jd_ms is not None else None
    illum_pct = moon_illumination_pct(el_geo, sun["dist_au"], moon["dist_km"])

    after_ijtimak = jd_gh > jd_nm
    mabims_ok = after_ijtimak and (m_topo["h_mari_pusat"] >= 3.0) and (el_geo >= 6.4)
    wujud_ok = after_ijtimak and (m_topo["h_mari_pusat"] > 0.0)

    _, az_s_d, az_s_m, az_s_s, az_s_dms = split_dms(s_topo["az_north"])
    _, az_m_d, az_m_m, az_m_s, az_m_dms = split_dms(m_topo["az_north"])
    hh_sgn, hh_d, hh_m, hh_s, hh_dms = split_dms(m_topo["h_geo"])
    hm_sgn, hm_d, hm_m, hm_s, hm_dms = split_dms(m_topo["h_mari_pusat"])
    _, eg_d, eg_m, eg_s, eg_dms = split_dms(el_geo)
    _, et_d, et_m, et_s, et_dms = split_dms(el_topo)

    return {
        "Bulan_Hijriah": bulan_hijriah_label,
        "Tanggal_29": format_tanggal_id(curr_tgl_29),
        "Tanggal_29_ISO": curr_tgl_29.strftime("%Y-%m-%d"),
        "Kode": pt.get("kode", "CUSTOM"),
        "Markaz_Pesisir": pt["nama"],
        "Provinsi": pt.get("prov", "-"),
        "Lintang": pt["lat"],
        "Bujur": pt["lon"],
        "Elevasi_mdpl": int(elev),
        "Zona": zona,
        "Ijtimak_Lokal": dt_nm_loc.strftime("%Y-%m-%d %H:%M:%S"),
        "Ghurub_Lokal": dt_gh_loc.strftime("%H:%M:%S"),
        "Az_Mth_D": az_s_d, "Az_Mth_M": az_s_m, "Az_Mth_S": az_s_s, "Az_Mth_DMS": az_s_dms,
        "Az_Bln_D": az_m_d, "Az_Bln_M": az_m_m, "Az_Bln_S": az_m_s, "Az_Bln_DMS": az_m_dms,
        "Beda_Az_Deg": round(beda_az, 4),
        "h_Hakiki_Tanda": hh_sgn, "h_Hakiki_D": hh_d, "h_Hakiki_M": hh_m, "h_Hakiki_S": hh_s,
        "h_Hakiki_DMS": hh_dms, "h_Hakiki_Deg": round(m_topo["h_geo"], 4),
        "h_Mari_Tanda": hm_sgn, "h_Mari_D": hm_d, "h_Mari_M": hm_m, "h_Mari_S": hm_s,
        "h_Mari_DMS": hm_dms, "h_Mari_Deg": round(m_topo["h_mari_pusat"], 4),
        "El_Geo_D": eg_d, "El_Geo_M": eg_m, "El_Geo_S": eg_s,
        "El_Geo_DMS": eg_dms, "El_Geo_Deg": round(el_geo, 4),
        "El_Topo_D": et_d, "El_Topo_M": et_m, "El_Topo_S": et_s,
        "El_Topo_DMS": et_dms, "El_Topo_Deg": round(el_topo, 4),
        "Umur_Hilal": format_duration_hms(umur_jam),
        "Mukts_Hilal": format_duration_hms(mukts_jam),
        "Iluminasi_Pct": round(illum_pct, 2),
        "Status_MABIMS": "MEMENUHI" if mabims_ok else "BELUM MEMENUHI",
        "Status_Wujud": "WUJUD" if wujud_ok else "BELUM WUJUD",
    }

def generate_chained_hijri_year(
    target_year: int = 2028,
    points_list: list = None,
    force_0_mdpl: bool = True,
    seed_cfg: dict = None
):
    """
    Menghasilkan rekapitulasi berantai seluruh bulan Hijriah pada `target_year` Masehi.
    Penentuan TANGGAL_29 berjalan berantai dari bulan sebelumnya + 28/29/30 hari.
    """
    if points_list is None:
        points_list = COASTAL_POINTS_0MDPL
    if seed_cfg is None:
        seed_cfg = DEFAULT_SEED

    nm_pool = build_new_moon_pool(target_year)
    curr_idx = seed_cfg["hijri_month_idx"]
    curr_year = seed_cfg["hijri_year"]
    prev_tgl_29 = seed_cfg["prev_tgl_29"]
    curr_tgl_29 = seed_cfg["seed_tgl_29"]

    # Jika target_year berbeda dari 2028, majukan rantai secara otomatis sampai menyentuh target_year
    max_steps = 60
    summary_rows = []
    all_detail_rows = []
    monthly_sheets_data = []

    for _ in range(max_steps):
        if curr_tgl_29.year > target_year:
            break

        m_name = HIJRI_MONTH_NAMES[curr_idx]
        _, jd_nm = find_chained_ijtimak(nm_pool, prev_tgl_29, curr_tgl_29)
        dt_nm_utc = jd_to_datetime(jd_nm)
        dt_nm_wib = dt_nm_utc + timedelta(hours=7)

        month_rows = [
            compute_point_hisab(pt, curr_tgl_29, jd_nm, f"{m_name} {curr_year} H", force_0_mdpl=force_0_mdpl)
            for pt in points_list
        ]

        any_mabims = any(r["Status_MABIMS"] == "MEMENUHI" for r in month_rows)
        count_mabims = sum(1 for r in month_rows if r["Status_MABIMS"] == "MEMENUHI")
        umur_bulan = 29 if any_mabims else 30

        next_idx = (curr_idx + 1) % 12
        next_year = curr_year + (1 if next_idx == 0 else 0)
        next_m_name = HIJRI_MONTH_NAMES[next_idx]
        tgl_1_next = curr_tgl_29 + timedelta(days=(1
