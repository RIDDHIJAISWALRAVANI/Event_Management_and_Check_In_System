const mount = document.querySelector('#checkin-chart');
if (mount) {
  const labels = JSON.parse(document.querySelector('#chart-labels').textContent);
  const values = JSON.parse(document.querySelector('#chart-values').textContent);
  const max = Math.max(1, ...values);
  const chart = document.createElement('div');
  chart.className = 'chart-bars';
  labels.forEach((day, i) => {
    const column = document.createElement('div');
    column.className = 'chart-day';
    const bar = document.createElement('div');
    bar.className = 'chart-bar';
    bar.style.height = `${Math.max(4, values[i] / max * 145)}px`;
    bar.title = `${day}: ${values[i]} check-ins`;
    column.append(bar, document.createElement('br'), document.createTextNode(day.slice(5)));
    chart.append(column);
  });
  mount.append(chart);
  mount.setAttribute('aria-label', labels.map((day,i)=>`${day}: ${values[i]} check-ins`).join('; '));
}
