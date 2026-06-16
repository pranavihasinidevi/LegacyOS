"""LegacyOS — Team Directory 👥"""
import streamlit as st, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sidebar import render_sidebar
from data import EMPLOYEES, KNOWLEDGE, DEPT_COLORS
_lp = os.path.join(os.path.dirname(os.path.dirname(__file__)),"assets","logo.png")
st.set_page_config(page_title="LegacyOS — Teams", page_icon=_lp if os.path.exists(_lp) else "👥", layout="wide", initial_sidebar_state="expanded")
render_sidebar("Team Directory")
st.markdown("<h1 class='los-title'>👥 Team Directory</h1>", unsafe_allow_html=True)
st.markdown(f"<p class='los-subtitle'>{len(EMPLOYEES)} employees · {len(DEPT_COLORS)} departments</p>", unsafe_allow_html=True)

sc1,sc2,sc3=st.columns([3,1.3,1.3])
with sc1: search=st.text_input("","",placeholder="🔍  Name or role...",label_visibility="collapsed")
with sc2: dept_f=st.selectbox("",["All"]+list(DEPT_COLORS.keys()),label_visibility="collapsed")
with sc3: risk_f=st.selectbox("",["All","Critical","High","Medium","Low"],label_visibility="collapsed")

filtered=EMPLOYEES
if search:
    q=search.lower()
    filtered=[e for e in filtered if q in e["name"].lower() or q in e["role"].lower()]
if dept_f!="All": filtered=[e for e in filtered if e["dept"]==dept_f]
if risk_f!="All": filtered=[e for e in filtered if e["risk"]==risk_f]

active=len([e for e in filtered if e["status"]=="Active"])
critical=len([e for e in filtered if e["risk"]=="Critical"])
total_entries=sum(e["entries"] for e in filtered)
c1,c2,c3,c4=st.columns(4)
c1.metric("👥 Showing",len(filtered))
c2.metric("✅ Active",active)
c3.metric("🔴 Critical",critical)
c4.metric("📚 Total Entries",total_entries)
st.markdown("---")

rc={"Critical":"#EF4444","High":"#F97316","Medium":"#F59E0B","Low":"#10B981"}
rb={"Critical":"badge-red","High":"badge-orange","Medium":"badge-yellow","Low":"badge-green"}

cols=st.columns(3)
for i,emp in enumerate(filtered):
    dc=DEPT_COLORS.get(emp["dept"],"#6366F1")
    with cols[i%3]:
        st.markdown(
            '<div class="los-card" style="margin-bottom:12px;">'
            '<div style="display:flex;align-items:center;gap:10px;margin-bottom:12px;">'
            f'<div style="width:44px;height:44px;border-radius:50%;background:{dc}33;'
            f'display:flex;align-items:center;justify-content:center;font-weight:700;'
            f'color:{dc};font-size:15px;flex-shrink:0;">{emp["initials"]}</div>'
            '<div><div style="font-size:14px;font-weight:700;color:#fff;">'
            f'{emp["name"]}</div>'
            f'<div style="font-size:11px;color:#4A5270;">{emp["role"]}</div></div></div>'
            '<div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px;">'
            f'<span class="badge" style="background:{dc}22;color:{dc};">{emp["dept"]}</span>'
            f'<span class="badge badge-green">Active</span></div>'
            '<div style="display:flex;justify-content:space-between;margin-bottom:4px;">'
            f'<div style="text-align:center;"><div style="font-size:18px;font-weight:700;color:{dc};">{emp["entries"]}</div>'
            f'<div style="font-size:10px;color:#4A5270;">Entries</div></div>'
            f'<div style="text-align:center;"><div style="font-size:18px;font-weight:700;color:#10B981;">{emp["kscore"]}</div>'
            f'<div style="font-size:10px;color:#4A5270;">K-Score</div></div>'
            f'<div style="text-align:center;"><div style="font-size:13px;font-weight:700;color:{rc[emp["risk"]]};">{emp["risk"]}</div>'
            f'<div style="font-size:10px;color:#4A5270;">Risk</div></div></div>'
            f'<div style="font-size:11px;color:#2A2E4A;margin-top:6px;">✉️ {emp["email"]}</div>'
            '</div>',
            unsafe_allow_html=True)
