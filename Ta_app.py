<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Music Player</title>
  <style>
    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      font-family: system-ui, -apple-system, sans-serif;
    }

    body {
      background-color: #121212;
      color: #ffffff;
      display: flex;
      justify-content: center;
      align-items: center;
      min-height: 100vh;
      padding: 20px;
    }

    .player {
      background-color: #1e1e1e;
      width: 100%;
      max-width: 400px;
      border-radius: 16px;
      padding: 24px;
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5);
    }

    .logo-box {
      display: flex;
      justify-content: center;
      margin-bottom: 16px;
    }

    .logo-box img {
      width: 120px;
      height: 120px;
      object-fit: cover;
      border-radius: 50%;
      border: 3px solid #1db954;
      background-color: #2a2a2a;
    }

    .logo-fallback {
      display: none;
      width: 120px;
      height: 120px;
      border-radius: 50%;
      border: 2px dashed #666;
      color: #aaa;
      font-size: 12px;
      text-align: center;
      align-items: center;
      justify-content: center;
      padding: 10px;
    }

    .track-title {
      text-align: center;
      font-size: 16px;
      font-weight: 600;
      margin-bottom: 16px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      color: #f1f1f1;
    }

    .progress-area {
      margin-bottom: 16px;
    }

    input[type="range"] {
      width: 100%;
      accent-color: #1db954;
      cursor: pointer;
    }

    .time-row {
      display: flex;
      justify-content: space-between;
      font-size: 12px;
      color: #aaaaaa;
      margin-top: 4px;
    }

    .controls {
      display: flex;
      justify-content: center;
      align-items: center;
      gap: 12px;
      margin-bottom: 18px;
    }

    button {
      background-color: #2c2c2c;
      color: #ffffff;
      border: none;
      border-radius: 8px;
      padding: 10px 14px;
      font-size: 14px;
      cursor: pointer;
      transition: background 0.2s;
    }

    button:hover {
      background-color: #3d3d3d;
    }

    button.primary {
      background-color: #1db954;
      color: #000000;
      font-weight: bold;
      padding: 10px 22px;
    }

    button.primary:hover {
      background-color: #1ed760;
    }

    button.active {
      background-color: #1db954;
      color: #000000;
    }

    .volume-row {
      display: flex;
      align-items: center;
      gap: 10px;
      margin-bottom: 18px;
      font-size: 13px;
      color: #cccccc;
    }

    .upload-btn {
      display: block;
      width: 100%;
      text-align: center;
      background-color: #2c2c2c;
      border: 1px dashed #555;
      padding: 10px;
      border-radius: 8px;
      cursor: pointer;
      font-size: 14px;
      margin-bottom: 14px;
      transition: border-color 0.2s;
    }

    .upload-btn:hover {
      border-color: #1db954;
    }

    .playlist {
      list-style: none;
      max-height: 180px;
      overflow-y: auto;
      border-top: 1px solid #333;
      padding-top: 8px;
    }

    .playlist li {
      padding: 8px 10px;
      font-size: 13px;
      border-radius: 6px;
      cursor: pointer;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      color: #cccccc;
    }

    .playlist li:hover {
      background-color: #2a2a2a;
    }

    .playlist li.playing {
      background-color: #1db95422;
      color: #1db954;
      font-weight: 600;
    }

    .empty-msg {
      text-align: center;
      color: #777;
      font-size: 13px;
      padding: 12px 0;
    }
  </style>
</head>
<body>

  <div class="player">
    <!-- โลโก้หลัก ดึงจาก logo1.jpg ในโฟลเดอร์เดียวกัน -->
    <div class="logo-box">
      <img id="logoImg" src="logo1.jpg" alt="Logo">
      <div id="logoFallback" class="logo-fallback">ไม่พบไฟล์<br>logo1.jpg</div>
    </div>

    <div id="trackTitle" class="track-title">ยังไม่ได้เลือกเพลง</div>

    <!-- แถบเลื่อนเวลา -->
    <div class="progress-area">
      <input type="range" id="seekBar" value="0" min="0" max="100" step="0.1" disabled>
      <div class="time-row">
        <span id="currentTime">0:00</span>
        <span id="duration">0:00</span>
      </div>
    </div>

    <!-- ปุ่มควบคุม -->
    <div class="controls">
      <button id="prevBtn" title="เพลงก่อนหน้า">⏮</button>
      <button id="playBtn" class="primary">เล่น</button>
      <button id="nextBtn" title="เพลงถัดไป">⏭</button>
      <button id="loopBtn" title="เล่นซ้ำเพลงนี้">🔁</button>
    </div>

    <!-- ปรับระดับเสียง -->
    <div class="volume-row">
      <span>เสียง</span>
      <input type="range" id="volumeBar" min="0" max="1" step="0.01" value="1">
    </div>

    <!-- เลือกไฟล์เพลงจากเครื่อง -->
    <label for="fileInput" class="upload-btn">+ เพิ่มไฟล์เพลง (.mp3, .wav, .m4a)</label>
    <input type="file" id="fileInput" accept="audio/*" multiple hidden>

    <!-- รายการเพลง -->
    <ul id="playlist" class="playlist">
      <li class="empty-msg">ยังไม่มีเพลงในรายการ</li>
    </ul>

    <audio id="audioPlayer"></audio>
  </div>

  <script>
    const audio = document.getElementById('audioPlayer');
    const logoImg = document.getElementById('logoImg');
    const logoFallback = document.getElementById('logoFallback');
    const trackTitle = document.getElementById('trackTitle');
    const seekBar = document.getElementById('seekBar');
    const currentTimeEl = document.getElementById('currentTime');
    const durationEl = document.getElementById('duration');
    const playBtn = document.getElementById('playBtn');
    const prevBtn = document.getElementById('prevBtn');
    const nextBtn = document.getElementById('nextBtn');
    const loopBtn = document.getElementById('loopBtn');
    const volumeBar = document.getElementById('volumeBar');
    const fileInput = document.getElementById('fileInput');
    const playlistEl = document.getElementById('playlist');

    let tracks = [];
    let currentIndex = -1;
    let isSeeking = false;

    // เช็กว่าโหลดรูป logo1.jpg ได้จริงไหม ถ้าไม่เจอให้แจ้งตรงๆ
    logoImg.addEventListener('error', () => {
      logoImg.style.display = 'none';
      logoFallback.style.display = 'flex';
    });

    function formatTime(sec) {
      if (isNaN(sec) || !isFinite(sec)) return '0:00';
      const minutes = Math.floor(sec / 60);
      const seconds = Math.floor(sec % 60);
      return `${minutes}:${seconds < 10 ? '0' : ''}${seconds}`;
    }

    function renderPlaylist() {
      playlistEl.innerHTML = '';
      if (tracks.length === 0) {
        playlistEl.innerHTML = '<li class="empty-msg">ยังไม่มีเพลงในรายการ</li>';
        return;
      }

      tracks.forEach((track, index) => {
        const li = document.createElement('li');
        li.textContent = `${index + 1}. ${track.name}`;
        if (index === currentIndex) {
          li.classList.add('playing');
        }
        li.addEventListener('click', () => loadTrack(index, true));
        playlistEl.appendChild(li);
      });
    }

    function loadTrack(index, autoPlay = true) {
      if (index < 0 || index >= tracks.length) return;
      currentIndex = index;
      const track = tracks[currentIndex];

      audio.src = track.url;
      trackTitle.textContent = track.name;
      seekBar.disabled = false;
      seekBar.value = 0;
      currentTimeEl.textContent = '0:00';
      durationEl.textContent = '0:00';

      renderPlaylist();

      if (autoPlay) {
        audio.play().catch(err => {
          console.error('ไม่สามารถเล่นไฟล์นี้ได้:', err);
        });
      }
    }

    // เพิ่มไฟล์เพลงจากเครื่อง
    fileInput.addEventListener('change', (e) => {
      const files = Array.from(e.target.files);
      if (files.length === 0) return;

      const wasEmpty = tracks.length === 0;
      files.forEach(file => {
        tracks.push({
          name: file.name.replace(/\.[^/.]+$/, ''), // ตัดนามสกุลไฟล์ออกให้ชื่ออ่านง่าย
          url: URL.createObjectURL(file)
        });
      });

      renderPlaylist();
      if (wasEmpty) {
        loadTrack(0, false);
      }
      fileInput.value = ''; // รีเซ็ตเพื่อให้เลือกไฟล์เดิมซ้ำได้ถ้าต้องการ
    });

    // ปุ่มเล่น / หยุด
    playBtn.addEventListener('click', () => {
      if (tracks.length === 0) {
        fileInput.click();
        return;
      }
      if (audio.paused) {
        audio.play();
      } else {
        audio.pause();
      }
    });

    // เพลงก่อนหน้า
    prevBtn.addEventListener('click', () => {
      if (tracks.length === 0) return;
      const prevIndex = (currentIndex - 1 + tracks.length) % tracks.length;
      loadTrack(prevIndex, true);
    });

    // เพลงถัดไป
    nextBtn.addEventListener('click', () => {
      if (tracks.length === 0) return;
      const nextIndex = (currentIndex + 1) % tracks.length;
      loadTrack(nextIndex, true);
    });

    // ปุ่มเล่นซ้ำเพลงเดิม
    loopBtn.addEventListener('click', () => {
      audio.loop = !audio.loop;
      loopBtn.classList.toggle('active', audio.loop);
    });

    // อัปเดตสถานะปุ่มเล่น/หยุด
    audio.addEventListener('play', () => {
      playBtn.textContent = 'หยุด';
    });

    audio.addEventListener('pause', () => {
      playBtn.textContent = 'เล่น';
    });

    // เมื่อโหลดข้อมูลความยาวเพลงเสร็จ
    audio.addEventListener('loadedmetadata', () => {
      seekBar.max = audio.duration;
      durationEl.textContent = formatTime(audio.duration);
    });

    // อัปเดตเวลาและแถบเลื่อนขณะเล่น
    audio.addEventListener('timeupdate', () => {
      if (!isSeeking) {
        seekBar.value = audio.currentTime;
      }
      currentTimeEl.textContent = formatTime(audio.currentTime);
    });

    // เลื่อนแถบเวลา
    seekBar.addEventListener('input', () => {
      isSeeking = true;
      currentTimeEl.textContent = formatTime(seekBar.value);
    });

    seekBar.addEventListener('change', () => {
      audio.currentTime = seekBar.value;
      isSeeking = false;
    });

    // เล่นเพลงถัดไปอัตโนมัติเมื่อจบเพลง (ถ้าไม่ได้กดวนซ้ำ)
    audio.addEventListener('ended', () => {
      if (!audio.loop && currentIndex < tracks.length - 1) {
        loadTrack(currentIndex + 1, true);
      }
    });

    // ปรับเสียง
    volumeBar.addEventListener('input', () => {
      audio.volume = volumeBar.value;
    });
  </script>

</body>
</html>
