(() => {
  const REPO = 'eladiouf/atelier-des-saisons-launcher';
  const toastEl = document.getElementById('js-toast');
  let toastTimer = null;

  function showToast(msg) {
    if (!toastEl) return;
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove('show'), 2400);
  }

  async function copyText(text, label) {
    try {
      await navigator.clipboard.writeText(text);
      showToast(label || 'Copié !');
    } catch {
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      document.execCommand('copy');
      ta.remove();
      showToast(label || 'Copié !');
    }
  }

  document.getElementById('js-copy-link')?.addEventListener('click', (e) => {
    burstConfetti(e.clientX, e.clientY);
    copyText(window.location.href.split('#')[0], 'Lien copié — balance-le sur Discord ! 🎉');
  });

  document.querySelectorAll('.js-confetti').forEach((el) => {
    el.addEventListener('click', (e) => burstConfetti(e.clientX, e.clientY));
  });

  // Joyful confetti burst (respects reduced motion)
  const canvas = document.getElementById('js-confetti-canvas');
  const ctx = canvas?.getContext?.('2d');
  const reducedMotion = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
  let particles = [];
  let rafId = null;

  function burstConfetti(x, y) {
    if (!canvas || !ctx || reducedMotion) return;
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
    const colors = ['#FFD23F', '#FF6B6B', '#1BC4B2', '#8B5CF6', '#2BC468', '#3B82F6'];
    const cx = x || window.innerWidth / 2;
    const cy = y || window.innerHeight / 2;
    for (let i = 0; i < 36; i++) {
      const a = Math.random() * Math.PI * 2;
      const spd = 3.5 + Math.random() * 6.5;
      particles.push({
        x: cx, y: cy,
        vx: Math.cos(a) * spd,
        vy: Math.sin(a) * spd - 3.5,
        size: 6 + Math.random() * 5,
        rot: Math.random() * Math.PI,
        vr: (Math.random() - 0.5) * 0.25,
        color: colors[i % colors.length],
        life: 52 + Math.floor(Math.random() * 20),
      });
    }
    if (!rafId) tickConfetti();
  }

  function tickConfetti() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    particles = particles.filter((p) => p.life > 0);
    for (const p of particles) {
      p.x += p.vx;
      p.y += p.vy;
      p.vy += 0.24;
      p.rot += p.vr;
      p.life -= 1;
      ctx.save();
      ctx.translate(p.x, p.y);
      ctx.rotate(p.rot);
      ctx.globalAlpha = Math.min(1, p.life / 20);
      ctx.fillStyle = p.color;
      ctx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size);
      ctx.restore();
    }
    if (particles.length) {
      rafId = requestAnimationFrame(tickConfetti);
    } else {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      rafId = null;
    }
  }

  document.querySelectorAll('[data-copy-target]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const id = btn.getAttribute('data-copy-target');
      const el = id ? document.getElementById(id) : null;
      if (el) {
        const msg = id === 'js-server-ip' ? 'Adresse du serveur copiée !' : 'SHA-256 copié';
        copyText(el.textContent.trim(), msg);
      }
    });
  });

  // Live GitHub release info (keeps Setup/Server links & sizes always fresh)
  fetch(`https://api.github.com/repos/${REPO}/releases/latest`)
    .then((r) => (r.ok ? r.json() : null))
    .then((rel) => {
      if (!rel || !rel.tag_name) return;
      const setup = rel.assets?.find((a) => a.name === 'AtelierDesSaisons-Setup.exe');
      const server = rel.assets?.find((a) => /^AtelierDesSaisons-Server-.*\.zip$/i.test(a.name));
      if (setup) {
        document.querySelectorAll('.js-dl-setup').forEach((a) => (a.href = setup.browser_download_url));
        const mb = (setup.size / 1048576).toFixed(1).replace('.', ',') + ' Mo';
        const el = document.getElementById('js-setup-size');
        if (el) el.textContent = mb;
      }
      if (server) {
        document.querySelectorAll('.js-dl-server').forEach((a) => {
          a.href = server.browser_download_url;
          if (a.textContent.includes('Mo')) {
            a.textContent = `Pack serveur (.zip · ${Math.round(server.size / 1048576)} Mo)`;
          }
        });
      }
    })
    .catch(() => { /* static v1.4.0 links remain active */ });

  // Interactive mod explorer powered by pack_data.json
  const chipsEl = document.getElementById('js-cat-chips');
  const listEl = document.getElementById('js-mod-list');
  const searchEl = document.getElementById('js-mod-search');
  let allMods = [];
  let activeCat = 'Toutes';

  function renderMods() {
    if (!listEl) return;
    const q = (searchEl?.value || '').trim().toLowerCase();
    const filtered = allMods.filter((m) => {
      if (activeCat !== 'Toutes' && m.category !== activeCat) return false;
      if (q && !m.title.toLowerCase().includes(q) && !m.category.toLowerCase().includes(q)) return false;
      return true;
    });
    if (!filtered.length) {
      listEl.innerHTML = '<li class="mod-item"><span class="muted">Aucun mod ne correspond.</span></li>';
      return;
    }
    const frag = document.createDocumentFragment();
    for (const m of filtered) {
      const li = document.createElement('li');
      li.className = 'mod-item';
      const name = document.createElement('span');
      name.className = 'mod-name';
      name.textContent = m.title;
      name.title = `${m.title} — ${m.category}`;
      const ver = document.createElement('span');
      ver.className = 'mod-ver';
      ver.textContent = m.version.replace(/^(neoforge-|mc1\.21\.1-|v)/i, '').split('+')[0];
      li.append(name, ver);
      frag.appendChild(li);
    }
    listEl.innerHTML = '';
    listEl.appendChild(frag);
  }

  fetch('pack_data.json')
    .then((r) => (r.ok ? r.json() : null))
    .then((data) => {
      if (!data || !Array.isArray(data.mods)) return;
      allMods = data.mods;
      const totalEl = document.getElementById('js-mod-total');
      const expEl = document.getElementById('js-explorer-count');
      if (totalEl) totalEl.textContent = String(data.mod_count);
      if (expEl) expEl.textContent = String(data.mod_count);

      if (chipsEl) {
        const cats = [['Toutes', data.mod_count], ...Object.entries(data.by_category).sort((a, b) => b[1] - a[1])];
        for (const [cat, count] of cats) {
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.className = 'chip' + (cat === activeCat ? ' active' : '');
          btn.textContent = `${cat} (${count})`;
          btn.addEventListener('click', () => {
            activeCat = cat;
            chipsEl.querySelectorAll('.chip').forEach((c) => c.classList.remove('active'));
            btn.classList.add('active');
            renderMods();
          });
          chipsEl.appendChild(btn);
        }
      }
      renderMods();
    })
    .catch(() => {});

  searchEl?.addEventListener('input', renderMods);
})();
