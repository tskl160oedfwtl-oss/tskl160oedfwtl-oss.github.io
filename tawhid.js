'use strict';
(() => {
  const players = [...document.querySelectorAll('audio[data-lecture]')];
  const speed = document.querySelector('#playback-speed');
  const read = (key, fallback) => { try { return JSON.parse(localStorage.getItem('svet:tawhid:' + key)) ?? fallback; } catch { return fallback; } };
  const write = (key, value) => { try { localStorage.setItem('svet:tawhid:' + key, JSON.stringify(value)); } catch {} };
  const speeds = [0.75, 1, 1.25, 1.5, 1.75, 2];
  let rate = Number(read('speed', 1));
  if (!speeds.includes(rate)) rate = 1;
  speed.value = String(rate);
  speed.addEventListener('change', () => {
    rate = Number(speed.value);
    if (!speeds.includes(rate)) rate = 1;
    players.forEach(player => { player.playbackRate = rate; });
    write('speed', rate);
  });
  const formatTime = value => {
    const seconds = Math.floor(value);
    return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`;
  };
  players.forEach(player => {
    const card = player.closest('.lecture-card');
    const button = card.querySelector('.resume-lecture');
    const error = card.querySelector('.audio-error');
    const key = 'lecture-' + player.dataset.lecture;
    let saved = Number(read(key, 0));
    if (!Number.isFinite(saved) || saved < 0) saved = 0;
    let lastSave = 0;
    let hasStarted = false;
    let pendingSeek = null;
    function updateButton() {
      button.hidden = saved < 5;
      button.textContent = 'Продолжить с ' + formatTime(saved);
    }
    function seek() {
      if (pendingSeek === null || !Number.isFinite(player.duration)) return;
      player.currentTime = Math.max(0, Math.min(pendingSeek, player.duration - 1));
      pendingSeek = null;
    }
    function persist() {
      if (!hasStarted || player.readyState < 1 || !Number.isFinite(player.currentTime) || player.currentTime < 0) return;
      saved = player.ended ? 0 : player.currentTime;
      write(key, saved);
      updateButton();
    }
    player.playbackRate = rate;
    player.addEventListener('loadedmetadata', seek);
    button.addEventListener('click', () => {
      pendingSeek = saved;
      if (player.readyState >= 1) seek();
      player.play().catch(() => { error.hidden = false; });
    });
    player.addEventListener('play', () => {
      hasStarted = true;
      players.filter(other => other !== player).forEach(other => other.pause());
      card.classList.add('is-playing');
      error.hidden = true;
    });
    player.addEventListener('pause', () => { card.classList.remove('is-playing'); persist(); });
    player.addEventListener('ended', () => { card.classList.remove('is-playing'); persist(); });
    player.addEventListener('timeupdate', () => {
      if (Date.now() - lastSave >= 5000) { persist(); lastSave = Date.now(); }
    });
    player.addEventListener('error', () => { error.hidden = false; card.classList.remove('is-playing'); });
    player.querySelector('source')?.addEventListener('error', () => { error.hidden = false; });
    window.addEventListener('pagehide', persist);
    document.addEventListener('visibilitychange', () => { if (document.hidden) persist(); });
    updateButton();
  });
})();
