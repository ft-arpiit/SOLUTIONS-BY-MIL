/* SOLUTIONS BY MIL — shared behaviour. Every enhancement is optional: pages stay fully readable without it. */
(function () {
  'use strict';
  window.__milOk = true;
  var RM = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var EMAIL = 'mil.buildss@gmail.com';

  /* mobile drawer */
  var bg = $('.burger'), dr = $('#drawer');
  if (bg && dr) {
    var setD = function (o) {
      bg.setAttribute('aria-expanded', o ? 'true' : 'false');
      bg.setAttribute('aria-label', o ? 'Close menu' : 'Open menu');
      dr.classList.toggle('open', o);
      document.body.style.overflow = o ? 'hidden' : '';
      if (o) { var f = $('a', dr); if (f) f.focus(); }
    };
    bg.addEventListener('click', function () { setD(bg.getAttribute('aria-expanded') !== 'true'); });
    dr.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('a')) setD(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && dr.classList.contains('open')) { setD(false); bg.focus(); } });
    window.addEventListener('resize', function () { if (window.innerWidth > 1279 && dr.classList.contains('open')) setD(false); });
  }

  /* reveal on scroll (content is visible by default; hidden only while JS is confirmed running) */
  var rv = $$('.rv');
  if ('IntersectionObserver' in window && !RM) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
    }, { threshold: 0.08, rootMargin: '0px 0px -4% 0px' });
    rv.forEach(function (n) { io.observe(n); });
  } else { rv.forEach(function (n) { n.classList.add('in'); }); }

  /* FAQ search */
  var fs = $('#faq-search');
  if (fs) fs.addEventListener('input', function () {
    var q = fs.value.toLowerCase().trim(), n = 0;
    $$('#faq-list details').forEach(function (d) { var m = !q || d.textContent.toLowerCase().indexOf(q) > -1; d.hidden = !m; if (m) n++; });
    $$('#faq-list h3').forEach(function (h) { var nx = h.nextElementSibling, any = false; while (nx && nx.tagName === 'DETAILS') { if (!nx.hidden) any = true; nx = nx.nextElementSibling; } h.hidden = !any; });
    var em = $('#faq-empty'); if (em) em.hidden = n > 0;
  });

  /* contact form: opens the visitor's own email app. It never claims anything was sent. */
  var f = $('#enquiry-form');
  if (f) {
    var qs = new URLSearchParams(location.search).get('s');
    if (qs && f.service) { $$('option', f.service).forEach(function (o) { if (o.value === qs) f.service.value = qs; }); }
    var rules = [['name', 'Please enter your name.'], ['email', 'Please enter a valid email address.'], ['service', 'Please choose a service.'], ['details', 'Please describe your requirement.']];
    var check = function (r) {
      var el = f[r[0]], er = $('#e-' + r[0]);
      var bad = !el.value.trim() || (r[0] === 'email' && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(el.value.trim()));
      if (er) er.textContent = bad ? r[1] : '';
      el.setAttribute('aria-invalid', bad ? 'true' : 'false');
      return !bad;
    };
    rules.forEach(function (r) { f[r[0]].addEventListener('input', function () { if (f[r[0]].getAttribute('aria-invalid') === 'true') check(r); }); });
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var st = $('#form-status'), ok = true;
      rules.forEach(function (r) { if (!check(r)) ok = false; });
      if (!ok) { st.textContent = 'Please fix the highlighted fields.'; var b1 = $('[aria-invalid=true]', f); if (b1) b1.focus(); return; }
      var v = function (n) { return (f[n].value || '—').trim(); };
      var svc = f.service.options[f.service.selectedIndex].text;
      var body = 'Name: ' + v('name') + '\nBusiness: ' + v('business') + '\nEmail: ' + v('email') + '\nMobile: ' + v('mobile') + '\nLocation: ' + v('location') +
        '\nService: ' + svc + '\nProject budget (optional): ' + v('budget') + '\nPreferred contact: ' + v('contact_method') + '\n\nRequirement:\n' + v('details');
      var href = 'mailto:' + EMAIL + '?subject=' + encodeURIComponent('Enquiry — ' + svc) + '&body=' + encodeURIComponent(body);
      st.innerHTML = '';
      st.appendChild(document.createTextNode('Nothing has been sent yet. Your email app should now open with your enquiry ready to review and send. If it does not open, email us at '));
      var a = document.createElement('a'); a.href = 'mailto:' + EMAIL; a.textContent = EMAIL; st.appendChild(a); st.appendChild(document.createTextNode(' directly.'));
      location.href = href;
    });
  }
  var y = $('#year'); if (y) y.textContent = new Date().getFullYear();
})();
