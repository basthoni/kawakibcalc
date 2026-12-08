import io
import streamlit as st
import pandas as pd
import openpyxl
import engine as eng

st.set_page_config(
    page_title="MoonCalc 6.0 — Sinkronisasi Hisab Kemenag RI",
    page_icon="🌙",
    layout="wide",
)

st.title("🌙 MoonCalc 6.0 — Sinkronisasi Hisab Kalender Hijriah Kemenag RI")
st.caption(
    "Tugas Pembahas No. 20 (M. Basthoni) • Algoritma Klasik Moon Calculator v6.0 (Dr. Monzur Ahmed, Oct 2001) • "
    "Siap Copy-Paste 1-Klik ke Blanko Resmi Kemenag"
)

with st.sidebar:
    st.header("⚙️ Pengaturan Copy-Paste")
    start_col = st.radio(
        "Sel Awal Paste di Excel / Sheets:",
        options=[
            "Kolom D (HARI Ijtimak) — kolom C sudah tertulis 'Moon Calc'",
            "Kolom C (SISTEM) — menimpa mulai tulisan 'Moon Calc'",
        ],
        index=0,
    )
    from_c = start_col.startswith("Kolom C")

    with_symbols = st.checkbox(
        "Sertakan simbol derajat (04° 26' 14,12'')",
        value=False,
        help="Jika tidak dicentang, angka D, M, S disalin sebagai angka murni (-4 | 26 | 14.12).",
    )

    st.divider()
    st.header("🌐 Parameter MoonCalc 6.0")
    force_0_mdpl = st.checkbox("Kunci Elevasi Pesisir 0 mdpl", value=True)
    refraction = st.checkbox("Koreksi Refraksi Atmosfer", value=True)
    apparent_sunset = st.checkbox("Apparent Sunset (Tepi Atas Matahari)", value=True)
    temp_c = st.number_input("Suhu Udara (°C)", value=25.0, step=1.0)
    pressure_mb = st.number_input("Tekanan Udara (mb)", value=1010.0, step=5.0)

mc6_opts = {
    "refraction": refraction,
    "apparent_sunset": apparent_sunset,
    "temperature_c": float(temp_c),
    "pressure_mb": float(pressure_mb),
}

@st.cache_data(show_spinner="Menghitung MoonCalc 6.0 untuk 1448 H & 2028 M...")
def load_hilal_mooncalc_data(lock_0: bool, opts_tuple: tuple, symbols: bool, cache_ver: str = "v5"):
    opts_dict = dict(opts_tuple)
    return eng.generate_mooncalc_kemenag_all(
        force_0_mdpl=lock_0,
        options=opts_dict,
        with_dms_symbols=symbols,
    )

rows_1448, rows_2028, all_details = load_hilal_mooncalc_data(
    force_0_mdpl, tuple(sorted(mc6_opts.items())), with_symbols, "v5"
)

def _write_cell_safe(ws, row: int, col: int, value):
    for m_range in ws.merged_cells.ranges:
        if m_range.min_row <= row <= m_range.max_row and m_range.min_col <= col <= m_range.max_col:
            ws.cell(row=m_range.min_row, column=m_range.min_col).value = value
            return
    ws.cell(row=row, column=col).value = value

def build_filled_blanko_xlsx(template_bytes: bytes, eclipses_list: list) -> bytes:
    base_bytes = eng.fill_kemenag_template_excel(
        template_bytes=template_bytes,
        force_0_mdpl=force_0_mdpl,
        options=mc6_opts,
        with_dms_symbols=with_symbols,
    )
    wb = openpyxl.load_workbook(io.BytesIO(base_bytes))
    for sname in wb.sheetnames:
        if "gerhana" in sname.lower():
            ws = wb[sname]
            ecl_idx = 0
            for r_idx in range(1, ws.max_row + 1):
                val_c = ws.cell(row=r_idx, column=3).value
                if isinstance(val_c, str) and "moon" in val_c.lower() and "calc" in val_c.lower():
                    if ecl_idx < len(eclipses_list):
                        g_item = eclipses_list[ecl_idx]
                        cells_g = g_item.get("Cells", [])
                        for offset, cell_val in enumerate(cells_g):
                            _write_cell_safe(ws, r_idx, 3 + offset, cell_val)
                        ecl_idx += 1
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()

tab_2028, tab_1448, tab_gerhana_global, tab_gerhana_lokal, tab_xlsx, tab_ref = st.tabs([
    "📅 Sheet '2028' (12 Bulan)",
    "🌙 Sheet 'Rmdn,Sywl,Zul 1448'",
    "🌐 Gerhana Global 2028 (Format Persis)",
    "📍 Gerhana Lokal 2028 (Markaz)",
    "📥 Isi Otomatis File Blanko (.xlsx)",
    "📖 Rujukan & 24 Markaz",
])

with tab_2028:
    st.info("Klik ikon **Copy** di pojok kanan kotak kode bulan target, klik sel **Kolom D** (atau **Kolom C**) pada baris **`Moon Calc`** di sheet `2028`, lalu tekan **`Ctrl + V`**.")
    tsv_key_21 = "TSV_21_From_C" if from_c else "TSV_21_From_D"
    for i, r in enumerate(rows_2028, 1):
        with st.container(border=True):
            c1, c2, c3, c4 = st.columns([2, 2.6, 2.6, 2.2])
            c1.markdown(f"**{i}. {r['Bulan_Kemenag']}**")
            c1.caption(f"Ijtimak: {r['Ijtimak_Hari']}, {r['Ijtimak_Tanggal']} ({r['Ijtimak_Jam']})")
            c2.markdown(f"Terendah: **{r['Terendah_Lokasi']}**")
            c2.caption(f"h = `{r['Terendah_Tinggi_DMS']}` | El.Geo = `{r['Terendah_ElGeo_DMS']}`")
            c3.markdown(f"Tertinggi: **{r['Tertinggi_Lokasi']}**")
            c3.caption(f"h = `{r['Tertinggi_Tinggi_DMS']}` | El.Geo = `{r['Tertinggi_ElGeo_DMS']}`")
            c4.markdown(f"1 {r['Bulan_Kemenag']}: **{r['Awal_Bulan_Hari']}, {r['Awal_Bulan_Tanggal']}**")
            c4.caption(r["Status_MABIMS"])
            st.code(r[tsv_key_21], language="text")

with tab_1448:
    st.info("Format khusus 26 kolom (memuat **Elongasi Toposentrik** lalu **Elongasi Geosentrik**, tanpa kolom Tanggal 29) sesuai sheet **`Rmdn,Sywl,Zul 1448`**.")
    tsv_key_26 = "TSV_26_From_C" if from_c else "TSV_26_From_D"
    for i, r in enumerate(rows_1448, 1):
        with st.container(border=True):
            c1, c2, c3, c4 = st.columns([2, 2.6, 2.6, 2.2])
            c1.markdown(f"**{i}. {r['Bulan_Kemenag']}**")
            c1.caption(f"Ijtimak: {r['Ijtimak_Hari']}, {r['Ijtimak_Tanggal']} ({r['Ijtimak_Jam']})")
            c2.markdown(f"Terendah: **{r['Terendah_Lokasi']}**")
            c2.caption(f"h = `{r['Terendah_Tinggi_DMS']}` | Topo = `{r['Terendah_ElTopo_DMS']}` | Geo = `{r['Terendah_ElGeo_DMS']}`")
            c3.markdown(f"Tertinggi: **{r['Tertinggi_Lokasi']}**")
            c3.caption(f"h = `{r['Tertinggi_Tinggi_DMS']}` | Topo = `{r['Tertinggi_ElTopo_DMS']}` | Geo = `{r['Tertinggi_ElGeo_DMS']}`")
            c4.markdown(f"1 {r['Bulan_Kemenag']}: **{r['Awal_Bulan_Hari']}, {r['Awal_Bulan_Tanggal']}**")
            c4.caption(r["Status_MABIMS"])
            st.code(r[tsv_key_26], language="text")

with tab_gerhana_global:
    st.subheader("🌐 Katalog Hisab Gerhana Global 2028 M (Format Hisab Astronomis Persis)")
    st.caption(
        "Perhitungan Geosentris Global (UT, WIB, WITA, WIT), fase kontak global P1–P4 / C1–C2, "
        "koordinat puncak gerhana, wilayah cakupan global, serta baris siap copy-paste ke blanko Kemenag."
    )
    kat_filter = st.radio(
        "Filter Kategori Gerhana (Format PERSIS):",
        options=["Semua (5 Gerhana)", "Gerhana Bulan (3)", "Gerhana Matahari (2)"],
        horizontal=True,
    )
    eclipses_global = eng.generate_eclipses_2028_mooncalc()
    if kat_filter.startswith("Gerhana Bulan"):
        eclipses_global = [g for g in eclipses_global if g.get("Kategori") == "BULAN"]
    elif kat_filter.startswith("Gerhana Matahari"):
        eclipses_global = [g for g in eclipses_global if g.get("Kategori") == "MATAHARI"]

    tsv_key_g = "TSV_From_C" if from_c else "TSV_From_D"
    for idx_g, g in enumerate(eclipses_global, 1):
        is_lunar = g.get("Kategori") == "BULAN"
        ikon = "🌕" if is_lunar else "☀️"
        with st.container(border=True):
            top1, top2 = st.columns([2.6, 1.4])
            top1.markdown(f"### {ikon} {idx_g}. {g.get('Peristiwa', '-')}")
            top1.caption(
                f"📅 **{g.get('Tanggal_WIB', '-')}** • Perkiraan Hijriah: **{g.get('Tanggal_Hijriah', '-')}** • "
                f"Siklus Saros: **{g.get('Saros', '-')}**"
            )
            if "TERAMATI PENUH" in g.get("Visibilitas", ""):
                top2.success(f"🇮🇩 {g.get('Visibilitas', '-')}")
            elif "Teramati sebagai" in g.get("Visibilitas", ""):
                top2.warning(f"🇮🇩 {g.get('Visibilitas', '-')}")
            else:
                top2.info(f"🇮🇩 {g.get('Visibilitas', '-')}")

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Puncak Global (WIB)", g.get("Puncak_WIB", "-"), f"{g.get('Puncak_UT', '-')} UT")
            m2.metric(
                "Magnitudo Umbra / Sentral",
                f"{g.get('Magnitudo', '-')}",
                f"Penumbra: {g.get('Magnitudo_Penumbra', '-')}",
            )
            m3.metric("Nilai Gamma (γ)", f"{g.get('Gamma', '-')}", f"Saros {g.get('Saros', '-')}")
            if is_lunar:
                m4.metric(
                    "Durasi Totalitas / Umbra",
                    g.get("Durasi_Totalitas", "-") if g.get("Magnitudo", 0) >= 1.0 else g.get("Durasi_Umbra", "-"),
                    f"Penumbra: {g.get('Durasi_Penumbra', '-')}",
                )
            else:
                m4.metric(
                    "Koordinat Puncak Global",
                    g.get("Koordinat_Puncak", "-"),
                    f"Durasi Sentral: {g.get('Durasi_Umbra', '-')}",
                )

            st.markdown(f"**🌍 Wilayah Cakupan Global:** {g.get('Cakupan_Global', '-')}")
            st.markdown("**⏱️ Tabel Fase Kontak Gerhana Global (UT & Zona Waktu Indonesia):**")
            st.dataframe(pd.DataFrame(g.get("Kontak_Global", [])), use_container_width=True, hide_index=True)

            st.caption("📋 **Baris Siap Copy-Paste ke Sheet `Gerhana` Blanko Kemenag:**")
            st.code(g.get(tsv_key_g, ""), language="text")

with tab_gerhana_lokal:
    st.subheader("📍 Hisab Visibilitas Gerhana Lokal 2028 M (Toposentris Markaz)")
    markaz_map = {f"{p['kode']} — {p['nama']} ({p['zona']})": p for p in eng.COASTAL_POINTS_0MDPL}
    sel_markaz_label = st.selectbox(
        "Pilih Markaz Pengamatan Lokal:",
        options=list(markaz_map.keys()),
        index=9,  # Pantai Marina / Mangkang, Semarang
    )
    sel_markaz = markaz_map[sel_markaz_label]
    eclipses_lokal = eng.generate_eclipses_2028_mooncalc(markaz=sel_markaz)

    for idx_g, g in enumerate(eclipses_lokal, 1):
        ikon = "🌕" if g.get("Kategori") == "BULAN" else "☀️"
        status_mkz = g.get("Status_Markaz", "-")
        with st.container(border=True):
            h1, h2 = st.columns([2.5, 1.5])
            h1.markdown(f"### {ikon} {idx_g}. {g.get('Peristiwa', '-')} ({g.get('Tanggal_WIB', '-')})")
            if "TERAMATI PENUH" in status_mkz:
                h2.success(f"**{status_mkz}**")
            elif "TERAMATI SEBAGIAN" in status_mkz:
                h2.warning(f"**{status_mkz}**")
            else:
                h2.error(f"**{status_mkz}**")

            st.dataframe(pd.DataFrame(g.get("Kontak_Lokal", [])), use_container_width=True, hide_index=True)

with tab_xlsx:
    st.subheader("Isi Otomatis Seluruh Sheet pada File Blanko Kemenag (.xlsx)")
    up = st.file_uploader("Unggah file `16.18 - Rekap Hasil Sinkronisasi 2026.xlsx`:", type=["xlsx"])
    if up is not None:
        eclipses_default = eng.generate_eclipses_2028_mooncalc()
        out_bytes = build_filled_blanko_xlsx(up.getvalue(), eclipses_default)
        st.success("Selesai! Seluruh baris 'Moon Calc' di sheet '2028', 'Rmdn,Sywl,Zul 1448', dan 'Gerhana' telah terisi.")
        st.download_button(
            label="⬇️ Unduh File Blanko Kemenag Terisi MoonCalc (.xlsx)",
            data=out_bytes,
            file_name="16.18 - Rekap Hasil Sinkronisasi 2026 (MoonCalc Terisi).xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
        )

with tab_ref:
    st.subheader("Naskah Rujukan Sistem Hisab & Algoritma (Butir D Surat Tugas Kemenag)")
    st.code(
        "Sistem Hisab: Moon Calculator (MoonCalc) Version 6.0\n"
        "Penyusun: Dr. Monzur Ahmed (Rilis: 10 Oktober 2001)\n"
        "Rujukan Algoritma Utama: Jean Meeus, Astronomical Algorithms (Willmann-Bell, 1991/1999) & "
        "Peter Duffett-Smith, Practical Astronomy with your Calculator (Cambridge University Press).\n"
        "Spesifikasi Perhitungan: Koordinat Matahari dan Bulan toposentris dengan koreksi paralaks "
        "ellipsoid Bumi (f = 1/298.257), koreksi refraksi atmosfer standar (T = 25°C, P = 1010 mb), "
        "waktu terbenam Matahari/Bulan semu (apparent sunset: tepi atas piringan menyentuh ufuk pada elevasi 0 mdpl), "
        "serta evaluasi visibilitas hilal Yallop (1997/98) pada Best Time (Ts + 4/9 Lag) dan kriteria MABIMS (3° & 6,4°).",
        language="text",
    )
    df_det = pd.DataFrame(all_details)
    sel_b = st.selectbox("Lihat Rincian 24 Titik Pesisir (0 mdpl) per Bulan:", list(dict.fromkeys(df_det["Bulan_Kemenag"])))
    st.dataframe(df_det[df_det["Bulan_Kemenag"] == sel_b], use_container_width=True, hide_index=True)
