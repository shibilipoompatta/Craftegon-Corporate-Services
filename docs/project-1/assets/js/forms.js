/**
 * CraftEgon Corporate Services — Consultation Desk & Form Validation Controller
 * WCAG 2.1 AA Dynamic Error Association (aria-describedby) & Focus Management
 */

document.addEventListener('DOMContentLoaded', () => {
  initConsultationForms();
});

const STATUTORY_REGEXES = {
  phone: /^(\+91[\-\s]?)?[6-9]\d{9}$/,
  email: /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/,
  pan: /^[A-Z]{5}[0-9]{4}[A-Z]{1}$/,
  gstin: /^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$/,
  cin: /^[LU]{1}[0-9]{5}[A-Z]{2}[0-9]{4}[A-Z]{3}[0-9]{6}$/,
  din: /^[0-9]{8}$/
};

const CORPORATE_DESK = {
  whatsapp: '918606918247',
  email: 'admin@craftegon.com',
  name: 'CraftEgon Corporate Services Desk'
};

function initConsultationForms() {
  const forms = document.querySelectorAll('.consultation-form');

  forms.forEach(form => {
    // Format helpers on inputs (auto-uppercase for statutory IDs)
    const uppercaseInputs = form.querySelectorAll('[data-uppercase]');
    uppercaseInputs.forEach(input => {
      input.addEventListener('input', () => {
        input.value = input.value.toUpperCase();
      });
    });

    // Mark required fields with aria-required="true"
    form.querySelectorAll('[required]').forEach(input => {
      input.setAttribute('aria-required', 'true');
    });

    form.addEventListener('submit', (e) => {
      e.preventDefault();
      handleFormSubmission(form);
    });
  });
}

function handleFormSubmission(form) {
  // 1. Anti-spam Honeypot Check
  const honeypot = form.querySelector('input[name="website_url_check"]');
  if (honeypot && honeypot.value.trim() !== '') {
    // Silent fail for bots: simulate success
    displayDispatchModal(form, { name: 'Enquiry Received', isBot: true });
    return;
  }

  // 2. Validate fields
  let isValid = true;
  let firstInvalidElement = null;
  const formData = {};

  // Helper to flag invalid
  function flagInvalid(input, errorEl, message) {
    showFieldError(input, errorEl, message);
    isValid = false;
    if (!firstInvalidElement) {
      firstInvalidElement = input;
    }
  }

  // Required Text / Selects
  const requiredInputs = form.querySelectorAll('[required]');
  requiredInputs.forEach(input => {
    const fieldName = input.name;
    const val = (input.value || '').trim();
    const errorEl = form.querySelector(`#error-${fieldName}`) || form.querySelector(`[data-error-for="${fieldName}"]`);

    if (!val) {
      flagInvalid(input, errorEl, 'This field is required');
    } else {
      clearFieldError(input, errorEl);
      formData[fieldName] = val;
    }
  });

  // Phone Validation
  const phoneInput = form.querySelector('input[type="tel"]');
  if (phoneInput && phoneInput.value.trim()) {
    const rawPhone = phoneInput.value.trim().replace(/[\s\-]/g, '');
    const errorEl = form.querySelector(`#error-${phoneInput.name}`) || form.querySelector(`[data-error-for="${phoneInput.name}"]`);
    if (!STATUTORY_REGEXES.phone.test(rawPhone)) {
      flagInvalid(phoneInput, errorEl, 'Please enter a valid 10-digit Indian mobile number');
    } else {
      clearFieldError(phoneInput, errorEl);
      formData[phoneInput.name] = rawPhone;
    }
  }

  // Email Validation
  const emailInput = form.querySelector('input[type="email"]');
  if (emailInput && emailInput.value.trim()) {
    const emailVal = emailInput.value.trim();
    const errorEl = form.querySelector(`#error-${emailInput.name}`) || form.querySelector(`[data-error-for="${emailInput.name}"]`);
    if (!STATUTORY_REGEXES.email.test(emailVal)) {
      flagInvalid(emailInput, errorEl, 'Please enter a valid business email address');
    } else {
      clearFieldError(emailInput, errorEl);
      formData[emailInput.name] = emailVal;
    }
  }

  // Optional Statutory Identifiers Validation
  const panInput = form.querySelector('[name="pan_number"]');
  if (panInput && panInput.value.trim()) {
    const panVal = panInput.value.trim().toUpperCase();
    const errorEl = form.querySelector(`#error-pan_number`) || form.querySelector(`[data-error-for="pan_number"]`);
    if (!STATUTORY_REGEXES.pan.test(panVal)) {
      flagInvalid(panInput, errorEl, 'Format must be 5 letters, 4 digits, 1 letter (e.g. ABCDE1234F)');
    } else {
      clearFieldError(panInput, errorEl);
      formData.pan_number = panVal;
    }
  }

  const gstinInput = form.querySelector('[name="gstin_number"]');
  if (gstinInput && gstinInput.value.trim()) {
    const gstinVal = gstinInput.value.trim().toUpperCase();
    const errorEl = form.querySelector(`#error-gstin_number`) || form.querySelector(`[data-error-for="gstin_number"]`);
    if (!STATUTORY_REGEXES.gstin.test(gstinVal)) {
      flagInvalid(gstinInput, errorEl, 'Format must be valid 15-character GSTIN (e.g. 32AAAAA0000A1Z5)');
    } else {
      clearFieldError(gstinInput, errorEl);
      formData.gstin_number = gstinVal;
    }
  }

  const dinInput = form.querySelector('[name="din_number"]');
  if (dinInput && dinInput.value.trim()) {
    const dinVal = dinInput.value.trim();
    const errorEl = form.querySelector(`#error-din_number`) || form.querySelector(`[data-error-for="din_number"]`);
    if (!STATUTORY_REGEXES.din.test(dinVal)) {
      flagInvalid(dinInput, errorEl, 'DIN must be exactly 8 digits (e.g. 01234567)');
    } else {
      clearFieldError(dinInput, errorEl);
      formData.din_number = dinVal;
    }
  }

  if (!isValid && firstInvalidElement) {
    firstInvalidElement.focus();
    return;
  }

  // Additional non-required fields
  const allInputs = form.querySelectorAll('input, select, textarea');
  allInputs.forEach(i => {
    if (i.name && !formData[i.name] && i.value) {
      formData[i.name] = i.value.trim();
    }
  });

  // Display High-Trust Dispatch Action Card
  displayDispatchModal(form, formData);
}

function showFieldError(input, errorEl, message) {
  input.classList.add('input-invalid');
  input.setAttribute('aria-invalid', 'true');
  if (errorEl) {
    errorEl.textContent = message;
    errorEl.classList.add('visible');
    if (errorEl.id) {
      input.setAttribute('aria-describedby', errorEl.id);
    }
  }
}

function clearFieldError(input, errorEl) {
  input.classList.remove('input-invalid');
  input.removeAttribute('aria-invalid');
  input.removeAttribute('aria-describedby');
  if (errorEl) {
    errorEl.textContent = '';
    errorEl.classList.remove('visible');
  }
}

function displayDispatchModal(form, data) {
  const dispatchCard = document.getElementById('consultationDispatchCard') || createDispatchCard(form);

  const clientName = data.client_name || data.name || 'Corporate Founder';
  const serviceNeed = data.service_need || data.service || 'Corporate Services Consultation';
  const phone = data.client_phone || data.phone || 'Provided via desk';
  const email = data.client_email || data.email || 'Provided via desk';
  const notes = data.client_notes || data.message || 'Direct intake request';

  // Construct structured text for WhatsApp & Email
  const summaryText = 
`*CraftEgon Corporate Services - Advisory Intake*
━━━━━━━━━━━━━━━━━━━━━━━━━
• *Client Name:* ${clientName}
• *Service Required:* ${serviceNeed}
• *Mobile:* ${phone}
• *Email:* ${email}
${data.pan_number ? `• *PAN:* ${data.pan_number}\n` : ''}${data.din_number ? `• *DIN:* ${data.din_number}\n` : ''}${data.gstin_number ? `• *GSTIN:* ${data.gstin_number}\n` : ''}• *Brief / Query:* ${notes}
━━━━━━━━━━━━━━━━━━━━━━━━━
_Transmitted via ccs.craftegon.com Consultation Desk_`;

  const waUrl = `https://wa.me/${CORPORATE_DESK.whatsapp}?text=${encodeURIComponent(summaryText)}`;
  const mailSubject = encodeURIComponent(`Corporate Services Scoping: ${serviceNeed} - ${clientName}`);
  const mailBody = encodeURIComponent(summaryText.replace(/\*/g, ''));
  const mailUrl = `mailto:${CORPORATE_DESK.email}?subject=${mailSubject}&body=${mailBody}`;

  dispatchCard.innerHTML = `
    <div class="dispatch-header">
      <div>
        <h3 class="dispatch-title" id="dispatchCardTitle">Enquiry Validated & Ready for Desk Routing</h3>
        <p style="color: var(--color-accent-100); font-size: var(--text-xs); margin-bottom: 0;">
          Direct Corporate Advisory Desk • Mon to Sat, 9:00 AM to 7:00 PM IST
        </p>
      </div>
      <button type="button" class="btn btn-outline btn-sm" id="closeDispatchBtn" style="color: #fff; border-color: rgba(255,255,255,0.4); min-height: 44px; min-width: 44px;" aria-label="Close consultation dispatch and return to form">✕</button>
    </div>
    <div class="dispatch-lead-summary">
      <p style="margin-bottom: 0.5rem; color: #fff;"><strong>Intake Scoping Summary:</strong></p>
      <div style="font-family: var(--font-mono); font-size: 0.85rem; color: var(--color-accent-100);">
        <div><strong>Client:</strong> ${escapeHtml(clientName)}</div>
        <div><strong>Need:</strong> ${escapeHtml(serviceNeed)}</div>
        <div><strong>Contact:</strong> ${escapeHtml(phone)} | ${escapeHtml(email)}</div>
      </div>
      <p style="margin-top: 0.75rem; margin-bottom: 0; font-size: var(--text-xs); color: #cbd5e1;">
        To uphold strict data privacy and guarantee same-day turnaround, select your preferred direct coordination channel below.
      </p>
    </div>
    <div class="dispatch-actions">
      <a href="${waUrl}" target="_blank" rel="noopener noreferrer" class="btn btn-whatsapp btn-lg" id="primaryWhatsAppAction">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" style="margin-right: 6px;"><path d="M.057 24l1.687-6.163c-1.041-1.804-1.588-3.849-1.587-5.946.003-6.556 5.338-11.891 11.893-11.891 3.181.001 6.167 1.24 8.413 3.488 2.245 2.248 3.481 5.236 3.48 8.414-.003 6.557-5.338 11.892-11.893 11.892-1.99-.001-3.951-.5-5.688-1.448l-6.305 1.654zm6.597-3.807c1.676.995 3.276 1.591 5.392 1.592 5.448 0 9.886-4.434 9.889-9.885.002-5.462-4.415-9.89-9.881-9.892-5.452 0-9.887 4.434-9.889 9.884-.001 2.225.651 3.891 1.746 5.634l-.999 3.648 3.742-.981z"/></svg>
        Connect via WhatsApp Desk
      </a>
      <a href="${mailUrl}" class="btn btn-accent btn-lg">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true" style="margin-right: 6px;"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"></path><polyline points="22,6 12,13 2,6"></polyline></svg>
        Transmit via Secure Email
      </a>
    </div>
  `;

  dispatchCard.setAttribute('role', 'region');
  dispatchCard.setAttribute('aria-labelledby', 'dispatchCardTitle');
  dispatchCard.classList.add('active');
  form.style.display = 'none';

  // Smooth scroll and focus the primary WhatsApp action button
  dispatchCard.scrollIntoView({ behavior: 'smooth', block: 'center' });
  const primaryAction = dispatchCard.querySelector('#primaryWhatsAppAction');
  if (primaryAction) {
    setTimeout(() => primaryAction.focus(), 200);
  }

  // Handle closing dispatch card
  const closeBtn = dispatchCard.querySelector('#closeDispatchBtn');
  function closeDispatch() {
    dispatchCard.classList.remove('active');
    form.style.display = '';
    form.reset();
    const firstInput = form.querySelector('input:not([type="hidden"])');
    if (firstInput) firstInput.focus();
  }

  if (closeBtn) {
    closeBtn.addEventListener('click', closeDispatch);
  }

  dispatchCard.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      e.preventDefault();
      closeDispatch();
    }
  });
}

function createDispatchCard(form) {
  const card = document.createElement('div');
  card.id = 'consultationDispatchCard';
  card.className = 'dispatch-card';
  form.parentNode.insertBefore(card, form.nextSibling);
  return card;
}

function escapeHtml(str) {
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}
