/* Live table filtering for Molecular Toolkit handbooks and Glossary pages. */
(() => {
  function initToolkitFilter() {
    const containers = document.querySelectorAll('.toolkit-search-bar');
    if (!containers.length) return;
    containers.forEach(box => {
      const input = box.querySelector('input[type="search"]');
      const status = box.querySelector('[data-role="count"]');
      const article = box.closest('article') || document;
      const rows = Array.from(article.querySelectorAll('table tbody tr'));
      if (!input || !rows.length) return;

      function update() {
        const q = input.value.trim().toLowerCase();
        let visible = 0;
        rows.forEach(row => {
          const match = !q || row.textContent.toLowerCase().includes(q);
          row.hidden = !match;
          if (match) visible += 1;
        });
        if (status) {
          status.textContent = q ? `匹配条目：${visible} / ${rows.length}` : `当前共收录 ${rows.length} 条目，支持按名称、序列基序、功能或物种实时检索。`;
        }
      }
      input.addEventListener('input', update);
      update();
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initToolkitFilter);
  else initToolkitFilter();
})();
