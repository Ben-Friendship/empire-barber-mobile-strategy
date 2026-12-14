(() => {
  const root = document.getElementById('empire-speed-comparison');
  const ns = 'http://www.w3.org/2000/svg';
  const make = (name, attrs = {}, text) => {
    const node = document.createElementNS(ns, name);
    for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
    if (text !== undefined) node.textContent = text;
    return node;
  };
  for (const section of root.querySelectorAll('[data-speed-comparison]')) {
    const config = JSON.parse(section.querySelector('[data-speed-chart]').textContent);
    const svg = section.querySelector('svg');
    const series = [...new Set(config.rows.map(row => row.Version))];
    const pages = [...new Set(config.rows.map(row => row.Page))];
    const colors = ['var(--chart-1, var(--primary, currentColor))', 'color-mix(in srgb, currentColor 65%, var(--background, transparent))'];
    const legend = section.querySelector('.speed-chart-legend');
    series.forEach((name, index) => {
      const label = document.createElement('span');
      const swatch = document.createElement('i');
      swatch.style.background = colors[index];
      label.append(swatch, document.createTextNode(name));
      legend.append(label);
    });
    const target = document.createElement('span');
    target.innerHTML = '<i class="speed-target-swatch"></i>';
    target.append(document.createTextNode('Google’s Good target: 2.5 s'));
    legend.append(target);
    const draw = () => {
      const width = Math.max(280, section.clientWidth);
      const height = 260, left = 44, right = 10, top = 22, bottom = 48;
      const plotWidth = width - left - right, plotHeight = height - top - bottom;
      const y = seconds => top + plotHeight * (1 - seconds / 6);
      svg.setAttribute('viewBox', `0 0 ${width} ${height}`);
      svg.replaceChildren(make('title', {}, config.title), make('desc', {},
        'Seconds, lower is better. Dashed line: Google’s Good LCP target of 2.5 seconds. ' +
        config.rows.map(r => `${r.Page}, ${r.Version}: ${r.Seconds} seconds`).join('; ')));
      for (const tick of [0, 1, 2, 2.5, 3, 4, 5, 6]) {
        const isTarget = tick === 2.5;
        svg.append(make('line', {x1:left, x2:width-right, y1:y(tick), y2:y(tick),
          stroke:'currentColor', 'stroke-opacity':isTarget ? .7 : .1,
          'stroke-width':isTarget ? 1.5 : 1,
          ...(isTarget ? {'stroke-dasharray':'6 5', 'data-speed-target':'2.5'} : {}),
          'pointer-events':'none'}));
        svg.append(make('text', {x:left-8, y:y(tick)+4, 'text-anchor':'end', fill:'currentColor'}, tick));
      }
      svg.append(make('text', {x:12,y:top+plotHeight/2,transform:`rotate(-90 12 ${top+plotHeight/2})`,
        'text-anchor':'middle',fill:'currentColor'}, 'Seconds · lower is better'));
      pages.forEach((page, pageIndex) => {
        const slot = plotWidth / pages.length;
        const center = left + slot * (pageIndex + .5);
        const barWidth = Math.min(64, slot * .34), gap = 4;
        series.forEach((version, index) => {
          const row = config.rows.find(r => r.Page === page && r.Version === version);
          const x = center - barWidth - gap/2 + index * (barWidth + gap);
          const label = `${page} · ${version}: ${row.Seconds} s. Observed range ${row.Minimum}–${row.Maximum} s. ${row.Date}. ${row.Round}.`;
          const bar = make('rect', {x,y:y(row.Seconds),width:barWidth,height:y(0)-y(row.Seconds),
            rx:5,fill:colors[index],'data-tooltip':label,'aria-label':label});
          bar.append(make('title', {}, label));
          svg.append(bar, make('text', {x:x+barWidth/2,y:y(row.Seconds)-7,'text-anchor':'middle',fill:'currentColor'}, row.Seconds));
        });
        svg.append(make('text', {x:center,y:height-22,'text-anchor':'middle',fill:'currentColor'}, page));
      });
    };
    new ResizeObserver(draw).observe(section);
    draw();
  }
})();
