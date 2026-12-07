import streamlit as st
import pandas as pd
from datetime import datetime
from engine import (
    COASTAL_POINTS_0MDPL,
    HIJRI_MONTH_NAMES,
    DEFAULT_SEED,
    generate_chained_hijri_year,
    export_kemenag_excel_bytes,
    true_new_moon_jd,
    build_new_moon_pool,
    find_chained_ijtimak,
    compute_point_hisab,
    jd_to_datetime,
)

# ==============================================================================
# KONFIGURASI HALAMAN STREAMLIT
# ==============================================================================
st.set_page_config(
    page_title="KawakibCalc — Hisab Awal Bulan Kamariyah Kemenag RI",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .metric-card {
        background-color: #1E293B;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 14px 18px;
        margin-bottom: 10px;
    }
    .metric-title {
        font-size: 0.85rem;
        color: #94A3B8;
        margin-bottom: 4px;
    }
    .metric-value {
        font-size: 1.25rem;
        font-weight: 700;
        color: #F8FAFC;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🌙 KawakibCalc — Rekapitulasi Hisab Awal Bulan Kamariyah")
st.caption(
    "Algoritma Jean Meeus (ELP-2000/82 & VSOP87) • 24 Titik Pesisir Ekstrem Indonesia (Elevasi 0 mdpl) • "
    "Kriteria MABIMS (Tinggi Hilal Mar'i Pusat ≥ 3° & Elongasi Geosentrik ≥ 6,4°)"
)

# ==============================================================================
# SIDEBAR PENGATURAN
# ==============================================================================
with st.sidebar:
    st.header("⚙️ Parameter Hisab")
    target_year = st.number_input(
        "Tahun Masehi Target",
        min_value=2028,
        max_value=2040,
        value=2028,
        step=1,
        help="Perhitungan berjalan berantai dari seed akhir tahun 2027 (29 Rajab 1449 H = 28 Des 2027).",
    )
    force_0_mdpl = st.checkbox(
        "Kunci Elevasi Pesisir 0 mdpl (Standar Kemenag)",
        value=True,
        help="Menghilangkan efek kerendahan ufuk (dip = 0°) pada 24 titik pantai.",
    )

    st.divider()
    st.subheader("📍 Filter Wilayah / Markaz")
    zona_filter = st.multiselect(
        "Zona Waktu",
        options=["WIB", "WITA", "WIT"],
        default=["WIB", "WITA", "WIT"],
    )
    filtered_points = [p for p in COASTAL_POINTS_0MDPL if p["zona"] in zona_filter]
    if not filtered_points:
        filtered_points = COASTAL_POINTS_0MDPL
        st.warning("Minimal pilih satu zona waktu. Menampilkan seluruh 24 titik.")

    st.info(f"Jumlah Markaz Aktif: **{len(filtered_points)} titik pesisir**")

# ==============================================================================
# EKSEKUSI PERHITUNGAN BERANTAI (CACHED)
# ==============================================================================
@st.cache_data(show_spinner="Menghitung posisi Matahari & Bulan (Meeus) untuk 24 markaz...")
def run_hisab_year(year: int, points_tuple: tuple, lock_0_mdpl: bool):
    pts = [dict(p) for p in points_tuple]
    return generate_chained_hijri_year(
        target_year=year,
        points_list=pts,
        force_0_mdpl=lock_0_mdpl,
        seed_cfg=DEFAULT_SEED,
    )

points_key = tuple(tuple(sorted(p.items())) for p in filtered_points)
summary_rows, all_detail_rows, monthly_sheets_data = run_hisab_year(
    int(target_year), points_key, force_0_mdpl
)

df_summary = pd.DataFrame(summary_rows)
df_detail = pd.DataFrame(all_detail_rows)

# ==============================================================================
# TABS UTAMA APLIKASI
# ==============================================================================
tab1, tab2, tab3, tab4 = st.tabs([
    f"📋 Rekap Tabel Kemenag {target_year}",
    "🔍 Detail 24 Titik Pesisir per Bulan",
    "🧮 Kalkulator Markaz Kustom",
    "🗺️ Daftar 24 Koordinat Pesisir",
])

# ------------------------------------------------------------------------------
# TAB 1: REKAPITULASI STANDAR TABEL SINKRONISASI KEMENAG RI
# ------------------------------------------------------------------------------
with tab1:
    col_head, col_dl = st.columns([3, 1])
    with col_head:
        st.subheader(f"Rekap Hasil Perhitungan Ijtimak dan Tinggi Hilal Tahun {target_year} M")
    with col_dl:
        excel_bytes = export_kemenag_excel_bytes(
            target_year=int(target_year),
            points_list=filtered_points,
            force_0_mdpl=force_0_mdpl,
        )
        st.download_button(
            label=f"📥 Unduh Excel Kemenag {target_year} (.xlsx)",
            data=excel_bytes,
            file_name=f"Rekap_Hisab_Kemenag_{target_year}M.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
            use_container_width=True,
        )

    if not df_summary.empty:
        jml_imkan = int(df_summary["Status_MABIMS"].str.contains("IMKAN").sum())
        jml_istikmal = len(df_summary) - jml_imkan

        m1, m2, m3 = st.columns(3)
        m1.metric("Total Bulan Kamariyah", f"{len(df_summary)} Bulan")
        m2.metric("Imkan Rukyat (Umur 29 Hari)", f"{jml_imkan} Bulan")
        m3.metric("Istikmal (Umur 30 Hari)", f"{jml_istikmal} Bulan")

        display_cols = [
            "No",
            "Bulan_Kemenag",
            "Ijtimak_Hari",
            "Ijtimak_Tanggal",
            "Ijtimak_Jam_WIB",
            "Tanggal_29",
            "Terendah_Lokasi",
            "Terendah_Tinggi_DMS",
            "Terendah_Elong_DMS",
            "Tertinggi_Lokasi",
            "Tertinggi_Tinggi_DMS",
            "Tertinggi_Elong_DMS",
            "Awal_Bulan_Hari",
            "Awal_Bulan_Tanggal",
            "Status_MABIMS",
        ]
        rename_map = {
            "Bulan_Kemenag": "Bulan Hijriah",
            "Ijtimak_Hari": "Hari Ijtimak",
            "Ijtimak_Tanggal": "Tgl Ijtimak",
            "Ijtimak_Jam_WIB": "Jam Ijtimak (WIB)",
            "Tanggal_29": "Tanggal 29 (Rukyat)",
            "Terendah_Lokasi": "Lokasi Terendah",
            "Terendah_Tinggi_DMS": "Tinggi Terendah",
            "Terendah_Elong_DMS": "Elongasi Terendah",
            "Tertinggi_Lokasi": "Lokasi Tertinggi",
            "Tertinggi_Tinggi_DMS": "Tinggi Tertinggi",
            "Tertinggi_Elong_DMS": "Elongasi Tertinggi",
            "Awal_Bulan_Hari": "Hari Awal Bulan",
            "Awal_Bulan_Tanggal": "Tgl 1 Hijriah",
            "Status_MABIMS": "Keputusan MABIMS",
        }
        st.dataframe(
            df_summary[display_cols].rename(columns=rename_map),
            use_container_width=True,
            hide_index=True,
        )

# ------------------------------------------------------------------------------
# TAB 2: RINCIAN 24 MARKAZ PER BULAN HIJRIAH
# ------------------------------------------------------------------------------
with tab2:
    st.subheader("Rincian Parameter Hilal Saat Ghurub di Setiap Titik Pesisir")
    bulan_options = [s["Bulan_Kemenag"] for s in summary_rows]
    selected_bulan = st.selectbox("Pilih Bulan Hijriah:", options=bulan_options)

    selected_summary = next(s for s in summary_rows if s["Bulan_Kemenag"] == selected_bulan)
    df_bulan = df_detail[df_detail["Bulan_Hijriah"] == selected_summary["Bulan_Baru"]].copy()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Waktu Ijtimak (WIB)", f"{selected_summary['Ijtimak_Tanggal']} • {selected_summary['Ijtimak_Jam_WIB']}")
    c2.metric("Tanggal Rukyat (29)", selected_summary["Tanggal_29"])
    c3.metric("Awal Bulan (1 Hijriah)", selected_summary["Awal_Bulan_Lengkap"])
    c4.metric("Titik Memenuhi MABIMS", f"{selected_summary['Titik_Imkan']} Markaz")

    detail_cols = [
        "Kode",
        "Markaz_Pesisir",
        "Zona",
        "Ghurub_Lokal",
        "h_Hakiki_DMS",
        "h_Mari_DMS",
        "El_Geo_DMS",
        "Az_Mth_DMS",
        "Az_Bln_DMS",
        "Umur_Hilal",
        "Mukts_Hilal",
        "Iluminasi_Pct",
        "Status_MABIMS",
    ]
    st.dataframe(df_bulan[detail_cols], use_container_width=True, hide_index=True)

# ------------------------------------------------------------------------------
# TAB 3: KALKULATOR MARKAZ KUSTOM
# ------------------------------------------------------------------------------
with tab3:
    st.subheader("Hitung Posisi Hilal untuk Koordinat Markaz Kustom")
    with st.form("custom_markaz_form"):
        col1, col2, col3 = st.columns(3)
        with col1:
            custom_name = st.text_input("Nama Markaz / Pantai", value="Pantai Mangkang, Semarang")
            custom_date = st.date_input("Tanggal Rukyat (29 Hijriah)", value=datetime(2028, 1, 26))
        with col2:
            custom_lat = st.number_input("Lintang (Desimal, LS = negatif)", value=-6.9514, format="%.4f")
            custom_lon = st.number_input("Bujur (Desimal, BT = positif)", value=110.3358, format="%.4f")
        with col3:
            custom_elev = st.number_input("Elevasi (mdpl)", min_value=0.0, max_value=4000.0, value=0.0, step=1.0)
            custom_tz = st.selectbox("Zona Waktu", options=[7, 8, 9], format_func=lambda x: {7: "WIB (UTC+7)", 8: "WITA (UTC+8)", 9: "WIT (UTC+9)"}[x])

        submitted = st.form_submit_button("Hitung Data Ephemeris Hilal", type="primary")

    if submitted:
        dt_obs = datetime(custom_date.year, custom_date.month, custom_date.day)
        pool = build_new_moon_pool(custom_date.year)
        _, jd_nm_nearest = find_chained_ijtimak(pool, dt_obs - pd.Timedelta(days=29), dt_obs)
        pt_custom = {
            "kode": "CUSTOM",
            "nama": custom_name,
            "prov": "Kustom",
            "lat": custom_lat,
            "lon": custom_lon,
            "elev": custom_elev,
            "tz": custom_tz,
        }
        res = compute_point_hisab(pt_custom, dt_obs, jd_nm_nearest, "Observasi Kustom", force_0_mdpl=False)

        r1, r2, r3, r4 = st.columns(4)
        r1.metric("Ghurub Matahari", f"{res['Ghurub_Lokal']} {res['Zona']}")
        r2.metric("Tinggi Mar'i Pusat", res["h_Mari_DMS"])
        r3.metric("Elongasi Geosentrik", res["El_Geo_DMS"])
        r4.metric("Status MABIMS", res["Status_MABIMS"])

        st.json(res)

# ------------------------------------------------------------------------------
# TAB 4: REFERENSI 24 KOORDINAT PESISIR
# ------------------------------------------------------------------------------
with tab4:
    st.subheader("Daftar 24 Titik Pesisir Ekstrem Indonesia (Elevasi 0 mdpl)")
    df_ref = pd.DataFrame(COASTAL_POINTS_0MDPL)
    st.dataframe(df_ref, use_container_width=True, hide_index=True)
