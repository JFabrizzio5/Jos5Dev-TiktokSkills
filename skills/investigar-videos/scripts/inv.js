// Lector de TikTok para investigar video por video. Se pega COMPLETO en la pestaña (javascript_tool) después de cada navegación y se llama a una función:
//   await INV.buscar({desde:'2026-08-01', likes:900})   en tiktok.com/search/video?q=…   → autor · likes · descripción (uno por autor)
//   INV.perfil()                                          en tiktok.com/@usuario           → videos, seguidores, likes, alta de la cuenta y todos sus posts con vistas
//   await INV.video()                                     en tiktok.com/@usuario/video/ID  → números, tasas por mil y lo que dice con su segundo
//   await INV.cuadro(3)                                   deja el video quieto en el segundo 3 para capturarlo
// Solo lee. Las respuestas largas se parten: INV.mas() da el siguiente pedazo.
window.INV = (() => {
  const corta = (t) => { INV._r = (t.match(/[\s\S]{1,930}/g) || ['']); return INV.mas(); };
  const num = (s) => { const m = (s || '').match(/([\d.,]+)\s?([KM]?)/); return m ? Math.round(parseFloat(m[1].replace(',', '.')) * ({K: 1e3, M: 1e6}[m[2]] || 1)) : 0; };
  const fecha = (id) => new Date(Number(BigInt(id) >> 32n) * 1000);                    // la fecha sale del id
  const dia = (d) => d.toLocaleDateString('es-MX', {day: 'numeric', month: 'short', year: '2-digit'});
  const datos = () => { const e = document.getElementById('__UNIVERSAL_DATA_FOR_REHYDRATION__'); return e ? JSON.parse(e.textContent).__DEFAULT_SCOPE__ || {} : {}; };
  const espera = (ms) => new Promise((r) => setTimeout(r, ms));
  return {
    _r: [], mas() { return (INV._r.shift() || 'fin') + (INV._r.length ? `\n…faltan ${INV._r.length}` : ''); },
    async buscar({desde = '2026-01-01', likes = 0, vueltas = 7} = {}) {
      const caja = [...document.querySelectorAll('*')].filter((e) => e.scrollHeight > e.clientHeight + 300 && /auto|scroll/.test(getComputedStyle(e).overflowY));
      for (let i = 0; i < vueltas; i++) { scrollTo(0, 1e6); caja.forEach((e) => { e.scrollTop = 1e6; }); await espera(1500); }
      const min = Date.parse(desde), por = {}; let n = 0;
      for (const v of document.querySelectorAll('[data-e2e=search_video-item]')) {
        const m = v.querySelector('a[href*="/video/"]')?.href.match(/@([^/]+)\/video\/(\d+)/); if (!m) continue; n++;
        const l = num(v.textContent); if (l < likes || +fecha(m[2]) < min) continue;      // textContent: lo que está fuera de pantalla no tiene innerText
        if (!por[m[1]] || por[m[1]][0] < l) por[m[1]] = [l, m[2], (v.parentElement.querySelector('[data-e2e=search-card-desc]')?.textContent || '').slice(0, 34)];
      }
      const L = Object.entries(por).sort((a, b) => b[1][0] - a[1][0]); return corta(`${n} videos, ${L.length} autores\n` + L.map(([u, [l, id, t]]) => `${u} ${l} ${dia(fecha(id))} ${t}`).join('\n'));
    },
    perfil() {
      const u = datos()['webapp.user-detail']?.userInfo; if (!u) return 'sin datos: ' + document.title;
      const P = [...document.querySelectorAll('[data-e2e=user-post-item]')].map((e) => { const m = (e.querySelector('a')?.href || '').match(/\/(video|photo)\/(\d+)/); return m && {id: m[2], f: m[1] === 'photo' ? 'foto' : '', v: num(e.textContent.replace(/Anclado|Pinned/, '')), t: (e.querySelector('img')?.alt || '').slice(0, 44)}; }).filter(Boolean);
      const o = P.map((p) => p.v).sort((a, b) => a - b), med = o.length ? o[Math.floor(o.length / 2)] : 0;
      return corta(`@${u.user.uniqueId} · ${u.stats.videoCount} videos · ${u.stats.followerCount} seguidores · ${u.stats.heartCount} likes · cuenta del ${dia(new Date(u.user.createTime * 1000))} · mediana ${med} de ${P.length} vistos\n${(u.user.signature || '').replace(/\n/g, ' / ')}\n` + P.map((p) => `${p.id} ${dia(fecha(p.id))} ${p.v}${med && p.v > med * 5 ? ' ★' : ''} ${p.f} ${p.t}`).join('\n'));
    },
    async video() {
      document.querySelectorAll('video').forEach((v) => { v.muted = true; v.pause(); });
      const i = datos()['webapp.video-detail']?.itemInfo?.itemStruct; if (!i) return 'sin datos: ' + document.title;
      const s = i.stats, k = (x) => (1000 * x / Math.max(1, s.playCount)).toFixed(1), S = (i.video.subtitleInfos || []).find((q) => /spa/.test(q.LanguageCodeName)) || (i.video.subtitleInfos || [])[0]; let dice = 'sin subtítulos: escuchar o leer la pantalla';
      if (S) { const t = await fetch(S.Url).then((r) => r.text()).catch(() => ''); let c = 0; const a = []; for (const l of t.split('\n')) { const m = l.match(/^(?:\d+:)?(\d+):(\d+)\.\d+ -->/); if (m) c = m[1] * 60 + +m[2]; else if (l.trim() && !/WEBVTT/.test(l) && !/^\d+$/.test(l)) a.push(`[${c}] ${l.trim()}`); } dice = a.join(' '); }
      return corta(`@${i.author.uniqueId} · ${dia(new Date(i.createTime * 1000))} · ${i.video.duration} s · ${s.playCount} vistas · por mil: likes ${k(s.diggCount)}, guardados ${k(s.collectCount)}, compartidos ${k(s.shareCount)}, comentarios ${k(s.commentCount)} (${s.commentCount})${i.isAd ? ' · ANUNCIO' : ''}\nDESCRIPCIÓN: ${i.desc.slice(0, 260)}\nDICE: ${dice}`);
    },
    async cuadro(s) { const v = document.querySelector('video'); v.muted = true; v.pause(); v.currentTime = s; await espera(700); v.pause(); v.currentTime = s; await espera(300); const r = v.getBoundingClientRect(); return `s ${v.currentTime.toFixed(1)} · recorte [${[r.x, r.y, r.right, r.bottom].map(Math.round)}]`; },
  };
})();
