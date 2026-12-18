// Le site est statique. Faire évoluer les inscriptions entre deux publications.
function actualiserAgenda(agenda, maintenant) {
  let prochain = Infinity;
  for (const jam of agenda.querySelectorAll('.agenda-jam')) {
    const [debut, fin] = Array.from(jam.querySelectorAll('time'), t => Date.parse(t.dateTime));
    if (maintenant >= fin) {
      jam.remove();
      continue;
    }
    if (maintenant >= debut) {
      jam.dataset.etat = 'encours';
      jam.querySelector('.agenda-etat').textContent = agenda.dataset.ouvert;
    }
    prochain = Math.min(prochain, maintenant < debut ? debut : fin);
  }
  if (prochain === Infinity) agenda.remove();
  return prochain;
}

function suivreAgenda() {
  const agenda = document.getElementById('agenda');
  if (!agenda) return;
  const maintenant = Date.now();
  const prochain = actualiserAgenda(agenda, maintenant);
  if (Number.isFinite(prochain)) {
    setTimeout(suivreAgenda, Math.min(prochain - maintenant, 86400000));
  }
}
suivreAgenda();
