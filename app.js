// Same ordering rule as recommend() in forecast.py
function plan(demo, regular, school, onHand) {
  return demo.items.map(({ id, label, shelf, pack }) => {
    const m = demo.model[id];
    const demand = Math.max(0, m.regular * regular + m.school * school);
    let target = demand ? Math.ceil(demand + demo.safety * m.sd) : 0;
    if (shelf < 7) target = Math.min(target, Math.floor(demand * shelf / 7));
    const needed = Math.max(0, target - (onHand[id] || 0));
    const boxes = shelf < 7 ? Math.floor(needed / pack) : Math.ceil(needed / pack);
    const daily = demand / 7;
    const stock = (onHand[id] || 0) + boxes * pack;
    return {
      id, label, forecast: Math.round(demand), boxes, units: boxes * pack,
      boxDays: daily ? Math.round((pack / daily) * 10) / 10 : null,
      mayExpire: stock > daily * shelf || pack > daily * shelf,
    };
  });
}

if (typeof document !== 'undefined') {
  const $ = (id) => document.getElementById(id);
  const rows = DEMO.items.map(({ id, label, pack, published }) => {
    const tr = document.createElement('tr');
    tr.innerHTML = `<td>${label}<br><small>${pack} per box${published ? '' : '<br>demand estimated'}</small></td><td></td><td><input type="number" min="0" value="0" aria-label="${label} in stock"></td><td class="order"></td><td></td>`;
    $('rows').append(tr);
    return { id, tr, stock: tr.querySelector('input') };
  });
  const update = () => {
    $('regularOut').textContent = $('regular').value;
    $('schoolOut').textContent = $('school').value;
    const onHand = Object.fromEntries(rows.map((r) => [r.id, Math.max(0, Number(r.stock.value) || 0)]));
    plan(DEMO, Number($('regular').value), Number($('school').value), onHand).forEach((p, i) => {
      rows[i].tr.children[1].textContent = p.forecast;
      rows[i].tr.children[3].innerHTML = `${p.boxes} ${p.boxes === 1 ? 'box' : 'boxes'}<br><small>${p.units} units</small>`;
      rows[i].tr.children[4].innerHTML = (p.boxDays ? `${p.boxDays} days` : 'no demand')
        + (p.mayExpire ? '<br><small class="warn">could expire first</small>' : '');
    });
  };
  document.addEventListener('input', update);
  update();
}
if (typeof module !== 'undefined') module.exports = { plan };
