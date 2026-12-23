/**
 * ==========================================================================
 * CRAFTEGON CORPORATE SERVICES (CCS) - UNIFIED APPLICATION CONFIGURATION
 * Single source of truth for runtime settings, institutional metadata, 
 * CRO parameters, webhook dispatching, and analytics tracking.
 * ==========================================================================
 */

(function () {
    'use strict';

    const config = {
        // Institutional & Brand Metadata
        brandName: 'CraftEgon Corporate Services',
        brandShort: 'CraftEgon CCS',
        brandSubtitle: 'Corporate Services',
        platformName: 'CraftEgon Corporate Services',
        legalEntity: 'CraftEgon LLP',
        headquarters: 'Markaz Knowledge City HQ, Kozhikode, Kerala • PIN: 673580 | Technopark, Trivandrum',
        statutoryReg: 'MCA V3 • RBI FIRMS • IP India',

        // Canonical Domain Settings
        domain: 'https://corporateservices.craftegon.com',
        liveUrl: 'https://corporateservices.craftegon.com',
        canonicalOrigin: 'https://corporateservices.craftegon.com',
        isStatic: true,

        // Contact & Telephony Parameters
        phoneDisplay: '+91 86069 18247',
        phoneHelpline: '+918606918247',
        phoneHref: 'tel:+918606918247',
        whatsAppNumber: '918606918247',
        whatsappNumber: '918606918247',
        whatsappUrl: 'https://wa.me/918606918247',
        defaultWhatsAppMsg: 'Hi Craftegon, I need assistance with corporate compliance.',
        email: 'support@craftegon.com',
        emailAdmin: 'admin@craftegon.com',
        emailHref: 'mailto:support@craftegon.com',

        // Lead Intake, Webhook & Storage Engine (forms.js)
        // Leave webhookUrl empty on static hosting until a real same-origin proxy (e.g. /api/inquiry) is deployed.
        webhookUrl: (typeof window !== 'undefined' && window.CCS_WEBHOOK_URL) || '',
        WEBHOOK_URL: (typeof window !== 'undefined' && window.CCS_WEBHOOK_URL) || '',
        webhookTimeoutMs: 6000,
        enableLocalStorageBackup: true,
        localStorageKey: 'ccs_lead_intakes',
        callbackPromiseMinutes: null,

        // Analytics & Event Tracking Engine (analytics.js)
        // Leave blank until a verified GA4 Measurement ID is provided via window.CCS_GA_MEASUREMENT_ID.
        gaMeasurementId: (typeof window !== 'undefined' && window.CCS_GA_MEASUREMENT_ID) || '',
        GA_MEASUREMENT_ID: (typeof window !== 'undefined' && window.CCS_GA_MEASUREMENT_ID) || '',
        gtmId: (typeof window !== 'undefined' && window.CCS_GTM_ID) || '',
        enableAnalytics: true,
        enableDebugLogging: false,

        // Helper Functions
        getWhatsAppUrl: function (topic) {
            const text = topic
                ? encodeURIComponent(`Hello CraftEgon Compliance Desk, I would like to consult on: ${topic}.`)
                : encodeURIComponent(this.defaultWhatsAppMsg);
            return `${this.whatsappUrl}?text=${text}`;
        },

        getEmailUrl: function (subject) {
            const subj = subject ? encodeURIComponent(subject) : encodeURIComponent('Corporate Compliance Inquiry');
            return `${this.emailHref}?subject=${subj}`;
        }
    };

    // Expose to browser environment with backward compatibility for all script modules
    if (typeof window !== 'undefined') {
        window.CCS_CONFIG = config;
        window.CRAFTEGON_CONFIG = config;
    }

    // Expose for Node.js build scripts & generators
    if (typeof module !== 'undefined' && module.exports) {
        module.exports = config;
    }
})();

