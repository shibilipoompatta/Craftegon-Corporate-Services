(function () {
  'use strict';

  var config = {
    brandName: 'CraftEgon Corporate Services (CCS)',
    brandShort: 'CCS',
    brandFull: 'CraftEgon Corporate Services (CCS)',
    legalEntity: 'CraftEgon LLP',
    headquarters: 'Markaz Knowledge City HQ, Kozhikode, Kerala 673580',
    secondaryOffice: 'Technopark Phase 1, Thiruvananthapuram, Kerala 695581',
    officesCombined: 'Markaz Knowledge City HQ, Kozhikode, Kerala 673580 | Technopark Phase 1, Thiruvananthapuram, Kerala 695581',
    statutoryReg: 'MCA V3 | GSTN | CBDT | IP India',
    domain: 'https://corporateservices.craftegon.com',
    canonicalOrigin: 'https://corporateservices.craftegon.com',
    isStatic: true,
    phoneDisplay: '+91 86069 18247',
    phoneHref: 'tel:+918606918247',
    whatsappNumber: '918606918247',
    whatsappUrl: 'https://wa.me/918606918247',
    defaultWhatsAppMsg: 'Hello CraftEgon Corporate Services Desk, I would like to discuss a corporate compliance requirement.',
    email: 'support@craftegon.com',
    emailHref: 'mailto:support@craftegon.com',
    webhookUrl: (typeof window !== 'undefined' && window.CCS_WEBHOOK_URL) || '',
    webhookTimeoutMs: 6000,
    enableLocalStorageBackup: false,
    callbackPromiseMinutes: null,
    gaMeasurementId: (typeof window !== 'undefined' && window.CCS_GA_MEASUREMENT_ID) || '',
    enableAnalytics: true,
    enableDebugLogging: false,
    getTierLabel: function (tier) {
      if (tier === '1' || tier === 1) return 'Direct Operations Desk';
      if (tier === '3' || tier === 3) return 'Enrolled Advocate Referral (INR 0 referral fee)';
      return 'Empaneled ICAI / ICSI / IP Agent';
    },
    getWhatsAppUrl: function (topic, tier) {
      var role = this.getTierLabel(tier);
      var msg = topic
        ? 'Hello CraftEgon Desk (' + role + '), I need guidance on: ' + String(topic).slice(0, 140) + '.'
        : this.defaultWhatsAppMsg;
      return this.whatsappUrl + '?text=' + encodeURIComponent(msg);
    },
    getEmailUrl: function (subject, body) {
      var params = ['subject=' + encodeURIComponent(subject || 'Corporate Compliance Inquiry')];
      if (body) params.push('body=' + encodeURIComponent(body));
      return this.emailHref + '?' + params.join('&');
    }
  };

  if (typeof window !== 'undefined') {
    window.CCS_CONFIG = config;
    window.CRAFTEGON_CONFIG = config;
  }
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = config;
  }
})();
