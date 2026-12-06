(() => {
  'use strict';
  const button = document.getElementById('menu-toggle');
  const menu = document.getElementById('section-menu');
  function closeMenu() { menu.hidden = true; button.setAttribute('aria-expanded', 'false'); }
  button.addEventListener('click', () => {
    menu.hidden = !menu.hidden;
    button.setAttribute('aria-expanded', String(!menu.hidden));
  });
  menu.addEventListener('click', e => { if (e.target.closest('a')) closeMenu(); });
  document.addEventListener('click', e => { if (!menu.contains(e.target) && !button.contains(e.target)) closeMenu(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && !menu.hidden) { closeMenu(); button.focus(); } });
  let previouslyOpen = [];
  window.addEventListener('beforeprint', () => {
    previouslyOpen = [...document.querySelectorAll('details')].filter(d => d.open);
    document.querySelectorAll('details').forEach(d => { d.open = true; });
  });
  window.addEventListener('afterprint', () => {
    document.querySelectorAll('details').forEach(d => { d.open = previouslyOpen.includes(d); });
  });
  // Дополнительный масштаб в существующем просмотрщике; другие презентации не меняем.
  const dialog = document.getElementById('photo-dialog');
  const image = document.getElementById('photo-large');
  const tools = document.createElement('div');
  tools.className = 'photo-zoom-tools';
  tools.innerHTML = '<button type="button" data-zoom="out" aria-label="Уменьшить изображение">−</button><output id="photo-zoom-value" aria-live="polite">1×</output><button type="button" data-zoom="in" aria-label="Увеличить изображение">+</button><label for="photo-zoom-range">Масштаб</label><input id="photo-zoom-range" type="range" min="1" max="6" step="0.1" value="1"><button type="button" data-zoom="fit">Вписать целиком</button>';
  const viewport = document.createElement('div');
  viewport.className = 'photo-zoom-viewport';
  viewport.tabIndex = 0;
  viewport.setAttribute('role', 'region');
  viewport.setAttribute('aria-label', 'Изображение с увеличением. Плюс и минус — масштаб, стрелки — перемещение, ноль — показать целиком.');
  const canvas = document.createElement('div');
  canvas.className = 'photo-zoom-canvas';
  image.before(tools, viewport);
  viewport.append(canvas);
  canvas.append(image);
  const help = document.createElement('p');
  help.className = 'photo-zoom-help';
  help.textContent = 'Увеличение: + / −, колесо мыши или два пальца. Перемещение: перетащите картинку. 1× — изображение целиком; при сильном увеличении качество зависит от исходного файла.';
  viewport.after(help);
  const range = tools.querySelector('input');
  const output = tools.querySelector('output');
  let scale = 1, fitWidth = 1, fitHeight = 1;
  let canvasWidth = 1, canvasHeight = 1, imageWidth = 1, imageHeight = 1;
  const pointers = new Map();
  let gesture = null;

  function layout() {
    imageWidth = fitWidth * scale;
    imageHeight = fitHeight * scale;
    canvasWidth = Math.max(viewport.clientWidth, imageWidth);
    canvasHeight = Math.max(viewport.clientHeight, imageHeight);
    canvas.style.width = `${canvasWidth}px`;
    canvas.style.height = `${canvasHeight}px`;
    Object.assign(image.style, {
      width: `${imageWidth}px`, height: `${imageHeight}px`,
      left: `${(canvasWidth-imageWidth)/2}px`, top: `${(canvasHeight-imageHeight)/2}px`
    });
    range.value = scale;
    range.setAttribute('aria-valuetext', `${Math.round(scale*100)} процентов от размера целиком`);
    output.textContent = `${Number(scale.toFixed(1))}×`;
    tools.querySelector('[data-zoom="out"]').disabled = scale <= 1;
    tools.querySelector('[data-zoom="in"]').disabled = scale >= 6;
    viewport.classList.toggle('is-zoomed', scale > 1);
  }
  function zoom(value, x=viewport.clientWidth/2, y=viewport.clientHeight/2) {
    if (!dialog.open || !image.naturalWidth) return;
    const u = (viewport.scrollLeft+x-(canvasWidth-imageWidth)/2)/imageWidth;
    const v = (viewport.scrollTop+y-(canvasHeight-imageHeight)/2)/imageHeight;
    scale = Math.max(1, Math.min(6, value));
    layout();
    viewport.scrollLeft = u*imageWidth+(canvasWidth-imageWidth)/2-x;
    viewport.scrollTop = v*imageHeight+(canvasHeight-imageHeight)/2-y;
  }
  function fit(reset=true) {
    if (!dialog.open || !image.naturalWidth || !viewport.clientWidth) return;
    const ratio = Math.min(viewport.clientWidth/image.naturalWidth, viewport.clientHeight/image.naturalHeight);
    fitWidth = image.naturalWidth*ratio;
    fitHeight = image.naturalHeight*ratio;
    if (reset) scale = 1;
    layout();
    viewport.scrollLeft = (canvasWidth-viewport.clientWidth)/2;
    viewport.scrollTop = (canvasHeight-viewport.clientHeight)/2;
  }
  image.addEventListener('load', () => fit());
  document.querySelectorAll('.photo-open').forEach(link => {
    link.addEventListener('click', () => requestAnimationFrame(() => {
      if (dialog.open && image.complete) fit();
    }));
  });
  new ResizeObserver(() => fit(false)).observe(viewport);
  tools.addEventListener('click', e => {
    const action = e.target.closest('[data-zoom]')?.dataset.zoom;
    if (action === 'fit') fit();
    if (action === 'in') zoom(scale*1.4);
    if (action === 'out') zoom(scale/1.4);
  });
  range.addEventListener('input', () => zoom(Number(range.value)));
  viewport.addEventListener('wheel', e => {
    e.preventDefault();
    const rect = viewport.getBoundingClientRect();
    zoom(scale*Math.exp(-Math.max(-100,Math.min(100,e.deltaY))*.004),e.clientX-rect.left,e.clientY-rect.top);
  }, {passive:false});
  image.draggable = false;
  function beginGesture() {
    const points = [...pointers.values()];
    if (points.length === 1) gesture = {x:points[0].x,y:points[0].y,left:viewport.scrollLeft,top:viewport.scrollTop};
    else if (points.length >= 2) gesture = {distance:Math.hypot(points[1].x-points[0].x,points[1].y-points[0].y),scale};
    else gesture = null;
  }
  viewport.addEventListener('pointerdown', e => {
    if (e.button !== 0) return;
    pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
    viewport.setPointerCapture(e.pointerId);
    viewport.classList.add('is-dragging');
    beginGesture();
  });
  viewport.addEventListener('pointermove', e => {
    if (!pointers.has(e.pointerId)) return;
    pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
    const points = [...pointers.values()];
    if (points.length >= 2 && gesture?.distance) {
      const rect = viewport.getBoundingClientRect();
      zoom(gesture.scale*Math.hypot(points[1].x-points[0].x,points[1].y-points[0].y)/gesture.distance,
        (points[0].x+points[1].x)/2-rect.left,(points[0].y+points[1].y)/2-rect.top);
    } else if (gesture && points.length === 1) {
      viewport.scrollLeft = gesture.left-(e.clientX-gesture.x);
      viewport.scrollTop = gesture.top-(e.clientY-gesture.y);
    }
  });
  function endPointer(e) {
    pointers.delete(e.pointerId);
    if (!pointers.size) viewport.classList.remove('is-dragging');
    beginGesture();
  }
  ['pointerup','pointercancel','lostpointercapture'].forEach(name=>viewport.addEventListener(name,endPointer));
  viewport.addEventListener('keydown', e => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (['+','=','-','0','ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)) e.preventDefault();
    if (['+','='].includes(e.key)) zoom(scale*1.4);
    if (e.key === '-') zoom(scale/1.4);
    if (e.key === '0') fit();
    const moves = {ArrowLeft:[-70,0],ArrowRight:[70,0],ArrowUp:[0,-70],ArrowDown:[0,70]};
    if (moves[e.key]) viewport.scrollBy(...moves[e.key]);
  });
  dialog.addEventListener('close', () => {
    pointers.clear();gesture = null;viewport.classList.remove('is-dragging');scale = 1;
  });
})();
