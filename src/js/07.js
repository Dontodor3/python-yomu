                .filter(([k, t]) =>
                  (t.name + ' ' + t.en + ' ' + t.definition)
                    .toLowerCase()
                    .includes(q)
                )
                .map(
                  ([k, t]) =>
                    `<button data-term="${k}">${esc(t.name)}<small>${esc(t.level)}</small></button>`
                )
                .join('') || '<p>該当する用語はありません。</p>';
          };
          s.oninput = f;
          f();
          s.focus();
          return;
        }
        let t = terms[k];
        const entry=historyTerms.at(-1) || {key:k,lessonId:null,face:'full'};
        const lesson=lessons.find(l=>l.id===entry.lessonId);
        const local=lesson?.term_context?.[k];
        const tabs=lesson ? `<div class="dict-faces" role="group" aria-label="用語の説明範囲"><button type="button" data-dict-face="context" aria-pressed="${entry.face==='context'}">この節での意味</button><button type="button" data-dict-face="full" aria-pressed="${entry.face==='full'}">詳しい定義・関連</button></div>` : '';
        if(lesson && entry.face==='context'){
          b.innerHTML=`<h2>${esc(t.name)}</h2><p class="small">${esc(t.en)} ｜ ${esc(lesson.id+' '+lesson.title)}</p>${tabs}${local?`<h3>この節での定義</h3><p class="definition">${esc(local.definition)}</p><h3>この例では</h3><p>${esc(local.explanation)}</p><h3>具体例</h3><p><code>${esc(local.example)}</code></p>`:'<p>この節に合わせた説明は未整備です。詳しい定義・関連から従来の辞典を参照できます。</p>'}<button type="button" data-dict-face="full">詳しい定義・関連を見る</button>`;
          b.scrollTop=0;dlg.scrollTop=0;return;
        }
        b.innerHTML = `<h2>${esc(t.name)}</h2><p class="small">${esc(t.en)} ｜ ${esc(t.level)}</p>${tabs}<h3>まず意味を理解する</h3><div class="explain-text">${t.explain_html}</div>${t.visual || ''}<h3>定義</h3><p class="definition">${esc(t.definition)}</p><h3>分類・位置づけ</h3><p>${esc(t.category)}</p><h3>具体例・区別</h3><p>${esc(t.example)}</p><h3>関連用語</h3><div class="related">${t.related.map(r => `<button data-term="${r}">${esc(terms[r].name)}</button>`).join('')}</div><p class="small">本文の導入・参照箇所：${esc(t.section)}。</p><button data-lesson-id="${esc(t.section)}">本文の該当節へ移動</button>${t.source ? `<p class="small"><a href="${t.source}" target="_blank" rel="noopener noreferrer">関連する参考資料（原文）</a></p>` : ''}<button data-dict-home="1">用語辞典を検索</button>`;
        b.scrollTop = 0;
        dlg.scrollTop = 0;
      }
      document.addEventListener('click', e => {
        const face=e.target.closest('[data-dict-face]');
        if(face && dlg.open && historyTerms.length){
          const current=historyTerms.at(-1);current.face=face.dataset.dictFace;drawDict(current.key);document.querySelector(`.dict-faces [data-dict-face="${current.face}"]`)?.focus();return;
        }
        let b = e.target.closest('[data-term]');
        if (b) {
          e.preventDefault();
          e.stopPropagation();
          openDict(b.dataset.term, b.closest('#lesson') ? lessons[index].id : null);
          return;
        }
        if (e.target.closest('[data-dict-home]')) openDict('');
        let ref = e.target.closest('[data-lesson-id]');
        if (ref) {
          let i = lessons.findIndex(l => l.id === ref.dataset.lessonId);
          if (i >= 0) {
            dlg.close();
            go(i);
          }
        }
      });
      document.getElementById('dict-back').onclick = () => {
        if (historyTerms.length > 1) {
          historyTerms.pop();
          drawDict(historyTerms.at(-1).key);
        }
      };
      document.getElementById('dict-close').onclick = () => dlg.close();
      dlg.addEventListener('close', () => {
        if (dictTrigger && dictTrigger.isConnected) dictTrigger.focus();
      });
      document.getElementById('glossary-open').onclick = () => openDict('');

      /* One learning system: no legacy routes or old lesson renderers. */
      const examples = JSON.parse(
        document.getElementById('runner-data').textContent
      );
      const workerSource = document.getElementById('worker-source').textContent;
      let runWorker = null,
        runURL = null,
        runTimer = null,
        runID = 0,
        running = false;
      const sessionCode = new Map();
      const validStates = new Set(['未学習', '学習済', '理解保留', '要復習']);
      const stateKey = 'py-v5-progress',
        recordKey = 'py-v8-records';
      const lessonIds = new Set(lessons.map(l => l.id));
      const validMap = x => x && typeof x === 'object' && !Array.isArray(x);
      function readStore(key) {
        try {
          return JSON.parse(localStorage.getItem(key) || 'null');
        } catch {
          return null;
        }
      }
      function cleanStates(x) {
        const y = {};
        if (validMap(x))
          for (const [k, v] of Object.entries(x))
            if ((lessonIds.has(k) || k === '1.A') && validStates.has(v))
              y[k] = v;
        return y;
      }
      function cleanRecords(x) {
        const y = {};
        if (validMap(x))
          for (const [k, v] of Object.entries(x)) {
            const [id, n] = k.split('/');
            const l = lessons.find(a => a.id === id);
            const q = Number(n);
            const question = q === 0 ? l : l?.extra_questions?.[q - 1];
            if (
              question &&
              Number.isInteger(q) &&
              q >= 0 &&
              validMap(v) &&
              ['correct', 'wrong', 'revealed'].includes(v.status)
            )
              y[k] = { status: v.status };
          }
        return y;
      }
      states = cleanStates(states);
      if (!states.M1 && states['1.A']) states.M1 = states['1.A'];
      let records = cleanRecords(readStore(recordKey)?.answers),
        lastId = readStore(recordKey)?.last;
      let legacyArchive = {};
      for (const key of [
        'python-yomu:progress:v1',
        'python-yomu:textbook-progress:v1',
      ]) {
        const v = readStore(key);
        if (validMap(v)) legacyArchive[key] = v;
      }
      let importedArchive = readStore(recordKey)?.legacyArchive;
      if (validMap(importedArchive))
        legacyArchive = { ...importedArchive, ...legacyArchive };
      let storageOK = true;
      function persist() {
        lastId = lessons[index].id;
        try {
          localStorage.setItem(stateKey, JSON.stringify(states));
          localStorage.setItem(
            recordKey,
            JSON.stringify({
              answers: records,
              last: lessons[index].id,
              legacyArchive,
            })
          );
          storageOK = true;
        } catch {
          storageOK = false;
        }
        const el = document.getElementById('storage-note');
        if (el)
          el.textContent = storageOK
            ? 'このブラウザに保存（端末間同期なし）'
            : '保存できません。学習記録からJSONを書き出してください。';
      }
      function archiveSnapshot() {
        return {
          format: 'python-yomu-progress-v8',
          states: { ...states },
          answers: { ...records },
          last: lessons[index].id,
          legacyArchive,
        };
      }
      function downloadProgress() {
        const url = URL.createObjectURL(
          new Blob([JSON.stringify(archiveSnapshot(), null, 2)], {
            type: 'application/json',
          })
        );
        const a = document.createElement('a');
        a.href = url;
        a.download = 'python-progress-v8.json';
        a.click();
        setTimeout(() => URL.revokeObjectURL(url), 2000);
      }
      function mountRecord() {
        const panel = document.getElementById('record-body');
        const groups = ['python', 'math'];
        panel.innerHTML =
          '<p>学習状態は自分で選びます。演習の記録とは別です。旧教材の記録は保存しても、新版の学習済みには自動変換しません。</p><label>表示 <select id="record-filter"><option value="all">すべて</option><option value="review">理解保留・要復習・誤答・解答確認</option><option value="new">未学習</option></select></label>' +
          groups
            .map(t => {
              const ls = lessons.filter(l => l.track === t);
              return `<h3>${t === 'python' ? 'Python本編' : '情報数学'}</h3><p>${ls.filter(l => states[l.id] === '学習済').length} / ${ls.length} 学習済</p><div class="record-list">${ls
                .map(l => {
                  const a = Object.entries(records).filter(([k]) =>
                    k.startsWith(l.id + '/')
                  );
                  return `<button data-record-id="${l.id}"><span>${esc(l.id + ' ' + l.title)}</span><small>${esc(states[l.id] || '未学習')} · 正解 ${a.filter(([, v]) => v.status === 'correct').length}/${1 + (l.extra_questions?.length || 0)}</small></button>`;
                })
                .join('')}</div>`;
            })
            .join('') +
          `<h3>記録の保存と移動</h3><p>${storageOK ? 'このブラウザに記録を保存します。' : 'このブラウザでは永続保存できない場合があります。'} 別の端末やHTML版へ移す場合はJSONを保存し、移動先で読み込みます。旧Work記録：${Object.keys(legacyArchive).length ? '別枠で保持中' : 'この環境から取得できていません'}。</p><div class="actions"><button id="export-progress">記録を書き出す</button><button id="import-progress">記録を読み込む</button><input id="progress-file" type="file" accept=".json,application/json" hidden></div><p id="import-status" role="status"></p>`;
        panel.querySelector('#record-filter').onchange = e => {
          for (const b of panel.querySelectorAll('[data-record-id]')) {
            const id = b.dataset.recordId;
            const needsReview =
              ['理解保留', '要復習'].includes(states[id]) ||
              Object.entries(records).some(
                ([k, v]) => k.startsWith(id + '/') && v.status !== 'correct'
              );
            b.hidden =
              e.target.value === 'review'
                ? !needsReview
                : e.target.value === 'new'
                  ? Boolean(states[id] && states[id] !== '未学習')
                  : false;
          }
        };
        panel.querySelectorAll('[data-record-id]').forEach(
          b =>
            (b.onclick = () => {
              document.getElementById('records').close();
              go(lessons.findIndex(l => l.id === b.dataset.recordId));
            })
        );
        panel.querySelector('#export-progress').onclick = downloadProgress;
        panel.querySelector('#import-progress').onclick = () =>
          panel.querySelector('#progress-file').click();
        panel.querySelector('#progress-file').onchange = async e => {
          const file = e.target.files[0];
          if (!file) return;
          try {
            if (file.size > 2000000) throw Error('ファイルが大きすぎます');
            const x = JSON.parse(await file.text());
            if (x.format !== 'python-yomu-progress-v8')
              throw Error('v8の記録ファイルではありません');
            if (
              !confirm(
                '読み込んだファイルに含まれる学習状態・演習記録を反映しますか？ 現在の記録は必要なら先に書き出してください。'
              )
            )
              return;
            states = { ...states, ...cleanStates(x.states) };
            records = { ...records, ...cleanRecords(x.answers) };
            if (validMap(x.legacyArchive))
              legacyArchive = { ...legacyArchive, ...x.legacyArchive };
            persist();
            render();
            mountRecord();
            panel.querySelector('#import-status').textContent =
              '読み込みました。';
          } catch (err) {
            panel.querySelector('#import-status').textContent =
              '読み込み失敗：' + err.message;
          }
        };
      }
      function stopPython(message) {
        clearTimeout(runTimer);
        runID++;
        if (runWorker) runWorker.terminate();
        runWorker = null;
        if (runURL) URL.revokeObjectURL(runURL);
        runURL = null;
        running = false;
        if (message && document.querySelector('#live-status')) {
          document.querySelector('#live-status').textContent = message;
          setRunUI(false);
        }
      }
      function setRunUI(pending) {
        const box = document.getElementById('live-python');
        if (!box) return;
        box.querySelector('#live-run').disabled = pending;
        box.querySelector('#live-stop').disabled = !pending;
        box.querySelector('#live-code').readOnly = pending;
        box.querySelector('#live-example').disabled = pending;
        box.querySelector('#live-reset').disabled = pending;
      }
      function mountRunner() {
        const l = lessons[index],
          xs = examples[l.id];
        if (!xs?.length) return;
        const box = document.createElement('section');
        box.id = 'live-python';
        box.className = 'live-python';
        box.innerHTML = `<h2>実際のPythonで確かめる</h2><p>本文や操作図の説明とは別に、ここでは、書かれたコードを実際のPython処理系に渡します。例を選び、何が表示されるか予想してから実行できます。コードの数や文字を変えて試しても構いません。手入力は必須ではありません。</p><label for="live-example">実験例</label><select id="live-example"></select><p id="live-task"></p><label for="live-code">Pythonコード（編集可）</label><textarea id="live-code" spellcheck="false" autocapitalize="off" autocomplete="off" rows="6"></textarea><div class="actions"><button class="primary" id="live-run">Pythonを実行</button><button id="live-stop" disabled>停止</button><button id="live-reset">例に戻す</button><button id="live-restart">実行環境をリセット</button></div><p id="live-status" role="status" aria-live="polite">実行前。初回のみ実行環境をネットから読み込みます。</p><div class="live-result" hidden><h3>標準出力（printなどが出した文字）</h3><pre id="live-output"></pre><h3>エラー・標準エラー出力</h3><pre id="live-error"></pre></div><details><summary>実行環境について</summary><p>Pyodide 0.27.7（Python 3.12系）をブラウザの別の実行領域（Web Worker）で使用します。通常のスクリプトとして実行するため、式の値は自動表示されません。値を表示するにはprintを使います。実行ごとに名前の対応を新しくしますが、読み込んだモジュール等の状態は残り得ます。完全にやり直すには実行環境をリセットします。input()による対話入力や外部パッケージの自動追加は未対応です。図解はネット不要ですが、実行はCDNへの接続が必要です。信頼できるコードだけを試し、個人情報や秘密情報を入力しないでください。ブラウザ内の実行は完全な安全隔離ではありません。</p></details>`;
        const target = document.querySelector('main .exercise');
        target.before(box);
        const select = box.querySelector('#live-example'),
          code = box.querySelector('#live-code'),
          task = box.querySelector('#live-task'),
          status = box.querySelector('#live-status');
        xs.forEach((x, i) => select.add(new Option(x.title, String(i))));
        let saved = sessionCode.get(l.id);
        select.value = String(saved?.choice ?? 0);
        function paint(reset = false) {
          const x = xs[+select.value];
          code.value = reset ? x.code : (saved?.code ?? x.code);
          task.textContent = x.task;
          box.querySelector('.live-result').hidden = true;
          status.textContent = '実行前。予想してから実行してください。';
          sessionCode.set(l.id, { choice: +select.value, code: code.value });
        }
        paint(false);
        select.onchange = () => paint(true);
        code.oninput = () =>
          sessionCode.set(l.id, { choice: +select.value, code: code.value });
        box.querySelector('#live-reset').onclick = () => paint(true);
        box.querySelector('#live-stop').onclick = () =>
          stopPython(
            '停止しました。途中結果は表示しません。次回は実行環境を再読み込みします。'
          );
        box.querySelector('#live-restart').onclick = () => {
          stopPython('実行環境をリセットしました。次の実行時に読み込みます。');
          box.querySelector('.live-result').hidden = true;
        };
        box.querySelector('#live-run').onclick = () => {
          if (running) return;
          if (code.value.length > 20000) {
            status.textContent = 'コードが長すぎます（上限20,000文字）。';
            return;
          }
          running = true;
          const id = ++runID;
          setRunUI(true);
