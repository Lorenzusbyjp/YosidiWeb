/**
 * YOSIDI CAD - Landing Page Main JavaScript
 * Handles scroll animations, carousel, hamburger menu, and interactive features
 */

// ========================================
// DOM Ready
// ========================================
document.addEventListener('DOMContentLoaded', () => {
    initScrollAnimations();
    initCarousel();
    initSmoothScroll();
    initCountriesCounter();
    initPlanBanner();
    initCaseVideo();
    initHamburgerMenu();
    setCurrentYear();
});

// ========================================
// Hamburger Menu (Mobile Navigation)
// ========================================
function initHamburgerMenu() {
    const hamburger = document.getElementById('hamburger');
    const navMenu = document.getElementById('nav-menu');
    if (!hamburger || !navMenu) return;

    // Create overlay element
    const overlay = document.createElement('div');
    overlay.className = 'mobile-overlay';
    document.body.appendChild(overlay);

    function toggleMenu() {
        const isOpen = navMenu.classList.toggle('open');
        hamburger.classList.toggle('active');
        overlay.classList.toggle('active');
        hamburger.setAttribute('aria-expanded', isOpen);
        document.body.style.overflow = isOpen ? 'hidden' : '';
    }

    function closeMenu() {
        navMenu.classList.remove('open');
        hamburger.classList.remove('active');
        overlay.classList.remove('active');
        hamburger.setAttribute('aria-expanded', 'false');
        document.body.style.overflow = '';
    }

    hamburger.addEventListener('click', () => {
        toggleMenu();
        if (navMenu.classList.contains('open')) {
            const first = navMenu.querySelector('.nav-link');
            if (first) first.focus();
        }
    });
    overlay.addEventListener('click', closeMenu);

    // Escape closes the menu and gives the focus back to the button that opened it
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && navMenu.classList.contains('open')) {
            closeMenu();
            hamburger.focus();
        }
    });

    // Close menu when clicking a nav link
    navMenu.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', closeMenu);
    });
}

// ========================================
// Scroll Animations
// ========================================
function initScrollAnimations() {
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach((entry, index) => {
            if (entry.isIntersecting) {
                setTimeout(() => {
                    entry.target.classList.add('animate');
                }, index * 100);
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);

    // Observe all animatable cards
    document.querySelectorAll('.feature-card, .workflow-step, .audience-card').forEach(el => {
        observer.observe(el);
    });
}

// ========================================
// Countries Counter Animation
// ========================================
function initCountriesCounter() {
    const counterElement = document.querySelector('.countries-number');
    if (!counterElement) return;

    const target = parseInt(counterElement.getAttribute('data-target'), 10);
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
        counterElement.textContent = target;
        return;
    }
    // Always count up from zero. The real number stays in the HTML (so crawlers
    // and no-JS visitors read it); JS only animates on top of it — SEO-safe.
    const startValue = 0;
    const duration = 2000;
    let hasAnimated = false;

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting && !hasAnimated) {
                hasAnimated = true;
                animateCounter();
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.5 });

    observer.observe(counterElement);

    function animateCounter() {
        const startTime = performance.now();
        const animate = (currentTime) => {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            const easeOut = 1 - Math.pow(1 - progress, 3);
            const current = Math.floor(startValue + easeOut * (target - startValue));

            counterElement.textContent = current;

            if (progress < 1) {
                requestAnimationFrame(animate);
            } else {
                counterElement.textContent = target;
            }
        };
        requestAnimationFrame(animate);
    }
}

// ========================================
// Hero plan: the measure in the Line banner
// The SVG animates itself with CSS (_src/scripts/plan_svg.py). This only runs the
// number in the banner along with the first stroke: it grows while the line is
// drawn by eye and jumps to the real measure when the laser reading arrives.
// Without JS the banner shows the final measure.
// ========================================
function initPlanBanner() {
    const value = document.querySelector('.plan .banner-value');
    const trace = document.querySelector('.plan .trace');
    if (!value || !trace || !trace.getAnimations) return;
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    const plan = value.closest('svg');
    const tTrace = parseFloat(plan.dataset.tTrace);
    const tRough = parseFloat(plan.dataset.tRough);
    const tLaser = parseFloat(plan.dataset.tLaser);
    const rough = parseFloat(plan.dataset.rough);
    const full = parseFloat(plan.dataset.full);
    const comma = value.textContent.indexOf(',') !== -1;
    const format = (n) => {
        const s = n.toFixed(2);
        return comma ? s.replace('.', ',') : s;
    };
    const easeInOut = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);

    // The CSS animation of the stroke is the clock: its delays count from the same start
    const clock = trace.getAnimations()[0];
    if (!clock) return;

    const tick = () => {
        if (clock.playState === 'finished' || clock.playState === 'idle') {
            value.textContent = format(full);
            return;
        }
        const t = (clock.currentTime || 0) / 1000;
        let n;
        if (t < tTrace) n = 0;
        else if (t < tRough) n = rough * easeInOut((t - tTrace) / (tRough - tTrace));
        else if (t < tLaser) n = rough;
        else n = rough + (full - rough) * Math.min(1, (t - tLaser) / 0.08);
        value.textContent = format(n);
        requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
}

// ========================================
// Case study video: big play button over the poster (only with JS;
// without it the native controls are there)
// ========================================
function initCaseVideo() {
    const box = document.querySelector('.case-video');
    const video = box && box.querySelector('video');
    const button = box && box.querySelector('.case-play');
    if (!video || !button) return;

    // One play control at a time: the big button over the poster, the native bar once it plays
    button.hidden = false;
    video.controls = false;
    button.addEventListener('click', () => video.play());
    video.addEventListener('play', () => {
        box.classList.add('playing');
        video.controls = true;
    });
    video.addEventListener('ended', () => box.classList.remove('playing'));
}

// ========================================
// Image Carousel
// ========================================
function initCarousel() {
    const track = document.querySelector('.gallery-track');
    const items = document.querySelectorAll('.gallery-item');
    const prevBtn = document.querySelector('.carousel-btn-prev');
    const nextBtn = document.querySelector('.carousel-btn-next');
    const dots = document.querySelectorAll('.dot');

    if (!track || items.length === 0) return;

    let currentIndex = 0;
    const totalItems = items.length;

    function updateCarousel() {
        items.forEach(item => item.classList.remove('active'));
        items[currentIndex].classList.add('active');

        dots.forEach((dot, index) => {
            dot.classList.toggle('active', index === currentIndex);
        });
    }

    function nextSlide() {
        currentIndex = (currentIndex + 1) % totalItems;
        updateCarousel();
    }

    function prevSlide() {
        currentIndex = (currentIndex - 1 + totalItems) % totalItems;
        updateCarousel();
    }

    if (nextBtn) nextBtn.addEventListener('click', nextSlide);
    if (prevBtn) prevBtn.addEventListener('click', prevSlide);

    dots.forEach((dot, index) => {
        dot.addEventListener('click', () => {
            currentIndex = index;
            updateCarousel();
        });
    });

    // Keyboard navigation: only while the focus or the pointer is on the gallery
    // (the arrows used to change the screenshot from anywhere in the page)
    const carousel = track.closest('.gallery-carousel') || track;
    document.addEventListener('keydown', (e) => {
        if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
        if (!carousel.contains(document.activeElement) && !carousel.matches(':hover')) return;
        if (e.key === 'ArrowLeft') prevSlide();
        else nextSlide();
    });

    // The ten screenshots are loading="lazy" so the first visit doesn't download them.
    // Slides other than the active one are display:none, and the browser would only fetch
    // them when shown (a blank flash on the first swipe). So when the gallery gets close,
    // all ten switch to eager and download together.
    const lazyImages = track.querySelectorAll('img[loading="lazy"]');
    const loadAll = () => lazyImages.forEach(img => { img.loading = 'eager'; });
    if ('IntersectionObserver' in window) {
        const near = new IntersectionObserver((entries) => {
            if (entries.some(entry => entry.isIntersecting)) {
                loadAll();
                near.disconnect();
            }
        }, { rootMargin: '800px 0px' });
        near.observe(track);
    } else {
        loadAll();
    }
    [prevBtn, nextBtn, ...dots].forEach(el => el && el.addEventListener('click', loadAll, { once: true }));

    // Touch/swipe support
    let touchStartX = 0;
    let touchEndX = 0;

    track.addEventListener('touchstart', (e) => {
        touchStartX = e.changedTouches[0].screenX;
    }, { passive: true });

    track.addEventListener('touchend', (e) => {
        touchEndX = e.changedTouches[0].screenX;
        const diff = touchStartX - touchEndX;
        if (Math.abs(diff) > 50) {
            diff > 0 ? nextSlide() : prevSlide();
        }
    }, { passive: true });
}

// ========================================
// Smooth Scroll for Navigation Links
// ========================================
function initSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(link => {
        link.addEventListener('click', (e) => {
            const targetId = link.getAttribute('href');
            if (targetId === '#') return;

            const targetElement = document.querySelector(targetId);
            if (targetElement) {
                e.preventDefault();
                const headerOffset = 80;
                const elementPosition = targetElement.getBoundingClientRect().top;
                const offsetPosition = elementPosition + window.pageYOffset - headerOffset;

                window.scrollTo({
                    top: offsetPosition,
                    behavior: 'smooth'
                });

                // Keyboard and screen reader users continue from the target, not from the link
                if (!targetElement.matches('a, button, input, select, textarea, [tabindex]')) {
                    targetElement.setAttribute('tabindex', '-1');
                }
                targetElement.focus({ preventScroll: true });
            }
        });
    });
}

// ========================================
// Set Current Year in Footer
// ========================================
function setCurrentYear() {
    const year = new Date().getFullYear();
    document.querySelectorAll('#current-year, .current-year').forEach(el => {
        el.textContent = year;
    });
}

// ========================================
// Header Scroll Effect
// ========================================
window.addEventListener('scroll', () => {
    const header = document.querySelector('.header');
    if (!header) return;

    if (window.scrollY > 50) {
        header.style.boxShadow = '0 2px 10px rgba(0, 0, 0, 0.1)';
    } else {
        header.style.boxShadow = 'none';
    }
});

// ========================================
// Utility: Debounce Function
// ========================================
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

const handleResize = debounce(() => {}, 250);
window.addEventListener('resize', handleResize);

// ========================================
// Accessibility: Focus Visible
// ========================================
document.addEventListener('keydown', (e) => {
    if (e.key === 'Tab') {
        document.body.classList.add('user-is-tabbing');
    }
});

document.addEventListener('mousedown', () => {
    document.body.classList.remove('user-is-tabbing');
});
