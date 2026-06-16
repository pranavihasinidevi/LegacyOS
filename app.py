# ─────────────────────────────────────────────────────────────────────────────
#  LegacyOS WorkBrain — Single-file app  |  streamlit run app.py
# ─────────────────────────────────────────────────────────────────────────────
import streamlit as st
import datetime, os, base64, io
from collections import Counter

try:
    import plotly.graph_objects as go
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False

try:
    import qrcode
    from PIL import Image as PILImage
    HAS_QR = True
except ImportError:
    HAS_QR = False

# ── Bundled demo QR image (no external lib needed) ─────────────────────────
DEMO_QR_B64 = "iVBORw0KGgoAAAANSUhEUgAAANgAAADYCAIAAAAGQrq6AAADeUlEQVR4nO3dW2oDMRAAQW/I/a/snGAxAonpjasOsH7QzMcgW9f7/X7BtJ/pNwCvlxCJECIJQiRBiCQIkQQhkiBEEoRIghBJECIJQiRBiCQIkQQhkiBEEoRIghBJECIJQiRBiCQIkQQhkiBEEoRIghBJECIJQiRBiCQIkQQhkvB7+gWu6zr9Elvc/U/k6vtffc6u1z3t9P9omogkCJEEIZIgRBKESIIQSRAiCcf3iHem7nfZtRdcff7qc57y/exiIpIgRBKESIIQSRAiCUIkQYgkjO0R7+zaY+3aw+3aC64+f9Wuc5BTTEQShEiCEEkQIglCJEGIJAiRhNwesebp+7mnMBFJECIJQiRBiCQIkQQhkiBEEuwRP6j9T+F/ZSKSIEQShEiCEEkQIglCJEGIJOT2iLXzfKvnEVfPKZ7+vLXv846JSIIQSRAiCUIkQYgkCJEEIZIwtkd8yjm/0/csP+V7OM1EJEGIJAiRBCGSIEQShEiCEEm4nnJebUrt3pf/ykQkQYgkCJEEIZIgRBKESIIQSXjMecRd953UXnfqfa4+5zQTkQQhkiBEEoRIghBJECIJQiTh+B6xtj87/X+Hu0ztBac+r4lIghBJECIJQiRBiCQIkQQhkpA7j7hrf7Zqar9Ye84UE5EEIZIgRBKESIIQSRAiCUIk4fgesXYfce33wlPnC3c9fxcTkQQhkiBEEoRIghBJECIJQiThMb9rfso+7/S5wKnPe5qJSIIQSRAiCUIkQYgkCJEEIZLgvuYPar+nPr2PdB6RryZEEoRIghBJECIJQiRBiCSMnUesudufnf6fwl3fT20vuMpEJEGIJAiRBCGSIEQShEiCEEkYu2dlar+1urdb3c9NnS9cVXufJiIJQiRBiCQIkQQhkiBEEoRIwtge8c6u83mn915T+8XT5xenmIgkCJEEIZIgRBKESIIQSRAiCbk9Ys3qPu/b7n3ZxUQkQYgkCJEEIZIgRBKESIIQSbBH/GDqvulde77Te8pdTEQShEiCEEkQIglCJEGIJAiRhNwesXZOrnbOb+r+6NNMRBKESIIQSRAiCUIkQYgkCJGEsT1i7f/57uy6l+XO1LnD2n7URCRBiCQIkQQhkiBEEoRIghBJuGrn//hOJiIJQiRBiCQIkQQhkiBEEoRIghBJECIJQiRBiCQIkQQhkiBEEoRIwh97rg/KHDN57gAAAABJRU5ErkJggg=="

# ══════════════════════════════════════════════════════════════════════════════
#  DATA
# ══════════════════════════════════════════════════════════════════════════════
DEPT_COLORS = {
    "Engineering":"#5B8AF5","HR":"#8B5CF6","Finance":"#F59E0B",
    "Operations":"#10B981","IT Support":"#06B6D4","Maintenance":"#EF4444","Sales":"#F97316",
}
DEPARTMENTS = list(DEPT_COLORS.keys())

KNOWLEDGE = [
    {"title":"Fix Payment Gateway 502 Timeout","dept":"Engineering","priority":"Critical","verified":True,"type":"Problem/Solution","author":"Arjun Mehta","rating":4.9,"views":421,"likes":94,"tags":["payments","backend","502"],"problem":"Payment gateway returns 502 Bad Gateway during peak traffic (>1000 req/s).","solution":"Increase nginx upstream timeout to 120s, add retry logic, enable connection pooling.","steps":["SSH into gateway-prod-01","Edit nginx.conf — set proxy_read_timeout 120s","Reload: sudo systemctl reload nginx","Deploy retry middleware from PR #482","Monitor error rate — target <0.1%"]},
    {"title":"CI/CD Pipeline Setup Guide","dept":"Engineering","priority":"Critical","verified":True,"type":"SOP","author":"Arjun Mehta","rating":4.9,"views":345,"likes":78,"tags":["cicd","devops","github-actions"],"problem":"No standardised CI/CD pipeline, causing inconsistent deployments.","solution":"GitHub Actions workflow with automated test, build, and deploy stages.","steps":["Copy .github/workflows/deploy.yml from template repo","Configure secrets: DOCKERHUB_TOKEN, AWS_ACCESS_KEY","Set branch protection rules on main","Test with a dry-run PR","Enable Slack deploy notifications"]},
    {"title":"Kubernetes Pod OOMKilled Fix","dept":"Engineering","priority":"High","verified":True,"type":"Problem/Solution","author":"Ravi Kumar","rating":4.8,"views":312,"likes":67,"tags":["k8s","memory","oom","docker"],"problem":"Pods OOMKilled every night at 2am due to analytics job spike.","solution":"Increase memory limits and add HPA for auto-scaling.","steps":["kubectl describe pod <pod-name>","Edit deployment.yaml — limit to 512Mi","kubectl apply -f deployment.yaml","Enable HPA: kubectl autoscale deployment <name> --max=10","Threshold at 75%"]},
    {"title":"SQL Query Optimization Guide","dept":"Engineering","priority":"Medium","verified":True,"type":"Lesson Learned","author":"Sneha Das","rating":4.8,"views":289,"likes":55,"tags":["sql","performance","indexing","python"],"problem":"Slow dashboard queries, some taking 45+ seconds.","solution":"Added composite indexes and rewrote N+1 queries to JOINs.","steps":["EXPLAIN ANALYZE on slow query","Add missing indexes","Replace subqueries with CTEs","Rewrite N+1 as batch JOINs","Verify < 200ms"]},
    {"title":"CRM Lead Scoring Model","dept":"Sales","priority":"High","verified":False,"type":"Problem/Solution","author":"Kiran Rao","rating":4.7,"views":267,"likes":49,"tags":["crm","leads","scoring"],"problem":"Sales team spending equal time on cold and hot leads.","solution":"HubSpot lead scoring model based on page visits, email opens, demo requests.","steps":["Define criteria with sales lead","Configure HubSpot properties","Threshold: score > 60 = Hot","Train reps","Retrain monthly"]},
    {"title":"Employee Onboarding SOP","dept":"HR","priority":"Medium","verified":True,"type":"SOP","author":"Priya Sharma","rating":4.7,"views":198,"likes":43,"tags":["onboarding","hr","sop"],"problem":"Inconsistent onboarding across departments.","solution":"Standardised 5-day checklist approved by all department heads.","steps":["Day 1: IT setup + ID card","Day 2: Orientation + buddy","Day 3: Product/tool walkthroughs","Day 4-5: Shadow sessions","Week 2: 30-day goal setting"]},
    {"title":"GST Reconciliation Automation","dept":"Finance","priority":"High","verified":True,"type":"Lesson Learned","author":"Sneha Patel","rating":4.6,"views":174,"likes":38,"tags":["gst","finance","automation","python"],"problem":"Manual GST reconciliation took 3 days and was error-prone.","solution":"Python/pandas script to auto-match invoices — now takes 2 hours.","steps":["Export GST portal CSV","Run: python gst_reconcile.py --month=YYYY-MM","Review mismatches in report.xlsx","Submit corrections before 20th","Archive file in Finance Drive"]},
    {"title":"Network Security Policy","dept":"IT Support","priority":"Critical","verified":True,"type":"SOP","author":"Vikram Nair","rating":4.8,"views":156,"likes":32,"tags":["security","network","vpn","payroll"],"problem":"No documented VPN/network access policy — Q3 audit finding.","solution":"Comprehensive policy covering VPN, firewall, access tiers, incident response.","steps":["All remote work requires VPN","Production: 2FA + manager approval","Firewall rules reviewed quarterly","Incidents: email security@ within 1h","Annual penetration test"]},
    {"title":"Server Deployment Runbook","dept":"IT Support","priority":"High","verified":True,"type":"SOP","author":"Vikram Nair","rating":4.6,"views":134,"likes":29,"tags":["server","deploy","runbook","docker"],"problem":"Ad-hoc deployments causing environment drift.","solution":"12-step deployment runbook with rollback procedures.","steps":["Announce in #deployments","DB snapshot + verify","Deploy via CI/CD only","Smoke tests","Rollback: kubectl rollout undo"]},
    {"title":"HVAC Maintenance Protocol","dept":"Maintenance","priority":"Critical","verified":True,"type":"SOP","author":"Mohan Das","rating":4.2,"views":134,"likes":28,"tags":["hvac","maintenance","schedule"],"problem":"HVAC failures causing server room temp spikes above 30C.","solution":"Quarterly inspection schedule with documented checklist.","steps":["Inspect filters every 3 months","Check refrigerant bi-annually","Log readings in Maintenance Sheet","Escalate anomalies within 2h","Annual vendor full-service"]},
    {"title":"Leave Policy 2025","dept":"HR","priority":"Low","verified":True,"type":"SOP","author":"Priya Sharma","rating":4.5,"views":142,"likes":31,"tags":["leave","hr","policy"],"problem":"Policy gaps around menstrual leave and casual leave count.","solution":"Revised with 2 extra casual leaves and menstrual leave clause.","steps":["Circulate updated PDF","Update HR portal","Managers sign off","Effective April 1st","Annual review in January"]},
    {"title":"Budget Template Q1 2025","dept":"Finance","priority":"Low","verified":True,"type":"SOP","author":"Sneha Patel","rating":4.3,"views":88,"likes":19,"tags":["budget","finance","template"],"problem":"Different formats causing 2-week consolidation delays.","solution":"Standardised Excel template with locked formulas and auto-summary.","steps":["Download from Finance Drive > Templates","Fill dept name + head","Submit by 25th prior month","Finance consolidates in 3 days","Revisions by 5th"]},
    {"title":"Vendor Contact Directory","dept":"Operations","priority":"Medium","verified":False,"type":"SOP","author":"Kiran Rao","rating":4.1,"views":76,"likes":14,"tags":["vendor","directory","operations"],"problem":"Vendor contacts scattered in personal emails.","solution":"Shared Google Sheet with contacts, SLAs, and contract expiry.","steps":["Open Vendor Directory in Drive > Operations","Add vendors using template row","Update SLA when contracts renew","Flag expired in red","Review quarterly"]},
    {"title":"Emergency Exit Procedure","dept":"Maintenance","priority":"High","verified":True,"type":"SOP","author":"Mohan Das","rating":4.0,"views":29,"likes":8,"tags":["safety","emergency","exit"],"problem":"Staff unfamiliar with emergency exits — fire drill audit finding.","solution":"Posted floor plan + digital SOP with biannual drill schedule.","steps":["Exits marked on all floors","Muster point: parking lot gate A","Drill every 6 months","Update warden list when staff changes","Annual review with Facilities"]},
    {"title":"Firewall Config Backup","dept":"IT Support","priority":"Medium","verified":True,"type":"SOP","author":"Vikram Nair","rating":4.4,"views":67,"likes":15,"tags":["firewall","backup","security"],"problem":"Firewall configs not backed up — found during incident response drill.","solution":"Automated weekly backup to S3 with 90-day retention.","steps":["Cron runs Sunday 2 AM","Export to /backups/firewall/","aws s3 sync","Email alert to IT team","Monthly restore test"]},
]

EMPLOYEES = [
    {"name":"Arjun Mehta","ini":"AM","dept":"Engineering","role":"Senior Engineer","email":"arjun@workbrain.io","entries":42,"kscore":88,"risk":"Critical","status":"Active"},
    {"name":"Priya Sharma","ini":"PS","dept":"HR","role":"HR Manager","email":"priya@workbrain.io","entries":31,"kscore":76,"risk":"High","status":"Active"},
    {"name":"Vikram Nair","ini":"VN","dept":"IT Support","role":"IT Admin","email":"vikram@workbrain.io","entries":57,"kscore":91,"risk":"Critical","status":"Active"},
    {"name":"Ravi Kumar","ini":"RK","dept":"Engineering","role":"Backend Dev","email":"ravi@workbrain.io","entries":18,"kscore":62,"risk":"Medium","status":"Active"},
    {"name":"Sneha Das","ini":"SD","dept":"Engineering","role":"DevOps","email":"sneha.d@workbrain.io","entries":12,"kscore":55,"risk":"Medium","status":"Active"},
    {"name":"Preet Shah","ini":"PS","dept":"Engineering","role":"Frontend Dev","email":"preet@workbrain.io","entries":8,"kscore":45,"risk":"Low","status":"Active"},
    {"name":"Sneha Patel","ini":"SP","dept":"Finance","role":"CFO","email":"sneha.p@workbrain.io","entries":24,"kscore":71,"risk":"High","status":"Active"},
    {"name":"Raj Gupta","ini":"RG","dept":"Finance","role":"Accountant","email":"raj@workbrain.io","entries":5,"kscore":32,"risk":"Low","status":"Active"},
    {"name":"Kiran Rao","ini":"KR","dept":"Operations","role":"Ops Manager","email":"kiran@workbrain.io","entries":19,"kscore":67,"risk":"High","status":"Active"},
    {"name":"Dev Singh","ini":"DS","dept":"IT Support","role":"IT Lead","email":"devs@workbrain.io","entries":33,"kscore":79,"risk":"High","status":"Active"},
    {"name":"Anu Rao","ini":"AR","dept":"IT Support","role":"Support Eng","email":"anu@workbrain.io","entries":9,"kscore":48,"risk":"Medium","status":"Active"},
    {"name":"Mohan Das","ini":"MD","dept":"Maintenance","role":"Maint. Head","email":"mohan@workbrain.io","entries":15,"kscore":59,"risk":"Critical","status":"Active"},
    {"name":"Meena Pillai","ini":"MP","dept":"Operations","role":"Coordinator","email":"meena@workbrain.io","entries":7,"kscore":41,"risk":"Medium","status":"Active"},
    {"name":"Kiran Rao Jr","ini":"KJ","dept":"Sales","role":"Sales Lead","email":"kiranj@workbrain.io","entries":11,"kscore":52,"risk":"Medium","status":"Active"},
    {"name":"Suresh Nair","ini":"SN","dept":"Maintenance","role":"Technician","email":"suresh@workbrain.io","entries":4,"kscore":33,"risk":"Low","status":"Active"},
]

ANNOUNCEMENTS = [
    {"title":"System Maintenance Tonight","priority":"Urgent","type":"Compliance","date":"2024-03-22","author":"Vikram Nair","read_pct":76,"total":50,"read":38,"body":"All LegacyOS services will be down 11 PM - 2 AM. Please save all work before 10:45 PM."},
    {"title":"Mandatory Cybersecurity Training — April 15","priority":"Urgent","type":"Compliance","date":"2024-03-20","author":"Vikram Nair","read_pct":62,"total":50,"read":31,"body":"All employees must complete the 2024 cybersecurity awareness module before April 15."},
    {"title":"New Leave Policy Effective April 1st","priority":"High","type":"Policy","date":"2024-03-18","author":"Priya Sharma","read_pct":88,"total":50,"read":44,"body":"Revised policy: 2 additional casual leaves + menstrual leave. Full details in HR portal."},
    {"title":"New Onboarding SOP Published","priority":"Normal","type":"Update","date":"2024-03-16","author":"Priya Sharma","read_pct":55,"total":50,"read":28,"body":"Updated Onboarding Process Guide for 2025 is live. HR managers please review and circulate."},
    {"title":"Q1 All-Hands — March 28 at 3 PM IST","priority":"Normal","type":"Event","date":"2024-03-15","author":"Arjun Mehta","read_pct":91,"total":50,"read":46,"body":"Agenda: product roadmap, department wins, open Q&A. Zoom link shared by your manager."},
    {"title":"Q2 Knowledge Audit Complete","priority":"Normal","type":"Info","date":"2024-03-12","author":"Admin","read_pct":44,"total":50,"read":22,"body":"91.6% retention score in Q2. Great effort from Engineering and IT Support!"},
    {"title":"WorkBrain Knowledge Drive — Win Prizes!","priority":"Low","type":"Event","date":"2024-03-10","author":"Arjun Mehta","read_pct":79,"total":50,"read":40,"body":"Top 3 contributors win exclusive rewards. Submit entries, get verified, climb the leaderboard. Ends March 31."},
]

HANDOVERS = [
    {"name":"Kiran Das","ini":"KD","dept":"Engineering","last_day":"2024-03-31","status":"Pending Approval","pct":65,"resp":"Lead frontend architecture, manage junior devs, own CI/CD pipelines","tasks":"Dashboard redesign (70%), API migration (30%)","contacts":"Arun (backend lead), Neha (design)","lessons":"Always document environment-specific configs separately from code","manager":"Arjun Mehta"},
    {"name":"Deepa Iyer","ini":"DI","dept":"Finance","last_day":"2024-02-28","status":"Approved","pct":100,"resp":"GST filing, payroll processing, vendor payments","tasks":"All tasks handed over","contacts":"Rajesh (CA), Meena (accounts)","lessons":"Keep invoice PDFs organized by vendor-month for quick audits","manager":"Sneha Patel"},
    {"name":"Suresh Pillai","ini":"SP","dept":"Maintenance","last_day":"2024-04-15","status":"Draft","pct":30,"resp":"HVAC maintenance, building security, vendor coordination","tasks":"HVAC quarterly check (pending), security audit (not started)","contacts":"BuildingCorp vendor — call Raj: 9876543210","lessons":"","manager":"Mohan Das"},
]

SOPS = [
    {"title":"Employee Offboarding Procedure","dept":"HR","version":"v2.3","status":"Approved","updated":"2024-03-01","downloads":34,"icon":"📄"},
    {"title":"Data Backup & Recovery SOP","dept":"IT Support","version":"v1.8","status":"Approved","updated":"2024-02-15","downloads":56,"icon":"💾"},
    {"title":"Financial Audit Checklist","dept":"Finance","version":"v3.1","status":"Approved","updated":"2024-01-30","downloads":28,"icon":"📊"},
    {"title":"Customer Escalation Protocol","dept":"Operations","version":"v1.2","status":"Approved","updated":"2024-01-20","downloads":19,"icon":"📞"},
    {"title":"Server Incident Response","dept":"IT Support","version":"v2.0","status":"Under Review","updated":"2024-03-10","downloads":41,"icon":"🔧"},
    {"title":"Vendor Onboarding Checklist","dept":"Operations","version":"v1.0","status":"Draft","updated":"2024-03-18","downloads":7,"icon":"📋"},
]

QR_ASSETS = [
    {"name":"Payment Gateway Module","dept":"Engineering","icon":"💳","scans":89,"articles":5,"code":"WB-ENG-001","url":"https://workbrain.app/qr/payment-gateway-module"},
    {"name":"Server Room A","dept":"IT Support","icon":"🖥️","scans":34,"articles":3,"code":"WB-IT-001","url":"https://workbrain.app/qr/server-room-a"},
    {"name":"HR Onboarding Station","dept":"HR","icon":"👤","scans":67,"articles":4,"code":"WB-HR-001","url":"https://workbrain.app/qr/hr-onboarding"},
    {"name":"CNC Machine M-102","dept":"Maintenance","icon":"⚙️","scans":21,"articles":3,"code":"WB-MNT-001","url":"https://workbrain.app/qr/cnc-machine-m102"},
    {"name":"Finance Workstation","dept":"Finance","icon":"💰","scans":43,"articles":3,"code":"WB-FIN-001","url":"https://workbrain.app/qr/finance-workstation"},
]

VOICE_HISTORY = [
    {"title":"Fix payment timeout edge case","dept":"Engineering","duration":"0:28","date":"2024-03-19","status":"Transcribed"},
    {"title":"GST portal March workaround","dept":"Finance","duration":"0:30","date":"2024-03-17","status":"Pending"},
    {"title":"HVAC noise fix procedure","dept":"Maintenance","duration":"0:22","date":"2024-03-15","status":"Transcribed"},
]

AVG_CONC = 91.6
COMPANY_RISK = "High"

# ══════════════════════════════════════════════════════════════════════════════
#  PAGE CONFIG
# ══════════════════════════════════════════════════════════════════════════════
_lp = os.path.join(os.path.dirname(__file__), "assets", "logo.png")
st.set_page_config(
    page_title="LegacyOS — WorkBrain",
    page_icon=_lp if os.path.exists(_lp) else "🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ══════════════════════════════════════════════════════════════════════════════
#  GLOBAL CSS
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Syne:wght@700;800&display=swap');
html,body,[class*="css"]{font-family:'Inter',sans-serif;}
#MainMenu,footer,header{visibility:hidden;}
[data-testid="stSidebarNav"]{display:none;}
[data-testid="stAppViewContainer"],[data-testid="stAppViewContainer"]>.main,[data-testid="stMain"]{background:#0B0F1A;}
[data-testid="stSidebar"]{background:#0F1322 !important;border-right:1px solid #1C2035;min-width:240px !important;max-width:240px !important;}
[data-testid="stSidebar"]>div:first-child{padding:0;}
[data-testid="stSidebar"] .stRadio>label{display:none;}
[data-testid="stSidebar"] .stRadio div[role="radiogroup"]{gap:1px;padding:0 10px;}
[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label{display:flex !important;align-items:center !important;padding:9px 14px !important;font-size:14px !important;font-weight:400 !important;color:#7080A0 !important;border-radius:9px !important;cursor:pointer !important;transition:all 0.15s ease !important;margin:1px 0 !important;background:transparent !important;}
[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label:hover{background:#181F38 !important;color:#CDD6F4 !important;}
[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label:has(input:checked){background:linear-gradient(90deg,#2D1F6E 0%,#1A1F38 100%) !important;color:#FFFFFF !important;font-weight:600 !important;}
[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label>div:first-child{display:none !important;}
[data-testid="metric-container"]{background:#141828 !important;border:1px solid #1C2540 !important;border-radius:14px !important;padding:16px 20px !important;}
[data-testid="stMetricLabel"]{color:#5A6280 !important;font-size:12px !important;}
[data-testid="stMetricValue"]{color:#FFFFFF !important;font-size:24px !important;font-weight:700 !important;}
[data-testid="stMetricDelta"]{color:#50FA7B !important;font-size:11px !important;}
[data-testid="stExpander"]{background:#141828 !important;border:1px solid #1C2540 !important;border-radius:10px !important;margin-bottom:8px !important;}
[data-testid="stExpander"] summary{color:#CDD6F4 !important;font-size:14px !important;}
hr{border-color:#1C2035 !important;}
::-webkit-scrollbar{width:4px;}
::-webkit-scrollbar-track{background:#0B0F1A;}
::-webkit-scrollbar-thumb{background:#252840;border-radius:4px;}
.los-title{font-family:'Syne',sans-serif;font-size:32px;font-weight:800;color:#fff;margin:8px 0 4px;line-height:1.2;}
.los-sub{font-size:14px;color:#4A5270;margin:0 0 20px;}
.los-card{background:#141828;border:1px solid #1C2540;border-radius:12px;padding:14px 16px;margin-bottom:10px;}
.badge{display:inline-block;font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px;margin-right:4px;}
.b-red{background:#3D0F0F;color:#F87171;}
.b-orange{background:#2E1500;color:#FB923C;}
.b-yellow{background:#2E1E00;color:#FCD34D;}
.b-green{background:#0D2E1F;color:#6EE7B7;}
.b-purple{background:#1E1040;color:#A78BFA;}
.b-blue{background:#0A1E3D;color:#60A5FA;}
.b-cyan{background:#0A2030;color:#67E8F9;}
.b-gray{background:#1A1E2E;color:#8892B0;}
/* QR card styles */
.qr-card{background:#141828;border:1px solid #1C2540;border-radius:16px;padding:20px 24px;margin-bottom:18px;display:flex;gap:24px;align-items:flex-start;}
.qr-img-box{background:#ffffff;border-radius:10px;padding:10px;flex-shrink:0;}
.qr-placeholder{width:130px;height:130px;background:#1A1E30;border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:40px;flex-shrink:0;}
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
#  HELPERS
# ══════════════════════════════════════════════════════════════════════════════
def _logo_html():
    lp = os.path.join(os.path.dirname(__file__), "assets", "logo.png")
    if os.path.exists(lp):
        with open(lp,"rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        return (f'<img src="data:image/png;base64,{b64}" '
                f'style="width:46px;height:46px;border-radius:12px;object-fit:cover;flex-shrink:0;">')
    return ('<div style="width:46px;height:46px;border-radius:12px;'
            'background:linear-gradient(135deg,#6C47FF,#3B4FD4);'
            'display:flex;align-items:center;justify-content:center;font-size:24px;">🧠</div>')

def H(t): st.markdown(f"<h1 class='los-title'>{t}</h1>", unsafe_allow_html=True)
def Sub(t): st.markdown(f"<p class='los-sub'>{t}</p>", unsafe_allow_html=True)
def badge(l, c="b-gray"): return f'<span class="badge {c}">{l}</span>'
def pb(p): return {"Critical":"b-red","High":"b-orange","Medium":"b-yellow","Low":"b-green"}.get(p,"b-gray")

def make_qr(url, fg="#000000", bg="#ffffff"):
    qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=8, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color=fg, back_color=bg)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf.getvalue()

def qr_b64(url):
    data = make_qr(url)
    return base64.b64encode(data).decode()

def bar_chart(x, y, colors, title, height=260):
    if not HAS_PLOTLY:
        st.bar_chart(dict(zip(x, y))); return
    fig = go.Figure(go.Bar(x=x, y=y, marker_color=colors, marker_line_width=0))
    fig.update_layout(title=dict(text=title,font=dict(color="#F1F5F9",size=13,family="Inter")),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#5A6280",family="Inter"),
        xaxis=dict(showgrid=False,tickfont=dict(color="#4A5270")),
        yaxis=dict(showgrid=True,gridcolor="rgba(255,255,255,.05)",tickfont=dict(color="#4A5270")),
        margin=dict(l=0,r=0,t=44,b=0), height=height)
    st.plotly_chart(fig, use_container_width=True)

def line_chart(x, y, color, title, height=260):
    if not HAS_PLOTLY:
        import pandas as pd; st.line_chart(pd.DataFrame({"v":y},index=x)); return
    fig = go.Figure(go.Scatter(x=x, y=y, mode="lines+markers",
        line=dict(color=color,width=3),
        marker=dict(color="#fff",size=7,line=dict(color=color,width=2)),
        fill="tozeroy", fillcolor="rgba(99,102,241,0.12)"))
    fig.update_layout(title=dict(text=title,font=dict(color="#F1F5F9",size=13,family="Inter")),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#5A6280",family="Inter"),
        xaxis=dict(showgrid=False,tickfont=dict(color="#4A5270")),
        yaxis=dict(showgrid=True,gridcolor="rgba(255,255,255,.05)",tickfont=dict(color="#4A5270")),
        margin=dict(l=0,r=0,t=44,b=0), height=height)
    st.plotly_chart(fig, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
#  SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
NAV = [
    "📊  Dashboard","🔍  Knowledge Base","📝  Submit Knowledge","🔄  Handover Docs",
    "📋  SOPs & Compliance","📣  Announcements","👥  Team Directory",
    "📈  Analytics","📱  QR Code Access","🛡️  Risk Dashboard",
]
with st.sidebar:
    st.markdown(
        f'<div style="display:flex;align-items:center;gap:12px;padding:22px 16px 16px;">'
        f'{_logo_html()}'
        f'<div><div style="font-size:17px;font-weight:700;line-height:1.2;">'
        f'<span style="color:#fff;">Legacy</span><span style="color:#7C6FFF;">OS</span></div>'
        f'<div style="font-size:11px;color:#3A3E5A;margin-top:1px;">Knowledge Platform</div></div></div>',
        unsafe_allow_html=True)
    page = st.radio("nav", NAV, index=0, label_visibility="collapsed")
    st.markdown(
        '<div style="border-top:1px solid #1C2035;margin:18px 10px 14px;"></div>'
        '<div style="padding:0 18px;font-size:12px;color:#2A2E4A;line-height:1.8;font-style:italic;">'
        'Every employee leaves.<br>Their knowledge doesn\'t.</div>',
        unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
if page == "📊  Dashboard":
    now  = datetime.datetime.now()
    hour = now.hour
    greet = "Good morning" if hour<12 else ("Good afternoon" if hour<17 else "Good evening")
    hc,dc = st.columns([5,1])
    with hc:
        H(f"{greet}, Arjun 👋")
        Sub("Here's what's happening with your company knowledge today.")
    with dc:
        st.markdown(f'<div style="background:#141828;border:1px solid #1C2540;border-radius:8px;padding:8px 14px;font-size:13px;color:#4A5270;text-align:center;margin-top:22px;">{now.strftime("%Y/%m/%d")}</div>', unsafe_allow_html=True)
    verified = len([k for k in KNOWLEDGE if k["verified"]])
    c1,c2,c3,c4,c5 = st.columns(5)
    c1.metric("📚 Knowledge Entries",len(KNOWLEDGE),"+2 this month")
    c2.metric("👤 Employees",len(EMPLOYEES),"7 departments")
    c3.metric("✅ Verified",verified,"manager approved")
    c4.metric("⭐ Avg Rating","4.5★","Top: 4.9")
    c5.metric("🛡️ Avg Risk",f"{AVG_CONC}%","concentration")
    st.markdown("---")
    col1,col2 = st.columns(2)
    with col1:
        dc2={d:len([k for k in KNOWLEDGE if k["dept"]==d]) for d in DEPARTMENTS}
        bar_chart(list(dc2.keys()),list(dc2.values()),[DEPT_COLORS.get(d,"#6366F1") for d in dc2],"📊 Department Contributions")
    with col2:
        months=["Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec","Jan","Feb","Mar"]
        trend=[32,45,38,61,55,89,74,92,68,103,87,120]
        line_chart(months,trend,"#6366F1","📈 Knowledge Growth Trend (Monthly)")
    st.markdown("---")
    b1,b2 = st.columns(2)
    with b1:
        st.markdown("<h3 style='font-size:17px;font-weight:700;color:#fff;margin-bottom:14px;'>🔥 Most Viewed Solutions</h3>",unsafe_allow_html=True)
        top5=sorted(KNOWLEDGE,key=lambda x:x["views"],reverse=True)[:5]
        for i,k in enumerate(top5,1):
            dc3=DEPT_COLORS.get(k["dept"],"#6366F1")
            vb='<span class="badge b-green">✓ Verified</span>' if k["verified"] else ""
            st.markdown(
                f'<div style="display:flex;gap:10px;padding:10px 0;border-bottom:1px solid rgba(255,255,255,.05);">'
                f'<span style="font-size:14px;font-weight:800;color:#3D2A8A;width:24px;">#{i}</span>'
                f'<div style="flex:1;"><p style="font-size:13px;font-weight:600;margin:0 0 5px;color:#F1F5F9;">{k["title"]}</p>'
                f'<div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">'
                f'<span class="badge" style="background:{dc3}22;color:{dc3};">{k["dept"]}</span>'
                f'<span class="badge b-gray">{k["type"]}</span>'
                f'<span style="font-size:11px;color:#4A5270;">👁 {k["views"]} &nbsp;👍 {k["likes"]} &nbsp;⭐ {k["rating"]}</span>'
                f'{vb}</div></div></div>',unsafe_allow_html=True)
    with b2:
        st.markdown("<h3 style='font-size:17px;font-weight:700;color:#fff;margin-bottom:14px;'>📢 Recent Announcements</h3>",unsafe_allow_html=True)
        pm={"Urgent":"b-red","High":"b-yellow","Normal":"b-purple","Low":"b-gray"}
        for a in ANNOUNCEMENTS[:4]:
            body=a["body"][:95]+"..." if len(a["body"])>95 else a["body"]
            st.markdown(
                f'<div style="padding:10px 0;border-bottom:1px solid rgba(255,255,255,.05);">'
                f'<div style="display:flex;justify-content:space-between;margin-bottom:4px;">'
                f'{badge(a["priority"],pm.get(a["priority"],"b-gray"))}'
                f'<span style="font-size:11px;color:#2A2E4A;">{a["date"]} · {a["author"]}</span></div>'
                f'<p style="font-size:13px;font-weight:600;margin:3px 0;color:#F1F5F9;">{a["title"]}</p>'
                f'<p style="font-size:12px;color:#3A3E5A;margin:0;line-height:1.6;">{body}</p></div>',unsafe_allow_html=True)
    if COMPANY_RISK=="High":
        st.markdown("---")
        st.error("🚨 **High Knowledge Risk Detected** — Navigate to **🛡️ Risk Dashboard** for department breakdown and recommended actions.")

# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: KNOWLEDGE BASE
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🔍  Knowledge Base":
    H("🔍 Knowledge Base")
    Sub(f"{len(KNOWLEDGE)} entries · Problems · Solutions · SOPs · Lessons Learned")
    fc1,fc2,fc3=st.columns([3,1.3,1.3])
    with fc1: search=st.text_input("","",placeholder="🔍  Search by keyword, tag, or author...",label_visibility="collapsed")
    with fc2: dept_f=st.selectbox("",["All Departments"]+list(DEPT_COLORS.keys()),label_visibility="collapsed")
    with fc3: prio_f=st.selectbox("",["All Priorities","Critical","High","Medium","Low"],label_visibility="collapsed")
    filtered=KNOWLEDGE
    if search:
        q=search.lower()
        filtered=[e for e in filtered if q in e["title"].lower() or q in e["author"].lower() or any(q in t for t in e["tags"])]
    if dept_f!="All Departments": filtered=[e for e in filtered if e["dept"]==dept_f]
    if prio_f!="All Priorities": filtered=[e for e in filtered if e["priority"]==prio_f]
    st.markdown(f'<p style="font-size:13px;color:#4A5270;margin-bottom:12px;">{len(filtered)} result(s)</p>',unsafe_allow_html=True)
    for e in filtered:
        v="✅" if e["verified"] else "⏳"
        dc=DEPT_COLORS.get(e["dept"],"#6366F1")
        with st.expander(f"{e['title']} · {e['dept']} · {e['priority']} {v}"):
            cm,cs=st.columns([3,1])
            with cm:
                tags="".join(f'<span class="badge b-purple">#{t}</span>' for t in e["tags"])
                st.markdown(f'<div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:12px;"><span class="badge" style="background:{dc}22;color:{dc};">{e["dept"]}</span>{badge(e["type"],"b-blue")}{badge(e["priority"],pb(e["priority"]))}{tags}</div>',unsafe_allow_html=True)
            with cs:
                mv="✓ Manager Verified" if e["verified"] else "⏳ Pending"
                vc="#6EE7B7" if e["verified"] else "#FCD34D"
                st.markdown(f'<div style="text-align:right;font-size:13px;color:#4A5270;">👁 {e["views"]} &nbsp;👍 {e["likes"]}<br>⭐ {e["rating"]}<br><span style="color:{vc};font-size:11px;">{mv}</span></div>',unsafe_allow_html=True)
            st.markdown(
                f'<div style="background:#0E1020;border-left:3px solid #6C47FF;padding:10px 14px;border-radius:0 8px 8px 0;margin-bottom:10px;">'
                f'<div style="font-size:10px;font-weight:700;color:#6C47FF;text-transform:uppercase;letter-spacing:.1em;margin-bottom:4px;">Problem</div>'
                f'<div style="font-size:13px;color:#CDD6F4;line-height:1.7;">{e["problem"]}</div></div>'
                f'<div style="background:#0E1020;border-left:3px solid #10B981;padding:10px 14px;border-radius:0 8px 8px 0;margin-bottom:10px;">'
                f'<div style="font-size:10px;font-weight:700;color:#10B981;text-transform:uppercase;letter-spacing:.1em;margin-bottom:4px;">Solution</div>'
                f'<div style="font-size:13px;color:#CDD6F4;line-height:1.7;">{e["solution"]}</div></div>',
                unsafe_allow_html=True)
            st.markdown('<div style="font-size:10px;font-weight:700;color:#5A6280;text-transform:uppercase;letter-spacing:.1em;margin-bottom:8px;">Steps</div>',unsafe_allow_html=True)
            for i,step in enumerate(e["steps"],1):
                st.markdown(f'<div style="display:flex;gap:10px;padding:7px 0;border-bottom:1px solid #1C2035;"><span style="color:#6C47FF;font-weight:700;min-width:18px;">{i}.</span><span style="font-size:13px;color:#CDD6F4;">{step}</span></div>',unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: SUBMIT KNOWLEDGE  — Fixed with voice title/description/dept/priority
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📝  Submit Knowledge":
    H("📝 Submit Knowledge")
    Sub("Capture knowledge before it walks out the door — text form or voice upload.")
    tab1,tab2 = st.tabs(["📄 Text Entry","🎙️ Voice Upload"])

    with tab1:
        with st.form("sf"):
            title=st.text_input("Title *",placeholder="E.g. Fix payment gateway 502 timeout error")
            c1,c2=st.columns(2)
            with c1: dept=st.selectbox("Department *",["Select..."]+list(DEPT_COLORS.keys()))
            with c2: prio=st.selectbox("Priority",["Medium","Critical","High","Low"])
            c3,c4=st.columns(2)
            with c3: ktype=st.selectbox("Type",["Problem/Solution","SOP","Lesson Learned","Process","Policy"])
            with c4: tags=st.text_input("Tags (comma separated)",placeholder="kubernetes, memory, devops")
            prob=st.text_area("Problem Description *",height=100,placeholder="Describe the problem or situation clearly...")
            sol=st.text_area("Solution / Approach *",height=100,placeholder="How was it resolved?")
            steps=st.text_area("Steps (one per line)",height=90,placeholder="Step 1: ...\nStep 2: ...")
            c5,c6=st.columns(2)
            with c5: author=st.text_input("Your Name *",placeholder="E.g. Arjun Mehta")
            with c6: rating=st.slider("Self Rating",1.0,5.0,4.0,0.1)
            if st.form_submit_button("📝 Submit Knowledge Entry",type="primary",use_container_width=True):
                if title and prob and sol and author and dept!="Select...":
                    st.success(f"✅ **{title}** submitted by {author}! Pending manager verification.")
                    st.balloons()
                else:
                    st.error("Please fill in all required fields (*).")

    # ── VOICE UPLOAD TAB — matches reference image 4 exactly ─────────────────
    with tab2:
        vc1,vc2 = st.columns([3,2])

        with vc1:
            # Drop zone
            st.markdown(
                '<div style="background:#141828;border:2px dashed #2A2D4C;border-radius:14px;'
                'text-align:center;padding:2.8rem 1rem;margin-bottom:16px;">'
                '<div style="font-size:56px;margin-bottom:10px;">🎙️</div>'
                '<div style="font-size:16px;font-weight:600;color:#fff;margin-bottom:6px;">Upload Voice Recording</div>'
                '<div style="font-size:13px;color:#4A5270;">Supports .mp3 .wav .m4a .ogg · max 30 seconds</div>'
                '</div>',
                unsafe_allow_html=True)
            af = st.file_uploader("Upload audio file", type=["mp3","wav","m4a","ogg"], label_visibility="collapsed")
            if af:
                st.audio(af)

            # Upload info strip
            st.markdown(
                '<div style="background:#141828;border:1px solid #1C2540;border-radius:10px;'
                'display:flex;align-items:center;gap:12px;padding:12px 16px;margin-bottom:20px;">'
                '<span style="font-size:20px;">⬆️</span>'
                '<span style="font-size:14px;font-weight:600;color:#fff;">Upload</span>'
                '<span style="font-size:13px;color:#4A5270;">200MB per file • MP3, WAV, M4A, OGG</span>'
                '</div>',
                unsafe_allow_html=True)

            # ── Form fields matching reference image 4 ──────────────────────
            st.markdown('<div style="border-top:1px solid #1C2035;margin:4px 0 16px;"></div>',unsafe_allow_html=True)
            with st.form("voice_form"):
                vt = st.text_input("Title", placeholder="E.g. How to fix the payment timeout error")
                vd = st.text_area("Description / Problem & Solution", height=110,
                                  placeholder="Describe the problem and how you solved it...")
                vc3,vc4,vc5 = st.columns(3)
                with vc3: vdept = st.selectbox("Department",["Select..."]+list(DEPT_COLORS.keys()))
                with vc4: vprio = st.selectbox("Priority",["Medium","Critical","High","Low"])
                with vc5: vtags = st.text_input("Tags",placeholder="bug, fix, api...")
                btn1,btn2 = st.columns([2,1])
                with btn1: vsub = st.form_submit_button("💾 Save Knowledge Entry",type="primary",use_container_width=True)
                with btn2: vdraft = st.form_submit_button("📋 Save as Draft",use_container_width=True)
            if vsub:
                if vt and vd and vdept!="Select...":
                    st.success(f"✅ Voice entry '{vt}' saved! Pending review.")
                else:
                    st.error("Please fill in Title, Description, and Department.")
            if vdraft:
                st.info("📋 Saved as draft. You can continue editing later.")

        with vc2:
            st.markdown('<div style="font-size:14px;font-weight:600;color:#fff;margin-bottom:12px;">Recording History</div>',unsafe_allow_html=True)
            sc={"Transcribed":"b-green","Pending":"b-yellow"}
            for v in VOICE_HISTORY:
                dc4=DEPT_COLORS.get(v["dept"],"#6366F1")
                st.markdown(
                    f'<div class="los-card" style="margin-bottom:8px;">'
                    f'<div style="font-size:13px;font-weight:600;color:#fff;margin-bottom:8px;">{v["title"]}</div>'
                    f'<div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:4px;">'
                    f'<span class="badge" style="background:{dc4}22;color:{dc4};">{v["dept"]}</span>'
                    f'<span style="font-size:11px;color:#4A5270;">🕐 {v["duration"]} · {v["date"]}</span>'
                    f'{badge(v["status"],sc[v["status"]])}</div></div>',
                    unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: HANDOVER DOCS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🔄  Handover Docs":
    H("🔄 Handover Documentation")
    Sub("Capture institutional knowledge before employees exit.")
    tab1,tab2=st.tabs(["📋 View Handovers","➕ New Handover"])
    with tab1:
        sb={"Pending Approval":"b-yellow","Approved":"b-green","Draft":"b-gray"}
        for h in HANDOVERS:
            dc5=DEPT_COLORS.get(h["dept"],"#6366F1")
            pc=h["pct"]
            pc_c="#10B981" if pc==100 else ("#F59E0B" if pc>50 else "#EF4444")
            with st.expander(f"{h['name']} · {h['dept']} · {h['status']} ({pc}% complete)"):
                hc1,hc2=st.columns([3,1])
                with hc1:
                    st.markdown(
                        f'<div style="display:flex;align-items:center;gap:12px;margin-bottom:14px;">'
                        f'<div style="width:42px;height:42px;border-radius:50%;background:{dc5}22;display:flex;align-items:center;justify-content:center;font-weight:700;color:{dc5};font-size:15px;flex-shrink:0;">{h["ini"]}</div>'
                        f'<div><div style="font-size:15px;font-weight:700;color:#fff;">{h["name"]}</div>'
                        f'<div style="font-size:12px;color:#4A5270;">{h["dept"]} · Last day: {h["last_day"]}</div></div>'
                        f'{badge(h["status"],sb[h["status"]])}</div>',unsafe_allow_html=True)
                    c1,c2=st.columns(2)
                    with c1:
                        for lbl,val in [("RESPONSIBILITIES",h["resp"]),("KEY CONTACTS",h["contacts"])]:
                            st.markdown(f'<div style="font-size:10px;font-weight:700;color:#5A6280;text-transform:uppercase;letter-spacing:.08em;margin:10px 0 5px;">{lbl}</div><div style="font-size:13px;color:#CDD6F4;line-height:1.7;">{val}</div>',unsafe_allow_html=True)
                    with c2:
                        for lbl,val in [("CURRENT TASKS",h["tasks"]),("LESSONS LEARNED",h["lessons"] or "—")]:
                            st.markdown(f'<div style="font-size:10px;font-weight:700;color:#5A6280;text-transform:uppercase;letter-spacing:.08em;margin:10px 0 5px;">{lbl}</div><div style="font-size:13px;color:#CDD6F4;line-height:1.7;">{val}</div>',unsafe_allow_html=True)
                    st.markdown(f'<div style="font-size:11px;color:#2A2E4A;margin-top:8px;">Assigned manager: {h["manager"]}</div>',unsafe_allow_html=True)
                with hc2:
                    st.markdown(
                        f'<div class="los-card" style="text-align:center;">'
                        f'<div style="font-size:11px;color:#4A5270;margin-bottom:8px;">Completion</div>'
                        f'<div style="font-size:30px;font-weight:800;color:{pc_c};">{pc}%</div>'
                        f'<div style="background:#1A1E30;border-radius:4px;height:6px;margin:10px 0;">'
                        f'<div style="background:{pc_c};height:100%;width:{pc}%;border-radius:4px;"></div></div>'
                        f'<div style="font-size:11px;color:#4A5270;">{h["status"]}</div></div>',unsafe_allow_html=True)
                    if h["status"]=="Pending Approval":
                        if st.button("✅ Approve",key=f"ap_{h['name']}",use_container_width=True):
                            st.success(f"✅ {h['name']}'s handover approved!")
    with tab2:
        with st.form("hf"):
            hc1,hc2=st.columns(2)
            with hc1: en=st.text_input("Employee Name *"); dh=st.selectbox("Department *",list(DEPT_COLORS.keys()))
            with hc2: ld=st.date_input("Last Day *"); mg=st.text_input("Assigned Manager *")
            rs=st.text_area("Responsibilities *",height=75,placeholder="List main responsibilities...")
            ts=st.text_area("Current Tasks & Status *",height=75,placeholder="What's in progress?")
            c3,c4=st.columns(2)
            with c3: ct=st.text_area("Key Contacts",height=75,placeholder="Name + context")
            with c4: ls=st.text_area("Lessons Learned",height=75,placeholder="What would you tell your successor?")
            pi=st.text_area("Pending Issues",height=65,placeholder="Any unresolved blockers?")
            if st.form_submit_button("📤 Submit Handover Document",type="primary",use_container_width=True):
                if en and rs and ts and mg:
                    st.success(f"✅ Handover for {en} submitted! Pending manager approval.")
                else:
                    st.error("Please fill in all required fields (*).")

# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: SOPs & COMPLIANCE
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📋  SOPs & Compliance":
    H("📋 SOPs & Compliance Repository")
    Sub("Approved procedures, policies, and compliance guidelines.")
    sc1,sc2=st.columns([3,1])
    with sc1: df=st.selectbox("Filter by Department",["All"]+list(DEPT_COLORS.keys()))
    with sc2: st.markdown("<br>",unsafe_allow_html=True); st.button("➕ Upload SOP",type="primary",use_container_width=True)
    st.markdown("---")
    fs=[s for s in SOPS if df=="All" or s["dept"]==df]
    sb={"Approved":"b-green","Under Review":"b-yellow","Draft":"b-gray"}
    for s in fs:
        dc6=DEPT_COLORS.get(s["dept"],"#6366F1")
        st.markdown(
            f'<div class="los-card" style="display:flex;align-items:center;gap:16px;">'
            f'<div style="width:44px;height:44px;background:{dc6}22;border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:22px;flex-shrink:0;">{s["icon"]}</div>'
            f'<div style="flex:1;"><div style="font-size:14px;font-weight:600;color:#fff;margin-bottom:4px;">{s["title"]}</div>'
            f'<div style="display:flex;align-items:center;gap:8px;"><span class="badge" style="background:{dc6}22;color:{dc6};">{s["dept"]}</span>'
            f'<span style="font-size:12px;color:#4A5270;">{s["version"]} · Updated {s["updated"]} · 📥 {s["downloads"]} downloads</span></div></div>'
            f'{badge(s["status"],sb[s["status"]])}<span style="font-size:18px;cursor:pointer;margin-left:4px;">📥</span></div>',unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: ANNOUNCEMENTS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📣  Announcements":
    H("📣 Announcements")
    Sub(f"Internal communications · {len([a for a in ANNOUNCEMENTS if a['priority'] in ['Urgent','High']])} active")
    tab1,tab2=st.tabs(["📋 View All","➕ Post Announcement"])
    with tab1:
        fc1,fc2=st.columns(2)
        with fc1: tf=st.selectbox("Filter by Type",["All","Compliance","Policy","Update","Event","Info"])
        with fc2: pf=st.selectbox("Filter by Priority",["All","Urgent","High","Normal","Low"])
        st.markdown("---")
        pm2={"Urgent":"b-red","High":"b-yellow","Normal":"b-purple","Low":"b-gray"}
        bc2={"Urgent":"#EF4444","High":"#F59E0B","Normal":"#6366F1","Low":"#636E8A"}
        for a in ANNOUNCEMENTS:
            if tf!="All" and a["type"]!=tf: continue
            if pf!="All" and a["priority"]!=pf: continue
            border=bc2.get(a["priority"],"#6366F1")
            pct=a["read_pct"]
            st.markdown(
                f'<div class="los-card" style="border-left:3px solid {border};margin-bottom:12px;">'
                f'<div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:10px;">'
                f'<div>{badge(a["type"],"b-purple")}{badge(a["priority"],pm2.get(a["priority"],"b-gray"))}</div>'
                f'<div style="font-size:11px;color:#2A2E4A;">{a["read"]}/{a["total"]} read · {a["date"]}</div></div>'
                f'<div style="font-size:15px;font-weight:700;color:#fff;margin-bottom:6px;">{a["title"]}</div>'
                f'<div style="font-size:13px;color:#7080A0;line-height:1.7;margin-bottom:12px;">{a["body"]}</div>'
                f'<div style="background:#1A1E30;border-radius:4px;height:4px;margin-bottom:5px;">'
                f'<div style="background:#6366F1;height:100%;width:{pct}%;border-radius:4px;"></div></div>'
                f'<div style="display:flex;justify-content:space-between;font-size:11px;color:#3A3E5A;">'
                f'<span>— {a["author"]}</span><span>{pct}% read</span></div></div>',unsafe_allow_html=True)
    with tab2:
        with st.form("af"):
            ac1,ac2=st.columns(2)
            with ac1: at=st.text_input("Title *"); ay=st.selectbox("Type *",["Info","Update","Compliance","Policy","Event"])
            with ac2: au=st.selectbox("Audience *",["All Employees","Engineering","HR","Finance","Managers Only"]); ap=st.selectbox("Priority *",["Normal","Urgent","High","Low"])
            ab=st.text_area("Message *",height=140,placeholder="Write your announcement here...")
            if st.form_submit_button("📣 Post Announcement",type="primary",use_container_width=True):
                if at and ab: st.success(f"✅ '{at}' posted to '{au}'!")
                else: st.error("Please fill in Title and Message.")

# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: TEAM DIRECTORY
# ══════════════════════════════════════════════════════════════════════════════
elif page == "👥  Team Directory":
    H("👥 Team Directory")
    Sub(f"{len(EMPLOYEES)} employees · {len(DEPT_COLORS)} departments")
    sc1,sc2,sc3=st.columns([3,1.3,1.3])
    with sc1: srch=st.text_input("","",placeholder="🔍  Name or role...",label_visibility="collapsed")
    with sc2: dft=st.selectbox("",["All"]+list(DEPT_COLORS.keys()),label_visibility="collapsed")
    with sc3: rft=st.selectbox("",["All","Critical","High","Medium","Low"],label_visibility="collapsed")
    fe=EMPLOYEES
    if srch:
        q2=srch.lower(); fe=[e for e in fe if q2 in e["name"].lower() or q2 in e["role"].lower()]
    if dft!="All": fe=[e for e in fe if e["dept"]==dft]
    if rft!="All": fe=[e for e in fe if e["risk"]==rft]
    act=len([e for e in fe if e["status"]=="Active"]); crit=len([e for e in fe if e["risk"]=="Critical"]); te=sum(e["entries"] for e in fe)
    c1,c2,c3,c4=st.columns(4); c1.metric("👥 Showing",len(fe)); c2.metric("✅ Active",act); c3.metric("🔴 Critical",crit); c4.metric("📚 Total Entries",te)
    st.markdown("---")
    rc2={"Critical":"#EF4444","High":"#F97316","Medium":"#F59E0B","Low":"#10B981"}
    cols=st.columns(3)
    for i,emp in enumerate(fe):
        dc7=DEPT_COLORS.get(emp["dept"],"#6366F1")
        with cols[i%3]:
            st.markdown(
                f'<div class="los-card" style="margin-bottom:12px;">'
                f'<div style="display:flex;align-items:center;gap:10px;margin-bottom:12px;">'
                f'<div style="width:42px;height:42px;border-radius:50%;background:{dc7}33;display:flex;align-items:center;justify-content:center;font-weight:700;color:{dc7};font-size:14px;flex-shrink:0;">{emp["ini"]}</div>'
                f'<div><div style="font-size:14px;font-weight:700;color:#fff;">{emp["name"]}</div>'
                f'<div style="font-size:11px;color:#4A5270;">{emp["role"]}</div></div></div>'
                f'<div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px;">'
                f'<span class="badge" style="background:{dc7}22;color:{dc7};">{emp["dept"]}</span>'
                f'<span class="badge b-green">Active</span></div>'
                f'<div style="display:flex;justify-content:space-between;margin-bottom:6px;">'
                f'<div style="text-align:center;"><div style="font-size:18px;font-weight:700;color:{dc7};">{emp["entries"]}</div><div style="font-size:10px;color:#4A5270;">Entries</div></div>'
                f'<div style="text-align:center;"><div style="font-size:18px;font-weight:700;color:#10B981;">{emp["kscore"]}</div><div style="font-size:10px;color:#4A5270;">K-Score</div></div>'
                f'<div style="text-align:center;"><div style="font-size:13px;font-weight:700;color:{rc2[emp["risk"]]};">{emp["risk"]}</div><div style="font-size:10px;color:#4A5270;">Risk</div></div></div>'
                f'<div style="font-size:11px;color:#2A2E4A;">✉️ {emp["email"]}</div></div>',unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: ANALYTICS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📈  Analytics":
    H("📈 Analytics & Reporting")
    Sub("Knowledge health metrics across your organization.")
    tv=sum(k["views"] for k in KNOWLEDGE); vf=len([k for k in KNOWLEDGE if k["verified"]])
    c1,c2,c3,c4=st.columns(4)
    c1.metric("👁 Total Views",f"{tv:,}","↑ 18% this month"); c2.metric("📋 Contributions",len(KNOWLEDGE),"↑ 12 this month"); c3.metric("✅ Verified",vf,"manager approved"); c4.metric("👤 Active Users","13","of 15 employees")
    st.markdown("---")
    col1,col2=st.columns(2)
    with col1:
        dc8={d:len([k for k in KNOWLEDGE if k["dept"]==d]) for d in DEPARTMENTS}
        bar_chart(list(dc8.keys()),list(dc8.values()),[DEPT_COLORS.get(d,"#6366F1") for d in dc8],"Department Contributions")
    with col2:
        # Build tag list safely — no list comprehension side effects
        all_tags = []
        for k in KNOWLEDGE:
            for t in k["tags"]:
                all_tags.append(t)
        tag_counter = Counter(all_tags)
        top_tags = tag_counter.most_common(8)
        # Sort ascending so longest bar is at top
        top_tags_sorted = sorted(top_tags, key=lambda x: x[1])
        tag_names  = [item[0] for item in top_tags_sorted]
        tag_counts = [item[1] for item in top_tags_sorted]
        tag_colors = ["#5B8AF5","#06B6D4","#EF4444","#F59E0B","#10B981","#8B5CF6","#F97316","#6366F1"]
        bar_colors = [tag_colors[i % len(tag_colors)] for i in range(len(tag_names))]
        if HAS_PLOTLY and tag_names:
            fig2 = go.Figure(go.Bar(
                y=tag_names,
                x=tag_counts,
                orientation="h",
                marker_color=bar_colors,
                marker_line_width=0,
                text=tag_counts,
                textposition="outside",
                textfont=dict(color="#CDD6F4", size=12),
            ))
            fig2.update_layout(
                title=dict(text="🔥 Trending Topics", font=dict(color="#F1F5F9", size=13, family="Inter")),
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#5A6280", family="Inter"),
                xaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,.05)",
                           tickfont=dict(color="#4A5270"), dtick=1),
                yaxis=dict(showgrid=False, tickfont=dict(color="#CDD6F4")),
                margin=dict(l=0, r=40, t=44, b=0), height=280,
            )
            st.plotly_chart(fig2, use_container_width=True)
        else:
            # Plain fallback if plotly missing
            for name, count in reversed(top_tags_sorted):
                st.markdown(
                    f'<div style="display:flex;align-items:center;gap:10px;margin-bottom:8px;">'
                    f'<span style="font-size:12px;color:#CDD6F4;min-width:80px;">#{name}</span>'
                    f'<div style="background:#1A1E30;border-radius:4px;height:8px;flex:1;">'
                    f'<div style="background:#6366F1;height:100%;width:{int(count/max(tag_counts)*100)}%;border-radius:4px;"></div></div>'
                    f'<span style="font-size:12px;color:#4A5270;min-width:20px;">{count}</span></div>',
                    unsafe_allow_html=True)
    st.markdown("---")
    col3,col4=st.columns(2)
    with col3:
        st.markdown("<div style='font-size:15px;font-weight:700;color:#fff;margin-bottom:14px;'>🏆 Top Contributors</div>",unsafe_allow_html=True)
        contrib=Counter(k["author"] for k in KNOWLEDGE); top5c=contrib.most_common(5); max_c=top5c[0][1] if top5c else 1
        cols_c=["#5B8AF5","#8B5CF6","#10B981","#F59E0B","#06B6D4"]
        for (name,count),color in zip(top5c,cols_c):
            ep=next((e for e in EMPLOYEES if e["name"]==name),{}); dept=ep.get("dept","—"); pct=int((count/max_c)*100)
            st.markdown(f'<div style="margin-bottom:14px;"><div style="display:flex;justify-content:space-between;margin-bottom:5px;"><span style="color:#fff;font-size:13px;font-weight:600;">{name}<span style="color:#4A5270;font-weight:400;font-size:11px;"> · {dept}</span></span><span style="color:#7080A0;font-size:12px;">{count} entries</span></div><div style="background:#1A1E30;border-radius:4px;height:6px;"><div style="background:{color};height:100%;width:{pct}%;border-radius:4px;"></div></div></div>',unsafe_allow_html=True)
    with col4:
        if HAS_PLOTLY:
            fig3=go.Figure(go.Indicator(mode="gauge+number",value=AVG_CONC,title={"text":"Knowledge Health Score","font":{"color":"#fff","size":13}},gauge={"axis":{"range":[0,100],"tickcolor":"#4A5270","tickfont":{"color":"#7080A0"}},"bar":{"color":"#7C6FF7"},"bgcolor":"#1E2130","steps":[{"range":[0,50],"color":"#1a0a0a"},{"range":[50,75],"color":"#1a1500"},{"range":[75,100],"color":"#0a1a0a"}],"threshold":{"line":{"color":"#10B981","width":3},"thickness":0.75,"value":90}},number={"suffix":"%","font":{"color":"#fff","size":40}}))
            fig3.update_layout(paper_bgcolor="#0B0F1A",font_color="#fff",height=300,margin=dict(t=40,b=10,l=20,r=20))
            st.plotly_chart(fig3,use_container_width=True)
        else:
            st.metric("Knowledge Health Score",f"{AVG_CONC}%")

# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: QR CODE ACCESS  — Real scanner QR images, Download + Copy Link
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📱  QR Code Access":
    H("📱 QR Code Knowledge Access")
    Sub("Scan any machine, system, or process to instantly access relevant knowledge, SOPs, and past issues.")
    hc1,hc2=st.columns([5,1])
    with hc2:
        st.markdown("<br>",unsafe_allow_html=True)
        st.button("➕ Generate QR Code",type="primary",use_container_width=True)

    tab1,tab2=st.tabs(["📱 QR Gallery","➕ Generate New QR"])

    with tab1:
        df2=st.selectbox("Filter by Department",["All"]+list(DEPT_COLORS.keys()),key="qr_dept")
        fq=[q for q in QR_ASSETS if df2=="All" or q["dept"]==df2]
        st.markdown("---")

        for asset in fq:
            dc9=DEPT_COLORS.get(asset["dept"],"#6366F1")
            col_q,col_i=st.columns([1,3])

            with col_q:
                if HAS_QR:
                    try:
                        qr_bytes=make_qr(asset["url"],"#000000","#ffffff")
                        # Show QR in white box like reference image 3
                        b64q=base64.b64encode(qr_bytes).decode()
                        st.markdown(
                            f'<div style="background:#ffffff;border-radius:10px;padding:10px;display:inline-block;">'
                            f'<img src="data:image/png;base64,{b64q}" style="width:130px;height:130px;display:block;"></div>',
                            unsafe_allow_html=True)
                    except Exception:
                        st.markdown('<div style="width:130px;height:130px;background:#1A1E30;border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:36px;">📱</div>',unsafe_allow_html=True)
                else:
                    # Show the demo QR image (PIL-generated, bundled in app)
                    st.markdown(
                        f'<div style="background:#ffffff;border-radius:10px;padding:10px;display:inline-block;">'
                        f'<img src="data:image/png;base64,{DEMO_QR_B64}" style="width:130px;height:130px;display:block;image-rendering:pixelated;"></div>',
                        unsafe_allow_html=True)

            with col_i:
                st.markdown(
                    f'<div style="padding:4px 0 10px;">'
                    f'<div style="font-size:17px;font-weight:700;color:#fff;margin-bottom:8px;">{asset["name"]}</div>'
                    f'<div style="margin-bottom:8px;"><span class="badge" style="background:{dc9}22;color:{dc9};">{asset["dept"]}</span></div>'
                    f'<div style="font-size:13px;color:#4A5270;margin-bottom:4px;">📊 {asset["scans"]} scans &nbsp;·&nbsp; 📋 {asset["articles"]} articles</div>'
                    f'<div style="font-size:12px;color:#2A2E4A;font-family:monospace;margin-bottom:12px;">{asset["code"]}</div>'
                    f'</div>',unsafe_allow_html=True)
                btn1,btn2=st.columns(2)
                with btn1:
                    if HAS_QR:
                        try:
                            qb=make_qr(asset["url"])
                            st.download_button(
                                "📥 Download",data=qb,
                                file_name=f"{asset['code']}.png",
                                mime="image/png",
                                key=f"dl_{asset['code']}",
                                use_container_width=True)
                        except Exception:
                            st.button("📥 Download",key=f"dl_{asset['code']}",use_container_width=True)
                    else:
                        st.button("📥 Download",key=f"dl_{asset['code']}",use_container_width=True)
                with btn2:
                    if st.button("🔗 Copy Link",key=f"cp_{asset['code']}",use_container_width=True):
                        st.toast(f"🔗 Copied: {asset['url']}")
            st.markdown('<div style="border-top:1px solid #1C2035;margin:8px 0 18px;"></div>',unsafe_allow_html=True)

    with tab2:
        gc1,gc2=st.columns([3,2])
        with gc1:
            with st.form("qrf"):
                qt=st.text_input("Asset / System Name *",placeholder="e.g. Payment Gateway Module")
                qd=st.selectbox("Department *",list(DEPT_COLORS.keys()))
                c1,c2=st.columns(2)
                with c1: qy=st.selectbox("Asset Type",["Software","Machine","Process","Workstation","Location"])
                with c2: qe=st.selectbox("Expiry",["Never","7 days","30 days","90 days"])
                qa=st.radio("Access Level",["Public (anyone)","Employees Only","Department Only"],horizontal=True)
                gen=st.form_submit_button("📱 Generate QR Code",type="primary",use_container_width=True)
            if gen and qt:
                url=f"https://workbrain.app/qr/{qt.lower().replace(' ','-')}"
                if HAS_QR:
                    try:
                        qr_bytes=make_qr(url,"#000000","#ffffff")
                        b64q=base64.b64encode(qr_bytes).decode()
                        st.markdown(
                            f'<div style="background:#ffffff;border-radius:12px;padding:12px;display:inline-block;margin-bottom:12px;">'
                            f'<img src="data:image/png;base64,{b64q}" style="width:200px;height:200px;display:block;"></div>',
                            unsafe_allow_html=True)
                        st.download_button("📥 Download QR",data=qr_bytes,file_name=f"{qt.replace(' ','-')}.png",mime="image/png")
                        st.success(f"✅ QR generated for '{qt}'")
                        st.markdown(f'<div style="font-size:12px;color:#4A5270;font-family:monospace;">{url}</div>',unsafe_allow_html=True)
                    except Exception as ex:
                        st.error(f"QR generation failed: {ex}")
                else:
                    # Show demo QR as visual reference
                    st.markdown(
                        f'<div style="background:#ffffff;border-radius:12px;padding:12px;display:inline-block;margin-bottom:12px;">'
                        f'<img src="data:image/png;base64,{DEMO_QR_B64}" style="width:200px;height:200px;display:block;image-rendering:pixelated;"></div>',
                        unsafe_allow_html=True)
                    st.info(f"✅ QR preview for '{qt}'. Run `pip install qrcode[pil]` for real QR codes.")
            elif gen:
                st.error("Please enter an asset name.")
        with gc2:
            st.markdown('<div style="font-size:14px;font-weight:600;color:#fff;margin-bottom:12px;">📊 QR Stats</div>',unsafe_allow_html=True)
            total_scans=sum(q["scans"] for q in QR_ASSETS)
            for lbl,val,cls in [("Total QR Codes",len(QR_ASSETS),"b-purple"),("Total Scans",total_scans,"b-green"),("Departments Covered",len(set(q["dept"] for q in QR_ASSETS)),"b-blue")]:
                st.markdown(f'<div class="los-card" style="display:flex;justify-content:space-between;align-items:center;padding:12px 14px;margin-bottom:6px;"><span style="color:#7080A0;font-size:13px;">{lbl}</span>{badge(str(val),cls)}</div>',unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: RISK DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🛡️  Risk Dashboard":
    st.markdown('<div style="display:flex;align-items:center;gap:16px;margin-bottom:4px;"><h1 class="los-title" style="margin:0;">🛡️ Knowledge Risk Score</h1><span class="badge b-green" style="font-size:12px;padding:5px 14px;">Flagship Feature</span></div>',unsafe_allow_html=True)
    Sub("Identify departments at risk of losing critical knowledge if key employees leave.")
    st.markdown('<p style="font-size:12px;color:#3A3E5A;"><b>Formula:</b> (Top-2 employee entries ÷ Total dept entries) × 100 = Concentration %</p>',unsafe_allow_html=True)
    rc3="#EF4444" if COMPANY_RISK=="High" else "#F59E0B"
    st.markdown(f'<div class="los-card" style="background:#1A0A0A;border:1px solid #3D0F0F;margin-bottom:20px;"><div style="font-size:13px;color:#7080A0;margin-bottom:8px;">Overall Company Knowledge Risk</div><div style="font-size:40px;font-weight:800;color:{rc3};margin-bottom:8px;">{COMPANY_RISK}</div><div style="font-size:14px;color:#CDD6F4;margin-bottom:4px;">Average concentration: <b>{AVG_CONC}%</b></div><div style="font-size:13px;color:#7080A0;">🚨 Critical — immediate knowledge transfer plans required.</div></div>',unsafe_allow_html=True)
    months2=["Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec","Jan","Feb","Mar"]
    conc2=[88,86,89,91,90,92,91,93,91,92,91,91.6]
    if HAS_PLOTLY:
        fig_l=go.Figure(go.Scatter(x=months2,y=conc2,mode="lines+markers",line=dict(color="#EF4444",width=3),marker=dict(color="#fff",size=7,line=dict(color="#EF4444",width=2)),fill="tozeroy",fillcolor="rgba(239,68,68,0.1)"))
        fig_l.update_layout(title=dict(text="Avg Concentration %",font=dict(color="#F1F5F9",size=13,family="Inter")),paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font=dict(color="#5A6280",family="Inter"),xaxis=dict(showgrid=False,tickfont=dict(color="#4A5270")),yaxis=dict(showgrid=True,gridcolor="rgba(255,255,255,.05)",tickfont=dict(color="#4A5270"),range=[80,100]),margin=dict(l=0,r=0,t=44,b=0),height=200)
        st.plotly_chart(fig_l,use_container_width=True)
    st.markdown("---")
    st.markdown("<div style='font-size:15px;font-weight:700;color:#fff;margin-bottom:14px;'>🚨 Department Risk Assessment</div>",unsafe_allow_html=True)
    rc4={"Critical":"#EF4444","High":"#F97316","Medium":"#F59E0B","Low":"#10B981"}
    rb2={"Critical":"b-red","High":"b-orange","Medium":"b-yellow","Low":"b-green"}
    dept_risk=[("Maintenance","Critical",95,"Only 1 of 3 staff documented","🔴","Immediate action needed"),("Operations","High",82,"Key processes undocumented","🟠","Create handover docs now"),("IT Support","Medium",65,"Partial documentation only","🟡","Add 2 more entries"),("HR","Medium",58,"Policy gaps identified","🟡","Update leave policy"),("Engineering","Low",30,"Well documented team","🟢","Maintain current cadence"),("Finance","Low",28,"Templates all in place","🟢","Annual review due soon")]
    for dept,risk,score,reason,dot,action in dept_risk:
        st.markdown(f'<div class="los-card" style="border-left:3px solid {rc4[risk]};margin-bottom:8px;"><div style="display:flex;align-items:center;gap:14px;"><div style="min-width:130px;font-weight:600;color:#fff;font-size:14px;">{dot} {dept}</div><div style="min-width:90px;">{badge(risk,rb2[risk])}</div><div style="flex:1;"><div style="background:#1A1E30;border-radius:4px;height:7px;margin-bottom:5px;"><div style="background:{rc4[risk]};height:100%;width:{score}%;border-radius:4px;"></div></div><div style="font-size:11px;color:#4A5270;">{reason}</div></div><div style="min-width:180px;font-size:12px;color:#7080A0;text-align:right;">→ {action}</div></div></div>',unsafe_allow_html=True)
    st.markdown("---")
    col1,col2=st.columns(2)
    with col1:
        st.markdown("<div style='font-size:15px;font-weight:700;color:#fff;margin-bottom:14px;'>⚠️ Single Points of Failure</div>",unsafe_allow_html=True)
        for name,dept,reason in [("Mohan Das","Maintenance","Only person who knows HVAC system config"),("Vikram Nair","IT Support","Sole admin for firewall & network config"),("Kiran Rao","Operations","Only one with all vendor contact details"),("Sneha Patel","Finance","Only one who handles the audit process")]:
            ini="".join([w[0] for w in name.split()[:2]])
            st.markdown(f'<div class="los-card" style="display:flex;align-items:center;gap:12px;border-left:3px solid #EF4444;margin-bottom:8px;"><div style="width:36px;height:36px;background:#EF444420;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:700;color:#EF4444;font-size:13px;flex-shrink:0;">{ini}</div><div><div style="font-weight:600;color:#fff;font-size:13px;">⚠️ {name}<span style="color:#4A5270;font-size:11px;font-weight:400;"> · {dept}</span></div><div style="font-size:11px;color:#EF4444;margin-top:2px;">{reason}</div></div></div>',unsafe_allow_html=True)
    with col2:
        bar_chart(["Critical","High","Medium","Low"],[1,1,2,2],["#EF4444","#F97316","#F59E0B","#10B981"],"Departments by Risk Level",height=280)
