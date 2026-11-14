/* Small self-hosted line icon set. No account, build step, external CDN, or tracking. */
(() => {
  const paths = {
    'user-round':'<circle cx="12" cy="8" r="4"/><path d="M5 21v-2a7 7 0 0 1 14 0v2"/>',
    'user-round-plus':'<circle cx="9" cy="8" r="4"/><path d="M2 21v-2a7 7 0 0 1 13-3m2-1h6m-3-3v6"/>',
    'ticket':'<path d="M3 8a2 2 0 0 0 2-2h14a2 2 0 0 0 2 2v3a2 2 0 0 0 0 4v3a2 2 0 0 0-2 2H5a2 2 0 0 0-2-2v-3a2 2 0 0 0 0-4V8Z"/><path d="M13 6v12"/>',
    'log-out':'<path d="M10 17l5-5-5-5m5 5H3"/><path d="M12 3h6a3 3 0 0 1 3 3v12a3 3 0 0 1-3 3h-6"/>',
    'file-pen-line':'<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h7M14 2v6h6M14 2l6 6M9 13h3m-3 4h2"/><path d="m14 20 5.7-5.7a1.5 1.5 0 0 1 2.1 2.1L16.1 22H14z"/>',
    'file-search-2':'<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h7M14 2v6h6M14 2l6 6"/><circle cx="15" cy="16" r="4"/><path d="m18 19 4 4"/>',
    'search-x':'<circle cx="11" cy="11" r="7"/><path d="m16 16 5 5M9 9l4 4m0-4-4 4"/>',
    'pencil-line':'<path d="m14 6 4 4M3 21l4.5-1 12-12a2.8 2.8 0 0 0-4-4l-12 12zM3 21h18"/>',
    'sun-moon':'<path d="M12 2v2m0 16v2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M2 12h2m16 0h2M4.9 19.1l1.4-1.4"/><circle cx="12" cy="12" r="4"/><path d="M17 3a7 7 0 1 1-7 12 7 7 0 0 0 7-12Z"/>',
    'list-checks':'<path d="m3 6 2 2 3-3M11 7h10m-18 9 2 2 3-3m3 2h10"/>',
    'shield-alert':'<path d="m12 22 1-.4C18 19.5 21 16 21 11V5l-9-3-9 3v6c0 5 3 8.5 8 10.6z"/><path d="M12 7v6m0 4h.01"/>',
    'wand-sparkles':'<path d="m4 20 12-12 4 4L8 24M14 4l1 2 2 1-2 1-1 2-1-2-2-1 2-1 1-2M19 17l1 1.5 2 1-2 1-1 2-1-2-2-1 2-1 1-1.5"/>',
    'minus':'<path d="M5 12h14"/>',
    'palette':'<path d="M12 3a9 9 0 0 0 0 18h2a2 2 0 0 0 1.6-3.2 2 2 0 0 1 1.6-3.2H18A4 4 0 0 0 22 11a10 10 0 0 0-10-8Z"/><circle cx="7.5" cy="10" r="1"/><circle cx="10" cy="6.5" r="1"/><circle cx="15" cy="7.5" r="1"/>',
    'brain-circuit':'<path d="M12 7a4 4 0 0 0-7-2.5A4.5 4.5 0 0 0 3.4 12 4.5 4.5 0 0 0 5 19.5 4 4 0 0 0 12 17V7Zm0 0a4 4 0 0 1 7-2.5A4.5 4.5 0 0 1 20.6 12 4.5 4.5 0 0 1 19 19.5a4 4 0 0 1-7-2.5"/><path d="M8 8h2m4 8h2M6 13h4m4-3h4M10 8v5m4-3v6"/>',
    'layout-dashboard':'<rect x="3" y="3" width="7" height="9" rx="1"/><rect x="14" y="3" width="7" height="5" rx="1"/><rect x="14" y="12" width="7" height="9" rx="1"/><rect x="3" y="16" width="7" height="5" rx="1"/>',
    'briefcase-business':'<rect x="3" y="7" width="18" height="14" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 12h18m-11 0v2h4v-2"/>',
    'cloud-upload':'<path d="M12 16V7m-4 4 4-4 4 4"/><path d="M20 16a4 4 0 0 0-2-7.5A6 6 0 0 0 6 9a4.5 4.5 0 0 0-2 8h3m10 0h2"/>',
    'users-round':'<circle cx="9" cy="8" r="3"/><path d="M3 21v-2a6 6 0 0 1 12 0v2M17 5a3 3 0 0 1 0 6m4 10v-2a5 5 0 0 0-4-4.9"/>',
    'columns-3':'<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M9 4v16m6-16v16"/>',
    'flask-conical':'<path d="M9 3h6m-5 0v6L4 19a2 2 0 0 0 1.7 3h12.6a2 2 0 0 0 1.7-3L14 9V3M7 16h10"/>',
    'shield-check':'<path d="m12 22 1-.4C18 19.5 21 16 21 11V5l-9-3-9 3v6c0 5 3 8.5 8 10.6z"/><path d="m8 12 3 3 5-5"/>',
    'file-chart-column':'<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8zM14 2v6h6M8 18v-3m4 3v-6m4 6v-4"/>',
    'file-spreadsheet':'<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8zM14 2v6h6M8 13h8M8 17h8m-4-8v12"/>',
    'settings-2':'<path d="M4 7h16M4 17h16"/><circle cx="9" cy="7" r="2" fill="currentColor" stroke="none"/><circle cx="16" cy="17" r="2" fill="currentColor" stroke="none"/>',
    'chevron-right':'<path d="m9 18 6-6-6-6"/>',
    'chevrons-up-down':'<path d="m7 10 5-5 5 5m-10 4 5 5 5-5"/>',
    'arrow-up-right':'<path d="M7 17 17 7M7 7h10v10"/>',
    'arrow-right':'<path d="M5 12h14m-6-6 6 6-6 6"/>',
    'arrow-left':'<path d="M19 12H5m6-6-6 6 6 6"/>',
    'plus':'<path d="M12 5v14M5 12h14"/>',
    'plus-circle':'<circle cx="12" cy="12" r="9"/><path d="M12 8v8m-4-4h8"/>',
    'file-plus-2':'<path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9l-7-7zm0 0v7h7M12 13v6m-3-3h6"/>',
    'files':'<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M16 8V5a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h2"/>',
    'scan-search':'<path d="M4 9V5a1 1 0 0 1 1-1h4m6 0h4a1 1 0 0 1 1 1v4M4 15v4a1 1 0 0 0 1 1h4"/><circle cx="13" cy="13" r="4"/><path d="m16 16 4 4"/>',
    'chart-no-axes-combined':'<path d="m3 17 6-6 4 4 8-8M17 7h4v4M3 21h18"/>',
    'sparkles':'<path d="m12 3 1.7 5.3L19 10l-5.3 1.7L12 17l-1.7-5.3L5 10l5.3-1.7L12 3ZM4 18l1 2 2 1-2 1-1 2-1-2-2-1 2-1 1-2ZM20 1l1 2 2 1-2 1-1 2-1-2-2-1 2-1 1-2Z"/>',
    'lightbulb':'<path d="M9 18h6m-5 4h4m-7-8a7 7 0 1 1 10 0c-1.4 1.3-2 2.3-2 4H9c0-1.7-.7-2.8-2-4Z"/>',
    'menu':'<path d="M4 6h16M4 12h16M4 18h16"/>',
    'check-circle-2':'<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
    'alert-circle':'<circle cx="12" cy="12" r="9"/><path d="M12 7v6m0 4h.01"/>',
    'download':'<path d="M12 3v12m-5-5 5 5 5-5M4 17v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3"/>',
    'lock-keyhole':'<rect x="4" y="10" width="16" height="12" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3m-4 5v3"/>',
    'file-type':'<path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9zM13 2v7h7M8 15h8m-8 3h5"/>',
    'file-text':'<path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9zM13 2v7h7M8 13h8M8 17h8"/>',
    'folder-open':'<path d="M3 8V5a2 2 0 0 1 2-2h5l2 3h7a2 2 0 0 1 2 2v3M2 12h20l-3 9H5z"/>',
    'info':'<circle cx="12" cy="12" r="9"/><path d="M12 11v6m0-10h.01"/>',
    'clock-3':'<circle cx="12" cy="12" r="9"/><path d="M12 7v5h4"/>',
    'search':'<circle cx="11" cy="11" r="7"/><path d="m16 16 5 5"/>',
    'user-round-check':'<circle cx="9" cy="8" r="3"/><path d="M3 20a6 6 0 0 1 12-2m2-3 2 2 3-4"/>',
    'user-round-x':'<circle cx="9" cy="8" r="3"/><path d="M3 20a6 6 0 0 1 12-2m2-3 5 5m0-5-5 5"/>',
    'file-lock-2':'<path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h6m1-20v7h7M13 2l7 7"/><rect x="13" y="16" width="9" height="6" rx="1"/><path d="M15 16v-2a2.5 2.5 0 0 1 5 0v2"/>',
    'mail':'<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    'scan-face':'<path d="M4 8V5a1 1 0 0 1 1-1h3m8 0h3a1 1 0 0 1 1 1v3M4 16v3a1 1 0 0 0 1 1h3m8 0h3a1 1 0 0 0 1-1v-3M9 10h.01m6 0h.01M9 14a4 4 0 0 0 6 0"/>',
    'list-filter':'<path d="M4 6h16M7 12h10m-7 6h4"/>',
    'circle-dot':'<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3"/>',
    'database':'<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14c0 1.7 4 3 9 3s9-1.3 9-3V5M3 12c0 1.7 4 3 9 3s9-1.3 9-3"/>',
    'trash-2':'<path d="M4 7h16M9 7V4h6v3M6 7l1 14h10l1-14M10 11v6m4-6v6"/>',
    'eye':'<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/>',
    'check':'<path d="m5 12 4 4L19 6"/>',
    'atom':'<ellipse cx="12" cy="12" rx="10" ry="4"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(60 12 12)"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(-60 12 12)"/><circle cx="12" cy="12" r="1"/>',
    'sigma':'<path d="M18 4H6l7 8-7 8h12"/>',
    'waypoints':'<circle cx="5" cy="5" r="2"/><circle cx="19" cy="7" r="2"/><circle cx="9" cy="19" r="2"/><path d="m7 6 10 1M6 7l2 10m9-8-7 8"/>',
    'trees':'<path d="m6 4-4 7h8zM6 11v10M17 3l-5 9h10zM17 12v9m-7 0h14"/>',
    'network':'<circle cx="12" cy="4" r="2"/><circle cx="4" cy="19" r="2"/><circle cx="20" cy="19" r="2"/><circle cx="12" cy="12" r="2"/><path d="M12 6v4M10 13l-5 4m9-4 5 4"/>',
  };
  const SVG_NS = 'http://www.w3.org/2000/svg';
  window.lucide = {createIcons() {
    document.querySelectorAll('[data-lucide]').forEach(node => {
      const name = node.getAttribute('data-lucide');
      const svg = document.createElementNS(SVG_NS, 'svg');
      svg.setAttribute('viewBox','0 0 24 24');
      svg.setAttribute('width','24'); svg.setAttribute('height','24');
      svg.setAttribute('fill','none'); svg.setAttribute('stroke','currentColor');
      svg.setAttribute('stroke-width','1.8'); svg.setAttribute('stroke-linecap','round');
      svg.setAttribute('stroke-linejoin','round'); svg.setAttribute('aria-hidden','true');
      svg.innerHTML = paths[name] || '<circle cx="12" cy="12" r="8"/>';
      node.replaceWith(svg);
    });
  }};
})();
