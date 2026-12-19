(() => {
  const META = __REMIX_META__;
  const UI_KEY = 'py-yomu-remix-ui-v1';

  // Build stable_id -> lesson index map and chapter metadata
  const idxBySid = new Map();
  lessons.forEach((l, i) => {
    if (l.stable_id) idxBySid.set(l.stable_id, i);
  });

  const chapterBySid = new Map();
  const partBySid = new Map();
  const chapterOrder = [];
  META.parts.forEach((part) => {
    part.chapters.forEach((ch, chIdx) => {
      const displayNum = chIdx + 1;
      const resolved = ch.sections.map((sid) => idxBySid.get(sid)).filter((i) => i !== undefined);
      const entry = {
        ...ch,
        partId: part.id,
        partTitle: part.title,
        displayNum,
        displayTitle: `第${displayNum}章 ${ch.title}`,
        indices: resolved,
      };
      chapterOrder.push(entry);
      ch.sections.forEach((sid, sIdx) => {
        chapterBySid.set(sid, { ch: entry, secNum: `${displayNum}.${sIdx + 1}`, isFirst: sIdx === 0 });
        partBySid.set(sid, part);
      });
    });
  });

  // Common routes strictly matching TOC order (Part I completion route separated from unauthored Part II)
  const part1Route = [];
  const part2Route = [];
  chapterOrder.forEach((ch) => {
    if (ch.partId === 'A') part1Route.push(...ch.indices);
    else if (ch.partId === 'B') part2Route.push(...ch.indices);
  });
  const rawFastSet = new Set(META.fastTrack || []);
  const fastRoute = part1Route.filter((i) => rawFastSet.has(lessons[i].stable_id));
  const fastSet = new Set(fastRoute.map((i) => lessons[i].stable_id));
  const optionalOverrides = META.optionalOverrides || {};

  function getActiveRoute() {
    const cur = lessons[index];
    if (!cur) return [];
    if (cur.track !== 'python') {
      const r = [];
      lessons.forEach((l, i) => {
        if (l.track === cur.track) r.push(i);
      });
      return r;
    }
    const p = cur.stable_id ? partBySid.get(cur.stable_id) : null;
    if (p && p.id === 'B') return part2Route;
    if (ui.mode === 'fast') return fastRoute.includes(index) ? fastRoute : part1Route;
    return part1Route;
  }

  function isQuestionOptional(cur, qIndex) {
    if (!cur) return false;
    const sid = cur.stable_id;
    if (sid && Array.isArray(optionalOverrides[sid]) && optionalOverrides[sid].includes(qIndex)) {
      return true;
    }
    const qData = qIndex === 0 ? cur : (cur.extra_questions || [])[qIndex - 1];
    return Boolean(qData && qData.required === false);
  }

  // Load/save independent UI state (sidebar collapsed, mode, open parts, open chapters)
  const defaultState = {
    collapsed: false,
    mode: 'normal', // 'normal' | 'fast'
    openParts: { A: true, B: false },
    openChapters: { A01: true },
  };
  let ui = { ...defaultState };
  try {
    const saved = JSON.parse(localStorage.getItem(UI_KEY) || 'null');
    if (saved && typeof saved === 'object') {
      ui.collapsed = Boolean(saved.collapsed);
      ui.mode = saved.mode === 'fast' ? 'fast' : 'normal';
      ui.openParts = { A: true, B: false, ...(saved.openParts || {}) };
      ui.openChapters = { ...(saved.openChapters || {}) };
    }
  } catch (e) {}

  function saveUI() {
    try {
      localStorage.setItem(UI_KEY, JSON.stringify(ui));
    } catch (e) {}
  }

  function isMobile() {
    return window.matchMedia('(max-width: 900px)').matches;
  }

  // Create backdrop & reference dialog
  document.body.classList.add('remix-enabled');

  const backdrop = document.createElement('div');
  backdrop.id = 'remix-backdrop';
  backdrop.addEventListener('click', () => closeDrawer());
  document.body.append(backdrop);

  // Header: add sidebar toggle button & clean learner-facing brand
  const headerBar = document.querySelector('header .bar');
  const brand = document.querySelector('header .brand');
  if (brand) brand.textContent = 'Pythonを読む';
  const toggleBtn = document.createElement('button');
  toggleBtn.id = 'remix-toc-toggle';
  toggleBtn.type = 'button';
  toggleBtn.setAttribute('aria-controls', 'nav');
  if (headerBar) headerBar.prepend(toggleBtn);

  function syncToggleUI() {
    const navEl = document.getElementById('nav');
    if (isMobile()) {
      const open = navEl.classList.contains('drawer-open');
      toggleBtn.textContent = open ? '✕ 目次を閉じる' : '☰ 目次';
      toggleBtn.setAttribute('aria-expanded', String(open));
      backdrop.classList.toggle('is-open', open);
    } else {
      document.body.classList.toggle('remix-nav-collapsed', ui.collapsed);
      toggleBtn.textContent = ui.collapsed ? '☰ 目次を開く' : '◀ 目次を隠す';
      toggleBtn.setAttribute('aria-expanded', String(!ui.collapsed));
      backdrop.classList.remove('is-open');
    }
  }

  function closeDrawer() {
    const navEl = document.getElementById('nav');
    navEl.classList.remove('drawer-open');
    syncToggleUI();
  }

  toggleBtn.addEventListener('click', () => {
    const navEl = document.getElementById('nav');
    if (isMobile()) {
      navEl.classList.toggle('drawer-open');
    } else {
      ui.collapsed = !ui.collapsed;
      saveUI();
    }
    syncToggleUI();
  });

  window.addEventListener('resize', () => {
    if (!isMobile()) {
      document.getElementById('nav').classList.remove('drawer-open');
    }
    syncToggleUI();
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      const navEl = document.getElementById('nav');
      if (isMobile() && navEl.classList.contains('drawer-open')) {
        closeDrawer();
        toggleBtn.focus();
      }
    }
  });

  // Build Reference Dialog (構文・演算子・組込み関数・メソッド・ファイルモード)
  const refDialog = document.createElement('dialog');
  refDialog.id = 'remix-ref-dialog';
  refDialog.setAttribute('aria-label', 'リファレンス（構文・演算子・関数・メソッド）');
  refDialog.innerHTML = `
    <div class="dialog-head">
      <strong>リファレンス（構文・演算子・関数）</strong>
      <button id="remix-ref-close" type="button">閉じる</button>
    </div>
    <div class="dialog-body" id="remix-ref-body"></div>
  `;
  document.body.append(refDialog);
  refDialog.querySelector('#remix-ref-close').addEventListener('click', () => refDialog.close());

  function renderReference() {
    const body = refDialog.querySelector('#remix-ref-body');
    body.innerHTML = '';
    const intro = document.createElement('p');
    intro.textContent = 'よく使うPythonの構文・演算子・組込み関数・メソッド・ファイルモードの早見表です。「節へ」を押すと詳しい説明へ移動します。';
    body.append(intro);
    META.reference.forEach((sec) => {
      const wrap = document.createElement('div');
      wrap.className = 'ref-section';
      const h = document.createElement('h3');
      h.textContent = sec.title;
      wrap.append(h);
      const tbl = document.createElement('table');
      tbl.innerHTML = '<thead><tr><th>記述・名前</th><th>働き・注意点</th><th>解説</th></tr></thead><tbody></tbody>';
      const tb = tbl.querySelector('tbody');
      sec.items.forEach(([sym, desc, sid]) => {
        const tr = document.createElement('tr');
        const td1 = document.createElement('td');
        td1.innerHTML = `<code>${esc(sym)}</code>`;
        const td2 = document.createElement('td');
        td2.textContent = desc;
        const td3 = document.createElement('td');
        const targetIdx = idxBySid.get(sid);
        if (targetIdx !== undefined) {
          const b = document.createElement('button');
          b.type = 'button';
          b.className = 'ref-jump';
          const info = chapterBySid.get(sid);
          b.textContent = info ? info.secNum : '節へ';
          b.addEventListener('click', () => {
            refDialog.close();
            go(targetIdx);
          });
          td3.append(b);
        }
        tr.append(td1, td2, td3);
        tb.append(tr);
      });
      wrap.append(tbl);
      body.append(wrap);
    });
  }

  // Rebuild clean mode/tool toolbar (separating 通常学習 / 短縮経路 / 用語辞典 / リファレンス / 検索 / 記録 / 実験室)
  const toolbar = document.querySelector('.course-switch');
  if (toolbar) {
    const guideBtn = document.getElementById('guide-open');
    const searchBtn = document.getElementById('section-search-open');
    const recBtn = document.getElementById('records-open');
    const labBtn = document.getElementById('lab-open');
    const archBtn = toolbar.querySelector('[data-track="archive"]');
    const mathBtn = toolbar.querySelector('[data-track="math"]');
    const pyBtn = toolbar.querySelector('[data-track="python"]');
    if (archBtn) archBtn.textContent = '旧資料（参照用）';
    if (mathBtn) mathBtn.textContent = '情報数学（独立コース）';

    const normalBtn = document.createElement('button');
    normalBtn.id = 'remix-mode-normal';
    normalBtn.type = 'button';
    normalBtn.textContent = '通常学習';
    normalBtn.addEventListener('click', () => {
      ui.mode = 'normal';
      saveUI();
      if (lessons[index].track !== 'python') switchTrack('python');
      else {
        remixNav();
        syncModeButtons();
        enhanceLesson();
      }
    });

    const fastBtn = document.createElement('button');
    fastBtn.id = 'remix-mode-fast';
    fastBtn.type = 'button';
    fastBtn.textContent = `短縮経路（第Ⅰ部 ${fastSet.size}節）`;
    fastBtn.addEventListener('click', () => {
      ui.mode = 'fast';
      saveUI();
      if (lessons[index].track !== 'python' || !fastSet.has(lessons[index].stable_id)) {
        const firstFast = fastRoute[0];
        if (firstFast !== undefined) go(firstFast);
        else {
          remixNav();
          syncModeButtons();
        }
      } else {
        remixNav();
        syncModeButtons();
        enhanceLesson();
      }
    });

    const refBtn = document.createElement('button');
    refBtn.id = 'remix-ref-open';
    refBtn.type = 'button';
    refBtn.textContent = 'リファレンス';
    refBtn.addEventListener('click', () => {
      renderReference();
      refDialog.showModal();
    });

    const sep = document.createElement('span');
    sep.className = 'remix-toolbar-sep';

    const extra = document.createElement('details');
    extra.className = 'remix-extra-menu';
    const extraSum = document.createElement('summary');
    extraSum.textContent = 'その他のコース・案内 ▾';
    const extraPanel = document.createElement('div');
    extraPanel.className = 'remix-extra-panel';
    if (guideBtn) { guideBtn.textContent = 'はじめに・使い方'; extraPanel.append(guideBtn); }
    if (mathBtn) extraPanel.append(mathBtn);
    if (archBtn) extraPanel.append(archBtn);
    extra.append(extraSum, extraPanel);

    toolbar.innerHTML = '';
    if (pyBtn) pyBtn.remove();
    toolbar.append(normalBtn, fastBtn, refBtn, sep);
    if (searchBtn) toolbar.append(searchBtn);
    if (recBtn) toolbar.append(recBtn);
    if (labBtn) toolbar.append(labBtn);
    toolbar.append(extra);
  }

  function syncModeButtons() {
    const curTrack = lessons[index]?.track;
    const nBtn = document.getElementById('remix-mode-normal');
    const fBtn = document.getElementById('remix-mode-fast');
    if (nBtn) {
      const active = curTrack === 'python' && ui.mode === 'normal';
      nBtn.setAttribute('aria-pressed', String(active));
      nBtn.classList.toggle('remix-mode-active', active);
    }
    if (fBtn) {
      const active = curTrack === 'python' && ui.mode === 'fast';
      fBtn.setAttribute('aria-pressed', String(active));
      fBtn.classList.toggle('remix-mode-active', active);
    }
  }

  // Track-aware hierarchical sidebar renderer
  let renderingNav = false;
  function remixNav() {
    if (renderingNav) return;
    renderingNav = true;
    try {
      const navEl = document.getElementById('nav');
      const cur = lessons[index];
      const track = cur.track;
      const curSid = cur.stable_id;
      const curInfo = curSid ? chapterBySid.get(curSid) : null;

      // Ensure active Part & Chapter stay open when navigating to a lesson
      if (track === 'python' && curInfo) {
        ui.openParts[curInfo.ch.partId] = true;
        ui.openChapters[curInfo.ch.id] = true;
      }

      navEl.innerHTML = '';
      const head = document.createElement('div');
      head.className = 'remix-nav-head';
      const headRow = document.createElement('div');
      headRow.className = 'remix-nav-head-row';
      const title = document.createElement('p');
      title.className = 'remix-nav-title';
      title.textContent =
        track === 'math'
          ? '情報数学（独立コース）'
          : track === 'archive'
          ? '旧資料（参照用）'
          : '目次（二部制）';
      headRow.append(title);

      if (isMobile()) {
        const xBtn = document.createElement('button');
        xBtn.type = 'button';
        xBtn.textContent = '閉じる';
        xBtn.style.cssText = 'font-size:12px;padding:3px 8px;border:1px solid #d9e1e8;border-radius:5px;background:#fff;cursor:pointer;';
        xBtn.addEventListener('click', closeDrawer);
        headRow.append(xBtn);
      }
      head.append(headRow);

      if (track === 'python') {
        const actions = document.createElement('div');
        actions.className = 'remix-nav-actions';
        const expandAll = document.createElement('button');
        expandAll.type = 'button';
        expandAll.textContent = 'すべて展開';
        expandAll.addEventListener('click', () => {
          ui.openParts = { A: true, B: true };
          chapterOrder.forEach((c) => (ui.openChapters[c.id] = true));
          saveUI();
          remixNav();
        });
        const curOnly = document.createElement('button');
        curOnly.type = 'button';
        curOnly.textContent = '現在章のみ';
        curOnly.addEventListener('click', () => {
          const info = curSid ? chapterBySid.get(curSid) : null;
          ui.openParts = { A: info ? info.ch.partId === 'A' : true, B: info ? info.ch.partId === 'B' : false };
          ui.openChapters = info ? { [info.ch.id]: true } : { A01: true };
          saveUI();
          remixNav();
        });
        actions.append(expandAll, curOnly);
        head.append(actions);

        if (ui.mode === 'fast') {
          const badge = document.createElement('div');
          badge.className = 'remix-nav-badge';
          const msg = document.createElement('span');
          msg.textContent = `第Ⅰ部の短縮経路を表示中（重要${fastSet.size}節のみ）。一部の章・節と第Ⅱ部を省略しています。`;
          const back = document.createElement('button');
          back.type = 'button';
          back.className = 'remix-fast-reset';
          back.textContent = '通常学習へ戻す';
          back.addEventListener('click', () => {
            ui.mode = 'normal';
            saveUI();
            remixNav();
            syncModeButtons();
            enhanceLesson();
          });
          badge.append(msg, back);
          head.append(badge);
        }
      }
      navEl.append(head);

      if (track === 'python') {
        META.parts.forEach((part) => {
          if (ui.mode === 'fast' && part.id === 'B') return;
          const pDetails = document.createElement('details');
          pDetails.className = 'remix-part';
          pDetails.dataset.part = part.id;
          pDetails.open = Boolean(ui.openParts[part.id]);
          pDetails.addEventListener('toggle', () => {
            ui.openParts[part.id] = pDetails.open;
            saveUI();
          });

          const pSum = document.createElement('summary');
          const pLabel = document.createElement('span');
          pLabel.textContent = part.title;
          const pChapters = chapterOrder.filter((c) => c.partId === part.id);
          const totalSecs = pChapters.reduce(
            (acc, c) =>
              acc +
              c.sections.filter((sid) => ui.mode !== 'fast' || fastSet.has(sid)).length,
            0
          );
          const pCount = document.createElement('span');
          pCount.className = 'remix-part-count';
          if (part.id === 'B') {
            pCount.textContent = `未制作・固定 / ${totalSecs}節`;
            pCount.classList.add('is-frozen');
          } else {
            pCount.textContent = `${totalSecs}節`;
          }
          pSum.append(pLabel, pCount);
          pDetails.append(pSum);

          const pBody = document.createElement('div');
          pBody.className = 'remix-part-body';
          if (part.note) {
            const note = document.createElement('p');
            note.className = 'remix-part-note';
            note.textContent = part.note;
            pBody.append(note);
          }

          pChapters.forEach((ch) => {
            const shownSids = ch.sections.filter((sid) => ui.mode !== 'fast' || fastSet.has(sid));
            if (shownSids.length === 0) return;
            const cDetails = document.createElement('details');
            cDetails.className = 'remix-chapter';
            cDetails.dataset.chapter = ch.id;
            const hasCur = curInfo && curInfo.ch.id === ch.id;
            if (hasCur) cDetails.classList.add('has-current');
            cDetails.open = Boolean(ui.openChapters[ch.id]);
            cDetails.addEventListener('toggle', () => {
              ui.openChapters[ch.id] = cDetails.open;
              saveUI();
            });

            const cSum = document.createElement('summary');
            cSum.textContent = ch.displayTitle;
            cDetails.append(cSum);

            const list = document.createElement('div');
            list.className = 'remix-chapter-list';
            ch.sections.forEach((sid, sIdx) => {
              if (ui.mode === 'fast' && !fastSet.has(sid)) return;
              const li = idxBySid.get(sid);
              if (li === undefined) return;
              const item = lessons[li];
              const b = document.createElement('button');
              b.type = 'button';
              b.className = 'remix-lesson-btn';
              if (li === index) b.setAttribute('aria-current', 'page');

              const num = document.createElement('span');
              num.className = 'remix-sec-num';
              num.textContent = `${ch.displayNum}.${sIdx + 1}`;
              const txt = document.createElement('span');
              txt.textContent = item.title;
              b.append(num, txt);

              if (ui.mode === 'normal' && fastSet.has(sid)) {
                const dot = document.createElement('span');
                dot.className = 'remix-ft-dot';
                dot.title = '短縮経路の対象節';
                dot.textContent = '★';
                b.append(dot);
              }
              const st = states[item.id];
              if (st) {
                const mk = document.createElement('span');
                mk.className = 'remix-sec-mark';
                mk.textContent = st === 'done' ? '✓' : '・';
                b.append(mk);
              }
              b.addEventListener('click', () => {
                go(li);
                if (isMobile()) closeDrawer();
              });
              list.append(b);
            });
            cDetails.append(list);
            pBody.append(cDetails);
          });

          pDetails.append(pBody);
          navEl.append(pDetails);
        });
      } else {
        const backBtn = document.createElement('button');
        backBtn.type = 'button';
        backBtn.className = 'remix-lesson-btn';
        backBtn.textContent = '← 本編（第Ⅰ部・第Ⅱ部）へ戻る';
        backBtn.addEventListener('click', () => switchTrack('python'));
        navEl.append(backBtn);

        lessons.forEach((item, i) => {
          if (item.track !== track) return;
          const b = document.createElement('button');
          b.type = 'button';
          b.className = 'remix-lesson-btn';
          if (i === index) b.setAttribute('aria-current', 'page');
          b.textContent = `${learningLabel(item)} ${item.title}`;
          b.addEventListener('click', () => {
            go(i);
            if (isMobile()) closeDrawer();
          });
          navEl.append(b);
        });
      }

      syncModeButtons();
      syncToggleUI();
    } finally {
      renderingNav = false;
    }
  }

  // Enhance lesson header breadcrumb, chapter intro banner, and chapter-end question list
  function enhanceLesson() {
    const cur = lessons[index];
    const main = document.getElementById('lesson');
    if (!cur || !main) return;

    // 1. Clean learner-facing breadcrumb matching the two-part hierarchy
    const eyebrow = main.querySelector('.eyebrow');
    if (eyebrow && cur.track === 'python' && cur.stable_id) {
      const info = chapterBySid.get(cur.stable_id);
      if (info) {
        eyebrow.textContent = `${info.ch.partTitle} ／ ${info.ch.displayTitle} ／ ${info.secNum}`;
      }
    }

    // 2. Chapter Intro Banner on first section of each chapter (non-collapsed)
    if (cur.track === 'python' && cur.stable_id && !main.querySelector('.remix-chapter-intro')) {
      const info = chapterBySid.get(cur.stable_id);
      const introText = info && META.chapterIntros[info.ch.id];
      if (info && info.isFirst && introText) {
        const box = document.createElement('section');
        box.className = 'remix-chapter-intro';
        box.setAttribute('aria-label', `${info.ch.displayTitle}の導入`);
        box.innerHTML = `<h2>${esc(info.ch.displayTitle)}の導入</h2><p>${esc(introText)}</p>`;
        const h1 = main.querySelector('h1');
        if (h1) h1.before(box);
      }
    }

    // 0. Clear banner when viewing Fast Track or unauthored Part II
    const oldFastBanner = main.querySelector('.remix-fast-banner');
    if (oldFastBanner) oldFastBanner.remove();
    const oldPart2Banner = main.querySelector('.remix-part2-notice');
    if (oldPart2Banner) oldPart2Banner.remove();
    const oldPartComplete = main.querySelector('.remix-part-complete');
    if (oldPartComplete) oldPartComplete.remove();

    const curPart = cur.track === 'python' && cur.stable_id ? partBySid.get(cur.stable_id) : null;
    if (curPart && curPart.id === 'B') {
      const p2 = document.createElement('div');
      p2.className = 'remix-part2-notice';
      p2.setAttribute('role', 'note');
      const p2t = document.createElement('span');
      p2t.textContent = '第Ⅱ部「ソフトウェア開発とAI協働」は未制作のため凍結中です（参照用の固定資産をそのまま表示しています）。';
      const p2b = document.createElement('button');
      p2b.type = 'button';
      p2b.className = 'remix-fast-reset';
      p2b.textContent = '第Ⅰ部へ戻る';
      p2b.addEventListener('click', () => {
        if (part1Route.length) go(part1Route[0]);
      });
      p2.append(p2t, p2b);
      main.prepend(p2);
    } else if (cur.track === 'python' && ui.mode === 'fast') {
      const fb = document.createElement('div');
      fb.className = 'remix-fast-banner';
      fb.setAttribute('role', 'status');
      const ft = document.createElement('span');
      ft.textContent = `いま「短縮経路（第Ⅰ部 重要${fastSet.size}節）」を表示中です。一部の章・節と第Ⅱ部は省略されています。`;
      const fbtn = document.createElement('button');
      fbtn.type = 'button';
      fbtn.className = 'remix-fast-reset';
      fbtn.textContent = '通常学習へ戻す';
      fbtn.addEventListener('click', () => {
        ui.mode = 'normal';
        saveUI();
        remixNav();
        syncModeButtons();
        enhanceLesson();
      });
      fb.append(ft, fbtn);
      main.prepend(fb);
    }

    // 3. Chapter-end / multi-question list, clear optional markers & collapse toggle
    const exercises = [...main.querySelectorAll('section.exercise')];
    let reqCount = 0;
    let optCount = 0;
    exercises.forEach((ex, i) => {
      const isOpt = isQuestionOptional(cur, i);
      ex.id = ex.id || `remix-q-${i}`;
      ex.dataset.remixOptional = isOpt ? '1' : '0';
      if (isOpt) optCount += 1;
      else reqCount += 1;
      const h2 = ex.querySelector('h2');
      if (h2 && isOpt && !h2.querySelector('.remix-optional-pill')) {
        const pill = document.createElement('span');
        pill.className = 'remix-optional-pill';
        pill.textContent = '任意・飛ばしてよい';
        h2.append(pill);
      }
      if (isOpt) ex.classList.add('is-optional-exercise');
      else ex.classList.remove('is-optional-exercise');
    });

    const oldQNav = main.querySelector('.remix-q-nav');
    if (oldQNav) oldQNav.remove();
    if (exercises.length >= 2 && (cur.practice_count || exercises.length >= 5 || optCount >= 1)) {
      const navBox = document.createElement('div');
      navBox.className = 'remix-q-nav';
      navBox.setAttribute('aria-label', '問題一覧');
      const ntRow = document.createElement('div');
      ntRow.className = 'remix-q-nav-head';
      const nt = document.createElement('p');
      nt.className = 'remix-q-nav-title';
      nt.textContent = `このページの問題一覧（全${exercises.length}問：必須${reqCount}・任意${optCount}）`;
      ntRow.append(nt);

      const defaultHideOpt = optCount >= 1 && exercises.length >= 5;
      let optHidden = defaultHideOpt;
      const setOptVisibility = (hide) => {
        optHidden = hide;
        exercises.forEach((ex) => {
          if (ex.dataset.remixOptional === '1') {
            ex.hidden = hide;
          }
        });
        if (optToggle) {
          optToggle.textContent = hide ? `任意問題（${optCount}問）を表示` : `任意問題（${optCount}問）を隠す`;
          optToggle.setAttribute('aria-expanded', String(!hide));
        }
      };

      let optToggle = null;
      if (optCount >= 1) {
        optToggle = document.createElement('button');
        optToggle.type = 'button';
        optToggle.className = 'remix-opt-toggle';
        optToggle.addEventListener('click', () => setOptVisibility(!optHidden));
        ntRow.append(optToggle);
      }

      const chips = document.createElement('div');
      chips.className = 'remix-q-chips';
      exercises.forEach((ex, i) => {
        const isOpt = ex.dataset.remixOptional === '1';
        const b = document.createElement('button');
        b.type = 'button';
        b.textContent = `問${i + 1}${isOpt ? '（任意）' : ''}`;
        if (isOpt) b.classList.add('is-optional');
        b.addEventListener('click', () => {
          if (isOpt && optHidden) setOptVisibility(false);
          ex.scrollIntoView({ behavior: 'smooth', block: 'start' });
        });
        chips.append(b);
      });
      navBox.append(ntRow, chips);
      exercises[0].before(navBox);
      if (optToggle) setOptVisibility(defaultHideOpt);
    }

    // 4. First-occurrence body-prose glossary linking (1x per displayed page, no headings/duplicates)
    const prose = main.querySelector('#lesson-prose');
    if (prose && Array.isArray(cur.terms) && cur.terms.length && typeof terms !== 'undefined' && typeof makeTermLink === 'function') {
      const forbidden = 'h1,h2,h3,h4,h5,h6,summary,pre,code,figure,table,svg,button,a,[data-no-term],.demo,.edu-terminal,.exercise,.remix-chapter-intro,.remix-fast-banner,.remix-part2-notice,.remix-part-complete,.remix-figure';
      const ambiguous = new Set(['名前', '値', '型', '数', '行', '列', '文', '式', '音', '色', '図', '表', '例', '箱', '鍵', '端', '組', '次', '前', '差', '和', '積', '段', '層', '版', '欄']);
      // Build safe lookup pairs sorted by longest label first
      const candidates = [];
      const seenLabels = new Set();
      cur.terms.forEach((id) => {
        const t = terms[id];
        if (!t || !t.name) return;
        const baseName = t.name.replace(/[（(][^）)]*[）)]/g, '').trim();
        if (baseName.length >= 2 && !ambiguous.has(baseName) && !seenLabels.has(baseName)) {
          candidates.push({ id, label: baseName });
          seenLabels.add(baseName);
        }
      });
      candidates.sort((a, b) => b.label.length - a.label.length);

      // Remember existing buttons to avoid double-linking the same term id
      const linked = new Map();
      prose.querySelectorAll('button[data-term]').forEach((b) => {
        const tid = b.dataset.term;
        if (tid && !linked.has(tid)) linked.set(tid, b);
      });

      // Helper: find earliest text-node occurrence of label inside prose (p, li outside forbidden)
      const findEarliest = (cand, stopBeforeEl) => {
        const walker = document.createTreeWalker(prose, NodeFilter.SHOW_TEXT);
        let node;
        while ((node = walker.nextNode())) {
          if (stopBeforeEl && (node.compareDocumentPosition(stopBeforeEl) & Node.DOCUMENT_POSITION_PRECEDING)) {
            break;
          }
          const parent = node.parentElement;
          if (!parent || parent.closest(forbidden) || !parent.closest('p,li')) continue;
          const txt = node.nodeValue || '';
          const idx = txt.indexOf(cand.label);
          if (idx === -1) continue;
          // Contextual guard for "テスト" (do not link school test scores)
          if (cand.label === 'テスト' && /^(の点|点|の合計|平均)/.test(txt.slice(idx + cand.label.length))) continue;
          // Contextual guard for ASCII terms (must not sit inside a larger identifier)
          if (/^[A-Za-z0-9_]+$/.test(cand.label)) {
            const before = idx > 0 ? txt[idx - 1] : '';
            const after = txt[idx + cand.label.length] || '';
            if (/[A-Za-z0-9_]/.test(before) || /[A-Za-z0-9_]/.test(after)) continue;
          }
          return { node, idx };
        }
        return null;
      };

      candidates.forEach((cand) => {
        const existing = linked.get(cand.id);
        const hit = findEarliest(cand, existing || null);
        if (!hit) return;
        // If an earlier prose occurrence exists before the existing button, unwrap the later button first
        if (existing) {
          existing.replaceWith(...existing.childNodes);
        }
        const before = hit.node.nodeValue.slice(0, hit.idx);
        const match = hit.node.nodeValue.slice(hit.idx, hit.idx + cand.label.length);
        const after = hit.node.nodeValue.slice(hit.idx + cand.label.length);
        const frag = document.createDocumentFragment();
        if (before) frag.append(document.createTextNode(before));
        const btn = makeTermLink(cand.id, match);
        btn.classList.remove('auto-term');
        btn.classList.add('reviewed-term');
        frag.append(btn);
        if (after) frag.append(document.createTextNode(after));
        hit.node.parentNode.replaceChild(frag, hit.node);
        linked.set(cand.id, btn);
      });
    }

    // 4b. Collapsible end-of-page terms summary (single place; legacy #lesson-glossary hidden via CSS)
    if (prose && Array.isArray(cur.terms) && cur.terms.length && !main.querySelector('.remix-page-terms')) {
      const uniqueKeys = [...new Set(cur.terms)].filter((k) => typeof terms !== 'undefined' && terms[k]);
      if (uniqueKeys.length) {
        const d = document.createElement('details');
        d.className = 'remix-page-terms';
        const s = document.createElement('summary');
        s.textContent = `このページで登場した用語（${uniqueKeys.length}語）`;
        const ul = document.createElement('ul');
        ul.className = 'remix-page-terms-list';
        uniqueKeys.forEach((k) => {
          const t = terms[k];
          const li = document.createElement('li');
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.textContent = t.name;
          btn.addEventListener('click', () => openDict(k, cur.id));
          const def = document.createElement('span');
          def.textContent = (t.definition || '').replace(/\s+/g, ' ').trim();
          li.append(btn, def);
          ul.append(li);
        });
        d.append(s, ul);
        prose.after(d);
      }
    }

    // 5. Override footer prev/next strictly using common TOC route (0% mismatch)
    const footer = main.querySelector('footer');
    if (footer) {
      const route = getActiveRoute();
      const pos = route.indexOf(index);
      const btns = footer.querySelectorAll('button');
      if (btns.length >= 2) {
        const prevBtn = btns[0];
        const nextBtn = btns[btns.length - 1];
        prevBtn.removeAttribute('onclick');
        nextBtn.removeAttribute('onclick');
        prevBtn.disabled = pos <= 0;
        nextBtn.disabled = pos < 0 || pos >= route.length - 1;
        prevBtn.onclick = () => {
          if (pos > 0) go(route[pos - 1]);
        };
        nextBtn.onclick = () => {
          if (pos >= 0 && pos < route.length - 1) go(route[pos + 1]);
        };
      }
      let posLabel = footer.querySelector('.remix-route-pos');
      if (!posLabel) {
        posLabel = document.createElement('span');
        posLabel.className = 'remix-route-pos';
        const sel = footer.querySelector('select');
        if (sel) sel.before(posLabel);
        else footer.append(posLabel);
      }
      if (cur.track === 'python' && pos >= 0) {
        const routeName =
          curPart && curPart.id === 'B'
            ? '第Ⅱ部（未制作・固定）'
            : ui.mode === 'fast'
            ? '第Ⅰ部 短縮経路'
            : '第Ⅰ部';
        posLabel.textContent = `${routeName} ${pos + 1} / ${route.length}`;
      } else {
        posLabel.textContent = '';
      }

      // Clear Part I completion banner at end of Part I or Fast Track
      if (cur.track === 'python' && (!curPart || curPart.id === 'A') && pos === route.length - 1) {
        const done = document.createElement('section');
        done.className = 'remix-part-complete';
        done.setAttribute('aria-label', '第Ⅰ部修了の案内');
        const h = document.createElement('h2');
        h.textContent =
          ui.mode === 'fast'
            ? '第Ⅰ部 短縮経路の最終節です'
            : '第Ⅰ部「Pythonとプログラミング」はここまでで修了です';
        const p = document.createElement('p');
        p.textContent =
          '第Ⅱ部「ソフトウェア開発とAI協働」は未制作のため凍結中です。復習したい場合は目次から各章へ戻るか、通常学習で未閲覧の節を確認できます。';
        const acts = document.createElement('div');
        acts.className = 'remix-part-complete-actions';
        const bTop = document.createElement('button');
        bTop.type = 'button';
        bTop.textContent = '第Ⅰ部の最初へ';
        bTop.addEventListener('click', () => {
          if (route.length) go(route[0]);
        });
        acts.append(bTop);
        if (ui.mode === 'fast') {
          const bNorm = document.createElement('button');
          bNorm.type = 'button';
          bNorm.textContent = '通常学習へ切り替える';
          bNorm.addEventListener('click', () => {
            ui.mode = 'normal';
            saveUI();
            remixNav();
            syncModeButtons();
            enhanceLesson();
          });
          acts.append(bNorm);
        }
        if (part2Route.length) {
          const bP2 = document.createElement('button');
          bP2.type = 'button';
          bP2.className = 'is-secondary';
          bP2.textContent = '第Ⅱ部（未制作・固定参照資産）を開く';
          bP2.addEventListener('click', () => go(part2Route[0]));
          acts.append(bP2);
        }
        done.append(h, p, acts);
        footer.before(done);
      }
    }

    // 6. Clean internal labels inside any prose footer if present
    main.querySelectorAll('.eyebrow').forEach((el) => {
      el.textContent = el.textContent.replaceAll('再設計R6', 'Pythonを読む').replaceAll('R7-pilot1', '');
    });
  }

  // Wrap existing nav() and render() cleanly
  window.nav = remixNav;
  const origRender = window.render;
  window.render = function () {
    origRender();
    enhanceLesson();
  };

  // Run immediately for initial load
  remixNav();
  enhanceLesson();
})();
