/**
 * CraftEgon Corporate Services — Production Analytics & Event Tracking Engine
 * ===========================================================================
 * Modular Google Analytics 4 (GA4) and Google Tag Manager (GTM) tracker.
 * Auto-captures high-intent conversion actions, telephony interactions,
 * WhatsApp escalations, and calculator usage while enforcing DPDP privacy compliance.
 *
 * @module CCSAnalytics
 * @version 1.0.0
 */

(function () {
    'use strict';

    // Prevent duplicate initializations
    if (window.CCSAnalytics) return;

    /**
     * Retrieve configuration safely
     */
    function _getConfig() {
        return window.CCS_CONFIG || {
            gaMeasurementId: '',
            gtmId: '',
            enableAnalytics: false,
            enableDebugLogging: false
        };
    }

    /**
     * Safe console logging for development/debugging
     */
    function _log(...args) {
        const cfg = _getConfig();
        if (cfg.enableDebugLogging) {
            console.log('[CCSAnalytics]', ...args);
        }
    }

    /**
     * Strict DPDP & Privacy Filter:
     * Strips any identifiable user information (PII) before transmission to analytics.
     */
    function sanitizeParams(params) {
        if (!params || typeof params !== 'object') return {};
        const safe = {};
        const sensitiveKeys = [
            'phone', 'mobile', 'telephone', 'tel', 'email', 'name', 'full_name',
            'first_name', 'last_name', 'pan', 'aadhaar', 'address', 'password',
            'token', 'secret', 'user_phone', 'user_email'
        ];

        for (const [key, value] of Object.entries(params)) {
            const lowerKey = key.toLowerCase();
            const isSensitive = sensitiveKeys.some(s => lowerKey.includes(s));
            if (!isSensitive) {
                if (typeof value === 'string' || typeof value === 'number' || typeof value === 'boolean') {
                    safe[key] = value;
                }
            }
        }
        return safe;
    }

    /**
     * Initialize Google Tag Manager / GA4 Data Layer
     */
    function initDataLayer() {
        window.dataLayer = window.dataLayer || [];
        if (!window.gtag) {
            window.gtag = function () {
                window.dataLayer.push(arguments);
            };
        }
    }

    /**
     * Dynamically inject GA4 gtag.js script asynchronously (non-blocking)
     */
    function loadGoogleAnalytics(measurementId) {
        const isPlaceholder = !measurementId ||
            measurementId.includes('XXXXXXXXXX') ||
            measurementId === 'G-CRAFTEGON2026';
        if (isPlaceholder || !/^G-[A-Z0-9]+$/i.test(measurementId)) {
            _log('No live GA4 Measurement ID configured. Analytics script skipped.');
            return;
        }

        // Avoid injecting twice
        if (document.querySelector(`script[src*="googletagmanager.com/gtag/js?id=${measurementId}"]`)) {
            return;
        }

        try {
            const script = document.createElement('script');
            script.async = true;
            script.src = `https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(measurementId)}`;
            script.onerror = function () {
                _log('Failed to load Google Tag Manager script.');
            };
            const firstScript = document.getElementsByTagName('script')[0];
            if (firstScript && firstScript.parentNode) {
                firstScript.parentNode.insertBefore(script, firstScript);
            } else {
                document.head.appendChild(script);
            }

            window.gtag('js', new Date());
            window.gtag('config', measurementId, {
                anonymize_ip: true,
                send_page_view: true
            });
            _log('GA4 Script successfully registered with ID:', measurementId);
        } catch (e) {
            _log('Error initializing GA4 script:', e);
        }
    }

    /**
     * Core Event Tracker Method
     * Dispatches sanitized events to gtag and dataLayer
     */
    function trackEvent(eventName, params) {
        if (!_getConfig().enableAnalytics) return;

        try {
            initDataLayer();
            const safeParams = sanitizeParams(params);
            safeParams.timestamp = new Date().toISOString();
            safeParams.page_location = window.location.pathname;

            // Push to GA4
            if (typeof window.gtag === 'function') {
                window.gtag('event', eventName, safeParams);
            }

            // Push to GTM dataLayer
            window.dataLayer.push({
                event: eventName,
                ...safeParams
            });

            _log(`[Event Tracked] ${eventName}:`, safeParams);
        } catch (err) {
            _log('Error dispatching event:', err);
        }
    }

    /**
     * Event Helper: Lead Form Submissions
     */
    function trackLeadSubmission(payload) {
        const serviceName = (payload && payload.service_requested) ? payload.service_requested : 'Corporate Advisory';
        const formType = (payload && payload.form_type) ? payload.form_type : 'lead_intake_form';

        trackEvent('lead_form_submitted', {
            service_name: serviceName,
            form_type: formType,
            page_title: document.title
        });
    }

    /**
     * Event Helper: WhatsApp Escalation Click
     */
    function trackWhatsAppClick(ctaLocation, serviceIntent) {
        trackEvent('whatsapp_click', {
            cta_location: ctaLocation || 'floating_action_button',
            service_intent: serviceIntent || 'general_compliance_inquiry',
            action_type: 'outbound_lead_escalation'
        });
    }

    /**
     * Event Helper: Phone Call Helpline Click
     */
    function trackPhoneClick(ctaLocation) {
        trackEvent('phone_call_click', {
            cta_location: ctaLocation || 'header_helpline',
            action_type: 'direct_telephony_call'
        });
    }

    /**
     * Event Helper: Stamp Duty & Fee Calculator Usage
     */
    function trackCalculatorUsed(stateSelected, capitalTier) {
        trackEvent('calculator_used', {
            state_selected: stateSelected || 'Unselected',
            capital_tier: capitalTier || '1 Lakh',
            tool_name: 'stamp_duty_fee_calculator'
        });
    }

    /**
     * Determine CTA UI position from DOM element
     */
    function deriveLocation(elem) {
        if (!elem) return 'unknown';
        if (elem.closest('#mobileStickyCta') || elem.closest('.md\\:hidden.fixed.bottom-0') || elem.closest('.bottom-0.fixed')) {
            return 'mobile_sticky_cta_bar';
        }
        if (elem.closest('#whatsappFab') || elem.closest('.fixed.bottom-6.right-6') || elem.closest('.fixed.bottom-5.right-5')) {
            return 'desktop_floating_fab';
        }
        if (elem.closest('header') || elem.closest('nav')) {
            return 'header_navigation';
        }
        if (elem.closest('footer')) {
            return 'footer_section';
        }
        if (elem.closest('#hero') || elem.closest('.hero-section')) {
            return 'hero_section';
        }
        if (elem.closest('#pricing') || elem.closest('.pricing-card')) {
            return 'pricing_card';
        }
        if (elem.closest('.service-card') || elem.closest('[data-service]')) {
            return 'service_card';
        }
        return 'body_content';
    }

    /**
     * Extract service intent from WhatsApp href or element attributes
     */
    function deriveServiceIntent(elem) {
        if (!elem) return 'general_compliance_inquiry';
        const href = elem.getAttribute('href') || '';
        try {
            if (href.includes('text=')) {
                const queryStr = href.split('?')[1] || '';
                const params = new URLSearchParams(queryStr);
                const text = params.get('text');
                if (text) {
                    const match = text.match(/apply for ([^.]+)/i) || text.match(/assistance with ([^.]+)/i);
                    if (match && match[1]) {
                        return match[1].trim();
                    }
                    return text.slice(0, 50);
                }
            }
        } catch (e) {
            // pass
        }

        const card = elem.closest('[data-service-title]') || elem.closest('.service-card');
        if (card) {
            const titleElem = card.querySelector('h3, h4');
            if (titleElem) return titleElem.textContent.trim();
        }

        return 'general_compliance_inquiry';
    }

    /**
     * Setup Automatic DOM Delegated Event Listeners
     */
    function setupAutoTracking() {
        // 1. Delegated Click Listener for Phone and WhatsApp CTAs
        document.addEventListener('click', function (e) {
            try {
                const target = e.target.closest('a, button');
                if (!target) return;

                const href = target.getAttribute('href') || '';

                // Phone Call Clicks
                if (href.startsWith('tel:')) {
                    const location = deriveLocation(target);
                    trackPhoneClick(location);
                }

                // WhatsApp Clicks
                else if (href.includes('wa.me') || href.includes('whatsapp.com') || target.dataset.cta === 'whatsapp') {
                    const location = deriveLocation(target);
                    const intent = deriveServiceIntent(target);
                    trackWhatsAppClick(location, intent);
                }
            } catch (err) {
                _log('Click tracking error:', err);
            }
        }, { passive: true });

        // 2. Calculator interaction listeners
        function attachCalcListeners() {
            const stateSelects = document.querySelectorAll('#calcState, select[name*="state" i], select[id*="state" i]');
            const capitalSelects = document.querySelectorAll('#calcCapital, select[name*="capital" i], select[id*="capital" i]');

            function handleCalcChange() {
                const activeState = stateSelects.length ? stateSelects[0].value : 'Default';
                const activeCapital = capitalSelects.length ? capitalSelects[0].value : 'Default';
                trackCalculatorUsed(activeState, activeCapital);
            }

            stateSelects.forEach(sel => {
                sel.removeEventListener('change', handleCalcChange);
                sel.addEventListener('change', handleCalcChange, { passive: true });
            });

            capitalSelects.forEach(sel => {
                sel.removeEventListener('change', handleCalcChange);
                sel.addEventListener('change', handleCalcChange, { passive: true });
            });
        }

        attachCalcListeners();
        // Re-check after 1 second if elements were rendered dynamically
        setTimeout(attachCalcListeners, 1200);

        // 3. Form submit listener
        document.addEventListener('submit', function (e) {
            try {
                const form = e.target;
                if (!form) return;

                // Extract service requested
                const serviceInput = form.querySelector('[name="service_requested"], [name="category"], [name="service"]');
                const serviceName = serviceInput ? serviceInput.value : document.title.split('|')[0].trim();
                const formId = form.id || form.getAttribute('name') || 'lead_intake_form';

                trackLeadSubmission({
                    service_requested: serviceName,
                    form_type: formId
                });
            } catch (err) {
                _log('Form submission tracking error:', err);
            }
        }, { passive: true });
    }

    /**
     * Bootstrap Analytics
     */
    function init() {
        const cfg = _getConfig();
        initDataLayer();

        if (cfg.enableAnalytics && cfg.gaMeasurementId) {
            loadGoogleAnalytics(cfg.gaMeasurementId);
        }

        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', setupAutoTracking);
        } else {
            setupAutoTracking();
        }

        _log('CCSAnalytics successfully initialized.');
    }

    // Expose public API
    window.CCSAnalytics = {
        init: init,
        trackEvent: trackEvent,
        trackLeadSubmission: trackLeadSubmission,
        trackWhatsAppClick: trackWhatsAppClick,
        trackPhoneClick: trackPhoneClick,
        trackCalculatorUsed: trackCalculatorUsed
    };

    // Run initialization non-blockingly
    if (window.requestIdleCallback) {
        window.requestIdleCallback(init);
    } else {
        setTimeout(init, 50);
    }

})();

