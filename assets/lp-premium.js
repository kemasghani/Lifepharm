(() => {
  const doc = document.documentElement;
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const progress = document.createElement('div');
  progress.className = 'lp-progress';
  progress.setAttribute('aria-hidden', 'true');
  document.body.appendChild(progress);

  const startProgress = () => {
    progress.classList.remove('is-done');
    void progress.offsetWidth;
    progress.classList.add('is-active');
  };
  const endProgress = () => {
    if (!progress.classList.contains('is-active')) return;
    progress.classList.remove('is-active');
    progress.classList.add('is-done');
  };

  document.addEventListener('click', (event) => {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const link = event.target.closest('a[href]');
    if (!link || link.target === '_blank' || link.hasAttribute('download')) return;
    const url = new URL(link.href, location.href);
    if (url.origin !== location.origin) return;
    if (url.pathname === location.pathname && url.search === location.search) return;
    if (link.getAttribute('href').startsWith('#') || link.matches('[aria-controls], [data-no-progress]')) return;
    startProgress();
  });

  document.addEventListener('submit', (event) => {
    const form = event.target;
    if (event.defaultPrevented || form.matches('[is], [data-no-progress]') || form.closest('product-form, cart-drawer, cart-notification-drawer')) return;
    startProgress();
  });

  window.addEventListener('pageshow', endProgress);
  window.addEventListener('pagehide', () => setTimeout(endProgress, 10000));

  document.addEventListener('cart:change', () => {
    document.querySelectorAll('.count-bubble').forEach((bubble) => {
      bubble.classList.remove('lp-bump');
      void bubble.offsetWidth;
      bubble.classList.add('lp-bump');
    });
  });

  document.addEventListener('variant:add', (event) => {
    const button = event.target.querySelector?.('button[type="submit"]') || document.querySelector('.product-info__buy-buttons button[type="submit"]');
    if (!button) return;
    button.classList.remove('lp-atc-success');
    void button.offsetWidth;
    button.classList.add('lp-atc-success');
  });

  ['facet:update', 'cart:refresh'].forEach((name) => {
    document.addEventListener(name, () => {
      startProgress();
      setTimeout(endProgress, 700);
    });
  });

  let ticking = false;
  const onScroll = () => {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => {
      doc.classList.toggle('lp-scrolled', window.scrollY > 8);
      ticking = false;
    });
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  const prepImage = (img) => {
    if (img.dataset.lpImg || img.complete || img.fetchPriority === "high") return;
    img.dataset.lpImg = '1';
    img.classList.add('lp-img-loading');
    const done = () => {
      img.classList.remove('lp-img-loading');
      if (!reduceMotion) img.classList.add('lp-img-loaded');
    };
    img.addEventListener('load', done, { once: true });
    img.addEventListener('error', done, { once: true });
  };
  const imageSelector = '.product-card__figure img, .lp-media img, .collection-card img, .blog-post-card img';
  document.querySelectorAll(imageSelector).forEach(prepImage);

  const revealObserver = 'IntersectionObserver' in window && !reduceMotion
    ? new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          entry.target.classList.add('is-in');
          revealObserver.unobserve(entry.target);
        });
      }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 })
    : null;

  const formatter = new Intl.NumberFormat(doc.lang || 'en-GB');
  const countObserver = 'IntersectionObserver' in window
    ? new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          const el = entry.target;
          countObserver.unobserve(el);
          const target = parseFloat(el.dataset.lpCount);
          const decimals = (el.dataset.lpCount.split('.')[1] || '').length;
          if (reduceMotion || Number.isNaN(target)) return;
          const duration = 1600;
          // Time runs from the first frame: a frame's time can be older than performance.now(), which made the count negative.
          let start = null;
          const tick = (now) => {
            if (start === null) start = now;
            const t = Math.min(1, Math.max(0, (now - start) / duration));
            const eased = 1 - Math.pow(1 - t, 4);
            el.textContent = decimals ? (target * eased).toFixed(decimals) : formatter.format(Math.round(target * eased));
            if (t < 1) requestAnimationFrame(tick);
            else if (el.dataset.lpLive) el.textContent = el.dataset.lpLive;
          };
          requestAnimationFrame(tick);
        });
      }, { threshold: 0.6 })
    : null;

  const hydrate = (root = document) => {
    root.querySelectorAll('[data-lp-reveal]').forEach((el) => {
      if (revealObserver) revealObserver.observe(el);
      else el.classList.add('is-in');
    });
    root.querySelectorAll('[data-lp-count]').forEach((el) => countObserver && countObserver.observe(el));
    root.querySelectorAll(imageSelector).forEach(prepImage);
  };
  hydrate();

  document.addEventListener('shopify:section:load', (event) => hydrate(event.target));

  const pending = new Set();
  let scheduled = false;
  const flush = () => {
    scheduled = false;
    pending.forEach((node) => node.isConnected && hydrate(node));
    pending.clear();
  };
  const main = document.getElementById('main') || document.querySelector('main');
  if (main) {
    new MutationObserver((mutations) => {
      for (const m of mutations) {
        for (const node of m.addedNodes) {
          if (node.nodeType === 1 && (node.matches('img, [data-lp-reveal], [data-lp-count]') || node.querySelector('img, [data-lp-reveal], [data-lp-count]'))) pending.add(node);
        }
      }
      if (pending.size && !scheduled) {
        scheduled = true;
        (window.requestIdleCallback || requestAnimationFrame)(flush);
      }
    }).observe(main, { childList: true, subtree: true });
  }

  const startLazyVideos = () => document.querySelectorAll('video[data-lp-lazy]').forEach((video) => {
    if (reduceMotion) return;
    const io = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      video.querySelectorAll('source[data-src]').forEach((s) => { s.src = s.dataset.src; });
      video.addEventListener('playing', () => video.classList.add('is-playing'), { once: true });
      video.load();
      video.play().catch(() => {});
      io.disconnect();
    }, { rootMargin: '200px' });
    io.observe(video);
  });


  // Size cards show the price per unit for the plan in effect (Skio's chosen plan, none for One-Time), the same number as
  // the sticky bar. Run straight from the observer (before the next paint, D-214): a size tap swaps in cards rendered
  // with one-time prices, and waiting for the timed sync showed those for a frame, so the numbers flickered.
  const syncUnits = () => {
    const picker = document.querySelector('.shopify-section--main-product skio-plan-picker');
    const plan = picker ? picker.selectedSellingPlan : null;
    const variants = picker && picker.product && Array.isArray(picker.product.variants) ? picker.product.variants : [];
    document.querySelectorAll('.shopify-section--main-product [data-lp-vcard-unit]').forEach((el) => {
      const count = Number(el.dataset.count) || 0;
      let cents = Number(el.dataset.price) || 0;
      if (plan) {
        const variant = variants.find((v) => String(v.id) === el.dataset.variant);
        const allocation = variant && (variant.selling_plan_allocations || []).find((x) => String(x.selling_plan_id) === String(plan.id));
        if (allocation && allocation.price > 0) cents = allocation.price;
      }
      if (!count || !cents) return;
      if (!el.dataset.format) el.dataset.format = el.textContent.trim();
      const each = (Math.round(cents / count) / 100).toFixed(2);
      const text = el.dataset.format.replace(/\d[\d.,]*/, /,\d{2}\D*$/.test(el.dataset.format) ? each.replace('.', ',') : each);
      if (el.textContent !== text) el.textContent = text;
    });
    syncStickyPlan();
    if (window.lpSyncPay) window.lpSyncPay();
  };
  // PDP B (D-220): the sticky bar names the plan in effect ("Subscribe, every 4 weeks" or "One-Time Purchase"), so its
  // Add needs no question. The bar is replaced on a size change (product-rerender): it calls this again when it arrives.
  const syncStickyPlan = () => {
    const el = document.querySelector('[data-lp-sticky-plan]');
    if (!el) return;
    const picker = document.querySelector('.shopify-section--main-product skio-plan-picker');
    if (!picker || !picker.selectedVariant) return;
    const plan = picker.selectedSellingPlan;
    const name = plan ? String(plan.name || '').replace(/^Skio - /, '').replace(/^every\s+/i, '').trim() : '';
    const raw = plan ? (el.dataset.sub || '').replace('[frequency]', name) : (el.dataset.one || '');
    // Written after Weglot's pass, so it asks the Weglot bridge (D-236) for the shopper's language
    const text = window.lpWg ? window.lpWg.t(raw) : raw;
    if (text && el.textContent !== text) el.textContent = text;
    if (text && el.hidden) {
      el.hidden = false;
      el.closest('.lp-sticky__sub')?.querySelector('[data-lp-sticky-unit]')?.setAttribute('hidden', '');
    }
  };
  window.lpSyncStickyPlan = syncStickyPlan;
  if (window.lpWg) window.lpWg.on(syncStickyPlan);
  document.addEventListener('skio::update-selling-plan', () => requestAnimationFrame(syncStickyPlan));
  const syncPrice = () => document.querySelectorAll('.lp-pdp-price').forEach((box) => {
    const now = box.querySelector('.lp-pdp-price__now');
    const was = box.querySelector('.lp-pdp-price__was');
    const tag = box.querySelector('.lp-pdp-price__tag');
    if (!now || !was) return;
    // A variant change swaps in a server-rendered button with the one-time price; let Skio write its plan price again.
    if (box.classList.contains('lp-pdp-price--atc') && !box.dataset.lpSkio) {
      box.dataset.lpSkio = '1';
      const picker = document.querySelector('.shopify-section--main-product skio-plan-picker');
      if (picker && typeof picker.updateExternalPrice === 'function' && picker.selectedVariant) picker.updateExternalPrice();
    }
    const toNum = (t) => parseFloat((t || '').replace(/[^0-9.,]/g, '').replace(/,(?=\d{3}\b)/g, '').replace(',', '.')) || 0;
    // Struck price = the variant's reference (compare-at, or the same quantity at the single-bottle price), on a
    // subscription plan too, as in the plan picker (D-091). Without a reference, data-base is the one-time price.
    const a = toNum(now.textContent), base = toNum(was.dataset.base || was.textContent);
    const b = base;
    const discounted = a > 0 && b > a + 0.001;
    const wasText = was.dataset.baseText;
    if (discounted && wasText && was.textContent !== wasText) was.textContent = wasText;
    was.hidden = !discounted;
    if (tag) {
      tag.hidden = !discounted;
      // Write only on a change: this runs from a MutationObserver on the same section, so an equal write would start it again, for ever.
      const pct = (tag.dataset.save || 'Save [percent]%').replace('[percent]', Math.round((1 - a / b) * 100));
      // Weglot does not reach text written here after its pass: the bridge translates it (D-236).
      const save = discounted ? (window.lpWg ? window.lpWg.t(pct) : pct) : tag.textContent;
      if (tag.textContent !== save) tag.textContent = save;
    }
    const sticky = document.querySelector('[data-lp-sticky-price]');
    if (sticky && a > 0 && sticky.textContent.trim() !== now.textContent.trim()) sticky.textContent = now.textContent.trim();
    const unit = document.querySelector('[data-lp-sticky-unit]');
    if (unit && a > 0) {
      const count = Number(unit.dataset.count) || 0;
      const symbol = (now.textContent.trim().match(/^[^0-9]*/) || [''])[0];
      // Same decimal mark as the price beside it (EU prices read 39,00).
      const each = (a / count).toFixed(2).replace('.', /,\d{2}\D*$/.test(now.textContent.trim()) ? ',' : '.');
      const text = count ? `${symbol}${each} / ${unit.dataset.unit}` : '';
      if (unit.textContent !== text) unit.textContent = text;
    }
  });
  const priceRoot = document.querySelector('.shopify-section--main-product');
  if (priceRoot) {
    // Apps inside the product section change the DOM many times a second; the price sync runs at most once per 60 ms, with a last run after the changes stop.
    let timer = 0, last = 0;
    const schedule = () => {
      if (timer) return;
      timer = setTimeout(() => { timer = 0; last = performance.now(); syncPrice(); }, Math.max(0, 60 - (performance.now() - last)));
    };
    new MutationObserver(() => { syncUnits(); schedule(); }).observe(priceRoot, { childList: true, subtree: true, characterData: true });
    syncUnits();
    syncPrice();
    // A translated "Save n%" (snippets/lp-wg-bridge.liquid, D-236) arrives after the first run.
    if (window.lpWg) window.lpWg.on(schedule);
  }
  // Stamped keeps a hidden product thumbnail on every review, with the address saved by whichever store took the
  // review (another store's CDN, or none). Point it at this store's own product image.
  const ownReviewThumbs = () => {
    const source = document.querySelector('[data-lp-product-image]');
    const widget = document.getElementById('stamped-main-widget');
    if (!source || !widget) return;
    const own = new URL(source.dataset.lpProductImage, location.href).href;
    const fix = () => widget.querySelectorAll('.stamped-review-product img').forEach((img) => {
      const attr = img.getAttribute('src') || '';
      let host = '';
      try { host = attr ? new URL(attr, location.href).hostname : ''; } catch (e) {}
      if (host === location.hostname && /\.(png|jpe?g|webp|gif|avif)(\?|$)/i.test(attr)) return;
      img.loading = 'lazy';
      img.src = own;
    });
    new MutationObserver(fix).observe(widget, { childList: true, subtree: true });
    fix();
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ownReviewThumbs, { once: true });
  else ownReviewThumbs();
  /* Customer videos (D-141). The block keeps its place (lp-premium.css draws a placeholder) because Tolstoy loads only once
     its element is on screen. Revealed when the first story tile arrives; if none has arrived 15s after the block came on
     screen (no videos for this product, the app blocked or down), the block and its heading are hidden. */
  const watchUgc = () => document.querySelectorAll('.shopify-section--main-product tolstoy-stories').forEach((stories) => {
    if (stories.dataset.lpWatch) return;
    stories.dataset.lpWatch = '1';
    const item = stories.closest('.product-info__block-item');
    const headItem = item && item.previousElementSibling && item.previousElementSibling.querySelector('.lp-pdp-subhead') ? item.previousElementSibling : null;
    const tiles = () => stories.querySelector('.tolstoy-stories-tile') || (stories.shadowRoot && stories.shadowRoot.querySelector('.tolstoy-stories-tile'));
    let timer = null;
    const show = () => {
      clearTimeout(timer); mo.disconnect(); io.disconnect();
      stories.classList.add('lp-ready');
      [item, headItem].forEach((el) => el && el.classList.remove('lp-ugc-off'));
      if (headItem) headItem.querySelector('.lp-pdp-subhead').classList.add('is-ready');
    };
    // Hidden after the wait, but still watched: a slow Tolstoy (seen on the Europe store) brings the block back.
    const hide = () => { if (!tiles()) [item, headItem].forEach((el) => el && el.classList.add('lp-ugc-off')); };
    const mo = new MutationObserver(() => { if (tiles()) show(); });
    const io = new IntersectionObserver((entries) => {
      if (!entries.some((e) => e.isIntersecting) || timer) return;
      timer = setTimeout(hide, 15000);
    }, { rootMargin: '200px 0px' });
    if (tiles()) return show();
    mo.observe(stories, { childList: true, subtree: true });
    io.observe(stories);
  });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', watchUgc, { once: true });
  else watchUgc();

  const tidyDashes = () => document.querySelectorAll('.metafield-rich_text_field, .metafield-multi_line_text_field').forEach((root) => {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    let node;
    while ((node = walker.nextNode())) {
      if (node.nodeValue.includes('\u2014')) node.nodeValue = node.nodeValue.replace(/\s*\u2014\s*/g, ', ');
    }
  });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', tidyDashes, { once: true });
  else tidyDashes();



  const initMobileMenu = () => {
    const menu = document.querySelector('[data-lp-menu]');
    const toggle = document.querySelector('[data-lp-menu-toggle]');
    if (!menu || !toggle) return;
    const root = menu.querySelector('[data-lp-menu-panel="root"]');
    const desktop = window.matchMedia('(min-width: 1000px)');
    const duration = reduceMotion ? 0 : 420;
    let active = null;
    let lastFocus = null;
    let viaKeyboard = false;
    document.addEventListener('keydown', () => { viaKeyboard = true; }, true);
    document.addEventListener('pointerdown', () => { viaKeyboard = false; }, true);
    const moveFocus = (el) => { if (el && viaKeyboard) el.focus({ preventScroll: true }); };

    const headerBottom = () => {
      const header = toggle.closest('.shopify-section--header, header, store-header') || toggle;
      return Math.max(0, Math.round(header.getBoundingClientRect().bottom));
    };
    const focusables = () => {
      const panel = active || root;
      return [toggle, ...panel.querySelectorAll('a[href], button:not([disabled])')].filter((el) => el.offsetParent !== null || el === toggle);
    };

    const showRoot = () => {
      menu.classList.remove('is-sub');
      root.inert = false;
      const previous = active;
      active = null;
      if (previous) {
        previous.classList.remove('is-active');
        setTimeout(() => { if (active !== previous) { previous.hidden = true; previous.inert = true; } }, duration);
        moveFocus(root.querySelector(`[data-lp-menu-open="${previous.dataset.lpMenuPanel}"]`));
      }
    };
    const showPanel = (key) => {
      const panel = menu.querySelector(`[data-lp-menu-panel="${key}"]`);
      if (!panel) return;
      panel.hidden = false;
      panel.inert = false;
      panel.scrollTop = 0;
      requestAnimationFrame(() => requestAnimationFrame(() => {
        panel.classList.add('is-active');
        menu.classList.add('is-sub');
        root.inert = true;
        active = panel;
        moveFocus(panel.querySelector('[data-lp-menu-back]'));
      }));
    };

    const open = () => {
      lastFocus = document.activeElement;
      menu.style.setProperty('--lp-menu-top', `${headerBottom()}px`);
      menu.hidden = false;
      toggle.setAttribute('aria-expanded', 'true');
      document.documentElement.classList.add('lp-menu-open');
      requestAnimationFrame(() => requestAnimationFrame(() => menu.classList.add('is-open')));
      document.addEventListener('keydown', onKey);
    };
    const close = (restoreFocus = true) => {
      if (menu.hidden) return;
      menu.classList.remove('is-open');
      toggle.setAttribute('aria-expanded', 'false');
      document.documentElement.classList.remove('lp-menu-open');
      document.removeEventListener('keydown', onKey);
      setTimeout(() => {
        if (toggle.getAttribute('aria-expanded') === 'true') return;
        menu.hidden = true;
        menu.classList.remove('is-sub');
        menu.querySelectorAll('.lp-menu__panel--sub').forEach((p) => { p.hidden = true; p.classList.remove('is-active'); });
        root.inert = false;
        active = null;
      }, reduceMotion ? 0 : 360);
      if (restoreFocus && lastFocus && lastFocus.focus) lastFocus.focus({ preventScroll: true });
    };
    const onKey = (event) => {
      if (event.key === 'Escape') {
        if (active) showRoot(); else close();
        return;
      }
      if (event.key !== 'Tab') return;
      const items = focusables();
      if (!items.length) return;
      const first = items[0];
      const last = items[items.length - 1];
      if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
      else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
      else if (!menu.contains(document.activeElement) && document.activeElement !== toggle) { event.preventDefault(); first.focus(); }
    };

    const refItem = menu.querySelector('.lp-menu__ref');
    const refButton = () => document.querySelector('.referral-banner__name--clickable');
    const syncRef = () => {
      if (!refItem) return;
      const title = document.querySelector('.referral-banner__title');
      const btn = refButton();
      if (!btn) { refItem.hidden = true; return; }
      const referred = title && getComputedStyle(title).display !== 'none';
      refItem.hidden = false;
      refItem.querySelector('button').textContent = referred ? `Shopping with ${btn.textContent.trim()} · Change` : 'Were you referred by someone?';
    };
    toggle.addEventListener('click', (event) => {
      event.preventDefault();
      if (toggle.getAttribute('aria-expanded') === 'true') close(); else { syncRef(); open(); }
    });
    menu.addEventListener('click', (event) => {
      const opener = event.target.closest('[data-lp-menu-open]');
      if (opener) { showPanel(opener.dataset.lpMenuOpen); return; }
      if (event.target.closest('[data-lp-menu-back]')) { showRoot(); return; }
      if (event.target.closest('[data-lp-menu-ref]')) { close(false); const btn = refButton(); if (btn) setTimeout(() => btn.click(), 50); return; }
      const link = event.target.closest('a[href]');
      if (link) {
        if (link.getAttribute('aria-controls') === 'search-drawer') { close(false); return; }
        close(false);
      }
    });
    const onDesktop = () => { if (desktop.matches) close(false); };
    if (desktop.addEventListener) desktop.addEventListener('change', onDesktop);
    window.addEventListener('pageshow', () => close(false));
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initMobileMenu, { once: true });
  else initMobileMenu();

  /* Hide-and-return header (D-158): the sticky header slides away while the shopper reads down the page and comes back
     as soon as they scroll up. It waits for a few pixels of steady travel each way so small trackpad or thumb wobbles do
     not make it flicker, always shows near the top of the page, ignores the elastic bounce past either end, and stays
     put while a menu or drawer is open, while the pointer rests on it or while keyboard focus is inside it. With reduced
     motion it simply stays sticky. --header-is-visible lets sticky page elements move up into the freed space. */
  const initHeadroom = () => {
    const header = document.querySelector('store-header[data-lp-headroom]');
    const section = header && header.closest('.shopify-section');
    if (!section || reduceMotion) return;
    const HIDE_AFTER = 16;
    const SHOW_AFTER = 8;
    let lastY = Math.max(0, window.scrollY);
    let travel = 0;
    let hidden = false;
    let hovered = false;
    let frame = 0;

    const cssPx = (name) => parseFloat(getComputedStyle(doc).getPropertyValue(name)) || 0;
    const topZone = () => cssPx('--announcement-bar-height') + section.offsetHeight;
    const busy = () => hovered
      || doc.classList.contains('lp-menu-open')
      || header.querySelector('[open], [aria-expanded="true"], :focus-visible') !== null
      || document.querySelector('dialog[open], x-drawer[open], cart-drawer[open], x-modal[open]') !== null;
    const setHidden = (value) => {
      if (value === hidden) return;
      hidden = value;
      section.classList.toggle('lp-head--hidden', value);
      doc.style.setProperty('--header-is-visible', value ? '0' : '1');
    };
    const update = () => {
      frame = 0;
      const y = window.scrollY;
      if (y < 0 || y > doc.scrollHeight - window.innerHeight) return;
      const delta = y - lastY;
      lastY = y;
      if (y <= topZone()) { travel = 0; setHidden(false); return; }
      if (delta === 0) return;
      travel = (delta > 0) === (travel > 0) ? travel + delta : delta;
      if (travel > HIDE_AFTER && !busy()) setHidden(true);
      else if (travel < -SHOW_AFTER) setHidden(false);
    };

    section.classList.add('lp-headroom');
    window.addEventListener('scroll', () => { if (!frame) frame = requestAnimationFrame(update); }, { passive: true });
    section.addEventListener('focusin', () => setHidden(false));
    section.addEventListener('pointerenter', (event) => { if (event.pointerType === 'mouse') hovered = true; });
    section.addEventListener('pointerleave', () => { hovered = false; });
    window.addEventListener('pageshow', (event) => { if (event.persisted) { lastY = window.scrollY; travel = 0; setHidden(false); } });
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initHeadroom, { once: true });
  else initHeadroom();


  /* Country selector: its options (one per country the store sells to) wait in a <template> so they are not part of the
     page until someone goes for the selector. The first touch, click or keyboard focus on its button puts the list in
     place; the theme's listbox then sets itself up as it would have on page load. */
  const fillCountryList = (event) => {
    const button = event.target instanceof Element && event.target.closest('button[aria-controls^="popover-localization-form-country"]');
    const popover = button && document.getElementById(button.getAttribute('aria-controls'));
    popover?.querySelectorAll('template[data-lp-country-list]').forEach((list) => list.replaceWith(list.content));
  };
  ['pointerdown', 'touchstart', 'focusin', 'keydown', 'click'].forEach((type) => document.addEventListener(type, fillCountryList, { capture: true, passive: true }));

  /* Country search (D-107): filters the list as the shopper types. A word in the query must start a word of the
     country's name, its ISO code or a common alias, so "us" finds the United States and not Australia or Cyprus.
     An exact code or alias goes first. Enter picks the first match; arrow keys move between the matches only (the
     theme's listbox would otherwise step onto hidden options); Escape clears the field before it closes the list. */
  const COUNTRY_ALIASES = {
    GB: 'uk united kingdom great britain britain england scotland wales northern ireland', US: 'usa america united states of america',
    AE: 'uae emirates', NL: 'holland', KR: 'south korea korea', CZ: 'czech republic', TR: 'turkey turkiye', CI: 'ivory coast',
    VN: 'vietnam viet nam', RU: 'russia', DE: 'germany deutschland', ES: 'spain espana', CH: 'switzerland schweiz', HK: 'hong kong'
  };
  const fold = (s) => (s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
  const countryParts = (search) => {
    const form = search.closest('form');
    const popover = search.closest('x-popover');
    return {
      input: search.querySelector('input'),
      clear: search.querySelector('[data-lp-country-clear]'),
      empty: search.querySelector('[data-lp-country-empty]'),
      status: search.querySelector('[data-lp-country-status]'),
      list: form && form.querySelector('.popover-listbox'),
      options: form ? [...form.querySelectorAll('.popover-listbox [role="option"]')] : [],
      body: popover && popover.shadowRoot && popover.shadowRoot.querySelector('[part="body"]')
    };
  };
  const countryIndex = new WeakMap();
  const optionWords = (option) => {
    if (!countryIndex.has(option)) {
      const code = (option.value || '').toUpperCase();
      const name = fold((option.textContent || '').replace(/\(.*\)\s*$/, ''));
      countryIndex.set(option, { code: code.toLowerCase(), words: `${name} ${code.toLowerCase()} ${fold(COUNTRY_ALIASES[code])}`.split(' '), alias: fold(COUNTRY_ALIASES[code]) });
    }
    return countryIndex.get(option);
  };
  const statusTimers = new WeakMap();
  const filterCountries = (search) => {
    const p = countryParts(search);
    if (!p.input || !p.list) return;
    const query = fold(p.input.value);
    const terms = query ? query.split(' ') : [];
    let shown = 0;
    p.options.forEach((option) => {
      const entry = optionWords(option);
      const match = terms.every((t) => entry.words.some((w) => w.startsWith(t)));
      option.hidden = !match;
      // An exact code ("gb") or alias ("uk") rises to the top of the matches
      option.style.order = query && (entry.code === query || (` ${entry.alias} `).includes(` ${query} `)) ? '-1' : '';
      if (match) shown += 1;
    });
    p.clear.hidden = !p.input.value;
    p.empty.hidden = shown > 0;
    if (!shown) p.empty.textContent = p.empty.dataset.template.replace('[terms]', p.input.value.trim());
    if (p.body) p.body.scrollTop = 0;
    clearTimeout(statusTimers.get(search));
    statusTimers.set(search, setTimeout(() => {
      p.status.textContent = !query ? '' : !shown ? p.empty.textContent : (shown === 1 ? p.status.dataset.one : p.status.dataset.other.replace('[count]', shown));
    }, 400));
  };
  const visibleCountries = (search) => countryParts(search).options.filter((o) => !o.hidden).sort((a, b) => (Number(a.style.order) || 0) - (Number(b.style.order) || 0));
  document.addEventListener('input', (event) => {
    const search = event.target.closest && event.target.closest('[data-lp-country-search]');
    if (search) filterCountries(search);
  });
  document.addEventListener('click', (event) => {
    const clear = event.target.closest && event.target.closest('[data-lp-country-clear]');
    if (clear) {
      const search = clear.closest('[data-lp-country-search]');
      const p = countryParts(search);
      p.input.value = '';
      filterCountries(search);
      p.input.focus();
      return;
    }
    // A fresh list each time the selector opens
    const trigger = event.target.closest && event.target.closest('button[aria-controls^="popover-localization-form-country"]');
    const search = trigger && document.getElementById(trigger.getAttribute('aria-controls'))?.querySelector('[data-lp-country-search]');
    if (search && countryParts(search).input.value) { countryParts(search).input.value = ''; filterCountries(search); }
    // With a mouse, typing should filter straight away (touch keeps the keyboard closed until the field is tapped)
    if (search && window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
      setTimeout(() => { const input = countryParts(search).input; if (input && input.offsetParent && document.activeElement !== input) input.focus({ preventScroll: true }); }, 120);
    }
  });
  document.addEventListener('keydown', (event) => {
    const target = event.target;
    if (!(target instanceof Element)) return;
    const search = target.matches('[data-lp-country-search] input') ? target.closest('[data-lp-country-search]')
      : target.matches('.popover-listbox [role="option"]') ? target.closest('form')?.querySelector('[data-lp-country-search]') : null;
    if (!search) return;
    const p = countryParts(search);
    const items = visibleCountries(search);
    if (target === p.input) {
      if (event.key === 'Enter') { event.preventDefault(); if (items[0]) items[0].click(); }
      else if (event.key === 'ArrowDown' && items[0]) { event.preventDefault(); items[0].focus(); }
      else if (event.key === 'Escape' && p.input.value) { event.preventDefault(); event.stopPropagation(); p.input.value = ''; filterCountries(search); }
      return;
    }
    const i = items.indexOf(target);
    if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
      event.preventDefault(); event.stopPropagation();
      const next = event.key === 'ArrowDown' ? items[i + 1] : items[i - 1];
      (next || (event.key === 'ArrowUp' ? p.input : null))?.focus();
    } else if (event.key.length === 1 && !event.ctrlKey && !event.metaKey && !event.altKey && /\S/.test(event.key)) {
      // Typing on the list starts a search
      event.preventDefault();
      p.input.value += event.key;
      p.input.focus();
      filterCountries(search);
    }
  }, true);

  const initProductTabs = () => document.querySelectorAll('[data-lp-tabs]').forEach((root) => {
    const tabs = [...root.querySelectorAll('[data-lp-tab]')];
    const cards = [...root.querySelectorAll('[data-collections]')];
    const grid = root.querySelector('[data-lp-tab-panel]');
    const select = (tab) => {
      const key = tab.dataset.lpTab;
      tabs.forEach((t) => t.setAttribute('aria-selected', String(t === tab)));
      // The first tab shows the main collection only; the other tabs show every card that belongs to their collection.
      cards.forEach((card) => { card.hidden = key === 'all' ? card.hasAttribute('data-lp-extra') : !card.dataset.collections.split(' ').includes(key); });
      if (grid) grid.scrollTo({ left: 0, behavior: reduceMotion ? 'auto' : 'smooth' });
      window.requestAnimationFrame(() => syncRail());
    };
    const prev = root.querySelector('[data-lp-rail="-1"]');
    const next = root.querySelector('[data-lp-rail="1"]');
    const syncRail = () => {
      if (!grid || !prev || !next) return;
      const max = grid.scrollWidth - grid.clientWidth - 2;
      prev.disabled = grid.scrollLeft <= 2;
      next.disabled = grid.scrollLeft >= max;
    };
    [prev, next].forEach((btn) => btn && btn.addEventListener('click', () => {
      grid.scrollBy({ left: Number(btn.dataset.lpRail) * grid.clientWidth * 0.9, behavior: reduceMotion ? 'auto' : 'smooth' });
    }));
    if (grid) { grid.addEventListener('scroll', syncRail, { passive: true }); window.addEventListener('resize', syncRail); syncRail(); }
    tabs.forEach((tab, index) => {
      tab.addEventListener('click', () => { select(tab); requestAnimationFrame(syncRail); });
      tab.addEventListener('keydown', (event) => {
        if (event.key !== 'ArrowRight' && event.key !== 'ArrowLeft') return;
        const next = tabs[(index + (event.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length];
        next.focus(); select(next);
      });
    });
    root.addEventListener('click', async (event) => {
      const button = event.target.closest('[data-lp-add]');
      if (!button || button.classList.contains('is-loading')) return;
      button.classList.add('is-loading');
      button.setAttribute('aria-busy', 'true');
      try {
        const routeRoot = window.Shopify?.routes?.root || '/';
        const sections = [];
        document.documentElement.dispatchEvent(new CustomEvent('cart:prepare-bundled-sections', { bubbles: true, detail: { sections } }));
        button.dispatchEvent(new CustomEvent('cart:pending', { bubbles: true })); // the cart drawer opens with a skeleton line at once
        const response = await fetch(`${routeRoot}cart/add.js`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', Accept: 'application/json', 'X-Requested-With': 'XMLHttpRequest' },
          body: JSON.stringify({ items: [{ id: Number(button.dataset.lpAdd), quantity: 1 }], sections: sections.join(','), sections_url: window.location.pathname })
        });
        const added = await response.json();
        if (!response.ok) throw new Error(added.description || 'Could not add to cart');
        if (window.themeVariables?.settings?.cartType === 'page') { window.location.href = `${routeRoot}cart`; return; }
        const cart = await (await fetch(`${routeRoot}cart.js`)).json();
        cart.sections = added.sections || {};
        button.dispatchEvent(new CustomEvent('variant:add', { bubbles: true, detail: { items: added.items || [added], cart } }));
        document.documentElement.dispatchEvent(new CustomEvent('cart:change', { bubbles: true, detail: { baseEvent: 'variant:add', cart } }));
      } catch (error) {
        window.location.href = button.closest('[data-collections]').querySelector('a[href]').href;
      } finally {
        button.classList.remove('is-loading');
        button.removeAttribute('aria-busy');
      }
    });
  });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initProductTabs, { once: true });
  else initProductTabs();

  /* Collection filters (snippets/lp-collection-filters.liquid). The theme re-renders the whole section after a filter or
     sort change, so this keeps the customer's place: the chip rail's sideways scroll, keyboard focus, and the open
     Filter sheet (it reopens at once, without its entrance, with the new counts and "Show N products"). */
  const initFilterBar = () => {
    const section = document.querySelector('.shopify-section--main-collection');
    if (!section || !section.querySelector('[data-lp-filters]')) return;
    let railLeft = null;
    let railEdge = null;
    let focusKey = null;
    let sheetTop = null;
    const sheet = () => section.querySelector('[data-lp-fsheet]');
    const openers = (expanded) => section.querySelectorAll('[data-lp-fsheet-open]').forEach((button) => button.setAttribute('aria-expanded', expanded));
    const openSheet = (instant) => {
      const dialog = sheet();
      if (!dialog || dialog.open || typeof dialog.showModal !== 'function') return;
      dialog.classList.toggle('is-instant', instant);
      dialog.showModal();
      doc.style.overflow = 'hidden';
      openers('true');
      if (instant || reduceMotion) dialog.classList.add('is-open');
      else requestAnimationFrame(() => dialog.classList.add('is-open'));
    };
    const closeSheet = (toResults) => {
      const dialog = sheet();
      sheetTop = null;
      if (!dialog || !dialog.open) return;
      dialog.classList.remove('is-open', 'is-instant');
      setTimeout(() => {
        if (dialog.open) dialog.close();
        doc.style.overflow = '';
        openers('false');
        const opener = section.querySelector('[data-lp-fsheet-open]');
        if (opener) opener.focus({ preventScroll: true });
        if (toResults) section.querySelector('[data-lp-filters]').scrollIntoView({ block: 'start', behavior: reduceMotion ? 'auto' : 'smooth' });
      }, reduceMotion ? 0 : 280);
    };
    const rail = () => section.querySelector('[data-lp-rail]');
    // Where the rail is now, so the chips stay still under the finger when the badge and the clear button appear beside it
    const noteRail = () => {
      const el = rail();
      if (!el || el.offsetParent === null) return;
      railLeft = el.scrollLeft;
      railEdge = el.getBoundingClientRect().left;
    };
    const placeRail = () => {
      const el = rail();
      if (!el || el.offsetParent === null) return;
      if (railLeft !== null) {
        el.scrollLeft = railLeft + (el.getBoundingClientRect().left - railEdge);
        return;
      }
      const active = el.querySelector('.lp-chip.is-active');
      if (active) el.scrollLeft = Math.max(0, active.offsetLeft - el.offsetLeft - 24);
    };
    section.addEventListener('scroll', (event) => {
      if (event.target.matches?.('[data-lp-rail]')) noteRail();
    }, { capture: true, passive: true });
    section.addEventListener('click', (event) => {
      if (event.target.closest('[data-lp-fsheet-open]')) { openSheet(false); return; }
      const closer = event.target.closest('[data-lp-fsheet-close]');
      if (closer) { closeSheet(closer.hasAttribute('data-lp-fsheet-results')); return; }
      if (event.target.matches('[data-lp-fsheet]')) { closeSheet(false); return; }
      const chip = event.target.closest('[data-lp-chip]');
      focusKey = chip ? chip.dataset.lpChip : null;
      if (chip) noteRail();
      if (chip && chip.closest('[data-lp-fsheet]')) sheetTop = section.querySelector('.lp-fsheet__body').scrollTop;
    });
    section.addEventListener('cancel', (event) => {
      if (!event.target.matches('[data-lp-fsheet]')) return;
      event.preventDefault();
      closeSheet(false);
    }, true);
    section.addEventListener('change', (event) => {
      const select = event.target.closest('[data-lp-sort]');
      if (!select) return;
      const url = new URL(window.location.href);
      url.searchParams.set('sort_by', select.value);
      url.searchParams.delete('page');
      url.searchParams.set('section_id', section.id.replace('shopify-section-', ''));
      focusKey = 'sort';
      select.dispatchEvent(new CustomEvent('facet:update', { bubbles: true, detail: { url } }));
    });
    new MutationObserver(() => {
      const reopen = sheetTop !== null;
      if (reopen) {
        openSheet(true);
        const body = section.querySelector('.lp-fsheet__body');
        if (body) body.scrollTop = sheetTop;
      } else {
        doc.style.overflow = '';
      }
      placeRail();
      if (!focusKey) return;
      const scope = reopen ? sheet() : section;
      const target = focusKey === 'sort'
        ? section.querySelector('[data-lp-sort]')
        : [...scope.querySelectorAll('[data-lp-chip]')].find((chip) => chip.dataset.lpChip === focusKey && chip.offsetParent !== null)
          || (reopen ? scope.querySelector('.lp-fsheet__show') : [...scope.querySelectorAll('[data-lp-chip], [data-lp-fsheet-open]')].find((el) => el.offsetParent !== null));
      focusKey = null;
      if (target) target.focus({ preventScroll: true });
    }).observe(section, { childList: true });
    placeRail();
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initFilterBar, { once: true });
  else initFilterBar();

  /* Referral at checkout (snippets/lp-referral-nudge.liquid). Replaces the old slide-in and floating tab.
     Pressing Checkout opens the dialog when the Teqnavi referral app is on the page and the shopper has not ticked
     "Don't show this again" and no referrer is set yet: "Were You Referred by Someone?" (Add My Referrer / No, Continue
     to Checkout). With a referrer set, Checkout goes straight on (D-175).
     Add My Referrer opens the app's own enroller search. When the shopper picks someone, the cart drawer opens with the
     name; if they close the search, the question comes back.
     The cart drawer shows a "Referred by <name>" row whenever a referrer is set: the name opens the app's search to
     change it, the bin removes it after an inline confirm (the page reloads with ?ref=<store default>, as the old
     "Reset referral" did, so the apps clear their own copy). A removal also answers the question for the session.
     A shopper who came through an IBO link (?ref=<webalias>) is not asked when that web alias is the cart's Referral and
     not a store default, and the app's saved referrer (if any) is the same one: Checkout goes straight on (D-142). */
  const initReferralCheckout = () => {
    const dialog = document.querySelector('[data-lp-refq]');
    if (!dialog) return;
    const lc = (v) => String(v || '').trim().toLowerCase();
    /* The IBO link the shopper arrived through: a ?ref= on a page reached from outside this store (D-174). The apps
       also put ?ref=<current referrer> on internal links and on their reload after a pick, so a ?ref= reached from
       one of this store's own pages is an echo: counting it made a referrer picked in the dialog look like a link and
       hid Change. A new key, so values saved by the old rule are not read. */
    const LINK = 'lp-ref-entry';
    try {
      const r = new URLSearchParams(location.search).get('ref');
      let inside = false;
      try { inside = !!document.referrer && new URL(document.referrer).origin === location.origin; } catch (e) {}
      // The store default (our Remove reloads with it) is no IBO link
      const none = /^(retaildirect|corporphan|corporateshopifyretail)$/i.test((r || '').trim());
      if (r && r.trim() && r !== 'null' && !inside && !none) localStorage.setItem(LINK, r.trim());
    } catch (e) {}
    /* A referrer the shopper picked in the app's search stays theirs to change or remove (D-192). The app then puts
       ?ref=<pick> in the address, and that address opened again (Enter in the address bar, a new or restored tab) has no
       referrer, so it looks like an IBO link. The pick's web alias is remembered: the same ?ref= is the pick's echo and
       locks nothing; a different one is a real IBO link, which wins, locks and clears the pick. */
    // The referrer the app's banner keeps (it can be older than the cart's: UK, banner pick from an earlier visit)
    const storedAlias = () => { try { return String((JSON.parse(localStorage.getItem('sync_engine_referral') || '{}') || {}).webalias || '').trim(); } catch (e) { return ''; } };
    const PICK = 'lp-ref-pick';
    const pickAlias = () => { try { return localStorage.getItem(PICK) || ''; } catch (e) { return ''; } };
    document.addEventListener('click', (event) => {
      if (!event.target.closest || !event.target.closest('.referral-banner__result')) return;
      // After the app's own handler has saved the pick, before its reload (50ms later)
      setTimeout(() => { const alias = storedAlias(); if (alias) { try { localStorage.setItem(PICK, alias); localStorage.removeItem(LINK); } catch (e) {} } }, 0);
    }, true);
    // A pick clears the link, so a link found beside a pick was recorded after it
    const picked = lc(pickAlias());
    if (picked) {
      try {
        const link = lc(localStorage.getItem(LINK));
        if (link === picked) localStorage.removeItem(LINK);
        else if (link) {
          localStorage.removeItem(PICK);
          // No Sync Engine (UK): nothing else replaces the app's saved copy of the old pick, and it would keep the lock off
          if (!(window.SyncEngineSettings && window.SyncEngineSettings.enable_sync) && lc(storedAlias()) === picked) localStorage.removeItem('sync_engine_referral');
        }
      } catch (e) {}
    }
    const linkAlias = () => { try { return localStorage.getItem(LINK) || ''; } catch (e) { return ''; } };
    const NEVER = 'lp-ref-optout';
    const never = () => { try { return localStorage.getItem(NEVER) === '1'; } catch (e) { return false; } };
    const setNever = () => { try { localStorage.setItem(NEVER, '1'); } catch (e) { /* storage unavailable */ } };
    const appButton = () => document.querySelector('.referral-banner__name--clickable');
    /* The cart's saved referrer. The app's banner shows no name when it cannot resolve the web alias (UK, ?ref=jeans,
       2026-12-11) while the alias is on the cart and the old /cart box shows the name, so the dialog reads the cart too.
       These web aliases mean "no referral" (Teqnavi, 2026-11-25). */
    const NO_REFERRAL = ['retaildirect', 'corporphan', 'corporateshopifyretail'];
    const cartRef = { alias: (dialog.dataset.lpRefAlias || '').trim(), appName: (dialog.dataset.lpRefAppName || '').trim(), ownName: (dialog.dataset.lpRefName || '').trim(), lookName: '' };
    /* The UK has no Sync Engine, so its cart carries the web alias without a name: ask the app's own lookup (the one its
       banner uses, same origin through the app proxy) for the name. */
    let picking = false; // the app's search is open: its banner runs ahead of the cart until the reload
    const looked = {};
    const lookupName = () => {
      const alias = cartRef.alias;
      if (!alias || cartRef.appName || NO_REFERRAL.includes(lc(alias))) return Promise.resolve();
      const key = lc(alias);
      if (!(key in looked)) {
        const settings = window.SyncEngineSettings || {};
        const url = (settings.app_proxy_path || '/apps/teqnavi') + '/referral/by-webalias?webalias=' + encodeURIComponent(alias) + '&shop=' + encodeURIComponent(settings.shop_domain || location.hostname);
        looked[key] = fetch(url, { headers: { Accept: 'application/json' } })
          .then((res) => (res.ok ? res.json() : null))
          .then((d) => (d && lc(d.webalias) === key ? [d.firstName, d.lastName].filter(Boolean).join(' ').trim() : ''))
          .catch(() => '');
      }
      return looked[key].then((name) => { if (lc(cartRef.alias) === key) cartRef.lookName = name || ''; });
    };
    /* Without the Sync Engine (UK) lpshopify's exigoscript.js keeps the referral in its cookie and copies it to the cart's
       Referral once, on page load. On a first visit that write races Weglot's while no cart exists yet, and one of them is
       lost (TD-048). So once the cart has items, a missing Referral is filled from the same cookie, as setEnroller() does. */
    const exigoReferral = () => {
      const settings = window.Exigo && window.Exigo.Settings;
      if (!settings || (window.SyncEngineSettings && window.SyncEngineSettings.enable_sync)) return '';
      const prefix = (settings.ReferralCookieName || 'refid') + '=';
      const entry = document.cookie.split(';').map((c) => c.trim()).find((c) => c.indexOf(prefix) === 0);
      const value = entry ? decodeURIComponent(entry.slice(prefix.length)).trim() : '';
      return value === 'null' ? '' : value;
    };
    const root = window.Shopify?.routes?.root || '/';
    const applyCart = (cart) => {
      const a = (cart && cart.attributes) || {};
      const missing = cart && cart.item_count > 0 && !String(a.Referral || '').trim() && exigoReferral();
      if (missing) {
        return fetch(root + 'cart/update.js', {
          method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
          body: JSON.stringify({ attributes: { Referral: missing } })
        }).then((res) => res.json()).then(applyCart);
      }
      const alias = String(a.Referral || '').trim();
      if (lc(alias) !== lc(cartRef.alias)) cartRef.lookName = '';
      cartRef.alias = alias;
      cartRef.appName = String(a.referrer_name || '').trim();
      cartRef.ownName = String(a['Referrer Name'] || '').trim();
      return lookupName();
    };
    const refreshCartRef = () => fetch(root + 'cart.js', { headers: { Accept: 'application/json' } })
      .then((res) => res.json())
      .then(applyCart)
      .catch(() => {});
    const legacyName = () => {
      const el = document.querySelector('#enrollerInfo strong') || document.getElementById('enrollerInfo');
      const text = el ? el.textContent.replace(/\(#\d+\)/, '').replace(/\s+/g, ' ').trim() : '';
      return /no referral/i.test(text) ? '' : text;
    };
    const referrer = () => {
      const title = document.querySelector('.referral-banner__title');
      const button = appButton();
      const noneAlias = !!cartRef.alias && NO_REFERRAL.includes(cartRef.alias.toLowerCase());
      // The banner can name an older referrer than the one on the cart; the cart's is the one credited, so it wins
      const stale = !picking && !!cartRef.alias && !noneAlias && !!storedAlias() && lc(storedAlias()) !== lc(cartRef.alias);
      if (button && title && !stale && getComputedStyle(title).display !== 'none') {
        // The banner names the referrer the app saved, and the app saves the store default too (Europe: CorpOrphan as
        // "Company Account"); that is no referral, whether or not the cart has been read yet
        return NO_REFERRAL.includes(lc(storedAlias() || cartRef.alias)) ? '' : button.textContent.trim();
      }
      // Name order: the app's own (US/EU), the app's lookup (UK), the old /cart box, ours from an earlier visit, the alias
      if (cartRef.alias && !noneAlias) return cartRef.appName || cartRef.lookName || legacyName() || cartRef.ownName || cartRef.alias;
      return '';
    };
    // "I was not referred by anyone" ticked in the old /cart box (templates/cart.json) already answers the question
    // "No, Continue to Checkout" is the same answer as the old box's tick; without it that box's guard blocks checkout (Europe)
    const answerNoInOldBox = () => {
      const box = document.getElementById('noReferralCheckbox');
      if (!box || box.checked || !box.getClientRects().length) return;
      box.checked = true;
      box.dispatchEvent(new Event('change', { bubbles: true }));
      const error = document.getElementById('referralError');
      if (error) error.style.display = 'none';
    };
    const REMOVED = 'lp-ref-removed';
    const removedThisSession = () => { try { return sessionStorage.getItem(REMOVED) === '1'; } catch (e) { return false; } };
    const answeredNo = () => {
      const box = document.getElementById('noReferralCheckbox');
      return ((!!(box && box.checked)) || removedThisSession()) && !referrer();
    };
    const appModalOpen = () => [...document.querySelectorAll('.referral-banner__modal')].some((m) => {
      const cs = getComputedStyle(m);
      return cs.display !== 'none' && cs.visibility !== 'hidden' && m.getBoundingClientRect().height > 0;
    });
    const checkbox = dialog.querySelector('[data-lp-refq-never]');
    const video = dialog.querySelector('video');
    let pending = null; // { form, submitter }
    let bypass = false;
    let watching = 0;

    const playArt = () => {
      if (!video || reduceMotion) return;
      const source = video.querySelector('source[data-src]');
      if (source) { source.src = source.dataset.src; source.removeAttribute('data-src'); video.load(); }
      try { video.currentTime = 0; } catch (e) {}
      const attempt = video.play();
      if (attempt && attempt.catch) attempt.catch(() => {});
    };
    /* The cart drawer's focus trap closes the drawer on any tap outside its own element and, on touch, swallows that
       tap. So while the drawer is open the dialog lives inside it, and it goes home when it closes; the app's enroller
       search sits outside the drawer, so the drawer is closed before that search opens. */
    const home = dialog.parentNode;
    const cartDrawer = () => document.getElementById('cart-drawer');
    dialog.addEventListener('close', () => { if (dialog.parentNode !== home) home.appendChild(dialog); });
    const show = () => {
      if (!dialog.open) {
        const cart = cartDrawer();
        if (cart && cart.hasAttribute('open')) cart.appendChild(dialog);
        else if (dialog.parentNode !== home) home.appendChild(dialog);
        dialog.showModal(); playArt();
      }
    };
    const remember = () => { if (checkbox.checked) setNever(); };
    const continueCheckout = () => {
      const form = pending && pending.form;
      const submitter = pending && pending.submitter;
      pending = null;
      // After the app's reload there is no paused submit: the cart (and its Referral attribute) is already saved, so go straight to checkout
      if (!form || !form.isConnected) { window.location.href = root + 'checkout'; return; }
      bypass = true;
      const button = submitter && submitter.isConnected && submitter.form === form ? submitter : form.querySelector('[name="checkout"]');
      // Click the same button again, so apps that handle the checkout click themselves (Easify Product Options on the US) still run
      if (button && button.click) button.click();
      else if (form.requestSubmit) form.requestSubmit();
      else {
        const input = Object.assign(document.createElement('input'), { type: 'hidden', name: 'checkout', value: '1' });
        form.appendChild(input); form.submit();
      }
      // Long enough for an app's own async step before it submits; reset so a later press asks again
      setTimeout(() => { bypass = false; }, 4000);
    };

    /* Store the referrer's display name on the cart, so the checkout "Referred by" block can show it
       (Teqnavi only stores the webalias, as the "Referral" attribute) */
    let nameWrite = Promise.resolve();
    /* Compared with the name the cart really holds (cartRef.ownName), not with a note of what was sent: the app reloads the
       page right after a pick, which can cancel the write, and a note would then stop it from ever being sent again */
    let pendingName = null;
    const writeName = (name) => {
      // '' clears it (no referral). Never store the bare web alias as the display name: the checkout block shows it by itself
      if (typeof name !== 'string' || name === cartRef.ownName || name === pendingName || (name && name === cartRef.alias)) return nameWrite;
      pendingName = name;
      nameWrite = fetch(root + 'cart/update.js', {
        method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
        body: JSON.stringify({ attributes: { 'Referrer Name': name } })
      }).then((res) => { if (res.ok) cartRef.ownName = name; })
        .catch(() => {})
        .then(() => { if (pendingName === name) pendingName = null; });
      return nameWrite;
    };

    // Came through an IBO link and the cart carries that same referrer (and the app's saved one agrees): nothing to ask
    const linkConfirmed = () => {
      const cart = lc(cartRef.alias);
      if (!cart || NO_REFERRAL.includes(cart) || lc(linkAlias()) !== cart) return false;
      const stored = lc(storedAlias());
      return !stored || stored === cart;
    };

    /* Referred-by line in the cart drawer. A referrer from the IBO's link is final (D-144): the page carries
       data-lp-ref-locked and the styles hide every control that would change it (drawer Change, /cart Reset referral). */
    const syncRow = () => {
      const locked = linkConfirmed();
      if (document.documentElement.hasAttribute('data-lp-ref-locked') !== locked) document.documentElement.toggleAttribute('data-lp-ref-locked', locked);
      const row = document.querySelector('#cart-drawer [data-lp-ref-row]');
      if (!row) return;
      const name = referrer();
      if (name) writeName(name);
      // Back to the store default by any road (a ?ref= link, the app, our bin): the name of the old referrer goes too
      else if (cartRef.ownName && NO_REFERRAL.includes(lc(cartRef.alias))) writeName('');
      // Write only on change: these nodes sit inside observed subtrees, so an unconditional write would loop
      if (row.hidden !== !name) row.hidden = !name;
      // Exigo keeps an existing customer's enroller whatever the order says (L-042), and a guest cannot be told apart here
      const pickNote = row.querySelector('[data-lp-ref-pick-note]');
      const noteOff = !name || locked || lc(pickAlias()) !== lc(cartRef.alias);
      if (pickNote && pickNote.hidden !== noteOff) pickNote.hidden = noteOff;
      if (!name) setConfirm(false);
      const strong = row.querySelector('[data-lp-ref-row-name]');
      if (strong && strong.textContent !== name) strong.textContent = name;
      const change = row.querySelector('[data-lp-ref-row-change]');
      if (change && change.disabled !== locked) change.disabled = locked;
      // After a removal in this session, the row offers to add one again (the app's own search). A shopper who never set a
      // referrer is not shown it: the checkout question already asks them.
      const add = document.querySelector('#cart-drawer [data-lp-ref-add-row]');
      const offer = !name && !locked && removedThisSession() && !!appButton();
      if (add && add.hidden !== !offer) add.hidden = !offer;
      // After a removal, tell screen readers once; the Add row itself is the visible answer
      const note = document.querySelector('#cart-drawer [data-lp-ref-note]');
      if (note && noteDue && !name && !note.textContent) { noteDue = false; setTimeout(() => { note.textContent = note.dataset.text || ''; }, 600); }
    };
    /* Remove the referrer: an inline confirm in the row, then the page reloads with ?ref=<store default>, which the apps
       treat as "no referral" (allow_override on the US and Europe; exigoscript's cookie on the UK) */
    let noteDue = false;
    try { noteDue = sessionStorage.getItem('lp-ref-removed-note') === '1'; sessionStorage.removeItem('lp-ref-removed-note'); } catch (e) {}
    const setConfirm = (on, focus) => {
      const row = document.querySelector('#cart-drawer [data-lp-ref-row]');
      if (!row) return;
      const view = row.querySelector('[data-lp-ref-view]');
      const ask = row.querySelector('[data-lp-ref-confirm]');
      if (!view || !ask || ask.hidden === !on) return;
      ask.hidden = !on; view.hidden = on;
      if (focus) (on ? ask.querySelector('[data-lp-ref-keep]') : view.querySelector('[data-lp-ref-row-remove]'))?.focus();
    };
    const defaultAlias = () => {
      const engine = window.SyncEngineSettings || {};
      const exigo = (window.Exigo && window.Exigo.Settings) || {};
      return String(engine.default_webalias || exigo.DefaultWebalias || 'retaildirect').trim();
    };
    const removeReferrer = (button) => {
      if (button.getAttribute('aria-busy') === 'true' || linkConfirmed()) return;
      button.setAttribute('aria-busy', 'true');
      const alias = defaultAlias();
      const done = () => {
        try {
          /* The app keeps its referrer in localStorage and its session: with either left, a ?ref=<default> reload
             keeps the old referrer ("keep existing") and writes it back to the cart. Cleared, the app sets the default. */
          localStorage.removeItem('sync_engine_referral');
          localStorage.removeItem('sync_engine_session_id');
          document.cookie = 'sync_engine_session_id=;expires=Thu, 01 Jan 1970 00:00:00 UTC;path=/;';
          document.cookie = 'refId=;expires=Thu, 01 Jan 1970 00:00:00 UTC;path=/;';
          localStorage.removeItem(LINK);
          localStorage.removeItem(PICK);
          sessionStorage.removeItem('lp-ref-name');
          sessionStorage.setItem(REMOVED, '1');
          sessionStorage.setItem('lp-ref-removed-note', '1');
          sessionStorage.setItem('lp-open-cart', '1');
        } catch (e) {}
        const url = new URL(location.href);
        url.searchParams.set('ref', alias);
        location.replace(url.href);
      };
      fetch(root + 'cart/update.js', {
        method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
        body: JSON.stringify({ attributes: { Referral: alias, 'Referrer Name': '', referrer_webalias: alias, referrer_name: '', ReferralSessionId: '' } })
      }).catch(() => {}).then(done);
    };

    /* Open the app's enroller search, then come back to the dialog */
    // The app reloads the page (?ref=<webalias>) after a pick, so remember what to reopen
    const RESUME = 'lp-refq-resume';
    let unloading = false;
    let reopenUntil = 0;
    window.addEventListener('pagehide', () => {
      unloading = true;
      // The app reloads the page after a pick: open the drawer on the page that follows (lp-cart-redirect reads this)
      if (Date.now() < reopenUntil) { try { sessionStorage.setItem('lp-open-cart', '1'); } catch (e) {} }
    });
    window.addEventListener('beforeunload', () => { unloading = true; });
    const setResume = (v) => { try { v ? sessionStorage.setItem(RESUME, JSON.stringify(v)) : sessionStorage.removeItem(RESUME); } catch (e) {} };
    const getResume = () => { try { return JSON.parse(sessionStorage.getItem(RESUME) || 'null'); } catch (e) { return null; } };
    const openApp = (backToDialog) => {
      const button = appButton();
      if (!button || linkConfirmed()) return;
      const before = referrer();
      picking = true;
      setResume({ t: Date.now(), dialog: !!backToDialog, before });
      if (dialog.open) dialog.close();
      const cart = cartDrawer();
      if (cart && cart.hasAttribute('open') && cart.hide) cart.hide();
      clearInterval(watching);
      let seenOpen = false;
      const started = Date.now();
      setTimeout(() => button.click(), 120);
      watching = setInterval(() => {
        const now = referrer();
        const open = appModalOpen();
        if (open) seenOpen = true;
        document.documentElement.classList.toggle('lp-app-modal', open); // moves the chat aside (lp-premium.css, D-217)
        const picked = now && now !== before;
        const closed = seenOpen && !open;
        if (picked || closed || Date.now() - started > 300000) {
          clearInterval(watching);
          document.documentElement.classList.remove('lp-app-modal');
          if (picked) reopenUntil = Date.now() + 15000;
          // The app closes its search and then reloads the page after a pick: wait a beat before treating it as "closed"
          setTimeout(() => {
            if (unloading) return;
            picking = false;
            setResume(null);
            syncRow();
            if (referrer()) { try { sessionStorage.removeItem(REMOVED); } catch (e) {} }
            const cart = cartDrawer();
            if (backToDialog && !referrer()) show();
            else if (cart && cart.show && !cart.hasAttribute('open')) cart.show();
          }, picked ? 200 : 1500);
        }
      }, 250);
    };

    const shouldAsk = () => !bypass && !never() && !!appButton() && !answeredNo();
    const wait = (ms) => new Promise((r) => setTimeout(r, ms));
    let deciding = false;
    const ask = (form, submitter) => {
      pending = { form, submitter };
      checkbox.checked = false;
      deciding = true;
      // Read the cart first: the app may have saved the referrer after this page was rendered
      Promise.race([refreshCartRef(), wait(1500)]).then(() => {
        deciding = false;
        if (!pending) return;
        // A referrer is set (the IBO's link or a pick): the drawer row already shows it, so go straight on (D-175)
        if (linkConfirmed() || referrer()) {
          Promise.race([writeName(referrer()), wait(1500)]).then(continueCheckout);
          return;
        }
        show();
      });
    };
    /* Capture phase on the document runs before listeners on the button itself. Some apps (Easify Product Options on
       the US) handle the Checkout click and go to checkout without a submit event, so the click is caught here too. */
    document.addEventListener('click', (event) => {
      const button = event.target.closest && event.target.closest('button[name="checkout"], input[type="submit"][name="checkout"]');
      if (!button || !button.form || button.disabled || !shouldAsk()) return;
      event.preventDefault();
      event.stopImmediatePropagation();
      if (!deciding) ask(button.form, button);
    }, true);
    document.addEventListener('submit', (event) => {
      const submitter = event.submitter;
      if (!submitter || submitter.name !== 'checkout' || !shouldAsk()) return;
      event.preventDefault();
      if (!deciding) ask(event.target, submitter);
    }, true);

    dialog.addEventListener('click', (event) => {
      if (event.target.closest('[data-lp-refq-skip]')) { remember(); answerNoInOldBox(); dialog.close(); continueCheckout(); return; }
      if (event.target.closest('[data-lp-refq-add]')) { remember(); openApp(true); return; }
      if (event.target.closest('[data-lp-refq-close]') || event.target === dialog) { remember(); pending = null; dialog.close(); }
    });
    dialog.addEventListener('cancel', () => { remember(); pending = null; });
    document.addEventListener('click', (event) => {
      const target = event.target.closest && event.target.closest('[data-lp-ref-row-change], [data-lp-ref-row-add], [data-lp-ref-row-remove], [data-lp-ref-keep], [data-lp-ref-remove-yes]');
      if (!target || !target.closest('#cart-drawer')) return;
      event.preventDefault();
      // D-144: a referrer from the IBO's own link cannot be changed or removed, whatever triggers the click
      if (linkConfirmed()) { setConfirm(false); syncRow(); return; }
      if (target.matches('[data-lp-ref-row-change], [data-lp-ref-row-add]')) { if (!target.disabled) openApp(false); }
      else if (target.matches('[data-lp-ref-row-remove]')) setConfirm(true, true);
      else if (target.matches('[data-lp-ref-keep]')) setConfirm(false, true);
      else removeReferrer(target);
    });
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && event.target.closest && event.target.closest('#cart-drawer [data-lp-ref-confirm]')) { event.stopPropagation(); setConfirm(false, true); }
    }, true);

    const drawer = document.getElementById('cart-drawer');
    let rowQueued = false;
    const queueRow = () => { if (rowQueued) return; rowQueued = true; requestAnimationFrame(() => { rowQueued = false; syncRow(); }); };
    if (drawer) new MutationObserver(queueRow).observe(drawer, { childList: true, subtree: true });
    // The theme sends the new cart after every add or quantity change: the page's own copy is stale from then on
    document.addEventListener('cart:change', (event) => {
      const cart = event.detail && event.detail.cart;
      Promise.resolve(cart ? applyCart(cart) : refreshCartRef()).catch(() => {}).then(syncRow);
    });
    let tries = 0;
    const waitForApp = () => {
      if (appButton()) {
        syncRow();
        /* The apps write a new referrer (an IBO link, or a pick after its reload) to the cart a moment after the page has
           loaded (Sync Engine on the US and Europe, exigoscript on the UK): read the cart again until it agrees with this
           page's ?ref=, so the lock, the name and the note are right on this very page. Only for a ref we recorded: one
           the app did not accept must not cost extra requests on every page. */
        const ref = lc(new URLSearchParams(location.search).get('ref'));
        const expected = ref && (ref === lc(linkAlias()) || ref === lc(pickAlias())) ? ref : '';
        const untilWritten = (waits) => refreshCartRef().then(() => {
          syncRow();
          if (expected && expected !== lc(cartRef.alias) && waits.length) setTimeout(() => untilWritten(waits.slice(1)), waits[0]);
        });
        untilWritten([1500, 3000, 5000]);
        document.addEventListener('syncEngineReferralUpdated', () => { refreshCartRef().then(syncRow); });
        const resume = getResume();
        if (resume && Date.now() - resume.t < 10 * 60 * 1000) {
          setResume(null);
          // Give the app a moment to apply the new referrer after the reload
          let n = 0;
          const settle = () => {
            if (referrer() && referrer() !== resume.before) {
              const cart = document.getElementById('cart-drawer');
              if (cart && cart.show) cart.show();
              syncRow();
            } else if (++n < 20) setTimeout(settle, 250);
          };
          settle();
        }
        const banner = document.querySelector('.referral-banner');
        if (banner) new MutationObserver(queueRow).observe(banner, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ['style'] });
        return;
      }
      if (++tries < 40) setTimeout(waitForApp, 250);
    };
    waitForApp();
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initReferralCheckout, { once: true });
  else initReferralCheckout();


  /* Gift offer (theme settings > Gift offer, D-178, D-195): what the shopper is shown is what the cart holds, at every step.
     For every shopper, on any page.
     The code is a Buy X Get Y discount, which Shopify applies to one-time purchases only: an item on Subscribe & Save
     does not earn the gift, so it is never counted, promised or added for one.
     - Product page: arriving through the offer's link (?offer=<code>) picks One-Time Purchase; the gift is a row of that option (slot of the
       plan picker), while the qualifying size is chosen, and of the sticky Add to Cart while html[data-lp-gift-state="on"].
     - Add to cart of the qualifying variant as a one-time purchase: the gift line (property _lp_gift) and the code go
       into the cart first, then
       the theme's own add runs, so the drawer opens once with the item, the gift at Free and the code's chip.
     - Any later cart change (quantity, remove, another page): the gift line follows the item's quantity, less any gift
       the shopper added themselves, and the code is applied while it earns something and taken off when it does not.
       Removing the gift line is respected for the session (lp-gift-declined) until the item is added again.
       The code does not combine with others: when another code wins, the gift line leaves with it, never charged.
     - Checkout: the code rides on the cart, so checkout opens with it applied. */
  const initGiftOffer = () => {
    const source = document.getElementById('lp-gift-offer');
    if (!source) return;
    let offer;
    try { offer = JSON.parse(source.textContent); } catch (e) { return; }
    if (!offer || !offer.code || !offer.buy || !offer.gift) return;
    const live = () => !offer.ends || Date.now() < offer.ends * 1000;
    const root = (window.Shopify && Shopify.routes && Shopify.routes.root) || '/';
    const CODE = String(offer.code).trim();
    const same = (a, b) => String(a).toLowerCase() === String(b).toLowerCase();
    const DECLINED = 'lp-gift-declined', HAD = 'lp-gift-had';
    const store = {
      get: (k) => { try { return sessionStorage.getItem(k) === CODE; } catch (e) { return false; } },
      set: (k, on) => { try { on ? sessionStorage.setItem(k, CODE) : sessionStorage.removeItem(k); } catch (e) {} }
    };
    const call = (path, body) => fetch(root + path, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify(body)
    }).then((res) => (res.ok ? res.json() : Promise.reject(res)));
    let lastCart = null;
    const readCart = () => fetch(root + 'cart.js', { headers: { Accept: 'application/json' } }).then((res) => res.json()).then((cart) => (lastCart = cart));
    const isGift = (line) => line.variant_id === offer.gift && line.properties && line.properties._lp_gift;
    const earnsGift = (line) => line.variant_id === offer.buy && !line.selling_plan_allocation;
    const qty = (lines) => lines.reduce((sum, line) => sum + line.quantity, 0);
    const codesOf = (cart) => (cart.discount_codes || []).map((d) => d.code);

    // What the cart should hold, given `extra` more of the qualifying item about to be added
    const plan = (cart, extra = 0) => {
      const buyQty = qty(cart.items.filter(earnsGift)) + extra;
      const giftLines = cart.items.filter(isGift);
      const ownGift = qty(cart.items.filter((l) => l.variant_id === offer.gift && !isGift(l)));
      if (buyQty === 0) { store.set(HAD, false); store.set(DECLINED, false); }
      else if (!giftLines.length && store.get(HAD) && !extra) { store.set(DECLINED, true); store.set(HAD, false); }
      else if (giftLines.length && (cart.discount_codes || []).some((d) => same(d.code, CODE) && d.applicable === false)) { store.set(DECLINED, true); store.set(HAD, false); }
      const on = live() && buyQty > 0;
      const want = on && !store.get(DECLINED) ? Math.max(0, buyQty - ownGift) : 0;
      const codes = codesOf(cart);
      const hasCode = codes.some((c) => same(c, CODE));
      const earns = on && (want > 0 || ownGift > 0);
      return { giftLines, want, codes, hasCode, earns };
    };

    // Brings the cart in line with the plan; resolves true when it changed anything
    const apply = async (cart, extra = 0) => {
      const p = plan(cart, extra);
      if (!p) return false;
      let changed = false;
      const have = qty(p.giftLines);
      if (have !== p.want) {
        const [first, ...rest] = p.giftLines;
        if (first) {
          await call('cart/change.js', { id: first.key, quantity: p.want });
          for (const line of rest) await call('cart/change.js', { id: line.key, quantity: 0 });
        } else if (p.want > 0) {
          await call('cart/add.js', { items: [{ id: offer.gift, quantity: p.want, properties: { _lp_gift: CODE } }] });
        }
        changed = true;
      }
      if (p.want > 0) store.set(HAD, true);
      if (p.earns && !p.hasCode) {
        await call('cart/update.js', { discount: [...p.codes, CODE].join(',') });
        changed = true;
      } else if (!p.earns && p.hasCode) {
        await call('cart/update.js', { discount: p.codes.filter((c) => !same(c, CODE)).join(',') });
        changed = true;
      }
      return changed;
    };

    let busy = false, again = false;
    const sync = async () => {
      if (busy) { again = true; return; }
      busy = true;
      try {
        const changed = await apply(await readCart());
        if (changed) document.documentElement.dispatchEvent(new CustomEvent('cart:refresh', { bubbles: true }));
      } catch (e) {}
      busy = false;
      if (again) { again = false; sync(); }
    };

    // Add to cart, as fast as a plain add (D-179): the gift rides in the theme's own cart/add.js request (one more item in
    // its FormData, below), so there is one add and the drawer opens once with both. Only the code goes first, and only
    // when it is not on the cart yet, because the drawer's "Free" depends on it; the button shows it is busy from the click.
    const earning = (form) => {
      const id = form.elements.id && Number(form.elements.id.value);
      const onPlan = form.elements.selling_plan && form.elements.selling_plan.value;
      return id === offer.buy && !onPlan && live();
    };
    // Marks the form with how many gifts its add carries, for the FormData built while this submit is being handled
    const prepare = (form, cart) => {
      const count = Math.max(1, parseInt((form.elements.quantity && form.elements.quantity.value) || '1', 10) || 1);
      const p = plan(cart, count);
      if (!p) return null;
      const add = Math.max(0, p.want - qty(p.giftLines));
      if (add > 0) {
        form.dataset.lpGiftAdd = String(add);
        store.set(HAD, true);
        setTimeout(() => delete form.dataset.lpGiftAdd, 0);
      }
      return p;
    };
    const needsCode = (p) => p.earns && !p.hasCode;
    const pending = new WeakSet();
    document.addEventListener('submit', (event) => {
      const form = event.target;
      if (!(form instanceof HTMLFormElement) || form.getAttribute('is') !== 'product-form') return;
      // A second press while the code is going on is the same add, not another one
      if (pending.has(form) && !form.dataset.lpGiftReady) { event.preventDefault(); event.stopImmediatePropagation(); return; }
      if (!earning(form)) return;
      if (form.dataset.lpGiftReady) { if (lastCart) prepare(form, lastCart); return; }
      store.set(DECLINED, false);
      const p = lastCart && prepare(form, lastCart);
      if (p && !needsCode(p)) return; // the code is on already: straight on with the theme's add
      if (lastCart && !p) return;
      event.preventDefault();
      event.stopImmediatePropagation();
      const buttons = Array.from(form.elements).filter((el) => el.type === 'submit');
      buttons.forEach((button) => button.setAttribute('aria-busy', 'true'));
      busy = true;
      pending.add(form);
      const go = () => {
        busy = false;
        pending.delete(form);
        buttons.forEach((button) => button.removeAttribute('aria-busy'));
        form.dataset.lpGiftReady = '1';
        form.requestSubmit(event.submitter && event.submitter.form === form ? event.submitter : undefined);
        delete form.dataset.lpGiftReady;
      };
      (lastCart ? Promise.resolve(lastCart) : readCart())
        .then((cart) => {
          const q = plan(cart, 1);
          if (!q || !needsCode(q)) return null;
          return call('cart/update.js', { discount: [...q.codes, CODE].join(',') }).then((next) => { lastCart = next; });
        })
        .then(go, go);
    }, true);

    // The theme builds its add from new FormData(form): the qualifying item moves to items[1] and the gift goes in as
    // items[0] (Shopify lists the last item first, so the item stays on top in the cart)
    document.addEventListener('formdata', (event) => {
      const form = event.target;
      const add = Number(form.dataset && form.dataset.lpGiftAdd);
      if (!add || form.getAttribute('is') !== 'product-form' || !earning(form)) return;
      const data = event.formData;
      if (!data.get('id')) return; // nothing is changed unless the item is there to move
      const item = [];
      for (const [key, value] of Array.from(data.entries())) {
        // The line's own fields (variant, quantity, plan, properties, files included) go with it; the rest stays as it is
        const field = key.startsWith('properties[') ? 'properties][' + key.slice(11) : ['id', 'quantity', 'selling_plan'].includes(key) ? key + ']' : null;
        if (!field) continue;
        data.delete(key);
        if (value !== '') item.push(['items[1][' + field, value]);
      }
      if (!item.some(([key]) => key === 'items[1][quantity]')) item.push(['items[1][quantity]', '1']);
      data.append('items[0][id]', String(offer.gift));
      data.append('items[0][quantity]', String(add));
      data.append('items[0][properties][_lp_gift]', CODE);
      item.forEach(([key, value]) => data.append(key, value));
    }, true);

    document.addEventListener('cart:change', (event) => {
      if (event.detail && event.detail.cart && event.detail.cart.items) lastCart = event.detail.cart;
      if (!event.detail || event.detail.baseEvent !== 'lp-gift') sync();
    });
    document.addEventListener('cart:error', sync);
    // The purchase-choice dialog can hold an add we already prepared: if it closes without adding, tidy up
    document.querySelector('[data-lp-planq]')?.addEventListener('close', () => setTimeout(sync, 400));
    window.addEventListener('pageshow', (event) => { if (event.persisted) sync(); });
    sync();

    // Product page: html[data-lp-gift-state] = on (qualifying variant, one-time), plan (qualifying variant on a plan) or
    // size (another variant: nothing of the offer shows, D-198); the gift row and the sticky bar's gift follow it in CSS.
    const row = document.querySelector('[data-lp-gift]');
    if (!row) return;
    const formId = row.dataset.formId;
    const show = () => {
      const form = document.getElementById(formId);
      if (!form) return;
      const id = form.elements.id && Number(form.elements.id.value);
      const onPlan = !!(form.elements.selling_plan && form.elements.selling_plan.value);
      const state = id !== offer.buy ? 'size' : onPlan ? 'plan' : 'on';
      if (document.documentElement.dataset.lpGiftState !== state) document.documentElement.dataset.lpGiftState = state;
    };
    let timer;
    const soon = () => { clearTimeout(timer); timer = setTimeout(show, 60); };
    document.addEventListener('variant:change', soon);
    document.addEventListener('click', (event) => {
      if (event.composedPath().some((el) => el.tagName === 'SKIO-PLAN-PICKER')) { soon(); setTimeout(show, 500); }
    });
    show();

    // Arriving through the link: One-Time Purchase is chosen for the shopper (the gift comes with it), once
    const arrived = new URLSearchParams(location.search).get('offer');
    const picker = () => document.querySelector('.shopify-section--main-product skio-plan-picker') || document.querySelector('skio-plan-picker');
    let touched = false;
    document.addEventListener('click', (event) => { if (event.isTrusted && event.composedPath().some((el) => el.tagName === 'SKIO-PLAN-PICKER')) touched = true; }, true);
    const preselect = async () => {
      const p = picker();
      if (!p || touched || typeof p.selectSellingPlanGroup !== 'function') { show(); return; }
      await p.updateComplete;
      if (p.selectedSellingPlan) {
        p.selectSellingPlanGroup(null);
        await p.updateComplete;
        if (typeof p.updateForm === 'function') p.updateForm();
      }
      // The purchase choice is made: the Add to Cart question (D-128) need not ask it
      document.dispatchEvent(new CustomEvent('lp:plan-chosen'));
      show();
    };
    if (arrived && arrived.toUpperCase() === String(offer.code).trim().toUpperCase()) {
      customElements.whenDefined('skio-plan-picker').then(preselect);
      // Skio settles its own default after it renders; choose again once it has, unless the shopper has chosen
      setTimeout(preselect, 900);
    }
    customElements.whenDefined('skio-plan-picker').then(() => picker()?.updateComplete).then(show, show);
    setTimeout(show, 1500);
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initGiftOffer, { once: true });
  else initGiftOffer();


  /* Chat widget (Gorgias) never covers a buy button. It is fixed in the corner and lifted over the sticky bar below
     1200px; when that bar hides because the page's own Add to Cart came into view, the widget drops back onto that very
     button, and on wide screens its suggested questions float over the buy box. So, whatever the screen, scroll position
     or bar state: while a frame of the widget overlaps a buy button on screen, that frame steps aside (faded, not
     clickable) and comes back once clear. html.lp-chat-yield hides the launcher with its questions,
     html.lp-chat-yield-tips the questions only. An open chat is left alone. */
  const initChatYield = () => {
    const root = document.documentElement;
    const GUARDS = '.product-info__buy-buttons, lp-sticky-atc.is-visible .lp-sticky, cart-drawer[open] button[name="checkout"]';
    const LAUNCHER = 'iframe#chat-button, [class*="messenger-button-iframe"]';
    const TIPS = 'iframe#mount-floating-engagement-widget';
    // A frame is measured by what shows in it: Gorgias pads its frames with about 7px of clear space round the bubble
    const INSET = 6;
    const lifted = window.matchMedia('(max-width: 1199px)');
    let box = null, queued = false;
    const overlaps = (a, b) => a.width > 0 && a.height > 0 && b.width > 0 && b.height > 0 &&
      a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top;
    // Where a frame comes to rest, not where its lift animation has it now (the CSS lift above the sticky bar, below
    // 1200px): so it steps aside before it slides onto a button, not after
    const restingRect = (frame) => {
      const rect = frame.getBoundingClientRect();
      const now = getComputedStyle(frame).translate;
      const nowY = now && now !== 'none' ? parseFloat(now.split(' ')[1] || '0') || 0 : 0;
      const stickyH = parseFloat(getComputedStyle(root).getPropertyValue('--lp-sticky-h')) || 88;
      const restY = lifted.matches && root.classList.contains('lp-sticky-on') ? 29 - stickyH : 0;
      const dy = restY - nowY;
      return { left: rect.left + INSET, right: rect.right - INSET, top: rect.top + dy + INSET, bottom: rect.bottom + dy - INSET, width: rect.width - 2 * INSET, height: rect.height - 2 * INSET };
    };
    const chatOpen = () => {
      const win = box.querySelector('iframe#chat-window');
      return !!win && getComputedStyle(win).display !== 'none' && win.getBoundingClientRect().width > 0;
    };
    const check = () => {
      queued = false;
      if (!box || !box.isConnected) return;
      let launcher = false, tips = false;
      if (!chatOpen()) {
        const guards = Array.from(document.querySelectorAll(GUARDS)).map((el) => el.getBoundingClientRect());
        const hits = (selector) => Array.from(box.querySelectorAll(selector)).some((frame) => {
          const rect = restingRect(frame);
          return guards.some((guard) => overlaps(rect, guard));
        });
        launcher = hits(LAUNCHER);
        tips = launcher || hits(TIPS);
      }
      root.classList.toggle('lp-chat-yield', launcher);
      root.classList.toggle('lp-chat-yield-tips', tips);
    };
    const schedule = () => { if (!queued) { queued = true; requestAnimationFrame(check); } };
    const start = () => {
      box = document.getElementById('gorgias-chat-container');
      if (!box) return false;
      // Hiding keeps each frame's place (visibility, opacity), so measuring a hidden frame gives the same answer: no flicker
      new MutationObserver(schedule).observe(box, { subtree: true, childList: true, attributes: true, attributeFilter: ['style', 'class'] });
      new MutationObserver(schedule).observe(root, { attributes: true, attributeFilter: ['class'] });
      document.querySelectorAll('cart-drawer').forEach((drawer) => new MutationObserver(schedule).observe(drawer, { attributes: true, attributeFilter: ['open'] }));
      window.addEventListener('scroll', schedule, { passive: true });
      window.addEventListener('resize', schedule, { passive: true });
      // The lift and the sticky bar move with transitions: measure again where they end
      document.addEventListener('transitionend', schedule, true);
      document.addEventListener('variant:change', schedule);
      schedule();
      return true;
    };
    if (start()) return;
    // The widget loads late: wait for its container, then stop watching the page
    const wait = new MutationObserver(() => { if (start()) wait.disconnect(); });
    wait.observe(document.body, { childList: true });
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initChatYield, { once: true });
  else initChatYield();

  /* Sticky Add to Cart: shown whenever the page's own Add to Cart is off screen (below it on first load on mobile, or
     scrolled past it), hidden while that button, the footer, a drawer or the menu is on screen. A hidden bar is inert.
     A variant change replaces the whole bar (product-rerender), so nothing outside may hold a reference to it: the
     element itself publishes its state (html.lp-sticky-on and --lp-sticky-h, used to lift the chat bubble), and a
     replacement that arrives while the bar is showing appears at once instead of fading out and in again. */
  const syncStickyState = () => {
    const root = document.documentElement;
    const bar = document.querySelector('lp-sticky-atc.is-visible');
    if (bar) root.style.setProperty('--lp-sticky-h', `${Math.round(bar.offsetHeight + (parseFloat(getComputedStyle(bar).bottom) || 0)) + 10}px`);
    root.classList.toggle('lp-sticky-on', !!bar);
  };
  if (!customElements.get('lp-sticky-atc')) {
    customElements.define('lp-sticky-atc', class extends HTMLElement {
      connectedCallback() {
        this.form = document.getElementById(this.getAttribute('form'));
        this.footer = document.querySelector('.shopify-section--footer, .footer') || document.querySelector('body > footer, #shopify-section-footer');
        if (!this.form) return;
        if (document.documentElement.classList.contains('lp-sticky-on')) {
          this.style.transition = 'none';
          this.classList.add('is-visible');
          this.removeAttribute('inert');
          requestAnimationFrame(() => requestAnimationFrame(() => { this.style.transition = ''; }));
        }
        this.seen = new Map();
        // PDP B (D-220): the bar waits until the page's own button has gone up past the top of the screen, so on first load it
        // never covers the size cards or plan options the shopper is choosing from.
        this.past = false;
        const note = (entries) => {
          entries.forEach((e) => {
            this.seen.set(e.target, e.isIntersecting);
            if (e.target === this.form) this.past = !e.isIntersecting && e.boundingClientRect.top < (e.rootBounds ? e.rootBounds.top : 0);
          });
          this.update();
        };
        // The page's button counts as on screen once 48px of it is in view, not at the first pixel.
        this.io = new IntersectionObserver(note, { rootMargin: '0px 0px -48px 0px' });
        this.io.observe(this.form);
        this.footerIo = new IntersectionObserver(note);
        if (this.footer) this.footerIo.observe(this.footer);
        if (window.lpSyncStickyPlan) window.lpSyncStickyPlan();
      }
      disconnectedCallback() {
        this.io && this.io.disconnect();
        this.footerIo && this.footerIo.disconnect();
        // Replaced by a re-render: the new bar takes over. Removed for good (sold out): clear the state.
        requestAnimationFrame(() => { if (!document.querySelector('lp-sticky-atc')) syncStickyState(); });
      }
      update() {
        if (!this.seen.has(this.form)) return;
        const show = this.seen.get(this.form) === false && this.past && !this.seen.get(this.footer);
        this.classList.toggle('is-visible', show);
        this.toggleAttribute('inert', !show);
        syncStickyState();
      }
    });
  }
  window.addEventListener('resize', syncStickyState, { passive: true });

  const whenIdle = (fn) => (window.requestIdleCallback ? requestIdleCallback(fn, { timeout: 2500 }) : setTimeout(fn, 1200));
  if (document.readyState === 'complete') whenIdle(startLazyVideos);
  else window.addEventListener('load', () => whenIdle(startLazyVideos), { once: true });


  const setStep = (root, i, focus) => {
    const tabs = [...root.querySelectorAll('[data-lp-step]')];
    if (!tabs[i]) return;
    tabs.forEach((t, k) => {
      const on = k === i;
      t.setAttribute('aria-selected', on);
      t.tabIndex = on ? 0 : -1;
      t.classList.toggle('is-done', k < i);
    });
    root.querySelectorAll('[data-lp-step-panel]').forEach((p) => p.classList.toggle('is-active', Number(p.dataset.lpStepPanel) === i));
    const list = root.querySelector('[role="tablist"]');
    if (list) list.style.setProperty('--lp-tl-p', tabs.length > 1 ? i / (tabs.length - 1) : 0);
    const media = root.closest('.lp-tl')?.querySelector('[data-lp-step-media]');
    if (media) {
      media.classList.add('is-synced');
      media.querySelectorAll('[data-lp-step-tile]').forEach((t) => t.classList.toggle('is-active', Number(t.dataset.lpStepTile) === i));
    }
    if (focus) tabs[i].focus();
  };
  document.addEventListener('click', (e) => {
    const tab = e.target.closest('[data-lp-step]');
    if (tab) return setStep(tab.closest('[data-lp-steps]'), Number(tab.dataset.lpStep));
    const next = e.target.closest('[data-lp-step-next]');
    if (next) {
      const root = next.closest('[data-lp-steps]');
      const cur = Number(next.closest('[data-lp-step-panel]').dataset.lpStepPanel);
      setStep(root, cur + 1, true);
    }
  });
  document.addEventListener('keydown', (e) => {
    const tab = e.target.closest && e.target.closest('[data-lp-step]');
    if (!tab) return;
    const root = tab.closest('[data-lp-steps]');
    const n = root.querySelectorAll('[data-lp-step]').length;
    const i = Number(tab.dataset.lpStep);
    const map = { ArrowRight: (i + 1) % n, ArrowLeft: (i - 1 + n) % n, Home: 0, End: n - 1 };
    if (!(e.key in map)) return;
    e.preventDefault();
    setStep(root, map[e.key], true);
  });

  const syncOrbit = (section) => {
    const open = section.querySelector('details[data-lp-acc][open]');
    const active = open ? open.dataset.lpAcc : null;
    section.querySelectorAll('[data-lp-node]').forEach((n) => n.setAttribute('aria-expanded', n.dataset.lpNode === active));
  };
  document.addEventListener('click', (e) => {
    const node = e.target.closest('[data-lp-node]');
    if (!node) return;
    const item = document.getElementById(node.getAttribute('aria-controls'));
    if (!item) return;
    item.open = true;
    const section = node.closest('.lp-fx');
    section.querySelectorAll('details[name="' + item.getAttribute('name') + '"]').forEach((d) => { if (d !== item) d.open = false; });
    syncOrbit(section);
    if (!window.matchMedia('(min-width: 1000px)').matches) {
      const r = item.getBoundingClientRect();
      if (r.top < 0 || r.top > window.innerHeight - 120) item.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'center' });
    }
  });
  document.addEventListener('toggle', (e) => {
    if (e.target.matches && e.target.matches('.lp-fx details')) syncOrbit(e.target.closest('.lp-fx'));
  }, true);

  const edgeTone = (frame, img) => {
    try {
      const c = document.createElement('canvas');
      const w = (c.width = 32), h = (c.height = 32);
      const ctx = c.getContext('2d', { willReadFrequently: true });
      ctx.drawImage(img, 0, 0, w, h);
      const d = ctx.getImageData(0, 0, w, h).data;
      const px = [];
      for (let k = 0; k < w; k++) [[k, 0], [k, h - 1], [0, k], [w - 1, k]].forEach(([x, y]) => { const o = (y * w + x) * 4; px.push([d[o], d[o + 1], d[o + 2]]); });
      const avg = [0, 1, 2].map((ch) => px.reduce((a, p) => a + p[ch], 0) / px.length);
      const spread = Math.max(...px.map((p) => Math.max(...p.map((v, ch) => Math.abs(v - avg[ch])))));
      if (spread > 28) return;
      const [r, g, b] = avg.map(Math.round);
      const lin = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
      const L = 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
      frame.style.setProperty('--lp-how-bg', `rgb(${r} ${g} ${b})`);
      frame.dataset.tone = (L + 0.05) / 0.063 >= 1.05 / (L + 0.05) ? 'light' : 'dark';
    } catch (err) {}
  };
  const initEdgeBg = () => document.querySelectorAll('[data-lp-edge-bg]').forEach((frame) => {
    const img = frame.querySelector('.lp-how__img');
    if (!img || frame.dataset.tone) return;
    if (img.complete && img.naturalWidth) edgeTone(frame, img);
    else img.addEventListener('load', () => edgeTone(frame, img), { once: true });
  });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initEdgeBg, { once: true });
  else initEdgeBg();
  document.addEventListener('shopify:section:load', initEdgeBg);
})();

/* Purchase choice at Add to Cart (snippets/lp-plan-confirm.liquid, D-128). Subscribe & Save stays the picker's default.
   If Add to Cart is pressed before the shopper has touched the plan picker, the submit is held and the dialog asks
   Subscribe & Save or One-Time Purchase; the choice is set on the picker, then the same form is submitted again, so
   Impact's own add-to-cart flow (drawer, sticky bar, errors) runs unchanged. "Don't ask me again" stores the choice
   (localStorage lp-plan-ask = off, lp-plan-pref = subscription | onetime) and applies it as the default on later visits. */
(() => {
  const initPlanConfirm = () => {
    const dialog = document.querySelector('[data-lp-planq]');
    // Looked up each time: Impact can re-render the buy box (and the picker in it) on a variant change.
    const pickerNow = () => document.querySelector('.shopify-section--main-product skio-plan-picker');
    if (!dialog || !pickerNow() || dialog.dataset.lpReady) return;
    dialog.dataset.lpReady = '1';
    const ASK = 'lp-plan-ask', PREF = 'lp-plan-pref', TEST = 'lp-planq-test';
    const read = (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } };
    const write = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };
    const strings = {};
    (dialog.querySelector('[data-lp-planq-strings]')?.content.querySelectorAll('[data-key]') || []).forEach((el) => { strings[el.dataset.key] = el.textContent.trim(); });
    const formOf = () => pickerNow()?.querySelector('input[name="selling_plan"]')?.form || document.getElementById(dialog.dataset.form);
    const groups = () => pickerNow()?.availableSellingPlanGroups || [];
    const canChoose = () => {
      const picker = pickerNow();
      if (!picker) return false;
      const variant = picker.selectedVariant;
      return groups().length > 0 && !(picker.product && picker.product.requires_selling_plan) && variant && (variant.selling_plan_allocations || []).length > 0;
    };
    let chosen = false, touched = false, bypass = false, pendingSubmitter = null, lastGroup = null;
    document.addEventListener('lp:plan-chosen', () => { chosen = true; touched = true; });

    // Measurement (D-218): Clarity events for each step, read per tag lp_planq. Clarity starts on the first touch, so a call
    // made before it is there waits once for it. Where the snippet sets data-lp-planq-test (US), half of the shoppers who
    // would be asked are not: the submit goes on with the picker's default, Subscribe & Save. The half is kept per browser.
    const track = (...args) => {
      if (window.clarity) window.clarity(...args);
      else setTimeout(() => window.clarity?.(...args), 2500);
    };
    const testGroup = () => {
      if (!('lpPlanqTest' in dialog.dataset)) return 'ask';
      let group = read(TEST);
      if (group !== 'ask' && group !== 'skip') { group = Math.random() < 0.5 ? 'ask' : 'skip'; write(TEST, group); }
      return group;
    };
    document.addEventListener('variant:add', (event) => { if (event.target === formOf()) track('event', 'lp_atc_added'); });

    // Remember the last subscription group, so choosing Subscribe & Save after One-Time restores the same frequency.
    document.addEventListener('skio::update-selling-plan', () => {
      const picker = pickerNow();
      if (!picker) return;
      if (picker.selectedSellingPlanGroup) lastGroup = picker.selectedSellingPlanGroup;
      if (touched && read(ASK) === 'off') write(PREF, picker.selectedSellingPlan ? 'subscription' : 'onetime');
    });
    // Any real click or key press inside the picker is the shopper's own choice: no question at Add to Cart.
    const markChosen = (event) => {
      if (event.isTrusted && event.target instanceof Element && event.target.closest('.shopify-section--main-product skio-plan-picker')) { chosen = true; touched = true; }
    };
    document.addEventListener('click', markChosen, true);
    document.addEventListener('keydown', markChosen, true);

    // Returning shopper who ticked "Don't ask me again" and chose One-Time: start on One-Time Purchase.
    if (read(ASK) === 'off' && read(PREF) === 'onetime') {
      let applied = false;
      const applyOneTime = () => {
        const picker = pickerNow();
        if (applied || touched || !canChoose() || !picker.selectedSellingPlan) return;
        applied = true;
        picker.selectSellingPlanGroup(null);
      };
      document.addEventListener('skio::update-selling-plan', applyOneTime);
      customElements.whenDefined('skio-plan-picker').then(() => pickerNow()?.updateComplete).then(applyOneTime);
    }

    const fill = () => {
      const picker = pickerNow();
      const current = groups();
      const group = picker.selectedSellingPlanGroup || (lastGroup && current.find((g) => g.id === lastGroup.id)) || current[0];
      const plan = group && (group.selected_selling_plan || (group.selling_plans || [])[0]);
      const variant = picker.selectedVariant;
      const money = (cents) => (typeof picker.money === 'function' ? picker.money(cents) : '');
      const subPrice = plan && typeof picker.price === 'function' ? picker.price(plan) : '';
      const oneTime = money(variant.price);
      const percent = plan && typeof picker.discount === 'function' ? Math.round(picker.discount(plan).percent || 0) : 0;
      const options = picker.options || {};
      const title = (picker.product && picker.product.title) || '';
      // other languages: the chosen size card already shows the size in the shopper's language (snippets/lp-size-name.liquid)
      const card = document.documentElement.lang.startsWith('en') ? null : document.querySelector('.product-info input:checked + label .lp-vcard__name, .product-info label:has(input:checked) .lp-vcard__name');
      const size = card ? card.textContent.trim() : (variant.title || '').replace(/ \/ /g, ' · ');
      dialog.querySelector('[data-lp-planq-item]').textContent = variant.title && variant.title !== 'Default Title' ? `${title} · ${size}` : title;
      if (options.subscription_title) dialog.querySelector('[data-lp-planq-sub-title]').textContent = options.subscription_title;
      if (options.onetime_title) dialog.querySelector('[data-lp-planq-one-title]').textContent = options.onetime_title;
      dialog.querySelector('[data-lp-planq-sub-price]').textContent = subPrice;
      dialog.querySelector('[data-lp-planq-sub-was]').textContent = percent > 0 ? oneTime : '';
      dialog.querySelector('[data-lp-planq-one-price]').textContent = oneTime;
      const save = dialog.querySelector('[data-lp-planq-save]');
      save.hidden = !(percent > 0);
      save.textContent = (strings.save || 'Save [percent]%').replace('[percent]', percent);
      const weeks = plan && options.lp_weeks ? plan.name.match(/^(\d+) weeks?$/i) : null;
      const frequency = weeks ? options.lp_weeks.replace('[count]', weeks[1]) : (plan ? plan.name.toLowerCase() : '');
      dialog.querySelector('[data-lp-planq-sub-detail]').textContent = (strings.every || '').replace('[frequency]', frequency);
      return group;
    };

    let subGroup = null, returnFocus = null;
    const open = () => {
      subGroup = fill();
      dialog.querySelector('[data-lp-planq-never]').checked = false;
      dialog.querySelectorAll('[data-lp-planq-choice]').forEach((b) => b.removeAttribute('aria-busy'));
      returnFocus = document.activeElement;
      dialog.showModal();
      // Focus the question, not an option, so neither answer is pre-selected for keyboard and screen reader users.
      dialog.querySelector('#lp-planq-title').focus({ preventScroll: true });
    };
    const close = () => {
      if (dialog.open) dialog.close();
      if (returnFocus && typeof returnFocus.focus === 'function') returnFocus.focus({ preventScroll: true });
    };

    document.addEventListener('submit', (event) => {
      const form = formOf();
      if (bypass || !form || event.target !== form) return;
      track('event', 'lp_atc_press');
      if (chosen || read(ASK) === 'off' || !canChoose()) return;
      const group = testGroup();
      track('set', 'lp_planq', group);
      if (group === 'skip') { track('event', 'lp_planq_skip'); return; }
      // Hold this submit before Impact's product-form handler sees it.
      event.preventDefault();
      event.stopImmediatePropagation();
      pendingSubmitter = event.submitter || null;
      open();
      track('event', 'lp_planq_shown');
    }, true);

    dialog.addEventListener('click', async (event) => {
      // A click on the backdrop lands on the dialog itself, outside its box; a click on the card's padding does not close it.
      const box = dialog.getBoundingClientRect();
      const outside = event.target === dialog && (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom);
      if (outside || event.target.closest('[data-lp-planq-close]')) { track('event', 'lp_planq_close'); close(); return; }
      const button = event.target.closest('[data-lp-planq-choice]');
      if (!button || button.getAttribute('aria-busy') === 'true') return;
      button.setAttribute('aria-busy', 'true');
      const kind = button.dataset.lpPlanqChoice;
      track('event', kind === 'subscription' ? 'lp_planq_sub' : 'lp_planq_once');
      const picker = pickerNow();
      if (!picker) { close(); return; }
      if (kind === 'subscription') {
        if (!picker.selectedSellingPlan && subGroup) picker.selectSellingPlanGroup(subGroup);
      } else if (picker.selectedSellingPlan) {
        picker.selectSellingPlanGroup(null);
      }
      await picker.updateComplete;
      if (typeof picker.updateForm === 'function') picker.updateForm();
      chosen = true;
      if (dialog.querySelector('[data-lp-planq-never]').checked) { write(ASK, 'off'); write(PREF, kind); }
      close();
      const form = formOf();
      if (!form) return;
      bypass = true;
      try {
        if (pendingSubmitter && pendingSubmitter.form === form) form.requestSubmit(pendingSubmitter);
        else form.requestSubmit();
      } finally {
        bypass = false;
        pendingSubmitter = null;
      }
    });
    dialog.addEventListener('cancel', () => { pendingSubmitter = null; track('event', 'lp_planq_close'); });
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initPlanConfirm, { once: true });
  else initPlanConfirm();
  document.addEventListener('shopify:section:load', initPlanConfirm);
})();

/* Remove confirm (snippets/lp-remove-confirm.liquid, D-191): the bin of a cart line asks first. Delegated, because the drawer
   re-renders its lines. Remove then clicks the same link again, so Impact's line-item-quantity does the cart update. */
(() => {
  let link = null, bypass = false, home = null, kept = null;
  // Kept after the first find: a cart refresh replaces everything in the drawer, an open question included
  const confirmDialog = () => (kept = kept || document.querySelector('[data-lp-rmv]'));
  const isOpen = (dialog) => !!dialog && dialog.isConnected && dialog.open;
  document.addEventListener('click', (event) => {
    const bin = event.target.closest('.lp-cline__remove');
    const dialog = confirmDialog();
    if (bin && !bypass && dialog && typeof dialog.showModal === 'function') {
      event.preventDefault();
      event.stopPropagation();
      link = bin;
      const title = bin.closest('.lp-cline').querySelector('.lp-cline__title');
      const name = dialog.querySelector('[data-lp-rmv-name]');
      if (name && title) name.textContent = '\u201C' + title.textContent.trim() + '\u201D';
      // The drawer's focus trap swallows taps outside the drawer, so the dialog lives inside it while it is open
      const cart = bin.closest('cart-drawer');
      if (!home) home = dialog.parentNode;
      if (!dialog.isConnected) dialog.removeAttribute('open');
      (cart || home).appendChild(dialog);
      if (!dialog.open) dialog.showModal();
      dialog.querySelector('[data-lp-rmv-cancel]').focus({ preventScroll: true });
      return;
    }
    if (!isOpen(dialog)) return;
    // A click whose target is the dialog itself is on the backdrop or the card's padding: only the backdrop closes it
    const r = dialog.getBoundingClientRect();
    const outside = event.target === dialog && (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom);
    if (outside || event.target.closest('[data-lp-rmv-cancel]')) { dialog.close(); return; }
    if (event.target.closest('[data-lp-rmv-go]')) {
      const key = link && link.getAttribute('href');
      dialog.close();
      // The drawer may have re-rendered while the question was open
      const target = link && link.isConnected ? link : [...document.querySelectorAll('cart-drawer .lp-cline__remove')].find((a) => a.getAttribute('href') === key);
      if (target) { bypass = true; target.click(); bypass = false; }
    }
  }, true);
  document.addEventListener('close', (event) => {
    if (event.target.matches && event.target.matches('[data-lp-rmv]') && home) home.appendChild(event.target);
  }, true);
  // Escape closes the question only, not the drawer behind it
  window.addEventListener('keydown', (event) => {
    const dialog = confirmDialog();
    if (event.key === 'Escape' && isOpen(dialog)) { event.preventDefault(); event.stopImmediatePropagation(); dialog.close(); }
  }, true);
})();

/* Quantity stepper (snippets/lp-qty-stepper.liquid, cart drawer and cart page): +/- update the theme's quantity input and fire 'change', so Impact's line-item-quantity does the cart update. Delegated, because the drawer and the cart page re-render their lines. */
(() => {
  document.addEventListener('click', (event) => {
    const button = event.target.closest('.lp-qty__btn');
    if (!button || button.disabled) return;
    const input = button.parentElement.querySelector('.lp-qty__input');
    if (!input) return;
    const step = parseInt(input.step, 10) || 1;
    const min = parseInt(input.min, 10) || 1;
    const max = input.max ? parseInt(input.max, 10) : Infinity;
    const current = parseInt(input.value, 10) || min;
    const next = Math.min(max, Math.max(min, current + (button.classList.contains('lp-qty__btn--plus') ? step : -step)));
    if (next === current) return;
    input.value = next;
    input.dispatchEvent(new Event('input', { bubbles: true }));
    input.dispatchEvent(new Event('change', { bubbles: true }));
  });
  document.addEventListener('keydown', (event) => {
    if ((event.key === 'Enter' || event.key === ' ') && event.target.matches('.share-cart-link')) {
      event.preventDefault();
      event.target.click();
    }
  });
})();

/* Free-delivery component in the cart drawer.
   - Re-checks the state with Shopify.currency.rate (same rule as the theme's free-shipping bar), so it is right in every currency.
   - When the drawer re-renders, the bar animates from the previous fill to the new one.
   - Crossing the threshold: the bar fills to 100%, then the card crossfades to "Free Delivery Unlocked" and the HyperFrames truck clip plays.
   - Opening a cart that is already free: the clip plays once per visit; otherwise its final frame (the poster) is the static icon.
   - Reduced motion: no fill animation, no clip. */
(() => {
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const KEY = 'lp-fd-played';
  let last = null; // { progress, free }
  let pendingPlay = false;
  const sessionPlayed = () => { try { return sessionStorage.getItem(KEY) === '1'; } catch (e) { return false; } };
  const markPlayed = () => { try { sessionStorage.setItem(KEY, '1'); } catch (e) {} };
  const money = (cents) => {
    try { return new Intl.NumberFormat(Shopify.locale, { style: 'currency', currency: Shopify.currency.active }).format(cents / 100); }
    catch (e) { return (cents / 100).toFixed(2); }
  };
  const drawerOpen = () => document.getElementById('cart-drawer')?.hasAttribute('open');
  const play = (el) => {
    const video = el.querySelector('.lp-ship__video');
    if (!video || reduce) return;
    markPlayed();
    try { video.currentTime = 0; } catch (e) {}
    video.play().catch(() => {});
  };

  const sync = (el) => {
    const rate = (window.Shopify && Shopify.currency && Number(Shopify.currency.rate)) || 1;
    const threshold = Math.round(parseFloat(el.dataset.threshold) * rate);
    const total = parseFloat(el.dataset.total) || 0;
    const progress = threshold > 0 ? Math.min(1, Math.max(0, total / threshold)) : 1;
    const free = total >= threshold;
    const remaining = el.querySelector('[data-lp-ship-remaining]');
    const remainingText = money(Math.max(0, threshold - total));
    // While the bar fills on the way to free, keep the last amount so it never reads "0.00 away"
    if (remaining) remaining.textContent = (last && !last.free && free && last.remainingText) ? last.remainingText : remainingText;
    const row = document.querySelector('#cart-drawer [data-lp-ship-row]');
    const fill = el.querySelector('.lp-ship__fill');

    const crossing = last && !last.free && free;
    const moved = last && Math.abs(last.progress - progress) > 0.001;

    if (crossing && !reduce) {
      // Hold the old look, fill the bar, then reveal the unlocked state
      el.classList.remove('is-free');
      el.style.setProperty('--lp-ship-progress', progress);
      const anim = fill.animate([{ transform: `scaleX(${last.progress})` }, { transform: 'scaleX(1)' }], { duration: 650, easing: 'cubic-bezier(.22,1,.36,1)' });
      anim.onfinish = () => {
        el.classList.add('is-free');
        if (row && row.hidden) { row.hidden = false; row.classList.add('is-entering'); }
        drawerOpen() ? play(el) : (pendingPlay = true);
      };
    } else {
      el.classList.toggle('is-free', free);
      el.style.setProperty('--lp-ship-progress', progress);
      if (moved && !reduce) fill.animate([{ transform: `scaleX(${last.progress})` }, { transform: `scaleX(${progress})` }], { duration: 600, easing: 'cubic-bezier(.22,1,.36,1)' });
      if (row) {
        if (row.hidden === free && free && last && !last.free) row.classList.add('is-entering');
        row.hidden = !free;
      }
      if (free && !last && !sessionPlayed()) drawerOpen() ? play(el) : (pendingPlay = true);
    }
    last = { progress, free, remainingText: free ? (last && last.remainingText) : remainingText };
  };

  const scan = () => {
    const el = document.querySelector('#cart-drawer [data-lp-ship]');
    if (!el) { const row = document.querySelector('#cart-drawer [data-lp-ship-row]'); if (row) row.hidden = true; last = last && { progress: 0, free: false }; return; }
    if (el.dataset.lpShipSynced) return;
    el.dataset.lpShipSynced = '1';
    sync(el);
  };

  const start = () => {
    const drawer = document.getElementById('cart-drawer');
    if (!drawer) return;
    new MutationObserver((records) => {
      if (records.some((r) => r.type === 'childList')) scan();
      if (records.some((r) => r.type === 'attributes') && drawer.hasAttribute('open') && pendingPlay) {
        pendingPlay = false;
        const el = drawer.querySelector('[data-lp-ship]');
        if (el && el.classList.contains('is-free')) setTimeout(() => play(el), 300);
      }
    }).observe(drawer, { childList: true, subtree: true, attributes: true, attributeFilter: ['open'] });
    scan();
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();

/* Cart drawer "You're saving" row (D-166): Liquid renders it only when there is a saving. It eases in when a saving
   appears, not on every refresh: Impact swaps the drawer footer in one replaceChildren, so one observer sees the change. */
(function () {
  const start = () => {
    const drawer = document.getElementById('cart-drawer');
    if (!drawer) return;
    let had = !!drawer.querySelector('[data-lp-save-row]');
    new MutationObserver(() => {
      const row = drawer.querySelector('[data-lp-save-row]');
      if (row && !had) row.classList.add('is-entering');
      had = !!row;
    }).observe(drawer, { childList: true, subtree: true });
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();

/* What's in the Box (snippets/lp-box-list.liquid): a row opens its photo in the list's dialog.
   One delegated listener, so it keeps working after the buy box re-renders on a variant change. */
(function () {
  const show = (root, index) => {
    const rows = [...root.querySelectorAll('[data-lp-box-open]')];
    const dialog = root.querySelector('[data-lp-box-dialog]');
    if (!rows.length || !dialog) return;
    const i = (index + rows.length) % rows.length, row = rows[i];
    const img = dialog.querySelector('[data-lp-box-img]'), count = dialog.querySelector('[data-lp-box-count]');
    img.removeAttribute('srcset');
    img.sizes = '(min-width: 600px) 544px, 100vw';
    img.srcset = row.dataset.srcset;
    img.src = row.dataset.src;
    img.alt = row.dataset.label;
    if (Number(row.dataset.ratio) > 0) img.height = Math.round(800 / Number(row.dataset.ratio));
    dialog.querySelector('[data-lp-box-caption]').textContent = row.dataset.label;
    if (count) count.textContent = (i + 1) + ' / ' + rows.length;
    dialog.dataset.index = i;
    if (!dialog.open) dialog.showModal();
  };
  document.addEventListener('click', (event) => {
    const open = event.target.closest('[data-lp-box-open]');
    if (open) {
      const root = open.closest('[data-lp-box]');
      return show(root, [...root.querySelectorAll('[data-lp-box-open]')].indexOf(open));
    }
    const dialog = event.target.closest('[data-lp-box-dialog]');
    if (!dialog) return;
    const nav = event.target.closest('[data-lp-box-nav]');
    if (nav) return show(dialog.closest('[data-lp-box]'), Number(dialog.dataset.index) + Number(nav.dataset.lpBoxNav));
    if (event.target.closest('[data-lp-box-close]')) dialog.close();
  });
  document.addEventListener('keydown', (event) => {
    if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
    const dialog = document.querySelector('[data-lp-box-dialog][open]');
    if (!dialog || !dialog.querySelector('[data-lp-box-nav]')) return;
    event.preventDefault();
    show(dialog.closest('[data-lp-box]'), Number(dialog.dataset.index) + (event.key === 'ArrowRight' ? 1 : -1));
  });
})();

/* Rating row under the product title: one link to the reviews (Letisha 2026-12-01). Runs before Stamped's own badge click,
   scrolls to the reviews section without writing #anchor into the address, and moves focus there for keyboard users. */
(() => {
  const link = document.querySelector('[data-lp-reviews-link]');
  if (!link) return;
  // Stamped rounds the same average two ways (badge 4.85 -> 4.9, widget 4.8). One number everywhere: one decimal rounded
  // down, the widget's own figure once it is there, before that the average from the product metafield (D-117).
  const widget = document.getElementById('stamped-main-widget');
  const average = () => {
    const caption = link.querySelector('.stamped-badge-caption');
    if (!caption) return;
    const live = widget && widget.querySelector('[class*="stamped-summary-text"][data-rating]');
    const value = live ? Number(live.dataset.rating).toFixed(1) : link.dataset.lpAvg || (Math.floor(Number(caption.dataset.rating) * 10) / 10).toFixed(1);
    if (caption.dataset.lpAvg !== value) caption.dataset.lpAvg = value;
  };
  [link, widget].filter(Boolean).forEach((el) => new MutationObserver(average).observe(el, { childList: true, subtree: true }));
  average();
  link.addEventListener('click', (event) => {
    const section = document.getElementById('stamped-main-widget')?.closest('.shopify-section');
    if (!section) return;
    event.preventDefault();
    event.stopPropagation();
    // Land with the section heading just under the sticky header (scroll-margin-top holds its height). Images above
    // can still load during a smooth scroll and push the reviews down, so the end position is checked once more.
    const mark = section.querySelector('h2, .h2, h3') || section;
    const goal = () => mark.getBoundingClientRect().top + window.scrollY - parseFloat(getComputedStyle(section).scrollMarginTop || 0);
    const smooth = !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    window.scrollTo({ top: goal(), behavior: smooth ? 'smooth' : 'auto' });
    const settle = () => { if (Math.abs(goal() - window.scrollY) > 8) window.scrollTo({ top: goal(), behavior: 'auto' }); };
    if (smooth && 'onscrollend' in window) window.addEventListener('scrollend', settle, { once: true });
    else setTimeout(settle, smooth ? 900 : 100);
    if (!section.hasAttribute('tabindex')) section.setAttribute('tabindex', '-1');
    section.focus({ preventScroll: true });
  }, true);
})();

/* Home product cards and the [reviews] numbers follow the live Stamped badge, as Shop All and the product page do (D-092).
   Each card holds a hidden badge; Stamped fills it after the first view. */
(() => {
  const cards = [...document.querySelectorAll('.lp-pt__card .stamped-product-reviews-badge')];
  if (!cards.length) return;
  const apply = (badge) => {
    const caption = badge.querySelector('.stamped-badge-caption[data-reviews]');
    const row = badge.parentElement.querySelector('[data-lp-rating]');
    if (!caption || !row) return;
    const count = Number(caption.dataset.reviews) || 0;
    row.hidden = count === 0;
    if (count > 0) {
      row.querySelector('[data-lp-rating-value]').textContent = row.dataset.lpAvg || (Math.floor(Number(caption.dataset.rating) * 10) / 10).toFixed(1);
      row.querySelector('[data-lp-rating-count]').textContent = count === 1 ? row.dataset.one : row.dataset.many.replace('[n]', count.toLocaleString(document.documentElement.lang || 'en'));
    }
    const shown = Math.floor(count / 10) * 10;
    if (badge.dataset.productSku !== 'laminine' || !shown) return;
    document.querySelectorAll('[data-lp-reviews]').forEach((el) => {
      const text = shown.toLocaleString(document.documentElement.lang || 'en');
      if (el.dataset.lpCount) { el.dataset.lpCount = shown; el.dataset.lpLive = text; }
      el.textContent = text;
    });
  };
  const observer = new MutationObserver((changes) => new Set(changes.map((change) => change.target.closest('.stamped-product-reviews-badge')).filter(Boolean)).forEach(apply));
  cards.forEach((badge) => { observer.observe(badge, { childList: true, subtree: true }); apply(badge); });
})();

/* The Exigo storefront script adds ?ref=<webalias> to every link (D-092, D-103). The referral is kept where it means something:
   this store, the other LifePharm stores and the IBO back office. It comes off email, phone and outside links (social, help
   centre, share buttons), and a ref placed after a # moves in front of it, where the page can read it. Which webalias is
   written stays the Exigo script's choice. */
(() => {
  const keep = (host) => host === location.hostname || /^(shop|uk|europe|news)\.lifepharm\.com$/.test(host) || /(^|\.)mylifepharm(office)?\.com$/.test(host);
  const strip = (href) => href.replace(/([?&])(?:ref=[^&#]*(?:&|$))+/gi, '$1').replace(/[?&]+(?=#|$)/, '');
  const clean = (link) => {
    const href = link.getAttribute('href') || '';
    if (!/ref=/i.test(href)) return;
    let tidy = href;
    if (/^(mailto|tel|sms):/i.test(href)) tidy = strip(href);
    else {
      let url;
      try { url = new URL(href, location.href); } catch (e) { return; }
      if (!/^https?:$/.test(url.protocol)) return;
      const hashRef = href.match(/#[^#]*?[?&](ref=[^&#]*)/i);
      // /cart needs no referrer: it is already in the cart
      if (!keep(url.hostname) || (url.hostname === location.hostname && /\/cart\/?$/.test(url.pathname))) tidy = strip(href);
      else if (hashRef) {
        const [base, hash] = [href.slice(0, href.indexOf('#')), href.slice(href.indexOf('#'))];
        tidy = base + (base.includes('?') ? '&' : '?') + hashRef[1] + strip(hash);
      }
    }
    if (tidy !== href) link.setAttribute('href', tidy);
  };
  const all = (root) => root.querySelectorAll && root.querySelectorAll('a[href]').forEach(clean);
  all(document);
  new MutationObserver((changes) => changes.forEach((change) => {
    if (change.type === 'attributes') { if (change.target.matches?.('a[href]')) clean(change.target); }
    else change.addedNodes.forEach((node) => { if (node.nodeType === 1) { if (node.matches('a[href]')) clean(node); all(node); } });
  })).observe(document.documentElement, { subtree: true, childList: true, attributes: true, attributeFilter: ['href'] });
})();

/* Quick add: the confirmation replaces the form that held the focus, so the focus moves to the drawer's close button. */
document.addEventListener('variant:add', (event) => {
  const drawer = event.target.closest?.('quick-buy-drawer');
  if (!drawer) return;
  setTimeout(() => [...drawer.shadowRoot.querySelectorAll('[part~="close-button"], [part~="outside-close-button"]')].find((button) => button.getClientRects().length)?.focus({ preventScroll: true }), 600);
}, true);

/* Light dismiss for <dialog closedby="any"> where the attribute is not supported (Safari). Press and release must both be
   outside the box, so selecting text past the edge does not close it. */
if (!('closedBy' in HTMLDialogElement.prototype)) {
  const outside = (event, dialog) => {
    const box = dialog.getBoundingClientRect();
    return event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom;
  };
  let pressed = null;
  document.addEventListener('pointerdown', (event) => {
    const dialog = event.target.closest?.('dialog[closedby="any"][open]');
    pressed = dialog && outside(event, dialog) ? dialog : null;
  });
  document.addEventListener('pointerup', (event) => {
    if (pressed && pressed.open && outside(event, pressed)) pressed.close();
    pressed = null;
  });
}

/* Rows that scroll sideways are reachable by keyboard: a focusable row only while it really overflows and holds nothing focusable. */
(() => {
  const rows = [...document.querySelectorAll('.lp-hh__chips, .lp-press__list, .lp-steps__list, .lp-ideal__list, media-carousel')];
  if (!rows.length || !('ResizeObserver' in window)) return;
  const observer = new ResizeObserver((entries) => entries.forEach(({ target }) => {
    const scrolls = target.scrollWidth > target.clientWidth + 1;
    if (scrolls && !target.querySelector('a[href], button, input, [tabindex="0"]')) { target.tabIndex = 0; target.dataset.lpScrolls = ''; }
    else if ('lpScrolls' in target.dataset) { target.removeAttribute('tabindex'); delete target.dataset.lpScrolls; }
  }));
  rows.forEach((row) => observer.observe(row));
})();

/* Store suggestion (D-118). Asks Shopify which country the visitor is in (browsing_context_suggestions.json, the store's
   own GeoIP, once per session) and, when another LifePharm store sells to that country, offers it once in a card at the
   bottom. Never redirects: GeoIP is not perfect and some IBOs order for someone abroad. The answer, go or stay, is kept 30
   days. It waits for the cookie banner and any open dialog, and for a quiet moment after the page has loaded. The link is
   the same page on that store (the hreflang twin in <head>) or its home page, and keeps ?ref= and utm_* so the referral and
   the campaign survive the switch. On a draft or preview theme, ?lp_region_test=DE fakes the country. */
(() => {
  const card = document.querySelector('[data-lp-region]');
  if (!card || /bot|crawl|spider|slurp|lighthouse|headless|pagespeed/i.test(navigator.userAgent)) return;
  const CHOICE = 'lp-region-choice', SEEN = 'lp-region-country';
  const params = new URLSearchParams(location.search);
  const draft = window.Shopify?.theme?.role && window.Shopify.theme.role !== 'main';
  const test = draft ? (params.get('lp_region_test') || '').toUpperCase() : '';
  const choice = () => { try { const v = JSON.parse(localStorage.getItem(CHOICE) || 'null'); return v && v.until > Date.now() ? v.choice : null; } catch (e) { return null; } };
  const remember = (value) => { try { localStorage.setItem(CHOICE, JSON.stringify({ choice: value, until: Date.now() + 30 * 864e5 })); } catch (e) {} };
  if (!test && choice()) return;
  let map, copy;
  try { map = JSON.parse(card.querySelector('[data-lp-region-map]').textContent); copy = JSON.parse(card.dataset.copy); } catch (e) { return; }
  const here = card.dataset.here;
  const track = (action, detail) => {
    const data = { action, ...detail, store: here };
    try { window.Shopify?.analytics?.publish?.('lp_region_prompt', data); } catch (e) {}
    try { (window.dataLayer = window.dataLayer || []).push({ event: 'lp_region_prompt', ...data }); } catch (e) {}
  };

  const detect = async () => {
    if (test) return test;
    try { const seen = sessionStorage.getItem(SEEN); if (seen !== null) return seen; } catch (e) {}
    let code = '';
    try {
      const root = window.Shopify?.routes?.root || '/';
      const res = await fetch(`${root}browsing_context_suggestions.json?country[enabled]=true`, { headers: { Accept: 'application/json' }, credentials: 'same-origin' });
      if (res.ok) code = String((await res.json())?.detected_values?.country?.handle || '').toUpperCase();
    } catch (e) { return ''; }
    try { sessionStorage.setItem(SEEN, code); } catch (e) {}
    return code;
  };

  // Something else already holds the visitor's attention (an open dialog, drawer or sign-up popup) or the bottom of the screen (cookie banner)
  const shown = (el) => {
    const box = el.getBoundingClientRect(), style = getComputedStyle(el);
    return box.height > 0 && box.width > 0 && style.visibility !== 'hidden' && style.display !== 'none' && +style.opacity !== 0;
  };
  const busy = () => !!document.querySelector('dialog[open]')
    || [...document.querySelectorAll('[aria-modal="true"], [role="dialog"]')].some((el) => shown(el) && el.getBoundingClientRect().top < innerHeight)
    || [...document.querySelectorAll('#shopify-pc__banner, [id^="pandectes"], [class*="pandectes-banner"], .cc-window')].some((el) => shown(el) && el.getBoundingClientRect().bottom > innerHeight * .5);
  const whenFree = (fn, tries = 0) => (busy() && tries < 90 ? setTimeout(() => whenFree(fn, tries + 1), 1000) : fn());
  const idle = (fn) => ('requestIdleCallback' in window ? requestIdleCallback(fn, { timeout: 3000 }) : setTimeout(fn, 1200));

  const name = (code) => { try { return new Intl.DisplayNames([document.documentElement.lang || 'en'], { type: 'region' }).of(code) || code; } catch (e) { return code; } };
  const withThe = (code) => ((copy.the || '').split(' ').includes(code) ? `the ${name(code)}` : name(code));
  const target = (store) => {
    const host = map.stores[store].host;
    const twin = [...document.querySelectorAll('link[rel="alternate"][hreflang]')].find((link) => { try { return new URL(link.href).hostname === host; } catch (e) { return false; } });
    const url = new URL(twin ? twin.href : `https://${host}/`);
    params.forEach((value, key) => { if (/^(ref|utm_[a-z]+)$/i.test(key)) url.searchParams.set(key, value); });
    if (!url.searchParams.has('ref')) {
      const cookie = document.cookie.match(/(?:^|;\s*)refId=([^;]+)/);
      if (cookie) url.searchParams.set('ref', decodeURIComponent(cookie[1]));
    }
    return url.toString();
  };

  const show = (code, store) => {
    const info = map.stores[store];
    const storeName = copy[`store_${store}`] || store;
    const country = withThe(code);
    const home = info.home === code || (store === 'eu' && info.free);
    const offer = home && info.free ? copy[`text_${store}`].replace('[amount]', info.free) : copy.text_any.replace('[store]', storeName).replace('[country]', country);
    card.querySelector('[data-lp-region-title]').textContent = copy.title.replace('[country]', country);
    card.querySelector('[data-lp-region-text]').textContent = `${copy.away.replace('[country]', country)} ${offer}`;
    card.querySelector('[data-lp-region-go-label]').textContent = copy.go.replace('[store]', storeName);
    const flag = card.querySelector('[data-lp-region-flag]');
    flag.src = `https://cdn.shopify.com/static/images/flags/${code.toLowerCase()}.svg`;
    flag.addEventListener('error', () => { flag.closest('.lp-region__flag').hidden = true; }, { once: true });
    const go = card.querySelector('[data-lp-region-go]');
    go.href = target(store);
    go.hreflang = store === 'uk' ? 'en-GB' : 'en';

    const close = (value) => {
      remember(value);
      card.classList.remove('is-in');
      document.documentElement.classList.remove('lp-region-on');
      const done = () => { card.hidden = true; };
      matchMedia('(prefers-reduced-motion: reduce)').matches ? done() : card.addEventListener('transitionend', done, { once: true });
      setTimeout(done, 700);
    };
    go.addEventListener('click', () => { track('accept', { country: code, target: store }); remember('go'); });
    card.querySelector('[data-lp-region-stay]').addEventListener('click', () => { track('dismiss', { country: code, target: store }); close('stay'); });
    card.addEventListener('keydown', (event) => { if (event.key === 'Escape') { track('dismiss', { country: code, target: store }); close('stay'); } });

    card.hidden = false;
    document.documentElement.classList.add('lp-region-on');
    requestAnimationFrame(() => requestAnimationFrame(() => card.classList.add('is-in')));
    const status = document.querySelector('[data-lp-region-status]');
    if (status) status.textContent = `${card.querySelector('[data-lp-region-title]').textContent} ${card.querySelector('[data-lp-region-text]').textContent}`;
    track('shown', { country: code, target: store });
  };

  const start = async () => {
    const code = await detect();
    const store = code && map.countries[code];
    if (!store || store === here || !map.stores[store]) return;
    // On a phone the card covers the lower half of the hero, so it waits until the visitor starts to scroll (or 6 s)
    const phone = !test && matchMedia('(max-width: 699px)').matches && scrollY < 40;
    const go = () => whenFree(() => idle(() => show(code, store)));
    if (!phone) return go();
    let fired = false;
    const once = () => { if (fired) return; fired = true; removeEventListener('scroll', once); go(); };
    addEventListener('scroll', once, { passive: true });
    setTimeout(once, 6000);
  };
  const begin = () => setTimeout(start, test ? 300 : 1800);
  if (document.readyState === 'complete') begin(); else addEventListener('load', begin, { once: true });
})();

/* Voltage confirmation (snippets/lp-voltage-confirm.liquid, D-140). The tick is a native required checkbox in the product
   form, so the browser holds every submit of that form (main button, sticky bar, quick buy) until it is ticked. Here the
   browser's bubble is replaced with the card's own message, the card is brought into view (the sticky bar can be pressed
   far below it), and "Switch to 220V" selects that variant. Impact re-renders the card on a variant change, so all
   listeners sit on the document. */
(() => {
  if (window.__lpVoltReady) return;
  window.__lpVoltReady = true;
  const reduceMotion = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let focusAfterSwitch = null;

  const setInvalid = (card, invalid) => {
    const input = card.querySelector('[data-lp-volt-check]');
    const error = card.querySelector('[data-lp-volt-error]');
    card.classList.toggle('is-invalid', invalid);
    if (input) { if (invalid) input.setAttribute('aria-invalid', 'true'); else input.removeAttribute('aria-invalid'); }
    if (error) error.textContent = invalid ? error.dataset.message : '';
  };

  document.addEventListener('invalid', (event) => {
    const input = event.target;
    if (!(input instanceof HTMLInputElement) || !input.matches('[data-lp-volt-check]')) return;
    const card = input.closest('[data-lp-volt]');
    if (!card) return;
    event.preventDefault();
    // Re-announce on a second press: clear first, then write the message again.
    setInvalid(card, false);
    requestAnimationFrame(() => {
      setInvalid(card, true);
      const box = card.getBoundingClientRect();
      const sticky = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--lp-sticky-h')) || 0;
      if (box.top < 80 || box.bottom > window.innerHeight - sticky) card.scrollIntoView({ block: 'center', behavior: reduceMotion() ? 'auto' : 'smooth' });
      input.focus({ preventScroll: true });
    });
  }, true);

  document.addEventListener('change', (event) => {
    const input = event.target;
    if (!(input instanceof HTMLInputElement) || !input.matches('[data-lp-volt-check]')) return;
    const card = input.closest('[data-lp-volt]');
    if (card && input.checked) setInvalid(card, false);
  });

  document.addEventListener('click', (event) => {
    const button = event.target instanceof Element && event.target.closest('[data-lp-volt-switch]');
    if (!button) return;
    const card = button.closest('[data-lp-volt]');
    const formId = card && card.dataset.form;
    const form = formId && document.getElementById(formId);
    if (!form) return;
    // The variant picker's inputs belong to the form through form="…", or sit inside it.
    const radios = [...document.querySelectorAll(`input[type="radio"][form="${CSS.escape(formId)}"]`), ...form.querySelectorAll('input[type="radio"]')];
    const radio = radios.find((r) => r.value === button.dataset.lpVoltSwitch);
    if (radio) {
      if (radio.checked) return;
      focusAfterSwitch = formId;
      radio.click();
      return;
    }
    // A dropdown picker: choose the option by its label.
    const select = [...document.querySelectorAll(`select[form="${CSS.escape(formId)}"]`), ...form.querySelectorAll('select')]
      .find((s) => [...s.options].some((o) => o.value === button.dataset.lpVoltSwitch || o.textContent.trim() === button.dataset.lpVoltName));
    if (!select) return;
    const option = [...select.options].find((o) => o.value === button.dataset.lpVoltSwitch || o.textContent.trim() === button.dataset.lpVoltName);
    focusAfterSwitch = formId;
    select.value = option.value;
    select.dispatchEvent(new Event('change', { bubbles: true }));
  });

  // After the switch the card is re-rendered for the new voltage: put focus on its tick, ready to confirm.
  document.addEventListener('variant:change', (event) => {
    // Impact's detail.formId is form.id, which the form's own <input name="id"> shadows: read the attribute instead.
    const target = event.target instanceof Element ? event.target : null;
    if (!focusAfterSwitch || !target || target.getAttribute('id') !== focusAfterSwitch) return;
    const formId = focusAfterSwitch;
    focusAfterSwitch = null;
    requestAnimationFrame(() => {
      const card = document.querySelector(`[data-lp-volt][data-form="${CSS.escape(formId)}"]`);
      const input = card && card.querySelector('[data-lp-volt-check]');
      if (input) input.focus({ preventScroll: true });
    });
  });
})();

/* "Pairs Well With" follows the cart (D-160). Shopify leaves products that are already in the cart out of the complementary
   list, and the theme loads that list once, so a product taken out of the cart came back only after a page reload. When the
   cart changes, ask for the list again and slide the missing products in. Nothing is taken away here: a row can hold the open
   quick-add drawer. If every product was in the cart, the theme removed the whole element, so it is kept and put back. */
(() => {
  const selector = '.product-info__block-item[data-block-type="associated-products"] > product-recommendations[intent="complementary"]';
  const blocks = [...document.querySelectorAll(selector)].map((element) => ({ element, home: element.parentElement }));
  if (!blocks.length) return;
  const still = window.matchMedia('(prefers-reduced-motion: reduce)');
  const rowsOf = (root) => [...root.querySelectorAll('.horizontal-product-list > .horizontal-product[data-product-handle]')];
  const handleOf = (row) => row.dataset.productHandle;
  let request = null;

  /* Load the pictures first, so a product does not slide in with an empty space; never wait longer than 800ms. */
  const pictures = (rows) => Promise.race([
    Promise.all(rows.flatMap((row) => [...row.querySelectorAll('img.horizontal-product__image')]).map((img) => {
      const copy = new Image();
      copy.sizes = img.sizes; copy.srcset = img.srcset; copy.src = img.src;
      return copy.decode().catch(() => {});
    })),
    new Promise((resolve) => setTimeout(resolve, 800))
  ]);

  const reveal = (element) => {
    if (still.matches || !element.animate) return;
    const { height, paddingTop, paddingBottom } = getComputedStyle(element);
    element.style.overflow = 'clip';
    const motion = element.animate([
      { height: '0px', paddingTop: '0px', paddingBottom: '0px', opacity: 0 },
      { opacity: 0, offset: .35 },
      { height, paddingTop, paddingBottom, opacity: 1 }
    ], { duration: 450, easing: 'cubic-bezier(.16, 1, .3, 1)' });
    motion.onfinish = motion.oncancel = () => { element.style.overflow = ''; };
  };

  const refresh = async (block, signal) => {
    const { element, home } = block;
    const section = home.closest('.shopify-section');
    if (!section) return;
    const query = new URLSearchParams({ product_id: element.getAttribute('product'), limit: element.getAttribute('limit') || 4, section_id: section.id.replace('shopify-section-', ''), intent: 'complementary' });
    const response = await fetch(`${Shopify.routes.root}recommendations/products?${query}`, { signal, cache: 'no-store' });
    if (!response.ok) return;
    const fresh = new DOMParser().parseFromString(await response.text(), 'text/html').querySelector(selector);
    const wanted = fresh ? rowsOf(fresh) : [];
    const shown = () => (element.isConnected ? rowsOf(element).map(handleOf) : []);
    const missing = wanted.filter((row) => !shown().includes(handleOf(row)));
    if (!missing.length) return;
    await pictures(missing);
    if (signal.aborted) return;

    const list = element.isConnected && element.querySelector('.horizontal-product-list');
    if (!list) {
      element.replaceChildren(...document.importNode(fresh, true).childNodes);
      if (!element.isConnected) home.append(element);
      reveal(element);
      return;
    }
    const order = wanted.map(handleOf);
    missing.forEach((row) => {
      const copy = document.importNode(row, true);
      const next = order.slice(order.indexOf(handleOf(row)) + 1).map((handle) => rowsOf(element).find((other) => handleOf(other) === handle)).find(Boolean);
      list.insertBefore(copy, next || null);
      reveal(copy);
    });
  };

  const update = () => {
    request?.abort();
    request = new AbortController();
    const { signal } = request;
    blocks.forEach((block) => refresh(block, signal).catch(() => {}));
  };
  document.addEventListener('cart:change', update);
  document.addEventListener('cart:refresh', update);
  window.addEventListener('pageshow', (event) => { if (event.persisted) update(); });
})();

/* Stamped answers (D-161). An answer is one quiet row with the LifePharm mark; the text opens under it on request. The mark goes
   only on answers from a LifePharm account, never on one left by anybody else. Agents paste Markdown and Stamped prints it as it
   is (**bold**, \ at the line ends, [text](link)), so LifePharm answers are set again as clean paragraphs. If this script does
   not run, the answers stay open as Stamped draws them. */
(() => {
  const widget = document.getElementById('stamped-main-widget');
  if (!widget) return;
  let count = 0;
  const make = (tag, className, text) => { const el = document.createElement(tag); if (className) el.className = className; if (text) el.textContent = text; return el; };
  const address = /([\w.+-]+@[\w-]+(?:\.[\w-]+)+)|((?:https?:\/\/|www\.)[^\s<>()[\]"']*[^\s<>()[\]"'.,;:!?])/gi;
  const isAddress = (text) => new RegExp(`^(?:${address.source})$`, 'i').test(text);
  const link = (label, target) => {
    const a = make('a', '', label);
    if (target.includes('@') && !/^https?:/i.test(target)) a.href = `mailto:${target}`;
    else { a.href = /^https?:/i.test(target) ? target : `https://${target}`; a.target = '_blank'; a.rel = 'noopener'; }
    return a;
  };
  const withLinks = (text) => {
    const parts = []; let at = 0;
    for (const match of text.matchAll(address)) { parts.push(text.slice(at, match.index), link(match[0], match[0])); at = match.index + match[0].length; }
    return [...parts, text.slice(at)];
  };
  const line = (text) => {
    const parts = []; let at = 0;
    for (const match of text.matchAll(/\*\*(.+?)\*\*|\[([^\]]+)\]\(([^)]*)\)/g)) {
      parts.push(...withLinks(text.slice(at, match.index)));
      if (match[1]) { const strong = make('strong'); strong.append(...withLinks(match[1])); parts.push(strong); }
      else if (!isAddress(match[2]) && /^https?:\/\/[^\s"<>]+$/i.test(match[3])) parts.push(link(match[2], match[3]));
      else parts.push(...withLinks(match[2]));
      at = match.index + match[0].length;
    }
    return [...parts, ...withLinks(text.slice(at))];
  };
  const tidy = (body) => {
    const source = body.cloneNode(true);
    source.querySelectorAll('.stamped-reply-a').forEach((el) => el.remove());
    // A picture, a list or a link with its own words would be lost in plain text: leave such an answer as it is.
    if (source.querySelector('img, video, iframe, ul, ol, table') || (!source.textContent.includes('](') && [...source.querySelectorAll('a')].some((a) => !isAddress(a.textContent.trim())))) return;
    source.querySelectorAll('br').forEach((br) => br.replaceWith('\n'));
    const text = source.textContent.replace(/\\[ \t]*(?=\n|$)/g, '').replace(/[ \t ]+(?=\n|$)/g, '').trim();
    if (!text) return;
    body.replaceChildren(...text.split(/\n{2,}/).map((paragraph) => {
      const p = make('p');
      paragraph.split('\n').forEach((part, index) => p.append(...(index ? [make('br')] : []), ...line(part.trim())));
      return p;
    }));
  };

  const build = (reply) => {
    // Stamped draws two layouts: an answer to a question (byline, .stamped-review-reply-body) and a reply to a review
    // (a nested review: the name in the header title, the text in .stamped-review-content-body). Marked only once rebuilt.
    const nested = reply.querySelector(':scope > [id^="stamped-review-"]');
    const byline = reply.querySelector(':scope > .stamped-review-header-byline') || nested?.querySelector('.stamped-review-header');
    let body = reply.querySelector(':scope > .stamped-review-reply-body') || nested?.querySelector('.stamped-review-content-body');
    if (!byline || !body) return;
    reply.dataset.lpReply = '';
    if (body.tagName === 'P') { const div = make('div', 'stamped-review-reply-body'); div.append(...body.childNodes); body.replaceWith(div); body = div; }
    const author = (byline.querySelector('[data-author]')?.dataset.author || byline.querySelector('.stamped-review-header-title')?.textContent || '').trim();
    const own = /^lifepharm\b/i.test(author);
    const word = reply.closest('.stamped-questions') ? 'Answer' : 'Reply';
    const date = byline.querySelector('.created')?.textContent.trim();
    if (own) tidy(body);

    const button = make('button', 'lp-reply__toggle');
    button.type = 'button';
    const avatar = make('span', `lp-reply__avatar${own ? ' lp-reply__avatar--brand' : ''}`, own ? '' : (author[0] || '').toUpperCase());
    avatar.setAttribute('aria-hidden', 'true');
    const who = make('span', 'lp-reply__who');
    who.append(make('span', 'lp-reply__name', own ? 'LifePharm' : author || word), ' ', make('span', 'lp-reply__date', date || ''));
    const action = make('span', 'lp-reply__action', `Hide ${word}`);
    button.append(avatar, who, ' ', action);

    const panel = make('div', 'lp-reply__panel');
    panel.id = `lp-reply-${++count}`;
    const inner = make('div', 'lp-reply__inner');
    inner.append(body);
    panel.append(inner);
    button.setAttribute('aria-controls', panel.id);
    button.setAttribute('aria-expanded', 'true'); // open by default (owner, 2026-12-31); the row still closes it
    const original = nested || byline;
    original.hidden = true;
    original.before(button, panel);
  };
  // Listened for on the widget: Stamped writes its list again from HTML, and a listener on the button itself would be lost.
  widget.addEventListener('click', (event) => {
    const button = event.target.closest('.lp-reply__toggle');
    if (!button) return;
    const open = button.getAttribute('aria-expanded') !== 'true';
    button.setAttribute('aria-expanded', String(open));
    const action = button.querySelector('.lp-reply__action');
    action.textContent = action.textContent.replace(/^\S+/, open ? 'Hide' : 'Show');
  });
  // Question pages: an ellipsis where the numbers jump (3 … 25), the far ones off on a phone, and names for a screen reader.
  const page = () => {
    const pages = [...widget.querySelectorAll('#stamped-pagination-question .page')];
    const number = (el) => Number(el.querySelector('a')?.dataset.page) || 0;
    const at = pages.findIndex((el) => el.classList.contains('active'));
    const far = pages.map((el, index) => pages.length > 5 && index > 0 && index < pages.length - 1 && Math.abs(index - at) > 1);
    pages.forEach((el, index) => {
      el.toggleAttribute('data-lp-far', far[index]);
      const before = { wide: pages[index - 1], phone: pages.slice(0, index).filter((_, i) => !far[i]).pop() };
      const gaps = Object.keys(before).filter((view) => before[view] && number(el) - number(before[view]) > 1).join(' ');
      if (gaps) el.dataset.lpGap = gaps; else delete el.dataset.lpGap;
      const a = el.querySelector('a');
      a?.setAttribute('aria-label', `Page ${number(el)}`);
      if (index === at) a?.setAttribute('aria-current', 'page'); else a?.removeAttribute('aria-current');
    });
    widget.querySelector('#stamped-pagination-prev a')?.setAttribute('aria-label', 'Previous page');
    widget.querySelector('#stamped-pagination-next a')?.setAttribute('aria-label', 'Next page');
  };
  const scan = () => { widget.querySelectorAll('.stamped-review-reply:not([data-lp-reply])').forEach(build); page(); };
  new MutationObserver(scan).observe(widget, { childList: true, subtree: true });
  scan();
})();

/* PDP B (D-220): review quotes, the size note's shortcut and the pay-later line. */
(() => {
  const ready = (fn) => (document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', fn, { once: true }) : fn());
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');

  /* Review quotes: one quote at a time in a scroll-snap track that loops: a copy of the last quote sits before the first and
     a copy of the first after the last, and when a scroll comes to rest on a copy the track jumps to the real quote. They
     advance every few seconds while the carousel is on screen, the page is visible and no mouse or focus is inside; a swipe
     or a dot pauses them and they go on once the quote has settled. Reduced motion never starts them. */
  const initQuotes = (root) => {
    if (root.dataset.lpQuotesReady) return;
    root.dataset.lpQuotesReady = '1';
    const track = root.querySelector('[data-lp-quotes-track]');
    const slides = [...root.querySelectorAll('[data-lp-quotes-slide]')];
    const dots = [...root.querySelectorAll('[data-lp-quotes-dot]')];
    if (!track || slides.length < 2) return;
    const n = slides.length;
    const interval = Math.max(4000, Number(root.dataset.interval) || 6000);
    const copy = (slide) => {
      const clone = slide.cloneNode(true);
      clone.removeAttribute('data-lp-quotes-slide');
      clone.setAttribute('aria-hidden', 'true');
      clone.inert = true;
      return clone;
    };
    const head = copy(slides[n - 1]);
    const tail = copy(slides[0]);
    track.prepend(head);
    track.append(tail);
    let index = 0, timer = 0, settle = 0, touching = false, inView = false, held = false;

    // The track is position: relative, so a slide's offsetLeft is measured from the track's start
    const jump = (el) => track.scrollTo({ left: el.offsetLeft, behavior: 'instant' });
    const mark = () => dots.forEach((dot, i) => (i === index ? dot.setAttribute('aria-current', 'true') : dot.removeAttribute('aria-current')));
    const show = (i) => {
      const el = i >= n ? tail : i < 0 ? head : slides[i];
      index = (i + n) % n;
      mark();
      track.scrollTo({ left: el.offsetLeft, behavior: reduce.matches ? 'instant' : 'smooth' });
    };
    const plan = () => {
      clearTimeout(timer);
      if (reduce.matches || held || touching || !inView || document.hidden) return;
      timer = setTimeout(() => show(index + 1), interval);
    };
    const rest = () => {
      if (touching) return;
      const near = (el) => Math.abs(track.scrollLeft - el.offsetLeft) < track.clientWidth / 2;
      if (near(tail)) jump(slides[0]);
      else if (near(head)) jump(slides[n - 1]);
      index = slides.findIndex(near);
      if (index < 0) index = 0;
      mark();
      plan();
    };
    const later = () => { clearTimeout(settle); settle = setTimeout(rest, 150); };

    jump(slides[0]);
    track.addEventListener('scroll', () => { clearTimeout(timer); later(); }, { passive: true });
    track.addEventListener('touchstart', () => { touching = true; clearTimeout(timer); }, { passive: true });
    ['touchend', 'touchcancel'].forEach((type) => track.addEventListener(type, () => { touching = false; later(); }, { passive: true }));
    dots.forEach((dot, i) => dot.addEventListener('click', () => show(i)));
    new IntersectionObserver(([entry]) => { inView = entry.isIntersecting; plan(); }).observe(root);
    // Hover pauses only with a real mouse: a phone has no hover, and a finger's last spot must not hold the quotes still
    root.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') { held = true; plan(); } });
    root.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse') { held = false; plan(); } });
    // Focus holds them only from the keyboard: a tapped dot keeps focus too, and must not stop them
    root.addEventListener('focusin', (e) => { if (e.target.matches(':focus-visible')) { held = true; plan(); } });
    root.addEventListener('focusout', () => { held = false; plan(); });
    document.addEventListener('visibilitychange', plan);
    reduce.addEventListener?.('change', plan);
  };

  /* Size note: "Choose 120 Count" picks that size in the page's own variant picker (the same input a tap on the card
     uses), so price, plan picker and sticky bar follow as usual. The button carries the option value id, the same value
     the input holds: the card's name is translated (store languages and Weglot), the id is not. */
  document.addEventListener('click', (event) => {
    const button = event.target.closest('[data-lp-pick-option]');
    if (!button) return;
    const value = button.dataset.lpPickOption;
    const section = button.closest('.shopify-section') || document;
    // The inputs hold option value ids; the size's name is the text of the card (label) that belongs to each input
    const input = [...section.querySelectorAll('variant-picker input[type="radio"]')].find((el) => {
      if (el.value === value) return true;
      const label = section.querySelector(`label[for="${CSS.escape(el.id)}"]`);
      const name = label && (label.querySelector('.lp-vcard__name') || label).textContent.trim();
      return name === value;
    });
    if (!input) return;
    input.click();
    input.closest('.variant-picker, variant-picker')?.scrollIntoView({ block: 'nearest', behavior: reduce.matches ? 'auto' : 'smooth' });
  });

  /* Pay-later line: one button opens the providers' own messages (Shop Pay instalments, Afterpay, HSA/FSA). The state
     lives on <html>, so a variant change that swaps the line in again keeps it open or closed. */
  const payOpen = () => document.documentElement.dataset.lpPaylater === 'open';
  const syncPay = () => document.querySelectorAll('[data-lp-paylater-toggle]').forEach((button) => {
    const value = String(payOpen());
    if (button.getAttribute('aria-expanded') !== value) button.setAttribute('aria-expanded', value);
  });
  document.addEventListener('click', (event) => {
    const button = event.target.closest('[data-lp-paylater-toggle]');
    if (!button) return;
    if (payOpen()) delete document.documentElement.dataset.lpPaylater;
    else document.documentElement.dataset.lpPaylater = 'open';
    syncPay();
  });
  window.lpSyncPay = syncPay;

  ready(() => {
    document.querySelectorAll('[data-lp-quotes]').forEach(initQuotes);
    syncPay();
  });
  document.addEventListener('shopify:section:load', (event) => event.target.querySelectorAll('[data-lp-quotes]').forEach(initQuotes));
})();

/* Pre-selected variant (snippets/variant-picker.liquid, variant metafield custom.pre_selected): a product page opened without
   ?variant= picks that variant's option values the way a tap on them would, so price, plan picker and sticky bar follow. It waits
   for the Skio plan picker to load, which otherwise misses the change and keeps the first variant's price. */
(() => {
  const pick = () => document.querySelectorAll('variant-picker[data-lp-preselect]').forEach((picker) => {
    const ids = picker.dataset.lpPreselect.split(' ');
    picker.removeAttribute('data-lp-preselect');
    ids.forEach((id) => {
      const input = picker.querySelector(`input[value="${CSS.escape(id)}"]`);
      if (input && !input.checked) input.click();
    });
  });
  if (!document.querySelector('variant-picker[data-lp-preselect]')) return;
  const loaded = ['variant-picker', 'skio-plan-picker'].filter((tag) => tag === 'variant-picker' || document.querySelector(tag));
  Promise.all(loaded.map((tag) => customElements.whenDefined(tag))).then(pick);
})();
