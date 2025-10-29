# =================== PAGE CONFIG (must be first) ===================
import streamlit as st
from streamlit_option_menu import option_menu

st.set_page_config(page_title="TMS Onboard • Mooring", layout="wide")

# =================== THEME TOKENS & FONT ===================
COL_BG          = "#ffffff"
COL_SURFACE     = "#f6f8fb"
COL_BORDER      = "#e6eaf0"
COL_TEXT        = "#0f172a"
COL_PRIMARY     = "#0F766E"
COL_BADGE_BG    = "#e6f4f1"
COL_BADGE_TEXT  = "#166b5e"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [data-testid="stAppViewContainer"] {
  font-family: 'Inter', system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
}
/* Light mode hard force (Codespaces Simple Browser likes to be dark) */
html, body, [data-testid="stAppViewContainer"] { background: #ffffff !important; color: #0f172a !important; }
[data-testid="stHeader"] { background: #ffffff !important; }
section[data-testid="stSidebar"] { background: #f6f8fb !important; }
.stTabs [data-baseweb="tab-list"] { border-bottom: 1px solid #e6eaf0; }
section[data-testid="stSidebar"] .block-container { padding-top: 1rem; }
/* small card look for st.metric */
div.stMetric { background: #ffffff; border: 1px solid #e6eaf0; border-radius: 12px; padding: 8px 10px; }
</style>
""", unsafe_allow_html=True)

# =================== DATA SOURCES ===================
VESSELS = ["WONDERS OF SEAS", "OASIS OF SEAS", "QUANTUM OF SEAS"]
PORTS = {
    "Port of Miami": {
        "Terminal A": ["Berth 1", "Berth 2"],
        "Terminal B": ["Berth 1", "Berth 3"]
    },
    "Port Everglades": {
        "T1": ["Berth 5", "Berth 6"],
        "T2": ["Berth 7", "Berth 8"]
    }
}

# =================== TOP BAR (pill dropdowns) ===================
def _init_topbar_state():
    ss = st.session_state
    if "vessel" not in ss:   ss.vessel   = VESSELS[0]
    if "port"   not in ss:   ss.port     = list(PORTS.keys())[0]
    if "terminal" not in ss: ss.terminal = list(PORTS[ss.port].keys())[0]
    if "berth" not in ss:    ss.berth    = PORTS[ss.port][ss.terminal][0]

def topbar_tabs():
    _init_topbar_state()

    st.markdown(f"""
    <style>
      .topbar {{
        position: sticky; top: 0; z-index: 1000;
        background: {COL_BG}; border-bottom: 1px solid {COL_BORDER};
        padding: 10px 14px 8px 14px; margin: -16px -16px 12px -16px;
      }}
      .pill {{ background: {COL_SURFACE}; border: 1px solid {COL_BORDER};
              border-radius: 999px; padding: 8px 12px; }}
      .pill label {{ color:{COL_TEXT}; font-weight:600; font-size:12px; margin-bottom:2px; display:block; }}
      div[data-baseweb="select"] > div {{ min-height: 36px; }}
      div[data-baseweb="select"] [role="combobox"] {{
          border-radius: 999px !important;
          border: 1px solid {COL_BORDER} !important;
          background: {COL_BG} !important;
      }}
      .badge {{
          display:inline-block; padding:6px 10px; border-radius:999px;
          background:{COL_BADGE_BG}; color:{COL_BADGE_TEXT}; font-weight:600; font-size:12px;
          border:1px solid {COL_BORDER}; margin-left:10px;
      }}
    </style>
    """, unsafe_allow_html=True)

    st.markdown('<div class="topbar">', unsafe_allow_html=True)
    c0, c1, c2, c3, c4 = st.columns([1.2, 1.0, 1.0, 1.0, 0.9])

    with c0:
        st.markdown(f"""<div class="pill"><label>Vessel</label></div>""", unsafe_allow_html=True)
        st.selectbox("", VESSELS, key="vessel", label_visibility="collapsed")

    with c1:
        st.markdown(f"""<div class="pill"><label>Port</label></div>""", unsafe_allow_html=True)
        st.selectbox("", list(PORTS.keys()), key="port", label_visibility="collapsed")

    # validate terminal after port change
    terminals = list(PORTS[st.session_state.port].keys())
    if st.session_state.terminal not in terminals:
        st.session_state.terminal = terminals[0]

    with c2:
        st.markdown(f"""<div class="pill"><label>Terminal</label></div>""", unsafe_allow_html=True)
        st.selectbox("", terminals, key="terminal", label_visibility="collapsed")

    # validate berth after terminal change
    berths = PORTS[st.session_state.port][st.session_state.terminal]
    if st.session_state.berth not in berths:
        st.session_state.berth = berths[0]

    with c3:
        st.markdown(f"""<div class="pill"><label>Berth</label></div>""", unsafe_allow_html=True)
        st.selectbox("", berths, key="berth", label_visibility="collapsed")

    with c4:
        st.markdown(f"""<span class="badge">DEFAULT MOORING</span>""", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

topbar_tabs()

# =================== SIDEBAR NAV ===================
with st.sidebar:
    st.markdown("### TMS Onboard")
    selected = option_menu(
        None,
        ["Digital Twin", "Vessel", "Metocean", "Berth", "Results", "Mooring Data", "Settings"],
        icons=["compass","globe","water","pin-map","bar-chart","collection","gear"],
        menu_icon="anchor",
        default_index=0,
        orientation="vertical",
        styles={
            "container": {"background-color": "#ffffff", "padding": "0.25rem"},
            "icon": {"color": COL_PRIMARY, "font-size": "1.1rem"},
            "nav-link": {
                "font-size": "0.96rem",
                "padding": "0.45rem 0.6rem",
                "border-radius": "10px",
                "color": COL_TEXT
            },
            "nav-link-selected": {"background-color": COL_BADGE_BG, "color": COL_PRIMARY},
        }
    )

# =================== STATUS CARDS ===================
def status_cards(status="Active", design_check="Pass", offset_xy=(0.5, 0.25), wind_dir_deg=270):
    loc = f"{st.session_state.get('port','')} · {st.session_state.get('terminal','')} · {st.session_state.get('berth','')}"
    off_str = f"{offset_xy[0]} m Aft / {offset_xy[1]} m Out"
    wind_str = f"{wind_dir_deg}°"
    st.markdown(f"""
    <style>
    .cardrow {{ display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 14px; margin: 10px 0 14px 0; }}
    .mintcard {{ background:{COL_BADGE_BG}; color:{COL_TEXT}; border:1px solid {COL_BORDER}; border-radius:16px; padding:14px 16px; }}
    .mintcard .label {{ font-size:12px; font-weight:600; color:{COL_TEXT}; opacity:.75; margin-bottom:6px; text-transform:uppercase; letter-spacing:.02em; }}
    .mintcard .value {{ font-size:16px; font-weight:600; color:{COL_PRIMARY}; }}
    </style>
    """, unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="cardrow">
          <div class="mintcard"><div class="label">Status</div><div class="value">{status}</div></div>
          <div class="mintcard"><div class="label">Design Check</div><div class="value">{design_check}</div></div>
          <div class="mintcard"><div class="label">Offset</div><div class="value">{off_str}</div></div>
          <div class="mintcard"><div class="label">Wind</div><div class="value">{wind_str}</div></div>
          <div class="mintcard"><div class="label">Location</div><div class="value">{loc}</div></div>
        </div>
        """,
        unsafe_allow_html=True
    )

if selected == "Digital Twin":
        st.header("Digital Twin")
        tab_overview, tab_layout, tab_history = st.tabs(["Overview", "Layout & Tensions", "History"])
        with tab_overview:
                status_cards(
                    status="Active",
                    design_check="Pass",
                    offset_xy=(0.5, 0.25),
                    wind_dir_deg=st.session_state.get("wind_dir", 270),
                )
                st.caption("High-level snapshot of the current mooring state.")
        with tab_layout:
            from streamlit_plotly_events import plotly_events
            import plotly.graph_objects as go
            import numpy as np, pandas as pd, math

            # ---- helpers you already have somewhere ----
            def ship_outline_plan(lbp, beam, n_bow=60):
                halfL, halfB = lbp/2.0, beam/2.0
                r = halfB; cx = halfL - r
                theta = np.linspace(-np.pi/2, np.pi/2, n_bow)
                bow_x = cx + r*np.cos(theta); bow_y = r*np.sin(theta)
                bow_x = np.clip(bow_x, -halfL, halfL)
                X = np.concatenate([[-halfL, cx - r*0.001], bow_x, [cx - r*0.001, -halfL], [-halfL, -halfL]])
                Y = np.concatenate([[ halfB,  halfB      ], bow_y, [-halfB,     -halfB  ], [-halfB,  halfB]])
                return X, Y

            def rot2(x, y, deg):
                rad = math.radians(deg)
                xr = x*np.cos(rad) - y*np.sin(rad)
                yr = x*np.sin(rad) + y*np.cos(rad)
                return xr, yr
            # ---- pull live vessel + berth state ----
            v = st.session_state.get("vessel_data", {"LBP_m":300.0,"Beam_m":42.0,"Fairleads":[]})
            LBP  = float(v.get("LBP_m", 300.0))
            BEAM = float(v.get("Beam_m", 42.0))
            fairleads = v.get("Fairleads", [])

            key = f"{st.session_state.get('port','')} :: {st.session_state.get('terminal','')} :: {st.session_state.get('berth','')}"
            berth = st.session_state.get("berth_profiles", {}).get(key, {})
            bollards = berth.get("bollards", [])
            fenders  = berth.get("fenders", [])
            pier_len = float(berth.get("pier_length_m", 300.0))
            pier_w   =  float(8.0)  # visual width
            x0 = float(berth.get("pier_origin", {}).get("x", -150.0))
            y0 = float(berth.get("pier_offset_y_m", 0.0))
            hdg = float(berth.get("pier_heading_deg", 0.0))

            # ---- state for connections (DF) ----
            if "mooring_lines" not in st.session_state:
                st.session_state.mooring_lines = pd.DataFrame(columns=["Line","Fairlead","Bollard"])

            # next line id helper
            def next_line_id(df):
                if df.empty: return "L1"
                try:
                    mx = max(int(str(x).strip("L")) for x in df["Line"] if str(x).startswith("L"))
                    return f"L{mx+1}"
                except:
                    return f"L{len(df)+1}"

            # ========= FIGURE (pier + ship + fairleads + bollards + fenders + existing lines) =========
            COL_PIER_FILL   = "#D9DDE6"
            COL_PIER_EDGE   = "#9AA3AF"
            COL_SHIP_FILL   = "rgba(15,118,110,0.10)"
            COL_SHIP_EDGE   = "#0F766E"
            COL_BOLLARD     = "#374151"
            COL_FENDER      = "#10B981"
            COL_FAIRLEAD    = "#2563EB"

            # pier polygon (with heading)
            Xp_local = np.array([x0, x0+ pier_len, x0+ pier_len, x0, x0])
            Yp_local = np.array([y0 - pier_w/2, y0 - pier_w/2, y0 + pier_w/2, y0 + pier_w/2, y0 - pier_w/2])
            Xp, Yp = rot2(Xp_local - x0, Yp_local - y0, hdg); Xp += x0; Yp += y0

            # ship outline (shifted below pier for clarity)
            sx, sy = ship_outline_plan(LBP, BEAM); sy = sy - (BEAM*0.8)

            fig = go.Figure()
            fig.add_trace(go.Scatter(x=Xp, y=Yp, fill="toself", mode="lines",
                                    line=dict(color=COL_PIER_EDGE, width=1.5), fillcolor=COL_PIER_FILL, name="Pier"))
            fig.add_trace(go.Scatter(x=sx, y=sy, fill="toself", mode="lines",
                                    line=dict(color=COL_SHIP_EDGE, width=2), fillcolor=COL_SHIP_FILL, name="Ship"))

            # fairleads (plan view coords)
            if fairleads:
                fx = [p["x"] for p in fairleads]
                fy = [p["y"] - (BEAM*0.8) for p in fairleads]  # align with ship shift
                flab = [p["ID"] for p in fairleads]
                fig.add_trace(go.Scatter(
                    x=fx, y=fy, mode="markers+text", text=flab, textposition="top center",
                    marker=dict(symbol="circle", size=10, color=COL_FAIRLEAD, line=dict(width=1, color="#fff")),
                    customdata=np.stack([np.array(flab), np.array(fx), np.array(fy)], axis=1),
                    name="Fairleads"
                ))

            # bollards
            if bollards:
                bx = [b["x"] for b in bollards]
                by = [b["y"] for b in bollards]
                blab = [b["ID"] for b in bollards]
                fig.add_trace(go.Scatter(
                    x=bx, y=by, mode="markers+text", text=blab, textposition="bottom center",
                    marker=dict(symbol="square", size=12, color=COL_BOLLARD),
                    customdata=np.stack([np.array(blab), np.array(bx), np.array(by)], axis=1),
                    name="Bollards"
                ))

            # fenders as pads (visual)
            if fenders:
                pad_t = 2.0; pad_len = pier_w * 1.5
                for f in fenders:
                    cx, cy = float(f["x"]), float(f["y"])
                    rx = np.array([-pad_len/2, pad_len/2, pad_len/2, -pad_len/2, -pad_len/2])
                    ry = np.array([-pad_t/2, -pad_t/2, pad_t/2,  pad_t/2,  -pad_t/2])
                    rX, rY = rot2(rx, ry, hdg); rX += cx; rY += cy
                    fig.add_trace(go.Scatter(x=rX, y=rY, fill="toself", mode="lines",
                                            line=dict(color=COL_FENDER, width=1.5),
                                            fillcolor="rgba(16,185,129,0.35)", name=f["ID"], showlegend=False))

            # existing connections overlay
            df_conn = st.session_state.mooring_lines.copy()
            if not df_conn.empty and fairleads and bollards:
                fl_xy = {p["ID"]:(p["x"], p["y"] - (BEAM*0.8)) for p in fairleads}
                bl_xy = {b["ID"]:(b["x"], b["y"]) for b in bollards}
                for _, r in df_conn.iterrows():
                    fl, bl = r["Fairlead"], r["Bollard"]
                    if fl in fl_xy and bl in bl_xy:
                        x0, y0 = fl_xy[fl]; x1, y1 = bl_xy[bl]
                        fig.add_trace(go.Scatter(x=[x0, x1], y=[y0, y1], mode="lines",
                                                line=dict(width=2, color="#111827"), name=r["Line"], showlegend=False))
                        fig.add_annotation(x=(x0+x1)/2, y=(y0+y1)/2, text=r["Line"], showarrow=False, yshift=8)

            fig.update_layout(
                xaxis=dict(title="x (m, fwd +)", scaleanchor="y", scaleratio=1),
                yaxis=dict(title="y (m, stbd +)"),
                margin=dict(l=20, r=20, t=10, b=10),
                height=520,
                clickmode="event+select"
            )

            # ========= SNAP / CONNECT INTERACTION =========
            st.write("**Connect mode:** click one Fairlead, then one Bollard to create a line. (Click an existing row to delete.)")

            # capture clicks (returns list of selected points across traces)
            events = plotly_events(fig, click_event=True, hover_event=False, select_event=False, override_height=520, override_width="100%")

            # pending selection buffer in session
            if "pending_pick" not in st.session_state:
                st.session_state.pending_pick = None  # e.g., ("FL", "FL3")

            def classify_point(evt):
                """Return ('FL'|'BL', id_str) based on which trace name and point were clicked."""
                # We rely on trace order & names set above; safer: embed types into trace 'name'
                # Streamlit returns evt with fields: curveNumber, pointIndex, x, y
                # We can look up by customdata as we added above
                if not evt: return None
                # Which trace?
                # curveNumber: 0 Pier polygon, 1 Ship polygon, 2 Fairleads (if present), 3 Bollards (if present), then fenders/lines...
                cn = evt.get("curveNumber", -1)
                pi = evt.get("pointIndex", -1)
                if cn == 2 and fairleads and 0 <= pi < len(fairleads):
                    return ("FL", fairleads[pi]["ID"])
                if (cn == 3 or (cn == 2 and not fairleads)) and bollards and 0 <= pi < len(bollards):
                    # when no fairleads trace exists, bollards become trace 2; handle that
                    return ("BL", bollards[pi]["ID"])
                return None

            # handle a click
            if events:
                pick = classify_point(events[0])
                if pick:
                    kind, ident = pick
                    pend = st.session_state.pending_pick
                    if pend is None:
                        st.session_state.pending_pick = (kind, ident)
                        st.toast(f"Picked {kind} {ident}. Now click the other end.", icon="✅")
                    else:
                        # need one FL and one BL in any order
                        if pend[0] != kind:
                            fl = ident if kind == "FL" else pend[1]
                            bl = ident if kind == "BL" else pend[1]
                            # add connection
                            df = st.session_state.mooring_lines
                            new_row = {"Line": next_line_id(df), "Fairlead": fl, "Bollard": bl}
                            st.session_state.mooring_lines = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
                            st.session_state.pending_pick = None
                            st.toast(f"Connected {new_row['Line']}: {bl} ↔ {fl}", icon="🪝")
                        else:
                            # clicked same type twice -> reset to this pick
                            st.session_state.pending_pick = (kind, ident)
                            st.toast(f"Picked {kind} {ident}. Now click the other end.", icon="ℹ️")

            # ========= STATUS TABLE (live) =========
            st.subheader("Mooring Connections (live)")
            df_show = st.session_state.mooring_lines.copy()
            if df_show.empty:
                st.info("No connections yet. Click a fairlead, then a bollard on the schematic to add one.")
            else:
                # allow delete by multiselect
                to_delete = st.multiselect("Select lines to delete", options=list(df_show["Line"]))
                if st.button("Delete Selected"):
                    st.session_state.mooring_lines = df_show[~df_show["Line"].isin(to_delete)].reset_index(drop=True)
                    st.success("Deleted.")
                st.dataframe(df_show, use_container_width=True)

        with tab_history:
            st.write("Event log / load-case history (optional).")


elif selected == "Vessel":
    # ===== Vessel Information =====
    st.header("Vessel")

    # --- init vessel data in session_state ---
    if "vessel_data" not in st.session_state:
        st.session_state.vessel_data = {
            "LBP_m": 340.0,
            "Beam_m": 56.0,
            "Depth_m": 16.0,
            "Draft_m": 9.5,
            "Displacement_MT": 146000.0,
            "BowType": "X-Bow",
            # 12 fairleads as example
            "Fairleads": [
                {"ID":"FL1","x":-160.0,"y":28,"z":16},
                {"ID":"FL2","x":-155.0,"y":28,"z":16},
                {"ID":"FL3","x":-150.0,"y":28,"z":16},
                {"ID":"FL4","x":-145.0,"y":28,"z":16},
                {"ID":"FL5","x":-140.0,"y":28,"z":16},
                {"ID":"FL6","x":  100,"y":28,"z":16},
                {"ID":"FL7","x": 110,"y":28,"z":16},
                {"ID":"FL8","x": 120,"y":28,"z":16},
                {"ID":"FL9","x": 130,"y":28,"z":16},
                {"ID":"FL10","x":140,"y":28,"z":16},
                {"ID":"FL11","x":145,"y":28,"z":16},
                {"ID":"FL12","x":150,"y":28,"z":16},
            ]
        }

    v = st.session_state.vessel_data

    # --- section card container style (matches your UI) ---
    st.markdown(f"""
    <style>
    .card {{ background: #ffffff; border: 1px solid #e6eaf0; border-radius: 16px; padding: 18px; }}
    .card h4 {{ margin: 0 0 12px 0; }}
    .formgrid {{ display:grid; grid-template-columns: repeat(3,minmax(0,1fr)); gap:16px; }}
    .label {{ font-size:12px; font-weight:600; opacity:.7; margin-bottom:4px; text-transform:uppercase; }}
    .value {{ }}
    .note {{ font-size:12px; opacity:.7; }}
    </style>
    """, unsafe_allow_html=True)

    # --- Vessel particulars card ---
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("Vessel Information")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown('<div class="label">L.B.P</div>', unsafe_allow_html=True)
        v["LBP_m"] = st.number_input("LBP (m)", value=float(v["LBP_m"]), step=0.5, label_visibility="collapsed")
    with col2:
        st.markdown('<div class="label">Breadth</div>', unsafe_allow_html=True)
        v["Beam_m"] = st.number_input("Breadth (m)", value=float(v["Beam_m"]), step=0.5, label_visibility="collapsed")
    with col3:
        st.markdown('<div class="label">Depth</div>', unsafe_allow_html=True)
        v["Depth_m"] = st.number_input("Depth (m)", value=float(v["Depth_m"]), step=0.5, label_visibility="collapsed")

    col4, col5, col6 = st.columns(3)
    with col4:
        st.markdown('<div class="label">Draft</div>', unsafe_allow_html=True)
        v["Draft_m"] = st.number_input("Draft (m)", value=float(v["Draft_m"]), step=0.1, label_visibility="collapsed")
    with col5:
        st.markdown('<div class="label">Displacement</div>', unsafe_allow_html=True)
        v["Displacement_MT"] = st.number_input("Displacement (MT)", value=float(v["Displacement_MT"]), step=100.0, label_visibility="collapsed")
    with col6:
        st.markdown('<div class="label">Type of Bow</div>', unsafe_allow_html=True)
        v["BowType"] = st.selectbox("Bow Type", ["Conventional", "Bulbous", "X-Bow"], index=["Conventional","Bulbous","X-Bow"].index(v["BowType"]), label_visibility="collapsed")

    st.markdown('</div>', unsafe_allow_html=True)  # end card

    # --- Fairlead & Winch locations card ---
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("Fairlead & Winch Locations")

    import pandas as pd
    fl_df = pd.DataFrame(v["Fairleads"])  # ID, x, y, z
    st.caption("Coordinates in ship-fixed frame (m). x = fwd(+), y = starboard(+), z = up(+).")
    fl_df = st.data_editor(
        fl_df,
        num_rows="dynamic",
        column_config={
            "ID": st.column_config.TextColumn("ID", help="Fairlead label"),
            "x": st.column_config.NumberColumn("x (m)", step=0.5, format="%.2f"),
            "y": st.column_config.NumberColumn("y (m)", step=0.5, format="%.2f"),
            "z": st.column_config.NumberColumn("z (m)", step=0.5, format="%.2f"),
        },
        use_container_width=True,
        key="fl_table",
    )
    # write back to session
    v["Fairleads"] = fl_df.to_dict(orient="records")
    st.markdown('</div>', unsafe_allow_html=True)

    # ============ Line Library (specifications) ============
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("Line Specifications (Library)")

    # init defaults once
    if "LineSpecs" not in v:
        v["LineSpecs"] = [
            {"SpecID":"HMSF-64", "Type":"rope",  "Diameter_mm":64, "MBL_kN":1100.0, "EA_kN":"--", "Weight_kgm":2.8, "Notes":"HMSF polyester"},
            {"SpecID":"Wire-40", "Type":"wire",  "Diameter_mm":40, "MBL_kN":1350.0, "EA_kN":"--", "Weight_kgm":6.5, "Notes":"IWRC"},
            {"SpecID":"Chain-58","Type":"chain", "Diameter_mm":58, "MBL_kN":1800.0, "EA_kN":"--", "Weight_kgm":7.2, "Notes":"Stud-link"},
        ]

    import pandas as pd
    spec_df = pd.DataFrame(v["LineSpecs"])
    spec_df = st.data_editor(
        spec_df,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "SpecID":       st.column_config.TextColumn("Spec ID"),
            "Type":         st.column_config.SelectboxColumn("Type", options=["rope","wire","chain"]),
            "Diameter_mm":  st.column_config.NumberColumn("Diameter (mm)", step=1, format="%.0f"),
            "MBL_kN":       st.column_config.NumberColumn("MBL (kN)", step=25.0, format="%.0f"),
            "EA_kN":        st.column_config.TextColumn("EA (kN)", help="Axial stiffness (optional)"),
            "Weight_kgm":   st.column_config.NumberColumn("Weight (kg/m)", step=0.1, format="%.2f"),
            "Notes":        st.column_config.TextColumn("Notes"),
        },
        key="line_specs_tbl",
    )
    # persist to session
    v["LineSpecs"] = spec_df.to_dict(orient="records")

    st.markdown('</div>', unsafe_allow_html=True)

    # ============ Assign lines to Fairleads ============
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("Assign Line Spec to Fairleads")

    # options from library
    spec_ids = [s["SpecID"] for s in v["LineSpecs"]] or ["<add specs above>"]

    # init assignments once
    if "LineAssignments" not in v:
        v["LineAssignments"] = [
            {"Fairlead": fl["ID"], "SpecID": (spec_ids[0] if spec_ids else ""), "Pretension_%MBL": 10.0}
            for fl in v.get("Fairleads", [])
        ]

    # ensure all current fairleads are present (and drop removed ones)
    fl_ids_now = [fl["ID"] for fl in v.get("Fairleads", [])]
    assign_df = pd.DataFrame(v["LineAssignments"])
    assign_df = assign_df[assign_df["Fairlead"].isin(fl_ids_now)]
    for fl_id in fl_ids_now:
        if assign_df.empty or fl_id not in assign_df["Fairlead"].values:
            assign_df = pd.concat([assign_df, pd.DataFrame([{"Fairlead": fl_id, "SpecID": (spec_ids[0] if spec_ids else ""), "Pretension_%MBL": 10.0}])], ignore_index=True)

    # editor
    assign_df = st.data_editor(
        assign_df.sort_values("Fairlead"),
        num_rows="fixed",
        use_container_width=True,
        column_config={
            "Fairlead":        st.column_config.TextColumn("Fairlead", disabled=True),
            "SpecID":          st.column_config.SelectboxColumn("Spec ID", options=spec_ids),
            "Pretension_%MBL": st.column_config.NumberColumn("Pretension (%MBL)", min_value=0.0, max_value=50.0, step=1.0, format="%.0f"),
        },
        key="line_assign_tbl",
    )
    # persist
    v["LineAssignments"] = assign_df.to_dict(orient="records")

    # quick readout (joins MBL for visibility)
    mb_lookup = {s["SpecID"]: s.get("MBL_kN", None) for s in v["LineSpecs"]}
    preview_rows = []
    for row in v["LineAssignments"]:
        mb = mb_lookup.get(row["SpecID"])
        preview_rows.append({
            "Fairlead": row["Fairlead"],
            "SpecID": row["SpecID"],
            "MBL (kN)": mb if mb is not None else "",
            "Pretension (%MBL)": row["Pretension_%MBL"]
        })
    st.caption("Preview (joined with MBL):")
    st.dataframe(pd.DataFrame(preview_rows), use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)

   # --- Deck layout (schematic) card with fairlead plotting (PLAN + PROFILE) ---
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("Deck Layout (schematic)")

    tab_plan, tab_profile, tab_image = st.tabs(["Plan (Top View)", "Profile (Side View)", "Image Overlay"])

    import numpy as np
    import plotly.graph_objects as go

    LBP  = float(v["LBP_m"])
    BEAM = float(v["Beam_m"])
    DEPTH = float(v["Depth_m"])
    DRAFT = float(v["Draft_m"])

    # --------------------------
    # helpers to build hull shapes
    # --------------------------
    def ship_outline_plan(lbp, beam, n_bow=60):
        """
        Plan view outline (x,y). Coords in ship-fixed frame:
        x: forward (+), range [-lbp/2, +lbp/2]
        y: starboard (+), range [-beam/2, +beam/2]
        Hull: rectangle + semicircular bow.
        """
        halfL, halfB = lbp/2.0, beam/2.0
        r = halfB  # bow radius
        # center of semicircle so it closes at x=+halfL
        cx = halfL - r
        # bow arc (upper, then lower)
        theta = np.linspace(-np.pi/2, np.pi/2, n_bow)
        bow_x = cx + r*np.cos(theta)
        bow_y = r*np.sin(theta)

        # Clamp in case of numerical overshoot
        bow_x = np.clip(bow_x, -halfL, halfL)

        # sides + stern
        left_side_x  = np.array([-halfL, cx - r*0.001])  # tiny gap to not overlap arc
        left_side_y  = np.array([ halfB,  halfB])
        right_side_x = np.array([ cx - r*0.001, -halfL])
        right_side_y = np.array([-halfB, -halfB])
        stern_x      = np.array([-halfL, -halfL])
        stern_y      = np.array([-halfB,  halfB])

        # assemble closed polygon (counter-clockwise)
        X = np.concatenate([left_side_x, bow_x, right_side_x, stern_x])
        Y = np.concatenate([left_side_y, bow_y, right_side_y, stern_y])
        return X, Y

    def ship_outline_profile(lbp, depth):
        """
        Side view outline (x,z). z up (+). Simple rectangle hull (deck at +depth, baseline at 0).
        Waterline drawn at +draft.
        """
        halfL = lbp/2.0
        X = np.array([-halfL,  halfL,  halfL, -halfL, -halfL])
        Z = np.array([0.0,    0.0,    depth, depth,  0.0   ])
        return X, Z

    # --------------------------
    # PLAN VIEW
    # --------------------------
    with tab_plan:
        plan_x, plan_y = ship_outline_plan(LBP, BEAM)
        fig_plan = go.Figure()

        # Hull outline
        fig_plan.add_trace(go.Scatter(
            x=plan_x, y=plan_y, mode="lines", name="Hull",
            line=dict(width=2)
        ))

        # Fairleads (x,y)
        if v.get("Fairleads"):
            fx = [p["x"] for p in v["Fairleads"]]
            fy = [p["y"] for p in v["Fairleads"]]
            labels = [p["ID"] for p in v["Fairleads"]]
            fig_plan.add_trace(go.Scatter(
                x=fx, y=fy, mode="markers+text", text=labels, textposition="top center",
                marker=dict(size=9), name="Fairleads (x,y)"
            ))

        fig_plan.update_layout(
            width=900, height=420,
            xaxis=dict(title="x (m, fwd +)", scaleanchor='y', scaleratio=1,
                    range=[-LBP/2 - 0.05*LBP, LBP/2 + 0.05*LBP]),
            yaxis=dict(title="y (m, stbd +)", range=[-BEAM/2 - 0.2*BEAM, BEAM/2 + 0.2*BEAM]),
            margin=dict(l=20, r=20, t=10, b=10),
            showlegend=False
        )
        st.plotly_chart(fig_plan, use_container_width=True)
        st.caption("Plan view uses LBP & Breadth. Points reflect fairlead (x,y).")

    # --------------------------
    # PROFILE VIEW
    # --------------------------
    with tab_profile:
        prof_x, prof_z = ship_outline_profile(LBP, DEPTH)
        fig_prof = go.Figure()

        # Hull rectangle
        fig_prof.add_trace(go.Scatter(
            x=prof_x, y=prof_z, mode="lines", name="Hull",
            line=dict(width=2)
        ))

        # Waterline at Draft
        fig_prof.add_shape(
            type="line",
            x0=-LBP/2, y0=DRAFT, x1=LBP/2, y1=DRAFT,
            line=dict(width=2, dash="dot")
        )
        fig_prof.add_annotation(x=LBP/2, y=DRAFT, text="Waterline", showarrow=False, yshift=-10)

        # Fairleads (x,z)
        if v.get("Fairleads"):
            fx = [p["x"] for p in v["Fairleads"]]
            fz = [p.get("z", 0.0) for p in v["Fairleads"]]
            labels = [p["ID"] for p in v["Fairleads"]]
            fig_prof.add_trace(go.Scatter(
                x=fx, y=fz, mode="markers+text", text=labels, textposition="top center",
                marker=dict(size=9), name="Fairleads (x,z)"
            ))

        fig_prof.update_layout(
            width=900, height=420,
            xaxis=dict(title="x (m, fwd +)", range=[-LBP/2 - 0.05*LBP, LBP/2 + 0.05*LBP]),
            yaxis=dict(title="z (m, up +)", range=[-0.05*DEPTH, DEPTH + 0.15*DEPTH]),
            margin=dict(l=20, r=20, t=10, b=10),
            showlegend=False
        )
        st.plotly_chart(fig_prof, use_container_width=True)
        st.caption("Profile view uses LBP & Depth (+ Draft waterline). Points reflect fairlead (x,z).")

    # --------------------------
    # OPTIONAL: image overlay tab
    # --------------------------
    with tab_image:
        st.caption("Upload a deck plan to display (no overlay).")
        up = st.file_uploader("Attach a PNG/JPG plan (optional)", type=["png","jpg","jpeg"], label_visibility="collapsed")
        if up:
            import PIL.Image as Image
            img = Image.open(up)
            st.image(img, use_column_width=True)
        else:
            st.info("Upload a deck layout image to display here.")

    st.markdown('</div>', unsafe_allow_html=True)

elif selected == "Metocean":
    import datetime as dt
    import pandas as pd
    import numpy as np
    import requests
    import plotly.graph_objects as go
    import streamlit as st

    st.header("Metocean")

    # ---------- 1) Operator inputs ----------
    c1, c2, c3 = st.columns(3)
    with c1:
        wind_speed = st.number_input("Wind Speed (kn)", 0.0, 120.0, 25.0, 1.0)
        wind_dir   = st.slider("Wind FROM (°)", 0, 360, 270, 1, help="Meteorological: direction the wind blows FROM")
    with c2:
        curr_speed = st.number_input("Surface Current (kn)", 0.0, 8.0, 0.7, 0.1)
        curr_dir   = st.slider("Current FROM (°)", 0, 360, 180, 1)
    with c3:
        Hs = st.number_input("Sig. Wave Height, Hs (m)", 0.0, 10.0, 1.2, 0.1)
        Tp = st.number_input("Peak Period, Tp (s)", 2.0, 25.0, 8.0, 0.5)
        wdir = st.slider("Wave Dir FROM (°)", 0, 360, 120, 1)

    st.caption("These inputs will drive environmental load cases and visual arrows in the Digital Twin.")

    # ---------- 2) NOAA tide station mapping by Port ----------
    station_by_port = {
        "Port of Miami": "8723214",     # Virginia Key (official NOAA tide station)
        "Port Everglades": "8722951",   # Lake Mabel (Port Everglades)
    }
    active_port = st.session_state.get("port", "Port of Miami")
    station = station_by_port.get(active_port, "8723214")

    st.markdown(f"**NOAA Station:** `{station}` · **Port:** {active_port}")

    # ---------- 3) Fetch tide predictions (CO-OPS API) ----------
    def fetch_tide_predictions(station_id, start_dt, end_dt, datum="MLLW",
                            tz="lst_ldt", units="metric", product="predictions", interval=None):
        """
        product='predictions': predicted tide heights
        interval=None -> default (6-min); use 'hilo' for high/low only
        datum='MLLW' common for under-keel clearance
        tz='lst_ldt' -> local standard/daylight time
        """
        base = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
        params = {
            "product": product,
            "application": "tms.mooring.demo",
            "begin_date": start_dt.strftime("%Y%m%d"),
            "end_date":   end_dt.strftime("%Y%m%d"),
            "datum": datum,
            "station": station_id,
            "time_zone": tz,
            "units": units,
            "format": "json"
        }
        if interval:
            params["interval"] = interval
        r = requests.get(base, params=params, timeout=20)
        r.raise_for_status()
        return r.json()

    # Range: today ± 2 days
    today = dt.datetime.now()
    t0 = (today - dt.timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    t1 = (today + dt.timedelta(days=2)).replace(hour=0, minute=0, second=0, microsecond=0)

    # Try full series first; fall back to Hi/Lo if needed
    error_msg = None
    try:
        j = fetch_tide_predictions(station, t0, t1, datum="MLLW", tz="lst_ldt", units="metric")
        preds = j.get("predictions", [])
        if not preds:
            raise ValueError("No predictions field")
        df = pd.DataFrame(preds)
        df["t"] = pd.to_datetime(df["t"])
        df["v"] = pd.to_numeric(df["v"], errors="coerce")  # meters when units=metric
        df = df.dropna(subset=["v"])
    except Exception as e:
        error_msg = str(e)
        # fallback to high/low list if standard series unavailable (e.g., subordinate station limits)
        j = fetch_tide_predictions(station, t0, t1, datum="MLLW", tz="lst_ldt", units="metric", interval="hilo")
        hilo = j.get("predictions", [])
        df = pd.DataFrame(hilo)
        if not df.empty:
            df["t"] = pd.to_datetime(df["t"])
            # Mark highs/lows with slight offset so we can scatter them
            df["is_high"] = df["type"].eq("H")
            df["v"] = pd.to_numeric(df["v"], errors="coerce")

    # ---------- 4) Plot tide chart ----------
    st.subheader("Tide Predictions (datum: MLLW)")
    fig = go.Figure()

    if not df.empty:
        if "type" in df.columns:
            # Hi/Lo markers
            fig.add_trace(go.Scatter(
                x=df["t"], y=df["v"],
                mode="markers+text",
                text=df["type"],
                textposition="top center",
                name="High/Low",
                marker=dict(size=9)
            ))
        else:
            # Continuous time series
            fig.add_trace(go.Scatter(
                x=df["t"], y=df["v"],
                mode="lines+markers",
                name="Tide Height (m)"
            ))
        fig.update_layout(
            margin=dict(l=20, r=20, t=10, b=10),
            xaxis_title="Local Time",
            yaxis_title="Tide Height (m, MLLW)",
            height=380
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("No tide predictions returned for this range/station.")
        if error_msg:
            st.caption(f"API note: {error_msg}")

    # ---------- 5) Quick export for solver coupling ----------
    if not df.empty and "v" in df.columns:
        st.download_button(
            "Download Tide CSV",
            df[["t", "v"]].to_csv(index=False),
            file_name=f"tide_{station}_{t0:%Y%m%d}_{t1:%Y%m%d}.csv",
            mime="text/csv"
        )

    # ---------- 6) Store metocean selections for other tabs ----------
    st.session_state.wind_kn   = wind_speed
    st.session_state.wind_dir  = wind_dir
    st.session_state.curr_kn   = curr_speed
    st.session_state.curr_dir  = curr_dir
    st.session_state.wave_Hs   = Hs
    st.session_state.wave_Tp   = Tp
    st.session_state.wave_dir  = wdir

elif selected == "Berth":

    # ====================== BERTH ======================
    import json, io, math
    import numpy as np
    import pandas as pd
    import plotly.graph_objects as go
    import streamlit as st

    st.header("Berth")

    # ---------- 0) keys & helpers ----------
    active_key = f"{st.session_state.get('port','') } :: {st.session_state.get('terminal','')} :: {st.session_state.get('berth','')}"
    if "berth_profiles" not in st.session_state:
        st.session_state.berth_profiles = {}

    def ship_outline_plan(lbp, beam, n_bow=60):
        halfL, halfB = lbp/2.0, beam/2.0
        r = halfB
        cx = halfL - r
        theta = np.linspace(-np.pi/2, np.pi/2, n_bow)
        bow_x = cx + r*np.cos(theta)
        bow_y = r*np.sin(theta)
        bow_x = np.clip(bow_x, -halfL, halfL)
        X = np.concatenate([[-halfL, cx - r*0.001], bow_x, [cx - r*0.001, -halfL], [-halfL, -halfL]])
        Y = np.concatenate([[ halfB,  halfB      ], bow_y, [-halfB,     -halfB  ], [-halfB,  halfB]])
        return X, Y

    def rotate(x, y, deg):
        rad = math.radians(deg)
        xr = x*math.cos(rad) - y*math.sin(rad)
        yr = x*math.sin(rad) + y*math.cos(rad)
        return xr, yr

    # ---------- 1) init profile (per location key) ----------
    if active_key not in st.session_state.berth_profiles:
        st.session_state.berth_profiles[active_key] = {
            "pier_origin": {"x": -150.0, "y": 0.0},  # world coords (ship frame)
            "pier_heading_deg": 0.0,                  # 0° = +x axis (pier runs left→right)
            "pier_length_m": 300.0,
            "pier_offset_y_m": 0.0,                   # pier centerline y (relative to ship)
            "bollard_spacing_m": 65.0,
            "fender_count": 4,
            "fender_spacing_m": 66.0,
            "bollards": [
                {"ID":"B1","x":-130.0,"y":0.0,"SWL_kN":1000.0},
                {"ID":"B2","x": -65.0,"y":0.0,"SWL_kN":1000.0},
                {"ID":"B3","x":   0.0,"y":0.0,"SWL_kN":1000.0},
                {"ID":"B4","x":  65.0,"y":0.0,"SWL_kN":1000.0},
                {"ID":"B5","x": 130.0,"y":0.0,"SWL_kN":1000.0},
            ],
            "fenders": [
                {"ID":"FD1","x":-100.0,"y":0.0,"Type":"foam","Stiffness_kN_per_m":200.0},
                {"ID":"FD2","x": -33.0,"y":0.0,"Type":"foam","Stiffness_kN_per_m":200.0},
                {"ID":"FD3","x":  33.0,"y":0.0,"Type":"foam","Stiffness_kN_per_m":200.0},
                {"ID":"FD4","x": 100.0,"y":0.0,"Type":"foam","Stiffness_kN_per_m":200.0},
            ],
        }

    bp = st.session_state.berth_profiles[active_key]

    # ---------- 2) layout: left (parameters/generators), right (plot) ----------
    left, right = st.columns([0.9, 1.1])

    with left:
        st.subheader("Pier Geometry")
        c1, c2 = st.columns(2)
        with c1:
            bp["pier_length_m"] = st.number_input("Pier Length (m)", 50.0, 1000.0, float(bp["pier_length_m"]), 5.0)
            bp["pier_heading_deg"] = st.number_input("Pier Heading (°)", -180.0, 180.0, float(bp["pier_heading_deg"]), 1.0,
                                                    help="0° = along +x. Rotate to align with real quay heading.")
        with c2:
            bp["pier_origin"]["x"] = st.number_input("Pier Origin X (m)", -1000.0, 1000.0, float(bp["pier_origin"]["x"]), 1.0)
            bp["pier_offset_y_m"]  = st.number_input("Pier Centerline Y (m)", -200.0, 200.0, float(bp["pier_offset_y_m"]), 0.5)

        st.divider()
        st.subheader("Auto-Generate Hardware")
        c3, c4 = st.columns(2)
        with c3:
            bp["bollard_spacing_m"] = st.number_input("Bollard Spacing (m)", 10.0, 200.0, float(bp["bollard_spacing_m"]), 1.0)
            if st.button("Generate Bollards"):
                n_bol = max(2, int(round(bp["pier_length_m"]/bp["bollard_spacing_m"])) + 1)
                x0 = bp["pier_origin"]["x"]
                xs = np.linspace(x0, x0 + bp["pier_length_m"], n_bol)
                bp["bollards"] = [{"ID": f"B{i+1}", "x": float(x), "y": float(bp["pier_offset_y_m"]), "SWL_kN": 1000.0} for i, x in enumerate(xs)]
        with c4:
            bp["fender_count"]   = st.number_input("Fender Count", 1, 20, int(bp["fender_count"]), 1)
            bp["fender_spacing_m"] = st.number_input("Fender Spacing (m)", 5.0, 200.0, float(bp["fender_spacing_m"]), 1.0)
            if st.button("Generate Fenders"):
                x0 = bp["pier_origin"]["x"]
                total_span = (bp["fender_count"]-1) * bp["fender_spacing_m"]
                xs = np.linspace(x0, x0 + total_span, bp["fender_count"])
                bp["fenders"] = [{"ID": f"FD{i+1}", "x": float(x), "y": float(bp["pier_offset_y_m"]),
                                "Type": "foam", "Stiffness_kN_per_m": 200.0} for i, x in enumerate(xs)]

        st.divider()
        st.subheader("Bollards (editable)")
        bol_df = pd.DataFrame(bp["bollards"])
        bol_df = st.data_editor(
            bol_df, num_rows="dynamic", use_container_width=True,
            column_config={
                "ID": st.column_config.TextColumn("ID"),
                "x":  st.column_config.NumberColumn("x (m)", step=0.5, format="%.2f"),
                "y":  st.column_config.NumberColumn("y (m)", step=0.5, format="%.2f"),
                "SWL_kN": st.column_config.NumberColumn("SWL (kN)", step=10.0, format="%.0f"),
            }, key="bol_tbl"
        )
        bp["bollards"] = bol_df.to_dict(orient="records")

        st.subheader("Fenders (editable)")
        fd_df = pd.DataFrame(bp["fenders"])
        fd_df = st.data_editor(
            fd_df, num_rows="dynamic", use_container_width=True,
            column_config={
                "ID": st.column_config.TextColumn("ID"),
                "x":  st.column_config.NumberColumn("x (m)", step=0.5, format="%.2f"),
                "y":  st.column_config.NumberColumn("y (m)", step=0.5, format="%.2f"),
                "Type": st.column_config.SelectboxColumn("Type", options=["foam","pneumatic","cell"]),
                "Stiffness_kN_per_m": st.column_config.NumberColumn("Stiffness (kN/m)", step=10.0, format="%.1f"),
            }, key="fd_tbl"
        )
        bp["fenders"] = fd_df.to_dict(orient="records")

    with right:
        st.subheader("Plan View (Pier, Ship, Fairleads, Bollards, Fenders)")

        # --- style tokens (tweak if you like)
        COL_PIER_FILL   = "#D9DDE6"   # cool gray for pier
        COL_PIER_EDGE   = "#9AA3AF"
        COL_SHIP_FILL   = "rgba(15,118,110,0.10)"  # teal, subtle
        COL_SHIP_EDGE   = "#0F766E"
        COL_BOLLARD     = "#374151"   # dark gray
        COL_FENDER      = "#10B981"   # green
        COL_FAIRLEAD    = "#2563EB"   # blue

        # vessel dims (fallbacks)
        v = st.session_state.get("vessel_data", {"LBP_m":300.0, "Beam_m":42.0})
        LBP  = float(v.get("LBP_m", 300.0))
        BEAM = float(v.get("Beam_m", 42.0))

        # allow pier/fender size controls
        csz1, csz2 = st.columns(2)
        with csz1:
            pier_width = st.number_input("Pier Width (m, visual)", 2.0, 30.0, 8.0, 0.5,
                                        help="Only visual thickness (not used in calculations)")
        with csz2:
            fender_thickness = st.number_input("Fender Thickness (m, visual)", 0.5, 10.0, 2.0, 0.1,
                                            help="Pad depth drawn perpendicular to pier")

        # ---------- helper: rotate arrays ----------
        def rot2(x, y, deg):
            rad = math.radians(deg)
            xr = x*np.cos(rad) - y*np.sin(rad)
            yr = x*np.sin(rad) + y*np.cos(rad)
            return xr, yr

        # ---------- build pier polygon (centerline + width) ----------
        # pier centerline endpoints before rotation
        x0 = bp["pier_origin"]["x"]; y0 = bp["pier_offset_y_m"]
        x1 = x0 + bp["pier_length_m"]; y1 = y0
        # local (unrotated) rectangle around the centerline: width along ±y
        Xp_local = np.array([x0, x1, x1, x0, x0])
        Yp_local = np.array([y0 - pier_width/2, y0 - pier_width/2, y0 + pier_width/2, y0 + pier_width/2, y0 - pier_width/2])
        # rotate around (x0,y0) to pier heading
        Xp, Yp = rot2(Xp_local - x0, Yp_local - y0, bp["pier_heading_deg"])
        Xp += x0; Yp += y0

        # ---------- ship outline (filled) ----------
        sx, sy = ship_outline_plan(LBP, BEAM)             # ship centered at (0,0) in this schematic
        sy = sy - (BEAM*0.8)                              # shift ship below the pier visually

        # ---------- figure ----------
        fig = go.Figure()

        # Pier filled polygon
        fig.add_trace(go.Scatter(
            x=Xp, y=Yp, fill="toself", mode="lines",
            line=dict(color=COL_PIER_EDGE, width=1.5),
            fillcolor=COL_PIER_FILL, name="Pier"
        ))

        # Ship filled polygon
        fig.add_trace(go.Scatter(
            x=sx, y=sy, fill="toself", mode="lines",
            line=dict(color=COL_SHIP_EDGE, width=2),
            fillcolor=COL_SHIP_FILL, name="Ship"
        ))

        # Fairleads from Vessel tab (blue circles with labels)
        if v.get("Fairleads"):
            fx = [p["x"] for p in v["Fairleads"]]
            fy = [p["y"] - (BEAM*0.8) for p in v["Fairleads"]]  # align vertically with the shifted ship
            flab = [p["ID"] for p in v["Fairleads"]]
            fig.add_trace(go.Scatter(
                x=fx, y=fy, mode="markers+text", text=flab, textposition="top center",
                marker=dict(symbol="circle", size=9, color=COL_FAIRLEAD, line=dict(width=1, color="#ffffff")),
                name="Fairleads"
            ))

        # Bollards (dark gray squares)
        if len(bp["bollards"]):
            bx = [b["x"] for b in bp["bollards"]]
            by = [b["y"] for b in bp["bollards"]]
            blabel = [b["ID"] for b in bp["bollards"]]
            fig.add_trace(go.Scatter(
                x=bx, y=by, mode="markers+text", text=blabel, textposition="bottom center",
                marker=dict(symbol="square", size=11, color=COL_BOLLARD),
                name="Bollards"
            ))

        # Fenders as thick pads (rectangles) along pier normal
        # Build each pad polygon centered at (fx_i, fy_i), thickness = fender_thickness, length ~ pier_width*1.5
        if len(bp["fenders"]):
            pad_len = pier_width * 1.5  # along pier direction
            # local rectangle around each fender center (before rotation)
            for f in bp["fenders"]:
                cx, cy = float(f["x"]), float(f["y"])
                # rectangle corners in local pier frame: along x = pad_len/2, along y (normal) = fender_thickness/2
                rect_x = np.array([-pad_len/2, pad_len/2, pad_len/2, -pad_len/2, -pad_len/2])
                rect_y = np.array([-fender_thickness/2, -fender_thickness/2, fender_thickness/2, fender_thickness/2, -fender_thickness/2])
                # rotate the rectangle by pier heading and shift to (cx,cy)
                rx, ry = rot2(rect_x, rect_y, bp["pier_heading_deg"])
                rx += cx; ry += cy
                fig.add_trace(go.Scatter(
                    x=rx, y=ry, fill="toself", mode="lines",
                    line=dict(color=COL_FENDER, width=1.5),
                    fillcolor="rgba(16,185,129,0.35)",  # semi-transparent green
                    name=f["ID"],
                    showlegend=False
                ))
            # add a legend marker for fenders (single dummy point)
            fig.add_trace(go.Scatter(
                x=[None], y=[None],
                mode="markers", marker=dict(symbol="diamond", size=10, color=COL_FENDER),
                name="Fenders"
            ))

        # axes & layout
        xr = [-LBP, LBP]
        yr = [-BEAM*2.0, BEAM*1.2]
        fig.update_layout(
            width=900, height=480,
            xaxis=dict(title="x (m, fwd +)", range=xr, scaleanchor="y", scaleratio=1, zeroline=True, zerolinewidth=1),
            yaxis=dict(title="y (m, stbd +)", range=yr, zeroline=True, zerolinewidth=1),
            margin=dict(l=20, r=20, t=10, b=10),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            showlegend=True
        )
        st.plotly_chart(fig, use_container_width=True)

       

    # ---------- 3) save / load profile for this location ----------
    st.subheader("Save / Load Berth Profile")
    cA, cB, cC = st.columns([0.3, 0.3, 0.4])
    with cA:
        if st.button("💾 Save (to session)"):
            st.session_state.berth_profiles[active_key] = bp
            st.success("Saved to session.")

    with cB:
        # download JSON
        as_json = json.dumps(bp, indent=2)
        st.download_button("⬇️ Download JSON", as_json, file_name=f"berth_{st.session_state.get('berth','')}.json",
                        mime="application/json")

    with cC:
        upb = st.file_uploader("Load JSON", type=["json"], key="load_berth_json")
        if upb:
            st.session_state.berth_profiles[active_key] = json.load(upb)
            st.success("Berth profile loaded for this Port/Terminal/Berth.")

