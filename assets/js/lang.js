/* =============================================================================
   TUK OR WALK — LANGUAGE SWITCHER (21 languages)
   -----------------------------------------------------------------------------
   HOW IT WORKS (plain English)
   1. Every page is written in English. English is the default and is what Google indexes.
   2. When a visitor clicks another language, we remember the choice for the rest of their
      visit (sessionStorage + a session cookie called "googtrans"), then reload the page.
   3. After the reload, this file loads Google Website Translator, which translates the page
      in the visitor's browser. Every other page they open is translated the same way.
   4. Clicking "English" clears the choice and shows the original page again.
   Nothing from Google is loaded while the visitor stays on English.

   EDIT HERE: to add or remove a language, change the LANGS list below AND the link lists in
   the page (top dropdown + bottom "Language" row). Order must match. Format:
   [ 'google-code', 'name shown', 'short label for the button' ]

   IF TRANSLATION EVER STOPS WORKING: open _headers and check the Content-Security-Policy line
   still allows *.googleapis.com, *.gstatic.com and translate.google.com (see EDITING-GUIDE.md).
   ============================================================================= */
(function () {
  'use strict';

  /* EDIT HERE: the 21 languages */
  var LANGS = [
    ['en','English','EN'],['zh-CN','中文','ZH'],['hi','हिन्दी','HI'],['es','Español','ES'],['fr','Français','FR'],
    ['ar','العربية','AR'],['pt','Português','PT'],['ru','Русский','RU'],['de','Deutsch','DE'],['ja','日本語','JA'],
    ['tr','Türkçe','TR'],['ko','한국어','KO'],['ta','தமிழ்','TA'],['it','Italiano','IT'],['pl','Polski','PL'],
    ['nl','Nederlands','NL'],['si','සිංහල','SI'],['sv','Svenska','SV'],['cs','Čeština','CS'],['da','Dansk','DA'],['et','Eesti','ET']
  ];
  var KEY = 'tw_lang';
  var codes = LANGS.map(function (l) { return l[0]; });

  /* ---- remember the choice ------------------------------------------------ */
  function saved() { try { return sessionStorage.getItem(KEY); } catch (e) { return null; } }
  function save(v) { try { sessionStorage.setItem(KEY, v); } catch (e) {} }
  function readCookie() {
    var m = document.cookie.match(/(?:^|;\s*)googtrans=\/en\/([^;]+)/);
    return m ? decodeURIComponent(m[1]) : null;
  }
  function setCookie(code) {
    var host = location.hostname;
    var targets = [''];                                   // host-only cookie (always works)
    if (host && host !== 'localhost' && !/^\d+\.\d+\.\d+\.\d+$/.test(host) && !/\.pages\.dev$/.test(host)) {
      var p = host.split('.');
      targets.push('; domain=' + host);
      if (p.length >= 2) targets.push('; domain=.' + p.slice(-2).join('.'));   // works on tukorwalk.com and www
    }
    targets.forEach(function (d) {
      document.cookie = code === 'en'
        ? 'googtrans=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/' + d
        : 'googtrans=/en/' + code + '; path=/' + d;       // no expiry = ends with the browser session
    });
  }
  function current() {
    var s = saved();
    if (s && codes.indexOf(s) > -1) return s;
    var c = readCookie();
    return (c && codes.indexOf(c) > -1) ? c : 'en';
  }

  /* ---- load Google Website Translator (only for non-English) ------------- */
  function toast(msg) {
    var t = document.createElement('div');
    t.setAttribute('role', 'status');
    t.className = 'notranslate';
    t.textContent = msg;
    t.style.cssText = 'position:fixed;left:50%;bottom:1rem;transform:translateX(-50%);z-index:9999;background:#221d18;color:#f3ead9;padding:.7rem 1rem;border-radius:10px;font:500 .85rem Inter,system-ui,sans-serif;max-width:90vw;text-align:center;box-shadow:0 8px 24px rgba(0,0,0,.3)';
    document.body.appendChild(t);
    setTimeout(function () { if (t.parentNode) t.parentNode.removeChild(t); }, 7000);
  }

  function loadTranslate(code) {
    setCookie(code);
    var holder = document.getElementById('google_translate_element');
    if (!holder) {
      holder = document.createElement('div');
      holder.id = 'google_translate_element';
      holder.className = 'notranslate';
      holder.setAttribute('aria-hidden', 'true');
      document.body.appendChild(holder);
    }
    window.twTranslateInit = function () {
      try {
        new google.translate.TranslateElement({
          pageLanguage: 'en',
          includedLanguages: codes.filter(function (c) { return c !== 'en'; }).join(','),
          autoDisplay: false
        }, 'google_translate_element');
      } catch (e) { return; }
      /* Backup: if the cookie alone did not translate, pick the language in Google's hidden menu. */
      var tries = 0;
      var timer = setInterval(function () {
        var sel = document.querySelector('.goog-te-combo');
        if (sel) {
          clearInterval(timer);
          if (sel.value !== code) {
            sel.value = code;
            sel.dispatchEvent(new Event('change'));
          }
        } else if (++tries > 40) {
          clearInterval(timer);
        }
      }, 250);
    };
    var s = document.createElement('script');
    s.src = 'https://translate.google.com/translate_a/element.js?cb=twTranslateInit';
    s.async = true;
    s.onerror = function () { toast('Translation could not load. Please check your connection or ad blocker, then try again.'); };
    document.head.appendChild(s);
    /* If nothing translated after 12 seconds, tell the visitor instead of failing silently. */
    setTimeout(function () {
      if (!document.documentElement.className.match(/translated-(ltr|rtl)/) && !document.querySelector('.goog-te-combo')) {
        toast('Translation could not load. Please check your connection or ad blocker, then try again.');
      }
    }, 12000);
  }

  /* ---- clicking a language ------------------------------------------------ */
  function choose(code) {
    save(code);
    setCookie(code);
    location.reload();          // the reload applies (or removes) the translation cleanly
  }

  /* ---- wire up the dropdown buttons (top bar + home hero) ----------------- */
  function bindDropdown(btnId, ddId, label) {
    var btn = document.getElementById(btnId), dd = document.getElementById(ddId);
    if (!btn || !dd) return;
    var nb = btn.cloneNode(true);                  // drop any older click handlers on the button
    btn.parentNode.replaceChild(nb, btn);
    btn = nb;
    var sp = btn.querySelector('span'); if (sp) sp.textContent = label;
    btn.setAttribute('aria-haspopup', 'true');
    btn.setAttribute('aria-expanded', 'false');
    btn.setAttribute('aria-controls', ddId);
    btn.addEventListener('click', function (e) {
      e.stopImmediatePropagation();
      e.stopPropagation();
      [].forEach.call(document.querySelectorAll('.lang-dropdown.open'), function (o) { if (o !== dd) o.classList.remove('open'); });
      var open = dd.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    document.addEventListener('click', function (e) {
      if (!dd.contains(e.target) && !btn.contains(e.target)) { dd.classList.remove('open'); btn.setAttribute('aria-expanded', 'false'); }
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { dd.classList.remove('open'); btn.setAttribute('aria-expanded', 'false'); }
    });
  }

  function bindUI(active) {
    var label = 'EN';
    LANGS.forEach(function (l) { if (l[0] === active) label = l[2]; });
    bindDropdown('langBtn', 'langDropdown', label);
    bindDropdown('heroLangBtn', 'heroLangDropdown', label);

    /* every language link: top dropdown, hero dropdown and the bottom "Language" row */
    [].forEach.call(document.querySelectorAll('.lang-dropdown, .bottom-languages'), function (box) {
      box.classList.add('notranslate');
      box.setAttribute('translate', 'no');
      [].forEach.call(box.querySelectorAll('a'), function (a, i) {
        var l = LANGS[i]; if (!l) return;
        var code = l[0];
        a.setAttribute('lang', code);
        a.setAttribute('hreflang', code);
        a.setAttribute('href', '#lang-' + code);
        a.setAttribute('data-lang', code);
        a.setAttribute('role', 'button');
        var on = code === active;
        a.classList.toggle('active', on);
        if (on) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
        a.addEventListener('click', function (ev) {
          ev.preventDefault();
          ev.stopPropagation();
          choose(code);
        });
      });
    });
  }

  function init() {
    var active = current();
    save(active);
    if (active !== 'en') {
      loadTranslate(active);
      document.documentElement.setAttribute('data-translated', active);
    } else if (readCookie()) {
      setCookie('en');
    }
    bindUI(active);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
