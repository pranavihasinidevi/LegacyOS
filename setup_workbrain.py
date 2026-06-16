
"""Run once to scaffold config files. Usage: python setup_workbrain.py"""
import os

files = {
    "requirements.txt": "streamlit==1.32.0\nplotly==5.20.0\npandas==2.2.1\nqrcode==7.4.2\nPillow==10.2.0\n",
    ".gitignore": "__pycache__/\n*.pyc\n.env\nvenv/\n.DS_Store\n",
    ".streamlit/config.toml": '[theme]\nbase="dark"\nbackgroundColor="#0B0F1A"\nsecondaryBackgroundColor="#0F1629"\nprimaryColor="#6366F1"\ntextColor="#F1F5F9"\n\n[server]\nheadless=true\nenableCORS=false\nport=8501\n',
}
for path, content in files.items():
    d = os.path.dirname(path)
    if d: os.makedirs(d, exist_ok=True)
    with open(path, "w") as f: f.write(content)
    print(f"  OK  {path}")

os.makedirs("assets", exist_ok=True)
with open("assets/PUT_LOGO_HERE.txt","w") as f:
    f.write("Save your LegacyOS logo as: assets/logo.png\n"
            "It will auto-appear as the sidebar image and browser favicon.\n")
print("  OK  assets/PUT_LOGO_HERE.txt")
print("\nDone! Next steps:")
print("  1. Add your logo:       assets/logo.png")
print("  2. Install packages:    pip install -r requirements.txt")
print("  3. Run the app:         streamlit run app.py")
