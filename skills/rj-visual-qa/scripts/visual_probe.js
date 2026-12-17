// Visual probe: evaluate in a page, returns a plain object. Read-only, no network.
// Findings are leads for a human or agent to look at, not verdicts.
(() => {
  const LIMIT = 20;
  const style = el => getComputedStyle(el);
  const label = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') +
    (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : '');
  const text = s => s.trim().replace(/\s+/g, ' ').slice(0, 40);
  const inClosedDetails = el => {
    for (let d = el.closest('details:not([open])'); d; d = d.parentElement && d.parentElement.closest('details:not([open])')) {
      const s = el.closest('summary');
      if (!s || s.parentElement !== d) return true;
    }
    return false;
  };
  const hidden = el => {
    if (el.closest('[hidden], [aria-hidden="true"], template, noscript, script, style, dialog:not([open])') || inClosedDetails(el)) return true;
    for (let a = el; a; a = a.parentElement) {
      const s = style(a);
      if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity < 0.15) return true;
    }
    return false;
  };
  // Sticky and fixed layers cover content on purpose.
  const floating = el => {
    for (let a = el; a && a !== document.body; a = a.parentElement) if (/fixed|sticky/.test(style(a).position)) return true;
    return false;
  };
  const push = (list, item) => { if (list.length < LIMIT) list.push(item); };

  // 1. Visible text boxes, trimmed to what clipping ancestors leave on screen.
  const boxes = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = walker.nextNode());) {
    const el = n.parentElement;
    if (!el || n.nodeValue.trim().length < 2 || hidden(el) || floating(el)) continue;
    const clips = [];
    for (let c = el; c && c !== document.body; c = c.parentElement) {
      const s = style(c);
      if (s.overflowX !== 'visible' || s.overflowY !== 'visible') clips.push(c.getBoundingClientRect());
    }
    const range = document.createRange();
    range.selectNodeContents(n);
    for (const r of range.getClientRects()) {
      let { left, top, right, bottom } = r;
      for (const c of clips) {
        left = Math.max(left, c.left); top = Math.max(top, c.top);
        right = Math.min(right, c.right); bottom = Math.min(bottom, c.bottom);
      }
      if (right - left > 3 && bottom - top > 6) boxes.push({ el, left, top, right, bottom, t: text(n.nodeValue) });
    }
  }

  // 2. Overlapping text, using a grid so large pages stay fast.
  const overlaps = [], grid = new Map(), seen = new Set(), CELL = 120;
  boxes.forEach((b, i) => {
    for (let x = Math.floor(b.left / CELL); x <= Math.floor(b.right / CELL); x++)
      for (let y = Math.floor(b.top / CELL); y <= Math.floor(b.bottom / CELL); y++) {
        const k = x + ':' + y;
        if (!grid.has(k)) grid.set(k, []);
        grid.get(k).push(i);
      }
  });
  for (const ids of grid.values()) for (let a = 0; a < ids.length; a++) for (let b = a + 1; b < ids.length; b++) {
    const p = boxes[ids[a]], q = boxes[ids[b]], key = ids[a] + '-' + ids[b];
    if (seen.has(key)) continue;
    seen.add(key);
    if (p.el === q.el || p.el.contains(q.el) || q.el.contains(p.el)) continue;
    const w = Math.min(p.right, q.right) - Math.max(p.left, q.left);
    const h = Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top);
    if (w <= 2 || h <= 3) continue;
    const small = Math.min((p.right - p.left) * (p.bottom - p.top), (q.right - q.left) * (q.bottom - q.top));
    if (w * h >= 0.25 * small) push(overlaps, `${label(p.el)} "${p.t}" x ${label(q.el)} "${q.t}"`);
  }

  // 3. Text cut off with no ellipsis or line clamp.
  const clipped = [];
  for (const el of document.body.querySelectorAll('*')) {
    if (el.children.length > 3 || !el.textContent.trim() || hidden(el)) continue;
    const s = style(el);
    if (s.textOverflow === 'ellipsis' || (s.webkitLineClamp && s.webkitLineClamp !== 'none')) continue;
    if (el.clientWidth < 2 || el.clientHeight < 2) continue; // screen-reader-only text
    if (/hidden|clip/.test(s.overflowX) && el.scrollWidth > el.clientWidth + 2) push(clipped, `${label(el)} "${text(el.textContent)}" width ${el.scrollWidth}>${el.clientWidth}`);
    else if (/hidden|clip/.test(s.overflowY) && el.scrollHeight > el.clientHeight + 4) push(clipped, `${label(el)} "${text(el.textContent)}" height ${el.scrollHeight}>${el.clientHeight}`);
  }

  // 4. Controls: accessible name present, tap target at least 24 px.
  const unnamed = [], smallTargets = [];
  for (const el of document.querySelectorAll('button, a[href], input:not([type=hidden]), select, textarea')) {
    if (hidden(el)) continue;
    const by = (el.getAttribute('aria-labelledby') || '').split(/\s+/).filter(Boolean).map(i => document.getElementById(i)).filter(Boolean);
    const name = el.getAttribute('aria-label') || by.map(e => e.textContent).join(' ') || el.title ||
      (el.labels && [...el.labels].map(l => l.textContent).join(' ')) ||
      (/^(submit|button|reset|image)$/.test(el.type) && el.tagName === 'INPUT' ? el.value || el.alt || el.type : '') ||
      (/^(A|BUTTON)$/.test(el.tagName) ? el.textContent + [...el.querySelectorAll('img[alt], svg title')].map(i => i.alt || i.textContent).join(' ') : '');
    if (!name.trim()) push(unnamed, label(el));
    const r = el.getBoundingClientRect();
    const inline = el.tagName === 'A' && style(el).display === 'inline';
    if (!inline && r.width && r.height && (r.width < 24 || r.height < 24)) push(smallTargets, `${label(el)} ${Math.round(r.width)}x${Math.round(r.height)}`);
  }

  // 5. Page-level: sideways scroll, broken images, empty band above the footer.
  const root = document.documentElement;
  const brokenImages = [...document.images].filter(i => i.complete && !i.naturalWidth && i.getAttribute('src') && !hidden(i)).slice(0, LIMIT).map(label);
  const footer = [...document.querySelectorAll('footer')].filter(f => !f.closest('article, section')).pop();
  let emptyAboveFooter = 0;
  if (footer && !hidden(footer)) {
    const top = footer.getBoundingClientRect().top;
    const above = boxes.filter(b => !footer.contains(b.el)).map(b => b.bottom)
      .concat([...document.querySelectorAll('img, svg, canvas, video, iframe')].filter(e => !footer.contains(e) && !hidden(e)).map(e => e.getBoundingClientRect().bottom))
      .filter(b => b <= top + 1);
    emptyAboveFooter = above.length ? Math.round(top - Math.max(...above)) : 0;
  }
  return {
    url: location.pathname, viewport: innerWidth + 'x' + innerHeight, textBoxes: boxes.length,
    sidewaysScroll: Math.max(0, root.scrollWidth - root.clientWidth),
    overlaps, clipped, unnamed, smallTargets, brokenImages,
    emptyAboveFooter: emptyAboveFooter > 300 ? emptyAboveFooter : 0,
  };
})()
