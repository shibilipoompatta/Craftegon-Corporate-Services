/**
 * CraftEgon Corporate Services — Core UI & Accessibility Controller
 * WCAG 2.1 AA Compliant Mobile Drawer Focus Trap & Keyboard Navigation
 */

document.addEventListener('DOMContentLoaded', () => {
  initMobileNav();
  initHeaderScroll();
  initLifecycleTabs();
});

/**
 * Mobile Navigation Drawer with Strict Focus Trap & Restoration
 */
function initMobileNav() {
  const menuToggle = document.querySelector('.menu-toggle');
  const mobileDrawer = document.querySelector('.mobile-drawer');

  if (!menuToggle || !mobileDrawer) return;

  function openDrawer() {
    menuToggle.setAttribute('aria-expanded', 'true');
    mobileDrawer.classList.add('open');
    mobileDrawer.removeAttribute('aria-hidden');
    document.body.style.overflow = 'hidden';

    // Focus the first focusable element inside the drawer
    const focusable = mobileDrawer.querySelectorAll('a, button');
    if (focusable.length) {
      setTimeout(() => focusable[0].focus(), 50);
    }
  }

  function closeDrawer() {
    menuToggle.setAttribute('aria-expanded', 'false');
    mobileDrawer.classList.remove('open');
    mobileDrawer.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
    menuToggle.focus();
  }

  menuToggle.addEventListener('click', () => {
    const isExpanded = menuToggle.getAttribute('aria-expanded') === 'true';
    if (isExpanded) {
      closeDrawer();
    } else {
      openDrawer();
    }
  });

  // Close when clicking any link inside drawer
  mobileDrawer.querySelectorAll('a').forEach(link => {
    link.addEventListener('click', () => {
      closeDrawer();
    });
  });

  // Accessible Focus Trap & Escape Key Handling
  mobileDrawer.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      e.preventDefault();
      closeDrawer();
      return;
    }

    if (e.key === 'Tab') {
      const focusable = Array.from(mobileDrawer.querySelectorAll('a, button, [tabindex]:not([tabindex="-1"])'));
      if (!focusable.length) return;

      const firstElement = focusable[0];
      const lastElement = focusable[focusable.length - 1];

      if (e.shiftKey) {
        if (document.activeElement === firstElement) {
          e.preventDefault();
          lastElement.focus();
        }
      } else {
        if (document.activeElement === lastElement) {
          e.preventDefault();
          firstElement.focus();
        }
      }
    }
  });

  // Global Escape backup
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && mobileDrawer.classList.contains('open')) {
      closeDrawer();
    }
  });
}

/**
 * Sticky Header Elevation on Scroll
 */
function initHeaderScroll() {
  const header = document.querySelector('.site-header');
  if (!header) return;

  window.addEventListener('scroll', () => {
    if (window.scrollY > 20) {
      header.classList.add('scrolled');
    } else {
      header.classList.remove('scrolled');
    }
  }, { passive: true });
}

/**
 * 6-Stage Business Lifecycle Tabs (Accessible ARIA Controller)
 */
function initLifecycleTabs() {
  const tabList = document.querySelector('.lifecycle-nav');
  if (!tabList) return;

  const tabs = tabList.querySelectorAll('.lifecycle-tab');
  const panels = document.querySelectorAll('.stage-panel');

  tabs.forEach(tab => {
    tab.addEventListener('click', () => {
      const targetStage = tab.getAttribute('data-stage');

      // Update tabs state
      tabs.forEach(t => {
        t.classList.remove('active');
        t.setAttribute('aria-selected', 'false');
      });
      tab.classList.add('active');
      tab.setAttribute('aria-selected', 'true');

      // Update panels state
      panels.forEach(p => {
        if (p.getAttribute('data-stage-panel') === targetStage) {
          p.classList.add('active');
          p.removeAttribute('hidden');
        } else {
          p.classList.remove('active');
          p.setAttribute('hidden', 'true');
        }
      });
    });

    // Keyboard navigation (Left / Right Arrow)
    tab.addEventListener('keydown', (e) => {
      const tabArray = Array.from(tabs);
      const currentIndex = tabArray.indexOf(tab);

      let nextIndex = null;
      if (e.key === 'ArrowRight') {
        nextIndex = (currentIndex + 1) % tabArray.length;
      } else if (e.key === 'ArrowLeft') {
        nextIndex = (currentIndex - 1 + tabArray.length) % tabArray.length;
      }

      if (nextIndex !== null) {
        e.preventDefault();
        tabArray[nextIndex].focus();
        tabArray[nextIndex].click();
      }
    });
  });
}
