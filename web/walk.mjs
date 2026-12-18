const byId = id => document.getElementById(id);
const clues = [...document.querySelectorAll('.walk-clue')];
const band = byId('walk-band');

function updateScore() {
  const active = clues.filter(clue => !clue.hidden);
  const ticks = active.filter(clue => clue.querySelector('input').checked).length;
  byId('walk-score').textContent = ticks + ' of ' + active.length + ' clues spotted';
}

function changeDistance() {
  const option = band.selectedOptions[0];
  byId('walk-total').textContent = option.dataset.count + ' municipal records within ' +
    option.textContent + ' of the mapped line';
  for (const clue of clues) {
    const count = Number(clue.dataset.counts.split(' ')[band.value]);
    clue.hidden = !count;
    clue.querySelector('span').textContent = count + (count === 1 ? ' nearby record' : ' nearby records');
  }
  updateScore();
}

band.onchange = changeDistance;
for (const clue of clues) clue.querySelector('input').onchange = updateScore;
byId('walk-reset').onclick = () => {
  for (const clue of clues) clue.querySelector('input').checked = false;
  updateScore();
};
byId('walk-print').onclick = () => window.print();
for (const id of ['walk-print', 'walk-reset', 'walk-distance']) byId(id).hidden = false;
changeDistance();
