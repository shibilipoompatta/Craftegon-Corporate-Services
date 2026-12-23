/**
 * CraftEgon Corporate Services — Service Catalog Filter & Search Engine
 * Accessible Live Search with Screen-Reader Feedback (ARIA-Live)
 */

document.addEventListener('DOMContentLoaded', () => {
  initServiceFilters();
});

function initServiceFilters() {
  const searchInput = document.getElementById('serviceSearchInput');
  const tierButtons = document.querySelectorAll('[data-filter-tier]');
  const stageSelect = document.getElementById('stageSelectFilter');
  const serviceCards = document.querySelectorAll('.service-grid-item');
  const counterElement = document.getElementById('servicesCountDisplay');
  const emptyState = document.getElementById('servicesEmptyState');
  const announcer = document.getElementById('servicesLiveAnnouncer');

  if (!serviceCards.length) return;

  let currentTier = 'all';
  let currentStage = 'all';
  let searchQuery = '';

  function announceStatus(message) {
    if (announcer) {
      announcer.textContent = message;
    }
  }

  function applyFilters() {
    let visibleCount = 0;

    serviceCards.forEach(card => {
      const cardTier = card.getAttribute('data-tier') || '';
      const cardStage = card.getAttribute('data-stage') || '';
      const cardText = (card.textContent || '').toLowerCase();

      const matchesTier = currentTier === 'all' || cardTier === currentTier;
      const matchesStage = currentStage === 'all' || cardStage === currentStage;
      const matchesSearch = !searchQuery || cardText.includes(searchQuery);

      if (matchesTier && matchesStage && matchesSearch) {
        card.style.display = '';
        visibleCount++;
      } else {
        card.style.display = 'none';
      }
    });

    if (counterElement) {
      counterElement.textContent = visibleCount;
    }

    if (emptyState) {
      emptyState.style.display = visibleCount === 0 ? 'block' : 'none';
    }

    // Accessible live announcement
    const tierLabel = currentTier === 'all' ? 'All tiers' : `${currentTier} tier`;
    const stageLabel = currentStage === 'all' ? 'all stages' : `${currentStage} stage`;
    const msg = `Showing ${visibleCount} service${visibleCount === 1 ? '' : 's'} for ${tierLabel}, ${stageLabel}${searchQuery ? `, matching "${searchQuery}"` : ''}.`;
    announceStatus(msg);
  }

  // Search input with debounce
  if (searchInput) {
    let debounceTimer;
    searchInput.addEventListener('input', (e) => {
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(() => {
        searchQuery = (e.target.value || '').trim().toLowerCase();
        applyFilters();
      }, 150);
    });
  }

  // Tier filter buttons
  tierButtons.forEach(btn => {
    btn.addEventListener('click', () => {
      tierButtons.forEach(b => {
        b.classList.remove('active');
        b.setAttribute('aria-pressed', 'false');
      });
      btn.classList.add('active');
      btn.setAttribute('aria-pressed', 'true');
      currentTier = btn.getAttribute('data-filter-tier') || 'all';
      applyFilters();
    });
  });

  // Stage dropdown selector
  if (stageSelect) {
    stageSelect.addEventListener('change', (e) => {
      currentStage = e.target.value;
      applyFilters();
    });
  }

  // Initial count
  applyFilters();
}
