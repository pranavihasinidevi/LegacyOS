"""LegacyOS — Risk Dashboard 🛡️"""
import streamlit as st, plotly.graph_objects as go, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sidebar import render_sidebar
from data import KNOWLEDGE, EMPLOYEES, DEPARTMENTS, DEPT_COLORS, AVG_CONC, COMPANY_RISK
_lp = os.path.join(os.path.dirname(os.path.dirname(__file__)),"assets","logo.png")
st.set_page_config(page_title="LegacyOS — Risk Dashboard", page_icon=_lp if os.path.exists(_lp) else "🛡️", layout="wide", initial_sidebar_state="expanded")
render_sidebar("Risk Dashboard")

st.markdown(
    '<div style="display:flex;align-items:center;gap:16px;margin-bottom:4px;">'
    "<h1 class='los-title' style='margin:0;'>🛡️ Knowledge Risk Score</h1>"
    '<span class="badge badge-green" style="font-size:12px;padding:5px 14px;">Flagship Feature</span></div>',
    unsafe_allow_html=True)
st.markdown("<p class='los-subtitle'>Identify departments at risk of losing critical knowledge if key employees leave.</p>", unsafe_allow_html=True)
st.markdown('<p style="font-size:12px;color:#3A3E5A;margin-bottom:20px;"><b>Formula:</b> (Top-2 employee entries ÷ Total dept entries) × 100 = Concentration %</p>', unsafe_allow_html=True)

risk_c="#EF4444" if COMPANY_RISK=="High" else "#F59E0B"
st.markdown(
    f'<div class="los-card" style="background:#1A0A0A;border:1px solid #3D0F0F;margin-bottom:20px;">'
    f'<div style="font-size:13px;color:#7080A0;margin-bottom:8px;">Overall Company Knowledge Risk</div>'
    f'<div style="font-size:42px;font-weight:800;color:{risk_c};margin-bottom:8px;">{COMPANY_RISK}</div>'
    f'<div style="font-size:14px;color:#CDD6F4;margin-bottom:4px;">Average concentration: <b>{AVG_CONC}%</b></div>'
    f'<div style="font-size:13px;color:#7080A0;">🚨 Critical — immediate knowledge transfer plans required.</div></div>',
    unsafe_allow_html=True)

months=["Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec","Jan","Feb","Mar"]
conc=[88,86,89,91,90,92,91,93,91,92,91,91.6]
fig_line=go.Figure(go.Scatter(x=months,y=conc,mode="lines+markers",
    line=dict(color="#EF4444",width=3),
    marker=dict(color="#fff",size=7,line=dict(color="#EF4444",width=2)),
    fill="tozeroy",fillcolor="rgba(239,68,68,0.1)"))
fig_line.update_layout(
    title=dict(text="Avg Concentration %",font=dict(color="#F1F5F9",size=14,family="Inter")),
    paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#5A6280",family="Inter"),
    xaxis=dict(showgrid=False,tickfont=dict(color="#4A5270")),
    yaxis=dict(showgrid=True,gridcolor="rgba(255,255,255,.05)",tickfont=dict(color="#4A5270"),range=[80,100]),
    margin=dict(l=0,r=0,t=44,b=0),height=220)
st.plotly_chart(fig_line,use_container_width=True)

st.markdown("---")
st.markdown("<div style='font-size:15px;font-weight:700;color:#fff;margin-bottom:14px;'>🚨 Department Risk Assessment</div>",unsafe_allow_html=True)

rc={"Critical":"#EF4444","High":"#F97316","Medium":"#F59E0B","Low":"#10B981"}
rb={"Critical":"badge-red","High":"badge-orange","Medium":"badge-yellow","Low":"badge-green"}
dept_risk=[
    ("Maintenance","Critical",95,"Only 1 of 3 staff documented","🔴","Immediate action needed"),
    ("Operations","High",82,"Key processes undocumented","🟠","Create handover docs now"),
    ("IT Support","Medium",65,"Partial documentation only","🟡","Add 2 more entries"),
    ("HR","Medium",58,"Policy gaps identified","🟡","Update leave policy"),
    ("Engineering","Low",30,"Well documented team","🟢","Maintain current cadence"),
    ("Finance","Low",28,"Templates all in place","🟢","Annual review due soon"),
]
for dept,risk,score,reason,dot,action in dept_risk:
    dc=DEPT_COLORS.get(dept,"#6366F1")
    st.markdown(
        f'<div class="los-card" style="border-left:3px solid {rc[risk]};margin-bottom:8px;">'
        '<div style="display:flex;align-items:center;gap:14px;">'
        f'<div style="min-width:130px;font-weight:600;color:#fff;font-size:14px;">{dot} {dept}</div>'
        f'<div style="min-width:90px;"><span class="badge {rb[risk]}">{risk}</span></div>'
        '<div style="flex:1;">'
        f'<div style="background:#1A1E30;border-radius:4px;height:7px;margin-bottom:5px;">'
        f'<div style="background:{rc[risk]};height:100%;width:{score}%;border-radius:4px;"></div></div>'
        f'<div style="font-size:11px;color:#4A5270;">{reason}</div></div>'
        f'<div style="min-width:180px;font-size:12px;color:#7080A0;text-align:right;">→ {action}</div>'
        '</div></div>',
        unsafe_allow_html=True)

st.markdown("---")
col1,col2=st.columns(2)
with col1:
    st.markdown("<div style='font-size:15px;font-weight:700;color:#fff;margin-bottom:14px;'>⚠️ Single Points of Failure</div>",unsafe_allow_html=True)
    for name,dept,reason in [
        ("Mohan Das","Maintenance","Only person who knows HVAC system config"),
        ("Vikram Nair","IT Support","Sole admin for firewall & network config"),
        ("Kiran Rao","Operations","Only one with all vendor contact details"),
        ("Sneha Patel","Finance","Only one who handles the audit process"),
    ]:
        dc=DEPT_COLORS.get(dept,"#6366F1")
        ini="".join([w[0] for w in name.split()[:2]])
        st.markdown(
            '<div class="los-card" style="display:flex;align-items:center;gap:12px;border-left:3px solid #EF4444;margin-bottom:8px;">'
            f'<div style="width:36px;height:36px;background:#EF444420;border-radius:50%;'
            f'display:flex;align-items:center;justify-content:center;font-weight:700;color:#EF4444;font-size:13px;flex-shrink:0;">{ini}</div>'
            '<div>'
            f'<div style="font-weight:600;color:#fff;font-size:13px;">⚠️ {name}'
            f'<span style="color:#4A5270;font-size:11px;font-weight:400;"> · {dept}</span></div>'
            f'<div style="font-size:11px;color:#EF4444;margin-top:2px;">{reason}</div>'
            '</div></div>',
            unsafe_allow_html=True)

with col2:
    risk_counts={"Critical":1,"High":1,"Medium":2,"Low":2}
    fig2=go.Figure(go.Bar(x=list(risk_counts.keys()),y=list(risk_counts.values()),
        marker_color=["#EF4444","#F97316","#F59E0B","#10B981"],showlegend=False,marker_line_width=0))
    fig2.update_layout(title=dict(text="Departments by Risk Level",font=dict(color="#F1F5F9",size=14,family="Inter")),
        paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#5A6280",family="Inter"),
        xaxis=dict(gridcolor="#1C2035"),yaxis=dict(gridcolor="#1C2035",dtick=1),
        margin=dict(l=0,r=0,t=44,b=0),height=280)
    st.plotly_chart(fig2,use_container_width=True)
