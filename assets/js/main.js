/* ==============================================
   MAIN JS - AnjaO Portfolio
   ============================================== */

document.addEventListener('DOMContentLoaded', function() {
  initMobileMenu();
  initLanguageStorage();
  initSmoothScroll();
  initLazyLoading();
});

/* ==============================================
   MOBILE MENU
   ============================================== */

function initMobileMenu() {
  const toggle = document.querySelector('.nav__toggle');
  const menu = document.querySelector('.nav__menu');

  if (!toggle || !menu) return;

  toggle.addEventListener('click', function() {
    menu.classList.toggle('is-open');
    toggle.classList.toggle('is-active');

    // Update aria-expanded
    const isOpen = menu.classList.contains('is-open');
    toggle.setAttribute('aria-expanded', isOpen);
  });

  // Close menu when clicking outside
  document.addEventListener('click', function(e) {
    if (!toggle.contains(e.target) && !menu.contains(e.target)) {
      menu.classList.remove('is-open');
      toggle.classList.remove('is-active');
      toggle.setAttribute('aria-expanded', 'false');
    }
  });

  // Close menu when pressing Escape
  document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape' && menu.classList.contains('is-open')) {
      menu.classList.remove('is-open');
      toggle.classList.remove('is-active');
      toggle.setAttribute('aria-expanded', 'false');
    }
  });
}

/* ==============================================
   LANGUAGE STORAGE
   ============================================== */

function initLanguageStorage() {
  // Store language preference when clicking language switcher
  const langButtons = document.querySelectorAll('.lang-switcher__btn');

  langButtons.forEach(function(btn) {
    btn.addEventListener('click', function() {
      const lang = this.getAttribute('data-lang') || this.textContent.toLowerCase().trim();
      if (lang === 'fr' || lang === 'en') {
        localStorage.setItem('preferred-lang', lang);
      }
    });
  });
}

/* ==============================================
   SMOOTH SCROLL
   ============================================== */

function initSmoothScroll() {
  document.querySelectorAll('a[href^="#"]').forEach(function(anchor) {
    anchor.addEventListener('click', function(e) {
      const targetId = this.getAttribute('href');
      if (targetId === '#') return;

      const target = document.querySelector(targetId);
      if (target) {
        e.preventDefault();
        target.scrollIntoView({
          behavior: 'smooth',
          block: 'start'
        });
      }
    });
  });
}

/* ==============================================
   LAZY LOADING
   ============================================== */

function initLazyLoading() {
  // Use native lazy loading if supported
  if ('loading' in HTMLImageElement.prototype) {
    const images = document.querySelectorAll('img[loading="lazy"]');
    images.forEach(function(img) {
      if (img.dataset.src) {
        img.src = img.dataset.src;
      }
    });
    return;
  }

  // Fallback with Intersection Observer
  if ('IntersectionObserver' in window) {
    const lazyImages = document.querySelectorAll('img[data-src]');

    const imageObserver = new IntersectionObserver(function(entries, observer) {
      entries.forEach(function(entry) {
        if (entry.isIntersecting) {
          const img = entry.target;
          img.src = img.dataset.src;
          img.removeAttribute('data-src');
          observer.unobserve(img);
        }
      });
    }, {
      rootMargin: '50px 0px',
      threshold: 0.01
    });

    lazyImages.forEach(function(img) {
      imageObserver.observe(img);
    });
  }
}

/* ==============================================
   UTILITY FUNCTIONS
   ============================================== */

// Get current language from URL
function getCurrentLang() {
  const path = window.location.pathname;
  if (path.startsWith('/fr/') || path === '/fr') {
    return 'fr';
  }
  return 'en';
}

// Get stored language preference
function getStoredLang() {
  return localStorage.getItem('preferred-lang');
}

// Detect browser language
function getBrowserLang() {
  const lang = navigator.language || navigator.userLanguage;
  return lang.startsWith('fr') ? 'fr' : 'en';
}
