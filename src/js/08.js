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
        document.getElementById('guide-open').removeAttribute('aria-current');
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
          if (i !== index || !document.querySelector('#lesson-prose')) baseGo(i);
          document.getElementById('guide-open').removeAttribute('aria-current');
          return true;
        }
        showGuide(false);
        return true;
      }
      function showGuide(push = true) {
        if (running) stopPython();
        nav();
        document.querySelectorAll('#nav [aria-current="page"]').forEach(b=>b.setAttribute('aria-current','false'));
        const jump=document.getElementById('jump');
        jump.insertAdjacentHTML('afterbegin','<option value="-1">はじめに・使い方</option>');
        jump.value='-1';
        document.getElementById('guide-open').setAttribute('aria-current','page');
        document.querySelectorAll('[data-track]').forEach(b=>b.setAttribute('aria-pressed','false'));
        const recent = lessons.findIndex(l=>l.id===lastId);
        const links = lessons.filter((l,i)=>l.track==='python'&&(i===0||lessons[i-1].id.split('.')[0]!==l.id.split('.')[0]));
        const names=['コンピュータとPython','コード読解の基礎','値・オブジェクト・型','名前・変数・代入・参照','演算・評価順序・呼び出し・出力','数値・文字列・型変換','条件分岐と制御の流れ','コレクションとデータ構造'];
        document.getElementById('lesson').innerHTML = `<article id="course-guide">
          <h1>はじめに ― Pythonを読む</h1>
          <p>この教材では、プログラムを書いたことがない人が、Pythonで書かれたコードを読んで、コンピュータが何をするのかを理解できるようになることを目指します。自分でコードを書くときにも、AIが作ったコードを確かめるときにも、この理解が役に立ちます。</p>
          <p>最初はプログラミングの知識がなくても学べます。各章で必要な知識を順に扱います。第2章では、値を得る式、名前と代入、文の実行を先に学び、識別子や字句の分類は後で扱います。画面の「2章 01／20」などは新しい学習順です。旧来の参照IDは用語辞典や過去の学習記録との対応のため残しています。以前に学んだ内容が必要になったときは、該当する節を読み直すこともできます。</p>
          <div class="guide-actions"><button class="primary" onclick="go(0)">第1章から学ぶ</button>${recent>=0?`<button onclick="go(${recent})">前回の節を開く：${esc(lessons[recent].id)}</button>`:''}</div>
          <h2>教材の使い方</h2>
          <p>本文を読み、例に示されたコードが何をするのかを考えます。操作図解がある節では、操作を変えると結果がどう変わるのかを確認できます。実行欄のある節では、実際にPythonでコードを動かせます。初回の実行には通信が必要です。</p>
          <p>専門用語のうち、本文中で点線の下線が付いたものを押すと解説を開けます。本文では、その節で初めて専門的な意味で使う箇所を選んでリンクを設けます。確認が済んでいない節では本文中のリンクを省き、ページ下部の「ここで登場した用語」にまとめています。用語辞典から直接調べることもできます。改訂済みの節では、用語を押すとその節の例に合わせた説明が最初に開き、「詳しい定義・関連」で共通辞典へ切り替えられます。</p>
          <p>理解確認はコードを書き写すための問題ではなく、学んだ仕組みを確かめるための問題です。解答・解説も読んでください。「詳しい説明」や「リファレンス」は、必要になったときに開いて構いません。学習記録はこのブラウザに保存できます。</p>
          <h2>Python本編の目次</h2><ol class="guide-chapters">${links.map((l,i)=>`<li><a href="#lesson/${l.id}">第${i+1}章 ${names[i]}</a></li>`).join('')}</ol>
          <h2>その他の学習・参照先</h2><p>情報数学は独立した学習コースです。二進法などの数学的な仕組みを詳しく調べたいときに利用できます。</p>
          <div class="guide-actions"><a href="#lesson/M1">情報数学の最初の節</a><button onclick="document.getElementById('glossary-open').click()">用語辞典</button><button onclick="document.getElementById('section-search-open').click()">節を探す</button><button onclick="document.getElementById('records-open').click()">学習記録</button><button onclick="go(lessons.findIndex(l=>l.id==='1.5'));document.getElementById('live-python')?.scrollIntoView()">Python実験室</button></div>
          </article>`;
        if(push && location.hash!=='#guide') history.pushState(null,'','#guide');
        window.scrollTo(0,0);
      }
      document.getElementById('guide-open').onclick=()=>showGuide();
      document.getElementById('jump').addEventListener('change',e=>{if(e.target.value==='-1')showGuide();});
      window.addEventListener('popstate', followRoute);
      window.addEventListener('hashchange', followRoute);
      document.getElementById('records-open').onclick = () => {
        mountRecord();
        document.getElementById('records').showModal();
      };
      document.getElementById('records-close').onclick = () =>
        document.getElementById('records').close();
      document.getElementById('lab-open').onclick = () => {
        if (!document.querySelector('#lesson-prose') || !examples[lessons[index].id])
          go(lessons.findIndex(l => l.id === '1.5'));
        document
          .getElementById('live-python')
          ?.scrollIntoView({ behavior: 'smooth', block: 'start' });
      };
      if(lastId){const resume=lessons.findIndex(l=>l.id===lastId);if(resume>=0){index=resume;last[lessons[resume].track]=resume;}}
      followRoute();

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
