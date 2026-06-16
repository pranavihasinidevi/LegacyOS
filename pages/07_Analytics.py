"""LegacyOS — Analytics 📈"""
import streamlit as st, plotly.graph_objects as go, os, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sidebar import render_sidebar
from data import KNOWLEDGE, EMPLOYEES, DEPARTMENTS, DEPT_COLORS, AVG_CONC
_lp = os.path.join(os.path.dirname(os.path.dirname(__file__)),"assets","logo.png")
st.set_page_config(page_title="LegacyOS — Analytics", page_icon=_lp if os.path.exists(_lp) else "📈", layout="wide", initial_sidebar_state="expanded")
render_sidebar("Analytics")
st.markdown("<h1 class='los-title'>📈 Analytics & Reporting</h1>", unsafe_allow_html=True)
st.markdown("<p class='los-subtitle'>Knowledge health metrics across your organization.</p>", unsafe_allow_html=True)

total_views=sum(k["views"] for k in KNOWLEDGE)
verified=len([k for k in KNOWLEDGE if k["verified"]])
c1,c2,c3,c4=st.columns(4)
c1.metric("👁 Total Views",f"{total_views:,}","↑ 18% this month")
c2.metric("📋 Contributions",len(KNOWLEDGE),"↑ 12 this month")
c3.metric("✅ Verified",verified,"manager approved")
c4.metric("👤 Active Users","13","of 15 employees")
st.markdown("---")

col1,col2=st.columns(2)
with col1:
    dept_counts={d:len([k for k in KNOWLEDGE if k["dept"]==d]) for d in DEPARTMENTS}
    fig=go.Figure(go.Bar(x=list(dept_counts.keys()),y=list(dept_counts.values()),
        marker_color=[DEPT_COLORS.get(d,"#6366F1") for d in dept_counts],marker_line_width=0))
    fig.update_layout(title=dict(text="Department Contributions",font=dict(color="#F1F5F9",size=14,family="Inter")),
        paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#5A6280",family="Inter"),
        xaxis=dict(showgrid=False,tickfont=dict(color="#4A5270")),
        yaxis=dict(showgrid=True,gridcolor="rgba(255,255,255,.05)",tickfont=dict(color="#4A5270")),
        margin=dict(l=0,r=0,t=44,b=0),height=280)
    st.plotly_chart(fig,use_container_width=True)

with col2:
    all_tags=[]
    for k in KNOWLEDGE:
        all_tags.extend(k["tags"])
    tag_counts=Counter(all_tags).most_common(8)
    tags_sorted=sorted(tag_counts,key=lambda x:x[1])
    colors_t=["#5B8AF5","#06B6D4","#EF4444","#F59E0B","#10B981","#8B5CF6","#F97316","#6366F1"]
    fig2=go.Figure(go.Bar(y=[t[0] for t in tags_sorted],x=[t[1] for t in tags_sorted],orientation="h",
        marker_color=colors_t[:len(tags_sorted)],marker_line_width=0))
    fig2.update_layout(title=dict(text="🔥 Trending Topics",font=dict(color="#F1F5F9",size=14,family="Inter")),
        paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#5A6280",family="Inter"),
        xaxis=dict(showgrid=True,gridcolor="rgba(255,255,255,.05)",tickfont=dict(color="#4A5270")),
        yaxis=dict(showgrid=False,tickfont=dict(color="#CDD6F4")),
        margin=dict(l=0,r=0,t=44,b=0),height=280)
    st.plotly_chart(fig2,use_container_width=True)

st.markdown("---")
col3,col4=st.columns(2)

with col3:
    st.markdown("<div style='font-size:15px;font-weight:700;color:#fff;margin-bottom:14px;'>🏆 Top Contributors</div>",unsafe_allow_html=True)
    contrib=Counter(k["author"] for k in KNOWLEDGE)
    top5=contrib.most_common(5)
    max_c=top5[0][1] if top5 else 1
    colors_c=["#5B8AF5","#8B5CF6","#10B981","#F59E0B","#06B6D4"]
    for (name,count),color in zip(top5,colors_c):
        emp_data=next((e for e in EMPLOYEES if e["name"]==name),{})
        dept=emp_data.get("dept","—")
        pct=int((count/max_c)*100)
        st.markdown(
            f'<div style="margin-bottom:14px;">'
            f'<div style="display:flex;justify-content:space-between;margin-bottom:5px;">'
            f'<span style="color:#fff;font-size:13px;font-weight:600;">{name}'
            f'<span style="color:#4A5270;font-weight:400;font-size:11px;"> · {dept}</span></span>'
            f'<span style="color:#7080A0;font-size:12px;">{count} entries</span></div>'
            f'<div style="background:#1A1E30;border-radius:4px;height:6px;">'
            f'<div style="background:{color};height:100%;width:{pct}%;border-radius:4px;"></div></div></div>',
            unsafe_allow_html=True)

with col4:
    fig3=go.Figure(go.Indicator(mode="gauge+number",value=AVG_CONC,
        title={"text":"Knowledge Health Score","font":{"color":"#fff","size":14}},
        gauge={"axis":{"range":[0,100],"tickcolor":"#4A5270","tickfont":{"color":"#7080A0"}},
               "bar":{"color":"#7C6FF7"},"bgcolor":"#1E2130",
               "steps":[{"range":[0,50],"color":"#1a0a0a"},{"range":[50,75],"color":"#1a1500"},{"range":[75,100],"color":"#0a1a0a"}],
               "threshold":{"line":{"color":"#10B981","width":3},"thickness":0.75,"value":90}},
        number={"suffix":"%","font":{"color":"#fff","size":42}}))
    fig3.update_layout(paper_bgcolor="#0B0F1A",font_color="#fff",height=310,margin=dict(t=40,b=10,l=20,r=20))
    st.plotly_chart(fig3,use_container_width=True)
