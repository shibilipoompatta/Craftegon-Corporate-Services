/**
 * CraftEgon Corporate Services — High-Converting Lead Capture & Automation Engine
 * ==============================================================================
 * Centralizes all form submissions, Indian phone validation, lead payload dispatching,
 * webhook integration, localStorage fail-safe persistence, and WhatsApp service prefilling.
 *
 * @module CCSForms
 * @version 2.0.0
 */

'use strict';

/* ── Indian States Constant ─────────────────────────────────── */
const INDIAN_STATES = [
    'Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar', 'Chhattisgarh',
    'Goa', 'Gujarat', 'Haryana', 'Himachal Pradesh', 'Jharkhand', 'Karnataka',
    'Kerala', 'Madhya Pradesh', 'Maharashtra', 'Manipur', 'Meghalaya',
    'Mizoram', 'Nagaland', 'Odisha', 'Punjab', 'Rajasthan', 'Sikkim',
    'Tamil Nadu', 'Telangana', 'Tripura', 'Uttar Pradesh', 'Uttarakhand',
    'West Bengal', 'Delhi', 'Jammu & Kashmir', 'Ladakh', 'Puducherry', 'Chandigarh'
];

/* ============================================================
   CCSForms Namespace
   ============================================================ */
const CCSForms = (function () {

    /**
     * Retrieves runtime configuration safely
     */
    function _getConfig() {
        return window.CCS_CONFIG || {
            whatsAppNumber: '918606918247',
            email: 'support@craftegon.com',
            webhookUrl: '',
            webhookTimeoutMs: 6000,
            localStorageKey: 'ccs_lead_intakes',
            callbackPromiseMinutes: null
        };
    }

    /**
     * Escapes untrusted strings before inserting into HTML
     */
    function escapeHtml(str) {
        return String(str == null ? '' : str)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;');
    }

    /**
     * Reads UTM tracking parameters
     */
    function _getUtmParams() {
        const params = new URLSearchParams(window.location.search);
        return {
            utm_source: params.get('utm_source') || '',
            utm_medium: params.get('utm_medium') || '',
            utm_campaign: params.get('utm_campaign') || '',
            utm_content: params.get('utm_content') || '',
            utm_term: params.get('utm_term') || ''
        };
    }

    /**
     * Safe query helper
     */
    function _q(form, selector) {
        try { return form.querySelector(selector); } catch (e) { return null; }
    }

    /**
     * Normalizes an Indian phone number to 10 clean digits
     */
    function normalizeIndianPhone(phoneStr) {
        if (!phoneStr) return '';
        let digits = String(phoneStr).replace(/\D/g, '');
        // Remove leading country code +91 or 91 if 12 digits
        if (digits.length === 12 && digits.startsWith('91')) {
            digits = digits.slice(2);
        }
        // Remove leading 0 if 11 digits
        if (digits.length === 11 && digits.startsWith('0')) {
            digits = digits.slice(1);
        }
        return digits;
    }

    /**
     * Displays a clean inline error message below the field
     */
    function showFieldError(field, message) {
        if (!field) return;
        field.classList.add('border-rose-500', 'focus:ring-rose-500', 'bg-rose-50/50');
        field.classList.remove('border-slate-200', 'border-slate-300');
        field.setAttribute('aria-invalid', 'true');

        // Remove existing error message
        const parent = field.parentElement;
        const prev = parent.querySelector('.ccs-form-error');
        if (prev) prev.remove();

        const errId = `ccs-err-${field.name || field.id || Math.random().toString(36).slice(2, 8)}`;
        const err = document.createElement('p');
        err.id = errId;
        err.className = 'ccs-form-error text-[11px] font-bold text-rose-600 mt-1 flex items-center gap-1';
        err.setAttribute('role', 'alert');
        err.textContent = message;
        field.setAttribute('aria-describedby', errId);
        parent.appendChild(err);
    }

    /**
     * Clears all validation errors inside a form
     */
    function clearErrors(form) {
        form.querySelectorAll('.ccs-form-error').forEach(el => el.remove());
        form.querySelectorAll('input, select, textarea').forEach(f => {
            f.classList.remove('border-rose-500', 'focus:ring-rose-500', 'bg-rose-50/50');
            f.classList.add('border-slate-200');
            f.removeAttribute('aria-invalid');
            f.removeAttribute('aria-describedby');
        });
    }

    /**
     * Extracts unified lead intake payload
     */
    function captureFields(form) {
        const utm = _getUtmParams();
        const get = selector => {
            const el = _q(form, selector);
            return el ? el.value.trim() : '';
        };

        const rawPhone = get('input[name="phone"]') || get('input[name="mobile"]') || get('input[type="tel"]');
        const cleanPhone = normalizeIndianPhone(rawPhone);

        const name = get('input[name="user_name"]') || get('input[name="name"]') || get('input[name="full_name"]');
        const email = get('input[name="email"]') || get('input[type="email"]');
        
        let service = form.dataset.serviceId || 
                      get('select[name="category"]') || 
                      get('select[name="service"]') || 
                      get('input[name="service"]') || 
                      get('input[name="service_id"]') || 
                      document.title.split('|')[0].trim();

        const state = get('select[name="selected_state"]') || get('select[name="state"]');
        const message = get('textarea[name="custom_message"]') || get('textarea[name="message"]');

        return {
            name: name,
            phone: cleanPhone,
            raw_phone: rawPhone,
            email: email,
            service_requested: service,
            selected_state: state,
            custom_message: message,
            source_page: window.location.pathname,
            source_url: window.location.href,
            page_title: document.title,
            timestamp: new Date().toISOString(),
            user_agent: navigator.userAgent,
            utm_params: utm
        };
    }

    /**
     * Validates input values against strict Indian formats
     */
    function validate(data, form) {
        const errors = {};

        // 1. Name validation (Min 2 characters)
        if (!data.name || data.name.trim().length < 2) {
            errors.name = 'Please enter your full legal name (at least 2 characters).';
        }

        // 2. Mobile validation (Indian 10-digit starting with 6, 7, 8, or 9)
        const mobileRegex = /^[6-9]\d{9}$/;
        if (!data.phone || !mobileRegex.test(data.phone)) {
            errors.phone = 'Please enter a valid 10-digit Indian mobile number (e.g. 98765 43210).';
        }

        // 3. Email validation (only validate if field is present and filled or required)
        const emailField = _q(form, 'input[name="email"]') || _q(form, 'input[type="email"]');
        if (emailField) {
            const isRequired = emailField.hasAttribute('required');
            const emailVal = data.email || '';
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
            if ((isRequired && !emailVal) || (emailVal && !emailRegex.test(emailVal))) {
                errors.email = 'Please enter a valid business email address.';
            }
        }

        return {
            valid: Object.keys(errors).length === 0,
            errors
        };
    }

    /**
     * LocalStorage fail-safe backup for lead recovery
     */
    function saveLeadLocally(payload) {
        try {
            const cfg = _getConfig();
            const key = cfg.localStorageKey || 'ccs_lead_intakes';
            const stored = JSON.parse(localStorage.getItem(key) || '[]');
            stored.unshift(payload);
            if (stored.length > 50) stored.pop();
            localStorage.setItem(key, JSON.stringify(stored));
            console.log('[CCSForms] Lead successfully secured in localStorage.');
        } catch (e) {
            console.warn('[CCSForms] Local storage access error:', e);
        }
    }

    /**
     * Dispatches lead payload via same-origin fetch() when a real webhook is configured.
     * Verifies HTTP 2xx AND JSON { ok: true } (rejects HTML login/error pages returned with 200).
     */
    async function dispatchLeadPayload(payload) {
        const cfg = _getConfig();
        if (!cfg.webhookUrl) {
            return { delivered: false, reason: 'no_webhook_configured' };
        }

        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), cfg.webhookTimeoutMs || 6000);

        try {
            const response = await fetch(cfg.webhookUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json',
                    'X-Craftegon-Source': 'WebClient-LeadEngine'
                },
                body: JSON.stringify(payload),
                signal: controller.signal
            });
            clearTimeout(timeoutId);

            const contentType = (response.headers.get('content-type') || '').toLowerCase();
            if (!response.ok || !contentType.includes('application/json')) {
                return { delivered: false, reason: `http_${response.status}` };
            }

            const body = await response.json();
            if (!body || body.ok !== true) {
                return { delivered: false, reason: 'invalid_upstream_response' };
            }

            return { delivered: true, data: body };
        } catch (err) {
            clearTimeout(timeoutId);
            return { delivered: false, reason: 'network_error', error: err };
        }
    }

    /**
     * Constructs a plain-text inquiry summary for WhatsApp, email, or clipboard copy
     */
    function buildSummaryText(payload, refId) {
        const lines = [
            'CraftEgon Corporate Services - Inquiry',
            `Ref: ${refId}`,
            `Name: ${payload.name || 'Not provided'}`,
            `Mobile: +91 ${payload.phone || 'Not provided'}`,
            `Email: ${payload.email || 'Not provided'}`,
            `Service: ${payload.service_requested || 'Corporate advisory'}`
        ];
        if (payload.selected_state) lines.push(`State: ${payload.selected_state}`);
        if (payload.custom_message) lines.push(`Notes: ${payload.custom_message}`);
        lines.push(`Page: ${payload.source_url || window.location.href}`);
        return lines.join('\n');
    }

    /**
     * Constructs a dynamic contextual WhatsApp URL
     */
    function getWhatsAppUrl(serviceName, price) {
        const cfg = _getConfig();
        const cleanName = serviceName ? serviceName.trim() : 'corporate compliance';
        let text = `Hi Craftegon, I want to apply for ${cleanName}`;
        if (price) {
            text += ` priced at ${price}`;
        }
        text += '. Please connect me with a CA/CS specialist.';
        return `https://wa.me/${cfg.whatsAppNumber}?text=${encodeURIComponent(text)}`;
    }

    /**
     * Renders an honest status panel (confirmed server receipt OR direct dispatch fallback
     * preserving the user's draft with WhatsApp, email, and copyable summary).
     */
    function renderSuccessState(form, payload, delivered) {
        const cfg = _getConfig();
        const refId = 'CCS-' + Date.now().toString(36).toUpperCase();
        const serviceName = payload.service_requested || 'corporate advisory';
        const summaryText = buildSummaryText(payload, refId);
        const waFollowup = `https://wa.me/${cfg.whatsAppNumber}?text=${encodeURIComponent(summaryText)}`;
        const mailAddr = cfg.email || 'support@craftegon.com';
        const mailUrl = `mailto:${mailAddr}?subject=${encodeURIComponent(`Inquiry ${refId}: ${serviceName}`)}&body=${encodeURIComponent(summaryText)}`;

        const existingPanel = form.parentElement ? form.parentElement.querySelector('.ccs-dispatch-panel') : null;
        if (existingPanel) existingPanel.remove();

        const panel = document.createElement('div');
        panel.className = 'ccs-dispatch-panel mt-4 bg-white rounded-2xl p-6 border shadow-lg text-center space-y-4 ' +
            (delivered ? 'border-emerald-200' : 'border-sky-200');
        panel.setAttribute('role', 'status');
        panel.setAttribute('aria-live', 'polite');

        const badgeText = delivered ? 'Inquiry Received' : 'Ready to Send Directly';
        const badgeClass = delivered
            ? 'text-emerald-700 bg-emerald-50'
            : 'text-sky-800 bg-sky-50';
        const headingText = delivered
            ? `Thank you, ${escapeHtml(payload.name)}`
            : `Details validated, ${escapeHtml(payload.name)}`;
        const bodyText = delivered
            ? `Your inquiry for <strong>${escapeHtml(serviceName)}</strong> was received by our server. Keep your reference below or follow up on WhatsApp or email.`
            : `Online form delivery is not active on this static page yet. Your draft is preserved above. Choose WhatsApp, email, or copy details below to send directly to our desk.`;

        panel.innerHTML = `
            <div>
                <span class="text-[10px] font-bold uppercase tracking-wider px-2.5 py-1 rounded-full ${badgeClass}">
                    ${badgeText}
                </span>
                <h3 class="text-lg font-extrabold text-brand-dark mt-2 mb-1">${headingText}</h3>
                <p class="text-xs sm:text-sm text-slate-600 leading-relaxed max-w-md mx-auto">
                    ${bodyText}
                </p>
            </div>
            <div class="p-3 bg-slate-50 rounded-xl border border-slate-200 text-xs font-mono text-slate-600">
                Ref ID: <span class="font-bold text-slate-900">${escapeHtml(refId)}</span>
            </div>
            <div class="flex flex-col sm:flex-row flex-wrap items-center justify-center gap-2 pt-1">
                <a href="${waFollowup}" target="_blank" rel="noopener noreferrer" class="inline-flex items-center justify-center min-h-[44px] bg-[#25D366] hover:bg-[#20bd5a] text-slate-950 text-xs font-bold px-5 py-2.5 rounded-xl shadow-sm transition">
                    Send via WhatsApp
                </a>
                <a href="${mailUrl}" class="inline-flex items-center justify-center min-h-[44px] bg-sky-700 hover:bg-sky-800 text-white text-xs font-bold px-5 py-2.5 rounded-xl shadow-sm transition">
                    Send via Email
                </a>
                <button type="button" data-copy-summary class="inline-flex items-center justify-center min-h-[44px] bg-slate-100 hover:bg-slate-200 text-slate-900 text-xs font-bold px-5 py-2.5 rounded-xl border border-slate-300 transition">
                    Copy Details
                </button>
            </div>
        `;

        const copyBtn = panel.querySelector('[data-copy-summary]');
        if (copyBtn) {
            copyBtn.addEventListener('click', async () => {
                try {
                    await navigator.clipboard.writeText(summaryText);
                    copyBtn.textContent = 'Copied';
                } catch (e) {
                    copyBtn.textContent = 'Copy unavailable';
                }
            });
        }

        if (delivered) {
            form.reset();
        }
        form.insertAdjacentElement('afterend', panel);
    }

    /**
     * Unified Form Submit Handler
     */
    async function handleLeadSubmit(event) {
        event.preventDefault();
        const form = event.currentTarget || event.target;
        clearErrors(form);

        // Honeypot check (if a hidden honeypot field is present and filled, abort silently)
        const honeypot = _q(form, 'input[name="website_url_check"], input[name="company_website"]');
        if (honeypot && honeypot.value.trim() !== '') {
            return false;
        }

        const payload = captureFields(form);
        const { valid, errors } = validate(payload, form);

        if (!valid) {
            Object.entries(errors).forEach(([fieldKey, message]) => {
                let field = null;
                if (fieldKey === 'name') {
                    field = _q(form, 'input[name="user_name"]') || _q(form, 'input[name="name"]') || _q(form, 'input[name="full_name"]');
                } else if (fieldKey === 'phone') {
                    field = _q(form, 'input[name="phone"]') || _q(form, 'input[name="mobile"]') || _q(form, 'input[type="tel"]');
                } else if (fieldKey === 'email') {
                    field = _q(form, 'input[name="email"]') || _q(form, 'input[type="email"]');
                }
                if (field) showFieldError(field, message);
            });

            const firstErr = form.querySelector('.border-rose-500');
            if (firstErr) firstErr.focus();
            return false;
        }

        // Set button loading state
        const submitBtn = form.querySelector('button[type="submit"]') || form.querySelector('input[type="submit"]');
        const origText = submitBtn ? submitBtn.innerHTML : 'Submit';
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.textContent = 'Checking inquiry...';
        }

        // 1. Optional local draft backup (only when enabled)
        if (_getConfig().enableLocalStorageBackup) {
            saveLeadLocally(payload);
        }

        // 2. Dispatch to webhook only if configured & verify JSON { ok: true }
        const result = await dispatchLeadPayload(payload);

        // 3. Track DPDP-filtered analytics event
        try {
            if (window.CCSAnalytics && typeof window.CCSAnalytics.trackLeadSubmission === 'function') {
                window.CCSAnalytics.trackLeadSubmission(payload);
            }
        } catch (analyticsErr) {
            console.warn('[CCSForms] Analytics dispatch skipped:', analyticsErr);
        }

        if (submitBtn) {
            submitBtn.disabled = false;
            submitBtn.innerHTML = origText;
        }

        // 4. Render honest receipt or direct-dispatch fallback (preserving draft on failure/static)
        renderSuccessState(form, payload, result.delivered === true);
        return result.delivered === true;
    }

    /**
     * Auto-populates service dropdowns based on page route
     */
    function autoPopulateServiceSelector() {
        const path = window.location.pathname.toLowerCase();
        let targetCategory = '';

        if (path.includes('gst')) targetCategory = 'gst-advisory';
        else if (path.includes('pvt-ltd') || path.includes('business-setup') || path.includes('llp') || path.includes('opc')) targetCategory = 'business-setup';
        else if (path.includes('trademark') || path.includes('brand-protection')) targetCategory = 'brand-protection';
        else if (path.includes('corporate-governance')) targetCategory = 'corporate-governance';
        else if (path.includes('direct-tax') || path.includes('tax')) targetCategory = 'direct-tax';
        else if (path.includes('workforce-digital')) targetCategory = 'workforce-digital';

        if (!targetCategory) return;

        document.querySelectorAll('select[name="category"]').forEach(select => {
            for (let i = 0; i < select.options.length; i++) {
                if (select.options[i].value === targetCategory) {
                    select.selectedIndex = i;
                    break;
                }
            }
        });
    }

    /**
     * Upgrades all WhatsApp buttons to contextual prefilled URLs
     */
    function enhanceWhatsAppButtons() {
        // 1. Explicit data attributes
        document.querySelectorAll('[data-wa-service]').forEach(btn => {
            const service = btn.dataset.waService || '';
            const price = btn.dataset.waPrice || '';
            btn.href = getWhatsAppUrl(service, price);
        });

        // 2. Dynamic card inference for any service cards & pricing tables
        document.querySelectorAll('a[href*="wa.me/918606918247"]').forEach(btn => {
            if (btn.id === 'ccs-mobile-sticky-bar' || btn.closest('#ccs-mobile-sticky-bar') || btn.closest('#ccs-desktop-floating-cta')) {
                return;
            }
            const card = btn.closest('.group, [data-service-card], .rounded-2xl, .rounded-3xl, .bg-white');
            if (card) {
                const heading = card.querySelector('h2, h3, h4');
                const priceEl = card.querySelector('.font-black, .font-extrabold, .text-2xl, .text-3xl');
                if (heading) {
                    const sName = heading.textContent.trim();
                    const sPrice = priceEl ? priceEl.textContent.trim().replace('+ State Stamp Duty', '').replace('+ GST', '').replace('+ statutory fee', '').trim() : '';
                    if (sName && sName.length > 2 && !btn.href.includes(encodeURIComponent(sName))) {
                        btn.href = getWhatsAppUrl(sName, sPrice);
                    }
                }
            }
        });
    }

    /**
     * Populates state selects
     */
    function populateStateSelects() {
        document.querySelectorAll('select[name="selected_state"], select[name="state"]').forEach(select => {
            if (select.options.length > 2) return;
            INDIAN_STATES.forEach(st => {
                const opt = document.createElement('option');
                opt.value = st;
                opt.textContent = st;
                select.appendChild(opt);
            });
        });
    }

    /**
     * Initializer
     */
    function init() {
        autoPopulateServiceSelector();
        populateStateSelects();
        enhanceWhatsAppButtons();

        // Bind all CCS forms and standard lead forms
        const forms = document.querySelectorAll('form[data-ccs-form], form#heroForm, form#contactForm, form#sidebarForm, form#knowledgeSidebarForm');
        forms.forEach(f => {
            f.removeEventListener('submit', handleLeadSubmit);
            f.addEventListener('submit', handleLeadSubmit);

            // Real-time error dismissal on input
            f.querySelectorAll('input, select, textarea').forEach(input => {
                input.addEventListener('input', () => {
                    input.classList.remove('border-rose-500', 'focus:ring-rose-500', 'bg-rose-50/50');
                    input.classList.add('border-slate-200');
                    const err = input.parentElement.querySelector('.ccs-form-error');
                    if (err) err.remove();
                });
            });
        });

        console.log(`[CCSForms] Conversion Engine active across ${forms.length} forms.`);
    }

    return {
        init,
        handleLeadSubmit,
        captureFields,
        validate,
        normalizeIndianPhone,
        dispatchLeadPayload,
        saveLeadLocally,
        getWhatsAppUrl,
        renderSuccessState,
        INDIAN_STATES
    };
})();

// Global exposure
if (typeof window !== 'undefined') {
    window.CCSForms = CCSForms;
    window.handleHeroSubmit = function (e) {
        return CCSForms.handleLeadSubmit(e);
    };
    window.handleSidebarSubmit = function (e) {
        return CCSForms.handleLeadSubmit(e);
    };

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', CCSForms.init);
    } else {
        CCSForms.init();
    }
}
