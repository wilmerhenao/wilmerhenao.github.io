'use strict';

const dialog = document.querySelector('dialog');
const copyButton = document.querySelector('#copy');
const snippet = dialog.querySelector('pre');
const feedback = copyButton.querySelector('span');
if (dialog.showModal) {
  document.querySelectorAll('.cite').forEach(link => {
    link.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      feedback.textContent = 'Copy BibTeX';
      dialog.querySelector('#citation').textContent = link.dataset.citation;
      dialog.querySelector('#bibfile').href = link.href;
      snippet.textContent = link.dataset.bib + '\n';
      dialog.showModal();
    });
  });
  copyButton.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(snippet.textContent);
      feedback.textContent = 'Copied';
    } catch {
      const range = document.createRange();
      range.selectNodeContents(snippet);
      document.getSelection().removeAllRanges();
      document.getSelection().addRange(range);
      feedback.textContent = 'Selected for copying';
    }
  });
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const r = dialog.getBoundingClientRect();
    if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) dialog.close();
  });
}

// The paper and its table remain available if the enhancement cannot load.
const interactive = document.querySelector('#interactive');
if (interactive) {
  fetch('learning.json').then(response => {
    if (!response.ok) throw Error('Unavailable curve data');
    return response.json();
  }).then(drawLearningCurves).catch(() => { interactive.hidden = true; });
}

function drawLearningCurves(curves) {
  const assets = document.querySelector('#assets');
  const signal = document.querySelector('#signal');
  const plot = document.querySelector('#plot');
  const share = document.querySelector('#share');
  const years = document.querySelector('#years');
  interactive.hidden = false;
  function draw() {
    const row = curves[assets.value + '-' + signal.value];
    const width = Math.max(270, Math.floor(plot.clientWidth));
    const height = width > 500 ? 297 : 248;
    const left = 47, right = width - 19, top = 17, bottom = height - 33;
    const x = t => left + Math.log(t) / Math.log(1600) * (right - left);
    const y = p => bottom - p * (bottom - top);
    const trail = row.points.map(([t, p]) => x(t).toFixed(2) + ',' + y(p).toFixed(2)).join(' ');
    const ticks = width > 480 ? [1, 5, 10, 20, 50, 100, 250, 500, 1000] : [1, 5, 20, 100, 500, 1600];
    let marks = '';
    for (const pct of [0, 25, 50, 75, 90, 100]) {
      const h = y(pct / 100);
      marks += '<path d="M'+left+' '+h+'H'+right+'" stroke="'+(pct===90?'#718991':'#dae0e1')+'" '+(pct===90?'stroke-dasharray="4 3"':'')+'/>';
      marks += '<text x="'+(left-8)+'" y="'+(h+4)+'" text-anchor="end">'+pct+'%</text>';
    }
    for (const t of ticks) {
      marks += '<text x="'+x(t)+'" y="'+(bottom+22)+'" text-anchor="middle">'+t.toLocaleString('en-US')+'</text>';
    }
    for (const t of [20,row.years]) {
      const value = row.points.find(pair=>pair[0]===t)[1];
      marks += '<path d="M'+x(t)+' '+bottom+'V'+y(value)+'" stroke="#a1b1b6" stroke-dasharray="3 4"/>';
      marks += '<circle cx="'+x(t)+'" cy="'+y(value)+'" r="5" fill="#143d4b" stroke="white" stroke-width="1.5"/>';
    }
    share.textContent = row.at20.toFixed(1) + '%';
    years.textContent = row.years.toLocaleString('en-US') + ' years';
    plot.innerHTML = '<svg role="img" aria-label="Expected share of the oracle Sharpe ratio by years of data for ' + assets.value + ' assets and a tangency Sharpe ratio of '+signal.value+'." viewBox="0 0 '+width+' '+height+'" font-size="12" fill="#415664">'+marks+
      '<polyline fill="none" stroke="#183e4d" stroke-width="2.5" stroke-linejoin="round" points="'+trail+'"/></svg>';
    plot.querySelectorAll('circle').forEach(dot=>plot.firstChild.append(dot));
  }
  interactive.addEventListener('change', draw);
  draw();
  if ('ResizeObserver' in window) new ResizeObserver(draw).observe(plot);
  else window.addEventListener('resize', draw);
}
