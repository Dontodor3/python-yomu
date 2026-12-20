(() => {
  const META = __REMIX_META__;
  const PAGE_SPEC = META.pageSpec;
  const UI_KEY = 'py-yomu-remix-ui-v2';

  const idxBySid = new Map();
  const idxById = new Map();
  lessons.forEach((l, i) => {
    if (l.stable_id) idxBySid.set(l.stable_id, i);
    if (l.id) idxById.set(l.id, i);
  });

  // Build unified Display Page model:
  // - Part I: 16 redesigned chapters, ~70 cohesive Display Pages covering all 129 Part I stable_ids
  // - Part II: 14 frozen chapters, 73 untouched frozen sections
  const displayChapters = [];
  const displayPages = [];
  const part1Pages = [];
  const fastPages = [];
  const part2Pages = [];
  const pageById = new Map();
  const pageBySid = new Map();
  const secInfoBySid = new Map();

  // Part I Display Pages (redesigned structure)
  PAGE_SPEC.chapters.forEach((ch, chIdx) => {
    const chNum = chIdx + 1;
    const chEntry = {
      id: ch.id,
      partId: 'A',
      partTitle: '第Ⅰ部 Pythonとプログラミング',
      chNum,
      title: ch.title,
      displayTitle: `第${chNum}章 ${ch.title}`,
      introHtml: ch.introHtml || '',
      pages: [],
    };
    ch.pages.forEach((pg, pgIdx) => {
      const sids = pg.sections.filter((sid) => idxBySid.has(sid));
      if (!sids.length) return;
      const pageObj = {
        kind: 'part1',
        partId: 'A',
        partTitle: chEntry.partTitle,
        chId: ch.id,
        chNum,
        chTitle: ch.title,
        chDisplayTitle: chEntry.displayTitle,
        chIntroHtml: pgIdx === 0 ? chEntry.introHtml : '',
        partIntroHtml: chIdx === 0 && pgIdx === 0 ? PAGE_SPEC.partIntroHtml : '',
        id: pg.id,
        num: pg.num,
        title: pg.title,
        type: pg.type, // 'lesson' | 'chapter-check'
        fastTrack: Boolean(pg.fastTrack),
        pageIntro: pg.pageIntro || '',
        sections: sids,
        primaryIdx: idxBySid.get(sids[0]),
      };
      displayPages.push(pageObj);
      part1Pages.push(pageObj);
      if (pageObj.fastTrack) fastPages.push(pageObj);
      chEntry.pages.push(pageObj);
      pageById.set(pageObj.id, pageObj);
      sids.forEach((sid, subIdx) => {
        pageBySid.set(sid, pageObj);
        secInfoBySid.set(sid, { page: pageObj, chNum, secNum: sids.length > 1 ? `${pg.num}-${subIdx + 1}` : pg.num });
      });
    });
    displayChapters.push(chEntry);
  });

  // Part II Display Pages (strictly frozen 73 reference sections)
  const part2Meta = META.parts.find((p) => p.id === 'B');
  if (part2Meta) {
    part2Meta.chapters.forEach((ch, chIdx) => {
      const chNum = chIdx + 1;
      const chEntry = {
        id: ch.id,
        partId: 'B',
        partTitle: part2Meta.title,
        chNum,
        title: ch.title,
        displayTitle: `第${chNum}章 ${ch.title}`,
        introHtml: '',
        pages: [],
      };
      ch.sections.forEach((sid, sIdx) => {
        const li = idxBySid.get(sid);
        if (li === undefined) return;
        const pageObj = {
          kind: 'part2',
          partId: 'B',
          partTitle: part2Meta.title,
          chId: ch.id,
          chNum,
          chTitle: ch.title,
          chDisplayTitle: chEntry.displayTitle,
          id: `B-${sid}`,
          num: `${chNum}.${sIdx + 1}`,
          title: lessons[li].title,
          type: 'lesson',
          fastTrack: false,
          sections: [sid],
          primaryIdx: li,
        };
        displayPages.push(pageObj);
        part2Pages.push(pageObj);
        chEntry.pages.push(pageObj);
        pageById.set(pageObj.id, pageObj);
        pageBySid.set(sid, pageObj);
        secInfoBySid.set(sid, { page: pageObj, chNum, secNum: pageObj.num });
      });
      displayChapters.push(chEntry);
    });
  }

  let activePage = part1Pages[0] || null;
  let pendingAnchorSid = null;
  const reviewStack = [];

  // UI persistence
  const defaultState = {
    collapsed: false,
    mode: 'normal', // 'normal' | 'fast'
    openParts: { A: true, B: false },
    openChapters: { C01: true },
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
    if (activePage && activePage.partId === 'B') return part2Pages;
    if (ui.mode === 'fast') {
      return activePage && fastPages.includes(activePage) ? fastPages : part1Pages;
    }
    return part1Pages;
  }

  // Body setup & top toggle
  document.body.classList.add('remix-enabled');
  const backdrop = document.createElement('div');
  backdrop.id = 'remix-backdrop';
  backdrop.addEventListener('click', () => closeDrawer());
  document.body.append(backdrop);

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
    document.getElementById('nav').classList.remove('drawer-open');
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
    if (!isMobile()) document.getElementById('nav').classList.remove('drawer-open');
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

  // Reference dialog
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
    intro.textContent = 'よく使うPythonの構文・演算子・組込み関数・メソッド・ファイルモードの早見表です。「解説へ」を押すと該当箇所へ移動します。';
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
        const info = secInfoBySid.get(sid);
        const targetIdx = idxBySid.get(sid);
        if (targetIdx !== undefined) {
          const b = document.createElement('button');
          b.type = 'button';
          b.className = 'ref-jump';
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

  // Toolbar rebuild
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
    normalBtn.textContent = `通常学習（第Ⅰ部 ${part1Pages.length}ページ）`;
    normalBtn.addEventListener('click', () => {
      ui.mode = 'normal';
      saveUI();
      if (lessons[index].track !== 'python') switchTrack('python');
      else render();
    });

    const fastBtn = document.createElement('button');
    fastBtn.id = 'remix-mode-fast';
    fastBtn.type = 'button';
    fastBtn.textContent = `短縮経路（第Ⅰ部 ${fastPages.length}ページ）`;
    fastBtn.addEventListener('click', () => {
      ui.mode = 'fast';
      saveUI();
      if (lessons[index].track !== 'python' || !activePage || !activePage.fastTrack) {
        if (fastPages.length) goPage(fastPages[0]);
      } else {
        render();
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

  // Learning state and question results are independent. Count current
  // display pages, not the frozen R7 source-section denominator.
  function part1RouteStats(pages) {
    let done = 0, required = 0, correct = 0;
    for (const pg of pages) {
      const ls = pg.sections.map(sid => lessons[idxBySid.get(sid)]);
      if (ls.every(l => ['学習済', 'done'].includes(states[l.id]))) done++;
      for (const l of ls) {
        [l, ...(l.extra_questions || [])].forEach((q, i) => {
          if (q.required !== false) {
            required++;
            if (records[l.id + '/' + i]?.status === 'correct') correct++;
          }
        });
      }
    }
    return {done, pages: pages.length, required, correct};
  }
  function updateRouteProgress() {
    const el = document.getElementById('count');
    if (!el) return;
    const track = lessons[index].track;
    if (track === 'python' && activePage?.partId === 'A') {
      const r = part1RouteStats(ui.mode === 'fast' ? fastPages : part1Pages);
      const label = ui.mode === 'fast' ? '短縮' : '第Ⅰ部';
      el.textContent = label + ' 学習済 ' + r.done + '/' + r.pages;
      el.title = '表示ページの自己申告学習状態。演習の正答数とは別です。';
    } else if (track === 'python') {
      el.textContent = '第Ⅱ部（固定参照）';
      el.title = '';
    } else {
      const ls = lessons.filter(l => l.track === track);
      el.textContent = (track === 'math' ? '数学' : '旧資料') + ' ' + ls.filter(l => states[l.id] === '学習済').length + '/' + ls.length;
      el.title = '';
    }
    const end = document.querySelector('.remix-route-summary');
    if (end) {
      const r = part1RouteStats(ui.mode === 'fast' ? fastPages : part1Pages);
      end.textContent = '学習済ページ ' + r.done + '/' + r.pages + '、必須問題の最新正答 ' + r.correct + '/' + r.required + '。自己申告の学習状態と最新の回答記録を別々に表示しています。';
    }
  }

  // Left hierarchical TOC renderer
  let renderingNav = false;
  function remixNav() {
    if (renderingNav) return;
    renderingNav = true;
    try {
      const navEl = document.getElementById('nav');
      const cur = lessons[index];
      const track = cur.track;

      if (track === 'python' && activePage) {
        ui.openParts[activePage.partId] = true;
        ui.openChapters[activePage.chId] = true;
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
          displayChapters.forEach((c) => (ui.openChapters[c.id] = true));
          saveUI();
          remixNav();
        });
        const curOnly = document.createElement('button');
        curOnly.type = 'button';
        curOnly.textContent = '現在章のみ';
        curOnly.addEventListener('click', () => {
          if (activePage) {
            ui.openParts = { A: activePage.partId === 'A', B: activePage.partId === 'B' };
            ui.openChapters = { [activePage.chId]: true };
          }
          saveUI();
          remixNav();
        });
        actions.append(expandAll, curOnly);
        head.append(actions);

        if (ui.mode === 'fast') {
          const badge = document.createElement('div');
          badge.className = 'remix-nav-badge';
          const msg = document.createElement('span');
          msg.textContent = `第Ⅰ部の短縮経路を表示中（主要${fastPages.length}ページ）。通常経路の一部の単元・章末問題を省略し、第Ⅱ部も表示しません。必須問題は選択した経路内で数えます。`;
          const back = document.createElement('button');
          back.type = 'button';
          back.className = 'remix-fast-reset';
          back.textContent = '通常学習へ戻す';
          back.addEventListener('click', () => {
            ui.mode = 'normal';
            saveUI();
            render();
          });
          badge.append(msg, back);
          head.append(badge);
        }
      }
      navEl.append(head);

      if (track === 'python') {
        const partDefs = [
          {
            id: 'A',
            title: '第Ⅰ部 Pythonとプログラミング',
            note: '16章構成・まとまり単位で再編済み。各章末尾に章末問題を配置しています。',
          },
          {
            id: 'B',
            title: '第Ⅱ部 ソフトウェア開発とAI協働',
            note: '環境・Git・Web・SQL・安全性・運用・AI協働（未制作のため固定参照資産）。',
          },
        ];
        partDefs.forEach((part) => {
          if (ui.mode === 'fast' && part.id === 'B') return;
          const pDetails = document.createElement('details');
          pDetails.className = 'remix-part';
          pDetails.dataset.part = part.id;
          pDetails.open = Boolean(ui.openParts[part.id]);
          pDetails.addEventListener('toggle', () => {
            ui.openParts[part.id] = pDetails.open;
            saveUI();
          });

          const pChs = displayChapters.filter((c) => c.partId === part.id);
          const totalPages = pChs.reduce(
            (acc, c) => acc + c.pages.filter((p) => ui.mode !== 'fast' || p.fastTrack).length,
            0
          );
          const pSum = document.createElement('summary');
          const pLabel = document.createElement('span');
          pLabel.textContent = part.title;
          const pCount = document.createElement('span');
          pCount.className = 'remix-part-count';
          if (part.id === 'B') {
            pCount.textContent = `未制作・固定 / ${totalPages}節`;
            pCount.classList.add('is-frozen');
          } else {
            pCount.textContent = `${totalPages}ページ`;
          }
          pSum.append(pLabel, pCount);
          pDetails.append(pSum);

          const pBody = document.createElement('div');
          pBody.className = 'remix-part-body';
          const note = document.createElement('p');
          note.className = 'remix-part-note';
          note.textContent = part.note;
          pBody.append(note);

          pChs.forEach((ch) => {
            const shownPages = ch.pages.filter((p) => ui.mode !== 'fast' || p.fastTrack);
            if (!shownPages.length) return;
            const cDetails = document.createElement('details');
            cDetails.className = 'remix-chapter';
            cDetails.dataset.chapter = ch.id;
            const hasCur = activePage && activePage.chId === ch.id;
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
            shownPages.forEach((pg) => {
              const b = document.createElement('button');
              b.type = 'button';
              b.className = 'remix-lesson-btn';
              if (pg.type === 'chapter-check') b.classList.add('is-chapter-check');
              if (activePage && activePage.id === pg.id) b.setAttribute('aria-current', 'page');

              const num = document.createElement('span');
              num.className = 'remix-sec-num';
              num.textContent = pg.num;
              const txt = document.createElement('span');
              txt.textContent = pg.title;
              b.append(num, txt);

              if (part.id === 'A' && ui.mode === 'normal' && pg.fastTrack) {
                const dot = document.createElement('span');
                dot.className = 'remix-ft-dot';
                dot.title = '短縮経路の対象';
                dot.textContent = '★';
                b.append(dot);
              }
              const allDone = pg.sections.every((sid) => {
                const l = lessons[idxBySid.get(sid)];
                const st = l && states[l.id];
                return st === '学習済' || st === 'done';
              });
              const anyMarked = pg.sections.some((sid) => {
                const l = lessons[idxBySid.get(sid)];
                return l && states[l.id] && states[l.id] !== '未学習';
              });
              if (allDone) {
                const mk = document.createElement('span');
                mk.className = 'remix-sec-mark';
                mk.textContent = '✓';
                b.append(mk);
              } else if (anyMarked) {
                const mk = document.createElement('span');
                mk.className = 'remix-sec-mark';
                mk.textContent = '・';
                b.append(mk);
              }
              b.addEventListener('click', () => {
                goPage(pg);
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
      updateRouteProgress();
    } finally {
      renderingNav = false;
    }
  }

  // First-occurrence body-prose glossary linking across the whole Display Page:
  // - Includes section-explicit terms + curated unambiguous global technical terms
  // - Excludes titles, headings, code, figures, tables, exercises, worked examples, line guides
  // - Links ONLY the FIRST contextual occurrence per term on this Display Page (even if seen on earlier pages)
  // - NEVER links the 2nd or later occurrence on the same page
  const GLOBAL_SAFE_TERM_IDS = [
    // Newly added & 2-tier technical terms
    'hex', 'bit', 'byte', 'binary', 'unicode_concept', 'c17_codepoint', 'c17_utf8',
    'bytes_type', 'encoding', 'encode_concept', 'c17_decode', 'c17_decode_error',
    'c20_decorator', 'c16_iterable', 'c16_iterator', 'c16_generator', 'c16_yield',
    'c16_lazy', 'c16_lambda', 'c16_first_class',
    'ascii', 'shift_jis', 'mojibake', 'variable_length', 'tolerance',
    'relative_tolerance', 'absolute_tolerance', 'local_variable',
    'anonymous_function', 'top_level', 'base_class', 'current_directory',
    // Core unambiguous Python/CS terminology
    'rebinding', 'aliasing', 'shallow_copy', 'deep_copy', 'hashable',
    'c16_list_comp', 'c16_dict_comp', 'c16_set_comp', 'c16_multi_assign',
    'c16_truthy', 'c16_falsy', 'c16_stop_iteration', 'c18_module',
    'c18_import', 'c18_regex', 'c19_csv', 'c19_json', 'c20_inheritance',
    'c20_composition', 'c20_dataclass', 'c20_subclass', 'c20_method',
    'c21_boundary', 'c21_partition', 'c21_assertion', 'c24_traceback',
    'c12_decompose', 'recursion', 'side_effect', 'scope',
    'ai', 'python', 'program', 'input', 'processing', 'output', 'data',
    'function', 'integer_r3', 'float_r3', 'string', 'tuple', 'dictionary',
    'slice', 'index_concept', 'evaluation', 'syntax_error',
  ];

  function applyPageGlossaryLinks(page, proseRoot) {
    if (!proseRoot || typeof terms === 'undefined' || typeof makeTermLink !== 'function') return [];
    const termIds = [];
    const seenTermList = new Set();
    page.sections.forEach((sid) => {
      const l = lessons[idxBySid.get(sid)];
      if (l && Array.isArray(l.terms)) {
        l.terms.forEach((k) => {
          if (terms[k] && !seenTermList.has(k)) {
            seenTermList.add(k);
            termIds.push(k);
          }
        });
      }
    });
    // Also include curated unambiguous registered terms even if not manually tagged in l.terms
    GLOBAL_SAFE_TERM_IDS.forEach((k) => {
      if (terms[k] && !seenTermList.has(k)) {
        seenTermList.add(k);
        termIds.push(k);
      }
    });

    const forbidden =
      'h1,h2,h3,h4,h5,h6,summary,pre,code,figure,table,svg,button,a,[data-no-term],.demo,.edu-terminal,.exercise,.worked,.line-guide,.remix-supplement,.remix-fast-banner,.remix-part2-notice,.remix-part-complete,.remix-figure';
    const ambiguous = new Set(['名前', '値', '型', '数', '行', '列', '文', '式', '音', '色', '図', '表', '例', '箱', '鍵', '端', '組', '次', '前', '差', '和', '積', '段', '層', '版', '欄', '意味', '結果', '条件', '規則', '情報', '数字', '設定', 'ログ']);
    const globalOnlySet = new Set(GLOBAL_SAFE_TERM_IDS);

    // Traverse learner-visible prose in document order. Old reviewed marks are
    // evidence of a technical use, not a reservation of a later link position.
    const marks = [...proseRoot.querySelectorAll('[data-reviewed-term]')];
    for (const mark of marks) {
      const id = mark.dataset.reviewedTerm;
      if (terms[id] && !seenTermList.has(id)) {
        seenTermList.add(id);
        termIds.push(id);
      }
    }
    const candidates = termIds.map(id => ({
      id, label: terms[id].name.replace(/[（(][^）)]*[）)]/g, '').trim()
    })).filter(c => c.label.length >= 2 && !ambiguous.has(c.label));
    // Short words are eligible only in explicitly technical contexts.
    const contextual = { '名前': /Python|代入|結び付|束縛|識別子|参照|変数|関数/,
      '値': /式|評価|代入|戻り|整数|文字列|型|オブジェクト/,
      '型': /Python|整数|文字列|変換|オブジェクト|データ/,
      '式': /評価|演算|代入|構文|Python|文法/,
      '文': /構文|式文|代入|実行|Python/ };
    for (const id of termIds) {
      const label = terms[id].name;
      if (contextual[label]) candidates.push({id, label, context: contextual[label]});
    }
    candidates.sort((a,b) => b.label.length - a.label.length);
    const linked = new Set();
    const labels = new Set();
    const walker = document.createTreeWalker(proseRoot, NodeFilter.SHOW_TEXT);
    const nodes = [];
    let node;
    while ((node = walker.nextNode())) nodes.push(node);
    for (const n of nodes) {
      const parent = n.parentElement;
      if (!parent || parent.closest(forbidden) || !parent.closest('p,li')) continue;
      const mark = parent.closest('[data-reviewed-term]');
      if (mark) {
        const id = mark.dataset.reviewedTerm;
        if (terms[id] && !linked.has(id)) {
          const label = terms[id].name.replace(/[（(][^）)]*[）)]/g, '').trim();
          if (!labels.has(label)) {
            const b = makeTermLink(id, mark.textContent);
            b.classList.remove('auto-term');
            b.classList.add('reviewed-term');
            b.replaceChildren(...mark.childNodes);
            mark.replaceWith(b);
            linked.add(id); labels.add(label);
          }
        }
        continue;
      }
      const txt = n.nodeValue || '';
      const frag = document.createDocumentFragment();
      let cursor = 0;
      while (cursor < txt.length) {
        let best = null;
        for (const c of candidates) {
          if (linked.has(c.id) || labels.has(c.label)) continue;
          let pos = txt.indexOf(c.label, cursor);
          while (pos !== -1) {
            const before = txt[pos-1] || '', after = txt[pos+c.label.length] || '';
            const context = txt.slice(Math.max(0,pos-18),pos+c.label.length+18);
            const bad = (c.context && (!c.context.test(context) || (c.label === '式' && /[数方形書形公定]/.test(before)) || (c.label === '値' && /[数初戻定評真偽]/.test(before)) || (c.label === '型' && /[文大型]/.test(before)))) ||
              (c.label === 'テスト' && /^(の点|点|の合計|平均)/.test(txt.slice(pos+c.label.length))) ||
              (/^[A-Za-z0-9_]+$/.test(c.label) && (/[A-Za-z0-9_]/.test(before) || /[A-Za-z0-9_]/.test(after)));
            if (!bad) break;
            pos = txt.indexOf(c.label,pos+c.label.length);
          }
          if (pos !== -1 && (!best || pos < best.pos)) best = {...c,pos};
        }
        if (!best) { frag.append(document.createTextNode(txt.slice(cursor))); break; }
        if (best.pos > cursor) frag.append(document.createTextNode(txt.slice(cursor,best.pos)));
        const btn = makeTermLink(best.id, best.label);
        btn.classList.remove('auto-term'); btn.classList.add('reviewed-term');
        frag.append(btn); linked.add(best.id); labels.add(best.label);
        cursor = best.pos + best.label.length;
      }
      if (frag.childNodes.length) n.replaceWith(frag);
    }
    proseRoot.querySelectorAll('[data-reviewed-term]').forEach(mark => mark.replaceWith(...mark.childNodes));
    return [...linked];
  }

  // Safely initialize legacy per-lesson interactive widgets inside a scoped sub-section container
  function initSubsectionWidgets(l, secEl, subIdx) {
    const prevIdx = index;
    index = idxBySid.get(l.stable_id);
    try {
      decorateEducationalVisuals(secEl);
      const idMap = ['demo', 'r7-choice-model', 'pilot-trace', 'r7-meaning', 'r7-flow'];
      const stashed = [];
      // Temporarily rename any identically-named IDs outside this secEl so getElementById finds ours!
      idMap.forEach((eid) => {
        document.querySelectorAll(`[id="${eid}"]`).forEach((node) => {
          if (!secEl.contains(node)) {
            node.dataset.stashedId = eid;
            node.id = `__stash_${eid}_${Math.random().toString(36).slice(2, 7)}`;
            stashed.push(node);
          }
        });
      });
      try {
        if (l.demo && secEl.querySelector('#demo')) demo(l.demo);
        if (l.trace && secEl.querySelector('#pilot-trace')) pilotTrace(l.trace);
        if (l.stable_id === 'data-flow') pilotDataModels();
        if (l.stable_id === 'operator' || l.stable_id === 'arith') pilotArithmeticModels();
        pilotNameFunctionModels();
        if (l.r7_model && secEl.querySelector('#r7-choice-model')) pilotChoiceModel(l.r7_model);
      } finally {
        // Rename widgets inside secEl uniquely if multiple subsections, then restore stashed
        idMap.forEach((eid) => {
          const mine = secEl.querySelector(`#${eid}`);
          if (mine && subIdx > 0) mine.id = `${eid}-sub-${subIdx}`;
        });
        stashed.forEach((node) => {
          node.id = node.dataset.stashedId;
          delete node.dataset.stashedId;
        });
      }
    } finally {
      index = prevIdx;
    }
  }

  // Review navigation & answer snapshot for Display Pages
  function openReviewTarget(targetIdOrSid, fromPageId, fromQKey) {
    const answered = {};
    document.querySelectorAll('main .exercise[data-q-key]').forEach((card) => {
      const f = card.querySelector('.feedback');
      if (f && f.textContent.trim()) {
        answered[card.dataset.qKey] = {
          text: f.textContent,
          label: card.querySelector('.previous-answer')?.textContent || '',
          traceOpen: !!card.querySelector('.remix-q-trace details[open]'),
          pressed: [...card.querySelectorAll('.answer-option')].map((b) => b.getAttribute('aria-pressed')),
        };
      }
    });
    reviewStack.push({ pageId: fromPageId, qKey: fromQKey, answered, optionalOpen: !!document.querySelector('details.remix-optional-bank[open]') });
    const targetLessonIdx = idxById.has(targetIdOrSid)
      ? idxById.get(targetIdOrSid)
      : idxBySid.get(targetIdOrSid);
    if (targetLessonIdx !== undefined) {
      const tSid = lessons[targetLessonIdx].stable_id;
      const tPage = tSid ? pageBySid.get(tSid) : null;
      if (tPage) {
        goPage(tPage, tSid);
        return;
      }
    }
    render();
  }

  function returnFromReview() {
    const frame = reviewStack.pop();
    if (!frame) return;
    const pg = pageById.get(frame.pageId);
    if (!pg) return;
    goPage(pg);
    // Restore visual answer states & expand optional bank if needed
    const optionalBank = document.querySelector('details.remix-optional-bank');
    if (optionalBank && frame.optionalOpen) optionalBank.open = true;
    Object.entries(frame.answered).forEach(([qKey, snap]) => {
      const card = document.querySelector(`main .exercise[data-q-key="${CSS.escape(qKey)}"]`);
      if (!card) return;
      const l = lessons[idxById.get(qKey.split('/')[0])];
      const qi = Number(qKey.split('/')[1]);
      const q = qi === 0 ? l : l.extra_questions[qi - 1];
      card.querySelector('.feedback').textContent = snap.text;
      const label = card.querySelector('.previous-answer');
      if (label && snap.label) label.textContent = snap.label;
      renderQuestionExtras(card, l, qi, q, frame.pageId);
      const trace = card.querySelector('.remix-q-trace details');
      if (trace && snap.traceOpen) trace.open = true;
      [...card.querySelectorAll('.answer-option')].forEach((b, j) =>
        b.setAttribute('aria-pressed', snap.pressed[j] || 'false')
      );
    });
    const targetCard = document.querySelector(`main .exercise[data-q-key="${CSS.escape(frame.qKey)}"]`);
    if (targetCard) {
      const bank = targetCard.closest('details.remix-optional-bank');
      if (bank) bank.open = true;
      targetCard.querySelector('.answer-option[aria-pressed="true"]')?.focus({preventScroll: true});
      targetCard.scrollIntoView({ block: 'start' });
    }
  }

  function renderQuestionExtras(card, lessonObj, qIndex, qObj, pageId) {
    const qKey = `${lessonObj.id}/${qIndex}`;
    const fbEl = card.querySelector('.feedback');
    if (!fbEl || !fbEl.textContent.trim()) return;

    // Show line-guide trace AFTER answering (from TRACES dictionary)
    const traces = window.__REMIX_TRACES__ || {};
    if (traces[qKey] && !card.querySelector('.remix-q-trace')) {
      const box = document.createElement('div');
      box.className = 'remix-q-trace';
      box.innerHTML = traces[qKey];
      fbEl.after(box);
    }

    // Show review links after answering
    const reviewMap = window.__REMIX_REVIEW__ || {};
    const targetIds = reviewMap[qKey];
    if (Array.isArray(targetIds) && targetIds.length && !card.querySelector('.remix-review-links')) {
      const d = document.createElement('div');
      d.className = 'actions remix-review-links';
      const p = document.createElement('p');
      p.textContent = '復習する節（本文の説明に戻る）';
      d.append(p);
      targetIds.forEach((tid) => {
        const tl = lessons[idxById.get(tid)];
        if (!tl) return;
        const info = tl.stable_id ? secInfoBySid.get(tl.stable_id) : null;
        const b = document.createElement('button');
        b.type = 'button';
        b.textContent = `${info ? info.secNum : ''} ${tl.title}`.trim();
        b.addEventListener('click', () => openReviewTarget(tid, pageId, qKey));
        d.append(b);
      });
      const anchorEl = card.querySelector('.remix-q-trace') || fbEl;
      anchorEl.after(d);
    }
  }

  function buildExerciseCard(lessonObj, qIndex, qObj, labelTitle, pageId) {
    const qKey = `${lessonObj.id}/${qIndex}`;
    const isOpt = qObj.required === false;
    const sec = document.createElement('section');
    sec.className = 'exercise' + (isOpt ? ' is-optional-exercise' : '');
    sec.dataset.qKey = qKey;
    sec.id = `q-${lessonObj.id}-${qIndex}`.replace(/[^A-Za-z0-9_-]/g, '-');

    const h2 = document.createElement('h2');
    h2.textContent = labelTitle;
    const pill = document.createElement('span');
    pill.className = isOpt ? 'remix-optional-pill' : 'remix-required-pill';
    pill.textContent = isOpt ? '任意・飛ばしてよい' : '必須';
    h2.append(pill);
    sec.append(h2);

    const prevRec = typeof records !== 'undefined' ? records[qKey] : null;
    if (prevRec) {
      const prevEl = document.createElement('p');
      prevEl.className = 'previous-answer';
      const mapSt = { correct: '自力で正解', wrong: '要確認（誤答）', revealed: '解答を確認' };
      prevEl.textContent = `以前の記録：${mapSt[prevRec.status] || prevRec.status}`;
      sec.append(prevEl);
    }

    const qP = document.createElement('p');
    qP.className = 'question-text';
    qP.textContent = qObj.question || '';
    sec.append(qP);

    (qObj.question_code || []).forEach((qc) => {
      if (qc.label) {
        const lbl = document.createElement('div');
        lbl.className = 'label';
        lbl.textContent = (qc.kind === 'record' ? '資料 ' : 'コード ') + qc.label;
        sec.append(lbl);
      }
      const pre = document.createElement('pre');
      pre.className = 'question-code';
      const code = document.createElement('code');
      code.textContent = qc.code;
      pre.append(code);
      sec.append(pre);
    });

    const optsDiv = document.createElement('div');
    optsDiv.className = 'options';
    const fbDiv = document.createElement('div');
    fbDiv.className = 'feedback';
    fbDiv.setAttribute('role', 'status');

    function handleAnswer(choiceIdx, revealed) {
      optsDiv.querySelectorAll('.answer-option').forEach((b, j) => {
        b.setAttribute('aria-pressed', String(!revealed && j === choiceIdx));
      });
      const fbText = (qObj.feedback[choiceIdx] || '').replace(/^正解。/, '');
      if (revealed) {
        fbDiv.textContent = '解答・解説：' + fbText;
      } else {
        fbDiv.textContent = (choiceIdx === qObj.correct ? '正解。' : 'もう一度確認：') + fbText;
      }
      if (typeof records !== 'undefined') {
        const status = revealed ? 'revealed' : choiceIdx === qObj.correct ? 'correct' : 'wrong';
        const first = records[qKey]?.first_status;
        records[qKey] = {
          status,
          ...(qObj.assessment ? { first_status: first || status } : {}),
          ...(qObj.revision ? { revision: qObj.revision } : {}),
        };
        let prevEl = sec.querySelector('.previous-answer');
        if (!prevEl) {
          prevEl = document.createElement('p');
          prevEl.className = 'previous-answer';
          h2.after(prevEl);
        }
        const mapSt = { correct: '自力で正解', wrong: '要確認（誤答）', revealed: '解答を確認' };
        prevEl.textContent = `記録：${mapSt[status]}`;
        try {
          if (typeof persist === 'function') persist();
        } catch (e) {}
      }
      renderQuestionExtras(sec, lessonObj, qIndex, qObj, pageId);
      updateRouteProgress();
    }

    (qObj.options || []).forEach((optText, j) => {
      const wrap = document.createElement('div');
      wrap.className = 'option';
      const span = document.createElement('span');
      span.id = `${sec.id}-opt-${j}`;
      span.textContent = optText;
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'answer-option';
      btn.setAttribute('aria-pressed', 'false');
      btn.setAttribute('aria-labelledby', span.id);
      btn.textContent = '選ぶ';
      btn.addEventListener('click', () => handleAnswer(j, false));
      wrap.append(span, btn);
      optsDiv.append(wrap);
    });

    const revBtn = document.createElement('button');
    revBtn.type = 'button';
    revBtn.className = 'remix-reveal-btn';
    revBtn.textContent = '解答・解説を見る';
    revBtn.addEventListener('click', () => handleAnswer(qObj.correct, true));

    sec.append(optsDiv, fbDiv, revBtn);
    return sec;
  }

  function appendFooterAndGuards(main, page) {
    const cur = lessons[index];
    const route = getActiveRoute();
    const pos = activePage ? route.indexOf(activePage) : route.indexOf(index);
    const footer = document.createElement('footer');

    const prevBtn = document.createElement('button');
    prevBtn.type = 'button';
    prevBtn.textContent = '前へ';
    prevBtn.disabled = pos <= 0;
    prevBtn.addEventListener('click', () => {
      if (pos > 0) {
        const prev = route[pos - 1];
        if (typeof prev === 'number') go(prev);
        else goPage(prev);
      }
    });

    const posLabel = document.createElement('span');
    posLabel.className = 'remix-route-pos';
    if (cur.track === 'python' && pos >= 0) {
      const routeName =
        activePage && activePage.partId === 'B'
          ? '第Ⅱ部（未制作・固定）'
          : ui.mode === 'fast'
          ? (fastPages.includes(activePage) ? '第Ⅰ部 短縮経路' : '第Ⅰ部 通常経路（短縮経路外の参照）')
          : '第Ⅰ部';
      posLabel.textContent = `${routeName} ${pos + 1} / ${route.length}`;
    }

    const curState = states[cur.id] || '未学習';
    const sel = document.createElement('select');
    sel.setAttribute('aria-label', '学習状態');
    ['未学習', '学習済', '理解保留', '要復習'].forEach((s) => {
      const opt = document.createElement('option');
      opt.textContent = s;
      if (s === curState) opt.selected = true;
      sel.append(opt);
    });
    sel.addEventListener('change', () => {
      const val = sel.value;
      if (page && page.sections) {
        page.sections.forEach((sid) => {
          const l = lessons[idxBySid.get(sid)];
          if (l) states[l.id] = val;
        });
      } else {
        states[cur.id] = val;
      }
      try {
        if (typeof persist === 'function') persist();
      } catch (e) {}
      remixNav();
    });

    const nextBtn = document.createElement('button');
    nextBtn.type = 'button';
    nextBtn.className = 'primary';
    nextBtn.textContent = '次へ';
    nextBtn.disabled = pos < 0 || pos >= route.length - 1;
    nextBtn.addEventListener('click', () => {
      if (pos >= 0 && pos < route.length - 1) {
        const nxt = route[pos + 1];
        if (typeof nxt === 'number') go(nxt);
        else goPage(nxt);
      }
    });

    footer.append(prevBtn, posLabel, sel, nextBtn);

    // Part I completion notice at end of Part I or Fast Track
    if (cur.track === 'python' && (!activePage || activePage.partId === 'A') && pos === route.length - 1) {
      const done = document.createElement('section');
      done.className = 'remix-part-complete';
      done.setAttribute('aria-label', '第Ⅰ部修了の案内');
      const h = document.createElement('h2');
      h.textContent =
        ui.mode === 'fast'
          ? '第Ⅰ部 短縮経路の最終ページです'
          : '第Ⅰ部「Pythonとプログラミング」の最終ページです';
      const p = document.createElement('p');
      p.textContent =
        '最終ページへの到達だけでは理解や必須問題の達成を判定できません。学習状態と演習の記録を確認し、必要な箇所を復習してください。第Ⅱ部は未制作の固定参照資産です。';
      const acts = document.createElement('div');
      acts.className = 'remix-part-complete-actions';
      const bTop = document.createElement('button');
      bTop.type = 'button';
      bTop.textContent = '第Ⅰ部の最初へ';
      bTop.addEventListener('click', () => {
        if (route.length) goPage(route[0]);
      });
      acts.append(bTop);
      if (ui.mode === 'fast') {
        const bNorm = document.createElement('button');
        bNorm.type = 'button';
        bNorm.textContent = '通常学習へ切り替える';
        bNorm.addEventListener('click', () => {
          ui.mode = 'normal';
          saveUI();
          render();
        });
        acts.append(bNorm);
      }
      if (part2Pages.length) {
        const bP2 = document.createElement('button');
        bP2.type = 'button';
        bP2.className = 'is-secondary';
        bP2.textContent = '第Ⅱ部（未制作・固定参照資産）を開く';
        bP2.addEventListener('click', () => goPage(part2Pages[0]));
        acts.append(bP2);
      }
      const status = document.createElement('p');
      status.className = 'remix-route-summary';
      done.append(h, p, status, acts);
      main.append(done);
    }

    main.append(footer);
    updateRouteProgress();
  }

  function appendSupplement(art, l) {
    const detail = l.detail || '';
    // Source text is a teaching reference. Keep the useful descriptions,
    // but not internal editorial audit notes or old-edition section indexes.
    const source = (l.source || '').split(/。\s*(?:比較教材と執筆判断は|教育上の採否理由は|旧教材の対応節：)/)[0].trim();
    if (!detail.trim() && !source) return;
    const box = document.createElement('details');
    box.className = 'remix-supplement';
    const summary = document.createElement('summary');
    summary.textContent = '補足説明・参照資料（任意）';
    box.append(summary);
    if (detail.trim()) {
      const content = document.createElement('div');
      content.innerHTML = detail;
      // Legacy-only numeric anchors do not identify a current lesson.
      // Preserve the explanation, not obsolete links to a different edition.
      content.querySelectorAll('a[href^="#lesson/"]').forEach(a => {
        const id = a.getAttribute('href').slice(8);
        if (idxById.has(id) || idxBySid.has(id)) {
          a.addEventListener('click', e => { e.preventDefault(); go(id); });
        } else {
          const para = a.closest('p');
          if (para && /関連する旧教材|旧教材の説明|参照用/.test(para.textContent)) para.remove();
          else a.replaceWith(document.createTextNode(a.textContent));
        }
      });
      if (content.textContent.trim()) box.append(content);
    }
    if (source) {
      const h = document.createElement('p'); h.textContent = '公式資料・関連仕様';
      const refs = document.createElement('p');
      refs.className = 'remix-source-description';
      refs.style.overflowWrap = 'anywhere';
      const urlPattern = /https?:\/\/[^\s、。 ）)<>"']+/g;
      let offset = 0;
      for (const m of source.matchAll(urlPattern)) {
        refs.append(document.createTextNode(source.slice(offset, m.index)));
        const a = document.createElement('a'); a.href = m[0];
        a.textContent = m[0]; a.target = '_blank'; a.rel = 'noopener noreferrer';
        refs.append(a);
        offset = m.index + m[0].length;
      }
      refs.append(document.createTextNode(source.slice(offset)));
      box.append(h, refs);
    }
    art.append(box);
  }

  function renderPart1Page(page) {
    const main = document.getElementById('lesson');
    main.innerHTML = '';
    main.className = 'remix-part1-page';

    if (reviewStack.length) {
      const retBtn = document.createElement('button');
      retBtn.id = 'recovery-back';
      retBtn.type = 'button';
      const top = reviewStack[reviewStack.length - 1];
      const retPage = pageById.get(top.pageId);
      retBtn.textContent = `← 元の問題に戻る（${retPage ? retPage.num + ' ' + retPage.title : top.pageId}）`;
      retBtn.addEventListener('click', returnFromReview);
      main.append(retBtn);
    }

    if (ui.mode === 'fast') {
      const fb = document.createElement('div');
      fb.className = 'remix-fast-banner';
      fb.setAttribute('role', 'status');
      const ft = document.createElement('span');
      ft.textContent = fastPages.includes(page) ? `短縮経路（第Ⅰ部 主要${fastPages.length}ページ・必須${part1RouteStats(fastPages).required}問）を表示中です。通常経路の必須問題をすべて解く経路ではありません。` : '短縮経路外の参照ページです。前へ・次へは通常経路の順序です。復習中は「元の問題に戻る」で短縮経路へ戻れます。';
      const fbtn = document.createElement('button');
      fbtn.type = 'button';
      fbtn.className = 'remix-fast-reset';
      fbtn.textContent = '通常学習へ戻す';
      fbtn.addEventListener('click', () => {
        ui.mode = 'normal';
        saveUI();
        render();
      });
      fb.append(ft, fbtn);
      main.append(fb);
    }

    const eb = document.createElement('div');
    eb.className = 'eyebrow';
    eb.textContent = `${page.partTitle} ／ ${page.chDisplayTitle} ／ ${page.type === 'chapter-check' ? '章末問題' : page.num}`;
    main.append(eb);

    const h1 = document.createElement('h1');
    h1.textContent = page.type === 'chapter-check' ? page.title : `${page.num} ${page.title}`;
    main.append(h1);

    if (page.partIntroHtml) {
      const pWrap = document.createElement('section');
      pWrap.className = 'remix-part-intro';
      pWrap.innerHTML = page.partIntroHtml;
      main.append(pWrap);
    }

    if (page.chIntroHtml) {
      const chBox = document.createElement('section');
      chBox.className = 'remix-chapter-intro';
      chBox.setAttribute('aria-label', `${page.chDisplayTitle}の導入`);
      chBox.innerHTML = `<h2>${esc(page.chDisplayTitle)}の導入</h2>${page.chIntroHtml}`;
      main.append(chBox);
    }

    if (page.pageIntro) {
      const g = document.createElement('div');
      g.className = 'goal';
      g.textContent = page.pageIntro;
      main.append(g);
    }

    // Collect questions across all constituent sections of this Display Page
    const reqQs = [];
    const optQs = [];
    page.sections.forEach((sid) => {
      const l = lessons[idxBySid.get(sid)];
      if (!l) return;
      [l, ...(l.extra_questions || [])].forEach((q, qi) => {
        if (q.required !== false) reqQs.push({ l, qi, q });
        else optQs.push({ l, qi, q });
      });
    });

    const proseDiv = document.createElement('div');
    proseDiv.id = 'lesson-prose';

    if (page.type === 'lesson') {
      page.sections.forEach((sid, subIdx) => {
        const l = lessons[idxBySid.get(sid)];
        if (!l) return;
        const art = document.createElement('article');
        art.className = 'remix-subsec';
        art.id = `sec-${sid}`;
        art.dataset.sid = sid;
        if (page.sections.length > 1) {
          const sh = document.createElement('h2');
          sh.className = 'remix-subsec-heading';
          const snum = document.createElement('span');
          snum.className = 'remix-subsec-num';
          snum.textContent = `${page.num}-${subIdx + 1}`;
          sh.append(snum, document.createTextNode(' ' + l.title));
          art.append(sh);
        }
        const bodyWrap = document.createElement('div');
        bodyWrap.className = 'remix-subsec-body';
        bodyWrap.innerHTML = bodyWithDemo(l);
        art.append(bodyWrap);

        if (l.example) {
          const aside = document.createElement('aside');
          aside.className = 'worked';
          aside.innerHTML = `<div class="label">例の整理</div><p>${l.example}</p>`;
          art.append(aside);
        }
        appendSupplement(art, l);
        proseDiv.append(art);
      });
      main.append(proseDiv);
      // Initialize subsection widgets & visual helpers isolated per subsection
      page.sections.forEach((sid, subIdx) => {
        const l = lessons[idxBySid.get(sid)];
        const art = proseDiv.querySelector(`#sec-${sid}`);
        if (l && art) initSubsectionWidgets(l, art, subIdx);
      });
    } else {
      // Dedicated Chapter-End Page (第n章 章末問題)
      const guideBox = document.createElement('aside');
      guideBox.className = 'worked chapter-assessment-guide';
      guideBox.innerHTML = `<strong>${esc(page.title)}（必須 ${reqQs.length}問 ／ 任意 ${optQs.length}問）</strong>
        <p>この章で身に付けた読解・判断力を一括で確認します。1問ごとのページ送りは不要です。まずは必須問題を順番に解き、任意問題は必要に応じて下から展開してください。答えを見る前に自分なりの予測を立てるのが効果的です。</p>`;
      main.append(guideBox);

      // Keep brief explanatory prose/worked recap inside a collapsible recap toggle on chapter-end pages
      const recapDiv = document.createElement('details');
      recapDiv.className = 'remix-summary-review';
      const recapSum = document.createElement('summary');
      recapSum.textContent = '確認用の例題・要点まとめを開く（問題とは別に見直したいとき）';
      recapDiv.append(recapSum);
      proseDiv.className = 'remix-recap-prose';
      page.sections.forEach((sid, subIdx) => {
        const l = lessons[idxBySid.get(sid)];
        if (!l) return;
        const art = document.createElement('article');
        art.className = 'remix-subsec';
        art.id = `sec-${sid}`;
        art.innerHTML = `<div class="remix-subsec-body">${bodyWithDemo(l)}</div>` +
          (l.example ? `<aside class="worked"><div class="label">例の整理</div><p>${l.example}</p></aside>` : '');
        appendSupplement(art, l);
        proseDiv.append(art);
      });
      recapDiv.append(proseDiv);
      main.append(recapDiv);
      page.sections.forEach((sid, subIdx) => {
        const l = lessons[idxBySid.get(sid)];
        const art = proseDiv.querySelector(`#sec-${sid}`);
        if (l && art) initSubsectionWidgets(l, art, subIdx);
      });
    }

    // Glossary links (1st contextual body prose occurrence across merged Display Page) + single collapsed list
    const uniqueTermKeys = applyPageGlossaryLinks(page, main);
    if (uniqueTermKeys.length) {
      const td = document.createElement('details');
      td.className = 'remix-page-terms';
      const ts = document.createElement('summary');
      ts.textContent = `このページで登場した用語（${uniqueTermKeys.length}語）`;
      const ul = document.createElement('ul');
      ul.className = 'remix-page-terms-list';
      uniqueTermKeys.forEach((k) => {
        const t = terms[k];
        if (!t) return;
        const li = document.createElement('li');
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.textContent = t.name;
        btn.addEventListener('click', () => openDict(k, lessons[page.primaryIdx].id));
        const def = document.createElement('span');
        def.textContent = (t.definition || '').replace(/\s+/g, ' ').trim();
        li.append(btn, def);
        ul.append(li);
      });
      td.append(ts, ul);
      const anchor = page.type === 'lesson' ? proseDiv : main.querySelector('.remix-summary-review');
      if (anchor) anchor.after(td);
      else main.append(td);
    }

    // Render Question Nav Chips (when >= 2 total questions)
    const totalQ = reqQs.length + optQs.length;
    if (totalQ >= 1) {
      const navBox = document.createElement('div');
      navBox.className = 'remix-q-nav';
      navBox.setAttribute('aria-label', '問題一覧');
      const nt = document.createElement('p');
      nt.className = 'remix-q-nav-title';
      nt.textContent = `このページの問題（全${totalQ}問：必須${reqQs.length}・任意${optQs.length}）`;
      const chips = document.createElement('div');
      chips.className = 'remix-q-chips';
      navBox.append(nt, chips);
      main.append(navBox);

      // Render Required Questions first (open directly)
      reqQs.forEach((item, idx) => {
        const label = page.type === 'chapter-check' ? `問題 ${idx + 1}` : `理解確認 ${idx + 1}`;
        const card = buildExerciseCard(item.l, item.qi, item.q, label, page.id);
        main.append(card);
        const cb = document.createElement('button');
        cb.type = 'button';
        cb.textContent = `問${idx + 1}`;
        cb.addEventListener('click', () => card.scrollIntoView({ behavior: 'smooth', block: 'start' }));
        chips.append(cb);
      });

      // Render Optional Questions inside a single collapsible bank (preserving all IDs/history!)
      if (optQs.length) {
        const bank = document.createElement('details');
        bank.className = 'remix-optional-bank';
        const bSum = document.createElement('summary');
        bSum.textContent = `追加の練習・発展問題（任意・${optQs.length}問：飛ばして先へ進めます）`;
        bank.append(bSum);
        optQs.forEach((item, idx) => {
          const card = buildExerciseCard(item.l, item.qi, item.q, `任意問題 ${idx + 1}`, page.id);
          bank.append(card);
          const cb = document.createElement('button');
          cb.type = 'button';
          cb.className = 'is-optional';
          cb.textContent = `任意${idx + 1}`;
          cb.addEventListener('click', () => {
            bank.open = true;
            card.scrollIntoView({ behavior: 'smooth', block: 'start' });
          });
          chips.append(cb);
        });
        main.append(bank);
      }
    }

    // Attach `<details>` line-guide summary toggles (uses existing helper if available)
    if (typeof addDetailToggle === 'function') {
      main.querySelectorAll('summary').forEach(addDetailToggle);
    }

    appendFooterAndGuards(main, page);

    if (pendingAnchorSid) {
      const targetEl = document.getElementById(`sec-${pendingAnchorSid}`);
      pendingAnchorSid = null;
      if (targetEl) {
        for (let el = targetEl.parentElement; el; el = el.parentElement) if (el.tagName === 'DETAILS') el.open = true;
        targetEl.scrollIntoView({ block: 'start' });
      }
    }
  }

  function enhanceLegacyLesson() {
    const cur = lessons[index];
    const main = document.getElementById('lesson');
    if (!cur || !main) return;
    main.classList.remove('remix-part1-page');

    if (activePage && activePage.partId === 'B') {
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
        if (part1Pages.length) goPage(part1Pages[0]);
      });
      p2.append(p2t, p2b);
      main.prepend(p2);

      const eb = main.querySelector('.eyebrow');
      if (eb) eb.textContent = `${activePage.partTitle} ／ ${activePage.chDisplayTitle} ／ ${activePage.num}`;
    }

    // Clean internal labels and override footer prev/next cleanly
    main.querySelectorAll('.eyebrow').forEach((el) => {
      el.textContent = el.textContent.replaceAll('再設計R6', 'Pythonを読む').replaceAll('R7-pilot1', '');
    });

    const footer = main.querySelector('footer');
    if (footer) {
      footer.remove();
      appendFooterAndGuards(main, activePage);
    }
  }

  function goPage(pg, scrollSid) {
    if (!pg) return;
    activePage = pg;
    pendingAnchorSid = scrollSid || null;
    index = pg.primaryIdx;
    if (typeof last !== 'undefined') last[lessons[index].track] = index;
    render();
    try {
      const hash = '#lesson/' + lessons[index].id;
      if (location.hash !== hash) history.pushState(null, '', hash);
    } catch {}
    if (!scrollSid) window.scrollTo(0, 0);
  }

  // Wrap navigation & render globally so search, review, reference, hash routes, and track switches stay unified
  window.nav = remixNav;
  const origRender = window.render;
  window.render = function () {
    const cur = lessons[index];
    if (cur && cur.track === 'python') {
      if (!activePage || !activePage.sections.includes(cur.stable_id)) {
        activePage = cur.stable_id ? pageBySid.get(cur.stable_id) || part1Pages[0] : part1Pages[0];
      }
      if (activePage && activePage.kind === 'part1') {
        remixNav();
        renderPart1Page(activePage);
        return;
      }
    }
    origRender();
    enhanceLegacyLesson();
  };

  const prevGo = window.go;
  window.go = function (target, anchorSid) {
    let i = target;
    if (typeof target === 'string') {
      i = idxBySid.has(target) ? idxBySid.get(target) : idxById.get(target);
      if (idxBySid.has(target) && !anchorSid) anchorSid = target;
    }
    if (!Number.isInteger(i) || !lessons[i]) return;
    const l = lessons[i];
    if (l.track === 'python' && l.stable_id && pageBySid.has(l.stable_id)) {
      goPage(pageBySid.get(l.stable_id), anchorSid || (l.stable_id !== pageBySid.get(l.stable_id).sections[0] ? l.stable_id : null));
      return;
    }
    activePage = null;
    prevGo(i);
  };

  // Expose helper on window for inspection/tests
  window.__REMIX__ = {
    get pages() { return displayPages; },
    get part1Pages() { return part1Pages; },
    get fastPages() { return fastPages; },
    get part2Pages() { return part2Pages; },
    get activePage() { return activePage; },
    goPage,
    goToSid: (sid) => window.go(sid),
  };

  // Initial sync & render for current lesson
  const initCur = lessons[index];
  if (initCur && initCur.track === 'python' && initCur.stable_id && pageBySid.has(initCur.stable_id)) {
    activePage = pageBySid.get(initCur.stable_id);
  }
  window.render();
})();
