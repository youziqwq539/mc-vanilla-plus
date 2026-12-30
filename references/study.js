'use strict';

// Local files stay in this dialog. The gallery's two-reference viewer is independent.
(() => {
  const dialog = el('proof'), source = el('studySource');
  const modes = [...dialog.querySelectorAll('[data-mode]')];
  const slots = ['draft', 'repair'].map(id => ({
    well: el(id).querySelector('.proofWell'),
    picker: el(id).querySelector('input'), button: el(id).querySelector('button'),
    caption: el(id).querySelector('.fileRow span'), version: 0, file: null
  }));
  let lesson = false, mode = 'fit';

  function swatch(index) {
    const [name, rows] = exercises[index];
    const canvas = document.createElement('canvas');
    canvas.width = rows[0].length;
    canvas.height = rows.length;
    canvas.setAttribute('aria-label', name);
    const ctx = canvas.getContext('2d');
    rows.forEach((line, y) => [...line].forEach((n, x) => {
      ctx.fillStyle = colors.oak[Number(n) - 1];
      ctx.fillRect(x, y, 1, 1);
    }));
    return {name, image: canvas, width: canvas.width, height: canvas.height};
  }
  const samples = [swatch(1), swatch(2)];

  function showNotes() {
    const card = byId.get(lesson ? 'F6' : source.value);
    showImage(el('studyImage'), el('studyImage').parentElement, card);
    el('studyOriginal').href = 'collection/' + card.file;
    el('aim').textContent = lesson ? '练习 · 把散在木面上的五个亮点收成一段亮沿。'
      : '选好参考部位，用同机位、同光照的两版图检查变化。';
    el('studyLook').textContent = lesson ? '看三块靠背板。钉位整齐，浅木纹顺着长边延伸，起止各不相同。' : card.look;
    el('studyUse').textContent = lesson ? '五个亮点互相断开。先找它们落在哪几行，再看木面最需要转折的边。' : '试做一处 · ' + card.use;
    el('studyCheck').textContent = lesson ? '顶行四格相连，暗纹在中间错开。底行的接缝属于下框，换成平铺木板时要去掉。' : '复查偏差 · ' + card.avoid;
    el('proofHint').textContent = lesson ? '试片用橡木第 2–4 色。切到「原大」看亮沿和接缝还能否分开。'
      : '只在本机预览，关闭对照即清除。同尺寸大图可在「原大」下同步滚动。3 × 3 仅用于单格方块。';
  }

  // Use the same scaling rule for both versions. Integer zoom keeps texels intact.
  function sizePanel(slot) {
    const {well, shown, grid} = slot;
    if (!shown || !grid) return;
    const n = mode === 'tile' ? 3 : 1;
    const {width, height} = shown;
    const fit = Math.min(...slots.map(s => s.well.clientWidth / (width * n)), well.clientHeight / (height * n));
    const scale = mode === 'actual' ? 1 : fit >= 1 ? Math.floor(fit) : fit;
    grid.style.width = Math.max(1, Math.floor(width * scale)) * n + 'px';
    grid.style.height = Math.max(1, Math.floor(height * scale)) * n + 'px';
    grid.classList.toggle('pixel', scale >= 1);
  }
  function render() {
    const [first, last] = slots.map(s => s.file);
    modes.forEach(b => {
      b.setAttribute('aria-pressed', String(mode === b.dataset.mode));
      b.hidden = lesson && b.dataset.mode === 'tile';
    });
    el('forget').hidden = lesson || !(first || last);
    const mismatch = first && last && (first.width !== last.width || first.height !== last.height);
    el('proofStatus').textContent = !lesson && mismatch
      ? '两版尺寸不同。先核对取景和导出倍率，避免把缩放差异当成画法变化。' : '';
    slots.forEach((slot, i) => {
      const {well, caption, button} = slot;
      const file = slot.shown = lesson ? samples[i] : slot.file;
      button.hidden = lesson;
      button.textContent = file ? '换图' : '选图';
      caption.textContent = file ? file.name + ' · ' + file.width + ' × ' + file.height : 'PNG / JPG / WebP / GIF';
      caption.title = caption.textContent;
      if (!file) {
        const choose = node('button', i ? '＋ 选择返修稿' : '＋ 选择初稿', 'choose');
        choose.onclick = () => slot.picker.click();
        well.replaceChildren(choose);
        return;
      }
      const tiled = mode === 'tile';
      const grid = slot.grid = node('div', '', tiled ? 'preview tiled' : 'preview');
      grid.append(file.image);
      if (tiled) {
        for (let k = 1; k < 9; ++k) {
          const copy = file.image.cloneNode();
          copy.alt = '';
          grid.append(copy);
        }
      }
      well.replaceChildren(grid);
      sizePanel(slot);
      well.scrollTop = (well.scrollHeight - well.clientHeight) / 2;
      well.scrollLeft = (well.scrollWidth - well.clientWidth) / 2;
    });
  }
  function forget(slot) {
    slot.version++;
    if (slot.file) URL.revokeObjectURL(slot.file.image.src);
    slot.file = slot.grid = slot.shown = null;
    slot.picker.value = '';
    slot.well.replaceChildren();
    slot.caption.textContent = slot.caption.title = '';
  }

  for (const slot of slots) {
    new ResizeObserver(() => slots.forEach(sizePanel)).observe(slot.well);
    const other = slots.find(s => s !== slot);
    slot.well.onscroll = () => {
      if (mode !== 'actual' || lesson || !slot.file || !other.file ||
          slot.file.width !== other.file.width || slot.file.height !== other.file.height) return;
      other.well.scrollLeft = slot.well.scrollLeft;
      other.well.scrollTop = slot.well.scrollTop;
    };
    slot.button.onclick = () => slot.picker.click();
    slot.picker.onchange = async () => {
      const file = slot.picker.files[0];
      if (!file) return;
      slot.picker.value = '';
      const token = ++slot.version;
      const url = URL.createObjectURL(file);
      try {
        if (!/\.(png|jpe?g|webp|gif)$/i.test(file.name)) throw new Error();
        const image = new Image();
        image.alt = file.name;
        image.src = url;
        await image.decode();
        if (token !== slot.version || !dialog.open) return;
        forget(slot);
        slot.file = {name: file.name, image, width: image.naturalWidth, height: image.naturalHeight};
        render();
      } catch {
        if (token === slot.version) el('proofStatus').textContent = '无法读取该图片。请选择有效的 PNG、JPG、WebP 或 GIF。';
      } finally {
        if (slot.file?.image.src !== url) URL.revokeObjectURL(url);
      }
    };
  }
  function display(isLesson) {
    lesson = isLesson;
    mode = 'fit';
    el('demo').textContent = lesson ? '回到我的试稿' : '看木面练习';
    source.disabled = lesson;
    source.value = lesson ? 'F6' : source.dataset.chosen;
    showNotes();
    render();
  }
  function open(isLesson) {
    source.dataset.chosen = visible[index].id;
    dialog.showModal();
    dialog.querySelector('.proofBody').scrollTop = 0;
    display(isLesson);
  }
  modes.forEach(b => b.onclick = () => { mode = b.dataset.mode; render(); });
  source.onchange = () => { source.dataset.chosen = source.value; showNotes(); };
  el('study').onclick = () => open(false);
  el('demo').onclick = () => display(!lesson);
  el('forget').onclick = () => { slots.forEach(forget); render(); };
  el('closeProof').onclick = () => dialog.close();
  dialog.onclose = () => slots.forEach(forget);
  if (openWoodLesson && visible.length) open(true);
})();
