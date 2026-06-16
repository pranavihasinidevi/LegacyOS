"""LegacyOS — Announcements 📣"""
import streamlit as st, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sidebar import render_sidebar
from data import ANNOUNCEMENTS
_lp = os.path.join(os.path.dirname(os.path.dirname(__file__)),"assets","logo.png")
st.set_page_config(page_title="LegacyOS — Announcements", page_icon=_lp if os.path.exists(_lp) else "📣", layout="wide", initial_sidebar_state="expanded")
render_sidebar("Announcements")
active_count=len([a for a in ANNOUNCEMENTS if a["priority"] in ["Urgent","High"]])
st.markdown("<h1 class='los-title'>📣 Announcements</h1>", unsafe_allow_html=True)
st.markdown(f"<p class='los-subtitle'>Internal communications · {active_count} active</p>", unsafe_allow_html=True)

tab1,tab2=st.tabs(["📋 View All","➕ Post Announcement"])

with tab1:
    fc1,fc2=st.columns(2)
    with fc1: type_f=st.selectbox("Filter by Type",["All","Compliance","Policy","Update","Event","Info"])
    with fc2: prio_f=st.selectbox("Filter by Priority",["All","Urgent","High","Normal","Low"])
    st.markdown("---")
    pb={"Urgent":"badge-red","High":"badge-yellow","Normal":"badge-purple","Low":"badge-gray"}
    bc={"Urgent":"#EF4444","High":"#F59E0B","Normal":"#6366F1","Low":"#636E8A"}
    for a in ANNOUNCEMENTS:
        if type_f!="All" and a["type"]!=type_f: continue
        if prio_f!="All" and a["priority"]!=prio_f: continue
        border=bc.get(a["priority"],"#6366F1")
        pct=a["read_pct"]
        st.markdown(
            f'<div class="los-card" style="border-left:3px solid {border};margin-bottom:14px;">'
            '<div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:10px;">'
            '<div style="display:flex;gap:8px;flex-wrap:wrap;">'
            f'<span class="badge badge-purple">{a["type"]}</span>'
            f'<span class="badge {pb[a["priority"]]}">{a["priority"]}</span>'
            '</div>'
            f'<div style="font-size:11px;color:#2A2E4A;text-align:right;">{a["read"]}/{a["total"]} read · {a["date"]}</div>'
            '</div>'
            f'<div style="font-size:15px;font-weight:700;color:#fff;margin-bottom:6px;">{a["title"]}</div>'
            f'<div style="font-size:13px;color:#7080A0;line-height:1.7;margin-bottom:12px;">{a["body"]}</div>'
            '<div style="background:#1A1E30;border-radius:4px;height:4px;margin-bottom:6px;">'
            f'<div style="background:#6366F1;height:100%;width:{pct}%;border-radius:4px;"></div></div>'
            f'<div style="display:flex;justify-content:space-between;font-size:11px;color:#3A3E5A;">'
            f'<span>— {a["author"]}</span><span>{pct}% read</span></div>'
            '</div>',
            unsafe_allow_html=True)

with tab2:
    st.markdown('<div class="los-card">', unsafe_allow_html=True)
    with st.form("ann_form"):
        ac1,ac2=st.columns(2)
        with ac1:
            atitle=st.text_input("Title *")
            atype=st.selectbox("Type *",["Info","Update","Compliance","Policy","Event"])
        with ac2:
            aud=st.selectbox("Audience *",["All Employees","Engineering","HR","Finance","Managers Only"])
            aprio=st.selectbox("Priority *",["Normal","Urgent","High","Low"])
        abody=st.text_area("Message *",height=150,placeholder="Write your announcement here...")
        apin=st.checkbox("📌 Pin to top")
        if st.form_submit_button("📣 Post Announcement",type="primary",use_container_width=True):
            if atitle and abody:
                st.success(f"✅ '{atitle}' posted to '{aud}'!")
            else:
                st.error("Please fill in Title and Message.")
    st.markdown('</div>',unsafe_allow_html=True)
