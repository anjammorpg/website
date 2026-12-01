/* ==============================================
   GALLERY & LIGHTBOX - AnjaO Portfolio
   ============================================== */

document.addEventListener('DOMContentLoaded', function() {
  initGallery();
});

let currentIndex = 0;
let galleryImages = [];
let lightbox = null;

/* ==============================================
   GALLERY INITIALIZATION
   ============================================== */

function initGallery() {
  const gallery = document.querySelector('.gallery');
  if (!gallery) return;

  // Collect all gallery items
  const items = gallery.querySelectorAll('.gallery__item');
  galleryImages = Array.from(items).map(function(item) {
    const img = item.querySelector('img');
    return {
      src: img.dataset.full || img.src,
      alt: img.alt || '',
      caption: item.dataset.caption || img.alt || ''
    };
  });

  // Create lightbox element
  createLightbox();

  // Add click handlers to gallery items
  items.forEach(function(item, index) {
    item.addEventListener('click', function() {
      openLightbox(index);
    });

    // Make focusable for keyboard navigation
    item.setAttribute('tabindex', '0');
    item.setAttribute('role', 'button');
    item.setAttribute('aria-label', 'View image ' + (index + 1));

    // Handle keyboard activation
    item.addEventListener('keydown', function(e) {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        openLightbox(index);
      }
    });
  });
}

/* ==============================================
   LIGHTBOX CREATION
   ============================================== */

function createLightbox() {
  // Create lightbox container
  lightbox = document.createElement('div');
  lightbox.className = 'lightbox';
  lightbox.setAttribute('role', 'dialog');
  lightbox.setAttribute('aria-modal', 'true');
  lightbox.setAttribute('aria-label', 'Image gallery');

  lightbox.innerHTML = `
    <button class="lightbox__close" aria-label="Close gallery">
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <line x1="18" y1="6" x2="6" y2="18"></line>
        <line x1="6" y1="6" x2="18" y2="18"></line>
      </svg>
    </button>
    <button class="lightbox__prev" aria-label="Previous image">
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <polyline points="15 18 9 12 15 6"></polyline>
      </svg>
    </button>
    <button class="lightbox__next" aria-label="Next image">
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <polyline points="9 18 15 12 9 6"></polyline>
      </svg>
    </button>
    <div class="lightbox__content">
      <img class="lightbox__image" src="" alt="">
      <p class="lightbox__caption"></p>
    </div>
    <div class="lightbox__counter"></div>
  `;

  document.body.appendChild(lightbox);

  // Add event listeners
  const closeBtn = lightbox.querySelector('.lightbox__close');
  const prevBtn = lightbox.querySelector('.lightbox__prev');
  const nextBtn = lightbox.querySelector('.lightbox__next');

  closeBtn.addEventListener('click', closeLightbox);
  prevBtn.addEventListener('click', showPrevImage);
  nextBtn.addEventListener('click', showNextImage);

  // Close on backdrop click
  lightbox.addEventListener('click', function(e) {
    if (e.target === lightbox) {
      closeLightbox();
    }
  });

  // Keyboard navigation
  document.addEventListener('keydown', handleLightboxKeydown);

  // Touch/swipe support
  initTouchSupport();
}

/* ==============================================
   LIGHTBOX CONTROLS
   ============================================== */

function openLightbox(index) {
  if (!lightbox || galleryImages.length === 0) return;

  currentIndex = index;
  updateLightboxImage();

  lightbox.classList.add('is-active');
  document.body.style.overflow = 'hidden';

  // Focus on close button for accessibility
  setTimeout(function() {
    lightbox.querySelector('.lightbox__close').focus();
  }, 100);
}

function closeLightbox() {
  if (!lightbox) return;

  lightbox.classList.remove('is-active');
  document.body.style.overflow = '';

  // Return focus to the gallery item that was clicked
  const gallery = document.querySelector('.gallery');
  if (gallery) {
    const items = gallery.querySelectorAll('.gallery__item');
    if (items[currentIndex]) {
      items[currentIndex].focus();
    }
  }
}

function showPrevImage() {
  currentIndex = (currentIndex - 1 + galleryImages.length) % galleryImages.length;
  updateLightboxImage();
}

function showNextImage() {
  currentIndex = (currentIndex + 1) % galleryImages.length;
  updateLightboxImage();
}

function updateLightboxImage() {
  if (!lightbox || !galleryImages[currentIndex]) return;

  const image = galleryImages[currentIndex];
  const img = lightbox.querySelector('.lightbox__image');
  const caption = lightbox.querySelector('.lightbox__caption');
  const counter = lightbox.querySelector('.lightbox__counter');

  // Add loading state
  img.style.opacity = '0.5';

  // Update image
  img.src = image.src;
  img.alt = image.alt;

  // Update caption
  if (image.caption) {
    caption.textContent = image.caption;
    caption.style.display = 'block';
  } else {
    caption.style.display = 'none';
  }

  // Update counter
  counter.textContent = (currentIndex + 1) + ' / ' + galleryImages.length;

  // Remove loading state when image loads
  img.onload = function() {
    img.style.opacity = '1';
  };

  // Update navigation buttons visibility
  const prevBtn = lightbox.querySelector('.lightbox__prev');
  const nextBtn = lightbox.querySelector('.lightbox__next');

  if (galleryImages.length <= 1) {
    prevBtn.style.display = 'none';
    nextBtn.style.display = 'none';
  } else {
    prevBtn.style.display = 'flex';
    nextBtn.style.display = 'flex';
  }
}

/* ==============================================
   KEYBOARD NAVIGATION
   ============================================== */

function handleLightboxKeydown(e) {
  if (!lightbox || !lightbox.classList.contains('is-active')) return;

  switch (e.key) {
    case 'Escape':
      closeLightbox();
      break;
    case 'ArrowLeft':
      showPrevImage();
      break;
    case 'ArrowRight':
      showNextImage();
      break;
    case 'Home':
      currentIndex = 0;
      updateLightboxImage();
      break;
    case 'End':
      currentIndex = galleryImages.length - 1;
      updateLightboxImage();
      break;
  }
}

/* ==============================================
   TOUCH/SWIPE SUPPORT
   ============================================== */

function initTouchSupport() {
  if (!lightbox) return;

  let touchStartX = 0;
  let touchEndX = 0;
  const minSwipeDistance = 50;

  lightbox.addEventListener('touchstart', function(e) {
    touchStartX = e.changedTouches[0].screenX;
  }, { passive: true });

  lightbox.addEventListener('touchend', function(e) {
    touchEndX = e.changedTouches[0].screenX;
    handleSwipe();
  }, { passive: true });

  function handleSwipe() {
    const swipeDistance = touchEndX - touchStartX;

    if (Math.abs(swipeDistance) < minSwipeDistance) return;

    if (swipeDistance > 0) {
      // Swipe right - show previous
      showPrevImage();
    } else {
      // Swipe left - show next
      showNextImage();
    }
  }
}
