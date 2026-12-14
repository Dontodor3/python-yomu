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

      const lessons = JSON.parse(document.getElementById('data').textContent);
      let index = 0,
        states = {};
      try {
        states = JSON.parse(localStorage.getItem('py-v5-progress') || '{}');
        if (!states || typeof states !== 'object' || Array.isArray(states))
          states = {};
      } catch (e) {}
      // Learning statuses from a prior edition are intentionally not marked completed for rewritten lessons.
      let last = {
        python: 0,
        math: lessons.findIndex(x => x.track === 'math'),
      };
      function switchTrack(track) {
        go(last[track]);
      }
      function esc(s) {
        return s
          .replaceAll('&', '&amp;')
          .replaceAll('<', '&lt;')
          .replaceAll('>', '&gt;');
      }
      function go(i) {
        if (i < 0 || i >= lessons.length) return;
        index = i;
        last[lessons[i].track] = i;
        render();
        window.scrollTo(0, 0);
      }
      function save(s) {
        states[lessons[index].id] = s;
        try {
          localStorage.setItem('py-v5-progress', JSON.stringify(states));
        } catch (e) {}
        nav();
      }
      function learningLabel(l) {
        if (!l.id.startsWith('2.')) return l.id;
        const position=lessons.filter(x=>x.id.startsWith('2.')).findIndex(x=>x.id===l.id)+1;
        return '2章 '+String(position).padStart(2,'0')+'／20';
      }
      function nav() {
        const track = lessons[index].track,
          group = lessons
            .map((x, i) => [x, i])
            .filter(([x]) => x.track === track);
        document.getElementById('nav').innerHTML =
          `<h2>${track === 'math' ? '情報数学｜独立コース' : 'Python本編'}</h2>` +
          group
            .map(
              ([x, i], j) =>
                `${track === 'python' && (j === 0 || group[j - 1][0].id.split('.')[0] !== x.id.split('.')[0]) ? `<h2 class="mathhead">第${x.id.split('.')[0]}章 ${x.id.startsWith('8.') ? 'コレクションとデータ構造' : x.id.startsWith('7.') ? '条件分岐と制御の流れ' : x.id.startsWith('6.') ? '数値・文字列・型変換' : x.id.startsWith('5.') ? '演算・評価順序・呼び出し・出力' : x.id.startsWith('4.') ? '名前・変数・代入・参照' : x.id.startsWith('3.') ? '値・オブジェクト・型' : x.id.startsWith('2.') ? 'コード読解の基礎' : 'コンピュータとPython'}</h2>` : ''}<button class="${states[x.id] === '学習済' ? 'done' : ''}" aria-current="${i === index ? 'page' : 'false'}" onclick="go(${i})">${learningLabel(x)}　${esc(x.title)}</button>`
            )
            .join('');
        document.getElementById('jump').innerHTML = group
          .map(
            ([x, i]) =>
              `<option value="${i}" ${i === index ? 'selected' : ''}>${learningLabel(x)} ${esc(x.title)}</option>`
          )
          .join('');
        document.getElementById('count').textContent =
          `${track === 'math' ? '数学' : 'Python'} ${group.filter(([x]) => states[x.id] === '学習済').length}/${group.length}`;
        document
          .querySelectorAll('[data-track]')
          .forEach(b =>
            b.setAttribute('aria-pressed', String(b.dataset.track === track))
          );
      }
      function bodyWithDemo(l) {
        if (!l.demo || l.body.includes('id="demo"')) return l.body;
        const holder='<div id="demo" class="demo"></div>';
        if(l.track==='python' && l.body.includes('<details class="chapter3-layer">'))
          return l.body.replace('<details class="chapter3-layer">',holder+'<details class="chapter3-layer">');
        return l.body+holder;
      }
      function render() {
        let l = lessons[index];
        nav();
        document.getElementById('lesson').innerHTML =
          `<div class="eyebrow">${l.track === 'math' ? '情報数学｜独立拡張コース' : `Python｜第${l.id.split('.')[0]}章`} / ${l.id.startsWith("2.")?learningLabel(l)+"（参照ID "+l.id+"）":l.id}</div><h1>${esc(l.title)}</h1><div class="goal">学ぶこと：${esc(l.goal)}</div><div id="lesson-prose">${bodyWithDemo(l)}</div>${l.track === 'math' ? '<details><summary>数学教材・Pythonとの対応</summary><p>' + esc(l.mathLink || '関連するPythonの章が完成した段階で相互参照を追加します。') + '</p></details>' : l.id === '1.1' || l.id === '1.3' ? '<p class="small">関連コース：<button class="term" onclick="switchTrack(\'math\')">情報数学</button>（独立した学習コース）</p>' : ''}<aside class="worked"><div class="label">例の整理</div><p>${l.example}</p></aside><section class="exercise"><h2>理解確認</h2><p>${l.question}</p><div class="options">${l.options.map((o, j) => answerOption(o,j,`answer(${j})`, "main")).join('')}</div><div class="feedback" id="feedback" role="status"></div><button id="reveal" onclick="answer(${l.correct})" style="margin-top:8px">解答・解説を見る</button></section>${l.extra_questions ? extraQuestions(l.extra_questions) : ''}${l.detail ? `<details><summary>詳しい説明（任意）</summary>${l.detail}</details>` : ''}<details class="lesson-glossary"><summary>ここで登場した用語（${l.terms.length}語）</summary><div id="lesson-glossary" class="lesson-term-list"></div></details><details><summary>参照資料・説明の範囲</summary><p>${esc(l.source)}</p></details><footer><button onclick="go(index-1)" ${index === 0 || lessons[index - 1].track !== l.track ? 'disabled' : ''}>前へ</button><select aria-label="学習状態" onchange="save(this.value)">${['未学習', '学習済', '理解保留', '要復習'].map(s => `<option ${s === (states[l.id] || '未学習') ? 'selected' : ''}>${s}</option>`).join('')}</select><button class="primary" onclick="go(index+1)" ${index === lessons.length - 1 || lessons[index + 1].track !== l.track ? 'disabled' : ''}>次へ</button></footer>`;
        decorateEducationalVisuals(document.getElementById('lesson'));
        if (l.demo) demo(l.demo);
        linkLessonTerms();
      }
      function extraQuestions(qs) {
        return qs
          .map(
            (q, i) =>
              `<section class="exercise extra-exercise"><h2>理解確認 ${i + 2}</h2><p>${esc(q.question)}</p><div class="options">${q.options.map((o, j) => answerOption(o,j,`answerExtra(${i},${j})`, "extra-"+i)).join('')}</div><div class="feedback" id="extra-${i}" role="status"></div><button onclick="answerExtra(${i},${q.correct})" style="margin-top:8px">解答・解説を見る</button></section>`
          )
          .join('');
      }
      function answerExtra(i, j) {
        const q = lessons[index].extra_questions[i],
          f = document.getElementById('extra-' + i);
        f.parentElement
          .querySelectorAll('.options .answer-option')
          .forEach((b, k) => b.setAttribute('aria-pressed', String(j === k)));
        f.textContent =
          (j === q.correct ? '正解。' : 'もう一度確認：') + q.feedback[j];
      }
      function answer(j) {
        const l = lessons[index];
        document
          .querySelectorAll('.exercise:not(.extra-exercise) .options .answer-option')
          .forEach((b, k) => b.setAttribute('aria-pressed', String(k === j)));
        document.getElementById('feedback').textContent =
          (j === l.correct ? '正解。' : 'もう一度確認：') +
          l.feedback[j].replace(/^正解。/, '');
      }
      function legacyDemo(kind) {
        const d = document.getElementById('demo');
        let out = s => (d.querySelector('output').textContent = s);
        if (kind === 'flow') {
          d.innerHTML =
            '<div class="label">操作図解｜個数を変える</div><p>単価120円のまま個数を変えます。</p><label>個数 <select id="qty"><option>1</option><option>2</option><option selected>3</option><option>4</option></select></label><output></output>';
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
          d.innerHTML='<div class="label">写真を開く・加工する・保存する</div><p>画像の絵は写真データの目印です。保存済みファイルと作業中の画像を比べてください。</p><div class="edu-photo-areas"><section><h4>ストレージ（保存済み）</h4><div id="disk"></div></section><section><h4>メモリ（作業中）</h4><div id="ram"></div></section></div><div class="actions"><button id="photo-next"></button><button id="photo-reset">最初に戻る</button></div><output aria-live="polite"></output>';
          const f=()=>{
            d.querySelector('#disk').innerHTML=thumb(false,'元画像')+(state===3?thumb(true,'加工後の画像'):'');
            d.querySelector('#ram').innerHTML=state===0?'<p>まだ開いていない</p>':thumb(state>=2,state>=2?'加工後の画像':'元画像');
            const next=d.querySelector('#photo-next');next.textContent=['開く','加工する','別名で保存','完了'][state];next.disabled=state===3;
            out(['元画像はストレージに保存されています。','元画像を作業用のメモリに読み出しました。','メモリにある画像の明るさを変えました。元の保存ファイルは変わりません。','加工後の画像を別のファイルとしてストレージに保存しました。'][state]);
          };
          d.querySelector('#photo-next').onclick=()=>{state=Math.min(3,state+1);f()};
          d.querySelector('#photo-reset').onclick=()=>{state=0;f()};f();
        }
        if (kind === 'bits') {
          let bits = [0, 0];
          d.innerHTML =
            '<div class="label">操作図解｜2ビットの記録</div><p>二つの記録欄を押すと0と1が入れ替わります。電灯の規則と色の規則を比較します。</p><div class="bitrow"><button aria-label="左のビット" id="b0"></button><button aria-label="右のビット" id="b1"></button></div><div class="two"><div><b>電灯の規則</b><span id="lamps"></span></div><div><b>色の規則</b><span id="color"></span> <span class="swatch" id="swatch"></span></div></div><output></output>';
          let f = () => {
            bits.forEach((v, i) => {
              let b = d.querySelector('#b' + i);
              b.textContent = v;
              b.setAttribute('aria-pressed', String(!!v));
            });
            let n = bits[0] * 2 + bits[1];
            d.querySelector('#lamps').textContent = bits
              .map(v => (v ? '点灯' : '消灯'))
              .join('・');
            d.querySelector('#color').textContent = ['白', '赤', '青', '黒'][n];
            d.querySelector('#swatch').style.background = [
              'white',
              '#d95a50',
              '#3a75c9',
              '#222',
            ][n];
            out(`記録：${bits.join('')}（2ビット）`);
          };
          bits.forEach(
            (_, i) =>
              (d.querySelector('#b' + i).onclick = () => {
                bits[i] = 1 - bits[i];
                f();
              })
          );
          f();
        }
      }

      function demo(kind) {
        if (kind.startsWith('c2')) {
          chapter2Demo(kind);
          return;
        }
        if (kind.startsWith('c3-') || kind.startsWith('c4-') || kind.startsWith('c5-') || kind.startsWith('c6-') || kind.startsWith('c7-') || kind.startsWith('c8-')) {
          chapter3Demo(kind);
          return;
        }
        const d = document.getElementById('demo');
        const start = (title, description, controls, content) => {
          d.innerHTML = `<div class="label">操作図解｜${title}</div><p>${description}</p><div class="actions">${controls || ''}</div><div id="visual">${content || ''}</div><output aria-live="polite"></output>`;
        };
        const $ = s => d.querySelector(s),
          out = s => ($('output').textContent = s),
          vis = s => ($('#visual').innerHTML = s);
        const btn = (id, txt) =>
          `<button id="${id}" type="button">${txt}</button>`;
        const select = (id, nums, v, label) =>
          `<label>${label} <select id="${id}">${nums.map(n => `<option ${n === v ? 'selected' : ''} value="${n}">${n}</option>`).join('')}</select></label>`;
        const chain = (items, s) =>
          `<div class="sequence">${items.map((v, i) => `${i ? '<span>↓</span>' : ''}<div class="${i === s ? 'current-step' : i < s ? 'past-step' : 'future-step'}"><b>${esc(v[0])}</b><br>${i <= s ? esc(v[1]) : 'まだ行っていません'}</div>`).join('')}</div>`;
        const stepper = (render, max) => {
          let i = 0;
          const f = () => {
            render(i);
            $('#next-step').disabled = i === max;
          };
          $('#next-step').onclick = () => {
            if (i < max) i++;
            f();
          };
          $('#reset-step').onclick = () => {
            i = 0;
            f();
          };
          f();
          return {
            reset: () => {
              i = 0;
              f();
            },
