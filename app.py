import io
import datetime
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import engine as eng

# ==============================================================================
# KONFIGURASI HALAMAN STREAMLIT
# ==============================================================================
st.set_page_config(
    page_title="KawakibCalc — Moon Calculator v6.0 & Peta Visibilitas Hilal",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.title("🌙 Kemenag RI — KawakibCalc")
st.caption(
    "Tugas Pembahas No. 20 (Dr. M. Basthoni) • Algoritma Klasik Moon Calculator v6.0 "
    "(Dr. Monzur Ahmed, Oct 2001) • Sistem Multi-Tahun Otomatis (2025–2040 M) & Peta Visibilitas Hilal"
)

# ==============================================================================
# FUNGSI PEMBANTU EKSPOR EXCEL (.XLSX)
# ==============================================================================
def build_main_excel_bytes(df_summary: pd.DataFrame, df_details: pd.DataFrame, year_sel: int) -> bytes:
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        cols_sum = [
            "Tahun_Masehi", "Tahun_Hijriah", "Bulan_Kemenag", "Ijtimak_Hari",
            "Ijtimak_Tanggal", "Ijtimak_Jam", "Tanggal_29", "h_Min_DMS",
            "h_Max_DMS", "Markaz_Max", "El_Geo_Max", "Umur_Max_Jam",
            "Status_MABIMS", "Awal_Bulan_Hari", "Awal_Bulan_Tanggal",
            "Status_WH", "Awal_WH_Tanggal",
        ]
        avail_sum = [c for c in cols_sum if c in df_summary.columns]
        df_summary[avail_sum].to_excel(writer, sheet_name=f"Kalender_{year_sel}", index=False)

        if not df_details.empty:
            df_details.to_excel(writer, sheet_name="Rincian_24_Markaz", index=False)

        df_mkz_ref = pd.DataFrame(eng.MARKAZ_24)
        df_mkz_ref.to_excel(writer, sheet_name="Daftar_24_Markaz", index=False)

    return output.getvalue()


def build_visibility_excel_bytes(df_grid: pd.DataFrame, df_mkz: pd.DataFrame, bulan_label: str) -> bytes:
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        if not df_mkz.empty:
            df_mkz.to_excel(writer, sheet_name="Evaluasi_24_Markaz", index=False)
        if not df_grid.empty:
            df_grid.to_excel(writer, sheet_name="Grid_Visibilitas_Peta", index=False)
    return output.getvalue()


# ==============================================================================
# SIDEBAR & PENGATURAN PARAMETER MOON CALCULATOR v6.0
# ==============================================================================
with st.sidebar:
    st.header("⚙️ Parameter Hisab MoonCalc v6.0")
    sel_year = st.number_input("Tahun Masehi Utama:", min_value=2025, max_value=2040, value=2027, step=1)
    force_0_mdpl = st.checkbox("Ketinggian Markaz 0 mdpl (Standar Kemenag)", value=True)
    use_refraction = st.checkbox("Koreksi Refraksi Atmosfer (Bennett)", value=True)
    use_dip = st.checkbox("Koreksi Kerendahan Ufuk (Dip)", value=True)
    use_sd_sunset = st.checkbox("Ghurub Piringan Atas Matahari (SD)", value=True)
    moon_limb = st.selectbox(
        "Acuan Tepi Bulan (Moon Limb):",
        options=["center", "upper", "lower"],
        format_func=lambda x: {"center": "Pusat Bulan (Center)", "upper": "Tepi Atas (Upper Limb)", "lower": "Tepi Bawah (Lower Limb)"}[x],
        index=0,
    )
    pressure_mbar = st.number_input("Tekanan Udara (mbar):", min_value=800.0, max_value=1100.0, value=1010.0, step=1.0)
    temp_c = st.number_input("Suhu Udara (°C):", min_value=-10.0, max_value=50.0, value=28.0, step=1.0)

mc6_opts = {
    "use_refraction": use_refraction,
    "pressure_mbar": pressure_mbar,
    "temp_c": temp_c,
    "use_dip": use_dip,
    "use_sd_sunset": use_sd_sunset,
    "moon_limb": moon_limb,
}

# ==============================================================================
# CACHE KOMPUTASI MULTI-TAHUN
# ==============================================================================
@st.cache_data(show_spinner="Menghitung ephemeris Moon Calculator v6.0...")
def load_multi_year_data(min_y: int, max_y: int, f0: bool, opts_tuple: tuple):
    opts_dict = dict(opts_tuple)
    return eng.generate_mooncalc_range(
        start_year=min_y,
        end_year=max_y,
        force_0_mdpl=f0,
        options=opts_dict,
    )


min_scan_y = max(2025, int(sel_year) - 1)
max_scan_y = min(2040, int(sel_year) + 1)
all_records, all_details = load_multi_year_data(
    min_scan_y, max_scan_y, force_0_mdpl, tuple(sorted(mc6_opts.items()))
)

rows_masehi = [r for r in all_records if r["Tahun_Masehi"] == int(sel_year)]
details_masehi = [d for d in all_details if d["Tahun_Masehi"] == int(sel_year)]

# ==============================================================================
# NAVIGASI TAB UTAMA
# ==============================================================================
tab_cal, tab_markaz, tab_vis_map, tab_eclipse = st.tabs([
    "📅 Kalender Awal Bulan",
    "📍 Rincian 24 Markaz",
    "🗺️ Peta Visibilitas Hilal",
    "🌘 Katalog Gerhana",
])

# ------------------------------------------------------------------------------
# TAB 1: KALENDER AWAL BULAN HIJRIAH (IR MABIMS & WUJUDUL HILAL)
# ------------------------------------------------------------------------------
with tab_cal:
    c_top1, c_top2, c_top3 = st.columns([1.4, 2.2, 1.4])
    sel_year_inline = c_top1.selectbox(
        "Tahun Masehi:",
        options=list(range(2025, 2041)),
        index=int(sel_year) - 2025,
        key="year_inline_select",
    )
    if sel_year_inline != sel_year:
        min_scan_y = max(2025, int(sel_year_inline) - 1)
        max_scan_y = min(2040, int(sel_year_inline) + 1)
        all_records, all_details = load_multi_year_data(
            min_scan_y, max_scan_y, force_0_mdpl, tuple(sorted(mc6_opts.items()))
        )
        rows_masehi = [r for r in all_records if r["Tahun_Masehi"] == int(sel_year_inline)]
        details_masehi = [d for d in all_details if d["Tahun_Masehi"] == int(sel_year_inline)]
        sel_year = sel_year_inline

    df_cal = pd.DataFrame(rows_masehi)
    if not df_cal.empty:
        c_top2.info(
            f"Menampilkan **{len(df_cal)} awal bulan Hijriah** pada tahun **{sel_year} M** "
            f"(Kriteria IR MABIMS: Tinggi ≥ 3° & Elongasi Geosentrik ≥ 6,4°)."
        )
        excel_bytes = build_main_excel_bytes(df_cal, pd.DataFrame(details_masehi), int(sel_year))
        c_top3.download_button(
            label=f"⬇️ Download Excel {sel_year} (.xlsx)",
            data=excel_bytes,
            file_name=f"KawakibCalc_Kalender_Hijriah_{sel_year}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
            use_container_width=True,
        )

        cols_cal_display = [
            "Bulan_Kemenag", "Ijtimak_Hari", "Ijtimak_Tanggal", "Ijtimak_Jam",
            "Tanggal_29", "h_Min_DMS", "h_Max_DMS", "Markaz_Max",
            "El_Geo_Max", "Umur_Max_Jam", "Status_MABIMS",
            "Awal_Bulan_Hari", "Awal_Bulan_Tanggal", "Awal_WH_Tanggal",
        ]
        st.dataframe(df_cal[cols_cal_display], use_container_width=True, hide_index=True)
    else:
        st.warning("Data bulan tidak ditemukan untuk tahun terpilih.")

# ------------------------------------------------------------------------------
# TAB 2: RINCIAN HISAB 24 MARKAZ PESISIR INDONESIA
# ------------------------------------------------------------------------------
with tab_markaz:
    st.subheader("📍 Rincian Data Astronomis 24 Markaz Pesisir Indonesia")
    bulan_list_mkz = [r["Bulan_Kemenag"] for r in rows_masehi] if rows_masehi else [r["Bulan_Kemenag"] for r in all_records[:12]]
    sel_bulan_mkz = st.selectbox("Pilih Bulan Hijriah:", options=bulan_list_mkz, key="mkz_month_sel")

    df_mkz_detail = pd.DataFrame([d for d in all_details if d["Bulan_Kemenag"] == sel_bulan_mkz])
    if not df_mkz_detail.empty:
        cols_mkz_detail = [
            "Kode", "Markaz_Pesisir", "Zona", "Ghurub_Lokal", "h_MoonCalc_DMS",
            "El_Geo_DMS", "El_Topo_DMS", "Az_Bulan_Deg", "Az_Matahari_Deg",
            "Umur_Hilal_Jam", "Lag_Menit", "Yallop_q", "Yallop_Zona", "Odeh_V", "Odeh_Zona",
        ]
        st.dataframe(df_mkz_detail[cols_mkz_detail], use_container_width=True, hide_index=True)
    else:
        st.info("Pilih bulan untuk melihat rincian 24 titik pesisir.")

# ------------------------------------------------------------------------------
# TAB 3: PETA VISIBILITAS HILAL (ZONA KONTUR MELENGKUNG + LEGENDA MOBILE)
# ------------------------------------------------------------------------------
with tab_vis_map:
    st.subheader("🗺️ Peta Visibilitas Hilal (Zona Kontur Melengkung & Evaluasi 24 Markaz)")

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
        options=["Global (Seluruh Dunia)", "Indonesia & Asia Tenggara"],
        index=0,
    )

    obs_dt_map = sel_rec_map["Tanggal_29_DT"]
    bands_poly = eng.compute_hilal_visibility_bands(
        obs_date=obs_dt_map,
        criterion=sel_criterion,
        region=sel_region,
        force_0_mdpl=force_0_mdpl,
        options=mc6_opts,
    )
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
            return "Memenuhi IR MABIMS" if (u_v > 0 and h_v >= 3.0 and eg_v >= 6.4) else ("Wujud Belum Imkan" if (u_v > 0 and h_v > 0) else "Di Bawah Ufuk / Belum Ijtimak")
        if sel_criterion.startswith("Wujudul"):
            return "Wujudul Hilal (h > 0°)" if (u_v > 0 and h_v > 0) else "Di Bawah Ufuk / Belum Ijtimak"
        if sel_criterion.startswith("Yallop"):
            return f"Zona {row_m['Yallop_Zona'].split(':')[0]} (q={q_v})"
        if sel_criterion.startswith("Odeh"):
            return f"Zona {row_m['Odeh_Zona'].split(':')[0]} (V={v_v})"
        return "Memenuhi Turki 2016" if (u_v > 0 and h_v >= 5.0 and et_v >= 8.0) else ("Wujud Belum Turki" if (u_v > 0 and h_v > 0) else "Di Bawah Ufuk / Belum Ijtimak")

    if not df_mkz_map.empty:
        df_mkz_map["Evaluasi_Kriteria"] = df_mkz_map.apply(_eval_markaz_criterion, axis=1)

    if sel_criterion.startswith("MABIMS"):
        tier_meta = {
            0: ("Bulan di bawah ufuk / belum ijtimak", "rgba(185, 28, 28, 0.58)", "#991B1B"),
            1: ("Wujud hilal (0° < h < 3° atau Elo < 6,4°)", "rgba(245, 158, 11, 0.55)", "#B45309"),
            2: ("Memenuhi IR MABIMS (Alt Mar'i ≥ 3° & Elo ≥ 6,4°)", "rgba(34, 197, 94, 0.62)", "#15803D"),
        }
    elif sel_criterion.startswith("Wujudul"):
        tier_meta = {
            0: ("Bulan di bawah ufuk / belum ijtimak", "rgba(185, 28, 28, 0.58)", "#991B1B"),
            2: ("Memenuhi Wujudul Hilal (Sudah ijtimak & h > 0°)", "rgba(34, 197, 94, 0.62)", "#15803D"),
        }
    elif sel_criterion.startswith("Yallop"):
        tier_meta = {
            0: ("Zona E/F: Tidak terlihat (q ≤ -0,232)", "rgba(185, 28, 28, 0.58)", "#991B1B"),
            1: ("Zona C/D: Memerlukan alat optik (-0,232 < q ≤ -0,014)", "rgba(245, 158, 11, 0.55)", "#B45309"),
            2: ("Zona B: Terlihat jika langit cerah (-0,014 < q ≤ 0,216)", "rgba(74, 222, 128, 0.60)", "#16A34A"),
            3: ("Zona A: Mudah terlihat mata telanjang (q > 0,216)", "rgba(15, 118, 110, 0.68)", "#0F766E"),
        }
    elif sel_criterion.startswith("Odeh"):
        tier_meta = {
            0: ("Zona D: Tidak terlihat (V < -0,96)", "rgba(185, 28, 28, 0.58)", "#991B1B"),
            1: ("Zona C: Alat optik saja (-0,96 ≤ V < 2,00)", "rgba(245, 158, 11, 0.55)", "#B45309"),
            2: ("Zona B: Optik / mata tajam (2,00 ≤ V < 5,65)", "rgba(74, 222, 128, 0.60)", "#16A34A"),
            3: ("Zona A: Mata telanjang (V ≥ 5,65)", "rgba(15, 118, 110, 0.68)", "#0F766E"),
        }
    else:
        tier_meta = {
            0: ("Bulan di bawah ufuk / belum ijtimak", "rgba(185, 28, 28, 0.58)", "#991B1B"),
            1: ("Wujud belum memenuhi Turki 2016", "rgba(245, 158, 11, 0.55)", "#B45309"),
            2: ("Memenuhi Turki 2016 (h ≥ 5° & El.Topo ≥ 8°)", "rgba(34, 197, 94, 0.62)", "#15803D"),
        }

    fig = go.Figure()

    for t_id in sorted(tier_meta.keys()):
        label_t, fill_rgba, line_hex = tier_meta[t_id]
        poly_list = bands_poly.get(t_id, [])
        for p_idx, poly in enumerate(poly_list):
            fig.add_trace(
                go.Scattergeo(
                    lat=poly["lats"],
                    lon=poly["lons"],
                    mode="lines",
                    fill="toself",
                    fillcolor=fill_rgba,
                    line=dict(color=line_hex, width=1.4),
                    name=label_t,
                    legendgroup=f"tier_{t_id}",
                    showlegend=(p_idx == 0),
                    hoverinfo="name",
                )
            )

    fig.add_trace(
        go.Scattergeo(
            lat=df_grid["Lintang"],
            lon=df_grid["Bujur"],
            mode="markers",
            marker=dict(size=6, opacity=0.0),
            showlegend=False,
            customdata=df_grid[["h_MoonCalc_DMS", "El_Geo_Deg", "El_Topo_Deg", "Umur_Hilal_Jam", "Yallop_q", "Odeh_V", "Status_Kriteria"]],
            hovertemplate=(
                "<b>Koordinat:</b> %{lat:.1f}°, %{lon:.1f}°<br>"
                "<b>Tinggi Hilal:</b> %{customdata[0]}<br>"
                "<b>Elongasi Geo / Topo:</b> %{customdata[1]:.2f}° / %{customdata[2]:.2f}°<br>"
                "<b>Umur Hilal:</b> %{customdata[3]:.2f} jam<br>"
                "<b>Yallop q / Odeh V:</b> %{customdata[4]:.3f} / %{customdata[5]:.3f}<br>"
                "<b>Status:</b> %{customdata[6]}<extra></extra>"
            ),
        )
    )

    if not df_mkz_map.empty:
        fig.add_trace(
            go.Scattergeo(
                lat=df_mkz_map["Lintang"],
                lon=df_mkz_map["Bujur"],
                mode="markers",
                name="24 Markaz Pesisir RI",
                marker=dict(size=7, color="#FFFFFF", symbol="circle", line=dict(width=1.5, color="#0F172A")),
                text=df_mkz_map["Markaz_Pesisir"] + " | h=" + df_mkz_map["h_MoonCalc_DMS"] + " | " + df_mkz_map["Evaluasi_Kriteria"],
                hoverinfo="text",
            )
        )

    if sel_region == "Indonesia & Asia Tenggara":
        fig.update_geos(
            center=dict(lat=-2.5, lon=118.0),
            projection_scale=4.2,
            showland=True,
            landcolor="#334155",
            showocean=True,
            oceancolor="#0F2942",
            showcountries=True,
            countrycolor="#64748B",
            showcoastlines=True,
            coastlinecolor="#94A3B8",
            bgcolor="#0F2942",
        )
    else:
        fig.update_geos(
            projection_type="equirectangular",
            lataxis_range=[-62, 68],
            lonaxis_range=[-180, 180],
            showland=True,
            landcolor="#334155",
            showocean=True,
            oceancolor="#0F2942",
            showcountries=True,
            countrycolor="#64748B",
            showcoastlines=True,
            coastlinecolor="#94A3B8",
            bgcolor="#0F2942",
        )

    fig.update_layout(
        height=440,
        margin=dict(l=0, r=0, t=10, b=0),
        paper_bgcolor="#14532D",
        showlegend=False,
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown(
        f"""
        <div style="background:#14532D; color:#FFFFFF; padding:12px 16px; border-radius:0 0 12px 12px; margin-top:-16px; margin-bottom:12px; text-align:center;">
            <div style="font-weight:700; font-size:0.95rem; letter-spacing:0.3px;">
                PETA VISIBILITAS HILAL {sel_criterion.upper()} • {sel_rec_map['Bulan_Kemenag'].upper()}
            </div>
            <div style="font-size:0.85rem; opacity:0.95; margin-top:2px;">
                Rukyat: {sel_rec_map['Tanggal_29']} • Ijtimak: {sel_rec_map['Ijtimak_Hari']}, {sel_rec_map['Ijtimak_Tanggal']} pukul {sel_rec_map['Ijtimak_Jam']}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        st.markdown("**🎨 Legenda Peta**")
        for t_id in sorted(tier_meta.keys(), reverse=True):
            label_t, _, line_hex = tier_meta[t_id]
            st.markdown(
                f"<div style='display:flex; align-items:center; gap:10px; margin-bottom:6px;'>"
                f"<span style='display:inline-block; width:24px; height:14px; border-radius:4px; background:{line_hex};'></span>"
                f"<span style='font-size:0.92rem;'>{label_t}</span></div>",
                unsafe_allow_html=True,
            )

    dl_v1, dl_v2 = st.columns([2.4, 1.6])
    dl_v1.info(
        f"**Kesimpulan MABIMS Nasional:** **{sel_rec_map['Status_MABIMS']}** "
        f"(1 {sel_rec_map['Bulan_Kemenag']} = **{sel_rec_map['Awal_Bulan_Hari']}, {sel_rec_map['Awal_Bulan_Tanggal']}**)."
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

# ------------------------------------------------------------------------------
# TAB 4: KATALOG GERHANA MATAHARI & BULAN
# ------------------------------------------------------------------------------
with tab_eclipse:
    st.subheader(f"🌘 Katalog Gerhana Matahari & Bulan Tahun {sel_year} M")
    eclipses_list = eng.generate_eclipses_for_year(int(sel_year))
    if eclipses_list:
        df_ecl = pd.DataFrame(eclipses_list)
        st.dataframe(df_ecl, use_container_width=True, hide_index=True)
    else:
        st.info(f"Tidak ada data gerhana untuk tahun {sel_year}.")
