const points = { A: '250 44', B: '346 341', C: '154 341', x: '406 157', y: '94 157' };
const routes = ['ABxCyA', 'BCxAyB', 'CAxByC'];
const graph = document.querySelector('.edges').getAttribute('d');

function select(group, callback) {
  const buttons = document.querySelectorAll(group + ' button');
  buttons.forEach((button, index) => {
    button.addEventListener('click', () => {
      buttons.forEach(item => item.setAttribute('aria-pressed', String(item === button)));
      callback(index);
    });
  });
}

function path(route) {
  return 'M' + Array.from(route, node => points[node]).join(' ');
}

select('.controls', index => {
  const route = routes[index];
  document.querySelector('#tour').setAttribute('d', route ? path(route) : graph);
  document.querySelector('#inside').setAttribute('d', path(route ? route.slice(0, 2) : 'ABCA'));
  document.querySelector('#route').textContent = route ? Array.from(route).join(' → ') : '三个圈覆盖全部 9 条边';
  document.querySelector('#covered').textContent = route ? '覆盖 ' + route.slice(0, 2) : 'AB、BC、CA';
});

// Counts of finite optima and tight bounds from verify.py, grouped by graph order.
const groups = [
  [2972, 1534, 2471, 2762, 2851, 2929],
  [199, 122, 194, 190, 195, 198],
  [2773, 1412, 2277, 2572, 2656, 2731]
];
select('.switch', index => {
  const [total, ...rows] = groups[index].map(value => value.toLocaleString('en-US'));
  document.querySelector('#total').textContent = '命中数 / ' + total;
  document.querySelectorAll('tbody td').forEach((cell, i) => { cell.textContent = rows[i]; });
});
