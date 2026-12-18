// Les billets et les liens restent tous accessibles sans JavaScript.
(() => {
  const section = document.getElementById('billets');
  const filtre = document.getElementById('jeu-journal');
  const compteur = section.querySelector('.journal-compte');
  const pages = section.querySelector('.pages-journal');
  const billets = [...section.querySelectorAll('.billet')];
  const taille = 6;

  function adresse(jeu, page) {
    const url = new URL(location.href);
    if (jeu) url.searchParams.set('jeu', jeu);
    else url.searchParams.delete('jeu');
    if (page > 1) url.searchParams.set('page', page);
    else url.searchParams.delete('page');
    url.hash = 'billets';
    return url;
  }

  function afficher() {
    const params = new URLSearchParams(location.search);
    const jeu = params.get('jeu');
    filtre.value = jeu && billets.some(b => b.dataset.jeu === jeu) ? jeu : '';
    const liste = billets.filter(b => !filtre.value || b.dataset.jeu === filtre.value);
    const total = Math.ceil(liste.length / taille);
    const page = Math.max(1, Math.min(total, parseInt(params.get('page'), 10) || 1));
    const debut = (page - 1) * taille;
    const visibles = liste.slice(debut, debut + taille);
    for (const billet of billets) billet.hidden = !visibles.includes(billet);
    const plage = visibles.length === 1 ? String(debut + 1) : `${debut + 1}–${debut + visibles.length}`;
    compteur.textContent = total > 1
      ? `${plage} ${compteur.dataset.sur} ${liste.length}`
      : String(liste.length);
    pages.replaceChildren();
    pages.hidden = total < 2;
    if (pages.hidden) return;
    function bouton(numero, texte, nom) {
      const actif = numero > 0 && numero <= total && numero !== page;
      const item = document.createElement(actif ? 'a' : 'span');
      item.textContent = texte;
      if (actif) item.href = adresse(filtre.value, numero);
      if (numero === page) item.setAttribute('aria-current', 'page');
      if (nom) item.setAttribute('aria-label', nom);
      pages.append(item);
    }
    bouton(page - 1, '←', pages.dataset.precedent);
    for (let n = 1; n <= total; n++) bouton(n, n, 'Page ' + n);
    bouton(page + 1, '→', pages.dataset.suivant);
  }

  filtre.hidden = !billets.length;
  filtre.addEventListener('change', () => {
    history.pushState(null, '', adresse(filtre.value, 1));
    afficher();
  });
  pages.addEventListener('click', event => {
    const lien = event.target.closest('a');
    if (!lien || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button) return;
    event.preventDefault();
    history.pushState(null, '', lien.href);
    afficher();
    section.scrollIntoView({block: 'start', behavior: 'instant'});
    section.querySelector('.billet:not([hidden]) a')?.focus({preventScroll: true});
  });
  window.addEventListener('popstate', afficher);
  afficher();
})();
