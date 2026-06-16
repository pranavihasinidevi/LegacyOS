"""LegacyOS — Handover Docs 🔄"""
import streamlit as st, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sidebar import render_sidebar
from data import HANDOVERS, DEPT_COLORS
_lp = os.path.join(os.path.dirname(os.path.dirname(__file__)),"assets","logo.png")
st.set_page_config(page_title="LegacyOS — Handover Docs", page_icon=_lp if os.path.exists(_lp) else "🔄", layout="wide", initial_sidebar_state="expanded")
render_sidebar("Handover Docs")
st.markdown("<h1 class='los-title'>🔄 Handover Documentation</h1>", unsafe_allow_html=True)
st.markdown("<p class='los-subtitle'>Capture institutional knowledge before employees exit.</p>", unsafe_allow_html=True)

tab1, tab2 = st.tabs(["📋 View Handovers", "➕ New Handover"])

with tab1:
    sb={"Pending Approval":"badge-yellow","Approved":"badge-green","Draft":"badge-gray"}
    for h in HANDOVERS:
        dc=DEPT_COLORS.get(h["dept"],"#6366F1")
        pct=h["pct"]
        pct_c="#10B981" if pct==100 else ("#F59E0B" if pct>50 else "#EF4444")
        with st.expander(f"{h['name']} · {h['dept']} · {h['status']} ({pct}% complete)"):
            hc1,hc2=st.columns([3,1])
            with hc1:
                st.markdown(
                    f'<div style="display:flex;align-items:center;gap:12px;margin-bottom:16px;">'
                    f'<div style="width:44px;height:44px;border-radius:50%;background:{dc}22;'
                    f'display:flex;align-items:center;justify-content:center;font-weight:700;'
                    f'color:{dc};font-size:16px;flex-shrink:0;">{h["initials"]}</div>'
                    f'<div><div style="font-size:16px;font-weight:700;color:#fff;">{h["name"]}</div>'
                    f'<div style="font-size:12px;color:#4A5270;">{h["dept"]} · Last day: {h["last_day"]}</div></div>'
                    f'<span class="badge {sb[h["status"]]}">{h["status"]}</span></div>',
                    unsafe_allow_html=True)
                c1,c2=st.columns(2)
                with c1:
                    st.markdown('<div style="font-size:10px;font-weight:700;color:#5A6280;text-transform:uppercase;letter-spacing:.08em;margin-bottom:6px;">RESPONSIBILITIES</div>',unsafe_allow_html=True)
                    st.markdown(f'<div style="font-size:13px;color:#CDD6F4;line-height:1.7;">{h["responsibilities"]}</div>',unsafe_allow_html=True)
                    st.markdown('<div style="font-size:10px;font-weight:700;color:#5A6280;text-transform:uppercase;letter-spacing:.08em;margin:12px 0 6px;">KEY CONTACTS</div>',unsafe_allow_html=True)
                    st.markdown(f'<div style="font-size:13px;color:#CDD6F4;">{h["contacts"]}</div>',unsafe_allow_html=True)
                with c2:
                    st.markdown('<div style="font-size:10px;font-weight:700;color:#5A6280;text-transform:uppercase;letter-spacing:.08em;margin-bottom:6px;">CURRENT TASKS</div>',unsafe_allow_html=True)
                    st.markdown(f'<div style="font-size:13px;color:#CDD6F4;line-height:1.7;">{h["tasks"]}</div>',unsafe_allow_html=True)
                    if h["lessons"]:
                        st.markdown('<div style="font-size:10px;font-weight:700;color:#5A6280;text-transform:uppercase;letter-spacing:.08em;margin:12px 0 6px;">LESSONS LEARNED</div>',unsafe_allow_html=True)
                        st.markdown(f'<div style="font-size:13px;color:#CDD6F4;">{h["lessons"]}</div>',unsafe_allow_html=True)
                st.markdown(f'<div style="font-size:11px;color:#2A2E4A;margin-top:10px;">Assigned manager: {h["manager"]}</div>',unsafe_allow_html=True)
            with hc2:
                st.markdown(
                    f'<div class="los-card" style="text-align:center;">'
                    f'<div style="font-size:11px;color:#4A5270;margin-bottom:8px;">Completion</div>'
                    f'<div style="font-size:32px;font-weight:800;color:{pct_c};">{pct}%</div>'
                    f'<div style="background:#1A1E30;border-radius:4px;height:6px;margin:10px 0;">'
                    f'<div style="background:{pct_c};height:100%;width:{pct}%;border-radius:4px;"></div></div>'
                    f'<div style="font-size:11px;color:#4A5270;">{h["status"]}</div></div>',
                    unsafe_allow_html=True)
                if h["status"]=="Pending Approval":
                    if st.button("✅ Approve", key=f"approve_{h['name']}", use_container_width=True):
                        st.success(f"✅ {h['name']}'s handover approved!")

with tab2:
    st.markdown('<div class="los-card">', unsafe_allow_html=True)
    st.markdown('<div style="font-size:16px;font-weight:700;color:#fff;margin-bottom:16px;">Submit Handover Document</div>', unsafe_allow_html=True)
    with st.form("handover_form"):
        hc1,hc2=st.columns(2)
        with hc1:
            emp_name=st.text_input("Employee Name *")
            dept_h=st.selectbox("Department *",list(DEPT_COLORS.keys()))
        with hc2:
            last_day=st.date_input("Last Day *")
            manager=st.text_input("Assigned Manager *")
        resp=st.text_area("Responsibilities *",height=80,placeholder="List your main responsibilities...")
        tasks=st.text_area("Current Tasks & Status *",height=80,placeholder="What's in progress and at what stage?")
        hc3,hc4=st.columns(2)
        with hc3: contacts=st.text_area("Important Contacts",height=80,placeholder="Key people to reach out to (name + context)")
        with hc4: lessons=st.text_area("Lessons Learned",height=80,placeholder="What would you tell your successor?")
        pending=st.text_area("Pending Issues",height=70,placeholder="Any unresolved issues or blockers?")
        if st.form_submit_button("📤 Submit Handover Document",type="primary",use_container_width=True):
            if emp_name and resp and tasks and manager:
                st.success(f"✅ Handover document submitted for {emp_name}! Pending manager approval.")
            else:
                st.error("Please fill in all required fields (*).")
    st.markdown('</div>', unsafe_allow_html=True)
