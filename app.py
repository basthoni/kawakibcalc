import io
import streamlit as st
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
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
def load_hilal_mooncalc_data(lock_0: bool, opts_tuple: tuple, symbols: bool, cache_ver: str = "v7"):
    opts_dict = dict(opts_tuple)
    return eng.generate_mooncalc_kemenag_all(
        force_0_mdpl=lock_0,
        options=opts_dict,
        with_dms_symbols=symbols,
    )

rows_1448, rows_2028, all_details = load_hilal_mooncalc_data(
    force_0_mdpl, tuple(sorted(mc6_opts.items())), with_symbols, "v7"
)

def _style_worksheet_header(ws, header_row: int = 1, max_col: int = 1):
    fill = PatternFill(start_color="0F766E", end_color="0F766E", fill_type="solid")
    font = Font(bold=True, color="FFFFFF")
    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for col_idx in range(1, max_col + 1):
        cell = ws.cell(row=header_row, column=col_idx)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border

def _auto_fit_columns(ws):
    for col in ws.columns:
        max_len = 0
        col_letter = col[0].column_letter
        for cell in col:
            val_str = str(cell.value or "")
            if len(val_str) > max_len:
                max_len = len(val_str)
        ws.column_dimensions[col_letter].width = min(max(max_len + 4, 12), 55)

def build_hilal_excel_bytes(rows_list: list, details_list: list, is_1448: bool = False) -> bytes:
    wb = openpyxl.Workbook()
    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    ws_main = wb.active
    ws_main.title = "Siap_Copas_1448H" if is_1448 else "Siap_Copas_2028M"

    if is_1448:
        headers = [
            "NO", "BULAN HIJRIAH",
            "SISTEM (Kolom C)", "HARI IJTIMAK (D)", "TANGGAL IJTIMAK (E)", "JAM IJTIMAK WIB (F)",
            "MARKAZ TERENDAH (G)", "h_RENDAH D (H)", "h_RENDAH M (I)", "h_RENDAH S (J)",
            "EL_TOPO_RENDAH D (K)", "EL_TOPO_RENDAH M (L)", "EL_TOPO_RENDAH S (M)",
            "EL_GEO_RENDAH D (N)", "EL_GEO_RENDAH M (O)", "EL_GEO_RENDAH S (P)",
            "MARKAZ TERTINGGI (Q)", "h_TINGGI D (R)", "h_TINGGI M (S)", "h_TINGGI S (T)",
            "EL_TOPO_TINGGI D (U)", "EL_TOPO_TINGGI M (V)", "EL_TOPO_TINGGI S (W)",
            "EL_GEO_TINGGI D (X)", "EL_GEO_TINGGI M (Y)", "EL_GEO_TINGGI S (Z)",
            "HARI 1 BULAN (AA)", "TANGGAL 1 BULAN (AB)",
        ]
        cells_key = "Cells_26"
    else:
        headers = [
            "NO", "BULAN HIJRIAH",
            "SISTEM (Kolom C)", "HARI IJTIMAK (D)", "TANGGAL IJTIMAK (E)", "JAM IJTIMAK WIB (F)",
            "TANGGAL 29 (G)",
            "MARKAZ TERENDAH (H)", "h_RENDAH D (I)", "h_RENDAH M (J)", "h_RENDAH S (K)",
            "EL_GEO_RENDAH D (L)", "EL_GEO_RENDAH M (M)", "EL_GEO_RENDAH S (N)",
            "MARKAZ TERTINGGI (O)", "h_TINGGI D (P)", "h_TINGGI M (Q)", "h_TINGGI S (R)",
            "EL_GEO_TINGGI D (S)", "EL_GEO_TINGGI M (T)", "EL_GEO_TINGGI S (U)",
            "HARI 1 BULAN (V)", "TANGGAL 1 BULAN (W)",
        ]
        cells_key = "Cells_21"

    ws_main.append(headers)
    _style_worksheet_header(ws_main, 1, len(headers))

    target_months = set()
    for idx, r in enumerate(rows_list, 1):
        b_name = r.get("Bulan_Kemenag", "-")
        target_months.add(b_name)
        row_vals = [idx, b_name] + list(r.get(cells_key, []))
        ws_main.append(row_vals)
        for c_i in range(1, len(headers) + 1):
            ws_main.cell(row=idx + 1, column=c_i).border = border

    _auto_fit_columns(ws_main)

    # Sheet 2: Rincian 24 Titik Pesisir (0 mdpl) untuk bulan-bulan terkait
    ws_det = wb.create_sheet(title="Rincian_24_Markaz")
    filtered_det = [d for d in details_list if d.get("Bulan_Kemenag") in target_months]
    if filtered_det:
        det_headers = list(filtered_det[0].keys())
        ws_det.append(det_headers)
        _style_worksheet_header(ws_det, 1, len(det_headers))
        for r_idx, d_row in enumerate(filtered_det, 2):
            ws_det.append([d_row.get(k, "") for k in det_headers])
            for c_i in range(1, len(det_headers) + 1):
                ws_det.cell(row=r_idx, column=c_i).border = border
        _auto_fit_columns(ws_det)

    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()

def build_eclipse_excel_bytes(eclipses_list: list, mode: str = "GLOBAL", markaz_name: str = "") -> bytes:
    wb = openpyxl.Workbook()
    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    ws_kemenag = wb.active
    ws_kemenag.title = "Siap_Copas_Kemenag"
    headers_k = [
        "NO",
        "PERISTIWA GERHANA",
        "SISTEM (Kolom C)",
        "HARI (Kolom D)",
        "TANGGAL (Kolom E)",
        "PUNCAK GERHANA (Kolom F)",
        "GAMMA (Kolom G)",
        "MAGNITUDO (Kolom H)",
        "VISIBILITAS / KETERANGAN (Kolom I)",
    ]
    ws_kemenag.append(headers_k)
    _style_worksheet_header(ws_kemenag, 1, len(headers_k))

    for idx, g in enumerate(eclipses_list, 1):
        ket_val = g.get("Visibilitas", "-") if mode == "GLOBAL" else g.get("Status_Markaz", "-")
        row_vals = [
            idx,
            g.get("Peristiwa", "-"),
            "Moon Calc",
            g.get("Hari", "-"),
            g.get("Tanggal", "-"),
            g.get("Puncak_WIB", "-"),
            g.get("Gamma", "-"),
            g.get("Magnitudo", "-"),
            ket_val,
        ]
        ws_kemenag.append(row_vals)
        for c_i in range(1, len(headers_k) + 1):
            ws_kemenag.cell(row=idx + 1, column=c_i).border = border

    _auto_fit_columns(ws_kemenag)

    ws_detail = wb.create_sheet(title="Rincian_Fase_Kontak")
    if mode == "GLOBAL":
        headers_d = [
            "Kode", "Peristiwa", "Tanggal (WIB)", "Hijriah", "Saros",
            "Fase Kontak", "Waktu UT", "Waktu WIB", "Waktu WITA", "Waktu WIT",
            "Gamma", "Magnitudo", "Durasi Total/Sentral", "Koordinat Puncak", "Cakupan Global",
        ]
    else:
        headers_d = [
            "Kode", "Markaz", "Peristiwa", "Tanggal (WIB)", "Status Markaz",
            "Fase Kontak", "Waktu UT", "Waktu Lokal", "Tinggi Toposentris", "Azimut", "Status Ufuk",
        ]
    ws_detail.append(headers_d)
    _style_worksheet_header(ws_detail, 1, len(headers_d))

    r_cur = 2
    for g in eclipses_list:
        kontak_list = g.get("Kontak_Global", []) if mode == "GLOBAL" else g.get("Kontak_Lokal", [])
        for k_row in kontak_list:
            if mode == "GLOBAL":
                vals = [
                    g.get("Kode", "-"),
                    g.get("Peristiwa", "-"),
                    g.get("Tanggal_WIB", "-"),
                    g.get("Tanggal_Hijriah", "-"),
                    g.get("Saros", "-"),
                    k_row.get("Fase", "-"),
                    k_row.get("Waktu_UT", "-"),
                    k_row.get("Waktu_WIB", "-"),
                    k_row.get("Waktu_WITA", "-"),
                    k_row.get("Waktu_WIT", "-"),
                    g.get("Gamma", "-"),
                    g.get("Magnitudo", "-"),
                    g.get("Durasi_Totalitas", "-") if g.get("Kategori") == "BULAN" else g.get("Durasi_Umbra", "-"),
                    g.get("Koordinat_Puncak", "-"),
                    g.get("Cakupan_Global", "-"),
                ]
            else:
                vals = [
                    g.get("Kode", "-"),
                    markaz_name,
                    g.get("Peristiwa", "-"),
                    g.get("Tanggal_WIB", "-"),
                    g.get("Status_Markaz", "-"),
                    k_row.get("Fase", "-"),
                    k_row.get("Waktu_UT", "-"),
                    k_row.get("Waktu_Lokal", "-"),
                    k_row.get("Tinggi", "-"),
                    k_row.get("Azimut", "-"),
                    k_row.get("Status", "-"),
                ]
            ws_detail.append(vals)
            for c_i in range(1, len(headers_d) + 1):
                ws_detail.cell(row=r_cur, column=c_i).border = border
            r_cur += 1

    _auto_fit_columns(ws_detail)

    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()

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
    top_2028_a, top_2028_b = st.columns([2.4, 1.6])
    top_2028_a.info("Klik ikon **Copy** di pojok kanan kotak kode bulan target, klik sel **Kolom D** (atau **Kolom C**) pada baris **`Moon Calc`** di sheet `2028`, lalu tekan **`Ctrl + V`**.")
    excel_2028_bytes = build_hilal_excel_bytes(rows_2028, all_details, is_1448=False)
    top_2028_b.download_button(
        label="⬇️ Download Excel Sheet '2028' (.xlsx)",
        data=excel_2028_bytes,
        file_name="MoonCalc_Rekap_2028_12_Bulan_Kemenag.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        type="primary",
        use_container_width=True,
    )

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
    top_1448_a, top_1448_b = st.columns([2.4, 1.6])
    top_1448_a.info("Format khusus 26 kolom (memuat **Elongasi Toposentrik** lalu **Elongasi Geosentrik**, tanpa kolom Tanggal 29) sesuai sheet **`Rmdn,Sywl,Zul 1448`**.")
    excel_1448_bytes = build_hilal_excel_bytes(rows_1448, all_details, is_1448=True)
    top_1448_b.download_button(
        label="⬇️ Download Excel 'Rmdn,Sywl,Zul 1448' (.xlsx)",
        data=excel_1448_bytes,
        file_name="MoonCalc_Rekap_Rmdn_Sywl_Zul_1448H_Kemenag.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        type="primary",
        use_container_width=True,
    )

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
        "koordinat puncak gerhana, wilayah cakupan global, serta file Excel siap copy-paste ke blanko Kemenag."
    )
    eclipses_global_all = eng.generate_eclipses_2028_mooncalc()

    col_f1, col_f2 = st.columns([2.2, 1.8])
    kat_filter = col_f1.radio(
        "Filter Kategori Gerhana (Format PERSIS):",
        options=["Semua (5 Gerhana)", "Gerhana Bulan (3)", "Gerhana Matahari (2)"],
        horizontal=True,
    )
    if kat_filter.startswith("Gerhana Bulan"):
        eclipses_global = [g for g in eclipses_global_all if g.get("Kategori") == "BULAN"]
    elif kat_filter.startswith("Gerhana Matahari"):
        eclipses_global = [g for g in eclipses_global_all if g.get("Kategori") == "MATAHARI"]
    else:
        eclipses_global = eclipses_global_all

    excel_global_bytes = build_eclipse_excel_bytes(eclipses_global, mode="GLOBAL")
    col_f2.download_button(
        label="⬇️ Download Excel Gerhana Global (.xlsx)",
        data=excel_global_bytes,
        file_name="MoonCalc_Gerhana_Global_2028_Kemenag.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        type="primary",
        use_container_width=True,
    )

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

    col_l1, col_l2 = st.columns([2.2, 1.8])
    sel_markaz_label = col_l1.selectbox(
        "Pilih Markaz Pengamatan Lokal:",
        options=list(markaz_map.keys()),
        index=9,  # Pantai Marina / Mangkang, Semarang
    )
    sel_markaz = markaz_map[sel_markaz_label]
    eclipses_lokal = eng.generate_eclipses_2028_mooncalc(markaz=sel_markaz)

    safe_mkz = sel_markaz["nama"].replace("/", "-").replace(",", "").replace(" ", "_")
    excel_lokal_bytes = build_eclipse_excel_bytes(eclipses_lokal, mode="LOKAL", markaz_name=sel_markaz["nama"])
    col_l2.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
    col_l2.download_button(
        label="⬇️ Download Excel Gerhana Lokal (.xlsx)",
        data=excel_lokal_bytes,
        file_name=f"MoonCalc_Gerhana_Lokal_2028_{safe_mkz}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        type="primary",
        use_container_width=True,
    )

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
