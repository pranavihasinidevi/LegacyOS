"""📊 Dashboard — LegacyOS"""

import streamlit as st
import plotly.graph_objects as go
from data import (
    KNOWLEDGE,
    EMPLOYEES,
    ANNOUNCEMENTS,
    DEPARTMENTS,
    DEPT_COLORS,
    COMPANY_RISK,
    AVG_CONC,
)

st.markdown(
    """
    <h1 style="font-family:Inter,sans-serif;font-weight:700;margin-bottom:4px">
        📊 Dashboard
    </h1>
    <p style="color:#94A3B8;font-size:14px;margin-bottom:22px">
        Your company knowledge health at a glance.
    </p>
    """,
    unsafe_allow_html=True,
)

verified = len([k for k in KNOWLEDGE if k.get("verified")])

# KPI Row
c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("📚 Knowledge Entries", len(KNOWLEDGE), "total entries")
c2.metric("👤 Employees", len(EMPLOYEES), f"{len(DEPARTMENTS)} departments")
c3.metric("✅ Verified", verified, "manager approved")
c4.metric("⭐ Avg Rating", "4.5★", "top rated: 4.9")
c5.metric("🛡️ Avg Risk", f"{AVG_CONC}%", "concentration")

st.markdown("---")

# Charts
col1, col2 = st.columns(2)

with col1:
    dept_counts = {
        d: len([k for k in KNOWLEDGE if k.get("dept") == d])
        for d in DEPARTMENTS
    }

    fig = go.Figure(
        go.Bar(
            x=list(dept_counts.keys()),
            y=list(dept_counts.values()),
            marker_color=[DEPT_COLORS.get(d, "#6366F1") for d in dept_counts],
            marker_line_width=0,
        )
    )

    fig.update_layout(
        title="📊 Department Contributions",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#94A3B8", family="Inter"),
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,.08)"),
        margin=dict(l=0, r=0, t=40, b=0),
        height=280,
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:
    months = ["Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar"]
    trend = [32, 45, 38, 61, 55, 89, 74, 92, 68, 103, 87, 120]

    fig2 = go.Figure(
        go.Bar(
            x=months,
            y=trend,
            marker_color="#6366F1",
            marker_line_width=0,
        )
    )

    fig2.update_layout(
        title="📈 Knowledge Growth Trend",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#94A3B8", family="Inter"),
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,.08)"),
        margin=dict(l=0, r=0, t=40, b=0),
        height=280,
    )

    st.plotly_chart(fig2, use_container_width=True)

st.markdown("---")

# Bottom Row
b1, b2 = st.columns(2)

with b1:
    st.markdown("### 🔥 Most Viewed Solutions")

    top5 = sorted(KNOWLEDGE, key=lambda x: x.get("views", 0), reverse=True)[:5]

    for i, k in enumerate(top5, 1):
        dept = k.get("dept", "General")
        dc = DEPT_COLORS.get(dept, "#6366F1")
        verified_badge = "✅ Verified" if k.get("verified") else "Pending"

        st.markdown(
            f"""
            <div style="
                padding:12px;
                margin-bottom:10px;
                border-radius:12px;
                background:#111827;
                border:1px solid rgba(255,255,255,0.08);
            ">
                <b style="color:#F1F5F9;">{i}. {k.get("title", "Untitled")}</b><br>
                <span style="color:{dc};font-size:12px;">{dept}</span>
                <span style="color:#94A3B8;font-size:12px;">
                    &nbsp; | 👁 {k.get("views", 0)}
                    &nbsp; | ⭐ {k.get("rating", "N/A")}
                    &nbsp; | {verified_badge}
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )

with b2:
    st.markdown("### 📢 Recent Announcements")

    pc_map = {
        "Urgent": "#EF4444",
        "High": "#F59E0B",
        "Normal": "#6366F1",
        "Low": "#94A3B8",
    }

    for a in ANNOUNCEMENTS[:4]:
        priority = a.get("priority", "Normal")
        pc = pc_map.get(priority, "#6366F1")

        st.markdown(
            f"""
            <div style="
                padding:12px;
                margin-bottom:10px;
                border-radius:12px;
                background:#111827;
                border:1px solid rgba(255,255,255,0.08);
            ">
                <span style="color:{pc};font-size:12px;font-weight:700;">
                    {priority}
                </span><br>
                <b style="color:#F1F5F9;">{a.get("title", "Announcement")}</b><br>
                <span style="color:#94A3B8;font-size:12px;">
                    {a.get("date", "")}
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )

# Risk Alert
if COMPANY_RISK == "High":
    st.error(
        "🚨 High Knowledge Risk Detected — Open Risk Dashboard for department breakdown and recommended actions."
    )