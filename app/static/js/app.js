(() => {
  const icons = () => { if (window.lucide?.createIcons) window.lucide.createIcons(); };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', icons);
  else icons();
  window.addEventListener('load', icons);

  const sidebar = document.querySelector('#sidebar');
  const overlay = document.querySelector('#mobileScrim');
  const toggle = document.querySelector('#menuToggle');
  const closeMenu = () => { sidebar?.classList.remove('open'); overlay?.classList.remove('show'); };
  toggle?.addEventListener('click', () => { sidebar?.classList.toggle('open'); overlay?.classList.toggle('show'); });
  overlay?.addEventListener('click', closeMenu);
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') closeMenu();
    if (e.key === '/' && !['INPUT','TEXTAREA','SELECT'].includes(document.activeElement.tagName)) {
      const search = document.querySelector('#candidateSearch');
      if (search) { e.preventDefault(); search.focus(); }
    }
  });
  document.querySelectorAll('.flash-close').forEach(b => b.addEventListener('click', () => b.closest('.flash')?.remove()));
  document.querySelectorAll('[data-confirm]').forEach(el => el.addEventListener('click', e => {
    if (!window.confirm(el.dataset.confirm)) e.preventDefault();
  }));
  document.querySelectorAll('textarea').forEach(el => {
    const counter = document.querySelector(`[data-count-for="${el.id}"]`);
    if (!counter) return;
    const update = () => { counter.textContent = `${el.value.length.toLocaleString()} characters`; };
    el.addEventListener('input', update); update();
  });
  const search = document.querySelector('#candidateSearch');
  search?.addEventListener('input', () => {
    const q = search.value.trim().toLowerCase();
    document.querySelectorAll('#candidateTable tbody tr').forEach(row => {
      row.hidden = !row.dataset.search.includes(q);
    });
  });
  const input = document.querySelector('#resumes');
  const zone = document.querySelector('#dropzone');
  const list = document.querySelector('#filePreview');
  if (input && zone && list) {
    const humanSize = b => b > 1e6 ? `${(b / 1e6).toFixed(1)} MB` : `${Math.ceil(b / 1024)} KB`;
    const update = () => {
      list.replaceChildren();
      [...input.files].forEach(file => {
        const item = document.createElement('div');
        item.className = 'file-item';
        const left = document.createElement('span'); left.className = 'file-item-name';
        const icon = document.createElement('span'); icon.className = 'file-thumb'; icon.textContent = file.name.toLowerCase().endsWith('.pdf') ? 'PDF' : 'DOC';
        const text = document.createElement('span'); text.textContent = file.name;
        left.append(icon, text);
        const size = document.createElement('small'); size.textContent = humanSize(file.size);
        item.append(left, size); list.append(item);
      });
    };
    input.addEventListener('change', update);
    zone.addEventListener('dragover', e => { e.preventDefault(); zone.classList.add('dragging'); });
    zone.addEventListener('dragleave', () => zone.classList.remove('dragging'));
    zone.addEventListener('drop', e => {
      e.preventDefault(); zone.classList.remove('dragging');
      if (e.dataTransfer?.files?.length) { input.files = e.dataTransfer.files; update(); }
    });
    zone.addEventListener('keydown', e => {
      if (e.target !== input && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); input.click(); }
    });
    document.querySelector('#uploadForm')?.addEventListener('submit', e => {
      const files = [...input.files];
      if (files.length > 15 || files.some(f => f.size > 4 * 1024 * 1024 || !/\.(pdf|docx)$/i.test(f.name))) {
        e.preventDefault(); alert('Use at most 15 PDF/DOCX files, max 4 MB each.'); return;
      }
      const button = document.querySelector('#runButton');
      if (button) { button.disabled = true; button.innerText = 'Analyzing documents…'; }
    });
  }
  const compareBoxes = document.querySelectorAll('.compare-option input');
  compareBoxes.forEach(box => box.addEventListener('change', () => {
    const checked = [...compareBoxes].filter(b => b.checked);
    if (checked.length > 3) { box.checked = false; alert('Compare a maximum of three candidates.'); }
  }));
})();
