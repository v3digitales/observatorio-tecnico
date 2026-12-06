(function () {
  // 1. Dropdowns de escritorio
  var triggers = document.querySelectorAll('[data-dropdown-btn]');
  function closeAllDropdowns() {
    document.querySelectorAll('[data-dropdown-panel]').forEach(function (p) {
      p.classList.remove('open');
    });
    triggers.forEach(function (b) {
      b.setAttribute('aria-expanded', 'false');
    });
  }

  triggers.forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      var targetId = btn.getAttribute('data-dropdown-btn');
      var panel = document.getElementById(targetId);
      if (!panel) return;
      var wasOpen = panel.classList.contains('open');
      closeAllDropdowns();
      if (!wasOpen) {
        panel.classList.add('open');
        btn.setAttribute('aria-expanded', 'true');
      }
    });
  });

  document.addEventListener('click', function (e) {
    if (!e.target.closest('.nav-item')) closeAllDropdowns();
  });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') closeAllDropdowns();
  });

  // 2. Menú móvil
  var mobileBtn = document.getElementById('mobile-menu-btn');
  var mobileDrawer = document.getElementById('mobile-drawer');
  if (mobileBtn && mobileDrawer) {
    mobileBtn.addEventListener('click', function () {
      var open = mobileDrawer.classList.toggle('open');
      mobileBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  // 3. Acordeón FAQ doble columna
  document.querySelectorAll('.faq-btn').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var item = btn.closest('.faq-item');
      if (!item) return;
      var isOpen = item.classList.toggle('open');
      btn.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
    });
  });

  // 4. Buscador y filtro de categorías en portada
  var grid = document.getElementById('guides-grid');
  var searchInputs = document.querySelectorAll('[data-guide-search]');
  var pills = document.querySelectorAll('[data-cat-filter]');
  var emptyState = document.getElementById('guides-empty');
  var countEl = document.getElementById('guides-visible-count');
  var activeCat = 'all';
  var activeQuery = '';

  function normalizeText(str) {
    return (str || '')
      .toLowerCase()
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '');
  }

  function applyGuideFilter() {
    if (!grid) return;
    var cards = grid.querySelectorAll('[data-guide-card]');
    var visible = 0;
    var qNorm = normalizeText(activeQuery.trim());
    cards.forEach(function (card) {
      var cat = card.getAttribute('data-cat') || '';
      var haystack = normalizeText(card.getAttribute('data-search') || card.textContent);
      var matchCat = activeCat === 'all' || cat === activeCat;
      var matchQ = !qNorm || haystack.indexOf(qNorm) !== -1;
      if (matchCat && matchQ) {
        card.style.display = '';
        visible++;
      } else {
        card.style.display = 'none';
      }
    });
    if (emptyState) emptyState.style.display = visible === 0 ? 'block' : 'none';
    if (countEl) countEl.textContent = String(visible);
  }

  if (grid) {
    var params = new URLSearchParams(window.location.search);
    if (params.get('cat')) {
      activeCat = params.get('cat');
      pills.forEach(function (p) {
        p.classList.toggle('active', p.getAttribute('data-cat-filter') === activeCat);
      });
    }
    if (params.get('q')) {
      activeQuery = params.get('q');
      searchInputs.forEach(function (inp) { inp.value = activeQuery; });
    }
    applyGuideFilter();
  }

  searchInputs.forEach(function (inp) {
    inp.addEventListener('input', function () {
      activeQuery = inp.value;
      searchInputs.forEach(function (other) {
        if (other !== inp) other.value = activeQuery;
      });
      if (grid) applyGuideFilter();
    });

    inp.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' && !grid) {
        e.preventDefault();
        var base = inp.getAttribute('data-home-url') || './index.html';
        window.location.href = base + '?q=' + encodeURIComponent(inp.value.trim());
      }
    });
  });

  pills.forEach(function (pill) {
    pill.addEventListener('click', function () {
      activeCat = pill.getAttribute('data-cat-filter') || 'all';
      pills.forEach(function (p) { p.classList.remove('active'); });
      pill.classList.add('active');
      applyGuideFilter();
    });
  });

  document.querySelectorAll('[data-cat-jump]').forEach(function (link) {
    link.addEventListener('click', function (e) {
      e.preventDefault();
      activeCat = link.getAttribute('data-cat-jump') || 'all';
      pills.forEach(function (p) {
        p.classList.toggle('active', p.getAttribute('data-cat-filter') === activeCat);
      });
      applyGuideFilter();
      var catSec = document.getElementById('catalogo');
      if (catSec) catSec.scrollIntoView({ behavior: 'smooth' });
    });
  });

  // 5. Consentimiento de cookies ligero
  var CONSENT_KEY = 'ot_cookie_consent_v1';
  var banner = document.getElementById('cookie-banner');
  if (banner && !localStorage.getItem(CONSENT_KEY)) {
    banner.classList.add('show');
  }

  window.otSetCookieConsent = function (mode) {
    var payload = {
      necessary: true,
      analytics: mode === 'all',
      advertising: mode === 'all',
      updatedAt: new Date().toISOString()
    };
    localStorage.setItem(CONSENT_KEY, JSON.stringify(payload));
    if (banner) banner.classList.remove('show');
    var status = document.getElementById('cookie-status-msg');
    if (status) {
      status.textContent = mode === 'all'
        ? 'Preferencias guardadas: cookies técnicas, analíticas y publicitarias activadas.'
        : 'Preferencias guardadas: solo cookies técnicas estrictamente necesarias activas.';
      status.style.display = 'block';
    }
  };
})();
