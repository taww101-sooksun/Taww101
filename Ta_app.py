import os
import base64
import streamlit as st
import streamlit.components.v1 as components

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
</style>
""", unsafe_allow_html=True)

map_html = r"""
<!doctype html>
<html lang="th">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.css">
<style>
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:#030914;color:#f5fbff;font-family:system-ui,-apple-system,sans-serif;height:100%;overflow:hidden}
#map{height:100vh;width:100vw;position:absolute;top:0;left:0;background:#101c2b;cursor:crosshair}
.topbar{position:absolute;z-index:3000;top:10px;left:10px;right:10px;display:flex;gap:6px;flex-wrap:wrap;pointer-events:none}
.topbar button, .topbar a{pointer-events:auto;border:1px solid #ffffff66;border-radius:10px;padding:8px 11px;background:#07172be8;color:#fff;font-weight:800;font-size:12px;box-shadow:0 0 12px #00cfff55;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center}
#gps{border-color:#00d9ff;color:#9ff5ff;background:#052b3fe8}
#dol{border-color:#00ff9d;color:#baffdd;background:#053822e8}
#undo{border-color:#b77aff;color:#e0c4ff}
#new{border-color:#ff5577;color:#ffb5c5}
.small-point-pin{background:transparent!important;border:0!important}
.small-point-pin span{
 display:flex;align-items:center;justify-content:center;
 width:20px;height:20px;border-radius:50%;
 background:#ff304f;border:2px solid #fff;color:#fff;
 font-size:10px;font-weight:900;
 box-shadow:0 2px 6px #000c;
}
.info-box{position:absolute;z-index:3000;bottom:15px;left:10px;right:10px;background:#071326f2;border:1px solid #164b70;border-radius:12px;padding:10px;display:flex;justify-content:space-around;font-size:12px}
.info-item{text-align:center}.info-val{font-size:15px;font-weight:900;color:#00ff9d}
.hint{position:absolute;z-index:2900;top:56px;left:10px;background:#061326d9;border:1px solid #00cfff66;border-radius:8px;padding:5px 10px;font-size:11px;color:#9ff5ff;pointer-events:none}
</style>
</head>
<body>
<div id="map">
 <div class="topbar">
  <button id="gps">📍 ตำแหน่งฉัน</button>
  <button id="undo">↩️ ลบจุดล่าสุด</button>
  <button id="new">🗑️ ล้างเส้น</button>
  <a id="dol" href="https://landsmaps.dol.go.th/" target="_blank">🗺️ ดูเส้นเขตโฉนดจริง (กรมที่ดิน)</a>
 </div>
 <div class="hint">👆 แตะจิ้มตามมุมคันนาบนภาพดาวเทียมเพื่อลากเส้นเขตแปลงได้เลย</div>
 <div class="info-box">
  <div class="info-item">จุดมุม: <span id="pts" class="info-val">0</span></div>
  <div class="info-item">พื้นที่: <span id="m2" class="info-val">0.00</span> ตร.ม.</div>
  <div class="info-item">ขนาดแปลง: <span id="raiText" class="info-val">0 ไร่ 0 งาน 0 วา</span></div>
 </div>
</div>
<script src="https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
(function(){
"use strict";
const $=id=>document.getElementById(id);
const map=L.map("map",{center:[16.0544, 103.6520],zoom:17,zoomControl:false,maxZoom:20});
L.control.zoom({position:'bottomright'}).addTo(map);

L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",{
 maxZoom:20,maxNativeZoom:19
}).addTo(map);

let points=[];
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
   icon:L.divIcon({className:"small-point-pin",html:'<span>'+(i+1)+'</span>',iconSize:[20,20],iconAnchor:[10,10]})
  }).on('dragend',function(e){
   const pos=e.target.getLatLng();
   points[i]=[Number(pos.lat.toFixed(8)),Number(pos.lng.toFixed(8))];
   render();
  }).addTo(pointLayer);
 });
 if(points.length>=2)L.polyline(points,{color:"#00ff9d",weight:3}).addTo(shapeLayer);
 if(points.length>=3)L.polygon(points,{color:"#00ff9d",weight:3,fillColor:"#00ff9d",fillOpacity:0.25}).addTo(shapeLayer);

 const m=areaM2(points);
 const rai=Math.floor(m/1600), afterRai=m-rai*1600;
 const ngan=Math.floor(afterRai/400), sqw=(afterRai-ngan*400)/4;
 $("pts").textContent=points.length;
 $("m2").textContent=fmt(m,2);
 $("raiText").textContent=rai+" ไร่ "+ngan+" งาน "+fmt(sqw,1)+" วา";
}

// แตะจิ้มตรงไหนบนแผนที่ ปักหมุดลากเส้นเขตแปลงตรงนั้นทันที
map.on("click",function(e){
 points.push([Number(e.latlng.lat.toFixed(8)),Number(e.latlng.lng.toFixed(8))]);
 render();
});

$("gps").onclick=function(){
 if(!navigator.geolocation)return;
 navigator.geolocation.getCurrentPosition(p=>{
  map.setView([p.coords.latitude,p.coords.longitude],19,{animate:true});
 },{enableHighAccuracy:true});
};
$("undo").onclick=function(){points.pop();render();};
$("new").onclick=function(){points=[];render();};
})();
</script>
</body>
</html>
"""

menu_choice = st.selectbox(
    "เมนู",
    ["🛰️ แผนที่ดาวเทียม (แตะจิ้มลากเส้นเขตแปลง)", "🎵 เครื่องเล่นเพลง", "💰 คำนวณค่าไถ/พรวนดิน"],
    label_visibility="collapsed"
)

if menu_choice == "🛰️ แผนที่ดาวเทียม (แตะจิ้มลากเส้นเขตแปลง)":
    components.html(map_html, height=780, scrolling=False)

elif menu_choice == "🎵 เครื่องเล่นเพลง":
    if AUDIO_FILES:
        chosen_song = st.selectbox("เลือกเพลง", AUDIO_FILES, format_func=lambda n: os.path.splitext(n)[0])
        st.audio(os.path.join(APP_DIR, chosen_song))
    else:
        st.info("วางไฟล์เสียง .mp3 ไว้ในโฟลเดอร์เดียวกับโปรแกรมเพื่อเล่นเพลง")

elif menu_choice == "💰 คำนวณค่าไถ/พรวนดิน":
    rai_val = st.number_input("ระบุจำนวนพื้นที่ (ไร่)", min_value=0.0, value=5.0, step=0.5)
    c1, c2, c3 = st.columns(3)
    c1.metric("ไถ (250 บ./ไร่)", f"{rai_val * 250:,.2f} ฿")
    c2.metric("พรวน (350 บ./ไร่)", f"{rai_val * 350:,.2f} ฿")
    c3.metric("ไถ + พรวน (600 บ./ไร่)", f"{rai_val * 600:,.2f} ฿")
    
