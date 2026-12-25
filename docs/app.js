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

  document.getElementById('js-copy-link')?.addEventListener('click', () => {
    copyText(window.location.href.split('#')[0], 'Lien copié — prêt à envoyer sur Discord !');
  });

  document.querySelectorAll('[data-copy-target]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const id = btn.getAttribute('data-copy-target');
      const el = id ? document.getElementById(id) : null;
      if (el) copyText(el.textContent.trim(), 'SHA-256 copié');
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
