
      // Chapter 3: select a case to compare conceptual models. Actual execution is in the independent Python runner.
      function chapter3Demo(kind) {
        const d = document.getElementById('demo');
        const cases = JSON.parse(
          document.getElementById('chapter3-demos').textContent
        )[kind];
        d.innerHTML =
          '<div class="label">操作図解｜条件や記述を切り替えて比較</div><p>選択肢を変えると、対応する対象・型・操作の図が切り替わります。固定例の概念図です。実際のコードの実行は下のPython実行欄で確認できます。</p><label>比較する例 <select aria-label="比較する例"></select></label><div class="concept-figure" id="c3-visual"></div><output aria-live="polite"></output>';
        const sel = d.querySelector('select');
        cases.forEach((c, i) => sel.add(new Option(c.label, String(i))));
        const paint = () => {
          const c = cases[Number(sel.value)];
          d.querySelector('#c3-visual').innerHTML = (c.guide ? '<p class="figure-guide">' + esc(c.guide) + '</p>' : '') + c.visual;
          d.querySelector('output').textContent = c.explanation;
        };
        sel.onchange = paint;
        paint();
      }
      // Chapter 2: deterministic instructional models, not an embedded Python interpreter.
      function chapter2Demo(kind) {
        const d = document.getElementById('demo'),
          e = esc;
        const code = s => `<pre><code>${e(s)}</code></pre>`;
        const panel = (name, text) =>
          `<div><b>${e(name)}</b><span>${e(text)}</span></div>`;
        const tbl = (headers, rows) =>
          `<table><thead><tr>${headers.map(x => `<th>${e(x)}</th>`).join('')}</tr></thead><tbody>${rows.map(r => `<tr>${r.map(x => `<td>${e(String(x))}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
        function init(title, desc, controls) {
          d.innerHTML = `<div class="label">操作図解｜${title}</div><p>${desc}</p><div class="actions">${controls}</div><div id="c2-visual"></div><output aria-live="polite"></output><p class="screen-note">教材用のシミュレーション。固定のコード例を用い、Pythonの実行や構文解析をこの画面で行うものではありません。</p>`;
        }
        const sel = (id, items) =>
          `<label>${id === 'choice' ? '例を選ぶ' : id === 'qty' ? '個数' : '切り替え'} <select id="${id}">${items.map((x, i) => `<option value="${i}">${e(x)}</option>`).join('')}</select></label>`;
        const btn = (id, label) =>
          `<button type="button" id="${id}">${label}</button>`;
        const $ = s => d.querySelector(s),
          vis = h => ($('#c2-visual').innerHTML = h),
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
                `<div class="sequence"><div><b>式（記述）</b>${code(x[0])}</div><span>↓ 評価する</span><div>${e(x[1])}</div><span>↓ 得られる値</span><div><b>${e(x[2])}</b></div></div>`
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
            '枠の内側は構成要素です。「次の段階」で部分式の値を求める様子を示します。',
            sel('choice', ['2 + 3 * 4', '(2 + 3) * 4']) +
              btn('next-step', '次の段階') +
              btn('reset-step', '最初に戻る')
          );
          function f() {
            const s = mode
              ? ['(2 + 3) * 4', '*', '2 + 3', '+', '2', '3', '4', '5', '20']
              : ['2 + 3 * 4', '+', '3 * 4', '*', '3', '4', '2', '12', '14'];
            let sub = `<div class="syntax-box inner"><b>部分式 ${e(s[2])}</b><div class="three">${panel('式', s[4])}${panel('演算子', s[3])}${panel('式', s[5])}</div>${i >= 1 ? `<p class="calc-result">評価結果：${s[7]}</p>` : ''}</div>`;
            vis(
              `<div class="syntax-box"><b>全体の式 ${e(s[0])}</b><div class="tree-parts">${mode ? sub : panel('左の式', s[6])}<span class="tree-op">${s[1]}</span>${mode ? panel('右の式', s[6]) : sub}</div>${i === 2 ? `<p class="calc-result">全体の値：${s[8]}</p>` : ''}</div>`
            );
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
