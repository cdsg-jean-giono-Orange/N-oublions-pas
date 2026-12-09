(() => {
  const assistant = 'https://n-oublions-pas.streamlit.app/';
  const key = 'memo-position-v1';
  const style = document.createElement('style');
  style.textContent = `
    #memo-flottant{position:fixed;z-index:1100;right:16px;top:auto;bottom:18px;margin:0}
    #memo-flottant>summary{display:flex;align-items:center;gap:8px;width:max-content;padding:6px 14px 6px 6px;background:#163754;color:white;border-radius:99px;box-shadow:0 3px 12px #16375445;list-style:none;cursor:grab;touch-action:none;user-select:none}
    #memo-flottant>summary::-webkit-details-marker{display:none}
    #memo-flottant>summary img{width:42px;height:42px;border-radius:50%;pointer-events:none}
    #memo-flottant .memo-accueil{position:fixed;inset:auto;top:var(--memo-panel-y,12px);left:var(--memo-panel-x,12px);width:min(720px,calc(100vw - 24px));height:var(--memo-panel-h,360px);max-height:none;box-sizing:border-box;padding:12px;background:#fff;color:#163754;border:1px solid #b2c7da;border-radius:12px;box-shadow:0 6px 24px #16375445;overflow:auto}
    #memo-flottant .memo-formulaire{display:block;width:100%;height:calc(100% - 45px)!important;max-height:none;min-height:110px;border:0}
    #memo-flottant .memo-direct{display:inline-block;margin-bottom:8px}
    #memo-flottant .memo-accueil>p{margin:0 0 6px}
  `;
  document.head.append(style);
  let memo = document.querySelector('#memo-flottant');
  if (!memo) {
    memo = document.createElement('details');
    memo.id = 'memo-flottant';
    memo.className = 'memo-flottant';
    memo.innerHTML = '<summary aria-label="Mémo"><img alt="" src="data:image/webp;base64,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">Mémo</summary><div class="memo-accueil"><iframe class="memo-formulaire" title="Poser une question à Mémo"></iframe><a class="memo-direct" href="' + assistant + '" target="_blank" rel="noopener">Ouvrir Mémo en plein écran ↗</a></div>';
    document.body.append(memo);
  }
  const button = memo.querySelector('summary');
  const panel = memo.querySelector('.memo-accueil');
  const iframe = memo.querySelector('.memo-formulaire');
  panel.prepend(panel.querySelector('.memo-direct'));
  iframe.loading = 'eager';
  iframe.src = assistant + '?embed=true&memo=accueil';
  button.title = 'Cliquer pour ouvrir Mémo. Faire glisser pour le déplacer.';
  const margin = 12;
  const clamp = (n, max) => Math.max(margin, Math.min(n, max));
  let position;
  try { position = JSON.parse(localStorage.getItem(key)); } catch {}
  function place(x, y) {
    const box = button.getBoundingClientRect();
    position = {x: clamp(x, innerWidth - box.width - margin), y: clamp(y, innerHeight - box.height - margin)};
    Object.assign(memo.style, {left: position.x + 'px', top: position.y + 'px', right: 'auto', bottom: 'auto'});
  }
  function placePanel() {
    const box = button.getBoundingClientRect();
    const below = innerHeight - box.bottom - 20;
    const above = box.top - 20;
    const fitsBelow = below >= above;
    const height = Math.min(540, Math.max(130, fitsBelow ? below : above));
    const y = fitsBelow ? box.bottom + 8 : box.top - height - 8;
    memo.style.setProperty('--memo-panel-y', clamp(y, innerHeight - height - margin) + 'px');
    memo.style.setProperty('--memo-panel-x', clamp(box.right - Math.min(720, innerWidth - 24), innerWidth - Math.min(720, innerWidth - 24) - margin) + 'px');
    memo.style.setProperty('--memo-panel-h', height + 'px');
  }
  function resize() {
    if (Number.isFinite(position?.x) && Number.isFinite(position?.y)) place(position.x, position.y);
    placePanel();
  }
  let drag;
  let suppressClick = false;
  button.addEventListener('pointerdown', event => {
    if (!event.isPrimary || event.button !== 0) return;
    const box = memo.getBoundingClientRect();
    drag = {id:event.pointerId, x:event.clientX, y:event.clientY, left:box.left, top:box.top, moved:false};
  });
  window.addEventListener('pointermove', event => {
    if (drag?.id !== event.pointerId) return;
    const dx = event.clientX - drag.x, dy = event.clientY - drag.y;
    if (!drag.moved && Math.hypot(dx, dy) < 6) return;
    drag.moved = true;
    place(drag.left + dx, drag.top + dy);
    placePanel();
  });
  function endDrag(event) {
    if (drag?.id !== event.pointerId) return;
    if (drag.moved) {
      suppressClick = true;
      setTimeout(() => { suppressClick = false; }, 0);
      try { localStorage.setItem(key, JSON.stringify(position)); } catch {}
    }
    drag = null;
  }
  window.addEventListener('pointerup', endDrag);
  window.addEventListener('pointercancel', endDrag);
  button.addEventListener('click', event => {
    if (suppressClick) event.preventDefault();
  });
  memo.addEventListener('toggle', placePanel);
  window.addEventListener('resize', resize);
  resize();
})();
