          box.querySelector('.live-result').hidden = true;
          status.textContent = runWorker
            ? '実行を開始しています…'
            : 'Pythonの実行環境を読み込んでいます…';
          const fail = msg => {
            if (id === runID) stopPython(msg);
          };
          try {
            if (!runWorker) {
              runURL = URL.createObjectURL(
                new Blob([workerSource], { type: 'text/javascript' })
              );
              runWorker = new Worker(runURL);
            }
            runWorker.onerror = () =>
              fail(
                '実行環境を起動できませんでした。通信またはブラウザの制限を確認してください。'
              );
            runWorker.onmessage = ({ data }) => {
              if (data.id !== id || id !== runID) return;
              if (data.kind === 'ready') {
                clearTimeout(runTimer);
                status.textContent = 'Pythonで実行中…';
                runTimer = setTimeout(
                  () =>
                    fail('実行時間の上限（15秒）に達したため停止しました。'),
                  15000
                );
                return;
              }
              if (data.kind === 'unavailable') {
                fail(
                  '実行環境が利用できません。通信・ブラウザの制限を確認してください。詳細：' +
                    data.message
                );
                return;
              }
              if (data.kind !== 'result') return;
              clearTimeout(runTimer);
              running = false;
              setRunUI(false);
              const r = data.result;
              status.textContent = r.error
                ? 'Python ' + r.version + '：例外が発生しました。'
                : 'Python ' + r.version + '：実行が完了しました。';
              box.querySelector('#live-output').textContent =
                r.stdout === '' ? '（出力なし）' : r.stdout;
              box.querySelector('#live-error').textContent =
                (r.stderr || '') +
                (r.error
                  ? `${r.error.type}${r.error.line ? '（' + r.error.line + '行目）' : ''}\n${r.error.message}`
                  : r.stderr
                    ? ''
                    : '（なし）');
              box.querySelector('.live-result').hidden = false;
            };
            runTimer = setTimeout(
              () =>
                fail(
                  '読み込み時間の上限（90秒）に達しました。ネット接続を確認してください。'
                ),
              90000
            );
            runWorker.postMessage({ id, code: code.value });
          } catch (e) {
            fail('実行環境を起動できません：' + e.message);
          }
        };
      }
      const baseRender = render;
      render = function () {
        if (running) stopPython();
        baseRender();
        mountRunner();
        restoreAnswers();
        persist();
      };
      function restoreAnswers() {
        document.querySelectorAll('main .exercise').forEach((q, i) => {
          const key = lessons[index].id + '/' + i;
          const r = records[key];
          if (r) {
            const p = document.createElement('p');
            p.className = 'small previous-answer';
            p.textContent =
              '前回の記録：' +
              {
                correct: '自力で正解',
                wrong: '要確認（誤答）',
                revealed: '解答を確認',
              }[r.status];
            q.querySelector('h2').after(p);
          }
          const btn = q.querySelector(':scope > button');
          if (btn) {
            btn.removeAttribute('onclick');
            btn.onclick = () =>
              recordAnswer(
                i,
                i === 0
                  ? lessons[index].correct
                  : lessons[index].extra_questions[i - 1].correct,
                true
              );
          }
        });
      }
      const baseAnswer = answer,
        baseExtra = answerExtra;
      function recordAnswer(i, j, revealed = false) {
        const l = lessons[index],
          q = i === 0 ? l : l.extra_questions[i - 1];
        if (i === 0) baseAnswer(j);
        else baseExtra(i - 1, j);
        records[l.id + '/' + i] = {
          status: revealed ? 'revealed' : j === q.correct ? 'correct' : 'wrong',
        };
        const box = document.querySelectorAll('main .exercise')[i];
        if (revealed) {
          const f = box.querySelector('.feedback');
          f.textContent = '解答・解説：' + q.feedback[j].replace(/^正解。/, '');
        }
        let p = box.querySelector('.previous-answer');
        if (!p) {
          p = document.createElement('p');
          p.className = 'small previous-answer';
          box.querySelector('h2').after(p);
        }
        p.textContent =
          '今回の記録：' +
          {
            correct: '自力で正解',
            wrong: '要確認（誤答）',
            revealed: '解答を確認',
          }[records[l.id + '/' + i].status];
        persist();
      }
      answer = function (j) {
        recordAnswer(0, j);
      };
      answerExtra = function (i, j) {
        recordAnswer(i + 1, j);
      };
      const baseSave = save;
      save = function (s) {
        if (validStates.has(s)) {
          baseSave(s);
          persist();
        }
      };
      const baseGo = go;
      go = function (i) {
        if (!Number.isInteger(i) || !lessons[i]) return;
        baseGo(i);
        try {
          const hash = '#lesson/' + lessons[i].id;
          if (location.hash !== hash) history.pushState(null, '', hash);
        } catch {}
      };
      function followRoute() {
        const id = location.hash.startsWith('#lesson/')
          ? location.hash.slice(8)
          : null;
        const i = lessons.findIndex(l => l.id === id);
        if (i >= 0) {
          if (i !== index || !document.getElementById('lesson').hasChildNodes()) baseGo(i);
          return true;
        }
        return false;
      }
      window.addEventListener('popstate', followRoute);
      window.addEventListener('hashchange', followRoute);
      document.getElementById('records-open').onclick = () => {
        mountRecord();
        document.getElementById('records').showModal();
      };
      document.getElementById('records-close').onclick = () =>
        document.getElementById('records').close();
      document.getElementById('lab-open').onclick = () => {
        if (!examples[lessons[index].id])
          go(lessons.findIndex(l => l.id === '1.5'));
        document
          .getElementById('live-python')
          ?.scrollIntoView({ behavior: 'smooth', block: 'start' });
      };
      if (!followRoute()) {
        const resume = lessons.findIndex(l => l.id === lastId);
        if (resume >= 0) baseGo(resume);
        else render();
        try {
          history.replaceState(null, '', '#lesson/' + lessons[index].id);
        } catch {}
      }

      // Reference access: keep the same unified renderer and stable IDs.
      {
        const d = document.getElementById('section-search'),
          q = document.getElementById('section-query'),
          list = document.getElementById('section-results');
        const plain = html => {
          const t = document.createElement('template');
          t.innerHTML = html;
          return t.content.textContent;
        };
        const norm = s => s.normalize('NFKC').toLowerCase();
        const catalog = lessons.map((l, i) => ({
          l,
          i,
          title: norm(l.id + ' ' + l.title),
          keys: norm(
            l.terms.map(k => terms[k].name + ' ' + terms[k].en).join(' ')
          ),
          body: norm(l.goal + ' ' + plain(l.body)),
        }));
        function find() {
          const query = norm(q.value.trim()),
            ws = query.split(/\s+/).filter(Boolean);
          const hits = catalog
            .map(a => ({
              ...a,
              score: ws.reduce(
                (n, w) =>
                  n +
                  (a.title.includes(w)
                    ? 10
                    : a.keys.includes(w)
                      ? 4
                      : a.body.includes(w)
                        ? 1
                        : -1000),
                0
              ),
            }))
            .filter(a => a.score >= 0)
            .sort((a, b) => b.score - a.score || a.i - b.i);
          list.replaceChildren();
          document.getElementById('section-count').textContent =
            hits.length + ' 件';
          for (const { l, i } of hits) {
            const b = document.createElement('button');
            const name = document.createElement('span');
            name.textContent = l.id + ' ' + l.title;
            const small = document.createElement('small');
            small.textContent =
              (l.track === 'math' ? '情報数学' : 'Python本編') + '｜' + l.goal;
            b.append(name, small);
            b.onclick = () => {
              d.close();
              go(i);
            };
            list.append(b);
          }
        }
        q.oninput = find;
        document.getElementById('section-search-open').onclick = () => {
          q.value = '';
          find();
          d.showModal();
          q.focus();
        };
        document.getElementById('section-search-close').onclick = () =>
          d.close();
      }
    
      startTermLinks();
