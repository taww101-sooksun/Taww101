ได้เลยครับ ผมจัดโค้ดใหม่ให้เป็นฉบับเต็ม โดยใช้ชื่อไฟล์เดิม Ta_app.py และออกแบบตามที่เราตกลงกันทั้งหมดครับ
เวอร์ชันนี้มี 6 เมนู แยกการทำงานชัดเจน เน้นแผนที่ดาวเทียม การปักหมุดแก้ไขตำแหน่ง และหน้าสำหรับให้ลูกค้าดูเส้นแบ่งแปลงครับ
1. โค้ดหลัก Ta_app.py
ให้ลบโค้ดเก่าใน Ta_app.py แล้ววางโค้ดชุดนี้แทนทั้งหมดครับ
# ============================================================
# MON101 GALAXY LAND APP
# Satellite Map | Land Measurement | Music Player
# ============================================================

import streamlit as st
import streamlit.components.v1 as components
import folium
from folium.plugins import Draw, Fullscreen, MousePosition
from streamlit_folium import st_folium

from pathlib import Path
from datetime import datetime
import json
import base64
import mimetypes
import math
import html

from pyproj import Geod


# ============================================================
# 1. CONFIGURATION
# ============================================================

APP_DIR = Path(__file__).resolve().parent

LOGO_FILE = APP_DIR / "logo1.jpg"
PARCEL_FILE = APP_DIR / "parcels.geojson"

GEOD = Geod(ellps="WGS84")

st.set_page_config(
    page_title="MON101 GALAXY",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ============================================================
# 2. SESSION STATE
# ============================================================

if "menu" not in st.session_state:
    st.session_state.menu = "หน้าหลัก"

if "drawings" not in st.session_state:
    st.session_state.drawings = []

if "map_center" not in st.session_state:
    st.session_state.map_center = [13.7563, 100.5018]

if "map_zoom" not in st.session_state:
    st.session_state.map_zoom = 17

if "selected_song" not in st.session_state:
    st.session_state.selected_song = 0


# ============================================================
# 3. DESIGN
# ============================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Prompt:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Prompt', sans-serif;
}

.stApp {
    background:
        radial-gradient(circle at 20% 10%, #102d55 0%, transparent 35%),
        radial-gradient(circle at 90% 80%, #25104b 0%, transparent 35%),
        #050914;
    color: white;
}

header[data-testid="stHeader"] {
    background: transparent;
}

footer {
    visibility: hidden;
}

#MainMenu {
    visibility: hidden;
}

.block-container {
    padding-top: 1rem;
    padding-bottom: 1rem;
    max-width: 1500px;
}

h1, h2, h3 {
    color: #eaf7ff;
}

.galaxy-title {
    text-align: center;
    font-size: clamp(25px, 5vw, 48px);
    font-weight: 800;
    letter-spacing: 3px;
    background: linear-gradient(
        90deg,
        #00eaff,
        #ffffff,
        #b56cff,
        #ffd700
    );
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-shadow: 0 0 20px #00bfff66;
}

.galaxy-subtitle {
    text-align: center;
    color: #9bc9e9;
    letter-spacing: 3px;
    font-size: 12px;
}

.card {
    background: linear-gradient(
        145deg,
        rgba(15, 35, 65, .95),
        rgba(10, 12, 30, .95)
    );
    border: 1px solid #1d8dce;
    border-radius: 16px;
    padding: 18px;
    box-shadow: 0 0 18px #007bff22;
    margin-bottom: 12px;
}

.menu-card {
    background: linear-gradient(135deg, #102d50, #11132c);
    border: 1px solid #168bca;
    border-radius: 15px;
    padding: 15px;
    text-align: center;
    min-height: 90px;
}

.menu-card b {
    color: #62eaff;
    font-size: 16px;
}

.small-note {
    color: #9bbbd2;
    font-size: 12px;
}

div.stButton > button {
    background: linear-gradient(90deg, #006dba, #6534a5);
    color: white;
    border: 1px solid #39d9ff;
    border-radius: 12px;
    font-weight: 600;
    min-height: 42px;
    width: 100%;
}

div.stButton > button:hover {
    border-color: #ffffff;
    box-shadow: 0 0 15px #00d9ff;
    color: white;
}

[data-testid="stMetric"] {
    background: #101d34;
    border: 1px solid #147fba;
    border-radius: 12px;
    padding: 12px;
}

[data-testid="stMetricValue"] {
    color: #4deaff;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# 4. COMMON FUNCTIONS
# ============================================================

def header():
    st.markdown(
        '<div class="galaxy-title">MON101 GALAXY</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="galaxy-subtitle">'
        'SATELLITE • LAND MEASUREMENT • GALAXY MUSIC'
        '</div>',
        unsafe_allow_html=True
    )


def change_menu(name):
    st.session_state.menu = name


def get_songs():
    extensions = [
        ".mp3", ".wav", ".ogg",
        ".m4a", ".aac", ".flac"
    ]

    songs = []

    for file in APP_DIR.iterdir():
        if file.is_file() and file.suffix.lower() in extensions:
            songs.append(file)

    return sorted(songs, key=lambda x: x.name.lower())


def read_logo():
    if LOGO_FILE.exists():
        mime = mimetypes.guess_type(str(LOGO_FILE))[0] or "image/jpeg"

        data = base64.b64encode(
            LOGO_FILE.read_bytes()
        ).decode("utf-8")

        return f"data:{mime};base64,{data}"

    return None


# ============================================================
# 5. LOGO + MUSIC PLAYER
# ============================================================

def galaxy_player():

    songs = get_songs()
    logo = read_logo()

    song_data = []

    for song in songs:
        mime = mimetypes.guess_type(str(song))[0] or "audio/mpeg"

        encoded = base64.b64encode(
            song.read_bytes()
        ).decode("utf-8")

        song_data.append({
            "name": song.name,
            "src": f"data:{mime};base64,{encoded}"
        })

    songs_json = json.dumps(song_data, ensure_ascii=False)

    logo_html = (
        f'<img src="{logo}" class="logo">'
        if logo else
        '<div class="logo-text">MON101</div>'
    )

    player_html = """
    <html>
    <head>
    <style>

    body {
        margin: 0;
        padding: 10px;
        background: transparent;
        color: white;
        font-family: Arial, sans-serif;
    }

    .player {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 18px;
        flex-wrap: wrap;
        background: linear-gradient(135deg,#08172e,#201044);
        border: 1px solid #00cfff;
        border-radius: 18px;
        padding: 15px;
        box-shadow: 0 0 20px #00aaff55;
    }

    .logo {
        width: 85px;
        height: 85px;
        object-fit: contain;
        border-radius: 50%;
        animation: spin 12s linear infinite,
                   glow 2s ease-in-out infinite alternate;
    }

    .logo-text {
        width: 85px;
        height: 85px;
        border-radius: 50%;
        display: grid;
        place-items: center;
        background: #101f50;
        color: #00eaff;
        font-weight: bold;
        border: 2px solid #00eaff;
        animation: glow 2s infinite alternate;
    }

    @keyframes spin {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }

    @keyframes glow {
        from { box-shadow: 0 0 8px #00eaff; }
        to { box-shadow: 0 0 25px #b04cff; }
    }

    .controls {
        flex: 1;
        min-width: 200px;
    }

    .song-name {
        color: #55eaff;
        font-size: 14px;
        margin-bottom: 10px;
        overflow-wrap: anywhere;
    }

    button {
        background: linear-gradient(90deg,#007bc5,#7137ad);
        color: white;
        border: 1px solid #36dfff;
        border-radius: 10px;
        padding: 9px 16px;
        margin: 3px;
        cursor: pointer;
    }

    select {
        background: #101e3d;
        color: white;
        padding: 8px;
        border: 1px solid #00cfff;
        border-radius: 8px;
        max-width: 100%;
    }

    audio {
        width: 100%;
        margin-top: 8px;
    }

    </style>
    </head>

    <body>

    <div class="player">

        LOGO_PLACEHOLDER

        <div class="controls">

            <div class="song-name" id="songName">
                MON101 GALAXY MUSIC
            </div>

            <select id="playlist" onchange="selectSong()">
            </select>

            <div>
                <button onclick="previousSong()">⏮ ก่อนหน้า</button>
                <button onclick="togglePlay()" id="playButton">▶ เล่น</button>
                <button onclick="nextSong()">ถัดไป ⏭</button>
            </div>

            <audio id="audio" controls></audio>

        </div>
    </div>

    <script>

    const songs = SONGS_PLACEHOLDER;

    let current = 0;

    const audio = document.getElementById("audio");
    const playlist = document.getElementById("playlist");
    const songName = document.getElementById("songName");
    const playButton = document.getElementById("playButton");

    function init() {

        songs.forEach((song, index) => {
            let option = document.createElement("option");
            option.value = index;
            option.textContent = song.name;
            playlist.appendChild(option);
        });

        if (songs.length > 0) {
            loadSong(0, false);
        } else {
            songName.textContent = "ยังไม่พบไฟล์เพลงในโฟลเดอร์";
        }
    }

    function loadSong(index, autoplay) {

        if (!songs.length) return;

        current = (index + songs.length) % songs.length;

        audio.src = songs[current].src;

        playlist.value = current;
        songName.textContent = songs[current].name;

        if (autoplay) {
            audio.play().then(() => {
                playButton.textContent = "⏸ หยุด";
            }).catch(() => {
                playButton.textContent = "▶ เล่น";
            });
        }
    }

    function selectSong() {
        loadSong(Number(playlist.value), true);
    }

    function nextSong() {
        loadSong(current + 1, true);
    }

    function previousSong() {
        loadSong(current - 1, true);
    }

    function togglePlay() {

        if (!songs.length) return;

        if (audio.paused) {
            audio.play().then(() => {
                playButton.textContent = "⏸ หยุด";
            }).catch(() => {
                playButton.textContent = "▶ เล่น";
            });
        } else {
            audio.pause();
            playButton.textContent = "▶ เล่น";
        }
    }

    audio.addEventListener("ended", nextSong);

    audio.addEventListener("play", () => {
        playButton.textContent = "⏸ หยุด";
    });

    audio.addEventListener("pause", () => {
        playButton.textContent = "▶ เล่น";
    });

    init();

    </script>
    </body>
    </html>
    """

    player_html = player_html.replace(
        "LOGO_PLACEHOLDER",
        logo_html
    )

    player_html = player_html.replace(
        "SONGS_PLACEHOLDER",
        songs_json
    )

    components.html(
        player_html,
        height=155,
        scrolling=False
    )


# ============================================================
# 6. SATELLITE MAP
# ============================================================

def create_map(center=None, zoom=17, draw_mode=False):

    if center is None:
        center = st.session_state.map_center

    m = folium.Map(
        location=center,
        zoom_start=zoom,
        control_scale=True,
        tiles=None,
        prefer_canvas=True
    )

    # Satellite layer
    folium.TileLayer(
        tiles=(
            "https://server.arcgisonline.com/"
            "ArcGIS/rest/services/World_Imagery/"
            "MapServer/tile/{z}/{y}/{x}"
        ),
        attr="Esri World Imagery",
        name="ภาพดาวเทียม",
        overlay=False,
        control=True
    ).add_to(m)

    # Street map
    folium.TileLayer(
        "OpenStreetMap",
        name="แผนที่ถนน",
        overlay=False,
        control=True
    ).add_to(m)

    Fullscreen(
        position="topleft"
    ).add_to(m)

    MousePosition(
        position="bottomleft",
        separator=" | ",
        prefix="พิกัด:"
    ).add_to(m)

    if draw_mode:

        Draw(
            export=False,
            position="topleft",
            draw_options={
                "polyline": True,
                "polygon": True,
                "rectangle": True,
                "circle": False,
                "circlemarker": False,
                "marker": True
            },
            edit_options={
                "edit": True,
                "remove": True
            }
        ).add_to(m)

    folium.LayerControl(
        collapsed=True
    ).add_to(m)

    return m


# ============================================================
# 7. LOAD PARCEL BOUNDARIES
# ============================================================

def load_parcels():

    if not PARCEL_FILE.exists():
        return None

    try:
        with open(PARCEL_FILE, "r", encoding="utf-8") as f:
            return json.load(f)

    except Exception:
        return None


def add_parcel_lines(m):

    data = load_parcels()

    if not data:
        return False

    def clean_feature(feature):

        # ไม่แสดงข้อมูลเจ้าของหรือเลขเอกสาร
        feature["properties"] = {}

        return feature

    try:
        features = data.get("features", [])

        safe_features = []

        for feature in features:

            if feature.get("geometry"):
                safe_features.append(
                    clean_feature(dict(feature))
                )

        folium.GeoJson(
            {
                "type": "FeatureCollection",
                "features": safe_features
            },
            name="เส้นแบ่งแปลงที่ดิน",
            style_function=lambda x: {
                "color": "#00eaff",
                "weight": 2,
                "opacity": 0.9,
                "fill": False
            },
            highlight_function=lambda x: {
                "color": "#ffff00",
                "weight": 4,
                "opacity": 1
            },
            tooltip=None
        ).add_to(m)

        return True

    except Exception:
        return False


# ============================================================
# 8. AREA CALCULATION
# ============================================================

def ring_area(ring):

    if not ring or len(ring) < 4:
        return 0

    lons = [point[0] for point in ring]
    lats = [point[1] for point in ring]

    area, _ = GEOD.polygon_area_perimeter(
        lons,
        lats
    )

    return abs(area)


def polygon_area(coordinates):

    if not coordinates:
        return 0

    outer = ring_area(coordinates[0])

    holes = sum(
        ring_area(ring)
        for ring in coordinates[1:]
    )

    return max(0, outer - holes)


def geometry_area(geometry):

    if not geometry:
        return 0

    geom_type = geometry.get("type")
    coords = geometry.get("coordinates", [])

    if geom_type == "Polygon":
        return polygon_area(coords)

    if geom_type == "MultiPolygon":
        return sum(
            polygon_area(poly)
            for poly in coords
        )

    return 0


def get_total_area(drawings):

    total = 0

    for feature in drawings:

        if not isinstance(feature, dict):
            continue

        geometry = feature.get("geometry")

        if geometry:
            total += geometry_area(geometry)

    return total


def area_to_units(area):

    rai = int(area // 1600)
    remaining = area - rai * 1600

    ngan = int(remaining // 400)
    remaining -= ngan * 400

    square_wa = remaining / 4

    return rai, ngan, square_wa


def display_area(area):

    rai, ngan, square_wa = area_to_units(area)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("พื้นที่ทั้งหมด", f"{area:,.2f} ตร.ม.")
    c2.metric("ไร่", f"{rai:,}")
    c3.metric("งาน", f"{ngan:,}")
    c4.metric("ตารางวา", f"{square_wa:,.2f}")


# ============================================================
# 9. HOME PAGE
# ============================================================

def page_home():

    header()

    st.write("")

    galaxy_player()

    st.write("")

    st.markdown("### 🌌 GALAXY CONTROL CENTER")

    menu_items = [
        ("🛰️", "วัดพื้นที่แปลง"),
        ("🗺️", "แผนที่เส้นแบ่งเขต"),
        ("📜", "ค้นหาแปลง"),
        ("🎵", "เครื่องเล่นเพลง"),
        ("💰", "คำนวณค่าบริการ"),
        ("📖", "คู่มือการใช้งาน")
    ]

    cols = st.columns(2)

    for index, (icon, name) in enumerate(menu_items):

        with cols[index % 2]:

            st.markdown(
                f"""
                <div class="menu-card">
                    <div style="font-size:28px">{icon}</div>
                    <b>{name}</b>
                </div>
                """,
                unsafe_allow_html=True
            )

            if st.button(
                f"เปิด {name}",
                key=f"home_{index}"
            ):
                st.session_state.menu = name
                st.rerun()


# ============================================================
# 10. MEASUREMENT PAGE
# ============================================================

def page_measure():

    st.markdown("## 🛰️ วัดพื้นที่แปลง")

    st.caption(
        "แตะเครื่องมือบนแผนที่เพื่อเพิ่มหมุด วาดแนวเขต "
        "หรือแก้ไขตำแหน่งที่วาดไว้"
    )

    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:

        location_text = st.text_input(
            "ค้นหาพิกัดด้วยตัวเลข",
            placeholder="เช่น 13.7563, 100.5018"
        )

    with col2:

        zoom = st.selectbox(
            "ระดับซูม",
            [15, 16, 17, 18, 19, 20],
            index=2
        )

    with col3:

        if st.button("ล้างหมุดและเส้นทั้งหมด"):
            st.session_state.drawings = []
            st.rerun()

    center = st.session_state.map_center

    if location_text:

        try:
            lat, lon = map(
                float,
                location_text.split(",")
            )

            if -90 <= lat <= 90 and -180 <= lon <= 180:
                center = [lat, lon]
                st.session_state.map_center = center

        except Exception:
            st.warning("กรุณากรอกพิกัดในรูปแบบ ละติจูด, ลองจิจูด")

    m = create_map(
        center=center,
        zoom=zoom,
        draw_mode=True
    )

    # แสดงงานวาดที่บันทึกไว้ก่อนหน้า
    if st.session_state.drawings:

        folium.GeoJson(
            {
                "type": "FeatureCollection",
                "features": st.session_state.drawings
            },
            name="งานวัดพื้นที่",
            style_function=lambda x: {
                "color": "#ffcc00",
                "weight": 4,
                "fillColor": "#00cfff",
                "fillOpacity": 0.15
            },
            marker=folium.CircleMarker(
                radius=7,
                color="#ffcc00",
                fill=True,
                fill_opacity=1
            )
        ).add_to(m)

    map_data = st_folium(
        m,
        height=630,
        use_container_width=True,
        returned_objects=[
            "all_drawings",
            "last_active_drawing",
            "last_clicked",
            "center",
            "zoom"
        ],
        key="measure_map"
    )

    if map_data:

        center_data = map_data.get("center")

        if center_data:
            try:
                st.session_state.map_center = [
                    center_data["lat"],
                    center_data["lng"]
                ]
            except Exception:
                pass

        if map_data.get("zoom"):
            st.session_state.map_zoom = map_data["zoom"]

        new_drawings = map_data.get("all_drawings")

        if new_drawings is not None:

            if isinstance(new_drawings, dict):
                features = new_drawings.get("features", [])

                if features:
                    st.session_state.drawings = features

        active = map_data.get("last_active_drawing")

        if active and isinstance(active, dict):

            geometry = active.get("geometry")

            if geometry and geometry.get("type") in [
                "Polygon", "MultiPolygon"
            ]:

                current = st.session_state.drawings

                if not current:
                    st.session_state.drawings = [active]

    st.write("")

    st.markdown("### 📐 ผลการวัดพื้นที่")

    area = get_total_area(
        st.session_state.drawings
    )

    display_area(area)

    st.caption(
        "หมายเหตุ: พื้นที่คำนวณจากรูปหลายเหลี่ยมที่วาดบนแผนที่ "
        "ควรตรวจสอบหมุดและแนวเขตก่อนนำไปใช้จริง"
    )


# ============================================================
# 11. PARCEL MAP PAGE
# ============================================================

def page_parcel_map():

    st.markdown("## 🗺️ แผนที่เส้นแบ่งเขตที่ดิน")

    st.caption(
        "แสดงแนวเส้นแบ่งแปลงโดยไม่แสดงชื่อเจ้าของ "
        "และไม่แสดงเลขโฉนด"
    )

    c1, c2 = st.columns([2, 1])

    with c1:
        zoom = st.select_slider(
            "ระดับความใกล้ของแผนที่",
            options=[12, 13, 14, 15, 16, 17, 18, 19, 20],
            value=17
        )

    with c2:
        st.info("เปิดชั้นข้อมูลเส้นแบ่งแปลง")

    m = create_map(
        center=st.session_state.map_center,
        zoom=zoom,
        draw_mode=False
    )

    found = add_parcel_lines(m)

    map_data = st_folium(
        m,
        height=680,
        use_container_width=True,
        returned_objects=[
            "last_clicked",
            "center",
            "zoom"
        ],
        key="parcel_map"
    )

    if map_data:

        if map_data.get("last_clicked"):

            point = map_data["last_clicked"]

            st.markdown("### 📍 ตำแหน่งที่เลือก")

            st.write(
                f"ละติจูด: {point['lat']:.7f}"
            )

            st.write(
                f"ลองจิจูด: {point['lng']:.7f}"
            )

    if found:

        st.success(
            "กำลังแสดงข้อมูลเส้นแบ่งแปลงจาก parcels.geojson"
        )

    else:

        st.warning(
            "ยังไม่มีไฟล์ข้อมูลเส้นแบ่งแปลง "
            "กรุณาเตรียม parcels.geojson ที่ได้รับอนุญาต "
            "แล้วนำมาใส่ในโฟลเดอร์เดียวกับ Ta_app.py"
        )

    st.caption(
        "แผนที่นี้ใช้เพื่อดูแนวแบ่งแปลงเบื้องต้น "
        "ไม่ใช่เอกสารยืนยันกรรมสิทธิ์หรือแนวเขตทางกฎหมาย"
    )


# ============================================================
# 12. PARCEL SEARCH PAGE
# ============================================================

def page_search():

    st.markdown("## 📜 ค้นหาแปลง")

    st.info(
        "หน้านี้ใช้ค้นหาตำแหน่งบนแผนที่ "
        "โดยไม่จำเป็นต้องกรอกเลขโฉนด"
    )

    lat = st.number_input(
        "ละติจูด",
        value=13.7563000,
        format="%.7f"
    )

    lon = st.number_input(
        "ลองจิจูด",
        value=100.5018000,
        format="%.7f"
    )

    if st.button("แสดงตำแหน่งบนแผนที่"):

        st.session_state.map_center = [
            lat,
            lon
        ]

        st.session_state.menu = "แผนที่เส้นแบ่งเขต"
        st.rerun()

    st.markdown("---")

    st.caption(
        "การค้นหาแนวเขตแปลงจริงจำเป็นต้องมีข้อมูลรูปแปลง "
        "ที่ได้รับอนุญาตให้ใช้งาน"
    )


# ============================================================
# 13. MUSIC PAGE
# ============================================================

def page_music():

    st.markdown("## 🎵 MON101 GALAXY MUSIC")

    galaxy_player()

    songs = get_songs()

    st.markdown("### 🎧 รายชื่อเพลง")

    if songs:

        for index, song in enumerate(songs, 1):

            st.markdown(
                f"""
                <div class="card">
                    🎵 {index}. {html.escape(song.name)}
                </div>
                """,
                unsafe_allow_html=True
            )

    else:

        st.warning(
            "ยังไม่พบไฟล์เพลง กรุณาใส่ไฟล์ MP3 หรือ WAV "
            "ในโฟลเดอร์เดียวกับ Ta_app.py"
        )


# ============================================================
# 14. SERVICE CALCULATOR
# ============================================================

def page_service():

    st.markdown("## 💰 คำนวณค่าบริการ")

    area_rai = st.number_input(
        "จำนวนพื้นที่ (ไร่)",
        min_value=0.0,
        value=1.0,
        step=0.5
    )

    plow_price = st.number_input(
        "ค่าไถต่อไร่ (บาท)",
        min_value=0,
        value=250
    )

    rotavator_price = st.number_input(
        "ค่าปั่นต่อไร่ (บาท)",
        min_value=0,
        value=350
    )

    plow = st.checkbox("คิดค่าไถ", value=True)
    rotavator = st.checkbox("คิดค่าปั่น", value=True)

    total = 0

    if plow:
        total += area_rai * plow_price

    if rotavator:
        total += area_rai * rotavator_price

    st.markdown("---")

    st.metric(
        "ยอดรวมค่าบริการ",
        f"{total:,.2f} บาท"
    )

    st.caption(
        "สามารถปรับราคาต่อไร่ให้ตรงกับราคาบริการจริงได้"
    )


# ============================================================
# 15. USER GUIDE
# ============================================================

def page_guide():

    st.markdown("## 📖 คู่มือการใช้งาน")

    with st.expander("🛰️ วิธีวัดพื้นที่"):

        st.write("""
        1. เข้าเมนูวัดพื้นที่
        2. ใช้ปุ่มวาดรูปบนแผนที่
        3. เลือก Polygon เพื่อวาดขอบเขต
        4. แตะจุดบนแผนที่เพื่อสร้างแนวเขต
        5. ใช้เครื่องมือแก้ไขเพื่อปรับตำแหน่ง
        6. ระบบคำนวณพื้นที่จากรูปที่วาด
        """)

    with st.expander("🗺️ วิธีดูเส้นแบ่งแปลง"):

        st.write("""
        1. เข้าเมนูแผนที่เส้นแบ่งเขต
        2. เลือกภาพดาวเทียม
        3. ซูมดูพื้นที่ที่ต้องการ
        4. เส้นแบ่งแปลงจะแสดงเมื่อมีไฟล์ข้อมูลที่ถูกต้อง
        """)

    with st.expander("🎵 วิธีใส่เพลง"):

        st.write("""
        นำไฟล์ MP3, WAV, OGG, M4A, AAC หรือ FLAC
        มาใส่ในโฟลเดอร์เดียวกับ Ta_app.py
        """)

    with st.expander("📁 ไฟล์เส้นแบ่งแปลง"):

        st.write("""
        ไฟล์ parcels.geojson เป็นข้อมูลเสริม
        สำหรับแสดงเส้นแบ่งแปลงที่ดิน

        ต้องเป็นข้อมูลที่ได้รับอนุญาตให้ใช้งาน
        และมีรูปทรง GeoJSON ที่ถูกต้อง
        """)


# ============================================================
# 16. NAVIGATION
# ============================================================

menu_options = [
    "หน้าหลัก",
    "วัดพื้นที่แปลง",
    "แผนที่เส้นแบ่งเขต",
    "ค้นหาแปลง",
    "เครื่องเล่นเพลง",
    "คำนวณค่าบริการ",
    "คู่มือการใช้งาน"
]

st.markdown("---")

selected_menu = st.selectbox(
    "🌌 เลือกเมนู MON101 GALAXY",
    menu_options,
    index=menu_options.index(st.session_state.menu)
    if st.session_state.menu in menu_options else 0
)

st.session_state.menu = selected_menu


# ============================================================
# 17. RUN APP
# ============================================================

if st.session_state.menu == "หน้าหลัก":

    page_home()

elif st.session_state.menu == "วัดพื้นที่แปลง":

    page_measure()

elif st.session_state.menu == "แผนที่เส้นแบ่งเขต":

    page_parcel_map()

elif st.session_state.menu == "ค้นหาแปลง":

    page_search()

elif st.session_state.menu == "เครื่องเล่นเพลง":

    page_music()

elif st.session_state.menu == "คำนวณค่าบริการ":

    page_service()

elif st.session_state.menu == "คู่มือการใช้งาน":

    page_guide()


# ============================================================
# END MON101 GALAXY
# ============================================================
