"""LegacyOS — Knowledge Base 🔍"""
import streamlit as st, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sidebar import render_sidebar
from data import KNOWLEDGE, DEPT_COLORS
_lp = os.path.join(os.path.dirname(os.path.dirname(__file__)),"assets","logo.png")
st.set_page_config(page_title="LegacyOS — Knowledge Base", page_icon=_lp if os.path.exists(_lp) else "🔍", layout="wide", initial_sidebar_state="expanded")
render_sidebar("Knowledge Base")
st.markdown("<h1 class='los-title'>🔍 Knowledge Base</h1>", unsafe_allow_html=True)
st.markdown(f"<p class='los-subtitle'>{len(KNOWLEDGE)} entries · Problems · Solutions · SOPs · Lessons Learned</p>", unsafe_allow_html=True)
fc1,fc2,fc3 = st.columns([3,1.3,1.3])
with fc1: search = st.text_input("","",placeholder="🔍  Search by keyword, tag, or author...", label_visibility="collapsed")
with fc2: dept_f = st.selectbox("",["All Departments"]+list(DEPT_COLORS.keys()), label_visibility="collapsed")
with fc3: prio_f = st.selectbox("",["All Priorities","Critical","High","Medium","Low"], label_visibility="collapsed")
filtered = KNOWLEDGE
if search:
    q=search.lower()
    filtered=[e for e in filtered if q in e["title"].lower() or q in e["author"].lower() or any(q in t for t in e["tags"])]
if dept_f!="All Departments": filtered=[e for e in filtered if e["dept"]==dept_f]
if prio_f!="All Priorities":  filtered=[e for e in filtered if e["priority"]==prio_f]
st.markdown(f'<p style="font-size:13px;color:#4A5270;margin-bottom:12px;">{len(filtered)} result(s)</p>', unsafe_allow_html=True)
pc={"Critical":"#EF4444","High":"#F97316","Medium":"#F59E0B","Low":"#10B981"}
pb={"Critical":"badge-red","High":"badge-orange","Medium":"badge-yellow","Low":"badge-green"}
for e in filtered:
    v="✅" if e["verified"] else "⏳"
    dc=DEPT_COLORS.get(e["dept"],"#6366F1")
    with st.expander(f"{e['title']} · {e['dept']} · {e['priority']} {v}"):
        cm,cs=st.columns([3,1])
        with cm:
            tags="".join(f'<span class="badge badge-purple">#{t}</span>' for t in e["tags"])
            st.markdown(
                '<div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:12px;">'
                f'<span class="badge" style="background:{dc}22;color:{dc};">{e["dept"]}</span>'
                f'<span class="badge badge-blue">{e["type"]}</span>'
                f'<span class="badge {pb[e["priority"]]}">{e["priority"]}</span>'
                f'{tags}</div>',unsafe_allow_html=True)
        with cs:
            mv="✓ Manager Verified" if e["verified"] else "⏳ Pending"
            vc="#6EE7B7" if e["verified"] else "#FCD34D"
            st.markdown(f'<div style="text-align:right;font-size:13px;color:#4A5270;">'
                        f'👁 {e["views"]} &nbsp;👍 {e["likes"]}<br>⭐ {e["rating"]}<br>'
                        f'<span style="color:{vc};font-size:11px;">{mv}</span></div>',unsafe_allow_html=True)
        st.markdown(
            '<div style="background:#0E1020;border-left:3px solid #6C47FF;padding:10px 14px;border-radius:0 8px 8px 0;margin-bottom:10px;">'
            '<div style="font-size:10px;font-weight:700;color:#6C47FF;text-transform:uppercase;letter-spacing:.1em;margin-bottom:4px;">Problem</div>'
            f'<div style="font-size:13px;color:#CDD6F4;line-height:1.7;">{e["problem"]}</div></div>'
            '<div style="background:#0E1020;border-left:3px solid #10B981;padding:10px 14px;border-radius:0 8px 8px 0;margin-bottom:10px;">'
            '<div style="font-size:10px;font-weight:700;color:#10B981;text-transform:uppercase;letter-spacing:.1em;margin-bottom:4px;">Solution</div>'
            f'<div style="font-size:13px;color:#CDD6F4;line-height:1.7;">{e["solution"]}</div></div>',
            unsafe_allow_html=True)
        st.markdown('<div style="font-size:10px;font-weight:700;color:#5A6280;text-transform:uppercase;letter-spacing:.1em;margin-bottom:8px;">Steps</div>',unsafe_allow_html=True)
        for i,step in enumerate(e["steps"],1):
            st.markdown(
                f'<div style="display:flex;gap:10px;padding:7px 0;border-bottom:1px solid #1C2035;">'
                f'<span style="color:#6C47FF;font-weight:700;min-width:18px;">{i}.</span>'
                f'<span style="font-size:13px;color:#CDD6F4;">{step}</span></div>',
                unsafe_allow_html=True)
