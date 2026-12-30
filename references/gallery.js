'use strict';
const el = id => document.getElementById(id);
const entries = JSON.parse(el('catalog').textContent);
const groups = ['全部', ...new Set(entries.map(c => c.group))];
const byId = new Map(entries.map(c => [c.id, c]));
const backdrop = {
  F1:'#614742', F2:'#1f1f1f', F3:'#111116', F4:'#010101', F5:'#7f6f63', F6:'#9eb5da',
  B1:'#010101', B2:'#000', B3:'#212528', B5:'#333639', B4:'#5e5e5e',
  I1:'#b8bfd0', I2:'#afa79c', I3:'#aa9971', I4:'#b1b1b1', I5:'#556b47',
  N1:'#303f39', N2:'#ded9d1', N3:'#23212b', N4:'#17181c', N5:'#14171c', N6:'#333639', N7:'#1b1611',
  G1:'#000', G2:'#0f1317', G3:'#010101', G4:'#272a2b', G5:'#211b11', G6:'#333639',
  S1:'#3f4c61', S2:'#1f1a29', S3:'#20212a', S4:'#1f1f23', S5:'#101f2b', S6:'#20261c', S7:'#2a251f'
};
const number = n => String(n).padStart(2, '0');
const label = c => c.id + '  ' + c.title;
function node(type, text, cls = '') {
  const n = document.createElement(type);
  n.className = cls;
  n.textContent = text;
  return n;
}
function showImage(image, background, entry) {
  background.style.setProperty('--art', backdrop[entry.id] || '#263832');
  image.classList.toggle('pixel', entry.group === '物品图标' || Math.max(...entry.size.split('x').map(Number)) < 320);
  image.alt = entry.title;
  image.src = 'collection/' + entry.file;
}
const scopes = {
  featured: c => c.featured,
  new: c => c.batch === '新增',
  first: c => c.batch === '首批',
  motion: c => c.frames > 1
};
const params = new URLSearchParams(location.search);
const pageSize = 24;
let group = groups.includes(params.get('group')) ? params.get('group') : groups[0];
let visible = [], index = 0, page = -1;
el('search').value = params.get('q') || '';
for (const id of ['scope','issue']) {
  const field = el(id);
  field.value = params.get(id) || '';
  if (field.selectedIndex < 0) field.selectedIndex = 0;
}
for (const option of el('scope').options) {
  const n = option.value ? entries.filter(scopes[option.value]).length : entries.length;
  option.textContent += ' ' + n;
}
el('summary').textContent = [entries.length + ' 张参考', (groups.length-1) + ' 个题材',
  entries.filter(scopes.featured).length/2 + ' 组精讲'].join('　·　');
const searchTerms = new Map(entries.map(c => [c.id,
  [c.id, c.title, c.group, c.family, c.original, c.look, c.use].join(' ').toLowerCase()]));
for (const name of groups) {
  const b = node('button', name);
  b.onclick = () => { group = name; filter(); };
  el('groups').append(b);
  if (name === groups[0]) continue;
  for (const id of ['a', 'b', 'studySource']) {
    const optgroup = node('optgroup', '');
    optgroup.label = name;
    for (const c of entries.filter(e => e.group === name)) optgroup.append(new Option(label(c), c.id));
    el(id).append(optgroup);
  }
}
function card(c, i) {
  const button = node('button', '', 'card');
  button.type = 'button';
  button.dataset.id = c.id;
  button.title = c.family + ' · ' + c.original;
  const box = node('span', '', 'thumb');
  const img = new Image();
  img.loading = 'lazy';
  img.decoding = 'async';
  showImage(img, box, c);
  img.alt = '';
  box.append(img);
  const badge = c.copies.length ? '同图' : c.frames > 1 ? '动图' : c.featured ? '精讲' : '';
  if (badge) box.append(node('span', badge, 'badge'));
  const name = node('span', '', 'caption');
  name.append(node('span', c.id, 'ref'), c.title);
  button.append(box, name);
  button.onclick = () => {
    select(i);
    if (el('focus').getBoundingClientRect().top < 0) el('focus').scrollIntoView({block:'start'});
  };
  return button;
}
function renderPage(p) {
  page = p;
  const start = p * pageSize, pages = Math.ceil(visible.length / pageSize);
  const rows = document.createDocumentFragment();
  let lastGroup = '';
  visible.slice(start,start + pageSize).forEach((c,i) => {
    if (group === groups[0] && c.group !== lastGroup) {
      rows.append(node('h3', c.group, 'sectionTitle'));
      lastGroup = c.group;
    }
    rows.append(card(c, i + start));
  });
  el('cards').replaceChildren(rows);
  for (const bar of document.querySelectorAll('.pager')) {
    bar.hidden = pages < 2;
    if (bar.hidden) continue;
    const pageButton = (title, step, disabled) => {
      const button = node('button', title);
      button.disabled = disabled;
      button.onclick = () => {
        select((p + step) * pageSize);
        document.querySelector('.library').scrollIntoView({block:'start'});
      };
      return button;
    };
    bar.replaceChildren(pageButton('上一页', -1, p === 0), node('span', (p+1) + ' / ' + pages),
      pageButton('下一页', 1, p === pages - 1));
  }
}
function remember(c) {
  try {
    const url = new URL(location.href);
    url.search = '';
    if (group !== groups[0]) url.searchParams.set('group', group);
    for (const id of ['scope','issue']) if (el(id).value) url.searchParams.set(id, el(id).value);
    if (el('search').value.trim()) url.searchParams.set('q', el('search').value.trim());
    url.hash = c ? c.id : '';
    history.replaceState(null, '', url);
  } catch { /* Some file browsers restrict local history. */ }
}
function select(i) {
  if (!visible.length) return;
  index = (i + visible.length) % visible.length;
  const c = visible[index];
  const p = Math.floor(index / pageSize);
  if (p !== page) renderPage(p);
  showImage(el('picture'), el('stage'), c);
  for (const key of ['title', 'look', 'use', 'avoid']) el(key).textContent = c[key];
  el('number').textContent = c.id;
  el('category').textContent = c.group + ' · ' + c.family;
  el('tags').replaceChildren(...c.tags.map(t => node('span', t)));
  el('copyNote').hidden = !c.copies.length;
  el('copyNote').textContent = '与 ' + c.copies.join('、') + ' 内容相同，分别保留了来源记录。';
  el('count').textContent = number(index + 1) + ' / ' + number(visible.length);
  el('original').href = 'collection/' + c.file;
  el('original').title = c.original;
  for (const id of ['next','previous']) el(id).disabled = visible.length < 2;
  for (const b of el('cards').querySelectorAll('.card')) b.setAttribute('aria-pressed', String(b.dataset.id === c.id));
  remember(c);
}
function filter(first) {
  const tag = el('issue').value, scope = el('scope').value;
  const query = el('search').value.trim().toLowerCase();
  const words = query.split(/\s+/);
  visible = entries.filter(c => (group === groups[0] || c.group === group) &&
    (!tag || c.tags.includes(tag)) && (!scope || scopes[scope](c)) &&
    words.every(w => searchTerms.get(c.id).includes(w)));
  for (const b of el('groups').children) b.setAttribute('aria-pressed', String(group === b.textContent));
  el('focus').hidden = !visible.length;
  el('nothing').hidden = visible.length > 0;
  el('libraryTitle').textContent = query ? '搜索结果' : group === groups[0] ? '参考图' : group;
  el('total').textContent = visible.length + ' 张';
  page = -1;
  if (!visible.length) {
    renderPage(0);
    remember(null);
    return;
  }
  let chosen = visible.findIndex(c => c.id === first);
  if (chosen < 0 && query) chosen = visible.findIndex(c => c.id.toLowerCase() === query ||
      c.title.toLowerCase().includes(query) || c.original.toLowerCase() === query);
  select(Math.max(0, chosen));
}
for (const id of ['scope','issue']) el(id).onchange = () => filter();
el('search').oninput = () => filter();
el('clear').onclick = el('reset').onclick = () => {
  group = groups[0];
  for (const id of ['scope','issue','search']) el(id).value = '';
  filter();
};
el('previous').onclick = () => select(index - 1);
el('next').onclick = () => select(index + 1);
document.addEventListener('keydown', e => {
  if (document.querySelector('dialog[open]') || ['SELECT','INPUT'].includes(e.target.tagName) ||
      e.ctrlKey || e.shiftKey || e.altKey || e.metaKey) return;
  if (e.key === 'ArrowLeft') select(index - 1);
  if (e.key === 'ArrowRight') select(index + 1);
});
function showSide(id) {
  const entry = byId.get(el(id).value);
  const img = el('image' + id.toUpperCase());
  showImage(img, img.parentNode, entry);
  el('note' + id.toUpperCase()).textContent = entry.look;
  const left = byId.get(el('a').value);
  const hint = el('compareHint');
  hint.hidden = !left.hint || left.partner !== el('b').value;
  hint.textContent = hint.hidden ? '' : left.hint;
}
el('a').onchange = () => showSide('a');
el('b').onchange = () => showSide('b');
el('compare').onclick = () => {
  const left = visible[index];
  el('a').value = left.id;
  el('b').value = left.partner || entries.find(c => c.id !== left.id).id;
  showSide('a');
  showSide('b');
  el('pair').showModal();
  el('pair').querySelector('.sides').scrollTop = 0;
};
el('dismiss').onclick = () => el('pair').close();
let scale = 0;
function fittedScale() {
  const [width, height] = visible[index].size.split('x').map(Number);
  const box = el('enlarged');
  return Math.min(box.clientWidth / width, box.clientHeight / height);
}
function resize(value) {
  const z = el('zoom');
  scale = Math.max(0, Math.min(16, value));
  z.classList.toggle('fit', scale === 0);
  z.style.width = scale ? scale * Number(visible[index].size.split('x')[0]) + 'px' : '';
  z.style.imageRendering = scale ? 'pixelated' : '';
  el('fit').textContent = scale ? scale + '×' : '适配';
  el('fit').title = scale ? '恢复适配' : '原始大小';
  el('minus').disabled = scale === 0 ? fittedScale() <= 1 : scale === 1;
  el('plus').disabled = scale === 0 ? fittedScale() >= 16 : scale === 16;
  const box = el('enlarged');
  box.scrollLeft = (box.scrollWidth - box.clientWidth) / 2;
  box.scrollTop = (box.scrollHeight - box.clientHeight) / 2;
}
el('open').onclick = el('expand').onclick = () => {
  const c = visible[index];
  el('caption').textContent = label(c);
  el('dims').textContent = '展示图 ' + c.size.replace('x', ' × ') + (c.frames > 1 ? ' · 动图' : '');
  showImage(el('zoom'), el('enlarged'), c);
  el('viewer').showModal();
  resize(0);
};
// From fit, step to the next integer zoom in the requested direction.
el('minus').onclick = () => resize(Math.max(1, Math.ceil(scale || fittedScale()) - 1));
el('plus').onclick = () => resize(Math.floor(scale || fittedScale()) + 1);
el('fit').onclick = () => resize(scale ? 0 : 1);
el('close').onclick = () => el('viewer').close();
window.addEventListener('resize', () => {
  if (el('viewer').open && !scale) resize(0);
});
const openWoodLesson = location.hash === '#wood';
filter(openWoodLesson ? 'F6' : location.hash.slice(1).toUpperCase());
