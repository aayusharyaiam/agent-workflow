import { axisBottom, scaleBand, scaleLinear, select } from 'd3';

const rows = [
  { day: 'Mon', orders: 18 },
  { day: 'Tue', orders: 34 },
  { day: 'Wed', orders: 25 },
  { day: 'Thu', orders: 42 },
];

export function mount(host) {
  const x = scaleBand(rows.map(({ day }) => day), [18, 358]).padding(0.24);
  const y = scaleLinear([0, 50], [152, 14]);
  const svg = select(host).append('svg')
    .attr('aria-hidden', 'true').attr('viewBox', '0 0 376 180').attr('class', 'w-full max-w-lg');
  svg.selectAll('rect').data(rows, ({ day }) => day).join('rect')
    .attr('x', ({ day }) => x(day)).attr('width', x.bandwidth())
    .attr('y', ({ orders }) => y(orders)).attr('height', ({ orders }) => y(0) - y(orders))
    .attr('fill', '#6ee7b7');
  svg.append('g').attr('transform', `translate(0,${y(0)})`).call(axisBottom(x));

  const table = select(host).append('table').attr('class', 'mt-4 w-full max-w-lg text-left');
  table.append('caption').attr('class', 'text-left font-semibold').text('Orders by day');
  const header = table.append('thead').append('tr');
  header.selectAll('th').data(['Day', 'Orders']).join('th').attr('scope', 'col').text((label) => label);
  const records = table.append('tbody').selectAll('tr').data(rows).join('tr');
  records.append('th').attr('scope', 'row').text(({ day }) => day);
  records.append('td').text(({ orders }) => orders);
}
