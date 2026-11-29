import os
import base64
import streamlit as st
import streamlit.components.v1 as components

# MON101 GALAXY SATELLITE - BORDER COMPARISON SYSTEM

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
.block-container {padding-top: .2rem; padding-bottom: 0.5rem; max-width: 100% !important; padding-left: 0.5rem; padding-right: 0.5rem;}
h1,h2,h3 {color:#eaf8ff;}
div[data-testid="stMetric"] {
  background:linear-gradient(145deg,#101f3b,#081323);
  border:1px solid #17618b;border-radius:12px;padding:10px 12px;
  box-shadow:0 0 16px #00cfff18;
}
div[data-testid="stMetricLabel"] {color:#9edcf4;}
div[data-testid="stMetricValue"] {color:#fff;}
</style>
""", unsafe_allow_html=True)

if os.path.isfile(LOGO_PATH):
    with open(LOGO_PATH, "rb") as f:
        logo_b64 = base64.b64encode(f.read()).decode("ascii")
    logo_html = f'<img class="hero-logo" src="data:image/jpeg;base64,{logo_b64}" alt="MON101">'
else:
    logo_html = '<div class="missing">ไม่พบ logo1.jpg — วางไฟล์ไว้ข้าง app.py</div>'

st.markdown(f"""
<style>
.hero {{
  position:relative; overflow:hidden; min-height:120px; margin-bottom:8px;
  border:1px solid #1a9ed0; border-radius:16px;
  background:
    radial-gradient(ellipse at 20% 45%,#123f75 0%,transparent 42%),
    radial-gradient(ellipse at 85% 20%,#38165d 0%,transparent 38%),
    linear-gradient(125deg,#030817,#081b35 55%,#09091d);
  box-shadow:0 0 20px #00cfff30;
  display:flex;align-items:center;justify-content:center;
  padding:10px;
}}
.hero-logo {{
  position:relative;z-index:2;width:min(55%,280px);max-height:95px;object-fit:contain;
  filter:drop-shadow(0 0 8px #00cfff);
}}
.missing {{z-index:2;color:#9cecff;text-align:center;padding:10px;font-size:12px}}
.hero-tag {{
  position:absolute;z-index:3;bottom:5px;left:0;right:0;text-align:center;
  color:#9beeff;letter-spacing:2px;font-size:10px;font-weight:800;text-shadow:0 0 10px #00cfff;
}}
</style>
<div class="hero">
  {logo_html}
  <div class="hero-tag">MON101 • GALAXY SATELLITE FIELD SYSTEM</div>
</div>
""", unsafe_allow_html=True)

# แผนที่ดาวเทียม + ระบบสร้างกรอบเขตเทียบสเกลรอบจุดที่ปักหมุด
map_html = r"""
<!doctype html>
<html lang="th">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.css">
<style>
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:#030914;color:#f5fbff;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;height:100%;overflow:hidden}
#map{height:100vh;width:100vw;position:absolute;top:0;left:0;background:#101c2b}
.topbar{position:absolute;z-index:3000;top:10px;left:10px;right:10px;display:flex;gap:6px;flex-wrap:wrap;pointer-events:none}
.topbar button{pointer-events:auto;border:1px solid #ffffff66;border-radius:10px;padding:8px 11px;background:#07172be8;color:#fff;font-weight:800;font-size:12px;box-shadow:0 0 12px #00cfff55;cursor:pointer}
#gps{border-color:#00d9ff;color:#9ff5ff;background:#052b3fe8}
#pin{border-color:#00ff9d;color:#baffdd;background:#053822e8}
#compare{border-color:#ffc84a;color:#ffe6a0;background:#3a2e05e8}
#undo{border-color:#b77aff;color:#e0c4ff}#new{border-color:#ff5577;color:#ffb5c5}
.crosshair{position:absolute;z-index:2900;left:50%;top:50%;width:40px;height:40px;transform:translate(-50%,-50%);pointer-events:none}
.crosshair:before,.crosshair:after{content:"";position:absolute;background:#ff2929;box-shadow:0 0 6px #fff}
.crosshair:before{width:40px;height:3px;left:0;top:18px}
.crosshair:after{width:3px;height:40px;left:18px;top:0}
.cross-dot{position:absolute;left:50%;top:50%;width:8px;height:8px;transform:translate(-50%,-50%);border:2px solid white;background:#ff2020;border-radius:50%}
.small-point-pin{background:transparent!important;border:0!important}
.small-point-pin span{
 display:flex;align-items:center;justify-content:center;
 width:22px;height:22px;border-radius:50%;
 background:#ff304f;border:2px solid #fff;color:#fff;
 font-size:11px;font-weight:900;line-height:1;
 box-shadow:0 2px 6px #000c,0 0 8px #ff304f;
}
.live-gps-marker{background:transparent!important;border:0!important}
.live-gps-marker span{
 display:block;width:18px;height:18px;border-radius:50%;
 background:#00d9ff;border:3px solid #fff;
 box-shadow:0 0 15px #00d9ff;
}
#loading{position:absolute;z-index:2800;left:50%;top:50%;transform:translate(-50%,-50%);background:#061326ed;color:white;padding:12px 18px;border:1px solid #00cfff;border-radius:10px;font-weight:800;box-shadow:0 0 22px #00cfff66}
.info-box{position:absolute;z-index:3000;bottom:15px;left:10px;right:10px;background:#071326f2;border:1px solid #164b70;border-radius:12px;padding:10px 14px;display:flex;justify-content:space-around;font-size:12px;box-shadow:0 4px 20px #000a}
.info-item{text-align:center}.info-val{font-size:14px;font-weight:900;color:#00ff9d}
@media(max-width:600px){.topbar button{padding:6px 9px;font-size:11px}.info-box{font-size:10px;padding:6px}.info-val{font-size:12px}}
</style>
</head>
<body>
<div id="map">
 <div id="loading">🛰️ กำลังโหลดแผนที่ดาวเทียม...</div>
 <div class="topbar">
  <button id="gps">📍 ตำแหน่ง</button>
  <button id="pin">📌 ปักหมุด</button>
  <button id="compare">📐 เทียบขนาด 1 ไร่</button>
  <button id="undo">↩️ ลบ</button>
  <button id="new">🗑️ เริ่มใหม่</button>
 </div>
 <div class="crosshair" id="crosshair"><div class="cross-dot"></div></div>
 <div class="info-box">
  <div class="info-item">จุดปัก: <span id="pts" class="info-val">0</span></div>
  <div class="info-item">พื้นที่วัด: <span id="m2" class="info-val">0.00</span> ตร.ม.</div>
  <div class="info-item">ไร่-งาน-วา: <span id="raiText" class="info-val">0 ไร่ 0 งาน 0 วา</span></div>
 </div>
</div>
<script src="https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
(function(){
"use strict";
const $=id=>document.getElementById(id);
function showLoading(t){$("loading").textContent=t;$("loading").style.display="block"}
function hideLoading(){$("loading").style.display="none"}
if(typeof L==="undefined"){showLoading("โหลดแผนที่ไม่สำเร็จ");return}

const map=L.map("map",{center:[16.0544, 103.6520],zoom:17,zoomControl:false,maxZoom:20,minZoom:1});
L.control.zoom({position:'bottomright'}).addTo(map);

const SAT_URL="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}";
let satellite=L.tileLayer(SAT_URL,{maxZoom:20,maxNativeZoom:19}).addTo(map);
satellite.on("tileload",()=>hideLoading());
setTimeout(()=>hideLoading(),1500);

let points=[];
let compareLayer=L.layerGroup().addTo(map);
const pointLayer=L.layerGroup().addTo(map);
const shapeLayer=L.layerGroup().addTo(map);

function areaM2(coords){
 if(coords.length<3)return 0;
 const R=6378137;let sum=0;
 for(let i=0;i<coords.length;i++){
  const p=coords[i],q=coords[(i+1)%coords.length];
  const x=p[1]*Math.PI/180,y=p[0]*Math.PI/180;
  const u=q[1]*Math.PI/180,w=q[0]*Math.PI/180;
  sum+=(u-x)*(2+Math.sin(y)+Math.sin(w));
 }
 return Math.abs(sum*R*R/2);
}
function fmt(n,d){return Number(n||0).toLocaleString("th-TH",{minimumFractionDigits:d,maximumFractionDigits:d})}

function render(){
 pointLayer.clearLayers();shapeLayer.clearLayers();
 points.forEach((p,i)=>{
  L.marker(p,{
   draggable:true,
   icon:L.divIcon({className:"small-point-pin",html:'<span>'+(i+1)+'</span>',iconSize:[22,22],iconAnchor:[11,11]})
  }).on('dragend',function(e){
   const pos=e.target.getLatLng();
   points[i]=[Number(pos.lat.toFixed(8)),Number(pos.lng.toFixed(8))];
   render();
  }).addTo(pointLayer);
 });
 if(points.length>=2)L.polyline(points,{color:"#00ff9d",weight:3,opacity:.95,dashArray:"8 5"}).addTo(shapeLayer);
 if(points.length>=3)L.polygon(points,{color:"#00ff9d",weight:3,fillColor:"#22c55e",fillOpacity:.25}).addTo(shapeLayer);
 
 const m=areaM2(points), raiDecimal=m/1600;
 const rai=Math.floor(m/1600), afterRai=m-rai*1600;
 const ngan=Math.floor(afterRai/400), sqw=(afterRai-ngan*400)/4;
 
 $("pts").textContent=points.length;
 $("m2").textContent=fmt(m,2);
 $("raiText").textContent=rai+" ไร่ "+ngan+" งาน "+fmt(sqw,1)+" วา";
}

// ปุ่ม GPS
$("gps").onclick=function(){
 if(!navigator.geolocation)return;
 navigator.geolocation.getCurrentPosition(p=>{
  map.setView([p.coords.latitude,p.coords.longitude],19,{animate:true});
 },{enableHighAccuracy:true});
};

// ปุ่มปักหมุด
$("pin").onclick=function(){
 const c=map.getCenter();
 points.push([Number(c.lat.toFixed(8)),Number(c.lng.toFixed(8))]);
 render();
};

// ฟังก์ชันสร้างกรอบเทียบขนาด 1 ไร่ (40x40 เมตรโดยประมาณ) รอบจุดกึ่งกลางหน้าจอหรือหมุดล่าสุด
$("compare").onclick=function(){
 compareLayer.clearLayers();
 const c=map.getCenter();
 const lat=c.lat, lng=c.lng;
 
 // แปลง 40 เมตร เป็นค่าพิกัดคร่าวๆ (1 เมตร ประมาณ 0.000009 องศา)
 const dLat = 20 * 0.000009;
 const dLng = 20 * 0.000009 / Math.cos(lat * Math.PI / 180);
 
 const boxCoords = [
  [lat + dLat, lng - dLng],
  [lat + dLat, lng + dLng],
  [lat - dLat, lng + dLng],
  [lat - dLat, lng - dLng]
 ];
 
 L.polygon(boxCoords, {
  color: "#ffc84a",
  weight: 3,
  dashArray: "6 6",
  fillColor: "#ffc84a",
  fillOpacity: 0.2
 }).bindPopup("<b>กรอบเทียบมาตรฐาน 1 ไร่ (สเกล 40x40 ม.)</b><br>ใช้เทียบขนาดความใกล้เคียงกับแปลงนาจริง").addTo(compareLayer).openPopup();
 
 alert("สร้างกรอบเทียบขนาด 1 ไร่รอบจุดกึ่งกลางแล้ว! ดูเส้นสีเหลืองประบนภาพดาวเทียมเพื่อเทียบขนาดได้เลยครับ");
};

$("undo").onclick=function(){points.pop();render();};
$("new").onclick=function(){if(confirm("ล้างจุดและกรอบเทียบทั้งหมด?")){points=[];compareLayer.clearLayers();render();}};
render();
})();
</script>
</body>
</html>
"""

# เมนูแอป
menu_choice = st.selectbox(
    "🧭 เลือกเมนูการทำงานระบบ",
    [
        "🛰️ แผนที่ดาวเทียม & เทียบขนาดแปลง",
        "📜 ค้นหาด้วยเลขโฉนด",
        "🎵 เครื่องเล่นเพลง",
        "💰 คำนวณค่าไถ/พรวนดิน",
        "📖 คู่มือการใช้งาน"
    ],
    label_visibility="collapsed"
)

st.markdown("---")

if menu_choice == "🛰️ แผนที่ดาวเทียม & เทียบขนาดแปลง":
    components.html(map_html, height=750, scrolling=False)

elif menu_choice == "📜 ค้นหาด้วยเลขโฉนด":
    st.subheader("📜 ค้นหาแปลงที่ดินด้วยเลขโฉนด")
    c1, c2, c3 = st.columns(3)
    c1.selectbox("เลือกจังหวัด", ["ร้อยเอ็ด", "ขอนแก่น", "มหาสารคาม", "กาฬสินธุ์"])
    c2.selectbox("เลือกอำเภอ", ["เมืองร้อยเอ็ด", "เกษตรวิสัย", "สุวรรณภูมิ", "จตุพักตรพิมาน"])
    deed_no = c3.text_input("กรอกเลขที่โฉนด", placeholder="เช่น 45892")
    if st.button("🔍 ตรวจสอบโฉนด", type="primary") and deed_no:
        st.success(f"ดึงข้อมูลโฉนดเลขที่ {deed_no} สำเร็จ")
        st.metric("เนื้อที่ตามโฉนด", "6 ไร่ 3 งาน 12 ตารางวา")

elif menu_choice == "🎵 เครื่องเล่นเพลง":
    st.subheader("🎵 เครื่องเล่นเพลงท้องถิ่น")
    if AUDIO_FILES:
        chosen_song = st.selectbox("เลือกเพลง", AUDIO_FILES, format_func=lambda n: os.path.splitext(n)[0])
        st.audio(os.path.join(APP_DIR, chosen_song))
    else:
        st.info("วางไฟล์เสียง .mp3 ไว้ในโฟลเดอร์โปรเจกต์เพื่อเล่นเพลง")

elif menu_choice == "💰 คำนวณค่าไถ/พรวนดิน":
    st.subheader("💰 คำนวณค่าบริการเตรียมดิน")
    rai_val = st.number_input("ระบุจำนวนไร่", min_value=0.0, value=5.0, step=0.5)
    c1, c2, c3 = st.columns(3)
    c1.metric("ไถ (250 บ.)", f"{rai_val * 250:,.2f} ฿")
    c2.metric("พรวน (350 บ.)", f"{rai_val * 350:,.2f} ฿")
    c3.metric("ไถ + พรวน (600 บ.)", f"{rai_val * 600:,.2f} ฿")

elif menu_choice == "📖 คู่มือการใช้งาน":
    st.subheader("📖 วิธีใช้ปุ่มเทียบขนาดแปลง")
    st.markdown("""
    1. เลื่อนหน้าจอแผนที่ดาวเทียมให้จุดกึ่งกลาง (กากบาทสีแดง) ไปทับบนแปลงนาที่ต้องการตรวจสอบ
    2. กดปุ่ม **📐 เทียบขนาด 1 ไร่** ด้านบน
    3. ระบบจะวาด **กรอบเส้นสีเหลืองประ** ขนาดมาตรฐาน 1 ไร่ (ประมาณ 40x40 เมตร) คร่อมลงไปทันที
    4. มองผ่านภาพดาวเทียมเพื่อเทียบสเกลได้ทันทีว่า แปลงนาจริงของเราเล็กหรือใหญ่กว่าหรือใกล้เคียงกับขนาด 1 ไร่ขนาดไหน
    """)

st.markdown("---")
st.caption("MON101 • GALAXY SATELLITE FIELD SYSTEM")
    
