(() => {
  const META = __REMIX_META__;
  const ENRICH = __ENRICHMENT_DATA__;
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
  const supplementPages = [];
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
        pageIntro: pg.pageIntro || '',
        sections: sids,
        primaryIdx: idxBySid.get(sids[0]),
      };
      displayPages.push(pageObj);
      part1Pages.push(pageObj);
      chEntry.pages.push(pageObj);
      pageById.set(pageObj.id, pageObj);
      sids.forEach((sid, subIdx) => {
        pageBySid.set(sid, pageObj);
        secInfoBySid.set(sid, { page: pageObj, chNum, secNum: `${pg.num}.${subIdx + 1}` });
      });
    });
    const check = chEntry.pages.at(-1);
    const sup = {...check, id: 'SUP-'+ch.id, num: chNum+'.補', title:'補足学習（任意）', type:'chapter-supplement', sections:[], chapterCheck:check.id};
    displayPages.push(sup); supplementPages.push(sup); chEntry.pages.push(sup); pageById.set(sup.id,sup);
    displayChapters.push(chEntry);
  });

  // Part II Display Pages (B01–B03 unlocked in 3-tier format; B04–B14 strictly frozen at v7)
  const PART2_UNITS = __PART2_UNITS__;
  const PART1_OPT_KEEP = __PART1_OPT_KEEP__;
  const unitByChId = new Map(PART2_UNITS.map((u) => [u.chapterId, u]));
  const B01_REC_KEY = 'py-r8-p2-records-v1';
  let b01Records = {};
  try { b01Records = JSON.parse(localStorage.getItem(B01_REC_KEY) || localStorage.getItem('py-r8-b01-records-v1') || '{}') || {}; } catch { b01Records = {}; }
  const saveB01Records = () => { try { localStorage.setItem(B01_REC_KEY, JSON.stringify(b01Records)); } catch {} };
  const b01ReviewStack = [];

  const part2Meta = META.parts.find((p) => p.id === 'B');
  if (part2Meta) {
    part2Meta.chapters.forEach((ch, chIdx) => {
      const chNum = chIdx + 1;
      const unit = unitByChId.get(ch.id) || null;
      const chEntry = {
        id: ch.id,
        partId: 'B',
        partTitle: part2Meta.title,
        chNum,
        title: ch.title,
        displayTitle: `第${chNum}章 ${ch.title}`,
        introHtml: unit ? unit.chapterIntroHtml : '',
        pages: [],
      };
      if (unit && Array.isArray(unit.pages) && unit.pages.length) {
        unit.pages.forEach((pSpec, pIdx) => {
          const validSids = (pSpec.sections || []).filter((sid) => idxBySid.has(sid) || unit.sections?.[sid]?.virtual);
          if (!validSids.length) return;
          const realSid = validSids.find((sid) => idxBySid.has(sid));
          const firstLi = realSid !== undefined ? idxBySid.get(realSid) : idxBySid.get(ch.sections[0]);
          const pNum = pSpec.num || `${chNum}.${pIdx + 1}`;
          const pageObj = {
            kind: 'part2-unit',
            partId: 'B',
            partTitle: part2Meta.title,
            chId: ch.id,
            chNum,
            chTitle: ch.title,
            chDisplayTitle: chEntry.displayTitle,
            id: pSpec.id || `B-${ch.id}-${pIdx + 1}`,
            num: pNum,
            title: pSpec.title || (realSid ? lessons[firstLi].title : unit.sections[validSids[0]].title),
            pageIntro: pSpec.pageIntro || '',
            type: 'lesson',
            sections: validSids,
            primaryIdx: firstLi,
            preferredTerms: [
              ...(unit.newTerms || []),
              ...validSids.flatMap((sid) => unit.sections?.[sid]?.terms || []),
            ],
          };
          displayPages.push(pageObj);
          part2Pages.push(pageObj);
          chEntry.pages.push(pageObj);
          pageById.set(pageObj.id, pageObj);
          validSids.forEach((sid, subIdx) => {
            pageBySid.set(sid, pageObj);
            const secNum = validSids.length > 1 ? `${pNum}.${subIdx + 1}` : pNum;
            secInfoBySid.set(sid, { page: pageObj, chNum, secNum });
          });
        });
      } else {
        ch.sections.forEach((sid, sIdx) => {
          const li = idxBySid.get(sid);
          if (li === undefined) return;
          const pageObj = {
            kind: unit ? 'part2-unit' : 'part2',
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
            sections: [sid],
            primaryIdx: li,
            preferredTerms: [...(unit?.newTerms || []), ...(unit?.sections?.[sid]?.terms || [])],
          };
          displayPages.push(pageObj);
          part2Pages.push(pageObj);
          chEntry.pages.push(pageObj);
          pageById.set(pageObj.id, pageObj);
          pageBySid.set(sid, pageObj);
          secInfoBySid.set(sid, { page: pageObj, chNum, secNum: pageObj.num });
        });
      }
      if (unit) {
        const firstLi = chEntry.pages[0]?.primaryIdx ?? 0;
        const chkNum = (Array.isArray(unit.pages) && unit.pages.length)
          ? `${chNum}.${chEntry.pages.length + 1}`
          : unit.chapterCheck.num;
        const chkPage = {
          kind: 'part2-check',
          partId: 'B',
          partTitle: part2Meta.title,
          chId: ch.id,
          chNum,
          chTitle: ch.title,
          chDisplayTitle: chEntry.displayTitle,
          id: unit.chapterCheck.id,
          num: chkNum,
          title: unit.chapterCheck.title,
          type: 'chapter-check',
          sections: [],
          primaryIdx: firstLi,
        };
        const supPage = {
          kind: 'part2-supp',
          partId: 'B',
          partTitle: part2Meta.title,
          chId: ch.id,
          chNum,
          chTitle: ch.title,
          chDisplayTitle: chEntry.displayTitle,
          id: unit.supplement.id,
          num: `${chNum}.補`,
          title: '補足学習（任意）',
          type: 'chapter-supplement',
          sections: [],
          chapterCheck: chkPage.id,
          primaryIdx: firstLi,
          preferredTerms: [...(unit?.newTerms || [])],
        };
        displayPages.push(chkPage, supPage);
        part2Pages.push(chkPage, supPage);
        chEntry.pages.push(chkPage, supPage);
        pageById.set(chkPage.id, chkPage);
        pageById.set(supPage.id, supPage);
      }
      displayChapters.push(chEntry);
    });
  }

  let activePage = part1Pages[0] || null;
  let pendingAnchorSid = null;
  const reviewStack = [];

  // UI persistence
  const defaultState = {
    collapsed: false,
    openParts: { A: true, B: false },
    openChapters: { C01: true },
    openPages: {},
  };
  let ui = { ...defaultState };
  try {
    const saved = JSON.parse(localStorage.getItem(UI_KEY) || 'null');
    if (saved && typeof saved === 'object') {
      ui.collapsed = Boolean(saved.collapsed);
      ui.openParts = { A: true, B: false, ...(saved.openParts || {}) };
      ui.openChapters = { ...(saved.openChapters || {}) };
      ui.openPages = { ...(saved.openPages || {}) };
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
      toggleBtn.textContent = '目次';
      toggleBtn.setAttribute('aria-label', open ? '目次を閉じる' : '目次を開く');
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
            if(info?.page?.partId==='A') goPage(info.page,sid); else go(targetIdx);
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
    if (labBtn) {
      const originalLab = labBtn.onclick;
      labBtn.onclick = () => {
        if (document.getElementById('live-python')) {
          document.getElementById('live-python').scrollIntoView({ behavior: 'smooth', block: 'start' });
        } else if (activePage?.type === 'chapter-supplement') {
          go(lessons[activePage.primaryIdx].id);
          document.getElementById('live-python')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
        } else if (originalLab) originalLab.call(labBtn);
      };
    }
    const archBtn = toolbar.querySelector('[data-track="archive"]');
    const mathBtn = toolbar.querySelector('[data-track="math"]');
    const pyBtn = toolbar.querySelector('[data-track="python"]');
    if (archBtn) archBtn.remove();
    if (mathBtn) mathBtn.textContent = '情報数学（独立コース）';

    const normalBtn = document.createElement('button');
    normalBtn.id = 'remix-mode-normal';
    normalBtn.type = 'button';
    normalBtn.textContent = `第Ⅰ部（${part1Pages.length}ページ）`;
    normalBtn.addEventListener('click', () => {
      saveUI();
      if (lessons[index].track !== 'python') switchTrack('python');
      else render();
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
    extra.append(extraSum, extraPanel);

    toolbar.innerHTML = '';
    if (pyBtn) pyBtn.remove();
    toolbar.append(normalBtn, extra);
    // Keep the already-wired original buttons; do not duplicate dialog IDs or handlers.
    const glossaryBtn = document.getElementById('glossary-open');
    if (searchBtn) searchBtn.textContent = '節検索';
    const tools = document.createElement('div');
    tools.className = 'r8-sticky-tools';
    if (searchBtn) tools.append(searchBtn);
    if (glossaryBtn) tools.append(glossaryBtn);
    tools.append(refBtn);
    const more = document.createElement('details');
    more.className = 'r8-tool-more';
    const moreSummary = document.createElement('summary');
    moreSummary.textContent = 'その他';
    const morePanel = document.createElement('div');
    morePanel.className = 'r8-tool-panel';
    for (const b of [recBtn, labBtn]) if (b) {
      morePanel.append(b);
      b.addEventListener('click', () => { more.open = false; });
    }
    more.append(moreSummary, morePanel);
    tools.append(more);
    if (headerBar) headerBar.append(tools);
    document.addEventListener('click', e => { if (!more.contains(e.target)) more.open = false; });
    document.addEventListener('keydown', e => { if(e.key==='Escape' && more.open) { more.open=false; moreSummary.focus(); } });
    const header = headerBar?.closest('header');
    if (header && typeof ResizeObserver !== 'undefined') {
      new ResizeObserver(() => document.documentElement.style.setProperty('--rmx-header-h', header.offsetHeight+'px')).observe(header);
    }
    if (searchBtn) installNumberedSearch(searchBtn);
  }

  function installNumberedSearch(button) {
    const dialog = document.getElementById('section-search');
    const query = document.getElementById('section-query');
    const results = document.getElementById('section-results');
    const normalize = value => String(value ?? '').normalize('NFKC').toLowerCase();
    let cachedCatalog;
    function find() {
      const words = normalize(query.value.trim()).split(/\s+/).filter(Boolean);
      cachedCatalog ||= lessons.map((l, i) => {
        const info = secInfoBySid.get(l.stable_id);
        const number = info?.secNum || l.id;
        const title = normalize(number+' '+l.id+' '+l.title);
        const keys = normalize((l.terms || []).map(k => (terms[k]?.name || '')+' '+(terms[k]?.en || '')).join(' '));
        const template = document.createElement('template'); template.innerHTML=l.body || '';
        const body = normalize(l.goal+' '+template.content.textContent);
        return {l,i,info,number,title,keys,body};
      });
      const catalog=cachedCatalog.map(a=>({...a,score:words.reduce((n,w) => n+(a.title.includes(w)?10:a.keys.includes(w)?4:a.body.includes(w)?1:-1000),0)})).filter(a=>a.score>=0).sort((a,b)=>b.score-a.score || a.i-b.i);
      results.replaceChildren();
      document.getElementById('section-count').textContent = catalog.length+' 件';
      for (const {l,i,info,number} of catalog) {
        const b = document.createElement('button'); b.type='button';
        const title = document.createElement('span'); title.textContent=number+' '+l.title;
        const meta = document.createElement('small'); meta.textContent=(info?.page?.partTitle || (l.track==='math'?'情報数学':'旧資料'))+'｜'+l.goal;
        b.append(title,meta);
        b.onclick=()=>{dialog.close(); if(info?.page?.partId==='A') goPage(info.page,l.stable_id); else go(i);};
        results.append(b);
      }
    }
    // Replace the legacy search binding, retaining the existing dialog and search corpus.
    query.oninput=find;
    button.onclick=()=>{query.value='';find();dialog.showModal();query.focus();};
  }

  function syncModeButtons() {
    const nBtn=document.getElementById('remix-mode-normal');
    if(nBtn){const active=lessons[index]?.track==='python';nBtn.setAttribute('aria-pressed',String(active));nBtn.classList.toggle('remix-mode-active',active);}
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
      const r = part1RouteStats(part1Pages);
      const label = '第Ⅰ部';
      el.textContent = label + ' 学習済 ' + r.done + '/' + r.pages;
      el.title = '表示ページの自己申告学習状態。演習の正答数とは別です。';
    } else if (track === 'python') {
      el.textContent = unitByChId.has(activePage.chId) ? `第Ⅱ部 第${activePage.chNum}章` : '第Ⅱ部（準備中）';
      el.title = '';
    } else {
      const ls = lessons.filter(l => l.track === track);
      el.textContent = (track === 'math' ? '数学' : '旧資料') + ' ' + ls.filter(l => states[l.id] === '学習済').length + '/' + ls.length;
      el.title = '';
    }
    const end = document.querySelector('.remix-route-summary');
    if (end) {
      const r = part1RouteStats(part1Pages);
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
          displayPages.forEach(p => ui.openPages[p.id] = true);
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
            ui.openPages = { [activePage.id]: true };
          }
          saveUI();
          remixNav();
        });
        actions.append(expandAll, curOnly);
        head.append(actions);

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
            note: '第1〜2章は初学者向けに丁寧改訂済み。第3〜8章はまとめ構成で閲覧できます。第9〜14章は順次作成中です。',
          },
        ];
        partDefs.forEach((part) => {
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
            (acc, c) => acc + c.pages.filter(p=>p.type!=='chapter-supplement').length,
            0
          );
          const pSum = document.createElement('summary');
          const pLabel = document.createElement('span');
          pLabel.textContent = part.title;
          const pCount = document.createElement('span');
          pCount.className = 'remix-part-count';
          if (part.id === 'B') {
            pCount.textContent = `第1〜2章 改訂済 / 第3〜8章 閲覧可`;
            pCount.classList.add('is-frozen');
          } else {
            pCount.textContent = `${totalPages}ページ＋補足16`;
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
            const shownPages = ch.pages;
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
              if(pg.type==='chapter-supplement') b.classList.add('is-chapter-supplement');
              if (pg.type === 'chapter-check') b.classList.add('is-chapter-check');
              if (activePage && activePage.id === pg.id) b.setAttribute('aria-current', 'page');

              const num = document.createElement('span');
              num.className = 'remix-sec-num';
              num.textContent = pg.num;
              const txt = document.createElement('span');
              txt.textContent = pg.title;
              b.append(num, txt);

              const allDone = pg.sections.length > 0 && pg.sections.every((sid) => {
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
              if ((pg.partId === 'A' || pg.kind === 'part2-unit') && pg.sections.length) {
                const disclosure = document.createElement('details');
                disclosure.className = 'r8-page-disclosure';
                disclosure.dataset.page = pg.id;
                disclosure.open = Boolean(ui.openPages[pg.id] ?? (activePage?.id === pg.id));
                disclosure.addEventListener('toggle', () => {
                  ui.openPages[pg.id] = disclosure.open; saveUI();
                });
                const summary = document.createElement('summary');
                summary.setAttribute('aria-label', pg.num+' '+pg.title+' の小節を表示');
                summary.textContent = '小節を表示';
                if(activePage?.id===pg.id) summary.classList.add('is-current');
                disclosure.append(summary);
                for (const sid of pg.sections) {
                  const sub = document.createElement('button'); sub.type='button';
                  sub.className='r8-subsec-link'; sub.dataset.sid=sid;
                  const info = secInfoBySid.get(sid);
                  const secTitle = lessons[idxBySid.get(sid)]?.title || unitByChId.get(pg.chId)?.sections?.[sid]?.title || sid;
                  sub.textContent = info.secNum + ' ' + secTitle;
                  sub.addEventListener('click',()=>{goPage(pg,sid);if(isMobile())closeDrawer();});
                  disclosure.append(sub);
                }
                const group = r8el('div','r8-page-group'); group.append(b,disclosure); list.append(group);
              } else list.append(b);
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

  // All dictionary cards are candidates, independently of section-specific term lists.
  // Longest match wins; one card per display page; preserve original visible text.
  const PAGE_TERM_ALIASES = {
  "hex": [
    "16進法",
    "十六進数",
    "16進数",
    "16進表記",
    "十六進表記"
  ],
  "binary": [
    "二進法",
    "2進法",
    "二進数",
    "2進数",
    "二進表現",
    "2進表現",
    "二進"
  ],
  "decimal": [
    "10進法",
    "十進数",
    "10進数"
  ],
  "index_concept": [
    "添字",
    "位置番号"
  ],
  "list_type": [
    "リスト"
  ],
  "dict_type": [
    "辞書"
  ],
  "bytes_type": [
    "バイト列"
  ],
  "float_type": [
    "浮動小数点数",
    "浮動小数点型"
  ],
  "boolean": [
    "真理値",
    "ブール値"
  ],
  "argument": [
    "引数"
  ],
  "loop_r7": [
    "ループ",
    "繰り返し",
    "反復処理"
  ],
  "indentation": [
    "字下げ"
  ],
  "unpacking": [
    "アンパッキング"
  ],
  "aliasing": [
    "参照共有",
    "エイリアス"
  ],
  "mutable": [
    "ミュータブル"
  ],
  "immutable": [
    "イミュータブル"
  ],
  "c11_stack": [
    "コールスタック",
    "呼び出しスタック"
  ],
  "c14_path": [
    "ファイルパス"
  ],
  "result": [
    "実行結果"
  ],
  "type": [
    "データ型"
  ],
  "c16_iterable": [
    "反復可能",
    "反復可能オブジェクト"
  ],
  "c12_global_var": [
    "グローバル変数"
  ],
  "c20_dataclass": [
    "dataclass"
  ],
  "c18_import": [
    "インポート"
  ],
  "c19_serialization": [
    "シリアライズ"
  ],
  "c19_deserialization": [
    "デシリアライズ"
  ],
  "escape_sequence": [
    "エスケープ"
  ],
  "short_circuit": [
    "短絡"
  ],
  "filter_r7": [
    "絞り込み"
  ],
  "expected": [
    "期待値"
  ],
  "parentheses": [
    "括弧",
    "かっこ"
  ],
  "quote": [
    "クォート"
  ]
};
  const PAGE_TERM_EXCEPTIONS = {
    // 明確に異なる日常語・他領域の意味だけを除く。曖昧な場合は利用者の指示によりリンクする。
    c22_body: ['本文'], c26_4_3: ['設定'], c23_row: ['行'], c23_column: ['列'],
    
  };
  function applyPageGlossaryLinks(page, proseRoot) {
    if (!proseRoot || typeof terms === 'undefined' || typeof makeTermLink !== 'function') return [];
    const forbidden = 'h1,h2,h3,h4,h5,h6,summary,pre,svg,button,a,[data-no-term],.demo,.edu-terminal,.exercise,.remix-fast-banner,.remix-part2-notice,.remix-part-complete,.line-guide,.remix-page-terms,.r8-interactive' + ((page.type==='chapter-supplement' || page.kind==='part2-supp') ? '' : ',.r8-faq');
    // 本文を優先。部・章の案内で、実際の本文の初出を消費しない。
    const roots = [...proseRoot.querySelectorAll('#lesson-prose'), ...proseRoot.querySelectorAll('.remix-part-intro,.remix-chapter-intro,.goal,.r8-subsec-goal')];
    const linked = new Set(), linkedLabels = new Set();
    const preferred = new Set([...(page.preferredTerms || []), ...page.sections.flatMap(sid => lessons[idxBySid.get(sid)]?.terms || [])]);
    const labelOf = name => name.replace(/[（(][^）)]*[）)]/g, '').trim();
    const byLabel = new Map();
    const add = (id,label) => {
      if (!label || PAGE_TERM_EXCEPTIONS[id]?.includes(label)) return;
      const old=byLabel.get(label);
      if (!old || (preferred.has(id) && !preferred.has(old))) byLabel.set(label,id);
    };
    for (const [id,t] of Object.entries(terms)) {
      const clean=labelOf(t.name);
      add(id,clean);
      if (clean!==t.name) add(id,t.name);
      // Split alternative Japanese names, and recognize useful parenthesized abbreviations.
      for (const label of clean.split('・')) if (clean.includes('・') && label.length>=2) add(id,label);
      const m=t.name.match(/[（(]([^）)]+)[）)]$/);
      if (m && /^[A-Za-z][A-Za-z0-9_ -]*$/.test(m[1])) add(id,m[1]);
      for (const label of PAGE_TERM_ALIASES[id] || []) add(id,label);
    }
    const canonical = id => byLabel.get(labelOf(terms[id].name)) || id;
    // Reviewed source markers have priority over generic substring matching at the same position.
    const reEscape = s => s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
    const matcher=new RegExp([...byLabel.keys()].sort((a,b)=>b.length-a.length).map(reEscape).join('|'),'g');
    const known = (id,label) => linked.has(canonical(id)) || linkedLabels.has(labelOf(terms[id].name)) || linkedLabels.has(label);
    const link = (id,label) => {
      const b=makeTermLink(id,label);
      b.classList.remove('auto-term'); b.classList.add('reviewed-term');
      linked.add(canonical(id)); linkedLabels.add(labelOf(terms[id].name)); linkedLabels.add(label);
      return b;
    };
    // Pass 1: Prioritize author-marked formal definitions ([data-reviewed-term])
    // so casual mentions earlier on the page (e.g. diagram intros mentioning OS)
    // do not steal the single page-wide link from the actual definition sentence.
    for (const root of roots) {
      root.querySelectorAll('button[data-term]').forEach(b=>b.replaceWith(...b.childNodes));
      for (const mark of [...root.querySelectorAll('[data-reviewed-term]')]) {
        if (!root.contains(mark) || mark.closest(forbidden)) { mark.replaceWith(...mark.childNodes); continue; }
        if (root.id==='lesson-prose' && mark.closest('.r8-subsec-goal')) { mark.replaceWith(...mark.childNodes); continue; }
        if (!mark.closest('p,li,dt,dd,figcaption,td,th,.goal')) { mark.replaceWith(...mark.childNodes); continue; }
        const tid = mark.dataset.reviewedTerm;
        if (terms[tid]) {
          const label = mark.textContent;
          // A reviewed generic marker must not hide an exact specialist term.
          const id = label==='比較演算子' && terms.comparison_operator ? 'comparison_operator' : tid;
          if (!known(id,label)) {
            const button = link(id,label); button.replaceChildren(...mark.childNodes); mark.replaceWith(button);
          } else mark.replaceWith(...mark.childNodes);
        } else {
          mark.replaceWith(...mark.childNodes);
        }
      }
    }
    // Pass 2: Link remaining glossary terms not yet linked in Pass 1 at their first occurrence.
    for (const root of roots) {
      const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
      const nodes=[]; let n;
      while ((n=walker.nextNode())) nodes.push(n);
      for (const node of nodes) {
        const parent=node.parentElement;
        if (!parent || !root.contains(node) || parent.closest(forbidden)) continue;
        if(root.id==='lesson-prose' && parent.closest('.r8-subsec-goal')) continue;
        if (!parent.closest('p,li,dt,dd,figcaption,td,th,.goal')) continue;
        const txt=node.nodeValue || '';
        const inlineCode=parent.closest('code');
        // Code blocks are protected; inline code may link only when the entire token names a card.
        if (inlineCode && (inlineCode.textContent!==txt || !byLabel.has(txt))) continue;
        const frag=document.createDocumentFragment(); let cursor=0;
        matcher.lastIndex=0;
        for (const m of txt.matchAll(matcher)) {
          const label=m[0], pos=m.index, id=byLabel.get(label);
          const before=txt[pos-1]||'', after=txt[pos+label.length]||'';
          if (/^[A-Za-z0-9_]+$/.test(label) && (/[A-Za-z0-9_]/.test(before)||/[A-Za-z0-9_]/.test(after))) continue;
          if (label.length===1 && /[一-龯]/.test(label) && (/[一-龯]/.test(before)||/[一-龯]/.test(after))) continue;
          if (label==='テスト' && /^(の点|点|の合計|平均)/.test(txt.slice(pos+label.length))) continue;
          if (id==='clause' && label==='節' && (page.partId==='B' || /(?:前の|次の|この|各|本|同じ|第\d+|後続|先頭|後半|前半|その|\d+つの)$/.test(txt.slice(0,pos)))) continue;
          if (inlineCode && label!==txt) continue;
          if (known(id,label)) continue;
          frag.append(document.createTextNode(txt.slice(cursor,pos)),link(id,label));
          cursor=pos+label.length;
        }
        if (cursor) { frag.append(document.createTextNode(txt.slice(cursor))); node.replaceWith(frag); }
      }
    }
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
      const parts = qKey.split('/');
      const l = lessons[idxById.get(parts[0])];
      const qi = Number(parts[1]);
      card.querySelector('.feedback').textContent = snap.text;
      const label = card.querySelector('.previous-answer');
      if (label && snap.label) label.textContent = snap.label;
      if (l) {
        const q = qi === 0 ? l : (l.extra_questions || [])[qi - 1];
        if (q) renderQuestionExtras(card, l, qi, q, frame.pageId);
      } else if (card._r8LessonObj && card._r8QObj) {
        renderQuestionExtras(card, card._r8LessonObj, qi, card._r8QObj, frame.pageId);
      }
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

    // Show review links after answering (supports both Part I id map and Part II reviewTargets sids)
    const reviewMap = window.__REMIX_REVIEW__ || {};
    const targetIds = Array.isArray(reviewMap[qKey]) && reviewMap[qKey].length
      ? reviewMap[qKey]
      : (Array.isArray(qObj?.reviewTargets) ? qObj.reviewTargets : []);
    if (targetIds.length && !card.querySelector('.remix-review-links')) {
      const d = document.createElement('div');
      d.className = 'actions remix-review-links';
      const p = document.createElement('p');
      p.textContent = '復習する節（本文の説明に戻る）';
      d.append(p);
      targetIds.forEach((tid) => {
        const lIdx = idxById.has(tid) ? idxById.get(tid) : idxBySid.get(tid);
        const tl = lIdx !== undefined ? lessons[lIdx] : null;
        if (!tl) return;
        const info = tl.stable_id ? secInfoBySid.get(tl.stable_id) : null;
        const b = document.createElement('button');
        b.type = 'button';
        b.textContent = `${info ? info.secNum : ''} ${tl.title}`.trim();
        b.addEventListener('click', () => openReviewTarget(tid, pageId, qKey));
        d.append(b);
      });
      if (d.querySelector('button')) {
        const anchorEl = card.querySelector('.remix-q-trace') || fbEl;
        anchorEl.after(d);
      }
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
    if (lessonObj.id && (lessonObj.id.endsWith('-check') || lessonObj.id.startsWith('P2-'))) {
      qP.innerHTML = qObj.question || '';
    } else {
      qP.textContent = qObj.question || '';
    }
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
      const fbText = (qObj.feedback[choiceIdx] || '').replace(/^正解(?:です[。！!]?|。)\s*/, '');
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

    sec._r8LessonObj = lessonObj;
    sec._r8QObj = qObj;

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
      h.textContent = '第Ⅰ部「Pythonとプログラミング」の最終ページです';
      const p = document.createElement('p');
      p.textContent =
        '最終ページへの到達だけでは理解や必須問題の達成を判定できません。学習状態と演習の記録を確認し、必要な箇所を復習してください。続けて第Ⅱ部「ソフトウェア開発とAI協働」へ進めます。';
      const acts = document.createElement('div');
      acts.className = 'remix-part-complete-actions';
      const bTop = document.createElement('button');
      bTop.type = 'button';
      bTop.textContent = '第Ⅰ部の最初へ';
      bTop.addEventListener('click', () => {
        if (route.length) goPage(route[0]);
      });
      acts.append(bTop);
      if (part2Pages.length) {
        const bP2 = document.createElement('button');
        bP2.type = 'button';
        bP2.className = 'is-secondary';
        bP2.textContent = '第Ⅱ部を開く';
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

  function normalizeMutabilityDom(root) {
    if (!root) return;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
    let node;
    while ((node = walker.nextNode())) {
      const parent = node.parentElement;
      if (parent && parent.closest('pre,code')) continue;
      let t = node.nodeValue;
      if (!t || (!t.includes('可変') && !t.includes('不可変') && !t.includes('不変'))) continue;
      t = t
        .replace(/可変長/g, '__VARLEN__')
        .replace(/不変条件/g, '__INVARIANT__')
        .replace(/不可変/g, 'イミュータブル')
        .replace(/可変と不変/g, 'ミュータブルとイミュータブル')
        .replace(/可変性/g, 'ミュータブル性')
        .replace(/不変性/g, 'イミュータブル性')
        .replace(/可変な既定値|可変既定値|可変の既定値/g, 'ミュータブルな既定値')
        .replace(/可変(?:な|の)?(対象|オブジェクト|リスト|辞書|集合|型|値|データ|入れ物|組み込み型|Python組み込み型)/g, 'ミュータブルな$1')
        .replace(/不変(?:な|の)?(対象|オブジェクト|タプル|シーケンス|整数|文字列|集合型|型|値|データ|入れ物)/g, 'イミュータブルな$1')
        .replace(/(整数|文字列|タプル|リスト|辞書|集合)は可変/g, '$1はミュータブル')
        .replace(/(整数|文字列|タプル)([はも])不変/g, '$1$2イミュータブル')
        .replace(/(性質を|性質が|対象が)可変/g, '$1ミュータブル')
        .replace(/(性質を|性質が|対象が)不変/g, '$1イミュータブル')
        .replace(/可変(です|であれば|であり|なら|でも|として|か|かを|かどうか)/g, 'ミュータブル$1')
        .replace(/（可変([：）])/g, '（ミュータブル$1')
        .replace(/（不変([：）])/g, '（イミュータブル$1')
        .replace(/不変とハッシュ/g, 'イミュータブルとハッシュ')
        .replace(/要素が不変/g, '要素がイミュータブル')
        .replace(/自身が不変/g, '自身がイミュータブル')
        .replace(/__VARLEN__/g, '可変長')
        .replace(/__INVARIANT__/g, '不変条件');
      if (t !== node.nodeValue) node.nodeValue = t;
    }
  }

  function stripLegacyRefsHtml(root) {
    if (!root) return;
    // Remove entire paragraphs that only index old-edition sections
    root.querySelectorAll('p').forEach((p) => {
      const txt = (p.textContent || '').trim();
      if (/^(?:関連する?旧教材|旧教材の)/.test(txt)) {
        p.remove();
        return;
      }
      if (/旧教材/.test(p.innerHTML)) {
        // Strip only sentences referencing 旧教材 while preserving real Python explanation
        const cleaned = p.innerHTML
          .replace(/関連する?旧教材[^。]*。?/g, '')
          .replace(/[^。<>]*(?:<a[^>]*>[^<]*旧教材[^<]*<\/a>|旧教材の[^。]*)[^。]*。/g, '')
          .replace(/<a[^>]*>[^<]*旧教材[^<]*<\/a>/g, '')
          .trim();
        if (!cleaned || !cleaned.replace(/<[^>]+>/g, '').trim()) p.remove();
        else p.innerHTML = cleaned;
      }
    });
  }

  function appendSupplement(art, l) {
    const detail = l.detail || '';
    const source = (l.source || '').split(/。\s*(?:比較教材と執筆判断は|教育上の採否理由は|旧教材の対応節：)/)[0].trim();
    if (!detail.trim() && !source) return;
    const content = document.createElement('div');
    if (detail.trim()) {
      content.innerHTML = detail;
      content.querySelectorAll('a[href^="#lesson/"]').forEach(a => {
        const id = a.getAttribute('href').slice(8);
        if (/旧教材/.test(a.textContent || '')) {
          a.remove();
        } else if (idxById.has(id) || idxBySid.has(id)) {
          a.addEventListener('click', e => { e.preventDefault(); go(id); });
        } else {
          a.replaceWith(document.createTextNode(a.textContent));
        }
      });
      stripLegacyRefsHtml(content);
      normalizeMutabilityDom(content);
    }
    const hasDetail = content.textContent.trim().length > 0;
    if (!hasDetail && !source) return;
    const box = document.createElement('details');
    box.className = 'remix-supplement';
    const summary = document.createElement('summary');
    summary.textContent = '補足メモ・公式資料（任意）';
    box.append(summary);
    if (hasDetail) box.append(content);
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


  function r8el(tag, cls, str) {const el=document.createElement(tag); if(cls)el.className=cls;if(str!==undefined)el.textContent=str;return el;}
  function r8button(text, onClick) {const b=r8el('button','',text);b.type='button';b.addEventListener('click',onClick);return b;}
  function appendQA(parent,pairs,expanded=false) {
    if(!pairs?.length)return;
    for(const [q,a] of pairs){
      const box=r8el('details','r8-faq');box.open=expanded;
      box.append(r8el('summary','','Q. '+q),r8el('p','',a));parent.append(box);
    }
  }
  function renderSupplementPage(page){
    if (running) stopPython();
    const main=document.getElementById('lesson');main.replaceChildren();main.className='remix-part1-page r8-supplement-page';
    main.append(r8el('div','eyebrow',page.partTitle+' ／ '+page.chDisplayTitle),r8el('h1','','第'+page.chNum+'章 補足学習（任意）'),
      r8el('p','goal','このページは、第'+page.chNum+'章の内容をもっと詳しく・基礎から確認したい方のための独立した読み物です。初めて出てくる言葉も順番に説明していますので、気になる項目だけ選んで読んでも、上から順に読んでも構いません（学習進捗・必須問題の対象外）。'));
    const list=r8el('section','r8-supplement-questions');list.id='lesson-prose';
    const topics=ENRICH.details?.[page.chId]||[];
    if(topics.length){
      const toc=r8el('nav','r8-detail-toc');toc.setAttribute('aria-label','詳細補足の目次');
      toc.append(r8el('h2','','詳細補足の目次'));
      for(const t of topics)toc.append(r8button(t.title,()=>goSupplementTopic(page.chId,t.id)));
      list.append(toc);
      for(const t of topics){
        const article=r8el('article','r8-detail-topic');article.id='supp-'+t.id;
        article.append(r8el('h2','',t.title));
        const content=r8el('div','r8-detail-content');content.innerHTML=t.html;article.append(content);
        const links=r8el('div','r8-detail-links');
        for(const sid of t.sids){const info=secInfoBySid.get(sid);if(info){const st=lessons[idxBySid.get(sid)]?.title||unitByChId.get(info.page.chId)?.sections?.[sid]?.title||sid;links.append(r8button('本文 '+info.secNum+' '+st,()=>goPage(info.page,sid)));}}
        article.append(links);list.append(article);
      }
    }else appendQA(list,ENRICH.chapters[page.chId]||[],true);
    main.append(list);
    normalizeMutabilityDom(list);
    const uniqueTermKeys = applyPageGlossaryLinks(page,main);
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
      list.after(td);
    }
    const ch=displayChapters.find(c=>c.id===page.chId&&c.partId==='A');
    const links=r8el('section','r8-supplement-jumps');links.append(r8el('h2','','本文へ戻る'));
    for(const p of ch.pages.filter(p=>p.type==='lesson'))links.append(r8button(p.num+' '+p.title,()=>goPage(p)));
    main.append(links);
    const check=pageById.get(page.chapterCheck),pos=part1Pages.indexOf(check);
    const foot=r8el('footer');foot.append(r8button('章末問題へ戻る',()=>goPage(check)));
    if(part1Pages[pos+1])foot.append(r8button('次の章へ',()=>goPage(part1Pages[pos+1])));main.append(foot);
    updateRouteProgress();
    const topicId=location.hash.split('/')[2];
    if(topicId&&topics.some(t=>t.id===topicId))document.getElementById('supp-'+topicId)?.scrollIntoView({block:'start'});
  }
  function goSupplementTopic(chId,topicId){
    const p=pageById.get('SUP-'+chId);
    if(!p||!(ENRICH.details?.[chId]||[]).some(t=>t.id===topicId))return;
    history.pushState(null,'','#supplement/'+chId+'/'+topicId);
    followSupplement();
  }
  function mountTrace(parent, spec){
    const [title,prompt,label,lines,steps]=spec;const block=r8el('section','r8-interactive r8-trace');
    block.append(r8el('h3','',title),r8el('p','',prompt),r8el('div','r8-trace-label',label));
    const code=r8el('div','r8-trace-lines');const items=lines.map((line,i)=>{const el=r8el('div','r8-trace-line');el.append(r8el('span','r8-line-number',String(i+1)),r8el('code','',line));code.append(el);return el;});block.append(code);
    const controls=r8el('div','r8-trace-controls');let i=0;
    const independent = ['目的','表記','入力ケース','テスト入力','候補','入力パターン'].includes(label);
    const caseButtons=[]; if(independent){block.classList.add('r8-trace-comparison');lines.forEach((line,j)=>{const b=r8button(line,()=>{i=j;redraw();});caseButtons.push(b);});}
    const pos=r8el('span','r8-trace-pos'),state=r8el('div','r8-trace-state'),explanation=r8el('p','r8-trace-explanation');state.setAttribute('aria-live','polite');
    function redraw(){const [line,result,desc]=steps[i];items.forEach((el,j)=>{el.classList.toggle('is-current',j===line);if(j===line)el.setAttribute('aria-current','step');else el.removeAttribute('aria-current');});pos.textContent=(i+1)+' / '+steps.length;state.replaceChildren();for(const part of result.split('｜'))state.append(r8el('span','r8-state-item',part));explanation.textContent=desc;prev.disabled=i===0;next.disabled=i===steps.length-1;caseButtons.forEach((b,j)=>b.setAttribute('aria-pressed',String(j===i)));}
    const prev=r8button('戻る',()=>{i=Math.max(0,i-1);redraw();}),next=r8button('次の段階',()=>{i=Math.min(steps.length-1,i+1);redraw();}),reset=r8button('最初から',()=>{i=0;redraw();});
    if(independent)controls.append(...caseButtons);else controls.append(prev,pos,next,reset);block.append(controls,state,explanation,r8el('p','r8-model-note','教材用の固定例を順に表示します。実際にPythonを実行する機能ではありません。'));parent.append(block);redraw();
  }
  function mountOldCase(parent, entry) {
    const block=r8el('details','r8-interactive r8-old-case');block.append(r8el('summary','','例を切り替えて確かめる（'+entry.cases.length+'例）'));
    const controls=r8el('label','','例を選ぶ '),select=r8el('select');entry.cases.forEach((c,i)=>{const op=r8el('option','',c.label);op.value=i;select.append(op);});controls.append(select);
    const guide=r8el('p','r8-old-guide'),visual=r8el('div','r8-old-visual'),answer=r8el('p','r8-old-answer');
    function redraw(){const c=entry.cases[Number(select.value)];guide.textContent=c.guide||'';visual.innerHTML=c.visual;answer.textContent=c.explanation||'';
      // Prevent copied SVG IDs from colliding with other examples.
      const prefix='r8-'+entry.key.replaceAll('.','-')+'-';
      for(const e of visual.querySelectorAll('[id]')){const id=e.id;e.id=prefix+id;for(const el of visual.querySelectorAll('*'))for(const attr of [...el.attributes]){if(attr.value==='#'+id)el.setAttribute(attr.name,'#'+prefix+id);else if(attr.value.includes('url(#'+id+')'))el.setAttribute(attr.name,attr.value.replaceAll('url(#'+id+')','url(#'+prefix+id+')'));}}
      if(typeof decorateEducationalVisuals==='function')decorateEducationalVisuals(visual);
    }
    select.addEventListener('change',redraw);block.append(controls,guide,visual,answer);parent.append(block);redraw();
  }
function restoredFirstDemo(kind,d) {
        let out = s => (d.querySelector('output').textContent = s);
        if (kind === 'fixedflow') {
          let stage=0;
          d.innerHTML='<div class="label">操作図解｜120円専用の会計道具</div><p>単価120円は道具に設定済みです。本数を選び、次の段階で内部の計算と表示を順に確認します。「—」はまだ表示していない状態です。</p><label>本数 <select class="r8-fixed-qty"><option>1</option><option>2</option><option selected>3</option><option>4</option><option>5</option></select></label><div class="edu-checkout"><div class="edu-device-title">飲み物の会計</div><p>設定済みの単価：120円</p><div class="edu-receipt"><span>注文本数</span><strong class="r8-fixed-count"></strong><span>合計金額</span><strong class="r8-fixed-total"></strong></div></div><div class="actions"><button type="button" class="r8-fixed-next">次の段階</button><button type="button" class="r8-fixed-reset">最初に戻る</button></div><output aria-live="polite"></output><p class="screen-note">会計処理の模型です。Pythonを実際に実行するものではありません。</p>';
          const qty=d.querySelector('.r8-fixed-qty'), next=d.querySelector('.r8-fixed-next');
          function redraw(){
            const q=Number(qty.value);
            d.querySelector('.r8-fixed-count').textContent=q+' 本';
            d.querySelector('.r8-fixed-total').textContent=stage===2?String(120*q)+' 円':'—';
            out(['入力：本数 '+q+' を受け取った。','処理：120 × '+q+' = '+120*q+'。まだ合計金額は表示していない。','出力：計算結果 '+120*q+' 円が表示された。'][stage]);
            next.disabled=stage===2;
          }
          qty.onchange=()=>{stage=0;redraw();};
          next.onclick=()=>{stage=Math.min(2,stage+1);redraw();};
          d.querySelector('.r8-fixed-reset').onclick=()=>{stage=0;redraw();};redraw();
        }
        if (kind === 'radix') {
          const bits=Array(8).fill(0);bits[0]=1;bits[7]=1;
          d.innerHTML='<div class="label">操作図解｜8ビットと十六進数</div><p>上段は各桁の重みです。下段の0・1を押すとその桁が変わります。左4桁と右4桁をそれぞれ十六進数1桁として読み、十進数の値と比べてください。</p><div class="r8-radix-row" style="display:flex;gap:.25rem;flex-wrap:wrap"></div><output aria-live="polite"></output><p class="screen-note">符号なし8ビットの位取りの模型です。Pythonの整数型の容量を8ビットに限定するものではありません。</p>';
          const row=d.querySelector('.r8-radix-row'), buttons=[];
          for(let i=0;i<8;i++){
            const cell=r8el('div');cell.append(r8el('div','',String(2**(7-i))));
            const b=r8button('0',()=>{bits[i]=1-bits[i];redraw();});b.setAttribute('aria-label','重み '+2**(7-i)+' のビット');cell.append(b);row.append(cell);buttons.push(b);
          }
          function redraw(){
            buttons.forEach((b,i)=>{b.textContent=bits[i];b.setAttribute('aria-pressed',String(!!bits[i]));});
            const n=bits.reduce((v,b)=>2*v+b,0), h=n.toString(16).toUpperCase().padStart(2,'0');
            out('二進数：'+bits.slice(0,4).join('')+' '+bits.slice(4).join('')+' ／ 十六進数：'+h+' ／ 十進数：'+n+'（'+bits.map((b,i)=>b?2**(7-i):0).filter(Boolean).join(' + ').replace(/^$/,'0')+'）');
          }redraw();
        }
        if (kind === 'flow') {
          d.innerHTML =
            '<div class="label">操作図解｜個数を変える</div><p>単価120円のまま個数を変えます。</p><label>個数 <select id="r8-first-qty"><option>1</option><option>2</option><option selected>3</option><option>4</option></select></label><output></output>';
          let f = () => {
            let q = Number(d.querySelector('select').value);
            out(`入力：120円・${q}個
処理：120 × ${q}
出力：${120 * q}円`);
          };
          d.querySelector('select').onchange = f;
          f();
        }
        if (kind === 'code' || kind === 'modes' || kind === 'test') {
          let items =
            kind === 'code'
              ? [
                  ['print(120 * 3)', '360'],
                  ['print(120 * 4)', '480'],
                ]
              : kind === 'modes'
                ? [
                    ['2 + 3', '（画面出力なし）'],
                    ['print(2 + 3)', '5'],
                  ]
                : [
                    ['print(120 + 3)', '123（期待結果360と不一致）'],
                    ['print(120 * 3)', '360（期待結果360と一致）'],
                  ];
          d.innerHTML =
            '<div class="label">確認済みの実行結果</div><p class="screen-note">あらかじめPythonで検証した結果を再現する表示です。この画面で実際にPythonを実行しているわけではありません。</p><div class="actions">' +
            items
              .map((x, i) => `<button data-i="${i}">${esc(x[0])}</button>`)
              .join('') +
            '</div><output>コードを選ぶと結果が表示されます。</output>';
          d.querySelectorAll('button').forEach(
            b => (b.onclick = () => out(items[Number(b.dataset.i)][1]))
          );
        }
        if (kind === 'photo') {
          let state=0;
          const thumb=(edited,label)=>'<figure class="edu-photo"><svg viewBox="0 0 100 60" width="100" height="60" role="img" aria-label="'+label+'"><rect width="100" height="60" fill="'+(edited?'#c9e7fa':'#70899f')+'"/><circle cx="77" cy="17" r="8" fill="'+(edited?'#ffdf82':'#b7ad79')+'"/><path d="M0 55L28 17L49 42L66 25L100 60H0Z" fill="'+(edited?'#629475':'#385849')+'"/></svg><figcaption>'+label+'</figcaption></figure>';
          d.innerHTML='<div class="label">写真を開く・加工する・保存する</div><p>画像の絵は写真データの目印です。保存済みファイルと作業中の画像を比べてください。</p><div class="edu-photo-areas"><section><h4>ストレージ（保存済み）</h4><div id="r8-first-disk"></div></section><section><h4>メモリ（作業中）</h4><div id="r8-first-ram"></div></section></div><div class="actions"><button id="r8-first-photo-next"></button><button id="r8-first-photo-reset">最初に戻る</button></div><output aria-live="polite"></output>';
          const f=()=>{
            d.querySelector('#r8-first-disk').innerHTML=thumb(false,'元画像')+(state===3?thumb(true,'加工後の画像'):'');
            d.querySelector('#r8-first-ram').innerHTML=state===0?'<p>まだ開いていない</p>':thumb(state>=2,state>=2?'加工後の画像':'元画像');
            const next=d.querySelector('#r8-first-photo-next');next.textContent=['開く','加工する','別名で保存','完了'][state];next.disabled=state===3;
            out(['元画像はストレージに保存されています。','元画像を作業用のメモリに読み出しました。','メモリにある画像の明るさを変えました。元の保存ファイルは変わりません。','加工後の画像を別のファイルとしてストレージに保存しました。'][state]);
          };
          d.querySelector('#r8-first-photo-next').onclick=()=>{state=Math.min(3,state+1);f()};
          d.querySelector('#r8-first-photo-reset').onclick=()=>{state=0;f()};f();
        }
        if (kind === 'bits') {
          let bits = [0, 0];
          d.innerHTML =
            '<div class="label">操作図解｜2ビットの記録</div><p>二つの記録欄を押すと0と1が入れ替わります。電灯の規則と色の規則を比較します。</p><div class="bitrow"><button aria-label="左のビット" id="r8-first-b0"></button><button aria-label="右のビット" id="r8-first-b1"></button></div><div class="two"><div><b>電灯の規則</b><span id="r8-first-lamps"></span></div><div><b>色の規則</b><span id="r8-first-color"></span> <span class="swatch" id="r8-first-swatch"></span></div></div><output></output>';
          let f = () => {
            bits.forEach((v, i) => {
              let b = d.querySelector('#r8-first-b' + i);
              b.textContent = v;
              b.setAttribute('aria-pressed', String(!!v));
            });
            let n = bits[0] * 2 + bits[1];
            d.querySelector('#r8-first-lamps').textContent = bits
              .map(v => (v ? '点灯' : '消灯'))
              .join('・');
            d.querySelector('#r8-first-color').textContent = ['白', '赤', '青', '黒'][n];
            d.querySelector('#r8-first-swatch').style.background = [
              'white',
              '#d95a50',
              '#3a75c9',
              '#222',
            ][n];
            out(`記録：${bits.join('')}（2ビット）`);
          };
          bits.forEach(
            (_, i) =>
              (d.querySelector('#r8-first-b' + i).onclick = () => {
                bits[i] = 1 - bits[i];
                f();
              })
          );
          f();
        }
      }


  function appendEnrichment(art,sid){
    const oopAdd = ENRICH.oopAdditions?.[sid];
    if (oopAdd && oopAdd.html) {
      const box = r8el('section', 'r8-oop-guide');
      const h = r8el('h3', 'r8-oop-guide-title', oopAdd.title);
      const body = r8el('div', 'r8-oop-guide-body');
      body.innerHTML = oopAdd.html;
      box.append(h, body);
      art.append(box);
    }
    const firstKinds={run:['photo'], 'data-flow':['flow'], expect:['fixedflow'], 'number-model':['bits','radix']}[sid] || [];
    for(const kind of firstKinds){const box=r8el('details','r8-interactive r8-old-case');box.open=true;const content=r8el('div','r8-c2-content');box.append(r8el('summary','','操作図解を開く'),content);art.append(box);restoredFirstDemo(kind,content);box.querySelector('summary').textContent=content.querySelector('.label')?.textContent||'操作図解';}
    if(ENRICH.faqs[sid]?.length){const faq=r8el('div','r8-inline-faq');appendQA(faq,ENRICH.faqs[sid]);art.append(faq);}
    if(ENRICH.widgets[sid])mountTrace(art,ENRICH.widgets[sid]);
    for(const entry of ENRICH.legacy[sid]||[])mountOldCase(art,entry);
    for(const kind of ENRICH.c2[sid]||[]){const box=r8el('details','r8-interactive r8-old-case');const content=r8el('div','r8-c2-content');box.append(r8el('summary','','操作図解を開く'),content);art.append(box);restoredChapter2Demo(kind,content);const title=content.querySelector('.label')?.textContent;if(title)box.querySelector('summary').textContent=title;}
  }

  function restoredChapter2Demo(kind,d) {
        const e=esc, prefix='r8-'+kind+'-';
        const code = s => `<pre><code>${e(s)}</code></pre>`;
        const panel = (name, text) =>
          `<div><b>${e(name)}</b><span>${e(text)}</span></div>`;
        const tbl = (headers, rows) =>
          `<table><thead><tr>${headers.map(x => `<th>${e(x)}</th>`).join('')}</tr></thead><tbody>${rows.map(r => `<tr>${r.map(x => `<td>${e(String(x))}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
        function init(title, desc, controls) {
          d.innerHTML = `<div class="label">操作図解｜${title}</div><p>${desc}</p><div class="actions">${controls}</div><div id="${prefix}c2-visual"></div><output aria-live="polite"></output><p class="screen-note">教材用のシミュレーション。固定のコード例を用い、Pythonの実行や構文解析をこの画面で行うものではありません。</p>`;
        }
        const sel = (id, items) =>
          `<label>${id === 'choice' ? '例を選ぶ' : id === 'qty' ? '個数' : '切り替え'} <select id="${prefix}${id}">${items.map((x, i) => `<option value="${i}">${e(x)}</option>`).join('')}</select></label>`;
        const btn = (id, label) =>
          `<button type="button" id="${prefix}${id}">${label}</button>`;
        const $ = s => d.querySelector(s.startsWith('#') ? '#'+prefix+s.slice(1) : s),
          vis = h => { $('#c2-visual').innerHTML = h; decorateEducationalVisuals(d); },
          out = t => ($('output').textContent = t);
        function choose(title, desc, items, render) {
          init(
            title,
            desc,
            sel(
              'choice',
              items.map(x => x[0])
            )
          );
          function f() {
            render(items[+$('#choice').value]);
          }
          $('#choice').onchange = f;
          f();
        }
        function step(title, desc, items, render) {
          let i = 0;
          init(
            title,
            desc,
            btn('prev-step', '戻る') +
              btn('next-step', '次の段階') +
              btn('reset-step', '最初に戻る')
          );
          function f() {
            render(items[i], i);
            $('#prev-step').disabled = i === 0;
            $('#next-step').disabled = i === items.length - 1;
          }
          $('#prev-step').onclick = () => {
            i = Math.max(0, i - 1);
            f();
          };
          $('#next-step').onclick = () => {
            i = Math.min(items.length - 1, i + 1);
            f();
          };
          $('#reset-step').onclick = () => {
            i = 0;
            f();
          };
          f();
        }
        if (kind === 'c2grammar' || kind === 'c2errors') {
          let cases =
            kind === 'c2grammar'
              ? [
                  ['print(120 * 3)', '受理される', '360', '目的通り'],
                  [
                    'print(120 * )',
                    '受理されない',
                    'SyntaxError',
                    '掛ける数がない',
                  ],
                  ['print(120 + 3)', '受理される', '123', '掛け算ではない'],
                ]
              : [
                  [
                    'print(120 * )',
                    '受理されない',
                    'SyntaxError',
                    '構文の問題',
                  ],
                  [
                    'print(120 / 0)',
                    '受理される',
                    'ZeroDivisionError',
                    '実行時の問題',
                  ],
                  ['print(120 + 3)', '受理される', '123', '目的との不一致'],
                  ['print(120 * 3)', '受理される', '360', '目的通り'],
                ];
          choose(
            '書き方と動作の比較',
            'コードを選び、構文として成立するか、どんな値を表示するかを比較します。この操作図では120と3を掛けて360を表示することが目的です。',
            cases,
            x => {
              vis(
                code(x[0]) +
                  `<div class="two">${panel('構文', x[1])}${panel('出力またはエラー', x[2])}</div>`
              );
              out(x[3]);
            }
          );
          return;
        }
        if (kind === 'c2tokens') {
          const cases = [
            [
              'total = 360',
              ['total', '=', '360'],
              ['名前', '記号', '整数リテラル'],
              true,
              'total = 360\nprint(total)',
              '360',
            ],
            [
              'total=360',
              ['total', '=', '360'],
              ['名前', '記号', '整数リテラル'],
              true,
              'total=360\nprint(total)',
              '360',
            ],
            [
              'to tal = 360',
              ['to', 'tal', '=', '360'],
              ['名前', '名前', '記号', '整数リテラル'],
              false,
              'to tal = 360\nprint(total)',
              'SyntaxError',
            ],
            [
              'total == 120',
              ['total', '==', '120'],
              ['名前', '比較演算子', '整数リテラル'],
              true,
              'total = 120\nprint(total == 120)',
              'True',
            ],
            [
              'total = = 120',
              ['total', '=', '=', '120'],
              ['名前', '記号', '記号', '整数リテラル'],
              false,
              'total = 120\nprint(total = = 120)',
              'SyntaxError',
            ],
          ];
          choose(
            '空白・トークン・構文・実行結果',
            '例を選ぶと文字の区切り、構文上の成立可否、試験用コードの結果が対応して表示されます。',
            cases,
            x => {
              vis(
                code(x[0]) +
                  `<div class="token-cards">${x[1].map((v, i) => `<div><code>${e(v)}</code><small>${e(x[2][i])}</small></div>`).join('')}</div><div class="two">${panel('主要トークン数', String(x[1].length))}${panel('構文', x[3] ? '成立' : '不成立')}</div><p class="small">実行するコード全体（下の実験欄でも確認可能）</p>` +
                  code(x[4])
              );
              out(
                '実行結果：' +
                  x[5] +
                  '。' +
                  (!x[3]
                    ? '名前や記号が別々のトークンとして読まれても、正しい構文になるとは限りません。'
                    : '有効なコードです。')
              );
            }
          );
          return;
        }
        if (kind === 'c2word') {
          choose(
            '記述の分類',
            'コード上の記述を一つ選び、何を指定しているか確かめます。',
            [
              ['price', '識別子', '名前の表記'],
              ['if', 'キーワード', '条件による処理選択の記法'],
              ['120', '整数リテラル', '整数120を直接指定'],
              ['"120"', '文字列リテラル', '1・2・0という文字列を直接指定'],
              ['"price"', '文字列リテラル', 'priceという文字列を直接指定'],
              [
                '3items',
                '識別子として不適切',
                '数字から始まるため一つの識別子にならない',
              ],
            ],
            x => {
              vis(
                code(x[0]) +
                  `<div class="two">${panel('分類', x[1])}${panel('役割', x[2])}</div>`
              );
              out(x[2]);
            }
          );
          return;
        }
        if (kind === 'c2operator') {
          choose(
            '演算の対象と演算子',
            '左右の数を120と3に固定し、演算子だけを変更します。',
            [
              ['+', '足し算', '123'],
              ['*', '掛け算', '360'],
              ['-', '引き算', '117'],
              ['==', '等しいか比較', 'False'],
            ],
            x => {
              vis(
                `<div class="three">${panel('左の被演算子', '120')}${panel('演算子', x[0])}${panel('右の被演算子', '3')}</div>` +
                  code('120 ' + x[0] + ' 3')
              );
              out(x[1] + ' → ' + x[2]);
            }
          );
          return;
        }
        if (kind === 'c2eval' || kind === 'c2atoms') {
          let a =
            kind === 'c2eval'
              ? [
                  ['120 * 3 + 200', '360 + 200', '560'],
                  ['360 + 200', '足し算', '560'],
                  ['560', '数を直接指定', '560'],
                  ['"560"', '文字列を直接指定', '文字列「560」'],
                ]
              : [
                  ['120', '数を直接指定', '整数120'],
                  ['price', '名前を調べる', '整数120'],
                  ['"price"', '文字列を直接指定', '文字列「price」'],
                  ['price == 120', '等しいか比較', 'True'],
                  ['price == 80', '等しいか比較', 'False'],
                ];
          choose(
            '式と評価結果',
            '式を選ぶと、その記述、評価の内容、得られる値が別々に示されます。名前priceを使う例では、priceは120を指しているものとします。',
            a,
            x => {
              vis(
                `${code(x[0])}<p>評価：${e(x[1])}</p><p><strong>得られる値：${e(x[2])}</strong></p>`
              );
              out(
                '評価結果：' +
                  x[2] +
                  '。通常のファイルではこの式だけで画面に出力されません。'
              );
            }
          );
          return;
        }
        if (kind === 'c2tree') {
          let mode = 0,
            i = 0;
          init(
            '式の階層と値の組み合わせ',
            '最上段の記号が全体の演算です。二本の枝は、その演算に使う左側と右側の式を示します。さらに枝が分かれる場合は、その部分も二つの式からできています。枝は実行順を示しません。「次の段階」を押すと内側の計算の値、次に全体の値を表示します。',
            sel('choice', ['2 + 3 * 4', '(2 + 3) * 4']) +
              btn('next-step', '次の段階') +
              btn('reset-step', '最初に戻る')
          );
          function f() {
            const s = mode
              ? ['(2 + 3) * 4', '*', '2 + 3', '+', '2', '3', '4', '5', '20']
              : ['2 + 3 * 4', '+', '3 * 4', '*', '3', '4', '2', '12', '14'];
            const tx=(x,y,v)=>'<text x="'+x+'" y="'+y+'" text-anchor="middle" font-size="19" class="edu-mono">'+e(v)+'</text>';
            const branch=(x,y,a,b)=>'<path class="edu-line" d="M'+x+' '+y+'L'+a+' '+b+'"/>';
            const cx=mode?85:265;
            const diagram='<div class="edu-canvas"><svg viewBox="0 0 350 160" width="350" height="160" role="img" aria-label="式の構文木">'+tx(175,22,s[1])+branch(165,29,85,67)+branch(185,29,265,67)+tx(85,85,mode?s[3]:s[6])+tx(265,85,mode?s[6]:s[3])+branch(cx-5,93,cx-45,130)+branch(cx+5,93,cx+45,130)+tx(cx-45,149,s[4])+tx(cx+45,149,s[5])+'</svg></div>';
            vis(code(s[0])+diagram+(i>=1?'<p>部分式 '+e(s[2])+' の値：'+s[7]+'</p>':'')+(i===2?'<p><strong>全体の値：'+s[8]+'</strong></p>':''));
            out(
              [
                `構造：${mode ? '足し算が掛け算の左側に含まれる。' : '掛け算が足し算の右側に含まれる。'}`,
                `内側の式 ${s[2]} の値は${s[7]}。`,
                `全体の値は${s[8]}。`,
              ][i]
            );
            $('#next-step').disabled = i === 2;
          }
          $('#choice').onchange = () => {
            mode = +$('#choice').value;
            i = 0;
            f();
          };
          $('#next-step').onclick = () => {
            i = Math.min(i + 1, 2);
            f();
          };
          $('#reset-step').onclick = () => {
            i = 0;
            f();
          };
          f();
          return;
        }
        if (kind === 'c2call') {
          let i = 0;
          init(
            '関数へ渡す値と戻り値',
            '文字列を選びます。コードの下の区画は一つの文字を表します。最初は文字列を指定した状態です。次の段階でlenが数を返し、その次にprintが画面に表示します。',
            sel('choice', ['apple', 'cat', 'banana']) +
              btn('next-step', '次の段階') +
              btn('reset-step', '最初に戻る')
          );
          function f() {
            let s = ['apple', 'cat', 'banana'][+$('#choice').value],
              n = s.length;
            vis(
              code(`print(len("${s}"))`) +
                `<div class="edu-letters">${Array.from(s).map(ch=>'<span>'+e(ch)+'</span>').join('')}</div><p>${i>=1?'lenの戻り値：'+n:'文字列を指定した段階'}</p><div class="edu-terminal"><span>画面出力</span><pre>${i>=2?n:'（まだ表示なし）'}</pre></div>`
            );
            out(
              [
                `文字列${s}を指定しています。`,
                `lenが${n}を返しました。`,
                `printが${n}を表示しました。`,
              ][i]
            );
            $('#next-step').disabled = i === 2;
          }
          $('#choice').onchange = () => {
            i = 0;
            f();
          };
          $('#next-step').onclick = () => {
            i = Math.min(i + 1, 2);
            f();
          };
          $('#reset-step').onclick = () => {
            i = 0;
            f();
          };
          f();
          return;
        }
        if (kind === 'c2failure') {
          choose(
            '式の構造は同じでも結果は変わる',
            '参加者数を選ぶとコードの1行目だけが変わります。左の枠は2行目の割り算の式の分類、右は評価で得られた値または例外の名前です。',
            [
              ['3人', '3', '400.0'],
              ['4人', '4', '300.0'],
              ['0人', '0', 'ZeroDivisionError'],
            ],
            x => {
              vis(
                code(`people = ${x[1]}\nprint(1200 / people)`) +
                  `<div class="two">${panel('式の分類', '除算式')}${panel('結果', x[2])}</div>`
              );
              out(
                x[1] === '0'
                  ? '評価は失敗しますが、除算式であることは変わりません。'
                  : '正常に評価されます。'
              );
            }
          );
          return;
        }
        if (
          kind === 'c2statements' ||
          kind === 'c2print' ||
          kind === 'c2bind'
        ) {
          const cfg =
            kind === 'c2statements'
              ? {
                  title: '4文を順に実行する',
                  desc: '次の段階を押すと文を一つずつ実行します。強調された行は直前に実行した文です。左の枠の矢印は名前を使うと得られる値を示し、右の枠は画面出力を示します。',
                  lines: [
                    'price = 120',
                    'quantity = 3',
                    'total = price * quantity',
                    'print(total)',
                  ],
                  states: [
                    ['実行前', 'なし', 'まだ実行していない'],
                    ['price → 120', 'なし', '価格に名前を付けた'],
                    ['price → 120、quantity → 3', 'なし', '個数に名前を付けた'],
                    [
                      'price → 120、quantity → 3、total → 360',
                      'なし',
                      '合計の値をtotalに関連付けた',
                    ],
                    [
                      'price → 120、quantity → 3、total → 360',
                      '360',
                      'totalが指す値を出力した',
                    ],
                  ],
                }
              : kind === 'c2print'
                ? {
                    title: '戻り値と出力を別々に見る',
                    desc: '左の枠はresultから得られる値、右の枠は画面に表示された内容です。result → Noneの矢印は名前との対応を示します。',
                    lines: ['result = print(360)', 'print(result)'],
                    states: [
                      ['resultと値の対応はまだない', 'なし', 'まだ実行していない'],
                      [
                        'result → None',
                        '360',
                        '360を出力し、printの戻り値Noneをresultに関連付けた',
                      ],
                      [
                        'result → None',
                        '360\nNone',
                        'resultが指すNoneを出力した',
                      ],
                    ],
                  }
                : {
                    title: '右辺の評価と再束縛',
                    desc: '1行目の代入が終わった状態から始めます。左の枠のstock → 5は名前stockから整数5を得られることを表します。右辺の計算の後で名前との対応を変更し、最後に画面へ出力します。',
                    lines: ['stock = 5', 'stock = stock - 1', 'print(stock)'],
                    states: [
                      ['stock → 5', 'なし', '準備：1行目は実行済み'],
                      [
                        'stock → 5（右辺の値は4）',
                        'なし',
                        'stock - 1を評価。まだstockは5を指す',
                      ],
                      ['stock → 4', 'なし', '右辺の値4に再束縛した'],
                      ['stock → 4', '4', '4を出力した'],
                    ],
                  };
          step(cfg.title, cfg.desc, cfg.states, (x, i) => {
            let active =
              kind === 'c2bind' ? (i === 0 ? 0 : i === 3 ? 2 : 1) : i - 1;
            vis(
              `<div class="code-steps">${cfg.lines.map((s, j) => `<div class="${j === active ? 'active-row' : ''}"><code>${e(s)}</code></div>`).join('')}</div><div class="two">${panel('名前と値の対応', x[0])}${panel('画面出力', x[1])}</div>`
            );
            out(x[2]);
          });
          return;
        }
        if (kind === 'c2if') {
          choose(
            '複合文の内側と外側',
            '在庫数を変更します。青い行はifの条件に従う文です。実行されるかどうかは条件の結果で決まります。',
            [
              ['在庫3', '3', true],
              ['在庫0', '0', false],
            ],
            x => {
              vis(
                '<div class="edu-code-scroll"><div class="edu-code-group">'+['stock = '+x[1],'if stock > 0:','    print("販売できます")','print("確認終了")'].map((s,i)=>'<div class="'+(i===2?'edu-controlled':'')+'"><span class="edu-lineno">'+(i+1)+'</span><code>'+e(s)+'</code></div>').join('')+'</div></div><p>条件：'+(x[2]?'True（3行目を実行）':'False（3行目を飛ばす）')+'</p>'
              );
              out('画面出力：\n' + (x[2] ? '販売できます\n' : '') + '確認終了');
            }
          );
          return;
        }
        if (kind === 'c2layers') {
          choose(
            '同じコードを三つの観点から見る',
            '字句・構文・実行を切り替えてください。字句では枠がトークンを表し、構文では枝がコードの構成を表します。実行では計算と名前との対応を確認します。',
            [['字句'], ['構文'], ['実行']],
            x => {
              if (x[0] === '字句') {
                vis(
                  code('total = 120 * 3') +
                    `<div class="token-cards">${['total', '=', '120', '*', '3'].map(v => `<div><code>${v}</code></div>`).join('')}</div>`
                );
                out('5個の主要トークン。枠は文字のまとまり。');
              } else if (x[0] === '構文') {
                vis(
                  `<div class="edu-canvas"><svg viewBox="0 0 330 156" width="330" height="156" role="img" aria-label="代入文の構文木"><text x="165" y="22" text-anchor="middle">代入</text><path class="edu-line" d="M150 28L70 60 M180 28L250 60"/><text x="70" y="80" text-anchor="middle" class="edu-mono">total</text><text x="250" y="80" text-anchor="middle" class="edu-mono">*</text><path class="edu-line" d="M245 88L205 128 M255 88L295 128"/><text x="205" y="145" text-anchor="middle" class="edu-mono">120</text><text x="295" y="145" text-anchor="middle" class="edu-mono">3</text></svg></div>`
                );
                out('枝は構成関係を示します。totalは代入先、*の左右は掛け算の式です。');
              } else {
                vis(
                  `<p>右辺を評価：120 × 3 = 360</p><p>名前totalを評価すると整数360を得られる状態になります。</p>`
                );
                out('代入文を実行するとtotalから360を得られます。この文だけでは画面に表示しません。');
              }
            }
          );
          return;
        }
        if (kind === 'c2lines') {
          choose(
            '行の数と文の数',
            '左の枠は元の物理行の数、右の枠は文法上のまとまりです。最上位とは別の文の内部に含まれない文を指します。ifの例ではBの行頭の空白と出力を比べます。',
            [
              [
                '括弧内の改行',
                'total = (\n    120 * 3\n    + 200\n)',
                '4行',
                '1論理行・1代入文',
                '出力なし',
              ],
              [
                'セミコロン',
                'price = 120; quantity = 3',
                '1行',
                '1論理行・2代入文',
                '出力なし',
              ],
              [
                'Bがifの外',
                'if False:\n    print("A")\nprint("B")',
                '3行',
                '最上位にif文と式文',
                'B',
              ],
              [
                'Bがifの内',
                'if False:\n    print("A")\n    print("B")',
                '3行',
                '最上位にif文のみ',
                '出力なし',
              ],
            ],
            x => {
              vis(
                code(x[1]) +
                  `<div class="two">${panel('物理行', x[2])}${panel('構文のまとまり', x[3])}</div>`
              );
              out('実行結果：' + x[4]);
            }
          );
          return;
        }
        if (kind === 'c2equals') {
          choose(
            '似ている記号・異なる役割',
            '各例は独立しています。開始時にはstockが2を指します。',
            [
              ['stock = 5', '代入文', '該当なし', '5', 'なし'],
              ['stock == 5', '比較式', 'False', '2', 'なし'],
              ['(stock := 5)', '代入式', '5', '5', 'なし'],
              [
                'print(5, end="!")',
                '呼び出し式',
                'None',
                '2',
                '5!（改行なし）',
              ],
            ],
            x => {
              vis(
                code(x[0]) +
                  tbl(
                    ['観点', '結果'],
                    [
                      ['構文上の分類', x[1]],
                      ['式の評価結果', x[2]],
                      ['stockの参照先', x[3]],
                      ['画面出力', x[4]],
                    ]
                  )
              );
              out(x[1] + '。記号の役割は記述全体の文脈で判断します。');
            }
          );
          return;
        }
        if (kind === 'c2paren' || kind === 'c2comments') {
          let a =
            kind === 'c2paren'
              ? [
                  ['(2 + 3)', 'グループ化', '5', 'なし'],
                  ['len("abc")', '呼び出し式', '3', 'なし'],
                  ['print(2 + 3)', '呼び出し式', 'None', '5'],
                  ['(2, 3)', 'タプルの表記', '(2, 3)', 'なし'],
                ]
              : [
                  ['# print(5)', 'コメント', '該当なし', 'なし'],
                  ['"print(5)"', '文字列リテラル', '文字列print(5)', 'なし'],
                  ['print("print(5)")', '呼び出し式', 'None', 'print(5)'],
                  ['print(5)', '呼び出し式', 'None', '5'],
                  ['print("# hello")', '呼び出し式', 'None', '# hello'],
                ];
          choose(
            kind === 'c2paren' ? '括弧の役割' : '文字と実行されるコード',
            '記述を選び、構文上の分類、評価結果、通常のファイルでの出力を確認します。',
            a,
            x => {
              vis(
                code(x[0]) +
                  tbl(
                    ['観点', '結果'],
                    [
                      ['構文・役割', x[1]],
                      ['式の値', x[2]],
                      ['画面出力', x[3]],
                    ]
                  )
              );
              out('表示と式の値は別々に確認します。');
            }
          );
          return;
        }
        if (kind === 'c2review') {
          init(
            'AI生成コードを検証する',
            '個数と版を選びます。期待する合計、名前totalの参照先、画面出力を比較します。',
            sel('choice', ['旧版', '修正版']) +
              sel('qty', ['3', '4']) +
              btn('run-code', '確認する')
          );
          function f() {
            let good = +$('#choice').value === 1,
              n = [3, 4][+$('#qty').value],
              v = n * 120;
            vis(
              code(
                `price = 120\nquantity = ${n}\ntotal = ${good ? 'price * quantity' : 'print(price * quantity)'}\nprint(total)`
              ) +
                tbl(
                  ['観点', '期待', '実際'],
                  [
                    ['totalの参照先', v, good ? v : 'None'],
                    ['表示', String(v), good ? String(v) : v + ' と None'],
                  ]
                )
            );
            out(
              good
                ? '一致：名前と出力の両方が期待通り。'
                : '不一致：表示の値を戻り値と混同している。'
            );
          }
          $('#run-code').onclick = f;
          $('#choice').onchange = () => {
            vis('');
            out('条件を変更しました。「確認する」を押してください。');
          };
          $('#qty').onchange = $('#choice').onchange;
          f();
          return;
        }
        throw new Error('Unknown Chapter 2 demo: ' + kind);
      }

  function appendSubsectionHeading(art,l,sid) {
    const h = r8el('h2','remix-subsec-heading');
    h.append(r8el('span','remix-subsec-num',secInfoBySid.get(sid).secNum),document.createTextNode(' '+l.title));
    art.append(h);
    if(l.goal) art.append(r8el('p','r8-subsec-goal','到達目標：'+l.goal));
  }
  function appendRealExample(art,l) {
    if (!l.example) return;
    const redundant = l.example.startsWith('この節の到達目標：') &&
      l.example.slice('この節の到達目標：'.length).trim() === (l.goal || '').trim();
    if(redundant) return;
    const aside = r8el('aside','worked');
    aside.innerHTML='<div class="label">例の整理</div><p>'+l.example+'</p>';
    art.append(aside);
  }

  // A merged display page has one real Python runner, with the original lesson examples.
  const mergedRunnerChoice = new Map();
  function mountMergedRunner(page, main) {
    const eligible = page.sections.filter(sid => examples[lessons[idxBySid.get(sid)]?.id]?.length);
    if (!eligible.length) return;
    const host = r8el('div', 'r8-merged-runner');
    const label = r8el('label', '', '実験する小節');
    label.htmlFor = 'live-section';
    const select = document.createElement('select');
    select.id = 'live-section';
    for (const sid of eligible) {
      const l = lessons[idxBySid.get(sid)];
      select.add(new Option(secInfoBySid.get(sid).secNum + ' ' + l.title, sid));
    }
    const selected = pendingAnchorSid && eligible.includes(pendingAnchorSid) ? pendingAnchorSid :
      (eligible.includes(mergedRunnerChoice.get(page.id)) ? mergedRunnerChoice.get(page.id) : eligible[0]);
    select.value = selected;
    const anchor = document.createElement('div');
    anchor.hidden = true;
    host.append(label, select, anchor);
    main.append(host);
    function show() {
      if (running) stopPython();
      host.querySelector('#live-python')?.remove();
      mergedRunnerChoice.set(page.id, select.value);
      mountRunner(idxBySid.get(select.value), anchor);
    }
    select.addEventListener('change', show);
    show();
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
      g.className = 'goal r8-page-intro';
      g.textContent = page.pageIntro;
      main.append(g);
    }

    // Collect questions across all constituent sections of this Display Page
    const reqQs = [];
    const optQs = [];
    const optKeepMap = (typeof PART1_OPT_KEEP !== 'undefined' && PART1_OPT_KEEP) ? PART1_OPT_KEEP : null;
    const allowOpt = optKeepMap && Array.isArray(optKeepMap[page.id]) ? new Set(optKeepMap[page.id]) : null;
    page.sections.forEach((sid) => {
      const l = lessons[idxBySid.get(sid)];
      if (!l) return;
      [l, ...(l.extra_questions || [])].forEach((q, qi) => {
        if (q.required !== false) reqQs.push({ l, qi, q });
        else if (!allowOpt || allowOpt.has(`${l.id}/${qi}`)) optQs.push({ l, qi, q });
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
        appendSubsectionHeading(art, l, sid);
        const bodyWrap = document.createElement('div');
        bodyWrap.className = 'remix-subsec-body';
        bodyWrap.innerHTML = bodyWithDemo(l);
        stripLegacyRefsHtml(bodyWrap);
        art.append(bodyWrap);
        appendRealExample(art,l);
        appendEnrichment(art,sid);
        appendSupplement(art, l);
        normalizeMutabilityDom(art);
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
        art.dataset.sid = sid;
        appendSubsectionHeading(art,l,sid);
        const bodyWrap = r8el('div','remix-subsec-body');
        bodyWrap.innerHTML=bodyWithDemo(l); stripLegacyRefsHtml(bodyWrap); art.append(bodyWrap);
        appendRealExample(art,l);
        appendEnrichment(art,sid);
        appendSupplement(art, l);
        normalizeMutabilityDom(art);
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

    // Keep the existing real Python facility below the prose and above exercises.
    mountMergedRunner(page, main);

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

    if(page.type==='chapter-check'){const box=document.createElement('aside');box.className='r8-chapter-supplement-link';box.innerHTML='<h2>章の補足学習（任意）</h2><p>本文で扱い切れなかった区別・例外・疑問を詳しく確認できます。先に進んでも構いません。</p>';const b=document.createElement('button');b.type='button';b.textContent='補足学習を開く';b.addEventListener('click',()=>goPage(pageById.get('SUP-'+page.chId)));box.append(b);main.append(box);}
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
      p2t.textContent = '第Ⅱ部のこの章は現在、初学者向けに順次改訂中です。';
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

  function mountB01Widget(container, widget) {
    if (!widget) return;
    const box = r8el('section', 'r8-b01-widget');
    box.append(r8el('h3', '', widget.title), r8el('p', '', widget.desc));
    if (widget.kind === 'process-sim') {
      const state = { p1: 4, p2: 4, saved: 4 };
      const controls = r8el('div', 'r8-b01-controls');
      const grid = r8el('div', 'r8-b01-grid');
      const out = r8el('div', 'r8-b01-output');
      const b1 = r8button('プロセス①を +1 実行', () => { state.p1 += 1; draw('プロセス①の RAM（PID 1042）だけが増えました。ストレージの app.py とプロセス②は不変です。', 'is-ok'); });
      const b2 = r8button('プロセス②を +1 実行', () => { state.p2 += 1; draw('プロセス②の RAM（PID 2088）だけが増えました。同じファイルからでもメモリは分離されます。', 'is-ok'); });
      const bw = r8button('①の結果を data.txt へ保存', () => { state.saved = state.p1; draw(`ストレージ上の data.txt へ count = ${state.saved} を永続化しました（電源を切っても残ります）。`, 'is-ok'); });
      const br = r8button('両プロセスを終了して再起動', () => { state.p1 = 4; state.p2 = 4; draw('再起動しました。RAM上の変化は消え app.py（count = 4）から始まりますが、保存した data.txt は残っています。', ''); });
      controls.append(b1, b2, bw, br);
      function draw(msg, cls) {
        grid.innerHTML =
          `<div class="r8-b01-card"><strong>ストレージ（SSD・永続）</strong><code>app.py: count = 4</code><br><code>data.txt: saved = ${state.saved}</code></div>` +
          `<div class="r8-b01-card"><strong>プロセス①（RAM・PID 1042）</strong><code>count = ${state.p1}</code><br><small>OSが割り当てた仮想記憶領域</small></div>` +
          `<div class="r8-b01-card"><strong>プロセス②（RAM・PID 2088）</strong><code>count = ${state.p2}</code><br><small>①とは完全に隔離された別領域</small></div>`;
        out.className = 'r8-b01-output ' + (cls || '');
        out.textContent = msg;
      }
      draw('初期状態：どちらのプロセスもストレージの app.py から count = 4 を読み込んでいます。');
      box.append(controls, grid, out);
    } else if (widget.kind === 'path-sim') {
      const files = new Set(['/work/shop/main.py', '/work/shop/data/sales.csv', '/work/trial/data/sales.csv']);
      const secretFiles = new Set(['/work/secret.txt', '/secret.txt']);
      const cwds = ['/work/shop', '/work/shop/data', '/work/trial', '/work', '/'];
      const inputs = ['data/sales.csv', '../trial/data/sales.csv', '../../trial/data/sales.csv', '/work/shop/data/sales.csv', './sales.csv', '../../secret.txt'];
      const controls = r8el('div', 'r8-b01-controls');
      const l1 = r8el('label', '', '作業ディレクトリ (cwd): ');
      const selCwd = document.createElement('select'); selCwd.id = 'b01-cwd-select';
      cwds.forEach((c) => selCwd.add(new Option(c, c)));
      l1.append(selCwd);
      const l2 = r8el('label', '', '指定したパス: ');
      const selPath = document.createElement('select'); selPath.id = 'b01-path-select';
      inputs.forEach((p) => selPath.add(new Option(p, p)));
      l2.append(selPath);
      const l3 = r8el('label', '', '基準: ');
      const selMode = document.createElement('select'); selMode.id = 'b01-base-select';
      selMode.add(new Option('作業ディレクトリ (open(p))', 'cwd'));
      selMode.add(new Option('main.py基準 (Path(__file__).parent / p)', 'file'));
      l3.append(selMode);
      controls.append(l1, l2, l3);
      const out = r8el('div', 'r8-b01-output');
      function resolvePosix(cwd, rel) {
        const parts = (rel.startsWith('/') ? rel : (cwd.replace(/\/+$/, '') + '/' + rel)).split('/');
        const stack = [];
        for (const seg of parts) {
          if (!seg || seg === '.') continue;
          if (seg === '..') { if (stack.length) stack.pop(); }
          else stack.push(seg);
        }
        return '/' + stack.join('/');
      }
      function update() {
        const base = selMode.value === 'file' ? '/work/shop' : selCwd.value;
        const raw = selPath.value;
        const abs = resolvePosix(base, raw);
        const ok = files.has(abs);
        const leaked = secretFiles.has(abs);
        out.className = 'r8-b01-output ' + (ok ? 'is-ok' : 'is-err');
        const mode = raw.startsWith('/') ? '絶対パス（基準に依存しない）' : (selMode.value === 'file' ? '相対パス（main.py がある /work/shop 基準）' : '相対パス（cwd 基準で解決）');
        const tail = leaked
          ? '⚠ パストラバーサル警告！.. により許可領域 (/work/shop) の外にある /work/secret.txt へ脱出しました。resolve().is_relative_to() で拒否すべきです。'
          : (ok ? '存在する目標ファイルに到達します。' : 'FileNotFoundError：この位置には sales.csv が存在しません。');
        out.innerHTML = `<strong>${esc(mode)}</strong><br>解決結果：<code>${esc(abs)}</code><br>${esc(tail)}`;
      }
      selCwd.addEventListener('change', update);
      selPath.addEventListener('change', update);
      selMode.addEventListener('change', update);
      update();
      box.append(controls, out);
    } else if (widget.kind === 'shell-sim') {
      const initShell = () => ({
        cwd: '/work',
        code: 0,
        files: { '/work/README.md': '売上プロジェクト', '/work/shop/sales.py': 'print("合計売上: 480円")' },
        log: ['$ # 模擬シェル：ボタンまたは入力欄でコマンドを実行できます（実PCには触れません）'],
        missions: { redirectOut: false, redirectErr: false },
      });
      let st = initShell();
      const wrap = r8el('div', 'r8-git-lab');
      const missionsEl = r8el('div', 'r8-git-missions');
      const quickRow = r8el('div', 'r8-b01-controls');
      const cmdRow = r8el('div', 'r8-git-cmd-row');
      const cmdInput = document.createElement('input');
      cmdInput.type = 'text';
      cmdInput.className = 'r8-git-cmd-input';
      cmdInput.placeholder = '例: cd shop / python sales.py > out.txt / echo $?';
      cmdInput.setAttribute('aria-label', '模擬シェルコマンド入力欄');
      const runBtn = r8button('実行', () => { runCmd(cmdInput.value); cmdInput.value = ''; });
      runBtn.className = 'r8-git-cmd-run';
      cmdInput.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); runCmd(cmdInput.value); cmdInput.value = ''; } });
      cmdRow.append(cmdInput, runBtn);
      const grid = r8el('div', 'r8-b01-grid');
      const term = r8el('pre', 'r8-git-term');
      const out = r8el('div', 'r8-b01-output');

      function render(msg, cls) {
        missionsEl.innerHTML =
          `<div class="r8-git-mission ${st.missions.redirectOut ? 'is-done' : ''}">${st.missions.redirectOut ? '✅' : '☐'} 課題1: shop で python sales.py &gt; out.txt を実行</div>` +
          `<div class="r8-git-mission ${st.missions.redirectErr ? 'is-done' : ''}">${st.missions.redirectErr ? '✅' : '☐'} 課題2: --bad のエラーを 2&gt; err.log で分離し echo $? を確認</div>`;
        const fileList = Object.keys(st.files).filter((k) => k.startsWith(st.cwd + '/')).map((k) => k.slice(st.cwd.length + 1)).filter((n) => !n.includes('/')).join(', ') || '（ファイルなし）';
        const codeBadge = st.code === 0 ? `<span class="r8-git-badge is-clean">0 (成功)</span>` : `<span class="r8-git-badge is-modified">${st.code} (失敗)</span>`;
        grid.innerHTML =
          `<div class="r8-b01-card"><strong>現在の場所 (cwd)</strong><code>${esc(st.cwd)}</code></div>` +
          `<div class="r8-b01-card"><strong>直前の終了コード</strong>${codeBadge}</div>` +
          `<div class="r8-b01-card"><strong>現在地のファイル</strong><code>${esc(fileList)}</code></div>`;
        term.textContent = st.log.slice(-12).join('\n');
        term.scrollTop = term.scrollHeight;
        out.className = 'r8-b01-output ' + (cls || (st.code === 0 ? 'is-ok' : 'is-err'));
        out.textContent = msg;
      }
      function runCmd(raw) {
        const cmd = raw.trim().replace(/\s+/g, ' ');
        if (!cmd) return;
        st.log.push(`$ ${cmd}`);
        if (cmd === 'pwd') {
          st.code = 0; st.log.push(st.cwd); render('現在の作業ディレクトリ（cwd）を表示しました。', 'is-ok');
        } else if (cmd === 'ls' || cmd === 'dir') {
          st.code = 0;
          const entries = new Set();
          Object.keys(st.files).forEach((k) => {
            if (k.startsWith(st.cwd + '/')) entries.add(k.slice(st.cwd.length + 1).split('/')[0]);
          });
          st.log.push([...entries].join('  ') || '(空)');
          render('現在フォルダ内の一覧を表示しました。', 'is-ok');
        } else if (cmd === 'cd shop') {
          if (st.cwd === '/work') { st.cwd = '/work/shop'; st.code = 0; render('/work/shop へ移動しました。', 'is-ok'); }
          else { st.code = 1; st.log.push('cd: shop: No such file or directory'); render('すでに shop 内にいるため shop/shop は見つかりません。', 'is-err'); }
        } else if (cmd === 'cd ..') {
          if (st.cwd === '/work/shop') { st.cwd = '/work'; st.code = 0; render('1つ上の /work へ戻りました。', 'is-ok'); }
          else { st.code = 0; render('この模擬環境の上限は /work です。'); }
        } else if (cmd === 'echo $PATH' || cmd === 'where python') {
          st.code = 0;
          st.log.push('/work/shop/.venv/bin:/usr/local/bin:/usr/bin:/bin');
          render('PATH は左（上）から順に探索されます。最初に見つかった python が起動します。', 'is-ok');
        } else if (cmd === 'echo $?' || cmd === '$LASTEXITCODE') {
          st.log.push(String(st.code));
          if (st.files['/work/shop/err.log']) st.missions.redirectErr = true;
          render(`直前のコマンドの終了コードは ${st.code} です（0＝成功、0以外＝失敗）。`, st.code === 0 ? 'is-ok' : 'is-err');
        } else if (cmd.startsWith('python sales.py')) {
          if (st.cwd !== '/work/shop') {
            st.code = 2; st.log.push("python: can't open file 'sales.py': [Errno 2] No such file or directory");
            render('現在地が /work なので sales.py が見つかりません。先に cd shop を実行してください。', 'is-err'); return;
          }
          if (cmd.includes('--bad')) {
            st.code = 1;
            const errMsg = "ValueError: --bad は未対応のオプションです";
            if (cmd.includes('2> err.log')) {
              st.files['/work/shop/err.log'] = errMsg;
              st.log.push('（標準エラー出力を err.log へ保存しました。画面は静かですが終了コードは 1!）');
              render('stderr(2番)を err.log へ分離できました！echo $? で終了コード 1 を確認しましょう。', 'is-err');
            } else {
              st.log.push(errMsg);
              render('標準エラー出力にメッセージが出ました。2> err.log を付けるとファイルへ分離できます。', 'is-err');
            }
          } else {
            st.code = 0;
            const outMsg = '合計売上: 480円';
            if (cmd.includes('> out.txt')) {
              st.files['/work/shop/out.txt'] = outMsg;
              st.missions.redirectOut = true;
              st.log.push('（標準出力を out.txt へ上書き保存しました）');
              render('課題1クリア！stdout(1番)が out.txt へ保存されました。cat out.txt で中身を読めます。', 'is-ok');
            } else {
              st.log.push(outMsg);
              render('正常終了（終了コード 0）。> out.txt を付けるとファイルへ保存できます。', 'is-ok');
            }
          }
        } else if (cmd === 'cat out.txt' || cmd === 'cat err.log') {
          const fname = cmd.slice(4);
          const full = `${st.cwd}/${fname}`;
          if (full in st.files) { st.code = 0; st.log.push(st.files[full]); render(`${fname} の中身を表示しました。`, 'is-ok'); }
          else { st.code = 1; st.log.push(`cat: ${fname}: No such file or directory`); render(`${fname} は現在地にまだ存在しません。`, 'is-err'); }
        } else {
          st.code = 127; st.log.push(`command not found: ${cmd}`);
          render('対応コマンド例：pwd / ls / cd shop / cd .. / where python / python sales.py / python sales.py > out.txt / python sales.py --bad 2> err.log / cat out.txt / echo $?', 'is-err');
        }
      }
      ['pwd', 'ls', 'cd shop', 'python sales.py', 'python sales.py > out.txt', 'python sales.py --bad 2> err.log', 'echo $?', 'cat out.txt', 'cat err.log', 'where python'].forEach((c) => {
        quickRow.append(r8button(c, () => runCmd(c)));
      });
      quickRow.append(r8button('リセット', () => { st = initShell(); render('初期状態（/work）に戻しました。'); }));
      wrap.append(missionsEl, quickRow, cmdRow, grid, term, out);
      render('初期状態：/work にいます。まずは課題1・課題2に挑戦してみてください。');
      box.append(wrap);
    } else if (widget.kind === 'venv-sim') {
      const initVenv = () => ({
        active: 'global',
        pkgs: { global: '（未導入）', a: '（未導入）', b: '（未導入）' },
        exec: { global: 'C:\\Python312\\python.exe', a: '案件A/.venv/Scripts/python.exe', b: '案件B/.venv/Scripts/python.exe' },
        msg: '現在グローバル環境を選択中。まず「素の pip」のズレ事故か、「.venv＋python -m pip」での安全な分離を試してください。',
        cls: '',
      });
      let st = initVenv();
      const wrap = r8el('div', 'r8-git-lab');
      const envRow = r8el('div', 'r8-b01-controls');
      const actRow = r8el('div', 'r8-b01-controls');
      const grid = r8el('div', 'r8-b01-grid');
      const out = r8el('div', 'r8-b01-output');
      const envBtns = {};

      function draw() {
        Object.entries(envBtns).forEach(([k, b]) => b.setAttribute('aria-pressed', String(k === st.active)));
        grid.innerHTML =
          `<div class="r8-b01-card"><strong>グローバル site-packages</strong><code>requests: ${esc(st.pkgs.global)}</code></div>` +
          `<div class="r8-b01-card"><strong>案件A / .venv site-packages</strong><code>requests: ${esc(st.pkgs.a)}</code><div style="font-size:11.5px;color:#475569;margin-top:3px;">必要版: 2.32</div></div>` +
          `<div class="r8-b01-card"><strong>案件B / .venv site-packages</strong><code>requests: ${esc(st.pkgs.b)}</code><div style="font-size:11.5px;color:#475569;margin-top:3px;">必要版: 2.28</div></div>`;
        out.className = 'r8-b01-output ' + st.cls;
        out.innerHTML = `<strong>選択中 sys.executable：</strong><code>${esc(st.exec[st.active])}</code><br>${esc(st.msg)}`;
      }
      [['global', 'グローバル環境'], ['a', '案件A / .venv を有効化'], ['b', '案件B / .venv を有効化']].forEach(([k, lbl]) => {
        const b = r8button(lbl, () => { st.active = k; st.msg = `${lbl} に切り替えました。PATH先頭がこの環境を指します。`; st.cls = ''; draw(); });
        envBtns[k] = b; envRow.append(b);
      });
      actRow.append(
        r8button('素の pip install requests==2.32（ズレ罠）', () => {
          st.pkgs.global = '2.32';
          st.msg = st.active === 'global'
            ? 'グローバル環境へ requests 2.32 を入れました。あとで案件Bが 2.28 を要求すると衝突します。'
            : `罠！素の pip がグローバル側へ 2.32 を入れてしまい、今の ${st.active === 'a' ? '案件A' : '案件B'}/.venv は空のままです。python -m pip を使いましょう。`;
          st.cls = 'is-err'; draw();
        }),
        r8button('python -m pip install requests==2.32', () => {
          st.pkgs[st.active] = '2.32';
          st.msg = `現在の ${st.active === 'global' ? 'グローバル' : st.active === 'a' ? '案件A/.venv' : '案件B/.venv'} へ requests==2.32 を確実に入れました！`;
          st.cls = st.active === 'a' ? 'is-ok' : ''; draw();
        }),
        r8button('python -m pip install requests==2.28', () => {
          st.pkgs[st.active] = '2.28';
          st.msg = `現在の ${st.active === 'global' ? 'グローバル' : st.active === 'a' ? '案件A/.venv' : '案件B/.venv'} へ requests==2.28 を確実に入れました！`;
          st.cls = st.active === 'b' ? 'is-ok' : ''; draw();
        }),
        r8button('実行: 案件A（2.32必要）', () => {
          const v = st.pkgs[st.active];
          if (v === '2.32') { st.msg = '成功！案件Aが requests 2.32 を読み込んで正常に動きました。'; st.cls = 'is-ok'; }
          else if (v === '（未導入）') { st.msg = '失敗！ModuleNotFoundError: No module named \'requests\'（この環境の site-packages が空です）'; st.cls = 'is-err'; }
          else { st.msg = `失敗！版不一致（現在の環境は ${v} ですが、案件Aは 2.32 が必要です）`; st.cls = 'is-err'; }
          draw();
        }),
        r8button('実行: 案件B（2.28必要）', () => {
          const v = st.pkgs[st.active];
          if (v === '2.28') { st.msg = '成功！案件Bが requests 2.28 を読み込んで正常に動きました。'; st.cls = 'is-ok'; }
          else if (v === '（未導入）') { st.msg = '失敗！ModuleNotFoundError: No module named \'requests\'（この環境の site-packages が空です）'; st.cls = 'is-err'; }
          else { st.msg = `失敗！版不一致（現在の環境は ${v} ですが、案件Bは 2.28 が必要です）`; st.cls = 'is-err'; }
          draw();
        }),
        r8button('リセット', () => { st = initVenv(); draw(); }),
      );
      wrap.append(envRow, actRow, grid, out);
      draw();
      box.append(wrap);
    } else if (widget.kind === 'git-stage-sim') {
      const initState = () => ({
        work: { 'price_calc.py': 'price = 100', 'README.md': '# 料金計算' },
        stage: { 'price_calc.py': 'price = 100', 'README.md': '# 料金計算' },
        local: { 'price_calc.py': 'price = 100', 'README.md': '# 料金計算' },
        remote: { 'price_calc.py': 'price = 100', 'README.md': '# 料金計算' },
        commits: ['a1b2c3d 初回登録: price_calc.py'],
        gitignore: false,
        log: ['$ # 模擬Git端末：ボタンまたは入力欄で実際のGitコマンドを試せます', '$ git status', 'On branch main\nnothing to commit, working tree clean'],
        missions: { safeCommit: false, twoStageDiff: false },
        leaked: false,
      });
      let st = initState();
      const wrap = r8el('div', 'r8-git-lab');
      const missionsEl = r8el('div', 'r8-git-missions');
      const editRow = r8el('div', 'r8-b01-controls');
      const cmdRow = r8el('div', 'r8-git-cmd-row');
      const cmdInput = document.createElement('input');
      cmdInput.type = 'text';
      cmdInput.className = 'r8-git-cmd-input';
      cmdInput.placeholder = '例: git status / git add price_calc.py / git diff --staged';
      cmdInput.setAttribute('aria-label', 'Gitコマンド入力欄');
      const runBtn = r8button('実行', () => { runCmd(cmdInput.value); cmdInput.value = ''; });
      runBtn.className = 'r8-git-cmd-run';
      cmdRow.append(cmdInput, runBtn);
      cmdInput.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); runCmd(cmdInput.value); cmdInput.value = ''; } });
      const quickRow = r8el('div', 'r8-b01-controls');
      const grid = r8el('div', 'r8-b01-grid');
      const term = r8el('pre', 'r8-git-term');
      const out = r8el('div', 'r8-b01-output');

      function fileBadge(name) {
        const w = st.work[name], s = st.stage[name], l = st.local[name];
        if (name === '.env' && st.gitignore && !(name in st.local)) return ['ignored', '除外済'];
        if (!(name in st.local) && !(name in st.stage)) return ['untracked', '未追跡'];
        if (w !== s && s !== l) return ['modified', 'add後に再編集'];
        if (s !== l) return ['staged', 'ステージ済'];
        if (w !== l) return ['modified', '変更済(未add)'];
        return ['clean', '記録済'];
      }
      function ignored(name) { return name === '.env' && st.gitignore && !(name in st.local) && !(name in st.stage); }
      function render(msg, cls) {
        missionsEl.innerHTML =
          `<div class="r8-git-mission ${st.missions.safeCommit ? 'is-done' : ''}">${st.missions.safeCommit ? '✅' : '☐'} 課題1: .envを漏らさず price_calc.py を commit → push</div>` +
          `<div class="r8-git-mission ${st.missions.twoStageDiff ? 'is-done' : ''}">${st.missions.twoStageDiff ? '✅' : '☐'} 課題2: add後に再編集し git diff と --staged の差を確認</div>`;
        const wList = Object.keys(st.work).map((k) => {
          const [c, lbl] = fileBadge(k);
          return `<div><code>${esc(k)}</code><span class="r8-git-badge is-${c}">${lbl}</span></div>`;
        }).join('') || '（なし）';
        const sDiff = Object.keys({ ...st.stage, ...st.local }).filter((k) => st.stage[k] !== st.local[k]);
        const sList = sDiff.length ? sDiff.map((k) => `<div><code>${esc(k)}</code>: ${esc(st.stage[k] || '(削除)')}</div>`).join('') : '（直前コミットと同じ）';
        const lLine = esc(st.local['price_calc.py']) + ('.env' in st.local ? ' ＋ <span class="r8-git-badge is-modified">.env混入!</span>' : '');
        const rLine = esc(st.remote['price_calc.py']) + ('.env' in st.remote ? ' ＋ <span class="r8-git-badge is-modified">.env漏洩!</span>' : '');
        grid.innerHTML =
          `<div class="r8-b01-card"><strong>1. 作業ツリー</strong>${wList}</div>` +
          `<div class="r8-b01-card"><strong>2. ステージング</strong>${sList}</div>` +
          `<div class="r8-b01-card"><strong>3. ローカル履歴 (HEAD)</strong><code>${lLine}</code><div style="font-size:11.5px;color:#475569;margin-top:4px;">${st.commits.length}コミット</div></div>` +
          `<div class="r8-b01-card"><strong>4. GitHub (origin/main)</strong><code>${rLine}</code></div>`;
        term.textContent = st.log.slice(-14).join('\n');
        term.scrollTop = term.scrollHeight;
        out.className = 'r8-b01-output ' + (cls || (st.leaked ? 'is-err' : ''));
        out.textContent = msg;
      }
      function runCmd(raw) {
        const cmd = raw.trim().replace(/\s+/g, ' ');
        if (!cmd) return;
        st.log.push(`$ ${cmd}`);
        if (cmd === 'git status') {
          const untracked = Object.keys(st.work).filter((k) => !(k in st.local) && !(k in st.stage) && !ignored(k));
          const staged = Object.keys({ ...st.stage, ...st.local }).filter((k) => st.stage[k] !== st.local[k]);
          const mod = Object.keys(st.work).filter((k) => (k in st.stage) && st.work[k] !== st.stage[k]);
          const lines = ['On branch main'];
          if (staged.length) lines.push('Changes to be committed:\n  ' + staged.map((k) => `${k in st.local ? 'modified' : 'new file'}: ${k}`).join('\n  '));
          if (mod.length) lines.push('Changes not staged for commit:\n  ' + mod.map((k) => `modified: ${k}`).join('\n  '));
          if (untracked.length) lines.push('Untracked files:\n  ' + untracked.join('\n  '));
          if (!staged.length && !mod.length && !untracked.length) lines.push('nothing to commit, working tree clean');
          st.log.push(lines.join('\n'));
          render('git status はファイルの状態を安全に確認する読み取り専用コマンドです。', 'is-ok');
        } else if (cmd === 'git diff') {
          const mod = Object.keys(st.work).filter((k) => (k in st.stage) && st.work[k] !== st.stage[k]);
          if (!mod.length) { st.log.push('（作業ツリーとステージングの間に差分はありません）'); render('差分なし。まだ add していない変更があるときに表示されます。'); return; }
          st.log.push(mod.map((k) => `--- a/${k}\n+++ b/${k}\n- ${st.stage[k]}\n+ ${st.work[k]}`).join('\n'));
          if (st.stage['price_calc.py'] !== st.local['price_calc.py']) st.missions.twoStageDiff = true;
          render('git diff は「ステージング済みの内容」と「今の作業ファイル」の差を表示します。', 'is-ok');
        } else if (cmd === 'git diff --staged' || cmd === 'git diff --cached') {
          const staged = Object.keys({ ...st.stage, ...st.local }).filter((k) => st.stage[k] !== st.local[k]);
          if (!staged.length) { st.log.push('（次のコミットに入る予定の差分はありません）'); render('ステージ済みの差分はありません。'); return; }
          st.log.push(staged.map((k) => `--- a/${k}\n+++ b/${k}\n- ${st.local[k] || '(新規)'}\n+ ${st.stage[k]}`).join('\n'));
          if (st.work['price_calc.py'] !== st.stage['price_calc.py']) st.missions.twoStageDiff = true;
          render('git diff --staged は「次のコミットに実際に入る内容」です。commit前の最終確認に使います。', 'is-ok');
        } else if (cmd.startsWith('git add ')) {
          const arg = cmd.slice(8).trim();
          if (arg === '.' || arg === '-A') {
            const added = [];
            Object.keys(st.work).forEach((k) => { if (!ignored(k) && st.stage[k] !== st.work[k]) { st.stage[k] = st.work[k]; added.push(k); } });
            st.log.push(added.length ? `ステージングに追加: ${added.join(', ')}` : '（追加対象なし）');
            if (added.includes('.env')) render('注意！.gitignore が未設定のまま git add . をしたため、秘密情報 .env がステージに入りました！git rm --cached .env で外しましょう。', 'is-err');
            else render(added.length ? `${added.join(', ')} をステージしました。` : '新しくステージする変更はありません。', 'is-ok');
          } else if (arg in st.work) {
            if (ignored(arg)) { st.log.push(`The following paths are ignored by one of your .gitignore files:\n${arg}`); render(`${arg} は .gitignore で除外されているため追加されませんでした（安全）。`, 'is-ok'); return; }
            st.stage[arg] = st.work[arg];
            st.log.push(`ステージングに追加: ${arg}`);
            if (arg === '.env') render('注意：秘密情報 .env を手動でステージしました。通常はコミットしません。', 'is-err');
            else render(`${arg} をステージしました。まだローカル履歴には記録されていません。`, 'is-ok');
          } else {
            st.log.push(`fatal: pathspec '${arg}' did not match any files`);
            render(`ファイル '${arg}' が見つかりません。先に上の編集ボタンでファイルを作成してください。`, 'is-err');
          }
        } else if (cmd === 'git rm --cached .env') {
          if ('.env' in st.stage) { delete st.stage['.env']; st.log.push("rm '.env'"); render('.env をステージングから外しました（手元のファイルは消えていません）。', 'is-ok'); }
          else { st.log.push("fatal: pathspec '.env' did not match any files"); render('.env は現在ステージに入っていません。'); }
        } else if (cmd.startsWith('git commit')) {
          const staged = Object.keys({ ...st.stage, ...st.local }).filter((k) => st.stage[k] !== st.local[k]);
          if (!staged.length) { st.log.push('nothing to commit, working tree clean'); render('ステージに新しい変更がないためコミットできません。先に git add を実行してください。', 'is-err'); return; }
          const m = cmd.match(/-m\s+["']?(.+?)["']?$/);
          const msg = m ? m[1] : '変更を記録';
          st.local = { ...st.stage };
          const hash = (0xb000000 + st.commits.length * 13791).toString(16).slice(0, 7);
          st.commits.push(`${hash} ${msg}`);
          st.log.push(`[main ${hash}] ${msg}\n ${staged.length} file(s) changed`);
          if ('.env' in st.local) render('警告：.env がローカル履歴に入ってしまいました！push前に気づけて良かった場面です。', 'is-err');
          else render(`ローカル履歴にスナップショット ${hash} を記録しました。GitHubへはまだ未送信です。`, 'is-ok');
        } else if (cmd === 'git push' || cmd === 'git push origin main') {
          if (JSON.stringify(st.local) === JSON.stringify(st.remote)) { st.log.push('Everything up-to-date'); render('すでに GitHub と同じ状態です。'); return; }
          st.remote = { ...st.local };
          if ('.env' in st.remote) { st.leaked = true; st.log.push('To github.com:demo/app.git\n   (push完了 — ただし .env が公開されました!)'); render('事故！秘密情報 .env が GitHub 履歴に記録されました。実務では直ちにキーを無効化・再発行してください。', 'is-err'); }
          else {
            st.leaked = false;
            if (st.remote['price_calc.py'] !== 'price = 100') st.missions.safeCommit = true;
            st.log.push('To github.com:demo/app.git\n   main -> main (push完了)');
            render('GitHub のリモート履歴へ安全に送信できました。', 'is-ok');
          }
        } else if (cmd === 'git log --oneline' || cmd === 'git log') {
          st.log.push([...st.commits].reverse().join('\n'));
          render('新しい順にコミット履歴を表示しました。');
        } else if (cmd === 'git fetch') {
          st.log.push('origin/main の最新情報を確認しました（作業ファイルとローカルブランチは未変更）');
          render('fetch は取得だけを行い、現在の作業には自動で混ぜません。', 'is-ok');
        } else {
          st.log.push(`模擬端末が未対応のコマンド: ${cmd}`);
          render('例：git status / git add price_calc.py / git diff / git diff --staged / git commit -m "更新" / git push / git log --oneline', 'is-err');
        }
      }
      editRow.append(
        r8button('編集: price_calc.py を120円に', () => { st.work['price_calc.py'] = 'price = 120'; st.log.push('# (エディタで price_calc.py を price = 120 にして保存)'); render('作業ツリーで price = 120 に保存しました。git status で確認しましょう。'); }),
        r8button('編集: price_calc.py を150円に', () => { st.work['price_calc.py'] = 'price = 150'; st.log.push('# (エディタで price_calc.py を price = 150 にして保存)'); render('作業ツリーを price = 150 に再編集しました。add後に編集した場合は git diff と git diff --staged を見比べましょう。'); }),
        r8button('作成: .env (秘密キー)', () => { st.work['.env'] = 'API_KEY=secret'; st.log.push('# (秘密情報ファイル .env を作成)'); render('.env を作成しました。このまま git add . をすると危険です！'); }),
        r8button('.gitignore に .env を登録', () => { st.gitignore = true; st.log.push('# (.gitignore に .env を追記)'); render('.gitignore に .env を登録しました。git status で除外されたことを確認しましょう。', 'is-ok'); }),
      );
      ['git status', 'git add price_calc.py', 'git add .', 'git diff', 'git diff --staged', 'git commit -m "単価更新"', 'git push', 'git log --oneline', 'git rm --cached .env'].forEach((c) => {
        quickRow.append(r8button(c, () => runCmd(c)));
      });
      quickRow.append(r8button('リセット', () => { st = initState(); render('初期状態に戻しました。'); }));
      wrap.append(missionsEl, editRow, quickRow, cmdRow, grid, term, out);
      render('初期状態：すべての領域が price = 100 で一致しています。上の編集ボタン → gitコマンドを試してください。');
      box.append(wrap);
    } else if (widget.kind === 'git-branch-sim') {
      const initBr = () => ({
        branch: 'main',
        hasTrial: false,
        mainCommits: ['A', 'B'],
        trialCommits: [],
        merged: false,
        mergeKind: '',
        conflict: false,
        stashed: false,
        reverted: false,
        dirty: false,
        log: ['$ # 初期状態: main が A → B を指し、HEAD は main を向いています'],
      });
      let st = initBr();
      const wrap = r8el('div', 'r8-git-lab');
      const graphWrap = r8el('div', 'r8-git-graph-wrap');
      const controls = r8el('div', 'r8-b01-controls');
      const conflictBox = r8el('div', 'r8-git-conflict-box');
      conflictBox.hidden = true;
      const term = r8el('pre', 'r8-git-term');
      const out = r8el('div', 'r8-b01-output');

      function drawGraph() {
        const nodes = [];
        const lines = [];
        // base A, B
        const pts = { A: [55, 58], B: [135, 58] };
        lines.push('<line x1="55" y1="58" x2="135" y2="58" stroke="#1d5d82" stroke-width="3"/>');
        nodes.push({ id: 'A', x: 55, y: 58, fill: '#e7f2f8', stroke: '#1d5d82', txt: '#14364a' });
        nodes.push({ id: 'B', x: 135, y: 58, fill: '#e7f2f8', stroke: '#1d5d82', txt: '#14364a' });
        let mainTip = 'B';
        if (st.mainCommits.includes('M')) {
          pts.M = [235, 58];
          lines.push('<line x1="135" y1="58" x2="235" y2="58" stroke="#1d5d82" stroke-width="3"/>');
          nodes.push({ id: 'M', x: 235, y: 58, fill: '#dbeafe', stroke: '#1d5d82', txt: '#1e3a8a' });
          mainTip = 'M';
        }
        let trialTip = 'B';
        if (st.trialCommits.length) {
          pts.C = [235, 126];
          lines.push('<path d="M 135 58 C 175 58, 175 126, 235 126" fill="none" stroke="#b7791f" stroke-width="3"/>');
          nodes.push({ id: 'C', x: 235, y: 126, fill: '#fff6e0', stroke: '#b7791f', txt: '#5c3d06' });
          trialTip = 'C';
        }
        if (st.merged && st.mergeKind === 'fast-forward') {
          mainTip = 'C';
        } else if (st.merged && st.mergeKind === '3-way') {
          pts.MC = [340, 58];
          lines.push('<line x1="235" y1="58" x2="340" y2="58" stroke="#1d5d82" stroke-width="3"/>');
          lines.push('<path d="M 235 126 C 285 126, 295 58, 340 58" fill="none" stroke="#237043" stroke-width="3"/>');
          nodes.push({ id: 'MC', x: 340, y: 58, fill: '#dcfce7', stroke: '#237043', txt: '#14532d' });
          mainTip = 'MC';
        }
        if (st.reverted) {
          const rx = st.merged && st.mergeKind === '3-way' ? 430 : (mainTip === 'C' ? 330 : 330);
          const from = pts[mainTip];
          pts.R = [rx, from[1]];
          lines.push(`<line x1="${from[0]}" y1="${from[1]}" x2="${rx}" y2="${from[1]}" stroke="#64748b" stroke-width="3" stroke-dasharray="5,3"/>`);
          nodes.push({ id: 'Rev', x: rx, y: from[1], fill: '#f1f5f9', stroke: '#475569', txt: '#0f172a' });
          mainTip = 'R';
        }
        const mPt = pts[mainTip];
        const labels = [];
        const headSuffix = st.branch === 'main' ? ' ★HEAD' : '';
        labels.push(`<rect x="${mPt[0]-38}" y="${mPt[1]-44}" width="${headSuffix?94:50}" height="19" rx="4" fill="#1d5d82"/><text x="${mPt[0]-38+(headSuffix?47:25)}" y="${mPt[1]-31}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#fff">main${headSuffix}</text>`);
        if (st.hasTrial) {
          const tPt = pts[trialTip];
          const tHead = st.branch === 'trial' ? ' ★HEAD' : '';
          const ly = trialTip === 'B' ? tPt[1] + 28 : tPt[1] + 26;
          labels.push(`<rect x="${tPt[0]-34}" y="${ly}" width="${tHead?94:50}" height="19" rx="4" fill="#b7791f"/><text x="${tPt[0]-34+(tHead?47:25)}" y="${ly+13}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#fff">trial${tHead}</text>`);
        }
        const nodeSvg = nodes.map((n) => `<circle cx="${n.x}" cy="${n.y}" r="18" fill="${n.fill}" stroke="${n.stroke}" stroke-width="2.2"/><text x="${n.x}" y="${n.y+4}" text-anchor="middle" font-size="11.5" font-weight="700" fill="${n.txt}">${n.id}</text>`).join('');
        graphWrap.innerHTML = `<svg viewBox="0 0 510 185" width="510" height="185" role="img" aria-label="ライブGitブランチ・コミットグラフ">${lines.join('')}${nodeSvg}${labels.join('')}</svg>`;
      }

      function render(msg, cls) {
        drawGraph();
        conflictBox.hidden = !st.conflict;
        term.textContent = st.log.slice(-10).join('\n');
        term.scrollTop = term.scrollHeight;
        out.className = 'r8-b01-output ' + (cls || '');
        out.textContent = msg;
      }

      conflictBox.innerHTML = '<h4>⚠ コンフリクト発生（discount.py）：マーカーを解消してください</h4><pre>&lt;&lt;&lt;&lt;&lt;&lt;&lt; HEAD (main)\nif price &gt;= 1200:\n=======\nif price &gt;= 800:\n&gt;&gt;&gt;&gt;&gt;&gt;&gt; trial</pre>';
      const cfBtns = r8el('div', 'r8-b01-controls');
      cfBtns.append(
        r8button('印を削除し仕様どおり >= 1000 で解消', () => {
          st.conflict = false; st.merged = true; st.mergeKind = '3-way';
          st.log.push('# discount.py のマーカーを削除し if price >= 1000: に統一', '$ git add discount.py && git commit -m "衝突解消: 1000円に統一"', '[main MC] Merge branch \'trial\'');
          render('コンフリクトを正しく解消し、3-way マージコミット MC を作成しました！', 'is-ok');
        }),
        r8button('HEAD側 (>= 1200) を採用', () => {
          st.conflict = false; st.merged = true; st.mergeKind = '3-way';
          st.log.push('$ git add discount.py && git commit -m "衝突解消: main側採用"', '[main MC] Merge branch \'trial\'');
          render('main 側（>= 1200）を採用してマージコミット MC を作成しました。実務では仕様と一致するか必ずテストで確認します。', 'is-ok');
        }),
        r8button('印を残したまま commit を試す（失敗例）', () => {
          st.log.push('$ python discount.py\nSyntaxError: invalid syntax  (<<<<<<< HEAD)');
          render('失敗！<<<<<<< や ======= の行はPythonの文法ではないため、消し忘れると SyntaxError で起動不能になります。', 'is-err');
        }),
        r8button('git merge --abort（中断）', () => {
          st.conflict = false;
          st.log.push('$ git merge --abort\n（マージ開始前の安全な状態へ戻しました）');
          render('マージを中止して、衝突前の main (M) と trial (C) に戻しました。', 'is-ok');
        }),
      );
      conflictBox.append(cfBtns);

      controls.append(
        r8button('git switch -c trial', () => {
          if (st.conflict) return render('先にコンフリクトを解消するか git merge --abort してください。', 'is-err');
          st.hasTrial = true; st.branch = 'trial';
          st.log.push("$ git switch -c trial\nSwitched to a new branch 'trial'");
          render('trial ブランチを作成し、HEAD が trial を指しました。', 'is-ok');
        }),
        r8button('git switch main', () => {
          if (st.conflict) return render('先にコンフリクトを解消するか git merge --abort してください。', 'is-err');
          if (st.dirty) return render('未コミットの変更があります。先に git stash で退避すると安全に切り替えられます。', 'is-err');
          st.branch = 'main'; st.log.push("$ git switch main\nSwitched to branch 'main'");
          render('HEAD が main を指しました。', 'is-ok');
        }),
        r8button('commit（現在ブランチ）', () => {
          if (st.conflict) return render('コンフリクト解消が先です。', 'is-err');
          if (st.branch === 'trial') {
            if (!st.trialCommits.length) { st.trialCommits.push('C'); st.log.push('[trial C] discount.py を >= 800 に変更'); render('trial だけ C へ進みました。main は無傷です！', 'is-ok'); }
            else render('このラボでは trial のコミット C は追加済みです。main へ戻って merge してみましょう。');
          } else {
            if (!st.mainCommits.includes('M')) { st.mainCommits.push('M'); st.log.push('[main M] discount.py を >= 1200 に変更'); render('main も M へ進みました。このあと trial を merge すると「3-way マージ＋コンフリクト」が起きます！', 'is-err'); }
            else render('main のコミット M は追加済みです。git merge trial を試してください。');
          }
        }),
        r8button('git merge trial', () => {
          if (st.conflict) return render('すでにコンフリクト解消待ちです。下のパネルで操作してください。', 'is-err');
          if (st.branch !== 'main') return render('取り込み先の main へ先に移動してください（git switch main）。', 'is-err');
          if (!st.trialCommits.length) return render('trial にまだ新しいコミットがありません。');
          if (st.merged) return render('すでにマージ済みです。');
          if (!st.mainCommits.includes('M')) {
            st.merged = true; st.mergeKind = 'fast-forward';
            st.log.push('$ git merge trial\nUpdating B..C\nFast-forward');
            render('ファストフォワード（早送り）マージ成功！main が進まず一直線だったため、ラベルだけ C へ進みました。', 'is-ok');
          } else {
            st.conflict = true;
            st.log.push('$ git merge trial\nAuto-merging discount.py\nCONFLICT (content): Merge conflict in discount.py\nAutomatic merge failed; fix conflicts and then commit the result.');
            render('両ブランチが discount.py の同じ行を変えたため、コンフリクトが発生しました！下の解消パネルで対応してください。', 'is-err');
          }
        }),
        r8button('編集を未保存にする / stash', () => {
          if (!st.dirty && !st.stashed) { st.dirty = true; st.log.push('# (作業途中で未コミットの変更が発生)'); render('作業ツリーに未コミット変更ができました。もう一度押すと git stash で退避します。'); }
          else if (st.dirty) { st.dirty = false; st.stashed = true; st.log.push('$ git stash\nSaved working directory and index state'); render('変更を一時退避（stash）し、安全に別ブランチへ切り替えられるようになりました。', 'is-ok'); }
          else { st.stashed = false; st.log.push('$ git stash pop\n（退避した変更を復元しました）'); render('退避していた変更を取り出して作業を再開しました。', 'is-ok'); }
        }),
        r8button('git revert（安全に打消し）', () => {
          if (st.conflict) return render('コンフリクト解消が先です。', 'is-err');
          if (st.mainCommits.length < 3 && !st.merged) return render('取り消す新しいコミットがありません。');
          st.reverted = true;
          st.log.push('$ git revert HEAD\n[main Rev] Revert commit（過去履歴を消さずに打消しコミットを追加）');
          render('過去の履歴を消さずに「打ち消す新しいコミット Rev」を追加しました。共有ブランチでも安全です。', 'is-ok');
        }),
        r8button('リセット', () => { st = initBr(); render('初期状態（main が B を指す状態）に戻しました。'); }),
      );
      wrap.append(controls, graphWrap, conflictBox, term, out);
      render('初期状態：git switch -c trial → commit で試作し、①mainが進まないままmerge（早送り）と ②mainもcommitしてからmerge（コンフリクト解消）の両方を体験してください。');
      box.append(wrap);
    } else if (widget.kind === 'tradeoff-sim') {
      const cases = {
        flat: { label: '平らな売上表（Excelで開きたい）', rec: 'CSV', why: '行と列だけの構造で、人間が表計算ソフトでそのまま開けるため保守負担が最小です。', warn: '数値の型情報は失われるため、読み込み時に int() 変換と検証が必須です。' },
        nested: { label: '設定・入れ子の注文明細', rec: 'JSON', why: 'リストや辞書を入れ子のまま表現でき、Web API や Python との受け渡しが自然です。', warn: '複数人が同時に書き換える用途ではファイル破損に注意します。' },
        concurrent: { label: '複数表の関連検索・安全な更新', rec: 'SQLite（DB）', why: '検索条件・重複制約・途中失敗時の巻き戻し（トランザクション）を安全に扱えます。', warn: 'テキストエディタでそのまま開く用途には向きません。' },
      };
      const controls = r8el('div', 'r8-b01-controls');
      const out = r8el('div', 'r8-b01-output is-ok');
      const btns = [];
      function pick(k) {
        const c = cases[k];
        btns.forEach(([bk, b]) => b.setAttribute('aria-pressed', String(bk === k)));
        out.innerHTML = `<strong>おすすめ候補：${esc(c.rec)}</strong><br>${esc(c.why)}<br><small>注意点：${esc(c.warn)}</small>`;
      }
      for (const k of ['flat', 'nested', 'concurrent']) {
        const b = r8button(cases[k].label, () => pick(k));
        btns.push([k, b]); controls.append(b);
      }
      pick('flat');
      // Part 2 inside tradeoff-sim: AI design proposal audit mini-lab
      const dHead = r8el('div', 'r8-b01-subhead', 'ミニ監査｜このAI設計案、そのまま実装に進んで大丈夫？');
      dHead.style.cssText = 'margin:14px 0 6px;font-weight:700;font-size:0.92rem;';
      const dCases = [
        {
          label: '案A 同名の上書き',
          code: '要件: 「点検」が午前・午後の2件あり得る\nAI案: tasks = {row["name"]: row["done"] for row in rows}',
          options: ['そのまま実装OK', 'サロゲートキーIDへ修正', '名前を全部英字にする'],
          correct: 1,
          why: [
            '作業名（自然キー）を辞書のキーにすると、2件目の「点検」で1件目が警告なく上書き消滅します。',
            '正解です。固有ID（R-01, R-02）をキーにし、name と done(bool) を値として持たせます。',
            '英字にしても同じ作業名が2件来ればまったく同じく上書き衝突します。',
          ],
        },
        {
          label: '案B サイレント0円',
          code: '要件: 売上CSVを合計（異常入力の方針は未確認）\nAI案: except ValueError: total += 0  # 黙って0円扱い',
          options: ['親切なので採用', '止めて仕様を確認する', 'ログを消して続行'],
          correct: 1,
          why: [
            '赤いエラーが出ないまま売上が静かに狂う「サイレント失敗」は、気づけない最も危険なバグです。',
            '正解です。未確定事項をAIに推測させず、「エラー停止か除外か」を着手前に利用者と確定します。',
            '異常の痕跡まで消すと、金額が合わなくなった原因を二度と追えなくなります。',
          ],
        },
        {
          label: '案C 過剰インフラ',
          code: '要件: 1日50行の売上を毎夕Excelで開くだけ\nAI案: 分散クラウドDB＋独自バイナリ形式で構築',
          options: ['将来安心なので採用', 'CSV＋型検証とADRへ簡素化', 'Excelを禁止してSQL化'],
          correct: 1,
          why: [
            '規模に対して複雑さと保守コストが過剰なうえ、毎夕Excelで直接開く要件に反しています。',
            '正解です。要件に釣り合うCSVを選び、弱点（型情報消失）への対策（int()検証）をADRに記録します。',
            '実装手段（SQL）のために利用者の本来の業務要件を歪めるのは本末転倒です。',
          ],
        },
      ];
      const dCaseRow = r8el('div', 'r8-b01-controls');
      const dCode = r8el('pre', '');
      dCode.style.cssText = 'margin:6px 0;padding:10px 12px;border-radius:6px;background:#0f172a;color:#f1f5f9;white-space:pre;overflow-x:auto;font-size:0.84rem;line-height:1.55;';
      const dActRow = r8el('div', 'r8-b01-controls');
      const dOut = r8el('div', 'r8-b01-output');
      const dBtns = [];
      function loadDCase(idx) {
        const c = dCases[idx];
        dBtns.forEach((b, i) => b.setAttribute('aria-pressed', String(i === idx)));
        dCode.textContent = c.code;
        dActRow.innerHTML = '';
        c.options.forEach((opt, oi) => {
          const ob = r8button(opt, () => {
            Array.from(dActRow.querySelectorAll('button')).forEach((b, bi) => b.setAttribute('aria-pressed', String(bi === oi)));
            dOut.className = 'r8-b01-output ' + (oi === c.correct ? 'is-ok' : 'is-err');
            dOut.innerHTML = `<strong>${oi === c.correct ? '判定OK：' : '見直し：'}</strong>${esc(c.why[oi])}`;
          });
          dActRow.append(ob);
        });
        dOut.className = 'r8-b01-output';
        dOut.textContent = '上のAI設計案を見て、コード生成前の最も安全な判断を選んでください。';
      }
      dCases.forEach((c, i) => {
        const b = r8button(c.label, () => loadDCase(i));
        dBtns.push(b); dCaseRow.append(b);
      });
      loadDCase(0);
      box.append(controls, out, dHead, dCaseRow, dCode, dActRow, dOut);
    } else if (widget.kind === 'refactor-sim') {
      const steps = [
        { label: '① 整理前', code: 'def a(p): return p + p // 10\ndef b(p): return p + p // 10', res: 'テスト: 未整備（税率変更のたびに2か所直す必要あり）', meta: 'Git安全度: 低（壊れても気づけない状態）', cls: 'is-err' },
        { label: '② テスト固定', code: 'assert a(0)==0 and a(100)==110 and a(105)==115\nassert b(0)==0 and b(100)==110 and b(105)==115', res: 'テスト: 合格（整理前の外部動作を特性テストとして固定）', meta: 'Git安全度: 中（まずは現状をセーブしてから着手）', cls: 'is-ok' },
        { label: '③ 共通関数へ抽出', code: 'TAX_DIVISOR = 10\ndef with_tax(p): return p + p // TAX_DIVISOR\ndef a(p): return with_tax(p)\ndef b(p): return with_tax(p)', res: 'テスト: 全件一致（外部動作不変のまま重複を解消）', meta: 'Git安全度: 高（price=105 の切り捨て挙動も完全維持）', cls: 'is-ok' },
        { label: '④ 差分確認・保存', code: 'git diff で「外部契約・テスト期待値・依頼範囲」を点検\ngit commit -m "refactor: extract with_tax"', res: '安全な単独コミットとして記録完了（機能変更とは分離）', meta: 'Git安全度: 最高（問題時もこの1コミットだけ安全に戻せる）', cls: 'is-ok' },
      ];
      const controls = r8el('div', 'r8-b01-controls');
      const out = r8el('div', 'r8-b01-output');
      const btns = [];
      function show(idx) {
        const s = steps[idx];
        btns.forEach((b, i) => b.setAttribute('aria-pressed', String(i === idx)));
        out.className = 'r8-b01-output ' + s.cls;
        out.innerHTML = `<pre style="margin:0 0 6px;white-space:pre;overflow-x:auto;">${esc(s.code)}</pre><strong>${esc(s.res)}</strong><br><small>${esc(s.meta)}</small>`;
      }
      steps.forEach((s, i) => { const b = r8button(s.label, () => show(i)); btns.push(b); controls.append(b); });
      show(0);

      // Part 2 inside refactor-sim: Code Smell / Over-Abstraction Audit mini-lab
      const auditTitle = r8el('div', 'r8-b01-subhead', 'ミニ監査｜このコード、整理すべき？それとも分けたまま？');
      auditTitle.style.cssText = 'margin:14px 0 6px;font-weight:700;font-size:0.92rem;';
      const auditCases = [
        {
          label: '事例A 税計算の重複',
          code: 'def cart(p): return p + p // 10\ndef quote(p): return p + p // 10',
          options: ['関数抽出でまとめる', '分けたまま残す', 'round(p*1.1)に変える'],
          correct: 0,
          why: [
            '正解です。どちらも「同じ消費税規則」で同時に変わる知識なので、with_tax() と定数 TAX_DIVISOR へ抽出するのが適切です。',
            '同じ税率規則が2か所に散らばると、税率変更時に1か所だけ直し忘れる典型バグの原因になります。',
            'price=105 のとき 115→116 へ結果が変わってしまうため、リファクタリングではなく仕様変更（バグ）になります。',
          ],
        },
        {
          label: '事例B 送料と会員割引',
          code: 'shipping: 0 if (local and amt >= 1000) else 500\ndiscount: 100 if (member and amt >= 1000) else 0',
          options: ['calc_rule(mode)で統合', '別々の関数のまま残す', 'check_1000()を作る'],
          correct: 1,
          why: [
            '変更理由が異なる2つのルールをフラグ引数でまとめると、片方の変更でもう片方を壊す「過剰抽象化」になります。',
            '正解です。偶然どちらも 1000 を使っているだけでも、変更の理由が独立しているなら分けたままの方が安全です。',
            '数値そのものの関数名にすると、送料だけ 1500円に変わったときに破綻します。',
          ],
        },
        {
          label: '事例C 3段の深いif',
          code: 'if items is not None:\n  if len(items) > 0:\n    if qty > 0:\n      return sum(items) * qty\nreturn 0',
          options: ['ガード節で平らにする', 'そのまま1行に圧縮', 'try/exceptで囲む'],
          correct: 0,
          why: [
            '正解です。if not items: return 0 / if qty <= 0: return 0 を先頭に置けば、主処理が左端に揃い一目で読めます。',
            '条件を1行へ詰め込むと可読性が落ち、どこで 0 が返ったのかデバッグしづらくなります。',
            '通常の空リストや0以下の判定に try/except を使うと、本来の予期しないバグまで握りつぶしやすくなります。',
          ],
        },
        {
          label: '事例D AIの混在提案',
          code: '差分に「関数抽出」＋「送料無料 3000→2500」＋「テスト期待値の書き換え」が混在',
          options: ['緑なので一括採用', '整理と仕様変更を分離し差し戻す', 'テストだけ削除'],
          correct: 1,
          why: [
            'テスト期待値が書き換えられていると、壊れた出力を合格扱いしてしまいます。緑でも安全ではありません。',
            '正解です。「2つの帽子」を守って整理コミットと仕様変更コミットを分け、テスト期待値の無断変更を差し戻します。',
            'テストを削除すると、その後の変更で不具合を検出する安全網そのものを失います。',
          ],
        },
      ];
      let curAudit = 0;
      const caseBtnsRow = r8el('div', 'r8-b01-controls');
      const codeBox = r8el('pre', '');
      codeBox.style.cssText = 'margin:6px 0;padding:10px 12px;border-radius:6px;background:#0f172a;color:#f1f5f9;white-space:pre;overflow-x:auto;font-size:0.84rem;line-height:1.55;';
      const actRow = r8el('div', 'r8-b01-controls');
      const auditOut = r8el('div', 'r8-b01-output');
      const caseBtns = [];
      function loadAudit(idx) {
        curAudit = idx;
        const c = auditCases[idx];
        caseBtns.forEach((b, i) => b.setAttribute('aria-pressed', String(i === idx)));
        codeBox.textContent = c.code;
        actRow.innerHTML = '';
        c.options.forEach((opt, oi) => {
          const ob = r8button(opt, () => {
            Array.from(actRow.querySelectorAll('button')).forEach((b, bi) => b.setAttribute('aria-pressed', String(bi === oi)));
            auditOut.className = 'r8-b01-output ' + (oi === c.correct ? 'is-ok' : 'is-err');
            auditOut.innerHTML = `<strong>${oi === c.correct ? '判定OK：' : '見直し：'}</strong>${esc(c.why[oi])}`;
          });
          actRow.append(ob);
        });
        auditOut.className = 'r8-b01-output';
        auditOut.textContent = '上のコードを見て、いちばん安全な判断を1つ選んでください。';
      }
      auditCases.forEach((c, i) => {
        const b = r8button(c.label, () => loadAudit(i));
        caseBtns.push(b);
        caseBtnsRow.append(b);
      });
      loadAudit(0);

      box.append(controls, out, auditTitle, caseBtnsRow, codeBox, actRow, auditOut);
    } else if (widget.kind === 'test-oracle-sim') {
      const controls = r8el('div', 'r8-b01-controls');
      const out = r8el('div', 'r8-b01-output');
      const b1 = r8button('甘いテスト（6000円のみ）', () => {
        b1.setAttribute('aria-pressed', 'true'); b2.setAttribute('aria-pressed', 'false');
        out.className = 'r8-b01-output is-ok';
        out.innerHTML = '<strong>結果：1/1 合格（PASS） ― しかしバグを見逃しています！</strong><br><code>discount(6000)</code> → <code>500</code>（偶然一致）。5000円未満の枝が未検証のままです。';
      });
      const b2 = r8button('境界テスト（4999 / 5000 / 6000円）', () => {
        b1.setAttribute('aria-pressed', 'false'); b2.setAttribute('aria-pressed', 'true');
        out.className = 'r8-b01-output is-err';
        out.innerHTML = '<strong>結果：2/3 合格、1件失敗（FAIL） ― バグを検出！</strong><br><code>discount(4999)</code> の期待値は <code>0</code> ですが、実際は <code>500</code> を返していました。';
      });
      controls.append(b1, b2);
      b1.click();
      // Part 2 inside test-oracle-sim: AI test audit mini-lab
      const auditHead = r8el('div', 'r8-b01-subhead', 'ミニ監査｜この「合格報告」、そのまま信じて大丈夫？');
      auditHead.style.cssText = 'margin:14px 0 6px;font-weight:700;font-size:0.92rem;';
      const tCases = [
        {
          label: '報告A カバレッジ100%',
          code: '行カバレッジ: 100%\ndef test_run():\n    discount(6000)\n    discount(1000)\n# assert文が1つも書かれていない！',
          options: ['100%なので採用', 'assert不在で差し戻し', 'printを追加すればOK'],
          correct: 1,
          why: [
            '行を通過しただけで期待値比較（assert）が1つもないため、どんな誤答を返しても緑になってしまいます。',
            '正解です。カバレッジは「通った行の割合」に過ぎず、assert なしでは正しさを一切検査できません。',
            'print は目視補助にはなりますが、自動回帰テストの合否判定にはなりません。',
          ],
        },
        {
          label: '報告B 0件収集（EXIT=5）',
          code: '$ pytest sample_checks.py\ncollected 0 items\nno tests ran in 0.01s  (EXIT=5)',
          options: ['失敗0件なので合格', 'test_命名漏れで差し戻し', '高速化できたので採用'],
          correct: 1,
          why: [
            'EXIT=5 は「1件も収集されず実行されなかった」という意味で、合格（EXIT=0）とはまったく別物です。',
            '正解です。ファイル名 test_*.py と関数名 test_*() の規約漏れを直し、collected 件数を確認します。',
            '0.01秒なのはテストが1本も動かなかったからです。実行件数（collected）を必ず点検します。',
          ],
        },
        {
          label: '報告C 循環確認（誤期待値）',
          code: '# 仕様: 3000円未満は送料500円\n# AI実装: return 0\n# AIテスト: assert shipping(2999) == 0  → PASS',
          options: ['仕様書を0円に書き換える', '仕様から期待値500円へ直す', 'モック化して緑を保つ'],
          correct: 1,
          why: [
            '壊れた実装やテストを根拠に仕様を書き換えると、バグを永久に正当化してしまいます。',
            '正解です。実装の誤りをテストにも写す「循環確認」です。元の仕様から独立に期待値を決め直します。',
            'shipping() 自体をモックにすると、本来の送料計算の誤りを検査できなくなります。',
          ],
        },
      ];
      const tCaseRow = r8el('div', 'r8-b01-controls');
      const tCode = r8el('pre', '');
      tCode.style.cssText = 'margin:6px 0;padding:10px 12px;border-radius:6px;background:#0f172a;color:#f1f5f9;white-space:pre;overflow-x:auto;font-size:0.84rem;line-height:1.55;';
      const tActRow = r8el('div', 'r8-b01-controls');
      const tOut = r8el('div', 'r8-b01-output');
      const tBtns = [];
      function loadTCase(idx) {
        const c = tCases[idx];
        tBtns.forEach((b, i) => b.setAttribute('aria-pressed', String(i === idx)));
        tCode.textContent = c.code;
        tActRow.innerHTML = '';
        c.options.forEach((opt, oi) => {
          const ob = r8button(opt, () => {
            Array.from(tActRow.querySelectorAll('button')).forEach((b, bi) => b.setAttribute('aria-pressed', String(bi === oi)));
            tOut.className = 'r8-b01-output ' + (oi === c.correct ? 'is-ok' : 'is-err');
            tOut.innerHTML = `<strong>${oi === c.correct ? '判定OK：' : '見直し：'}</strong>${esc(c.why[oi])}`;
          });
          tActRow.append(ob);
        });
        tOut.className = 'r8-b01-output';
        tOut.textContent = '上の報告ログを見て、いちばん安全な判断を1つ選んでください。';
      }
      tCases.forEach((c, i) => {
        const b = r8button(c.label, () => loadTCase(i));
        tBtns.push(b); tCaseRow.append(b);
      });
      loadTCase(0);
      box.append(controls, out, auditHead, tCaseRow, tCode, tActRow, tOut);
    } else if (widget.kind === 'algo-complexity-sim') {
      const sizes = [10, 100, 1000, 10000, 100000];
      const fns = [
        { name: 'O(1) 辞書/set', calc: (n) => 1, color: '#237043', note: '入力サイズに関係なく一定' },
        { name: 'O(log n) 二分探索', calc: (n) => Math.max(1, Math.ceil(Math.log2(n))), color: '#1d5d82', note: '要素数が10倍でも数回増えるだけ' },
        { name: 'O(n) 線形探索', calc: (n) => n, color: '#b7791f', note: '入力規模に比例して増加' },
        { name: 'O(n log n) Timsort', calc: (n) => Math.round(n * Math.log2(n)), color: '#c2410c', note: '10万件でも実用的に高速' },
        { name: 'O(n²) 二重ループ', calc: (n) => n * n, color: '#b83227', note: '10倍で100倍！大入力で急激に停止級' },
      ];
      const controls = r8el('div', 'r8-b01-controls');
      const barsWrap = r8el('div', '');
      barsWrap.style.cssText = 'display:grid;gap:8px;margin:10px 0;';
      const out = r8el('div', 'r8-b01-output is-ok');
      const btns = [];
      const fmtOps = (v) => v >= 1e8 ? (v / 1e8).toFixed(1) + '億回' : v >= 1e4 ? (v / 1e4).toFixed(1) + '万回' : v.toLocaleString() + '回';
      const fmtTime = (v) => {
        const sec = v / 1e6;
        if (sec < 0.001) return '約' + Math.max(1, Math.round(sec * 1e6)) + 'µs';
        if (sec < 1) return '約' + (sec * 1000).toFixed(1) + 'ms';
        return '約' + sec.toFixed(1) + '秒';
      };
      function showN(n) {
        btns.forEach(([bn, b]) => b.setAttribute('aria-pressed', String(bn === n)));
        const maxLog = Math.log10(n * n + 1);
        barsWrap.innerHTML = '';
        fns.forEach((f) => {
          const ops = f.calc(n);
          const pct = Math.max(4, Math.min(100, (Math.log10(ops + 1) / maxLog) * 100));
          const row = document.createElement('div');
          row.style.cssText = 'font-size:0.86rem;';
          row.innerHTML = `<div style="display:flex;justify-content:space-between;gap:8px;margin-bottom:2px;"><strong>${esc(f.name)}</strong><span>${esc(fmtOps(ops))}（目安 ${esc(fmtTime(ops))}）</span></div><div style="background:#e2e8f0;border-radius:4px;height:12px;overflow:hidden;"><div style="height:100%;width:${pct.toFixed(1)}%;background:${f.color};border-radius:4px;"></div></div><div style="color:#475569;font-size:0.78rem;">${esc(f.note)}</div>`;
          barsWrap.append(row);
        });
        const warn = n >= 10000 ? '⚠️ n が 1万以上では O(n²) と O(n log n) の差が桁違いに開きます。' : '小さい入力（n≤100）では差がほぼ見えません。だからこそ大きい入力で比較します。';
        out.className = 'r8-b01-output ' + (n >= 10000 ? 'is-err' : 'is-ok');
        out.innerHTML = `<strong>入力規模 n = ${n.toLocaleString()}（対数スケール比較・100万回/秒換算）</strong><br>${esc(warn)}`;
      }
      sizes.forEach((n) => {
        const b = r8button('n = ' + n.toLocaleString(), () => showN(n));
        btns.push([n, b]); controls.append(b);
      });
      showN(1000);

      // Part 2 inside algo-complexity-sim: Break-even & choice mini-lab
      const bHead = r8el('div', 'r8-b01-subhead', 'ミニ判定｜この状況、どの探索・構造を選ぶ？');
      bHead.style.cssText = 'margin:14px 0 6px;font-weight:700;font-size:0.92rem;';
      const bCases = [
        {
          label: '事例A 未整列・1回だけ',
          code: 'n = 100,000 件（未整列）に対して、目標値を「1回だけ」調べる。',
          options: ['そのまま線形探索 O(n)', '先に整列してから二分探索', '無整列のまま二分探索'],
          correct: 0,
          why: [
            '正解です。1回しか探さないなら、整列コスト（O(n log n)）を払うより線形探索1回の方が速く単純です。',
            '整列コストが線形探索1回分を上回るため、1回だけの検索ではかえって遅くなります（実測2.37ms > 1.77ms）。',
            '二分探索は整列済みが絶対前提です。未整列だと正しい位置に存在する値でも見逃して誤答します。',
          ],
        },
        {
          label: '事例B 未整列・100回検索',
          code: 'n = 100,000 件（未整列）に対して、別々の目標値を「100回」調べる。',
          options: ['毎回線形探索 O(100n)', '1回だけ set 化または整列+bisect', '毎回 sorted() し直す'],
          correct: 1,
          why: [
            '100回走査すると約179ms かかります。前処理して1回あたり数µsにした方が圧倒的に高速です。',
            '正解です。損益分岐点（数回の検索）を超えるため、1回だけ set 化（O(1)検索）か整列＋bisect が最適です。',
            '検索のたびに整列し直すと O(100 · n log n) になり、線形探索よりさらに遅くなります。',
          ],
        },
        {
          label: '事例C 範囲検索（500〜900円）',
          code: '昇順に並んだ価格リストから「500円以上 900円未満」の件数を繰り返し数える。',
          options: ['set（ハッシュ表）で引く', 'bisect_left で両端の添字を引く', '二重ループで比較する'],
          correct: 1,
          why: [
            'set は「完全一致」には最強の O(1) ですが、順序を持たないため範囲検索には向きません。',
            '正解です。bisect_left(prices, 900) - bisect_left(prices, 500) で O(log n) で範囲件数を求められます。',
            '二重ループは不要に O(n²) となり、件数が増えると極端に遅くなります。',
          ],
        },
      ];
      const bcRow = r8el('div', 'r8-b01-controls');
      const bcCode = r8el('pre', '');
      bcCode.style.cssText = 'margin:6px 0;padding:10px 12px;border-radius:6px;background:#0f172a;color:#f1f5f9;white-space:pre-wrap;font-size:0.84rem;line-height:1.55;';
      const bcAct = r8el('div', 'r8-b01-controls');
      const bcOut = r8el('div', 'r8-b01-output');
      const bcBtns = [];
      function loadBCase(idx) {
        const c = bCases[idx];
        bcBtns.forEach((b, i) => b.setAttribute('aria-pressed', String(i === idx)));
        bcCode.textContent = c.code;
        bcAct.innerHTML = '';
        c.options.forEach((opt, oi) => {
          const ob = r8button(opt, () => {
            Array.from(bcAct.querySelectorAll('button')).forEach((b, bi) => b.setAttribute('aria-pressed', String(bi === oi)));
            bcOut.className = 'r8-b01-output ' + (oi === c.correct ? 'is-ok' : 'is-err');
            bcOut.innerHTML = `<strong>${oi === c.correct ? '判定OK：' : '見直し：'}</strong>${esc(c.why[oi])}`;
          });
          bcAct.append(ob);
        });
        bcOut.className = 'r8-b01-output';
        bcOut.textContent = '損益分岐点とデータ構造の性質を考えて選んでください。';
      }
      bCases.forEach((c, i) => {
        const b = r8button(c.label, () => loadBCase(i));
        bcBtns.push(b); bcRow.append(b);
      });
      loadBCase(0);
      box.append(controls, barsWrap, out, bHead, bcRow, bcCode, bcAct, bcOut);
    } else if (widget.kind === 'profile-bottleneck-sim') {
      const pre = r8el('pre', '');
      pre.style.cssText = 'margin:6px 0 10px;padding:10px 12px;border-radius:6px;background:#0f172a;color:#f1f5f9;white-space:pre;overflow-x:auto;font-size:0.82rem;line-height:1.5;';
      pre.textContent = 'cProfile 上位3関数（全体 0.583s）\n  1. has_dup_slow : tottime = 0.576s (98.8%)  ← seen = [] に x in seen\n  2. list.append  : tottime = 0.003s ( 0.5%)\n  3. set.add      : tottime = 0.002s ( 0.3%)';
      const choices = [
        { label: 'has_dup_slow を seen=set() へ変更', ok: true, msg: '正解！全体の 98.8% を占める本丸を O(n²)→O(n) にすると、0.583s → 約0.006s（約97倍速）へ劇的に改善します。' },
        { label: 'set.add を micro 最適化する（0.3%）', ok: false, msg: 'アムダールの法則より、0.3% の部分を仮に0秒（無限倍速）にしても全体は 0.583s → 0.581s（1.003倍）しか速くなりません。' },
        { label: '全体を勘で並列化・キャッシュ追加する', ok: false, msg: '計測した本丸は単純な O(n²) 探索です。並列化やキャッシュは複雑さと無効化バグだけを増やす典型的な早期最適化です。' },
      ];
      const controls = r8el('div', 'r8-b01-controls');
      const out = r8el('div', 'r8-b01-output');
      const btns = [];
      choices.forEach((c, i) => {
        const b = r8button(c.label, () => {
          btns.forEach((x, j) => x.setAttribute('aria-pressed', String(j === i)));
          out.className = 'r8-b01-output ' + (c.ok ? 'is-ok' : 'is-err');
          out.innerHTML = `<strong>${c.ok ? '判定OK：' : '効果薄・見直し：'}</strong>${esc(c.msg)}`;
        });
        btns.push(b); controls.append(b);
      });
      btns[0].setAttribute('aria-pressed', 'false');
      out.textContent = 'アムダールの法則を意識して、最初に手をつけるべき改善先を1つ選んでください。';
      box.append(pre, controls, out);
    } else if (widget.kind === 'http-status-sim') {
      const codes = [
        { code: '200 OK', cls: 'is-ok', side: '成功（2xx）', retry: '不要', meaning: '要求が正常に完了し、本文（JSON等）に結果が返りました。ただし「200でも中身のスキーマや値（負数など）が仕様違反」のことはあります。', py: 'status == 200 でも json.loads() 後に型と範囲を検証する。' },
        { code: '201 Created', cls: 'is-ok', side: '成功（2xx）', retry: '不要', meaning: 'POST などで新しいリソースの作成が成功しました。多くのAPIで Location ヘッダーや作成済みIDが返ります。', py: '200 だけでなく 201 も成功として扱う（例: 200 <= status < 300）。' },
        { code: '400 Bad Request', cls: 'is-err', side: 'クライアント起因（4xx）', retry: '不可（同じ要求では直らない）', meaning: '必須項目抜け・JSON構文ミス・不正な値など、送った要求の形に問題があります。', py: '即座に停止し、リクエスト本文とAPI仕様書（必須項目・型）を照合する。' },
        { code: '401 Unauthorized', cls: 'is-err', side: 'クライアント起因（4xx）', retry: '不可（資格情報を直すまで）', meaning: '「あなたは誰か」を確認できていません（認証エラー）。APIキー未設定・トークン期限切れが典型です。', py: '認証ヘッダーや有効期限を確認する。秘密鍵をコードやログへ直書きしない。' },
        { code: '403 Forbidden', cls: 'is-err', side: 'クライアント起因（4xx）', retry: '不可（権限変更まで）', meaning: '本人確認はできましたが、その操作を実行する権限がありません（認可エラー）。401と混同しないこと。', py: '権限範囲（スコープ）や対象リソースの所有権を仕様で確認する。' },
        { code: '404 Not Found', cls: 'is-err', side: 'クライアント起因（4xx）', retry: '原則不可', meaning: '指定されたURLやIDの対象が存在しません。URLのタイプミスや削除済みIDを確認します。', py: 'urllib.error.HTTPError(code=404) として捕捉し、対象不存在を明確に扱う。' },
        { code: '429 Too Many Requests', cls: 'is-err', side: 'レート制限（4xx）', retry: '可（Retry-After を守る）', meaning: '短時間に要求を送りすぎて制限に達しました。応答ヘッダー Retry-After があれば必ずその秒数以上待ちます。', py: 'Retry-After 秒待機＋回数上限付きで再試行する（連打すると悪化）。' },
        { code: '500 Internal Server Error', cls: 'is-err', side: 'サーバー起因（5xx）', retry: '条件付き（冪等な操作のみ）', meaning: 'サーバー内部で予期しない障害が発生しました。ただし「処理が途中で完了していた」可能性も否定できません。', py: 'GETなど冪等なら指数バックオフ+ジッターで少数回再試行。POSTは結果不明扱い！' },
        { code: '503 Service Unavailable', cls: 'is-err', side: 'サーバー起因（5xx）', retry: '可（冪等＋上限＋待機）', meaning: '一時的な過負荷やメンテナンスで応答できない状態です。Retry-After が付くこともあります。', py: '回数上限・指数バックオフ・ジッター付きで再試行し、失敗時は利用者へ明示報告。' },
      ];
      const controls = r8el('div', 'r8-b01-controls');
      const out = r8el('div', 'r8-b01-output');
      const btns = [];
      function pick(idx) {
        const c = codes[idx];
        btns.forEach((b, i) => b.setAttribute('aria-pressed', String(i === idx)));
        out.className = 'r8-b01-output ' + c.cls;
        out.innerHTML = `<strong>${esc(c.code)}</strong> ／ 分類：${esc(c.side)} ／ 自動再試行：<strong>${esc(c.retry)}</strong><br>${esc(c.meaning)}<br><small>Python側の扱い：${esc(c.py)}</small>`;
      }
      codes.forEach((c, i) => {
        const b = r8button(c.code, () => pick(i));
        btns.push(b); controls.append(b);
      });
      pick(0);
      box.append(controls, out);
    } else if (widget.kind === 'retry-safety-sim') {
      const scenarios = [
        {
          label: '① GET /stock/A が 503',
          detail: '在庫の参照（読み取り専用・安全なメソッド）が一時過負荷で 503 Service Unavailable を返しました。',
          correct: 1,
          options: ['即座に無限ループで連打する', '上限付き・指数バックオフ＋ジッターで再試行する', '入力ミスなので絶対に再試行しない'],
          why: [
            '待機なし・上限なしで連打すると、混雑中のサーバーを完全に落とす原因になります。',
            '正解です。GETは安全・冪等なため、回数上限（例：3回）と待機時間＋ジッターを付けて再試行できます。',
            '503は一時的なサーバー過負荷であり入力ミス（400）とは異なります。適切な待機で回復する見込みがあります。',
          ],
        },
        {
          label: '② POST /orders がタイムアウト',
          detail: '注文作成 POST（非冪等・Idempotency-Key なし）を送ったところ、応答が届かずタイムアウトしました。サーバー側で注文が確定済みかは分かりません。',
          correct: 2,
          options: ['失敗と断定して即座に同じPOSTを再送する', '成功したと思い込んで完了画面を出す', '結果不明として扱い自動再送しない（照会またはIdempotency-Key対応）'],
          why: [
            'タイムアウトは「未処理」ではなく「結果不明」です。そのまま再送すると二重注文・二重課金事故を起こします。',
            '処理がサーバーに届いていなかった場合、注文が消えたまま利用者へ嘘の完了を伝えてしまいます。',
            '正解です。非冪等なPOSTは自動再送せず、注文一覧の照会や冪等性キー（Idempotency-Key）の仕組みで安全を確保します。',
          ],
        },
        {
          label: '③ POST /orders が 400',
          detail: 'quantity に文字列 "abc" を送ってしまい、400 Bad Request が返りました。',
          correct: 0,
          options: ['再試行せず止めて、入力データとAPI契約を修正する', '3回まで指数バックオフで同じ要求を再送する', 'timeout秒数を60秒へ延ばして再実行する'],
          why: [
            '正解です。400はリクエスト内容の誤りなので、何度送っても同じ失敗になります。送信前に検証を直します。',
            '不正な入力は何回再試行しても正しくなりません。無駄な通信負荷を増やすだけです。',
            '応答は既に400で返っているため、タイムアウトを延ばしても解決しません。',
          ],
        },
        {
          label: '④ GET /items が 429',
          detail: '429 Too Many Requests とヘッダー Retry-After: 2 が返りました。',
          correct: 1,
          options: ['Retry-Afterを無視して0.1秒ごとに送り直す', 'Retry-After（2秒以上）待ってから上限付きで再試行する', 'URLを変えて制限を回避しようと連打する'],
          why: [
            '制限を無視して連打すると、IP遮断やAPIキー停止につながります。',
            '正解です。サーバーが指定した Retry-After の秒数を尊重し、回数上限付きで穏やかに再試行します。',
            '制限回避の連打は利用規約違反・障害拡大の原因になるため厳禁です。',
          ],
        },
      ];
      const sRow = r8el('div', 'r8-b01-controls');
      const sDesc = r8el('pre', '');
      sDesc.style.cssText = 'margin:6px 0;padding:10px 12px;border-radius:6px;background:#0f172a;color:#f1f5f9;white-space:pre-wrap;font-size:0.85rem;line-height:1.55;';
      const sAct = r8el('div', 'r8-b01-controls');
      const sOut = r8el('div', 'r8-b01-output');
      const sBtns = [];
      function loadS(idx) {
        const sc = scenarios[idx];
        sBtns.forEach((b, i) => b.setAttribute('aria-pressed', String(i === idx)));
        sDesc.textContent = sc.detail;
        sAct.innerHTML = '';
        sc.options.forEach((opt, oi) => {
          const ob = r8button(opt, () => {
            Array.from(sAct.querySelectorAll('button')).forEach((b, bi) => b.setAttribute('aria-pressed', String(bi === oi)));
            sOut.className = 'r8-b01-output ' + (oi === sc.correct ? 'is-ok' : 'is-err');
            sOut.innerHTML = `<strong>${oi === sc.correct ? '判定OK：' : '見直し：'}</strong>${esc(sc.why[oi])}`;
          });
          sAct.append(ob);
        });
        sOut.className = 'r8-b01-output';
        sOut.textContent = 'RFC 9110 の冪等性とステータスコードの意味を踏まえて、最も安全な対応を選んでください。';
      }
      scenarios.forEach((sc, i) => {
        const b = r8button(sc.label, () => loadS(i));
        sBtns.push(b); sRow.append(b);
      });
      loadS(0);
      box.append(sRow, sDesc, sAct, sOut);
    } else if (widget.kind === 'env-diag-sim') {
      const cases = [
        {
          id: 'mod',
          label: '事例① ModuleNotFoundError',
          symptom: '昨日まで動いていた python report.py が、今朝いきなり ModuleNotFoundError: No module named \'requests\' で停止しました。',
          cmds: {
            pwd: { label: 'pwd（現在地）', out: '/home/me/sales-app  （正しいフォルダ）' },
            exec: { label: 'sys.executable（Python実体）', out: '/usr/bin/python3  ← .venv/bin/python ではない！' },
            status: { label: 'git status', out: 'nothing to commit, working tree clean  （コードは変更なし）' },
            diff: { label: 'git diff HEAD~1', out: '（直前の変更なし）' },
          },
          choices: [
            { label: 'グローバルPythonへ pip install requests し直す', ok: false, msg: '案件ごとに版が衝突しやすくなります。コードも無変更で、実体が .venv 以外を指していただけです。' },
            { label: '仮想環境 (.venv) を有効化し、.venv 内の python で実行する', ok: true, msg: '正解！sys.executable がシステム側を指しており、git status もクリーンだったため「コードではなく環境の切替忘れ」と特定できました。' },
            { label: 'report.py の import requests を消して書き直す', ok: false, msg: '原因が環境ズレなのに動作中のコードを壊してしまいます。' },
          ],
        },
        {
          id: 'csv',
          label: '事例② FileNotFoundError',
          symptom: 'python src/report.py を実行すると FileNotFoundError: sales.csv が発生します。ファイル自体は確かに存在します。',
          cmds: {
            pwd: { label: 'pwd（現在地）', out: '/home/me  ← プロジェクト直下(/sales-app)の1つ上にいる！' },
            exec: { label: 'sys.executable（Python実体）', out: '/home/me/sales-app/.venv/bin/python  （正常）' },
            status: { label: 'git status', out: 'fatal: not a git repository (or any of the parent directories): .git' },
            diff: { label: 'git diff HEAD~1', out: '（.git が見つからないため実行不可）' },
          },
          choices: [
            { label: 'sales.csv を複製してあちこちのフォルダへ配る', ok: false, msg: 'コピーが増えるとどのCSVが最新か分からなくなり、データの食い違い事故を招きます。' },
            { label: 'cd sales-app でプロジェクト直下へ移動し、必要なら Path(__file__).parent 基準で参照する', ok: true, msg: '正解！pwd と git status のエラーの両方が「現在地（cwd）が1階層ズレている」ことを明確に示していました。' },
            { label: 'Git をアンインストールして再インストールする', ok: false, msg: 'Gitの故障ではなく、今いるフォルダ（cwd）の問題です。' },
          ],
        },
        {
          id: 'bug',
          label: '事例③ 計算結果が突然ズレた',
          symptom: 'エラーは出ないのに、昨日まで「1000円→割引100円」だった結果が今日は「0円」と表示されます。',
          cmds: {
            pwd: { label: 'pwd（現在地）', out: '/home/me/sales-app  （正常）' },
            exec: { label: 'sys.executable（Python実体）', out: '/home/me/sales-app/.venv/bin/python  （正常）' },
            status: { label: 'git status', out: 'modified: discount.py  （未コミットの変更が1件ある）' },
            diff: { label: 'git diff', out: '--- a/discount.py\n+++ b/discount.py\n- if price >= 1000:\n+ if price > 1000:' },
          },
          choices: [
            { label: 'pip install --upgrade して最新ライブラリにする', ok: false, msg: '環境は正常で、原因は未コミットの discount.py の境界条件ミスです。' },
            { label: 'discount.py の > を仕様どおり >= に戻す（または確認して git restore）', ok: true, msg: '正解！git status と git diff で「直近の変更1行が境界条件 >= を > にすり替えた」と即座に特定できました。' },
            { label: 'venv を作り直す', ok: false, msg: '環境を再構築しても discount.py のコードバグは直りません。' },
          ],
        },
      ];
      let curIdx = 0;
      let revealed = new Set();
      const wrap = r8el('div', 'r8-git-lab');
      const caseRow = r8el('div', 'r8-b01-controls');
      const symEl = r8el('div', 'r8-b01-output');
      const cmdRow = r8el('div', 'r8-b01-controls');
      const cluesEl = r8el('div', 'r8-diag-clues');
      const ansTitle = r8el('strong', '', '集めた証拠から原因と正しい対処を選ぶ：');
      const ansRow = r8el('div', 'r8-b01-controls');
      const verdictEl = r8el('div', 'r8-b01-output');
      const caseBtns = [];

      function renderCase() {
        const c = cases[curIdx];
        caseBtns.forEach((b, i) => b.setAttribute('aria-pressed', String(i === curIdx)));
        symEl.className = 'r8-b01-output is-err';
        symEl.innerHTML = `<strong>症状：</strong>${esc(c.symptom)}`;
        cmdRow.replaceChildren();
        Object.entries(c.cmds).forEach(([k, info]) => {
          const btn = r8button(info.label, () => {
            revealed.add(k);
            btn.setAttribute('aria-pressed', 'true');
            renderClues();
          });
          btn.setAttribute('aria-pressed', String(revealed.has(k)));
          cmdRow.append(btn);
        });
        renderClues();
        ansRow.replaceChildren();
        c.choices.forEach((ch) => {
          ansRow.append(r8button(ch.label, () => {
            verdictEl.className = 'r8-b01-output ' + (ch.ok ? 'is-ok' : 'is-err');
            verdictEl.textContent = ch.msg;
          }));
        });
        verdictEl.className = 'r8-b01-output';
        verdictEl.textContent = '上の読み取り専用コマンドで証拠を集めてから、原因を選んでください。';
      }
      function renderClues() {
        const c = cases[curIdx];
        cluesEl.replaceChildren();
        if (!revealed.size) {
          cluesEl.innerHTML = '<div class="r8-diag-clue">（まだ診断コマンドを実行していません）</div>';
          return;
        }
        revealed.forEach((k) => {
          const boxClue = r8el('div', 'r8-diag-clue');
          boxClue.innerHTML = `<strong>$ ${esc(c.cmds[k].label)}</strong><pre>${esc(c.cmds[k].out)}</pre>`;
          cluesEl.append(boxClue);
        });
      }
      cases.forEach((c, i) => {
        const b = r8button(c.label, () => { curIdx = i; revealed = new Set(); renderCase(); });
        caseBtns.push(b); caseRow.append(b);
      });
      wrap.append(caseRow, symEl, cmdRow, cluesEl, ansTitle, ansRow, verdictEl);
      renderCase();
      box.append(wrap);
    } else if (widget.kind === 'diff-audit-sim') {
      const hunks = [
        {
          id: 'h1',
          label: '差分① discount.py（境界条件）',
          spec: '仕様：購入金額 1000円以上 を割引対象（100円引き）にする。',
          lines: [
            ['meta', '--- a/discount.py'],
            ['meta', '+++ b/discount.py'],
            ['hunk', '@@ -10,4 +10,4 @@ def calc_discount(price):'],
            ['ctx', ' def calc_discount(price):'],
            ['del', '-    if price >= 1000:'],
            ['add', '+    if price > 1000:'],
            ['ctx', '         return 100'],
          ],
          correct: 'boundary',
          why: {
            ok: 'NG！1000円ちょうどのとき >= は割引(100)、> は割引なし(0)に変わっています。境界値テストを通り抜ける典型的なバグです。',
            boundary: '正解！仕様は「1000円以上」なので >= が必要です。- 行と + 行の比較演算子1文字の違いを必ず確認します。',
            deleted: '今回は行の削除（ガード消滅）ではなく、>= から > への境界条件のすり替えです。',
            secret: '今回は秘密情報や一時ログの混入はありません。比較演算子の境界変化に注目しましょう。',
          },
        },
        {
          id: 'h2',
          label: '差分② payment.py（検証削除）',
          spec: '仕様：負の金額は受け付けず ValueError にする。AIへの依頼は「エラー文言の言い回し改善のみ」。',
          lines: [
            ['meta', '--- a/payment.py'],
            ['meta', '+++ b/payment.py'],
            ['hunk', '@@ -4,5 +4,3 @@ def charge(amount):'],
            ['ctx', ' def charge(amount):'],
            ['del', '-    if amount < 0:'],
            ['del', '-        raise ValueError("金額が負です")'],
            ['ctx', '     return int(amount * 1.1)'],
          ],
          correct: 'deleted',
          why: {
            ok: 'NG！依頼外の入力検証（負の金額ガード）が丸ごと削除されています。- 行をすべて読まないと見逃す重大な不具合です。',
            boundary: '境界演算子の変更ではなく、バリデーション処理そのものが削除されています。',
            deleted: '正解！AIが依頼範囲外で既存の安全チェック（raise ValueError）を消した典型例です。差し戻して復元させます。',
            secret: '秘密情報は混入していません。赤い - 行で何のチェックが消えたかを確認します。',
          },
        },
        {
          id: 'h3',
          label: '差分③ config.py（秘密情報）',
          spec: '仕様：APIキーは環境変数 os.environ から読み、コードに直書きしない。',
          lines: [
            ['meta', '--- a/config.py'],
            ['meta', '+++ b/config.py'],
            ['hunk', '@@ -1,2 +1,2 @@'],
            ['del', '-API_KEY = os.environ["API_KEY"]'],
            ['add', '+API_KEY = "sk-live-9f8a7b6c5d4e3f"'],
          ],
          correct: 'secret',
          why: {
            ok: 'NG！本物のAPIキーらしき文字列が + 行に追加されています。commit→push すると履歴から永続的に漏洩します。',
            boundary: '数値の境界バグではなく、秘密情報のハードコード混入です。',
            deleted: '環境変数読み込みから直書きへの差し替えであり、最大のリスクは「秘密情報の履歴混入・漏洩」です。',
            secret: '正解！git diff --staged で + 行を点検し、コミット前に必ず差し戻して .env / 環境変数へ戻します。',
          },
        },
      ];
      let cur = 0;
      const done = new Set();
      const wrap = r8el('div', 'r8-git-lab');
      const tabs = r8el('div', 'r8-b01-controls');
      const specEl = r8el('p', '', '');
      const diffEl = r8el('div', 'r8-diff-view');
      const judgeRow = r8el('div', 'r8-b01-controls');
      const out = r8el('div', 'r8-b01-output');
      const tabBtns = [];
      const choices = [
        ['ok', '採用 OK（問題なし）'],
        ['boundary', '差し戻し：境界バグ'],
        ['deleted', '差し戻し：例外/検証の削除'],
        ['secret', '差し戻し：秘密情報の混入'],
      ];
      function draw() {
        const h = hunks[cur];
        tabBtns.forEach((b, i) => b.setAttribute('aria-pressed', String(i === cur)));
        specEl.innerHTML = `<strong>${esc(h.spec)}</strong>（監査完了 ${done.size}/${hunks.length}件）`;
        diffEl.innerHTML = h.lines.map(([k, txt]) => `<span class="r8-diff-line r8-diff-${k}">${esc(txt)}</span>`).join('');
        out.className = 'r8-b01-output';
        out.textContent = '赤い -（削除）行と緑の +（追加）行を仕様と見比べて、採用か差し戻し理由を選んでください。';
      }
      hunks.forEach((h, i) => {
        const b = r8button(h.label, () => { cur = i; draw(); });
        tabBtns.push(b); tabs.append(b);
      });
      choices.forEach(([k, lbl]) => {
        judgeRow.append(r8button(lbl, () => {
          const h = hunks[cur];
          const ok = k === h.correct;
          if (ok) done.add(h.id);
          out.className = 'r8-b01-output ' + (ok ? 'is-ok' : 'is-err');
          out.textContent = h.why[k];
          specEl.innerHTML = `<strong>${esc(h.spec)}</strong>（監査完了 ${done.size}/${hunks.length}件）`;
        }));
      });
      wrap.append(tabs, specEl, diffEl, judgeRow, out);
      draw();
      box.append(wrap);
    } else if (widget.kind === 'import-sim') {
      const cases = {
        stdlib: {
          label: 'import pathlib（標準）',
          code: 'import pathlib',
          shadow: false,
          hit: '② 標準ライブラリ（Python本体に同梱）',
          note: 'pip install 不要でどこからでも使えます。',
          ok: true,
        },
        shadow: {
          label: 'import json（同名json.py衝突）',
          code: 'import json\njson.loads("{}")',
          shadow: true,
          hit: '① 作業フォルダ内の自作 json.py（横取り発生！）',
          note: '失敗！AttributeError: module \'json\' has no attribute \'loads\'。作業フォルダが sys.path の先頭にあるため、自作ファイルが標準の json を隠してしまいました。ファイル名を my_json_demo.py 等に変えます。',
          ok: false,
        },
        pillow: {
          label: 'import PIL（配布名は Pillow）',
          code: 'from PIL import Image',
          shadow: false,
          hit: '③ .venv/site-packages/PIL/（pip install Pillow で導入）',
          note: '配布名（PyPI名：Pillow）と import 名（PIL）が異なる代表例です。import Pillow と書くと ModuleNotFoundError になります。',
          ok: true,
        },
        pkg: {
          label: 'from shop.calc import unit_cost',
          code: 'from shop.calc import unit_cost',
          shadow: false,
          hit: '① 作業フォルダ内の shop/calc.py（自作パッケージ）',
          note: 'shop/ フォルダの中の calc.py モジュールから unit_cost 関数を読み込みます。現在地(cwd)が shop/ の親フォルダである必要があります。',
          ok: true,
        },
      };
      const wrap = r8el('div', 'r8-git-lab');
      const btnsEl = r8el('div', 'r8-b01-controls');
      const codeEl = r8el('pre', 'r8-git-term');
      const grid = r8el('div', 'r8-b01-grid');
      const out = r8el('div', 'r8-b01-output');
      const btns = {};
      function show(k) {
        const c = cases[k];
        Object.entries(btns).forEach(([bk, b]) => b.setAttribute('aria-pressed', String(bk === k)));
        codeEl.textContent = c.code;
        grid.innerHTML =
          `<div class="r8-b01-card"><strong>① 実行フォルダ (cwd)</strong>${c.shadow ? '<span class="r8-git-badge is-modified">json.py 衝突!</span>' : (k === 'pkg' ? '<span class="r8-git-badge is-clean">HIT: shop/calc.py</span>' : '該当なし')}</div>` +
          `<div class="r8-b01-card"><strong>② 標準ライブラリ</strong>${k === 'stdlib' ? '<span class="r8-git-badge is-clean">HIT: pathlib</span>' : (c.shadow ? '探索前に①で停止' : '該当なし')}</div>` +
          `<div class="r8-b01-card"><strong>③ .venv/site-packages</strong>${k === 'pillow' ? '<span class="r8-git-badge is-clean">HIT: PIL</span>' : '該当なし'}</div>`;
        out.className = 'r8-b01-output ' + (c.ok ? 'is-ok' : 'is-err');
        out.innerHTML = `<strong>参照先：</strong>${esc(c.hit)}<br>${esc(c.note)}`;
      }
      Object.entries(cases).forEach(([k, c]) => {
        const b = r8button(c.label, () => show(k));
        btns[k] = b; btnsEl.append(b);
      });
      wrap.append(btnsEl, codeEl, grid, out);
      show('stdlib');
      box.append(wrap);
    } else if (widget.kind === 'pip-audit-sim') {
      const items = [
        {
          id: 'p1',
          label: '提案① 標準ライブラリ混入',
          cmd: 'pip install json pathlib requests',
          correct: 'std',
          why: {
            ok: 'NG！json と pathlib は標準ライブラリなのでインストール不要です。しかも素の pip で版指定もありません。',
            std: '正解！json/pathlib はPython標準同梱のため削除し、.venv を有効化して python -m pip install requests==2.32.3 のように実行します。',
            fake: 'requests 自体は実在する定番ライブラリです。主な誤りは標準ライブラリの混入と素の pip 使用です。',
            sudo: 'ここには sudo は含まれていません。標準ライブラリの混入と環境ズレに注意します。',
          },
        },
        {
          id: 'p2',
          label: '提案② 怪しいパッケージ名',
          cmd: 'python -m pip install fast-excel-ai-helper-2026',
          correct: 'fake',
          why: {
            ok: 'NG！AIが作り出した架空名や、似た名前の悪意ある偽パッケージ（タイポスクワッティング）の危険があります。',
            std: 'Excel処理は標準ライブラリだけでは足りないため、問題は「見慣れない外部パッケージ名の真偽未確認」です。',
            fake: '正解！PyPI や公式ドキュメントで実在・開発元・保守状況を確認するまで絶対にインストールしません（定番は openpyxl 等）。',
            sudo: '管理者権限は使っていませんが、未確認パッケージの実行はそれ自体が危険です。',
          },
        },
        {
          id: 'p3',
          label: '提案③ 管理者権限＋全体破壊',
          cmd: 'sudo pip install --break-system-packages numpy',
          correct: 'sudo',
          why: {
            ok: 'NG！OS管理下のPythonに管理者権限で上書きすると、システムツールが壊れる危険があります。',
            std: 'numpy は外部パッケージなので標準ではありません。問題は --break-system-packages と sudo の濫用です。',
            fake: 'numpy は実在する超定番ライブラリです。危険なのは「導入先と権限の選び方」です。',
            sudo: '正解！PEP 668 の保護を強制解除せず、.venv を作って python -m pip install numpy で安全に隔離します。',
          },
        },
      ];
      let cur = 0;
      const done = new Set();
      const wrap = r8el('div', 'r8-git-lab');
      const tabs = r8el('div', 'r8-b01-controls');
      const cmdEl = r8el('pre', 'r8-git-term');
      const statusEl = r8el('div', '');
      const judgeRow = r8el('div', 'r8-b01-controls');
      const out = r8el('div', 'r8-b01-output');
      const tabBtns = [];
      const choices = [
        ['ok', 'そのまま実行 OK'],
        ['std', '差し戻し：標準混入／素のpip'],
        ['fake', '差し戻し：実在・配布元の未確認'],
        ['sudo', '差し戻し：sudo／全体環境破壊'],
      ];
      function draw() {
        const it = items[cur];
        tabBtns.forEach((b, i) => b.setAttribute('aria-pressed', String(i === cur)));
        statusEl.innerHTML = `<strong>AIの提案コマンドを確認してください</strong>（監査完了 ${done.size}/${items.length}件）`;
        cmdEl.textContent = `$ ${it.cmd}`;
        out.className = 'r8-b01-output';
        out.textContent = 'コピペ実行する前に、危険な点・無駄な点を見抜いて判定してください。';
      }
      items.forEach((it, i) => {
        const b = r8button(it.label, () => { cur = i; draw(); });
        tabBtns.push(b); tabs.append(b);
      });
      choices.forEach(([k, lbl]) => {
        judgeRow.append(r8button(lbl, () => {
          const it = items[cur];
          const ok = k === it.correct;
          if (ok) done.add(it.id);
          out.className = 'r8-b01-output ' + (ok ? 'is-ok' : 'is-err');
          out.textContent = it.why[k];
          statusEl.innerHTML = `<strong>AIの提案コマンドを確認してください</strong>（監査完了 ${done.size}/${items.length}件）`;
        }));
      });
      wrap.append(tabs, statusEl, cmdEl, judgeRow, out);
      draw();
      box.append(wrap);
    }
    container.append(box);
  }

  function renderB01LessonPage(page) {
    if (running) stopPython();
    const unit = unitByChId.get(page.chId);
    if (!unit) return;
    const main = document.getElementById('lesson');
    main.replaceChildren();
    main.className = 'remix-part1-page r8-p2-page';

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

    main.append(r8el('div', 'eyebrow', `${page.partTitle} ／ ${page.chDisplayTitle} ／ ${page.num}`));
    main.append(r8el('h1', '', `${page.num} ${page.title}`));

    const isFirstPageOfCh = page.num.endsWith('.1');
    if (page.chId === 'B01' && isFirstPageOfCh && unit.partIntroHtml) {
      const pWrap = r8el('section', 'remix-part-intro');
      pWrap.innerHTML = unit.partIntroHtml;
      main.append(pWrap);
    }
    if (isFirstPageOfCh && unit.chapterIntroHtml) {
      const chBox = r8el('section', 'remix-chapter-intro');
      chBox.setAttribute('aria-label', `${page.chDisplayTitle}の導入`);
      chBox.innerHTML = `<h2>${esc(page.chDisplayTitle)}の導入</h2>${unit.chapterIntroHtml}`;
      main.append(chBox);
    }

    const firstSpec = unit.sections[page.sections[0]];
    const pageIntroText = page.pageIntro || firstSpec?.pageIntro || '';
    if (pageIntroText) {
      main.append(r8el('div', 'goal r8-page-intro', pageIntroText));
    }

    const proseDiv = r8el('div', '');
    proseDiv.id = 'lesson-prose';
    const reqQs = [];
    const optQs = [];

    page.sections.forEach((sid) => {
      const spec = unit.sections[sid];
      if (!spec) return;
      const l = spec.virtual
        ? { id: `P2-${sid}`, title: spec.title || sid, goal: spec.goal || '' }
        : lessons[idxBySid.get(sid)];
      if (!l) return;

      const art = r8el('article', 'remix-subsec');
      art.id = `sec-${sid}`;
      art.dataset.sid = sid;
      if (!spec.virtual || page.sections.length > 1) appendSubsectionHeading(art, l, sid);

      const bodyWrap = r8el('div', 'remix-subsec-body');
      if (spec.fullHtml) {
        bodyWrap.innerHTML = spec.fullHtml;
      } else {
        bodyWrap.innerHTML = (spec.bridgeHtml || '') + (spec.diagramHtml || '')
          + `<div class="r8-b01-r7-base">${l.body || ''}</div>` + (spec.afterHtml || '');
      }
      art.append(bodyWrap);

      if (spec.widget) mountB01Widget(art, spec.widget);
      proseDiv.append(art);

      if (Array.isArray(spec.questions) && spec.questions.length) {
        const synLesson = { id: `P2-${sid}` };
        spec.questions.forEach((q, qi) => {
          const item = { l: synLesson, qi, q };
          if (q.required !== false) reqQs.push(item);
          else optQs.push(item);
        });
      } else {
        [l, ...(l.extra_questions || [])].forEach((q, qi) => {
          const item = { l, qi, q };
          if (q.required !== false) reqQs.push(item);
          else optQs.push(item);
        });
      }
    });
    main.append(proseDiv);

    proseDiv.querySelectorAll('[data-b01-supp]').forEach((btn) => {
      btn.addEventListener('click', () => goUnitSupplement(page.chId, btn.getAttribute('data-b01-supp')));
    });
    proseDiv.querySelectorAll('[data-unit-supp]').forEach((btn) => {
      const [cId, tid] = (btn.getAttribute('data-unit-supp') || '').split(':');
      btn.addEventListener('click', () => goUnitSupplement(cId || page.chId, tid));
    });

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
      proseDiv.after(td);
    }

    mountMergedRunner(page, main);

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

      reqQs.forEach((item, idx) => {
        const card = buildExerciseCard(item.l, item.qi, item.q, `理解確認 ${idx + 1}`, page.id);
        main.append(card);
        const cb = document.createElement('button');
        cb.type = 'button';
        cb.textContent = `問${idx + 1}`;
        cb.addEventListener('click', () => card.scrollIntoView({ behavior: 'smooth', block: 'start' }));
        chips.append(cb);
      });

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

    const supJump = r8el('section', 'r8-chapter-supplement-link');
    supJump.append(
      r8el('h2', '', '補足学習（任意）'),
      r8button(`第${page.chNum}章 補足学習ページを開く`, () => goUnitSupplement(page.chId)),
    );
    main.append(supJump);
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

  function renderB01CheckPage(page) {
    if (running) stopPython();
    const unit = unitByChId.get(page.chId);
    if (!unit) return;
    const spec = unit.chapterCheck;
    const main = document.getElementById('lesson');
    main.replaceChildren();
    main.className = 'remix-part1-page r8-p2-check-page';
    main.append(
      r8el('div', 'eyebrow', `${page.partTitle} ／ ${page.chDisplayTitle} ／ 章末問題`),
      r8el('h1', '', `${page.num} ${spec.title}`),
      r8el('div', 'goal r8-page-intro', spec.pageIntro),
    );

    const reqQs = [];
    const optQs = [];
    const synLesson = { id: `${page.chId}-check` };
    (spec.questions || []).forEach((q, qi) => {
      const item = { l: synLesson, qi, q };
      if (q.required !== false) reqQs.push(item);
      else optQs.push(item);
    });

    const guideBox = document.createElement('aside');
    guideBox.className = 'worked chapter-assessment-guide';
    guideBox.innerHTML = `<strong>${esc(spec.title)}（必須 ${reqQs.length}問 ／ 任意 ${optQs.length}問）</strong>
      <p>この章で身に付けた考え方をまとめて確認します。まずは必須問題を順番に解き、任意問題は必要に応じて下から開いてください。答えを見る前に「自分ならどう判断するか」を先に考えてみるのが効果的です。</p>`;
    main.append(guideBox);

    if (spec.summaryHtml) {
      const recapDiv = document.createElement('details');
      recapDiv.className = 'remix-summary-review';
      const recapSum = document.createElement('summary');
      recapSum.textContent = `第${page.chNum}章の要点まとめを開く（問題とは別に見直したいとき）`;
      recapDiv.append(recapSum);
      const wrap = r8el('div', 'remix-recap-prose r8-b01-summary');
      wrap.innerHTML = spec.summaryHtml;
      recapDiv.append(wrap);
      main.append(recapDiv);
    }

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

      reqQs.forEach((item, idx) => {
        const card = buildExerciseCard(item.l, item.qi, item.q, `問題 ${idx + 1}`, page.id);
        if (item.q.id) card.id = item.q.id;
        main.append(card);
        const cb = document.createElement('button');
        cb.type = 'button';
        cb.textContent = `問${idx + 1}`;
        cb.addEventListener('click', () => card.scrollIntoView({ behavior: 'smooth', block: 'start' }));
        chips.append(cb);
      });

      if (optQs.length) {
        const bank = document.createElement('details');
        bank.className = 'remix-optional-bank';
        const bSum = document.createElement('summary');
        bSum.textContent = `追加の練習・発展問題（任意・${optQs.length}問：飛ばして先へ進めます）`;
        bank.append(bSum);
        optQs.forEach((item, idx) => {
          const card = buildExerciseCard(item.l, item.qi, item.q, `任意問題 ${idx + 1}`, page.id);
          if (item.q.id) card.id = item.q.id;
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

    const supJump = r8el('aside', 'r8-chapter-supplement-link');
    supJump.innerHTML = '<h2>章の補足学習（任意）</h2><p>本文で扱い切れなかった区別・例外・疑問を詳しく確認できます。先に進んでも構いません。</p>';
    supJump.append(r8button('補足学習を開く', () => goUnitSupplement(page.chId)));
    main.append(supJump);
    appendFooterAndGuards(main, page);
  }

  function renderB01SupplementPage(page, topicId) {
    if (running) stopPython();
    const unit = unitByChId.get(page.chId);
    if (!unit) return;
    const spec = unit.supplement;
    const main = document.getElementById('lesson');
    main.replaceChildren();
    main.className = 'remix-part1-page r8-supplement-page r8-b01-supp-page';
    main.append(
      r8el('div', 'eyebrow', `${page.partTitle} ／ ${page.chDisplayTitle}`),
      r8el('h1', '', spec.title),
      r8el('p', 'goal', spec.intro),
    );
    const list = r8el('section', 'r8-supplement-questions'); list.id = 'lesson-prose';
    const toc = r8el('nav', 'r8-detail-toc'); toc.setAttribute('aria-label', '詳細補足の目次');
    toc.append(r8el('h2', '', '詳細補足の目次'));
    spec.topics.forEach((t) => toc.append(r8button(t.title, () => goUnitSupplement(page.chId, t.id))));
    list.append(toc);
    spec.topics.forEach((t) => {
      const art = r8el('article', 'r8-detail-topic'); art.id = 'supp-' + t.id;
      art.append(r8el('h2', '', t.title));
      const c = r8el('div', 'r8-detail-content'); c.innerHTML = t.html; art.append(c);
      const links = r8el('div', 'r8-detail-links');
      t.sids.forEach((rsid) => {
        const tp = pageBySid.get(rsid);
        const sInfo = secInfoBySid.get(rsid);
        const lObj = lessons[idxBySid.get(rsid)];
        if (tp) links.append(r8button(`本文 ${sInfo ? sInfo.secNum : tp.num} ${lObj ? lObj.title : tp.title}`, () => goPage(tp, rsid)));
      });
      art.append(links); list.append(art);
    });
    main.append(list);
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
      list.after(td);
    }
    appendFooterAndGuards(main, page);
    if (topicId && spec.topics.some((t) => t.id === topicId)) {
      document.getElementById('supp-' + topicId)?.scrollIntoView({ block: 'start' });
    }
  }

  function goUnitSupplement(chId, topicId) {
    const sup = pageById.get('SUP-' + chId);
    if (!sup) return;
    activePage = sup; pendingAnchorSid = null; index = sup.primaryIdx;
    try {
      const h = chId === 'B01' ? (topicId ? `#b01-supp/${topicId}` : '#b01-supp') : (topicId ? `#p2-supp/${chId}/${topicId}` : `#p2-supp/${chId}`);
      history.pushState(null, '', h);
    } catch {}
    remixNav(); renderB01SupplementPage(sup, topicId);
    if (!topicId) window.scrollTo(0, 0);
  }

  function goPage(pg, scrollSid) {
    if (!pg) return;
    activePage = pg;
    pendingAnchorSid = scrollSid || null;
    ui.openPages[pg.id] = true; saveUI();
    index = pg.primaryIdx;
    document.getElementById('guide-open')?.removeAttribute('aria-current');
    if (pg.type !== 'chapter-supplement' && typeof last !== 'undefined') last[lessons[index].track] = index;
    try {
      let hash;
      if (pg.kind === 'part2-check') hash = pg.chId === 'B01' ? '#b01-check' : `#p2-check/${pg.chId}`;
      else if (pg.kind === 'part2-supp') hash = pg.chId === 'B01' ? '#b01-supp' : `#p2-supp/${pg.chId}`;
      else if (pg.kind === 'part2-unit') hash = pg.chId === 'B01' ? '#b01/' + pg.sections[0] : `#p2/${pg.chId}/${pg.sections[0]}`;
      else if (pg.type === 'chapter-supplement') hash = '#supplement/' + pg.chId;
      else hash = (scrollSid && pg.partId === 'A' ? '#section/' + scrollSid : '#lesson/' + lessons[index].id);
      if (location.hash !== hash && !(scrollSid && location.hash === '#lesson/' + lessons[idxBySid.get(scrollSid)]?.id)) history.pushState(null, '', hash);
    } catch {}
    render();
    if (!scrollSid) window.scrollTo(0, 0);
  }

  // Wrap navigation & render globally so search, review, reference, hash routes, and track switches stay unified
  window.nav = remixNav;
  const origRender = window.render;
  window.render = function () {
    if (running) stopPython();
    const cur = lessons[index];
    if (activePage?.kind === 'part2-check') { remixNav(); renderB01CheckPage(activePage); return; }
    if (activePage?.kind === 'part2-supp') { remixNav(); renderB01SupplementPage(activePage, location.hash.split('/')[1]); return; }
    if (activePage?.kind === 'part2-unit') { remixNav(); renderB01LessonPage(activePage); return; }
    if (activePage?.type === 'chapter-supplement' && activePage.primaryIdx === index && location.hash.startsWith('#supplement/')) { remixNav(); renderSupplementPage(activePage); return; }
    if (cur && cur.track === 'python') {
      if (!activePage || !activePage.sections.includes(cur.stable_id)) {
        activePage = cur.stable_id ? pageBySid.get(cur.stable_id) || part1Pages[0] : part1Pages[0];
      }
      if (activePage && activePage.kind === 'part1') {
        remixNav();
        renderPart1Page(activePage);
        return;
      }
      if (activePage && activePage.kind === 'part2-unit') {
        remixNav();
        renderB01LessonPage(activePage);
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
    get supplementPages() { return supplementPages; },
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
  function followSubsection(){
    const explicit=location.hash.startsWith('#section/');
    if(!explicit && !location.hash.startsWith('#lesson/'))return false;
    const target=lessons[explicit?idxBySid.get(location.hash.slice(9)):idxById.get(location.hash.slice(8))];
    const pg=target && pageBySid.get(target.stable_id);
    if(pg?.partId!=='A')return false;
    goPage(pg,explicit || target.stable_id!==pg.sections[0] ? target.stable_id : undefined);return true;
  }
  function followB01Hash() {
    const h = location.hash;
    if (h === '#b01-check') { const p = pageById.get('B01-check'); if (p) { activePage = p; index = p.primaryIdx; remixNav(); renderB01CheckPage(p); return true; } }
    if (h === '#b01-supp' || h.startsWith('#b01-supp/')) { const tid = h.split('/')[1]; goUnitSupplement('B01', tid); return true; }
    if (h.startsWith('#b01/')) { const sid = h.slice(5); const p = pageBySid.get(sid); if (p?.kind === 'part2-unit') { activePage = p; index = p.primaryIdx; remixNav(); renderB01LessonPage(p); return true; } }
    if (h.startsWith('#p2-check/')) { const chId = h.slice(10); const p = pageById.get(chId + '-check'); if (p) { activePage = p; index = p.primaryIdx; remixNav(); renderB01CheckPage(p); return true; } }
    if (h.startsWith('#p2-supp/')) { const [, chId, tid] = h.split('/'); goUnitSupplement(chId, tid); return true; }
    if (h.startsWith('#p2/')) { const [, chId, sid] = h.split('/'); const p = pageBySid.get(sid); if (p?.kind === 'part2-unit' && p.chId === chId) { activePage = p; index = p.primaryIdx; remixNav(); renderB01LessonPage(p); return true; } }
    return false;
  }
  function followSupplement(){const [chId,topicId]=location.hash.slice(12).split('/');const p=pageById.get('SUP-'+chId);if(location.hash.startsWith('#supplement/') && p){activePage=p; pendingAnchorSid=null; index=p.primaryIdx; document.getElementById('guide-open')?.removeAttribute('aria-current');remixNav();renderSupplementPage(p);if(!topicId||!(ENRICH.details?.[chId]||[]).some(t=>t.id===topicId))window.scrollTo(0,0);}else if(activePage?.type==='chapter-supplement'&&location.hash.startsWith('#lesson/'))window.go(location.hash.slice(8));}
  window.addEventListener('hashchange', () => {if(!followB01Hash() && !followSubsection())followSupplement();});
  if(followB01Hash()) {} else if(location.hash.startsWith('#supplement/')) followSupplement(); else if(!followSubsection()) window.render();
})();

