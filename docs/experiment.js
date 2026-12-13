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
  document.querySelectorAll('#results tbody td').forEach((cell, i) => { cell.textContent = rows[i]; });
});

// The path certificates from Section 6, paired by the joining edge omitted.
// Vertices are numbered independently on each side. Labels 1, 2, 3 of
// joining edges follow the right terminals 3, 1, 4 from top to bottom.
const certificates = [
  [['13402', '150324'], ['14302', '153204'], ['02431', '302541']],
  [['03142', '150324'], ['03142', '153204'], ['13402', '302514'], ['02431', '302541']]
];
const leftTerminals = ['012', '102'];
const rightTerminals = '314';
const sides = ['02 03 13 04 14 24 34', '02 03 23 04 14 24 05 15 25 35 45'];
const nodes = Array.from(document.querySelectorAll('.join-nodes'), group =>
  Array.from(group.children, node => {
    const { e, f } = node.transform.baseVal.getItem(0).matrix;
    return e + ' ' + f;
  })
);
const choice = document.querySelectorAll('.cycle-choice button');
let wiring = 0;

function showJoin(index) {
  const tours = certificates[wiring];
  const pair = tours[index - 1];
  const used = [], unused = [], bridges = [];
  sides.forEach((list, side) => {
    for (const edge of list.split(' ')) {
      const [a, b] = edge;
      let segment = ' L';
      if (side === 0 && edge === '02') segment = ' C-18 65 -18 283 ';
      if (side === 1 && edge === '23') segment = ' C560 34 444 25 ';
      const line = 'M' + nodes[side][a] + segment + nodes[side][b];
      const inTour = !pair || pair[side].includes(edge) || pair[side].includes(b + a);
      (inTour ? used : unused).push(line);
    }
  });
  let omitted;
  for (let i = 0; i < 3; i++) {
    const a = leftTerminals[wiring][i], b = rightTerminals[i];
    const line = 'M' + nodes[0][a] + ' L' + nodes[1][b];
    if (!pair || pair[0].startsWith(a) || pair[0].endsWith(a)) {
      bridges.push(line);
    } else {
      omitted = i + 1;
      unused.push(line);
    }
  }
  document.querySelector('#unused').setAttribute('d', unused.join(' '));
  document.querySelector('#active').setAttribute('d', used.join(' '));
  document.querySelector('#bridges').setAttribute('d', bridges.join(' '));
  document.querySelector('#piece').textContent = wiring ? 'G' : 'F';
  const count = '最少 ' + tours.length + ' 个圈';
  const detail = pair ? '圈 ' + index + ' 跳过第 ' + omitted + ' 条连接边' : '合计覆盖 21 条边';
  document.querySelector('#join-count').textContent = count;
  document.querySelector('#join-detail').textContent = detail;
  document.querySelector('#join-description').textContent =
    (wiring ? '对调后 G' : '原接法 F') + ' 与 S 相连，' + count + '，' + detail;
  choice.forEach((button, i) => {
    button.hidden = i > tours.length;
    button.setAttribute('aria-pressed', String(i === index));
  });
}

select('.wiring', index => {
  wiring = index;
  showJoin(0);
});
select('.cycle-choice', showJoin);
showJoin(0);
