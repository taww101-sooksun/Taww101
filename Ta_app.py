import os, json, math, base64, mimetypes
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

APP_DIR = Path(__file__).resolve().parent
st.set_page_config(page_title="MON101 • GALAXY PARCEL", page_icon="🛰️", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
.stApp{background:radial-gradient(ellipse at 50% 0%,#102b55 0%,#071225 48%,#030711 100%);color:#f4f8ff}
[data-testid="stHeader"],[data-testid="stToolbar"],[data-testid="stDecoration"],[data-testid="stStatusWidget"],#MainMenu,footer{display:none!important}
.block-container{padding-top:.55rem;padding-bottom:1rem;max-width:1550px}
h1,h2,h3{color:#eaf8ff}
div[data-testid="stMetric"]{background:linear-gradient(145deg,#101f3b,#081323);border:1px solid #17618b;border-radius:14px;padding:12px;box-shadow:0 0 16px #00cfff18}
.stButton>button{border:1px solid #00cfff!important;background:linear-gradient(120deg,#09213b,#12375a)!important;color:#eafaff!important;border-radius:10px!important;font-weight:800!important;min-height:42px}
[data-testid="stTabs"] button{font-weight:800}
</style>""", unsafe_allow_html=True)

# ---------- Brand ----------
logo = APP_DIR / "logo1.jpg"
if logo.exists():
    logo_html = '<img src="data:image/jpeg;base64,' + base64.b64encode(logo.read_bytes()).decode() + '" style="max-width:280px;max-height:105px;object-fit:contain;filter:drop-shadow(0 0 14px #00cfff)">'
else:
    logo_html = '<div style="font-size:44px">🛰️</div>'
st.markdown(f'<div style="border:1px solid #168fbe;border-radius:20px;padding:13px;text-align:center;background:linear-gradient(120deg,#030817,#10294b,#160e2b);box-shadow:0 0 24px #00cfff33">{logo_html}<div style="color:#9beeff;letter-spacing:4px;font-weight:900">MON101 • GALAXY PARCEL</div><div style="color:#d7eaff">ระบบแผนที่ดาวเทียม • วัดพื้นที่ • คำนวณค่าบริการ</div></div>', unsafe_allow_html=True)
st.title("🏠 หน้าหลัก MON101 GALAXY PARCEL")
st.caption("ค้นหาแปลงที่ดิน • ระบุตำแหน่งปัจจุบัน • ปักหมุดและลากแก้ไข • ตรวจสอบข้อมูลพื้นที่ • ฟังเพลงต่อเนื่อง")

# ---------- Read optional parcel dataset ----------
geo_path = APP_DIR / "parcels.geojson"
geojson = {"type":"FeatureCollection", "features":[]}
data_warning = ""
if geo_path.exists():
    try:
        geojson = json.loads(geo_path.read_text(encoding="utf-8"))
        if geojson.get("type") != "FeatureCollection":
            raise ValueError("ต้องเป็น GeoJSON FeatureCollection")
    except Exception as exc:
        data_warning = f"อ่าน parcels.geojson ไม่สำเร็จ: {exc}"
else:
    data_warning = "ยังไม่มี parcels.geojson จึงยังไม่สามารถแสดงขอบเขตแปลงจากฐานข้อมูลภาครัฐได้"
features = geojson.get("features", []) if isinstance(geojson, dict) else []

def prop(feature, *names):
    properties = feature.get("properties", {}) or {}
    for name in names:
        value = properties.get(name)
        if value not in (None, ""):
            return str(value)
    return ""

provinces = sorted({prop(f,"province","จังหวัด") for f in features if prop(f,"province","จังหวัด")})

# ---------- Navigation ----------
page = st.tabs(["🏠 หน้าหลัก", "📐 วัดพื้นที่ / GPS", "🗂️ ตารางพื้นที่จากรัฐบาล", "🔎 ค้นหาเลขโฉนด", "🎵 เครื่องเล่นเพลง", "📖 วิธีการใช้งาน"])
home_tab, measure_tab, gov_tab, deed_tab, music_tab, help_tab = page

with home_tab:
    st.subheader("ยินดีต้อนรับสู่ MON101 GALAXY PARCEL")
    st.write("เลือกหัวข้อด้านบนเพื่อเริ่มใช้งาน สามารถเปิดแผนที่ดาวเทียม ระบุตำแหน่งปัจจุบัน วางหมุดตามมุมแปลง และเลื่อนหมุดเพื่อปรับแนวเขตได้")
    c1,c2,c3 = st.columns(3)
    c1.metric("ข้อมูลแปลงในชุดข้อมูล", f"{len(features):,} แปลง")
    c2.metric("ไฟล์ฐานข้อมูล", "พร้อมใช้งาน" if features else "ยังไม่เชื่อมต่อ")
    c3.metric("เพลงในโฟลเดอร์", f"{len([p for p in APP_DIR.iterdir() if p.is_file() and p.suffix.lower() in ['.mp3','.wav','.ogg','.m4a','.aac']]):,} เพลง")
    if data_warning: st.warning(data_warning)
    st.markdown("#### เมนูหลัก")
    st.markdown("- **วัดพื้นที่ / GPS** — เปิดแผนที่ดาวเทียม ระบุตำแหน่งปัจจุบัน วางหมุดตามมุมแปลง แตะบนแผนที่เพื่อเพิ่มหมุด และลากหมุดเพื่อแก้ไขตำแหน่ง\n- **ตารางพื้นที่จากรัฐบาล** — แสดงรายการแปลงที่อ่านได้จากชุดข้อมูล GeoJSON ที่ติดตั้ง\n- **ค้นหาเลขโฉนด** — ค้นหาจากจังหวัด อำเภอ และเลขโฉนดในชุดข้อมูลที่เชื่อมต่อ\n- **เครื่องเล่นเพลง** — เล่นเพลงจากโฟลเดอร์เดียวกับไฟล์ Python และเล่นเพลงถัดไปอัตโนมัติ")
    st.info("ข้อควรทราบ: แอปไม่สามารถเข้าถึงฐานข้อมูลกรมที่ดินแบบสดได้เอง ต้องนำชุดข้อมูล/API ที่ได้รับอนุญาตมาเชื่อมต่อก่อน")

with measure_tab:
    st.subheader("📐 วัดพื้นที่จากแผนที่ดาวเทียม")
    st.write("กด GPS เพื่อไปยังตำแหน่งปัจจุบัน จากนั้นแตะบนแผนที่เพื่อวางหมุดรอบแปลง หรือใช้ปุ่มเพิ่มหมุดกลางแผนที่ หมุดทุกจุดสามารถลากเพื่อแก้ไขตำแหน่งได้")
    map_cfg = {"geojson":geojson}
    cfg = json.dumps(map_cfg, ensure_ascii=False).replace("</", "<\\/")
    map_html = r'''<!doctype html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.css"><style>
html,body{margin:0;background:#061326;color:white;font-family:system-ui}#map{height:64vh;min-height:430px;width:100%;border-radius:12px}.bar{display:flex;gap:7px;flex-wrap:wrap;padding:8px;background:#07172b}.bar button{padding:10px;border-radius:9px;border:1px solid #00cfff;background:#0c2944;color:white;font-weight:800}.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:7px;padding:8px;background:#08182d}.box{padding:9px;border:1px solid #245477;border-radius:9px;background:#102440}.lab{font-size:12px;color:#9edcf4}.val{font-size:18px;font-weight:900}.status{grid-column:1/-1;color:#aeeaff;font-size:13px}@media(max-width:650px){#map{height:58vh;min-height:390px}.stats{grid-template-columns:repeat(2,1fr)}}
</style></head><body><div class="bar"><button id="gps">📍 ตำแหน่งปัจจุบัน</button><button id="add">➕ เพิ่มหมุดกลางแผนที่</button><button id="undo">↩ ลบหมุดล่าสุด</button><button id="clear">🗑 ล้างหมุดทั้งหมด</button><button id="parcel">แสดง/ซ่อนแปลงข้อมูล</button><button id="fit">ดูแปลงทั้งหมด</button></div><div id="map"></div><div class="stats"><div class="box"><div class="lab">จำนวนหมุด</div><div class="val" id="n">0</div></div><div class="box"><div class="lab">พื้นที่ ตารางเมตร</div><div class="val" id="m2">0.00</div></div><div class="box"><div class="lab">พื้นที่ ไร่</div><div class="val" id="rai">0.0000</div></div><div class="box"><div class="lab">หน่วยพื้นที่ไทย</div><div class="val" id="thai">0 ไร่ 0 งาน 0 ตร.ว.</div></div><div class="status" id="status">กำลังโหลดแผนที่ดาวเทียม...</div></div>
<script src="https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.js"></script><script>
const CFG=__CONFIG__, $=id=>document.getElementById(id);const map=L.map('map').setView([17.4138,102.7875],15);L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',{maxZoom:20,attribution:'Tiles © Esri'}).addTo(map);L.control.scale().addTo(map);
const parcels=L.geoJSON(CFG.geojson,{style:{color:'#00eaff',weight:2,fillColor:'#00bfff',fillOpacity:.12},onEachFeature:(f,l)=>{let p=f.properties||{};let rows=[['จังหวัด',p.province||p['จังหวัด']],['อำเภอ',p.district||p['อำเภอ']||p['เขต']],['เลขโฉนด',p.deed_no||p['เลขโฉนด']||p['เลขที่โฉนด']],['เนื้อที่',p.area_rai||p['เนื้อที่ไร่']||p.area]];l.bindPopup(rows.filter(x=>x[1]!=null).map(x=>'<b>'+x[0]+'</b>: '+x[1]).join('<br>')||'ไม่มีรายละเอียด');l.on('click',()=>{$('status').textContent='เลือกแปลงแล้ว สามารถตรวจสอบรายละเอียดในหน้าต่างข้อมูลได้'})}}).addTo(map);
let pts=[],markers=[],polygon=null,locationMarker=null;const layer=L.layerGroup().addTo(map);
function calcArea(a){if(a.length<3)return 0;let R=6378137,s=0;for(let i=0;i<a.length;i++){let p=a[i],q=a[(i+1)%a.length];s+=(q.lng-p.lng)*Math.PI/180*(2+Math.sin(p.lat*Math.PI/180)+Math.sin(q.lat*Math.PI/180));}return Math.abs(s*R*R/2)}
function redraw(){layer.clearLayers();markers=[];pts.forEach((p,i)=>{let m=L.marker(p,{draggable:true}).addTo(layer).bindTooltip('หมุด '+(i+1));m.on('dragend',e=>{pts[i]=e.target.getLatLng();redraw()});markers.push(m)});if(polygon)map.removeLayer(polygon);polygon=null;if(pts.length>=2)polygon=L.polyline(pts,{color:'#00ff9d',weight:3}).addTo(map);if(pts.length>=3)polygon=L.polygon(pts,{color:'#00ff9d',weight:3,fillColor:'#00ff9d',fillOpacity:.17}).addTo(map);let m2=calcArea(pts),rai=m2/1600,r=Math.floor(rai),ng=Math.floor((rai-r)*4),wa=((rai-r)*4-ng)*100;$('n').textContent=pts.length;$('m2').textContent=m2.toFixed(2);$('rai').textContent=rai.toFixed(4);$('thai').textContent=r+' ไร่ '+ng+' งาน '+wa.toFixed(2)+' ตร.ว.';$('status').textContent=pts.length<3?'แตะเพิ่มหมุดอย่างน้อย 3 จุดเพื่อคำนวณพื้นที่':'คำนวณพื้นที่แล้ว • ลากหมุดเพื่อปรับแนวเขตได้'}
map.on('click',e=>{pts.push(e.latlng);redraw()});$('gps').onclick=()=>{if(!navigator.geolocation){$('status').textContent='อุปกรณ์ไม่รองรับ GPS';return} $('status').textContent='กำลังค้นหาตำแหน่งปัจจุบัน...';navigator.geolocation.getCurrentPosition(p=>{let ll=[p.coords.latitude,p.coords.longitude];map.setView(ll,19);if(locationMarker)map.removeLayer(locationMarker);locationMarker=L.marker(ll).addTo(map).bindPopup('ตำแหน่งปัจจุบัน • ค่าความแม่นยำประมาณ '+Math.round(p.coords.accuracy)+' เมตร').openPopup();$('status').textContent='พบตำแหน่งปัจจุบันแล้ว แตะรอบแปลงเพื่อวางหมุด'},e=>$('status').textContent='ไม่สามารถอ่าน GPS: '+e.message,{enableHighAccuracy:true,timeout:20000,maximumAge:0})};$('add').onclick=()=>{pts.push(map.getCenter());redraw()};$('undo').onclick=()=>{pts.pop();redraw()};$('clear').onclick=()=>{pts=[];redraw()};$('parcel').onclick=()=>map.hasLayer(parcels)?map.removeLayer(parcels):parcels.addTo(map);$('fit').onclick=()=>{if(parcels.getLayers().length)map.fitBounds(parcels.getBounds().pad(.1));else $('status').textContent='ยังไม่มีข้อมูลแปลงให้แสดง'};setTimeout(()=>map.invalidateSize(),350);
</script></body></html>'''.replace('__CONFIG__', cfg)
    components.html(map_html, height=760, scrolling=False)
    st.caption("หมายเหตุ: อนุญาตตำแหน่ง (Location) และเปิดผ่าน HTTPS เพื่อให้ GPS ทำงานได้ดี การคำนวณพื้นที่เป็นค่าประมาณจากหมุดบนแผนที่")

with gov_tab:
    st.subheader("🗂️ ตารางพื้นที่จากข้อมูลภาครัฐ")
    st.write("หน้านี้แสดงข้อมูลจากไฟล์แปลงที่นำมาเชื่อมต่อกับแอป โดยรองรับ GeoJSON ชื่อ parcels.geojson")
    if features:
        rows=[]
        for i,f in enumerate(features,1):
            rows.append({"ลำดับ":i,"จังหวัด":prop(f,"province","จังหวัด"),"อำเภอ":prop(f,"district","อำเภอ","เขต"),"เลขโฉนด":prop(f,"deed_no","เลขโฉนด","เลขที่โฉนด"),"เนื้อที่ (ไร่)":prop(f,"area_rai","เนื้อที่ไร่","area")})
        import pandas as pd
        df=pd.DataFrame(rows)
        q=st.text_input("ค้นหาในตาราง (จังหวัด / อำเภอ / เลขโฉนด)",key="gov_filter")
        if q:
            df=df[df.astype(str).apply(lambda col:col.str.contains(q,case=False,na=False)).any(axis=1)]
        st.dataframe(df,use_container_width=True,hide_index=True)
        st.download_button("⬇️ ดาวน์โหลดตาราง CSV",df.to_csv(index=False).encode("utf-8-sig"),file_name="MON101_parcel_table.csv",mime="text/csv",use_container_width=True)
    else:
        st.warning("ยังไม่มีข้อมูลแปลงจากหน่วยงานภาครัฐในระบบ กรุณานำเข้าไฟล์ parcels.geojson ที่ได้รับอนุญาตก่อน")
        st.info("แอปไม่ได้สร้างหรือคาดเดาขอบเขตแปลงจากภาพดาวเทียม และไม่ได้เชื่อมต่อฐานข้อมูลกรมที่ดินแบบสดโดยอัตโนมัติ")

with deed_tab:
    st.subheader("🔎 ค้นหาแปลงด้วยเลขโฉนด")
    c1,c2,c3=st.columns(3)
    province=c1.selectbox("จังหวัด",[""]+provinces,format_func=lambda x:x or "เลือกจังหวัด")
    districts=sorted({prop(f,"district","อำเภอ","เขต") for f in features if (not province or prop(f,"province","จังหวัด")==province) and prop(f,"district","อำเภอ","เขต")})
    district=c2.selectbox("อำเภอ/เขต",[""]+districts,format_func=lambda x:x or "เลือกอำเภอ/เขต")
    deed=c3.text_input("เลขที่โฉนด",placeholder="กรอกเลขโฉนด")
    if st.button("🔍 ค้นหาแปลง",use_container_width=True):
        if not deed.strip(): st.warning("กรุณากรอกเลขที่โฉนด")
        elif not features: st.error("ยังไม่มีฐานข้อมูลแปลงที่เชื่อมต่อ")
        else:
            found=[f for f in features if prop(f,"deed_no","เลขโฉนด","เลขที่โฉนด").strip()==deed.strip() and (not province or prop(f,"province","จังหวัด")==province) and (not district or prop(f,"district","อำเภอ","เขต")==district)]
            if found:
                st.success(f"พบแปลง {len(found)} รายการ")
                for i,f in enumerate(found,1): st.write(f"{i}. {prop(f,'province','จังหวัด')} / {prop(f,'district','อำเภอ','เขต')} • โฉนด {prop(f,'deed_no','เลขโฉนด','เลขที่โฉนด')} • เนื้อที่ {prop(f,'area_rai','เนื้อที่ไร่','area') or 'ไม่ระบุ'} ไร่")
            else: st.error("ไม่พบเลขโฉนดในชุดข้อมูลที่ติดตั้ง")

with music_tab:
    st.subheader("🎵 เครื่องเล่นเพลงต่อเนื่องอัตโนมัติ")
    audio_files=sorted([p for p in APP_DIR.iterdir() if p.is_file() and p.suffix.lower() in {'.mp3','.wav','.ogg','.m4a','.aac'}])
    if audio_files:
        tracks=[]
        for p in audio_files:
            mime=mimetypes.guess_type(p.name)[0] or 'audio/mpeg'
            tracks.append({"name":p.stem,"src":"data:"+mime+";base64,"+base64.b64encode(p.read_bytes()).decode()})
        music_json=json.dumps(tracks,ensure_ascii=False).replace('</','<\\/')
        player=r'''<!doctype html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>body{margin:0;background:linear-gradient(120deg,#071326,#102c50,#170e35);color:#eafaff;font-family:system-ui}.wrap{border:1px solid #168fbe;border-radius:15px;padding:15px;box-shadow:0 0 20px #00cfff22}.title{font-size:20px;font-weight:900;color:#9beeff}.now{padding:12px;background:#061326;border:1px solid #245477;border-radius:10px;margin:10px 0}.controls{display:flex;gap:8px;flex-wrap:wrap}.controls button{background:#0c2944;color:white;border:1px solid #00cfff;border-radius:9px;padding:10px 15px;font-weight:800}audio{width:100%;margin:8px 0}.list{max-height:220px;overflow:auto;margin-top:10px}.track{padding:8px;border-bottom:1px solid #23445f;cursor:pointer}.track.active{color:#00f0ff;background:#12304b;border-radius:7px}</style></head><body><div class="wrap"><div class="title">🎧 MON101 MUSIC PLAYER</div><div class="now" id="now">พร้อมเล่นเพลง</div><audio id="audio" controls></audio><div class="controls"><button id="prev">⏮ ก่อนหน้า</button><button id="play">▶ เล่นเพลง</button><button id="next">ถัดไป ⏭</button><button id="shuffle">🔀 สุ่ม: ปิด</button></div><div class="list" id="list"></div><div style="color:#9edcf4;font-size:12px;margin-top:8px">เมื่อเพลงจบ ระบบจะเล่นเพลงถัดไปอัตโนมัติ • ต้องกดเล่นครั้งแรกเองตามข้อจำกัดการเล่นเสียงของเบราว์เซอร์</div></div><script>const tracks=__TRACKS__,a=document.getElementById('audio'),now=document.getElementById('now'),list=document.getElementById('list');let idx=0,shuffle=false;function render(){list.innerHTML='';tracks.forEach((t,i)=>{let d=document.createElement('div');d.className='track'+(i===idx?' active':'');d.textContent=(i+1)+'. '+t.name;d.onclick=()=>load(i,true);list.appendChild(d)})}function load(i,autoplay){idx=(i+tracks.length)%tracks.length;a.src=tracks[idx].src;now.textContent='กำลังเลือก: '+tracks[idx].name;render();if(autoplay)a.play().catch(()=>now.textContent='กดปุ่มเล่นเพื่อเริ่ม: '+tracks[idx].name)}function next(){load(shuffle?Math.floor(Math.random()*tracks.length):idx+1,true)}a.addEventListener('ended',next);document.getElementById('prev').onclick=()=>load(idx-1,true);document.getElementById('next').onclick=next;document.getElementById('play').onclick=()=>a.paused?a.play():a.pause();document.getElementById('shuffle').onclick=e=>{shuffle=!shuffle;e.target.textContent='🔀 สุ่ม: '+(shuffle?'เปิด':'ปิด')};load(0,false);</script></body></html>'''.replace('__TRACKS__',music_json)
        components.html(player,height=440,scrolling=False)
        st.caption(f"พบไฟล์เพลง {len(audio_files)} เพลงในโฟลเดอร์เดียวกับไฟล์แอป")
    else:
        st.info("นำไฟล์ .mp3 / .wav / .ogg / .m4a / .aac มาวางในโฟลเดอร์เดียวกับ MON101_GALAXY_PARCEL.py แล้วเพลงจะแสดงที่นี่")

with help_tab:
    st.subheader("📖 วิธีการใช้งานแอป")
    st.markdown("""
1. **หน้าหลัก** — เลือกหัวข้อจากแถบเมนูด้านบน
2. **วัดพื้นที่ / GPS** — กดปุ่มตำแหน่งปัจจุบันและอนุญาตให้เบราว์เซอร์ใช้ตำแหน่ง จากนั้นแตะรอบขอบแปลงเพื่อสร้างหมุด
3. **แก้ไขหมุด** — แตะค้าง/ลากหมุดบนแผนที่เพื่อเลื่อนให้ตรงกับมุมแปลง พื้นที่จะคำนวณใหม่อัตโนมัติ ต้องมีอย่างน้อย 3 หมุด
4. **ลบหมุด** — ใช้ปุ่มลบหมุดล่าสุดหรือล้างหมุดทั้งหมดเพื่อเริ่มวัดใหม่
5. **ตารางพื้นที่จากรัฐบาล** — นำไฟล์ `parcels.geojson` ที่ได้รับอนุญาตมาไว้ในโฟลเดอร์เดียวกับไฟล์แอป ตารางจะแสดงข้อมูลที่มีอยู่ในไฟล์
6. **ค้นหาเลขโฉนด** — เลือกจังหวัด อำเภอ และกรอกเลขโฉนดเพื่อค้นหาในชุดข้อมูลที่ติดตั้ง
7. **เครื่องเล่นเพลง** — วางไฟล์เพลงไว้ในโฟลเดอร์เดียวกับไฟล์แอป กดเล่นครั้งแรกหนึ่งครั้ง หลังจากนั้นเพลงจะเล่นต่อเนื่องอัตโนมัติ

**รูปแบบข้อมูลแปลง:** GeoJSON FeatureCollection โดยแต่ละ Feature ควรมี geometry เป็น Polygon หรือ MultiPolygon และ properties เช่น `province`, `district`, `deed_no`, `area_rai`

**ข้อจำกัด:** ขณะนี้ระบบอ่านข้อมูลจากไฟล์ GeoJSON ที่ผู้ใช้จัดเตรียมเท่านั้น ยังไม่ได้เชื่อมต่อ API สดของกรมที่ดิน ต้องขอสิทธิ์และข้อมูลจากหน่วยงานก่อนนำมาใช้จริง ขอบเขตที่แสดงใช้ประกอบการตรวจสอบ ไม่ใช่หลักฐานรังวัดทางกฎหมาย
""")

st.divider()
st.caption("MON101 GALAXY PARCEL • แผนที่ดาวเทียมและการวัดพื้นที่เพื่อการสำรวจเบื้องต้น • ตรวจสอบแนวเขตกับหน่วยงานที่เกี่ยวข้องก่อนใช้อ้างอิงทางกฎหมาย")
    
