"""LegacyOS — QR Code Access 📱"""
import streamlit as st, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sidebar import render_sidebar
from data import QR_ASSETS, DEPT_COLORS
_lp = os.path.join(os.path.dirname(os.path.dirname(__file__)),"assets","logo.png")
st.set_page_config(page_title="LegacyOS — QR Code Access", page_icon=_lp if os.path.exists(_lp) else "📱", layout="wide", initial_sidebar_state="expanded")
render_sidebar("QR Code Access")
st.markdown("<h1 class='los-title'>📱 QR Code Knowledge Access</h1>", unsafe_allow_html=True)
st.markdown("<p class='los-subtitle'>Scan any machine, system, or process to instantly surface its full knowledge history.</p>", unsafe_allow_html=True)

tab1, tab2 = st.tabs(["📱 QR Gallery", "➕ Generate New QR"])

with tab1:
    dept_f=st.selectbox("Filter by Department",["All"]+list(DEPT_COLORS.keys()))
    filtered=[q for q in QR_ASSETS if dept_f=="All" or q["dept"]==dept_f]
    st.markdown("---")
    cols=st.columns(2)
    for i,asset in enumerate(filtered):
        dc=DEPT_COLORS.get(asset["dept"],"#6366F1")
        with cols[i%2]:
            entries_html="".join(
                f'<div style="display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px solid #1C2035;">'
                f'<span style="font-size:12px;color:#CDD6F4;">{e}</span>'
                f'<span style="font-size:11px;color:#4A5270;">✅ Verified</span></div>'
                for e in asset["entries"])
            st.markdown(
                '<div class="los-card" style="margin-bottom:14px;">'
                '<div style="display:flex;align-items:center;gap:12px;margin-bottom:12px;">'
                f'<div style="font-size:32px;">{asset["icon"]}</div>'
                f'<div><div style="font-size:15px;font-weight:700;color:#fff;">{asset["name"]}</div>'
                f'<div style="margin-top:4px;">'
                f'<span class="badge" style="background:{dc}22;color:{dc};">{asset["dept"]}</span></div></div></div>'
                '<div style="display:flex;gap:16px;margin-bottom:12px;">'
                f'<span style="font-size:12px;color:#4A5270;">📱 {asset["scans"]} scans</span>'
                f'<span style="font-size:12px;color:#4A5270;">📋 {asset["type"]}</span>'
                f'<span style="font-size:11px;color:#2A2E4A;">{asset["code"]}</span></div>'
                '<div style="font-size:10px;font-weight:700;color:#5A6280;text-transform:uppercase;letter-spacing:.1em;margin-bottom:6px;">RELATED KNOWLEDGE</div>'
                f'{entries_html}</div>',
                unsafe_allow_html=True)

with tab2:
    gc1,gc2=st.columns(2)
    with gc1:
        st.markdown('<div class="los-card">', unsafe_allow_html=True)
        with st.form("qr_form"):
            qr_title=st.text_input("Asset / System Name *",placeholder="e.g. CNC Machine M-102")
            qr_dept=st.selectbox("Department *",list(DEPT_COLORS.keys()))
            qr_type=st.selectbox("Asset Type",["Machine","Software","Process","Workstation","Location"])
            qr_expiry=st.selectbox("Expiry",["Never","7 days","30 days","90 days"])
            qr_access=st.radio("Access Level",["Public (anyone)","Employees Only","Department Only"],horizontal=True)
            if st.form_submit_button("📱 Generate QR Code",type="primary",use_container_width=True):
                if qr_title:
                    try:
                        import qrcode, io
                        url=f"https://workbrain.app/qr/{qr_title.lower().replace(' ','-')}"
                        qr=qrcode.QRCode(box_size=6,border=2)
                        qr.add_data(url); qr.make(fit=True)
                        img=qr.make_image(fill_color="#7C6FFF",back_color="#0B0F1A")
                        buf=io.BytesIO(); img.save(buf,format="PNG"); buf.seek(0)
                        st.image(buf,width=200)
                        st.success(f"✅ QR generated for '{qr_title}'")
                    except ImportError:
                        st.markdown(
                            '<div style="text-align:center;padding:1.5rem;border:2px dashed #2A2D4C;border-radius:10px;">'
                            '<div style="font-size:60px;">📱</div>'
                            f'<div style="color:#7C6FFF;font-weight:700;margin:8px 0;">QR Ready: {qr_title}</div>'
                            '<div style="color:#4A5270;font-size:12px;">pip install qrcode[pil] to render</div></div>',
                            unsafe_allow_html=True)
                else:
                    st.error("Please enter an asset name.")
        st.markdown('</div>',unsafe_allow_html=True)
    with gc2:
        st.markdown('<div style="font-size:14px;font-weight:600;color:#fff;margin-bottom:12px;">📊 QR Stats</div>',unsafe_allow_html=True)
        total_scans=sum(q["scans"] for q in QR_ASSETS)
        for label,val,cls in [("Total QR Codes",len(QR_ASSETS),"badge-purple"),("Total Scans",total_scans,"badge-green"),("Departments Covered",len(set(q["dept"] for q in QR_ASSETS)),"badge-blue")]:
            st.markdown(
                f'<div class="los-card" style="display:flex;justify-content:space-between;align-items:center;padding:12px 14px;">'
                f'<span style="color:#7080A0;font-size:13px;">{label}</span>'
                f'<span class="badge {cls}">{val}</span></div>',
                unsafe_allow_html=True)
