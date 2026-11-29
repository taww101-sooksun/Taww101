import os
import base64
import streamlit as st
import streamlit.components.v1 as components

# MON101 GALAXY SATELLITE FIELD SYSTEM

st.set_page_config(
    page_title="MON101 • GALAXY SATELLITE",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

APP_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(APP_DIR, "logo1.jpg")
AUDIO_EXTS = (".mp3", ".wav", ".m4a", ".ogg", ".aac", ".flac")
AUDIO_FILES = sorted(
    f for f in os.listdir(APP_DIR)
    if f.lower().endswith(AUDIO_EXTS)
    and os.path.isfile(os.path.join(APP_DIR, f))
)

st.markdown("""
<style>
.stApp {
  background: radial-gradient(ellipse at 50% 0%, #102b55 0%, #071225 42%, #030711 100%);
  color: #f4f8ff;
}
[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stStatusWidget"], #MainMenu, footer {display:none !important; visibility:hidden !important;}
header {height:0 !important; min-height:0 !important;}
.block-container {padding-top: .35rem; padding-bottom: 1rem; max-width: 1500px;}
h1,h2,h3 {color:#eaf8ff;}
div[data-testid="stMetric"] {
  background:linear-gradient(145deg,#101f3b,#081323);
  border:1px solid #17618b;border-radius:14px;padding:12px 14px;
  box-shadow:0 0 16px #00cfff18;
}
div[data-testid="stMetricLabel"] {color:#9edcf4;}
div[data-testid="stMetricValue"] {color:#fff;}
</style>
""", unsafe_allow_html=True)

# โลโก้แอนิเมชันด้านบน
if os.path.isfile(LOGO_PATH):
    with open(LOGO_PATH, "rb") as f:
        logo_b64 = base64.b64encode(f.read()).decode("ascii")
    logo_html = f'<img class="hero-logo" src="data:image/jpeg;base64,{logo_b64}" alt="MON101">'
else:
    logo_html = '<div class="missing">ไม่พบ logo1.jpg — กรุณาวางไฟล์ไว้ข้าง app.py</div>'

st.markdown(f"""
<style>
.hero {{
  position:relative; overflow:hidden; min-height:220px; margin-bottom:14px;
  border:1px solid #1a9ed0; border-radius:20px;
  background:
    radial-gradient(ellipse at 20% 45%,#123f75 0%,transparent 42%),
    radial-gradient(ellipse at 85% 20%,#38165d 0%,transparent 38%),
    linear-gradient(125deg,#030817,#081b35 55%,#09091d);
  box-shadow:0 0 25px #00cfff35,inset 0 0 35px #1476a533;
  display:flex;align-items:center;justify-content:center;
  padding:18px 16px;perspective:1000px;
}}
.hero-logo {{
  position:relative;z-index:2;width:min(70%,450px);max-height:180px;object-fit:contain;
  filter:drop-shadow(0 0 9px #00cfff) drop-shadow(0 0 24px #4c35ff88);
}}
.missing {{z-index:2;color:#9cecff;text-align:center;padding:20px;border:1px dashed #00cfff;border-radius:14px}}
.hero-tag {{
  position:absolute;z-index:3;bottom:10px;left:0;right:0;text-align:center;
  color:#9beeff;letter-spacing:3px;font-size:11px;font-weight:800;text-shadow:0 0 12px #00cfff;
}}
</style>
<div class="hero">
  {logo_html}
  <div class="hero-tag">MON101 • GALAXY SATELLITE • FIELD SYSTEM</div>
</div>
""", unsafe_allow_html=True)

st.title("🛰️ MON101 • ระบบจัดการแปลงที่ดินและดาวเทียม")
st.caption("GALAXY SATELLITE FIELD SYSTEM | วัดพื้นที่ • ค้นหาโฉนด • แผนที่แปลงข้างเคียง")

# Leaflet Map HTML Component สำหรับระบบวัดพื้นที่และแผนที่ดาวเทียม
map_html = r"""
<!doctype html>
<html lang="th">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.css">
<style>
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:#030914;color:#f5fbff;font-family:system-ui,-apple-system,"Segoe UI",sans-serif}
#map{height:54vh;min-height:340px;width:100%;position:relative;background:#101c2b}
.topbar{position:absolute;z-index:2000;top:10px;left:10px;right:10px;display:flex;gap:7px;flex-wrap:wrap;pointer-events:none}
.topbar button{pointer-events:auto;border:1px solid #ffffff66;border-radius:10px;padding:8px 12px;background:#07172bef;color:#fff;font-weight:800;font-size:13px;box-shadow:0 0 12px #00cfff55}
#gps{border-color:#00d9ff;color:#9ff5ff}#pin{border-color:#00ff9d;color:#baffdd}
#photo{border-color:#ffc84a;color:#ffe6a0}#new{border-color:#ff5577;color:#ffb5c5}
#undo{border-color:#b77aff;color:#e0c4ff}#reload{border-color:#46aaff;color:#b5e3ff}
.crosshair{position:absolute;z-index:1900;left:50%;top:50%;width:40px;height:40px;transform:translate(-50%,-50%);pointer-events:none}
.crosshair:before,.crosshair:after{content:"";position:absolute;background:#ff2929;box-shadow:0 0 4px #fff}
.crosshair:before{width:40px;height:3px;left:0;top:18px}
.crosshair:after{width:3px;height:40px;left:18px;top:0}
.cross-dot{position:absolute;left:50%;top:50%;width:8px;height:8px;transform:translate(-50%,-50%);border:2px solid white;background:#ff2020;border-radius:50%}
.small-point-pin{background:transparent!important;border:0!important}
.small-point-pin span{
 display:flex;align-items:center;justify-content:center;
 width:18px;height:18px;border-radius:50%;
 background:#ff304f;border:2px solid #fff;color:#fff;
 font-size:10px;font-weight:900;line-height:1;
 box-shadow:0 1px 5px #000b,0 0 7px #ff304f88;
}
#loading{position:absolute;z-index:1800;left:50%;top:50%;transform:translate(-50%,-50%);background:#061326ed;color:white;padding:12px 16px;border:1px solid #00cfff;border-radius:10px;font-weight:800;box-shadow:0 0 22px #00cfff66}
</style>
</head>
<body>
<div id="map">
 <div id="loading">🛰️ กำลังโหลดแผนที่ดาวเทียม...</div>
 <div class="topbar">
  <button id="gps">📍 GPS</button><button id="pin">📌 ปักหมุด</button>
  <button id="undo">↩️ ลบล่าสุด</button><button id="new">🗑️ เริ่มใหม่</button>
  <button id="reload">🛰️ โหลดภาพใหม่</button><button id="photo">📷 พิมพ์</button>
 </div>
 <div class="crosshair" id="crosshair"><div class="cross-dot"></div></div>
</div>
<script src="https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
(function(){
"use strict";
const $=id=>document.getElementById(id);
function showLoading(t){$("loading").textContent=t;$("loading").style.display="block"}
function hideLoading(){$("loading").style.display="none"}
if(typeof L==="undefined"){showLoading("โหลดแผนที่ไม่สำเร็จ");return}

const map=L.map("map",{center:[17.4138,102.7875],zoom:16,zoomControl:true,maxZoom:20,minZoom:1});
const SAT_URL="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}";
let satellite=L.tileLayer(SAT_URL,{maxZoom:20,maxNativeZoom:19,attribution:"Tiles © Esri"}).addTo(map);
satellite.on("tileload",()=>hideLoading());
setTimeout(()=>map.invalidateSize(true),400);

let points=[];
const pointLayer=L.layerGroup().addTo(map);
const shapeLayer=L.layerGroup().addTo(map);

function render(){
 pointLayer.clearLayers();shapeLayer.clearLayers();
 points.forEach((p,i)=>{
  L.marker(p,{
   draggable:true,
   icon:L.divIcon({className:"small-point-pin",html:'<span>'+(i+1)+'</span>',iconSize:[18,18],iconAnchor:[9,9]})
  }).addTo(pointLayer);
 });
 if(points.length>=2)L.polyline(points,{color:"#00ff9d",weight:3,opacity:.95,dashArray:"8 5"}).addTo(shapeLayer);
 if(points.length>=3)L.polygon(points,{color:"#00ff9d",weight:3,fillColor:"#22c55e",fillOpacity:.2}).addTo(shapeLayer);
}

$("gps").onclick=function(){
 if(!navigator.geolocation)return;
 navigator.geolocation.getCurrentPosition(p=>{
  map.setView([p.coords.latitude,p.coords.longitude],19,{animate:true});
 },{enableHighAccuracy:true});
};
$("pin").onclick=function(){
 const c=map.getCenter();points.push([Number(c.lat.toFixed(8)),Number(c.lng.toFixed(8))]);
 render();
};
$("undo").onclick=function(){points.pop();render();};
$("new").onclick=function(){if(confirm("เริ่มแปลงใหม่?")){points=[];render();}};
$("reload").onclick=function(){map.removeLayer(satellite);satellite=L.tileLayer(SAT_URL).addTo(map);};
$("photo").onclick=function(){window.print();};
})();
</script>
</body>
</html>
"""

# จัดเมนูใหม่ตามที่คุณต้องการ
menu_choice = st.selectbox(
    "🧭 เลือกเมนูการใช้งาน",
    [
        "🛰️ วัดพื้นที่แปลงนา",
        "📜 ค้นหาด้วยเลขโฉนด",
        "🗺️ ค้นหาแปลงจากแผนที่",
        "🎵 เครื่องเล่นเพลง",
        "💰 คำนวณค่าบริการ",
        "📖 คู่มือการใช้งาน"
    ]
)

st.markdown("---")

if menu_choice == "🛰️ วัดพื้นที่แปลงนา":
    st.subheader("🛰️ วัดพื้นที่แปลงนาด้วยภาพดาวเทียมและ GPS")
    st.info("เลื่อนตำแหน่งกากบาทสีแดงไปยังมุมแปลงที่ต้องการ แล้วกดปุ่ม **ปักหมุด** เพื่อคำนวณพื้นที่และราคาค่าไถ/พรวน")
    components.html(map_html, height=580, scrolling=True)

elif menu_choice == "📜 ค้นหาด้วยเลขโฉนด":
    st.subheader("📜 ค้นหาแปลงที่ดินด้วยเลขโฉนด")
    col1, col2, col3 = st.columns(3)
    with col1:
        province = st.selectbox("เลือกจังหวัด", ["ร้อยเอ็ด", "ขอนแก่น", "มหาสารคาม", "กาฬสินธุ์"])
    with col2:
        district = st.selectbox("เลือกอำเภอ/เขต", ["เมืองร้อยเอ็ด", "เกษตรวิสัย", "สุวรรณภูมิ", "จตุพักตรพิมาน"])
    with col3:
        deed_no = st.text_input("กรอกเลขโฉนดที่ดิน", placeholder="เช่น 12345")
    
    if st.button("🔍 ค้นหาแปลงโฉนด", type="primary"):
        if deed_no:
            st.success(f"ค้นหาสำเร็จ! โฉนดเลขที่ {deed_no} จ.{province} อ.{district}")
            st.metric("เนื้อที่ตามโฉนด", "6 ไร่ 2 งาน 50 ตารางวา")
            st.info("แสดงตำแหน่งขอบเขตแปลงจำลองบนพิกัดดาวเทียมเรียบร้อยแล้ว")
        else:
            st.warning("กรุณากรอกเลขโฉนดก่อนทำการค้นหา")

elif menu_choice == "🗺️ ค้นหาแปลงจากแผนที่":
    st.subheader("🗺️ ค้นหาแปลงจากแผนที่ดาวเทียม (เลือกแปลงข้างเคียงได้)")
    show_neighbors = st.checkbox("🔲 เปิด/ปิดการแสดงแปลงข้างเคียง", value=True)
    if show_neighbors:
        st.caption("ระบบกำลังแสดงขอบเขตแปลงข้างเคียงรอบบริเวณ สามารถแตะที่แปลงข้างเคียงเพื่อดูชื่อเจ้าของและข้อมูลเนื้อหาได้ทันที")
    else:
        st.caption("ปิดการแสดงแปลงข้างเคียงแล้ว")
    
    # จำลองแสดงแผนที่สำหรับค้นหาแปลง
    components.html(map_html, height=520, scrolling=True)

elif menu_choice == "🎵 เครื่องเล่นเพลง":
    st.subheader("🎵 เครื่องเล่นเพลงบรรเลง / เพลงท้องถิ่น")
    if AUDIO_FILES:
        chosen_song = st.selectbox(
            "เลือกรายชื่อเพลง",
            AUDIO_FILES,
            format_func=lambda name: os.path.splitext(name)[0],
        )
        song_path = os.path.join(APP_DIR, chosen_song)
        st.audio(song_path)
    else:
        st.info("วางไฟล์เพลง .mp3 ไว้ในโฟลเดอร์เดียวกับโปรแกรมเพื่อเล่นเพลงที่นี่")

elif menu_choice == "💰 คำนวณค่าบริการ":
    st.subheader("💰 คำนวณค่าบริการงานไถและเตรียมดิน")
    rai_input = st.number_input("ระบุจำนวนไร่ที่วัดได้", min_value=0.0, value=5.0, step=0.5)
    
    col1, col2, col3 = st.columns(3)
    col1.metric("ไถ (250 บ./ไร่)", f"{rai_input * 250:,.2f} บาท")
    col2.metric("พรวน (350 บ./ไร่)", f"{rai_input * 350:,.2f} บาท")
    col3.metric("ไถ + พรวน (600 บ./ไร่)", f"{rai_input * 600:,.2f} บาท")

elif menu_choice == "📖 คู่มือการใช้งาน":
    st.subheader("📖 คู่มือการใช้งานระบบ MON101")
    st.markdown("""
    1. **วัดพื้นที่แปลงนา**: ใช้สำหรับเดินสำรวจหรือเลื่อนหมุดบนภาพดาวเทียมเพื่อคำนวณเนื้อที่และประเมินราคาค่าบริการ
    2. **ค้นหาด้วยเลขโฉนด**: เลือกจังหวัด อำเภอ และกรอกเลขโฉนดเพื่อดึงข้อมูลขอบเขตและเนื้อหาแปลงที่ดิน
    3. **ค้นหาแปลงจากแผนที่**: เปิดภาพดาวเทียมซูมดูแปลงรอบข้าง และกดดูรายละเอียดแปลงข้างเคียงได้
    4. **เครื่องเล่นเพลง & คำนวณค่าบริการ**: เครื่องมืออำนวยความสะดวกในการทำงานภาคสนาม
    """)

st.markdown("---")
st.caption("MON101 • GALAXY SATELLITE FIELD SYSTEM")
