// Optional enhancements. Load with defer or after the figures.
(() => {
  function bindCursor(figure) {
    const input = figure.querySelector('input[type=range]');
    const cursor = figure.querySelector('[data-ds-cursor]');
    const output = figure.querySelector('output');
    if (!input || !cursor || !output) return;
    const {dsOrigin, dsStep, dsUnit = ''} = cursor.dataset;
    function update() {
      const value = input.valueAsNumber;
      cursor.setAttribute('transform', `translate(${Number(dsOrigin) + value * Number(dsStep)} 0)`);
      output.textContent = `${value} ${dsUnit}`.trim();
      input.setAttribute('aria-valuetext', output.textContent);
    }
    update();
    input.addEventListener('input', update);
    input.closest('[data-ds-controls]')?.removeAttribute('hidden');
    return () => input.removeEventListener('input', update);
  }
  window.DatasheetFigures = {bindCursor};
})();
