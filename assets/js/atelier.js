/* ==============================================
   ATELIER JS — vidéos chargées au clic, agrandissement des captures
   ============================================== */

document.addEventListener('DOMContentLoaded', function () {
  initVideos();
  initVisionneuse();
  initHasard();
});

/* Accueil : tire au hasard les cartes à montrer (data-hasard = combien). */
function initHasard() {
  document.querySelectorAll('[data-hasard]').forEach(function (grille) {
    var cartes = Array.prototype.slice.call(grille.children);
    for (var i = cartes.length - 1; i > 0; i--) {
      var k = Math.floor(Math.random() * (i + 1));
      var t = cartes[i]; cartes[i] = cartes[k]; cartes[k] = t;
    }
    cartes.forEach(function (carte) { grille.appendChild(carte); });
  });
}

/* Le lecteur YouTube ne se charge qu'au clic : le site reste rapide. */
function initVideos() {
  document.querySelectorAll('.video').forEach(function (figure) {
    var bouton = figure.querySelector('.video__bouton');
    if (!bouton) return;
    bouton.addEventListener('click', function () {
      var cadre = document.createElement('iframe');
      cadre.src = 'https://www.youtube-nocookie.com/embed/' + figure.dataset.id + '?autoplay=1&rel=0';
      cadre.title = bouton.getAttribute('aria-label') || 'YouTube';
      cadre.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture';
      cadre.allowFullscreen = true;
      bouton.replaceWith(cadre);
    });
  });
}

/* Clic sur une capture : elle s'affiche en grand, flèches pour passer à la suivante. */
function initVisionneuse() {
  var liens = Array.prototype.slice.call(document.querySelectorAll('.galerie__item'));
  if (!liens.length) return;
  var fenetre = null;
  var serie = [];
  var index = 0;

  function afficher() {
    fenetre.querySelector('img').src = serie[index].href;
    fenetre.querySelector('img').alt = serie[index].querySelector('img').alt;
  }
  function fermer() {
    if (fenetre) { fenetre.remove(); fenetre = null; }
    document.removeEventListener('keydown', clavier);
  }
  function deplacer(pas) {
    index = (index + pas + serie.length) % serie.length;
    afficher();
  }
  function clavier(ev) {
    if (ev.key === 'Escape') fermer();
    if (ev.key === 'ArrowRight') deplacer(1);
    if (ev.key === 'ArrowLeft') deplacer(-1);
  }

  liens.forEach(function (lien) {
    lien.addEventListener('click', function (ev) {
      ev.preventDefault();
      serie = liens.filter(function (l) { return l.dataset.galerie === lien.dataset.galerie; });
      index = serie.indexOf(lien);
      fenetre = document.createElement('div');
      fenetre.className = 'visionneuse';
      fenetre.setAttribute('role', 'dialog');
      fenetre.setAttribute('aria-modal', 'true');
      fenetre.innerHTML = '<img alt=""><button class="visionneuse__fermer" aria-label="Close">×</button>' +
        '<button class="visionneuse__prec" aria-label="Previous">‹</button>' +
        '<button class="visionneuse__suiv" aria-label="Next">›</button>';
      fenetre.addEventListener('click', function (e) { if (e.target === fenetre) fermer(); });
      fenetre.querySelector('.visionneuse__fermer').addEventListener('click', fermer);
      fenetre.querySelector('.visionneuse__prec').addEventListener('click', function () { deplacer(-1); });
      fenetre.querySelector('.visionneuse__suiv').addEventListener('click', function () { deplacer(1); });
      document.body.appendChild(fenetre);
      document.addEventListener('keydown', clavier);
      afficher();
    });
  });
}
