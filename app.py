import io
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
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
    "Sistem Multi-Tahun Otomatis (2025–2040 M) & Peta Visibilitas Hilal"
)

with st.sidebar:
    st.header("🗓️ Tahun Sinkronisasi")
    selected_masehi = st.selectbox(
        "Tahun Masehi (Sheet Tahunan & Gerhana):",
        options=list(range(2025, 2041)),
        index=3,  # Default: 2028
    )
    default_hijri_idx = min(max((selected_masehi - 2025) + 1446 - 1446, 0), 16)
    selected_hijri = st.selectbox(
        "Tahun Hijriah (Format 26 Kolom):",
        options=list(range(1446, 1463)),
        index=default_hijri_idx,
    )

    st.divider()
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

    dt_mode_label = st.selectbox(
        "Model ΔT (TT - UT):",
        options=["MoonCalc 6.0 Klasik (Polinomial 2001)", "Kalibrasi Manual / IERS (Detik)"],
        index=0,
    )
    dt_mode = "CUSTOM" if dt_mode_label.startswith("Kalibrasi") else "MC6"
    dt_custom = 69.5
    if dt_mode == "CUSTOM":
        dt_custom = st.number_input("Nilai ΔT (detik):", value=69.5, step=0.5)

mc6_opts = {
    "refraction": refraction,
    "apparent_sunset": apparent_sunset,
    "temperature_c": float(temp_c),
    "pressure_mb": float(pressure_mb),
    "delta_t_mode": dt_mode,
    "delta_t_custom": float(dt_custom),
}

@st.cache_data(show_spinner="Menghitung MoonCalc 6.0 Multi-Tahun...")
def load_multiyear_mooncalc(start_y: int, end_y: int, lock_0: bool, opts_tuple: tuple, symbols: bool, cache_ver: str = "v10"):
    opts_dict = dict(opts_tuple)
    return eng.generate_mooncalc_range(
        start_masehi_year=start_y,
        end_masehi_year=end_y,
        force_0_mdpl=lock_0,
        options=opts_dict,
        with_dms_symbols=symbols,
    )

min_scan_y = min(selected_masehi, selected_hijri + 578) - 1
max_scan_y = max(selected_masehi, selected_hijri + 579) + 1
all_records, all_details = load_multiyear_mooncalc(
    min_scan_y, max_scan_y, force_0_mdpl, tuple(sorted(mc6_opts.items())), with_symbols, "v10"
)

rows_masehi = [r for r in all_records if r["Masehi_Year"] == selected_masehi]
rows_hijri_all = [r for r in all_records if r["Hijri_Year"] == selected_hijri]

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

def build_hilal_excel_bytes(rows_list: list, details_list: list, sheet_label: str, is_26_col: bool = False) -> bytes:
    wb = openpyxl.Workbook()
    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    ws_main = wb.active
    ws_main.title = sheet_label[:31]

    if is_26_col:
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

def build_markaz_excel_bytes(details_list: list, selected_bulan: str = "") -> bytes:
    wb = openpyxl.Workbook()
    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    ws_all = wb.active
    ws_all.title = "Semua_Bulan_24_Markaz"
    if details_list:
        headers_all = list(details_list[0].keys())
        ws_all.append(headers_all)
        _style_worksheet_header(ws_all, 1, len(headers_all))
        for r_idx, row_d in enumerate(details_list, 2):
            ws_all.append([row_d.get(k, "") for k in headers_all])
            for c_i in range(1, len(headers_all) + 1):
                ws_all.cell(row=r_idx, column=c_i).border = border
        _auto_fit_columns(ws_all)

    if selected_bulan:
        ws_sel = wb.create_sheet(title="Bulan_Terpilih")
        sel_rows = [d for d in details_list if d.get("Bulan_Kemenag") == selected_bulan]
        if sel_rows:
            headers_sel = list(sel_rows[0].keys())
            ws_sel.append(headers_sel)
            _style_worksheet_header(ws_sel, 1, len(headers_sel))
            for r_idx, row_d in enumerate(sel_rows, 2):
                ws_sel.append([row_d.get(k, "") for k in headers_sel])
                for c_i in range(1, len(headers_sel) + 1):
                    ws_sel.cell(row=r_idx, column=c_i).border = border
            _auto_fit_columns(ws_sel)

    ws_pts = wb.create_sheet(title="Profil_24_Titik_Pesisir")
    pts_headers = ["Kode", "Nama Markaz Pesisir", "Provinsi", "Lintang (°)", "Bujur (°)", "Elevasi (mdpl)", "UTC Offset", "Zona Waktu"]
    ws_pts.append(pts_headers)
    _style_worksheet_header(ws_pts, 1, len(pts_headers))
    for r_idx, pt in enumerate(eng.COASTAL_POINTS_0MDPL, 2):
        ws_pts.append([
            pt.get("kode", ""), pt.get("nama", ""), pt.get("prov", ""),
            pt.get("lat", 0.0), pt.get("lon", 0.0), pt.get("elev", 0.0),
            pt.get("tz", 7), pt.get("zona", "WIB"),
        ])
        for c_i in range(1, len(pts_headers) + 1):
            ws_pts.cell(row=r_idx, column=c_i).border = border
    _auto_fit_columns(ws_pts)

    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()

def build_visibility_excel_bytes(grid_df: pd.DataFrame, markaz_df: pd.DataFrame, title_info: str) -> bytes:
    wb = openpyxl.Workbook()
    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    ws1 = wb.active
    ws1.title = "Evaluasi_24_Markaz_RI"
    if not markaz_df.empty:
        h1 = list(markaz_df.columns)
        ws1.append(h1)
        _style_worksheet_header(ws1, 1, len(h1))
        for r_idx, row_vals in enumerate(markaz_df.itertuples(index=False), 2):
            ws1.append(list(row_vals))
            for c_i in range(1, len(h1) + 1):
                ws1.cell(row=r_idx, column=c_i).border = border
        _auto_fit_columns(ws1)

    ws2 = wb.create_sheet(title="Grid_Peta_Visibilitas")
    if not grid_df.empty:
        h2 = list(grid_df.columns)
        ws2.append(h2)
        _style_worksheet_header(ws2, 1, len(h2))
        for r_idx, row_vals in enumerate(grid_df.itertuples(index=False), 2):
            ws2.append(list(row_vals))
            for c_i in range(1, len(h2) + 1):
                ws2.cell(row=r_idx, column=c_i).border = border
        _auto_fit_columns(ws2)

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
        "NO", "PERISTIWA GERHANA", "SISTEM (Kolom C)", "HARI (Kolom D)", "TANGGAL (Kolom E)",
        "PUNCAK GERHANA (Kolom F)", "GAMMA (Kolom G)", "MAGNITUDO (Kolom H)", "VISIBILITAS / KETERANGAN (Kolom I)",
    ]
    ws_kemenag.append(headers_k)
    _style_worksheet_header(ws_kemenag, 1, len(headers_k))

    for idx, g in enumerate(eclipses_list, 1):
        ket_val = g.get("Visibilitas", "-") if mode == "GLOBAL" else g.get("Status_Markaz", "-")
        row_vals = [
            idx, g.get("Peristiwa", "-"), "Moon Calc", g.get("Hari", "-"), g.get("Tanggal", "-"),
            g.get("Puncak_WIB", "-"), g.get("Gamma", "-"), g.get("Magnitudo", "-"), ket_val,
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
                    g.get("Kode", "-"), g.get("Peristiwa", "-"), g.get("Tanggal_WIB", "-"),
                    g.get("Tanggal_Hijriah", "-"), g.get("Saros", "-"), k_row.get("Fase", "-"),
                    k_row.get("Waktu_UT", "-"), k_row.get("Waktu_WIB", "-"), k_row.get("Waktu_WITA", "-"),
                    k_row.get("Waktu_WIT", "-"), g.get("Gamma", "-"), g.get("Magnitudo", "-"),
                    g.get("Durasi_Totalitas", "-") if g.get("Kategori") == "BULAN" else g.get("Durasi_Umbra", "-"),
                    g.get("Koordinat_Puncak", "-"), g.get("Cakupan_Global", "-"),
                ]
            else:
                vals = [
                    g.get("Kode", "-"), markaz_name, g.get("Peristiwa", "-"), g.get("Tanggal_WIB", "-"),
                    g.get("Status_Markaz", "-"), k_row.get("Fase", "-"), k_row.get("Waktu_UT", "-"),
                    k_row.get("Waktu_Lokal", "-"), k_row.get("Tinggi", "-"), k_row.get("Azimut", "-"),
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

(
    tab_masehi,
    tab_hijri,
    tab_vis_map,
    tab_gerhana_global,
    tab_gerhana_lokal,
    tab_xlsx,
    tab_ref,
) = st.tabs([
    f"📅 Sheet '{selected_masehi}' ({len(rows_masehi)} Bulan)",
    f"🌙 Sheet '{selected_hijri} H' (26 Kolom)",
    "🗺️ Peta Visibilitas Hilal",
    f"🌐 Gerhana Global {selected_masehi}",
    f"📍 Gerhana Lokal {selected_masehi}",
    "📥 Isi Otomatis Blanko (.xlsx)",
    "📖 Rujukan & 24 Markaz",
])

with tab_masehi:
    top_m1, top_m2 = st.columns([2.4, 1.6])
    top_m1.info(
        f"Rekap otomatis awal bulan Hijriah yang jatuh pada tahun Masehi **{selected_masehi}** (format 21 kolom). "
        "Klik **Copy** di pojok kanan kotak kode, lalu paste di sel **Kolom D** (atau **Kolom C**) baris **`Moon Calc`**."
    )
    excel_masehi_bytes = build_hilal_excel_bytes(
        rows_masehi, all_details, sheet_label=f"Siap_Copas_{selected_masehi}", is_26_col=False
    )
    top_m2.download_button(
        label=f"⬇️ Download Excel Sheet '{selected_masehi}' (.xlsx)",
        data=excel_masehi_bytes,
        file_name=f"MoonCalc_Rekap_{selected_masehi}_Kemenag.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        type="primary",
        use_container_width=True,
    )

    tsv_key_21 = "TSV_21_From_C" if from_c else "TSV_21_From_D"
    for i, r in enumerate(rows_masehi, 1):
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

with tab_hijri:
    col_h1, col_h2 = st.columns([2.4, 1.6])
    mode_hijri_filter = col_h1.radio(
        f"Filter Bulan Tahun {selected_hijri} H (Format 26 Kolom dengan Elongasi Toposentrik & Geosentrik):",
        options=["3 Bulan Krusial (Ramadhan, Syawal, Zulhijah)", "Semua 12 Bulan Hijriah"],
        horizontal=True,
    )
    if mode_hijri_filter.startswith("3 Bulan"):
        rows_hijri = [r for r in rows_hijri_all if r["Hijri_Month_Idx"] in (8, 9, 11)]
    else:
        rows_hijri = rows_hijri_all

    excel_hijri_bytes = build_hilal_excel_bytes(
        rows_hijri, all_details, sheet_label=f"Siap_Copas_{selected_hijri}H", is_26_col=True
    )
    col_h2.download_button(
        label=f"⬇️ Download Excel '{selected_hijri} H' (.xlsx)",
        data=excel_hijri_bytes,
        file_name=f"MoonCalc_Rekap_{selected_hijri}H_26Kolom_Kemenag.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        type="primary",
        use_container_width=True,
    )

    tsv_key_26 = "TSV_26_From_C" if from_c else "TSV_26_From_D"
    for i, r in enumerate(rows_hijri, 1):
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

with tab_vis_map:
    st.subheader("🗺️ Peta Visibilitas Hilal Interaktif Berdasarkan Kriteria Rukyat/Hisab")
    st.caption(
        "Visualisasi spasial sebaran visibilitas hilal saat Matahari terbenam (*apparent sunset*) berdasarkan kriteria pilihan "
        "beserta evaluasi posisi 24 titik pesisir Indonesia."
    )

    month_options_map = {f"{r['Bulan_Kemenag']} (Rukyat: {r['Tanggal_29']})": r for r in rows_masehi}
    if not month_options_map:
        month_options_map = {f"{r['Bulan_Kemenag']} (Rukyat: {r['Tanggal_29']})": r for r in all_records[:12]}

    vm_c1, vm_c2, vm_c3 = st.columns([2.2, 2.0, 1.8])
    sel_month_label = vm_c1.selectbox(
        "1. Pilih Awal Bulan Hijriah:",
        options=list(month_options_map.keys()),
    )
    sel_rec_map = month_options_map[sel_month_label]

    sel_criterion = vm_c2.selectbox(
        "2. Kriteria Visibilitas Hilal:",
        options=[
            "MABIMS (3° & 6.4°)",
            "Wujudul Hilal (h > 0°)",
            "Yallop (1997/98 — Parameter q)",
            "Odeh (2004 — Parameter V)",
            "Turki 2016 (h ≥ 5° & El.Topo ≥ 8°)",
        ],
        index=0,
    )

    sel_region = vm_c3.selectbox(
        "3. Cakupan Peta:",
        options=["Indonesia & Asia Tenggara", "Global (Seluruh Dunia)"],
        index=0,
    )

    obs_dt_map = sel_rec_map["Tanggal_29_DT"]
    grid_data = eng.compute_hilal_visibility_grid(
        obs_date=obs_dt_map,
        criterion=sel_criterion,
        region=sel_region,
        force_0_mdpl=force_0_mdpl,
        options=mc6_opts,
    )
    df_grid = pd.DataFrame(grid_data)

    markaz_month_rows = [d for d in all_details if d["Bulan_Kemenag"] == sel_rec_map["Bulan_Kemenag"]]
    df_mkz_map = pd.DataFrame(markaz_month_rows)

    def _eval_markaz_criterion(row_m):
        h_v = row_m["h_MoonCalc_Deg"]
        eg_v = row_m["El_Geo_Deg"]
        et_v = row_m["El_Topo_Deg"]
        q_v = row_m["Yallop_q"]
        v_v = row_m["Odeh_V"]
        u_v = row_m["Umur_Hilal_Jam"]
        if sel_criterion.startswith("MABIMS"):
            return "2 - Memenuhi MABIMS" if (u_v > 0 and h_v >= 3.0 and eg_v >= 6.4) else ("1 - Wujud Belum Imkan" if (u_v > 0 and h_v > 0) else "0 - Belum Wujud")
        if sel_criterion.startswith("Wujudul"):
            return "2 - Wujudul Hilal" if (u_v > 0 and h_v > 0) else "0 - Belum Wujud"
        if sel_criterion.startswith("Yallop"):
            return f"Zona {row_m['Yallop_Zona'].split(':')[0]} (q={q_v})"
        if sel_criterion.startswith("Odeh"):
            return f"Zona {row_m['Odeh_Zona'].split(':')[0]} (V={v_v})"
        return "2 - Memenuhi Turki 2016" if (u_v > 0 and h_v >= 5.0 and et_v >= 8.0) else ("1 - Wujud Belum Turki" if (u_v > 0 and h_v > 0) else "0 - Belum Wujud")

    if not df_mkz_map.empty:
        df_mkz_map["Evaluasi_Kriteria"] = df_mkz_map.apply(_eval_markaz_criterion, axis=1)

    color_discrete_map = {
        "0 - Istikmal (Di Bawah Ufuk / Sebelum Ijtimak)": "#DC2626",
        "0 - Belum Wujud (h ≤ 0° atau Sebelum Ijtimak)": "#DC2626",
        "0 - Di Bawah Ufuk / Sebelum Ijtimak": "#DC2626",
        "0 - Zona E/F (Tidak Terlihat)": "#DC2626",
        "0 - Zona D (Tidak Terlihat)": "#DC2626",
        "1 - Wujud Belum Imkan (0° < h < 3° atau El < 6,4°)": "#F59E0B",
        "1 - Wujud Belum Memenuhi Turki 2016": "#F59E0B",
        "1 - Zona C/D (Perlu Alat Optik)": "#F59E0B",
        "1 - Zona C (Alat Optik Saja)": "#F59E0B",
        "2 - Memenuhi MABIMS (Tinggi ≥ 3° & Elongasi ≥ 6,4°)": "#16A34A",
        "2 - Wujudul Hilal (Sudah Ijtimak & h > 0°)": "#16A34A",
        "2 - Memenuhi Turki 2016 (h ≥ 5° & El.Topo ≥ 8°)": "#16A34A",
        "2 - Zona B (Terlihat Jika Langit Cerah)": "#22C55E",
        "2 - Zona B (Optik / Mata Tajam)": "#22C55E",
        "3 - Zona A (Mudah Terlihat Mata Telanjang)": "#0F766E",
        "3 - Zona A (Mata Telanjang)": "#0F766E",
    }

    fig = px.scatter_geo(
        df_grid,
        lat="Lintang",
        lon="Bujur",
        color="Status_Kriteria",
        color_discrete_map=color_discrete_map,
        hover_name="Status_Kriteria",
        hover_data={
            "Lintang": True,
            "Bujur": True,
            "h_MoonCalc_DMS": True,
            "El_Geo_Deg": ":.2f",
            "El_Topo_Deg": ":.2f",
            "Umur_Hilal_Jam": ":.2f",
            "Yallop_q": ":.3f",
            "Odeh_V": ":.3f",
            "Status_Kriteria": False,
        },
        title=f"Peta Visibilitas Hilal {sel_rec_map['Bulan_Kemenag']} ({sel_rec_map['Tanggal_29']}) — Kriteria {sel_criterion}",
    )

    if not df_mkz_map.empty:
        fig.add_trace(
            go.Scattergeo(
                lat=df_mkz_map["Lintang"],
                lon=df_mkz_map["Bujur"],
                mode="markers",
                name="24 Markaz Pesisir RI",
                marker=dict(size=8, color="#0F172A", symbol="diamond", line=dict(width=1, color="#FFFFFF")),
                text=df_mkz_map["Markaz_Pesisir"] + " | h=" + df_mkz_map["h_MoonCalc_DMS"] + " | " + df_mkz_map["Evaluasi_Kriteria"],
                hoverinfo="text",
            )
        )

    if sel_region == "Indonesia & Asia Tenggara":
        fig.update_geos(
            center=dict(lat=-2.5, lon=118.0),
            projection_scale=4.2,
            showland=True,
            landcolor="#F1F5F9",
            showocean=True,
            oceancolor="#E0F2FE",
            showcountries=True,
            countrycolor="#94A3B8",
            showcoastlines=True,
            coastlinecolor="#64748B",
        )
    else:
        fig.update_geos(
            projection_type="natural earth",
            showland=True,
            landcolor="#F1F5F9",
            showocean=True,
            oceancolor="#E0F2FE",
            showcountries=True,
            countrycolor="#94A3B8",
            showcoastlines=True,
            coastlinecolor="#64748B",
        )

    fig.update_layout(
        height=540,
        margin=dict(l=10, r=10, t=50, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=-0.22, xanchor="center", x=0.5),
    )
    st.plotly_chart(fig, use_container_width=True)

    dl_v1, dl_v2 = st.columns([2.4, 1.6])
    dl_v1.info(
        f"**Ringkasan Ijtimak:** {sel_rec_map['Ijtimak_Hari']}, {sel_rec_map['Ijtimak_Tanggal']} pukul **{sel_rec_map['Ijtimak_Jam']}** • "
        f"**Kesimpulan MABIMS Nasional:** **{sel_rec_map['Status_MABIMS']}** (1 {sel_rec_map['Bulan_Kemenag']} = **{sel_rec_map['Awal_Bulan_Hari']}, {sel_rec_map['Awal_Bulan_Tanggal']}**)."
    )
    vis_excel_bytes = build_visibility_excel_bytes(df_grid, df_mkz_map, sel_rec_map["Bulan_Kemenag"])
    safe_b_name = sel_rec_map["Bulan_Kemenag"].replace(" ", "_")
    dl_v2.download_button(
        label="⬇️ Download Data Peta & 24 Markaz (.xlsx)",
        data=vis_excel_bytes,
        file_name=f"MoonCalc_Peta_Visibilitas_{safe_b_name}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        type="primary",
        use_container_width=True,
    )

    if not df_mkz_map.empty:
        st.markdown(f"**📋 Evaluasi Kriteria `{sel_criterion}` pada 24 Titik Pesisir Indonesia:**")
        cols_show = [
            "Kode", "Markaz_Pesisir", "Zona", "Ghurub_Lokal", "h_MoonCalc_DMS",
            "El_Geo_DMS", "El_Topo_DMS", "Umur_Hilal_Jam", "Yallop_q", "Odeh_V", "Evaluasi_Kriteria",
        ]
        st.dataframe(df_mkz_map[cols_show], use_container_width=True, hide_index=True)

with tab_gerhana_global:
    st.subheader(f"🌐 Katalog Hisab Gerhana Global {selected_masehi} M (Format Hisab Astronomis Persis)")
    st.caption(
        "Pemindaian otomatis seluruh gerhana Bulan & Matahari dalam tahun terpilih (UT, WIB, WITA, WIT), fase kontak global, "
        "koordinat puncak gerhana, serta file Excel siap copy-paste ke blanko Kemenag."
    )
    eclipses_global_all = eng.generate_eclipses_for_year(
        target_year=selected_masehi, options=mc6_opts, records_list=all_records
    )

    col_f1, col_f2 = st.columns([2.2, 1.8])
    n_bulan = sum(1 for g in eclipses_global_all if g.get("Kategori") == "BULAN")
    n_matahari = sum(1 for g in eclipses_global_all if g.get("Kategori") == "MATAHARI")
    kat_filter = col_f1.radio(
        f"Filter Kategori Gerhana {selected_masehi}:",
        options=[
            f"Semua ({len(eclipses_global_all)} Gerhana)",
            f"Gerhana Bulan ({n_bulan})",
            f"Gerhana Matahari ({n_matahari})",
        ],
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
        label=f"⬇️ Download Excel Gerhana Global {selected_masehi} (.xlsx)",
        data=excel_global_bytes,
        file_name=f"MoonCalc_Gerhana_Global_{selected_masehi}_Kemenag.xlsx",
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
            elif "Teramati" in g.get("Visibilitas", ""):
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
    st.subheader(f"📍 Hisab Visibilitas Gerhana Lokal {selected_masehi} M (Toposentris Markaz)")
    markaz_map = {f"{p['kode']} — {p['nama']} ({p['zona']})": p for p in eng.COASTAL_POINTS_0MDPL}

    col_l1, col_l2 = st.columns([2.2, 1.8])
    sel_markaz_label = col_l1.selectbox(
        "Pilih Markaz Pengamatan Lokal:",
        options=list(markaz_map.keys()),
        index=9,
    )
    sel_markaz = markaz_map[sel_markaz_label]
    eclipses_lokal = eng.generate_eclipses_for_year(
        target_year=selected_masehi, markaz=sel_markaz, options=mc6_opts, records_list=all_records
    )

    safe_mkz = sel_markaz["nama"].replace("/", "-").replace(",", "").replace(" ", "_")
    excel_lokal_bytes = build_eclipse_excel_bytes(eclipses_lokal, mode="LOKAL", markaz_name=sel_markaz["nama"])
    col_l2.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
    col_l2.download_button(
        label=f"⬇️ Download Excel Gerhana Lokal {selected_masehi} (.xlsx)",
        data=excel_lokal_bytes,
        file_name=f"MoonCalc_Gerhana_Lokal_{selected_masehi}_{safe_mkz}.xlsx",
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
            if "TERAMATI PENUH" in status_mkz or "TERAMATI DI" in status_mkz:
                h2.success(f"**{status_mkz}**")
            elif "TERAMATI SEBAGIAN" in status_mkz:
                h2.warning(f"**{status_mkz}**")
            else:
                h2.error(f"**{status_mkz}**")

            st.dataframe(pd.DataFrame(g.get("Kontak_Lokal", [])), use_container_width=True, hide_index=True)

with tab_xlsx:
    st.subheader("Isi Otomatis Seluruh Sheet pada File Blanko Kemenag (.xlsx) — Adaptif Semua Tahun")
    st.caption(
        "Mendukung file blanko Kemenag tahun mana pun: mesin otomatis membaca nama bulan & tahun di Kolom B, "
        "mendeteksi apakah tabel menggunakan format 21 kolom atau 26 kolom (dengan Elongasi Toposentrik), "
        "dan mengisi baris 'Moon Calc' termasuk sheet Gerhana."
    )
    up = st.file_uploader("Unggah file Blanko Rekap Sinkronisasi Kemenag (.xlsx):", type=["xlsx"])
    if up is not None:
        eclipses_for_fill = eng.generate_eclipses_for_year(
            target_year=selected_masehi, options=mc6_opts, records_list=all_records
        )
        out_bytes = eng.fill_kemenag_template_excel(
            template_bytes=up.getvalue(),
            force_0_mdpl=force_0_mdpl,
            options=mc6_opts,
            with_dms_symbols=with_symbols,
            start_year=min_scan_y,
            end_year=max_scan_y,
            eclipses_list=eclipses_for_fill,
        )
        base_fname = up.name.rsplit(".", 1)[0]
        st.success(f"Selesai! Seluruh baris 'Moon Calc' pada '{up.name}' telah diisi otomatis sesuai format kolom masing-masing sheet.")
        st.download_button(
            label="⬇️ Unduh File Blanko Kemenag Terisi MoonCalc (.xlsx)",
            data=out_bytes,
            file_name=f"{base_fname} (MoonCalc Terisi).xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
        )

with tab_ref:
    st.subheader(f"Naskah Rujukan Sistem Hisab & Algoritma (Tahun Sinkronisasi {selected_masehi} M / {selected_hijri} H)")
    dt_desc = (
        "polinomial asli MoonCalc 6.0 (Dr. Monzur Ahmed, 2001)"
        if dt_mode == "MC6"
        else f"nilai ΔT terkalibrasi sebesar {dt_custom:.2f} detik"
    )
    st.code(
        f"Sistem Hisab: Moon Calculator (MoonCalc) Version 6.0 — Sinkronisasi Tahun {selected_masehi} M / {selected_hijri} H\n"
        "Penyusun: Dr. Monzur Ahmed (Rilis: 10 Oktober 2001)\n"
        "Rujukan Algoritma Utama: Jean Meeus, Astronomical Algorithms (Willmann-Bell, 1991/1999) & "
        "Peter Duffett-Smith, Practical Astronomy with your Calculator (Cambridge University Press).\n"
        f"Spesifikasi Perhitungan: Koordinat Matahari dan Bulan toposentris dengan koreksi paralaks "
        f"ellipsoid Bumi (f = 1/298.257), koreksi refraksi atmosfer standar (T = {temp_c:.1f}°C, P = {pressure_mb:.0f} mb), "
        f"ΔT menggunakan {dt_desc}, waktu terbenam Matahari/Bulan semu (apparent sunset: tepi atas piringan menyentuh ufuk "
        f"pada elevasi {'0 mdpl' if force_0_mdpl else 'aktual markaz'}), serta evaluasi visibilitas hilal Yallop (1997/98) "
        "pada Best Time (Ts + 4/9 Lag) dan kriteria MABIMS (3° & 6,4°).",
        language="text",
    )
    st.divider()
    st.subheader("📊 Rincian Perhitungan 24 Titik Pesisir Ekstrem Indonesia (0 mdpl)")
    df_det = pd.DataFrame(all_details)
    col_r1, col_r2 = st.columns([2.2, 1.8])
    sel_b = col_r1.selectbox("Pilih Bulan Hijriah untuk Ditampilkan:", list(dict.fromkeys(df_det["Bulan_Kemenag"])))
    excel_markaz_bytes = build_markaz_excel_bytes(all_details, selected_bulan=sel_b)
    col_r2.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
    col_r2.download_button(
        label="⬇️ Download Excel 24 Markaz Semua Bulan (.xlsx)",
        data=excel_markaz_bytes,
        file_name=f"MoonCalc_Rincian_24_Titik_Pesisir_{selected_masehi}M_{selected_hijri}H.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        type="primary",
        use_container_width=True,
    )
    st.dataframe(df_det[df_det["Bulan_Kemenag"] == sel_b], use_container_width=True, hide_index=True)
