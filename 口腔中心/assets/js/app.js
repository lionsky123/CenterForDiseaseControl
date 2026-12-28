(() => {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const audio = $('audio');
  const STORE = 'stomatology_mobile_course_v1';

  let course, subs;
  const state = {
    roomId: 'hall', view: 'scene', hotspot: null, substep: 0,
    queue: [], queueIndex: 0, source: '', showSubs: true, speed: 1,
    completed: new Set(), started: false, zoom: 1, panX: 0, panY: 0, panoX: 0
  };

  const fmt = (s) => {
    s = Math.max(0, Math.floor(s || 0));
    return String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0');
  };
  const room = (id = state.roomId) => course.rooms.find(r => r.id === id) || course.rooms[0];
  const toast = (msg) => {
    const el = $('toast'); el.textContent = msg; el.classList.add('show');
    clearTimeout(toast.timer); toast.timer = setTimeout(() => el.classList.remove('show'), 2200);
  };
  const save = () => {
    try { localStorage.setItem(STORE, JSON.stringify({
      completed: [...state.completed], roomId: state.roomId, showSubs: state.showSubs, speed: state.speed
    })); } catch (_) {}
  };
  const load = () => {
    try { return JSON.parse(localStorage.getItem(STORE) || '{}'); } catch (_) { return {}; }
  };

  // ---------------- Audio queue & synchronized subtitles ----------------
  function setQueue(files, source, startIndex = 0) {
    state.queue = (files || []).filter(Boolean);
    state.queueIndex = Math.min(startIndex, Math.max(0, state.queue.length - 1));
    state.source = source;
    if (!state.queue.length) { audio.pause(); audio.removeAttribute('src'); updatePlayer(); return; }
    playQueueIndex();
  }
  function playQueueIndex() {
    const file = state.queue[state.queueIndex];
    if (!file) return;
    audio.src = 'media/voice/' + encodeURI(file);
    audio.playbackRate = state.speed;
    audio.currentTime = 0;
    const p = audio.play();
    if (p && p.catch) p.catch(() => { updatePlayer(); });
    updatePlayer();
  }
  function nextTrack() {
    if (state.queueIndex < state.queue.length - 1) { state.queueIndex++; playQueueIndex(); return false; }
    return true;
  }
  audio.addEventListener('ended', () => {
    if (!nextTrack()) return;
    if (state.hotspot) {
      const key = state.roomId + ':' + state.hotspot.id;
      if (!state.completed.has(key)) { state.completed.add(key); save(); renderTabs(); renderStage(); }
      toast('已学完「' + state.hotspot.title + '」，可点击「完成本区」进入下一站');
    }
    updatePlayer();
  });
  audio.addEventListener('timeupdate', () => {
    updateSeek();
    const text = subtitleAt(state.queue[state.queueIndex], audio.currentTime);
    $('subtitle').innerHTML = state.showSubs && text ? escapeHtml(text) : '<em>字幕已关闭</em>';
    if (state.roomId === 'hall') updateHallCues(audio.currentTime);
  });
  audio.addEventListener('play', updatePlayer);
  audio.addEventListener('pause', updatePlayer);
  audio.addEventListener('loadedmetadata', updatePlayer);

  function subtitleAt(file, t) {
    if (!file || !subs[file]) return '';
    const segs = subs[file].segments;
    const hit = segs.find(s => t >= s.start && t < s.end);
    return hit ? hit.text : (t < 0.3 && segs.length ? segs[0].text : '');
  }
  function updatePlayer() {
    const playing = !audio.paused && !audio.ended;
    $('btn-play').textContent = playing ? '❚❚' : '▶';
    $('time-now').textContent = fmt(audio.currentTime);
    $('time-total').textContent = fmt(audio.duration || (subs[state.queue[state.queueIndex]] || {}).duration || 0);
    updateSeek();
    if (!playing && !state.showSubs) $('subtitle').innerHTML = '<em>字幕已关闭</em>';
  }
  function updateSeek() {
    const d = audio.duration || 0;
    $('seek').value = d ? Math.min(1000, Math.round(audio.currentTime / d * 1000)) : 0;
    $('time-now').textContent = fmt(audio.currentTime);
    if (d) $('time-total').textContent = fmt(d);
  }
  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  }

  // ---------------- Hall timed region highlights ----------------
  function updateHallCues(t) {
    const r = room('hall');
    const cue = (r.regionCues || []).find(c => t >= c.start && t < c.end);
    document.querySelectorAll('.region-pin').forEach(el => {
      el.classList.toggle('active', !!cue && +el.dataset.region === cue.region);
    });
    const showRef = r.reference && t >= r.reference.start && t <= r.reference.end;
    $('ref-badge').classList.toggle('hidden', !showRef);
  }

  // ---------------- Tabs & header ----------------
  function renderTabs() {
    $('tabs').innerHTML = course.rooms.map(r => {
      const done = r.hotspots.every(h => state.completed.has(r.id + ':' + h.id));
      return `<button class="tab ${r.id === state.roomId ? 'active' : ''} ${done ? 'done' : ''}" data-room="${r.id}">${escapeHtml(r.tag)}</button>`;
    }).join('');
    $('tabs').querySelectorAll('.tab').forEach(b => b.addEventListener('click', () => enterRoom(b.dataset.room)));
    const total = course.rooms.reduce((n, r) => n + r.hotspots.length, 0);
    $('progress-bar').style.width = Math.round(state.completed.size / total * 100) + '%';
  }
  function renderHeader() {
    const r = room();
    $('room-title').textContent = r.name;
    $('room-sub').textContent = r.summary;
    $('view-scene').classList.toggle('active', state.view === 'scene');
    $('view-map').classList.toggle('active', state.view === 'map');
    renderTabs();
  }

  // ---------------- Stage rendering ----------------
  function layoutCanvas(aspect) {
    const stage = $('stage'), canvas = $('stage-canvas');
    const sw = stage.clientWidth, sh = stage.clientHeight;
    let w = sw, h = sw / aspect;
    if (h > sh) { h = sh; w = sh * aspect; }
    canvas.style.left = Math.round((sw - w) / 2) + 'px';
    canvas.style.top = Math.round((sh - h) / 2) + 'px';
    canvas.style.width = Math.round(w) + 'px';
    canvas.style.height = Math.round(h) + 'px';
    applyTransform();
  }
  function applyTransform() {
    const c = $('stage-canvas');
    c.style.transform = `translate(${state.panX}px,${state.panY}px) scale(${state.zoom})`;
  }
  function resetTransform() { state.zoom = 1; state.panX = 0; state.panY = 0; applyTransform(); }

  function renderStage() {
    const r = room(), canvas = $('stage-canvas');
    state.panX = state.panY = 0; state.zoom = 1;
    canvas.innerHTML = '';
    $('pano-hint').classList.add('hidden');
    $('ref-badge').classList.add('hidden');

    if (state.view === 'map') {
      // Floor plan with 9 region pins (timed highlight during hall narration)
      const img = new Image();
      img.src = 'media/map/floorplan.jpg';
      img.className = 'stage-img';
      img.onload = () => layoutCanvas(img.naturalWidth / img.naturalHeight);
      canvas.appendChild(img);
      canvas.style.left = canvas.style.top = canvas.style.width = canvas.style.height = '';
      const pinHtml = course.floorplan.regions.map(reg => {
        return `<div class="region-pin ${reg.room ? 'has-room' : ''}" style="left:${reg.x}%;top:${reg.y}%" data-region="${reg.region}" data-room="${reg.room || ''}">
          <div class="region-dot">${reg.region + 1}</div><span>${escapeHtml(reg.name)}</span></div>`;
      }).join('');
      canvas.insertAdjacentHTML('beforeend', pinHtml);
      canvas.querySelectorAll('.region-pin').forEach(pin => pin.addEventListener('click', () => {
        const target = pin.dataset.room;
        if (target) enterRoom(target);
        else toast(pin.querySelector('span').textContent + '：本网页版暂未单设课程');
      }));
      $('stage-caption').textContent = '点击平面图上的房间可跳转学习 · 双指可放大';
      if (r.id === 'hall' && !audio.paused) updateHallCues(audio.currentTime);
      return;
    }

    const scene = r.scene || {};
    if (scene.type === 'panorama') {
      const stage = $('stage');
      canvas.style.left = '0px'; canvas.style.top = '0px';
      canvas.style.width = stage.clientWidth + 'px'; canvas.style.height = stage.clientHeight + 'px';
      const strip = new Image();
      strip.src = scene.image; strip.className = 'pano-strip';
      strip.style.height = Math.max(stage.clientHeight, stage.clientWidth / 2 + 4) + 'px';
      strip.style.width = 'auto';
      strip.style.left = (-state.panoX) + 'px';
      canvas.appendChild(strip);
      $('pano-hint').classList.remove('hidden');
      $('stage-caption').textContent = '左右滑动环视大厅全景 · 点击圆点查看教学内容';
    } else {
      const img = new Image();
      img.src = scene.image; img.className = 'stage-img';
      img.onload = () => layoutCanvas(img.naturalWidth / img.naturalHeight);
      canvas.appendChild(img);
      canvas.style.left = canvas.style.top = canvas.style.width = canvas.style.height = '';
      $('stage-caption').textContent = '点击场景中的数字热点，听原声讲解并查看判定标准';
    }
    const pins = r.hotspots.map((h, i) => {
      const done = state.completed.has(r.id + ':' + h.id);
      return `<div class="pin ${done ? 'done' : ''}" style="left:${h.x}%;top:${h.y}%" data-hot="${h.id}">
        <div class="pin-dot">${done ? '✓' : i + 1}</div><div class="pin-label">${escapeHtml(shortLabel(h.title))}</div></div>`;
    }).join('');
    canvas.insertAdjacentHTML('beforeend', pins);
    canvas.querySelectorAll('.pin').forEach(el => el.addEventListener('click', () => openHotspot(el.dataset.hot)));
  }
  function shortLabel(title) { return title.split(/[·：:]/)[0].trim().slice(0, 12); }

  function enterRoom(id, keepAudio = false) {
    if (!course.rooms.some(r => r.id === id)) return;
    state.roomId = id; state.view = 'scene'; state.hotspot = null;
    if (!keepAudio) { audio.pause(); audio.removeAttribute('src'); state.queue = []; state.queueIndex = 0; }
    save(); renderHeader(); renderStage(); updatePlayer();
    $('subtitle').innerHTML = '<em>点击场景中的热点或播放本区导览语音</em>';
    $('stage').scrollTop = 0;
    const r = room();
    if (r.audio && !keepAudio) {
      setQueue([r.audio], 'room');
    }
  }

  // ---------------- Detail sheet ----------------
  function openHotspot(id) {
    const r = room(), h = r.hotspots.find(x => x.id === id);
    if (!h) return;
    state.hotspot = h; state.substep = 0;
    $('sheet-title').textContent = h.title;
    $('sheet-sub').textContent = r.name + (h.caption ? ' · ' + h.caption : '');
    const body = $('sheet-body');
    body.innerHTML = '';

    if (h.audioList.length) {
      body.innerHTML += '<div class="section-label">原声讲解 · 点击切换段落</div><div class="audio-chips">' +
        h.audioList.map((f, i) => `<button class="chip" data-audio="${i}">▶ 第 ${i + 1} 段 · ${fmt((subs[f] || {}).duration)}</button>`).join('') + '</div>';
    }
    if (h.points.length) {
      body.innerHTML += '<div class="section-label">教学要点与判定标准</div>' + h.points.map(p => `<div class="point">${escapeHtml(p)}</div>`).join('');
    }
    if (h.image) {
      body.innerHTML += `<div class="section-label">${escapeHtml(h.imageTitle || '教学图')}</div>
        <img class="doc-img" src="${h.image}" data-zoom="${h.image}" alt="">
        <div class="doc-title">点击图片可放大阅读</div>`;
    }
    if (h.video) {
      body.innerHTML += `<div class="section-label">消毒流程教学视频</div>
        <div class="video-box"><video controls playsinline preload="metadata" src="${h.video}"></video></div>`;
    }
    if (h.substeps && h.substeps.length) {
      body.innerHTML += '<div class="section-label">逐项监测步骤（点击听讲解）</div>' +
        h.substeps.map((s, i) => `<div class="substep"><b>${i + 1}. ${escapeHtml(s.title)}</b>
          <button class="chip" data-subaudio="${i}">▶ 播放</button></div>`).join('') +
        '<img class="doc-img hidden" id="substep-img" data-zoom="" alt=""><div class="doc-title hidden" id="substep-title"></div>';
    }
    if (h.riskGroups) {
      body.innerHTML += '<div class="section-label">危险程度分类与处理要求</div>' + h.riskGroups.map(g =>
        `<div class="risk-card"><b>${escapeHtml(g.risk)}</b><small>${escapeHtml(g.treatment)}</small>
         <p>${g.items.map(escapeHtml).join(' · ')}</p></div>`).join('');
    }
    if (h.gallery && h.gallery.length) {
      body.innerHTML += '<div class="section-label">口腔器械实物照片对照</div><div class="gallery-filters">' +
        ['全部', '高度危险', '中度危险', '低度危险', '一次性'].map((f, i) =>
          `<button class="chip ${i === 0 ? 'active' : ''}" data-filter="${i}">${f}</button>`).join('') + '</div><div class="gallery" id="gallery"></div>';
    }
    body.innerHTML += '<div class="sheet-actions"><button class="primary" id="sheet-done">✓ 标记已学完</button>' +
      '<button class="ghost" id="sheet-next">下一热点</button></div>';

    bindSheet(body, r, h);
    $('sheet').classList.remove('hidden');
    if (h.audioList.length) {
      body.querySelector('[data-audio="0"]').click();
    } else {
      audio.pause(); $('subtitle').innerHTML = '<em>' + escapeHtml(h.title) + '</em>';
    }
  }
  function bindSheet(body, r, h) {
    body.querySelectorAll('[data-audio]').forEach(btn => btn.addEventListener('click', () => {
      const i = +btn.dataset.audio;
      body.querySelectorAll('[data-audio]').forEach(b => b.classList.toggle('active', b === btn));
      setQueue(h.audioList, 'hotspot', i);
    }));
    body.querySelectorAll('[data-subaudio]').forEach(btn => btn.addEventListener('click', () => {
      const i = +btn.dataset.subaudio, s = h.substeps[i];
      body.querySelectorAll('[data-subaudio]').forEach(b => b.classList.toggle('active', b === btn));
      setQueue([s.audio], 'substep');
      const img = $('substep-img'), cap = $('substep-title');
      if (s.image) { img.src = s.image; img.dataset.zoom = s.image; img.classList.remove('hidden');
        cap.textContent = s.title; cap.classList.remove('hidden'); }
      else { img.classList.add('hidden'); cap.classList.add('hidden'); }
    }));
    body.querySelectorAll('[data-zoom]').forEach(img => img.addEventListener('click', () => {
      if (img.dataset.zoom) { $('lightbox-img').src = img.dataset.zoom; $('lightbox').classList.remove('hidden'); }
    }));
    body.querySelectorAll('[data-filter]').forEach(btn => btn.addEventListener('click', () => {
      const idx = +btn.dataset.filter;
      body.querySelectorAll('[data-filter]').forEach(b => b.classList.toggle('active', b === btn));
      const groups = h.riskGroups || [];
      const allowed = idx === 0 ? null : new Set(groups[idx - 1].items);
      const list = allowed ? h.gallery.filter(g => allowed.has(g.name) || [...allowed].some(a => g.name.includes(a) || a.includes(g.name))) : h.gallery;
      renderGallery(list.slice(0, 30));
    }));
    function renderGallery(list) {
      const el = $('gallery');
      if (!el) return;
      el.innerHTML = list.map(g => `<div class="gallery-item"><img src="${g.file}" data-zoom="${g.file}" alt="${escapeHtml(g.name)}"><span>${escapeHtml(g.name)}</span></div>`).join('') || '<div class="point">暂无对应照片</div>';
      el.querySelectorAll('[data-zoom]').forEach(img => img.addEventListener('click', () => {
        $('lightbox-img').src = img.dataset.zoom; $('lightbox').classList.remove('hidden');
      }));
    }
    if (h.gallery) renderGallery(h.gallery.slice(0, 30));
    $('sheet-done').addEventListener('click', () => {
      state.completed.add(r.id + ':' + h.id); save(); renderTabs(); renderStage();
      const next = r.hotspots[r.hotspots.indexOf(h) + 1];
      closeSheet();
      if (next) toast('已标记「' + shortLabel(h.title) + '」完成，继续下一热点');
      else toast('本区热点已全部学完，可点击「完成本区」');
    });
    $('sheet-next').addEventListener('click', () => {
      const i = r.hotspots.indexOf(h);
      closeSheet();
      if (i < r.hotspots.length - 1) openHotspot(r.hotspots[i + 1].id);
      else finishRoom();
    });
  }
  function closeSheet() {
    $('sheet').classList.add('hidden');
    const v = document.querySelector('.video-box video'); if (v) v.pause();
    state.hotspot = null;
  }

  function finishRoom() {
    const r = room();
    r.hotspots.forEach(h => state.completed.add(r.id + ':' + h.id));
    save(); renderTabs(); renderStage(); closeSheet();
    const tracks = [r.finishAudio, r.guideAudio].filter(Boolean);
    if (tracks.length) setQueue(tracks, 'finish');
    toast('已完成「' + r.name + '」→ 下一站：' + (room(r.next).name));
    setTimeout(() => { if (r.next) enterRoom(r.next, true); }, tracks.length ? 400 : 0);
  }

  // ---------------- Touch gestures on stage ----------------
  function bindGestures() {
    const stage = $('stage');
    let pts = new Map(), lastDist = 0, lastMid = null, startX = 0, startY = 0, moved = false;
    const getPts = (e) => { for (const t of e.changedTouches) pts.set(t.identifier, {x:t.clientX,y:t.clientY}); };
    stage.addEventListener('touchstart', (e) => {
      if (e.target.closest('.pin') || e.target.closest('.region-pin')) return;
      getPts(e);
      if (pts.size === 1) { const p = [...pts.values()][0]; startX = p.x; startY = p.y; moved = false; }
      if (pts.size === 2) {
        const [a, b] = [...pts.values()]; lastDist = Math.hypot(a.x-b.x, a.y-b.y);
        lastMid = {x:(a.x+b.x)/2, y:(a.y+b.y)/2}; moved = true;
      }
    }, {passive:true});
    stage.addEventListener('touchmove', (e) => {
      if (!pts.size) return;
      getPts(e);
      if (pts.size === 1) {
        const p = [...pts.values()][0];
        if (Math.hypot(p.x-startX, p.y-startY) > 8) moved = true;
        const dx = p.x - (state.lastTouchX ?? p.x), dy = p.y - (state.lastTouchY ?? p.y);
        state.lastTouchX = p.x; state.lastTouchY = p.y;
        if (room().scene.type === 'panorama' && state.view === 'scene') {
          state.panoX += dx * 1.4;
          const strip = stage.querySelector('.pano-strip');
          if (strip) {
            const max = Math.max(0, strip.offsetWidth - stage.clientWidth);
            state.panoX = ((state.panoX % (max || 1)) + (max || 1)) % (max || 1);
            strip.style.left = -state.panoX + 'px';
          }
        } else if (state.zoom > 1) { state.panX += dx; state.panY += dy; applyTransform(); }
      } else if (pts.size === 2) {
        const [a, b] = [...pts.values()];
        const dist = Math.hypot(a.x-b.x, a.y-b.y);
        const mid = {x:(a.x+b.x)/2, y:(a.y+b.y)/2};
        if (lastDist > 0) state.zoom = Math.max(1, Math.min(3, state.zoom * dist / lastDist));
        if (lastMid) { state.panX += mid.x - lastMid.x; state.panY += mid.y - lastMid.y; }
        lastDist = dist; lastMid = mid; applyTransform();
      }
      if (moved) e.preventDefault();
    }, {passive:false});
    const end = (e) => {
      for (const t of e.changedTouches) pts.delete(t.identifier);
      if (pts.size < 2) lastDist = 0;
      if (pts.size === 1) { const p = [...pts.values()][0]; state.lastTouchX = p.x; state.lastTouchY = p.y; }
      if (!pts.size) { state.lastTouchX = state.lastTouchY = null; lastMid = null; }
    };
    stage.addEventListener('touchend', end); stage.addEventListener('touchcancel', end);
    // desktop mouse drag for panorama / zoom
    let dragging = false, mx = 0, my = 0;
    stage.addEventListener('mousedown', (e) => { if (e.target.closest('.pin') || e.target.closest('.region-pin')) return; dragging = true; mx = e.clientX; my = e.clientY; });
    window.addEventListener('mouseup', () => dragging = false);
    window.addEventListener('mousemove', (e) => {
      if (!dragging) return;
      const dx = e.clientX - mx, dy = e.clientY - my; mx = e.clientX; my = e.clientY;
      if (room().scene.type === 'panorama' && state.view === 'scene') {
        state.panoX += dx * 1.4;
        const strip = stage.querySelector('.pano-strip');
        if (strip) {
          const max = Math.max(0, strip.offsetWidth - stage.clientWidth);
          state.panoX = ((state.panoX % (max || 1)) + (max || 1)) % (max || 1);
          strip.style.left = -state.panoX + 'px';
        }
      } else if (state.zoom > 1) { state.panX += dx; state.panY += dy; applyTransform(); }
    });
    stage.addEventListener('dblclick', () => { state.zoom = state.zoom > 1 ? 1 : 2; if (state.zoom === 1) resetTransform(); else applyTransform(); });
    window.addEventListener('resize', () => renderStage());
  }

  // ---------------- Controls ----------------
  function bindControls() {
    $('btn-start').addEventListener('click', () => {
      state.started = true; $('start').classList.add('hidden');
      const saved = load();
      if (saved.roomId && course.rooms.some(r => r.id === saved.roomId)) state.roomId = saved.roomId;
      renderHeader(); renderStage();
      if (room().audio) setQueue([room().audio], 'room');
    });
    $('btn-play').addEventListener('click', () => {
      if ((!state.queue.length || audio.ended || !audio.src) && room().audio) setQueue([room().audio], 'room');
      else if (audio.paused) audio.play().catch(() => toast('请再次点击播放'));
      else audio.pause();
    });
    $('btn-prev').addEventListener('click', () => { state.queueIndex = Math.max(0, state.queueIndex - 1); if (state.queue.length) playQueueIndex(); });
    $('btn-next').addEventListener('click', () => { if (state.queueIndex < state.queue.length - 1) { state.queueIndex++; playQueueIndex(); } else finishRoom(); });
    $('seek').addEventListener('input', (e) => { if (audio.duration) audio.currentTime = +e.target.value / 1000 * audio.duration; });
    $('btn-speed').addEventListener('click', () => {
      const speeds = [1, 1.25, 1.5, 2];
      state.speed = speeds[(speeds.indexOf(state.speed) + 1) % speeds.length];
      audio.playbackRate = state.speed; $('btn-speed').textContent = state.speed + '×'; save();
    });
    $('btn-subs').addEventListener('click', () => {
      state.showSubs = !state.showSubs;
      $('btn-subs').classList.toggle('on', state.showSubs); save();
      $('subtitle').innerHTML = state.showSubs ? '<em>字幕已开启</em>' : '<em>字幕已关闭</em>';
    });
    $('btn-finish').addEventListener('click', finishRoom);
    $('view-scene').addEventListener('click', () => { state.view = 'scene'; renderHeader(); renderStage(); });
    $('view-map').addEventListener('click', () => { state.view = 'map'; renderHeader(); renderStage(); });
    $('btn-map').addEventListener('click', () => { state.view = state.view === 'map' ? 'scene' : 'map'; renderHeader(); renderStage(); });
    $('btn-progress').addEventListener('click', () => {
      const total = course.rooms.reduce((n, r) => n + r.hotspots.length, 0);
      toast('学习进度：' + state.completed.size + ' / ' + total + ' 个热点');
    });
    $('sheet-close').addEventListener('click', closeSheet);
    $('sheet').addEventListener('click', (e) => { if (e.target === $('sheet')) closeSheet(); });
    $('lightbox-close').addEventListener('click', () => $('lightbox').classList.add('hidden'));
    $('lightbox').addEventListener('click', (e) => { if (e.target === $('lightbox')) $('lightbox').classList.add('hidden'); });
    $('ref-badge').addEventListener('click', () => {
      const ref = room('hall').reference;
      $('lightbox-img').src = ref.image; $('lightbox').classList.remove('hidden');
    });
  }

  // ---------------- Init ----------------
  async function init() {
    const [c, s] = await Promise.all([
      fetch('data/course.json').then(r => r.json()),
      fetch('data/subtitles.json').then(r => r.json())
    ]);
    course = c; subs = s;
    const saved = load();
    state.completed = new Set(saved.completed || []);
    state.showSubs = saved.showSubs !== false;
    state.speed = saved.speed || 1;
    $('btn-subs').classList.toggle('on', state.showSubs);
    $('btn-speed').textContent = state.speed + '×';
    $('stat-rooms').textContent = course.rooms.length;
    $('stat-hotspots').textContent = course.rooms.reduce((n, r) => n + r.hotspots.length, 0);
    $('start').classList.remove('hidden');
    bindControls(); bindGestures();
    renderHeader(); renderStage(); updatePlayer();
  }
  init();
})();
