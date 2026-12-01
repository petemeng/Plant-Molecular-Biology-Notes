/* Inspect published paper figures, Wikimedia structural models, and textbook illustrations at readable magnification. */
(() => {
  function initPaperFigures() {
    const figures = document.querySelectorAll('img.paper-figure, img.commons-figure, img.textbook-figure, .md-typeset article img');
    if (!figures.length || !window.HTMLDialogElement) return;

    const dialog = document.createElement('dialog');
    dialog.className = 'paper-viewer';
    dialog.setAttribute('aria-label', '原图与科学插图放大阅读');
    dialog.innerHTML = '<div class="paper-viewer-toolbar"><button type="button" data-action="fit">适合窗口</button><button type="button" data-action="in">＋ 放大</button><button type="button" data-action="out">－ 缩小</button><span class="paper-viewer-scale" aria-live="polite"></span><button type="button" data-action="close" aria-label="关闭大图">关闭 ×</button></div><p class="paper-viewer-caption"></p><div class="paper-viewer-canvas" tabindex="0" aria-label="高清原图，可滚动查看细节"><img alt=""></div>';
    document.body.append(dialog);
    const canvas = dialog.querySelector('.paper-viewer-canvas');
    const large = canvas.querySelector('img');
    const caption = dialog.querySelector('.paper-viewer-caption');
    const status = dialog.querySelector('.paper-viewer-scale');
    let scale = 1;
    let opener;
    let previousOverflow = '';

    function render() {
      const baseW = large.naturalWidth || 1200;
      large.style.width = `${Math.round(baseW * scale)}px`;
      status.textContent = `${Math.round(scale * 100)}%`;
    }
    function fit() {
      const baseW = large.naturalWidth || 1200;
      const baseH = large.naturalHeight || 720;
      scale = Math.min(1.15, (canvas.clientWidth - 24) / baseW, (canvas.clientHeight - 24) / baseH);
      if (scale <= 0 || !Number.isFinite(scale)) scale = 1;
      render();
      canvas.scrollTo(0, 0);
    }
    large.addEventListener('load', fit);
    dialog.addEventListener('click', event => {
      const action = event.target.closest('[data-action]')?.dataset.action;
      if (action === 'close') dialog.close();
      if (action === 'fit') fit();
      if (action === 'in') { scale = Math.min(4, scale * 1.4); render(); }
      if (action === 'out') { scale = Math.max(0.2, scale / 1.4); render(); }
      if (event.target === dialog) {
        const bounds = dialog.getBoundingClientRect();
        if (event.clientX < bounds.left || event.clientX > bounds.right || event.clientY < bounds.top || event.clientY > bounds.bottom) dialog.close();
      }
    });
    dialog.addEventListener('close', () => {
      document.body.style.overflow = previousOverflow;
      opener?.focus({ preventScroll: true });
    });
    figures.forEach(img => {
      if (img.closest('.paper-figure-open')) return;
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'paper-figure-open';
      button.setAttribute('aria-label', `放大查看原图：${img.alt || '科学图谱'}`);
      button.title = '点击放大查看高清原图';
      img.before(button);
      button.append(img);
      button.addEventListener('click', () => {
        opener = button;
        caption.textContent = img.alt || '';
        large.alt = img.alt || '';
        large.src = img.currentSrc || img.src;
        previousOverflow = document.body.style.overflow;
        document.body.style.overflow = 'hidden';
        dialog.showModal();
        if (large.complete) fit();
      });
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initPaperFigures);
  else initPaperFigures();
})();
