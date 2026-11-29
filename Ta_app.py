import os, json, math, base64
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

APP_DIR = Path(__file__).resolve().parent
st.set_page_config(page_title="MON101 • GALAXY PARCEL", page_icon="🛰️", layout="wide", initial_sidebar_state="collapsed")

# ---------- Theme ----------
st.markdown("""
<style>
.stApp{background:radial-gradient(ellipse at 50% 0%,#102b55 0%,#071225 45%,#030711 100%);color:#f4f8ff}
[data-testid="stHeader"],[data-testid="stToolbar"],[data-testid="stDecoration"],[data-testid="stStatusWidget"],#MainMenu,footer{display:none!important}
.block-container{padding-top:.5rem;padding-bottom:1rem;max-width:1500px}
h1,h2,h3{color:#eaf8ff}
div[data-testid="stMetric"]{background:linear-gradient(145deg,#101f3b,#081323);border:1px solid #17618b;border-radius:14px;padding:12px;box-shadow:0 0 16px #00cfff18}
.stButton>button{border:1px solid #00cfff!important;background:#09213b!important;color:#eafaff!important;border-radius:10px!important;font-weight:800!important}
</style>""", unsafe_allow_html=True)

logo = APP_DIR / "logo1.jpg"
if logo.exists():
    b64=base64.b64encode(logo.read_bytes()).decode()
    logo_html=f'<img src="data:image/jpeg;base64,{b64}" style="max-width:300px;max-height:120px;object-fit:contain;filter:drop-shadow(0 0 14px #00cfff);">'
else: logo_html='<div style="font-size:42px">🛰️</div>'
st.markdown(f'''<div style="border:1px solid #168fbe;border-radius:20px;padding:16px;text-align:center;background:linear-gradient(120deg,#030817,#10294b,#160e2b);box-shadow:0 0 24px #00cfff33">{logo_html}<div style="color:#9beeff;letter-spacing:4px;font-weight:900">MON101 • GALAXY PARCEL</div></div>''',unsafe_allow_html=True)
st.title("🛰️ ระบบค้นหาแปลงที่ดินและคำนวณพื้นที่")
st.caption("ค้นหาเลขโฉนด • แตะแปลงบนแผนที่ • วัด GPS • เปรียบเทียบพื้นที่ • คำนวณค่าบริการ")

# GeoJSON is an optional local cadastral dataset. Properties should include province, district, deed_no, area_rai.
geo_path=APP_DIR/"parcels.geojson"
geojson={"type":"FeatureCollection","features":[]}
data_warning=""
if geo_path.exists():
    try:
        geojson=json.loads(geo_path.read_text(encoding="utf-8"))
        if geojson.get("type")!="FeatureCollection": raise ValueError("ต้องเป็น GeoJSON FeatureCollection")
    except Exception as e:
        data_warning=f"อ่าน parcels.geojson ไม่สำเร็จ: {e}"
else:
    data_warning="ยังไม่มีไฟล์ parcels.geojson — แผนที่ดาวเทียมและการวัด GPS ใช้ได้ แต่การค้นหา/แตะแปลงจากฐานข้อมูลต้องเพิ่มข้อมูลแปลงก่อน"

# Session state
for k,v in {"province":"","district":"","deed":"","deed_area":0.0,"search_nonce":0}.items():
    if k not in st.session_state: st.session_state[k]=v

# GeoJSON property helpers for optional search suggestions
features=geojson.get("features",[]) if isinstance(geojson,dict) else []
def prop(f,*names):
    p=f.get("properties",{}) or {}
    for n in names:
        if p.get(n) not in (None,""): return str(p[n])
    return ""
provinces=sorted({prop(f,"province","จังหวัด") for f in features if prop(f,"province","จังหวัด")})

search_tab,map_tab,compare_tab,help_tab=st.tabs(["🔎 ค้นหาเลขโฉนด","🛰️ แผนที่เลือกแปลง","📐 เปรียบเทียบพื้นที่","📖 วิธีใช้/ข้อมูลเชื่อมต่อ"])
with search_tab:
    st.subheader("1. ค้นหาด้วยเลขโฉนด")
    c1,c2,c3=st.columns(3)
    with c1:
        province=st.selectbox("จังหวัด",[""]+provinces if provinces else [""],format_func=lambda x:x or "เลือกจังหวัด",key="province")
    with c2:
        districts=sorted({prop(f,"district","อำเภอ","เขต") for f in features if (not province or prop(f,"province","จังหวัด")==province) and prop(f,"district","อำเภอ","เขต")})
        district=st.selectbox("อำเภอ/เขต",[""]+districts if districts else [""],format_func=lambda x:x or "เลือกอำเภอ/เขต",key="district")
    with c3:
        deed=st.text_input("เลขที่โฉนด",placeholder="กรอกเลขโฉนด",key="deed")
    if st.button("🔍 ค้นหาแปลง",use_container_width=True):
        st.session_state.search_nonce+=1
        if not deed.strip(): st.warning("กรุณากรอกเลขที่โฉนด")
        elif not features: st.warning("ยังไม่มีฐานข้อมูลแปลงสำหรับค้นหา กรุณาเพิ่มไฟล์ parcels.geojson หรือเชื่อมต่อ API ที่ได้รับอนุญาต")
        else:
            matches=[f for f in features if prop(f,"deed_no","เลขโฉนด","เลขที่โฉนด").strip()==deed.strip() and (not province or prop(f,"province","จังหวัด")==province) and (not district or prop(f,"district","อำเภอ","เขต")==district)]
            if matches:
                st.success(f"พบแปลงที่ตรงกัน {len(matches)} แปลง — เปิดแท็บแผนที่เพื่อดูเส้นขอบเขต")
                for i,f in enumerate(matches,1):
                    p=f.get("properties",{}) or {}
                    st.write(f"{i}. จังหวัด {prop(f,'province','จังหวัด') or '-'} | อำเภอ {prop(f,'district','อำเภอ','เขต') or '-'} | โฉนด {prop(f,'deed_no','เลขโฉนด','เลขที่โฉนด')} | เนื้อที่ {prop(f,'area_rai','เนื้อที่ไร่','area') or 'ไม่ระบุ'}")
                st.session_state.deed_area=float(prop(matches[0],"area_rai","เนื้อที่ไร่","area") or 0)
            else: st.error("ไม่พบเลขโฉนดนี้ในชุดข้อมูลที่ติดตั้ง")
    st.info("การค้นหาจะทำงานกับข้อมูลแปลงที่ระบบได้รับอนุญาตให้ใช้เท่านั้น ไม่ได้ดึงข้อมูลกรมที่ดินโดยอัตโนมัติ")

with map_tab:
    st.subheader("2. ค้นหาโดยไม่ใช้เลขโฉนด")
    st.write("ซูมไปยังบริเวณที่ต้องการ แล้วแตะรูปแปลงเพื่อดูข้อมูลและไฮไลต์ขอบเขต หรือใช้ GPS และปักหมุดวัดพื้นที่เอง")
    if data_warning: st.warning(data_warning)
    st.caption("ข้อมูลแปลง: parcels.geojson ในโฟลเดอร์เดียวกับไฟล์ Python (ถ้ามี)")
    search_config={"province":st.session_state.province,"district":st.session_state.district,"deed":st.session_state.deed,"nonce":st.session_state.search_nonce,"geojson":geojson}
    cfg=json.dumps(search_config,ensure_ascii=False).replace("</","<\\/")
    html=r'''<!doctype html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.css"><style>
html,body{margin:0;background:#061326;color:white;font-family:system-ui}#map{height:66vh;min-height:440px;width:100%;border-radius:12px}.bar{display:flex;gap:7px;flex-wrap:wrap;padding:8px;background:#07172b}.bar button{padding:10px;border-radius:9px;border:1px solid #00cfff;background:#0c2944;color:white;font-weight:800}.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:7px;padding:8px;background:#08182d}.box{padding:9px;border:1px solid #245477;border-radius:9px;background:#102440}.lab{font-size:12px;color:#9edcf4}.val{font-size:18px;font-weight:900}.status{grid-column:1/-1;color:#aeeaff;font-size:13px}@media(max-width:650px){#map{height:58vh;min-height:380px}.stats{grid-template-columns:repeat(2,1fr)}}
</style></head><body><div class="bar"><button id="gps">📍 GPS</button><button id="pin">📌 ปักหมุดกลางแผนที่</button><button id="undo">↩ ลบจุดล่าสุด</button><button id="clear">🗑 เริ่มวัดใหม่</button><button id="layers">แสดง/ซ่อนแปลง</button></div><div id="map"></div><div class="stats"><div class="box"><div class="lab">จำนวนจุดวัด</div><div class="val" id="n">0</div></div><div class="box"><div class="lab">พื้นที่ ตร.ม.</div><div class="val" id="m2">0</div></div><div class="box"><div class="lab">พื้นที่ไร่</div><div class="val" id="rai">0.000</div></div><div class="box"><div class="lab">พื้นที่ไทย</div><div class="val" id="thai">0 ไร่ 0 งาน 0 ตร.ว.</div></div><div class="status" id="status">กำลังโหลดแผนที่ดาวเทียม...</div></div>
<script src="https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.js"></script><script>
const CFG=__CONFIG__;const $=id=>document.getElementById(id);const map=L.map('map').setView([17.4138,102.7875],15);const sat=L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',{maxZoom:20,attribution:'Tiles © Esri'}).addTo(map);L.control.scale().addTo(map);
const parcelGroup=L.geoJSON(CFG.geojson,{style:f=>({color:'#00eaff',weight:2,fillColor:'#00bfff',fillOpacity:.10}),onEachFeature:(f,l)=>{const p=f.properties||{};const rows=[['จังหวัด',p.province||p['จังหวัด']],['อำเภอ',p.district||p['อำเภอ']||p['เขต']],['เลขโฉนด',p.deed_no||p['เลขโฉนด']||p['เลขที่โฉนด']],['เนื้อที่ไร่',p.area_rai||p['เนื้อที่ไร่']||p.area]].filter(x=>x[1]!=null);l.bindPopup(rows.map(x=>'<b>'+x[0]+'</b>: '+x[1]).join('<br>')||'ไม่พบรายละเอียดแปลง');l.on('click',()=>{l.setStyle({color:'#ffdf45',weight:5,fillOpacity:.28});$('status').textContent='เลือกแปลงแล้ว — '+(p.deed_no||p['เลขโฉนด']||'ไม่มีเลขโฉนดในข้อมูล')});}}).addTo(map);
let points=[];let pointLayer=L.layerGroup().addTo(map),shape=null;function area(a){if(a.length<3)return 0;let R=6378137,s=0;for(let i=0;i<a.length;i++){let p=a[i],q=a[(i+1)%a.length];s+=(q.lng-p.lng)*Math.PI/180*(2+Math.sin(p.lat*Math.PI/180)+Math.sin(q.lat*Math.PI/180));}return Math.abs(s*R*R/2)}function draw(){pointLayer.clearLayers();points.forEach((p,i)=>L.marker(p,{draggable:true}).bindTooltip('จุด '+(i+1)).on('dragend',e=>{points[i]=e.target.getLatLng();draw()}).addTo(pointLayer));if(shape)map.removeLayer(shape);shape=null;if(points.length>=2)shape=L.polyline(points,{color:'#00ff9d',weight:3}).addTo(map);if(points.length>=3)shape=L.polygon(points,{color:'#00ff9d',weight:3,fillOpacity:.18}).addTo(map);let m=area(points),r=Math.floor(m/1600),rem=m-r*1600,g=Math.floor(rem/400),w=(rem-g*400)/4;$('n').textContent=points.length;$('m2').textContent=m.toFixed(2);$('rai').textContent=(m/1600).toFixed(4);$('thai').textContent=r+' ไร่ '+g+' งาน '+w.toFixed(2)+' ตร.ว.';$('status').textContent=points.length<3?'ปักหมุดอย่างน้อย 3 จุดเพื่อคำนวณพื้นที่':'คำนวณพื้นที่จากแนวหมุดแล้ว';}
$('gps').onclick=()=>{if(!navigator.geolocation){$('status').textContent='อุปกรณ์ไม่รองรับ GPS';return}navigator.geolocation.getCurrentPosition(p=>{map.setView([p.coords.latitude,p.coords.longitude],19);$('status').textContent='พบ GPS แล้ว — กดปักหมุดตามมุมแปลง'},e=>$('status').textContent='GPS ใช้ไม่ได้: '+e.message,{enableHighAccuracy:true,timeout:20000})};$('pin').onclick=()=>{let c=map.getCenter();points.push(L.latLng(c.lat,c.lng));draw()};$('undo').onclick=()=>{points.pop();draw()};$('clear').onclick=()=>{points=[];draw()};$('layers').onclick=()=>{if(map.hasLayer(parcelGroup))map.removeLayer(parcelGroup);else parcelGroup.addTo(map)};
if(CFG.deed){let found=[];parcelGroup.eachLayer(l=>{let p=l.feature.properties||{};let d=String(p.deed_no||p['เลขโฉนด']||p['เลขที่โฉนด']||'');let pr=String(p.province||p['จังหวัด']||'');let di=String(p.district||p['อำเภอ']||p['เขต']||'');if(d===String(CFG.deed)&&(!CFG.province||pr===CFG.province)&&(!CFG.district||di===CFG.district))found.push(l)});if(found.length){let fg=L.featureGroup(found);map.fitBounds(fg.getBounds().pad(.2));found[0].openPopup();$('status').textContent='พบแปลงจากเลขโฉนด '+CFG.deed+' จำนวน '+found.length+' แปลง'} }
setTimeout(()=>map.invalidateSize(),400);
</script></body></html>'''.replace('__CONFIG__',cfg)
    components.html(html,height=790,scrolling=False)

with compare_tab:
    st.subheader("3. เปรียบเทียบเนื้อที่โฉนดกับพื้นที่ GPS")
    st.write("กรอกเนื้อที่ตามเอกสาร หรือใช้ค่าที่อ่านได้จากข้อมูลแปลงใน parcels.geojson")
    a,b=st.columns(2)
    with a: deed_rai=st.number_input("เนื้อที่ตามโฉนด (ไร่ทศนิยม)",min_value=0.0,value=float(st.session_state.deed_area),step=0.01,format="%.4f")
    with b: gps_rai=st.number_input("พื้นที่จาก GPS/การวัด (ไร่ทศนิยม)",min_value=0.0,value=0.0,step=0.01,format="%.4f")
    diff=abs(deed_rai-gps_rai); diff_sqw=diff*400
    st.divider();x,y,z=st.columns(3)
    x.metric("เนื้อที่ตามโฉนด",f"{deed_rai:,.4f} ไร่")
    y.metric("พื้นที่จาก GPS",f"{gps_rai:,.4f} ไร่")
    z.metric("ผลต่าง",f"{diff_sqw:,.2f} ตร.วา")
    st.caption("ผลต่างแสดงเป็นค่าสัมบูรณ์ ไม่ได้ระบุว่าเอกสารหรือ GPS เป็นฝ่ายคลาดเคลื่อน")
    st.markdown("### 💰 คำนวณค่าบริการ")
    q1,q2=st.columns(2)
    with q1: plow_rate=st.number_input("ค่าไถ (บาท/ไร่)",min_value=0.0,value=250.0,step=10.0)
    with q2: till_rate=st.number_input("ค่าพรวน (บาท/ไร่)",min_value=0.0,value=350.0,step=10.0)
    basis=st.radio("คิดค่าบริการจากพื้นที่ใด",["พื้นที่จาก GPS","เนื้อที่ตามโฉนด"],horizontal=True)
    bill=gps_rai if basis=="พื้นที่จาก GPS" else deed_rai
    q1,q2,q3=st.columns(3);q1.metric("ค่าไถ",f"{bill*plow_rate:,.2f} บาท");q2.metric("ค่าพรวน",f"{bill*till_rate:,.2f} บาท");q3.metric("รวม",f"{bill*(plow_rate+till_rate):,.2f} บาท")
    st.info("หมายเหตุ: การวัดในแผนที่เป็นค่าประมาณจากพิกัด GPS/หมุดที่ผู้ใช้กำหนด ต้องตรวจสอบแนวเขตจริงก่อนใช้เป็นหลักฐานหรือคิดค่าบริการขั้นสุดท้าย")

with help_tab:
    st.subheader("📖 วิธีใช้งานและเตรียมฐานข้อมูล")
    st.markdown("""
**ค้นหาด้วยเลขโฉนด** — เลือกจังหวัด/อำเภอ กรอกเลขโฉนด แล้วกดค้นหา ระบบค้นในชุดข้อมูลแปลงที่ติดตั้งไว้

**ค้นหาโดยไม่ใช้เลขโฉนด** — เปิดแท็บแผนที่ ซูมไปยังพื้นที่ แตะรูปแปลงเพื่อดูข้อมูลและขอบเขต เปิด/ซ่อนชั้นแปลงได้

**วัดพื้นที่ GPS** — กด GPS อนุญาตตำแหน่ง เลื่อนแผนที่ให้จุดมุมแปลงอยู่กลางจอ แล้วกดปักหมุดให้ครบอย่างน้อย 3 จุด

**ไฟล์ฐานข้อมูลที่รองรับ:** วาง `parcels.geojson` ไว้โฟลเดอร์เดียวกับไฟล์ Python โดยใช้ GeoJSON FeatureCollection และใส่ properties เช่น `province`, `district`, `deed_no`, `area_rai` พร้อม geometry รูปแปลง Polygon/MultiPolygon

ตัวอย่าง properties: `{"province":"ขอนแก่น","district":"เมืองขอนแก่น","deed_no":"12345","area_rai":5.5}`

**ข้อจำกัดสำคัญ:** แอปนี้ยังไม่ได้เชื่อมต่อฐานข้อมูลสดของกรมที่ดิน การใช้งานข้อมูลจริงต้องได้รับชุดข้อมูล/API และสิทธิ์การเข้าถึงจากหน่วยงานก่อน ไม่ควรดึงหรือเดาขอบเขตจากภาพดาวเทียมเอง
""")

st.caption("MON101 GALAXY PARCEL • ข้อมูลขอบเขตเพื่อประกอบการตรวจสอบ ไม่ใช่หลักฐานรังวัดทางกฎหมาย")
