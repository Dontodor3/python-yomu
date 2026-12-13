            );
          }, 2);
          $('#qty').onchange = st.reset;
          return;
        }
        if (kind === 'flow') {
          start(
            '電卓の動作を追う',
            'まず個数を選び、次の段階を押して計算・表示へ進みます。',
            select('qty', [1, 2, 3, 4, 5], 3, '個数') + steps
          );
          let st = stepper(i => {
            let q = +$('#qty').value;
            vis('<div class="edu-calculator"><div class="edu-device-title">電卓の模型</div><div class="edu-calc-display">'+(i===2?120*q:'120 × '+q)+'</div><div class="edu-keypad" aria-label="電卓のキーの模型">'+['7','8','9','÷','4','5','6','×','1','2','3','−','0','.','=','+'].map(k=>'<span>'+k+'</span>').join('')+'</div></div><p>'+(i===0?'入力：120、×、'+q+'、＝':i===1?'処理：120 × '+q+' = '+120*q+'（内部で計算）':'出力：画面に '+120*q+' を表示')+'</p>');
            out(
              [
                '数と操作を伝えた段階です。',
                '計算が終わりました。結果はまだ外に出していません。',
                '計算結果を画面に表示しました。',
              ][i]
            );
          }, 2);
          $('#qty').onchange = st.reset;
          return;
        }
        if (kind === 'meaning') {
          start(
            '同じ数字、異なる内容',
            '見出しを切り替えて、記録された数字25が何を伝えるのかを比べます。',
            '<select aria-label="見出し" id="context"><option>見出しなし</option><option>室温（℃）</option><option>商品数（個）</option><option>年齢（歳）</option></select>'
          );
          let f = () => {
            let i = $('#context').selectedIndex,
              head = $('#context').value;
            vis(
              `<div class="two"><div><b>記録</b>${i ? esc(head) + '：' : ''}<strong>25</strong></div><div><b>伝わる内容</b>${['数が25であること。何についての数か不明。', '室温の記録が25℃であること。', '商品の個数の記録が25個であること。', '年齢の記録が25歳であること。'][i]}</div></div>`
            );
            out(
              '数の表記「25」は同じです。' +
                (i
                  ? '見出しによって記録が何を表すか判断できます。'
                  : '何を記録した数なのかはまだ分かりません。')
            );
          };
          $('#context').onchange = f;
          f();
          return;
        }
        if (kind === 'language') {
          start(
            'コード・処理系・結果',
            'コードを渡すところから、処理の実行、出力の順に追います。',
            steps
          );
          stepper(i => {
            vis(
              chain(
                [
                  ['記述（ソースコード）', 'print(120 * 3)'],
                  [
                    'ソフトウェア（処理系）',
                    'Pythonの規則に沿って120と3の積を求める',
                  ],
                  ['出力', '360を画面に示す'],
                ],
                i
              )
            );
            out(
              [
                '文字として書いた段階です。まだ結果は出ていません。',
                'コードの意味に沿った処理が行われます。',
                '結果が外へ出て人間に見える状態です。',
              ][i]
            );
          }, 2);
          return;
        }
        if (kind === 'modes') {
          start(
            'ファイル実行と対話モード',
            '三つの条件を切り替えて、出力の有無を比べます。実際にPythonで確認した結果の再現です。',
            btn('mode0', 'ファイル：2 + 3') +
              btn('mode1', 'ファイル：print(2 + 3)') +
              btn('mode2', '対話：2 + 3')
          );
          let f = i => {
            vis(
              `<div class="two"><div><b>記述</b><code>${['2 + 3', 'print(2 + 3)', '2 + 3'][i]}</code></div><div><b>画面表示</b>${i ? '5' : 'なし'}</div></div>`
            );
            out(
              [
                '式の評価結果を表示する指定がありません。',
                'printで計算結果を明示的に出力します。',
                '対話モードの表示機能により評価結果が表示されます。',
              ][i]
            );
          };
          [0, 1, 2].forEach(i => ($('#mode' + i).onclick = () => f(i)));
          f(0);
          return;
        }

        if (kind === 'combinations') {
          start(
            '記号の種類と記録欄の数',
            '各欄に置ける記号の数を変えられます。欄を増やすたびに、元の各並びに同じ数だけ記号を付けられます。',
            select('choices', [2, 3, 4, 5], 2, '記号の種類') +
              btn('grow', '欄を一つ増やす') +
              btn('reset', 'リセット')
          );
          let n = 1;
          let f = () => {
            let b = +$('#choices').value,
              total = b ** n,
              vals = Array.from({ length: Math.min(total, 32) }, (_, i) =>
                i.toString(b).padStart(n, '0')
              ),
              prev = '0'.repeat(Math.max(n - 1, 0));
            vis(
              `<div class="small">${n}欄の記録${total > 32 ? '（最初の32例のみ表示）' : ''}</div><div class="chips">${vals.map(v => `<span>${v}</span>`).join('')}</div>${n > 1 ? `<p>前の並び ${prev} から：${Array.from({ length: b }, (_, i) => prev + i).join('、')}</p>` : ''}`
            );
            out(
              `${n}欄：${Array(n).fill(String(b)).join(' × ')} ＝ ${total}通り`
            );
            $('#grow').disabled = n === 5;
          };
          $('#grow').onclick = () => {
            n++;
            f();
          };
          $('#reset').onclick = () => {
            n = 1;
            f();
          };
          $('#choices').onchange = () => {
            n = 1;
            f();
          };
          f();
          return;
        }
        if (kind === 'decimal') {
          let nums = Array.from({ length: 10 }, (_, i) => i);
          start(
            '百・十・一のまとまり',
            '大箱の中には十の箱が10個、十の箱の中には1本を示す四角が10個入ります。図の大きさそのものではなく箱の中の数で量を考えます。',
            select('hundreds', nums, 0, '百の位') +
              select('tens', nums, 2, '十の位') +
              select('ones', nums, 3, '一の位') +
              btn('show305', '305を表示')
          );
          let f = () => {
            let h = +$('#hundreds').value,
              a = +$('#tens').value,
              b = +$('#ones').value;
            vis(
              `<div class="three"><div><b>百の大箱：${h}個</b><div class="bundles">${Array.from({ length: h }, () => '<span class="bundle hundred-bundle">' + Array(10).fill('<i></i>').join('') + '</span>').join('') || 'なし'}</div><small>小さな線1本＝十の箱</small></div><div><b>十の箱：${a}個</b><div class="bundles">${Array.from({ length: a }, () => '<span class="bundle">' + Array(10).fill('<i></i>').join('') + '</span>').join('') || 'なし'}</div></div><div><b>一：${b}個</b><div class="singles">${Array(b).fill('<i></i>').join('') || 'なし'}</div></div></div>`
            );
            out(
              `${h} × 100 ＋ ${a} × 10 ＋ ${b} × 1 ＝ ${h * 100 + a * 10 + b}`
            );
          };
          d.querySelectorAll('select').forEach(x => (x.onchange = f));
          $('#show305').onclick = () => {
            $('#hundreds').value = '3';
            $('#tens').value = '0';
            $('#ones').value = '5';
            f();
          };
          f();
          return;
        }
        if (kind === 'binary' || kind === 'hex') {
          let n = kind === 'hex' ? 8 : 4,
            bits = kind === 'hex' ? [1, 0, 1, 0, 1, 1, 1, 1] : [0, 1, 0, 1];
          start(
            kind === 'hex' ? '二進表記と十六進表記' : '各位の重みを足す',
            '0か1のボタンを押します。各位が表す量と合計が変わります。',
            ''
          );
          let f = () => {
            let weights = bits.map((v, i) => 2 ** (n - i - 1)),
              num = bits.reduce((a, b, i) => a + b * weights[i], 0);
            vis(
              `<div class="weights ${n === 8 ? 'eight' : ''}">${bits.map((v, i) => `<div><small>${weights[i]}の位</small><button aria-label="${weights[i]}の位を切り替え" data-bit="${i}" aria-pressed="${!!v}">${v}</button><small>${v * weights[i]}</small></div>`).join('')}</div>${n === 8 ? `<div class="two"><div><b>上位4ビット</b>${bits.slice(0, 4).join('')} → ${parseInt(bits.slice(0, 4).join(''), 2).toString(16).toUpperCase()}</div><div><b>下位4ビット</b>${bits.slice(4).join('')} → ${parseInt(bits.slice(4).join(''), 2).toString(16).toUpperCase()}</div></div>` : ''}`
            );
            out(
              `${bits.map((v, i) => v * weights[i]).join(' ＋ ')} ＝ ${num}（十進法）${n === 8 ? '\n十六進法：' + num.toString(16).toUpperCase().padStart(2, '0') : ''}`
            );
            d.querySelectorAll('[data-bit]').forEach(
              b =>
                (b.onclick = () => {
                  let i = +b.dataset.bit;
                  bits[i] = 1 - bits[i];
                  f();
                  d.querySelector(`[data-bit="${i}"]`).focus();
                })
            );
          };
          f();
          return;
        }
        if (kind === 'convert') {
          start(
            '大きい位から一つずつ選ぶ',
            '数を選び、「次の段階」で8、4、2、1の位を順番に決めます。',
            select(
              'number',
              Array.from({ length: 16 }, (_, i) => i),
              13,
              '変換する数'
            ) + steps
          );
          let st = stepper(i => {
            let n = +$('#number').value,
              r = n,
              rows = [],
              bits = [];
            for (let w of [8, 4, 2, 1]) {
              let before = r,
                b = r >= w ? 1 : 0;
              if (b) r -= w;
              rows.push([w, before, b, r]);
              bits.push(b);
            }
            vis(
              `<table><thead><tr><th>位</th><th>残り</th><th>数字</th><th>引いた後</th></tr></thead><tbody>${rows.map((r, j) => `<tr class="${j === i - 1 ? 'active-row' : ''}">${r.map((v, k) => `<td>${j < i || k === 0 ? v : '—'}</td>`).join('')}</tr>`).join('')}</tbody></table>`
            );
            out(
              i === 0
                ? 'まだどの位も決めていません。'
                : `${rows[i - 1][1]} ${rows[i - 1][2] ? '− ' + rows[i - 1][0] : 'は ' + rows[i - 1][0] + ' 未満'} → 残り ${rows[i - 1][3]}\n記録：${bits.slice(0, i).join('')}${'□'.repeat(4 - i)}` +
                    (i === 4 ? `\n答え：${bits.join('')}` : '')
            );
          }, 4);
          $('#number').onchange = st.reset;
          return;
        }
        if (kind === 'addition') {
          start(
            '011＋001の筆算',
            '右端から足します。各列の合計が2なら、その位は0、左へ1を繰り上げます。',
            steps
          );
          stepper(i => {
            let rows = [
              [1, 1, 0, 2, 0, 1],
              [1, 0, 1, 2, 0, 1],
              [0, 0, 1, 1, 1, 0],
            ];
            vis(
              `<div class="sum-grid"><b>位</b><span>4</span><span>2</span><span>1</span><b>上の数</b><span>0</span><span>1</span><span>1</span><b>下の数</b><span>0</span><span>0</span><span>1</span><b>答え</b>${[2, 1, 0].map(j => `<span class="${j === i - 1 ? 'current-step' : ''}">${j < i ? rows[j][4] : '□'}</span>`).join('')}</div>`
            );
            let r = rows[i - 1];
            out(
              i === 0
                ? '一の位（右端）から計算します。'
                : `${[1, 2, 4][i - 1]}の位：${r[0]} ＋ ${r[1]} ＋ 繰り上がり${r[2]} ＝ ${r[3]}\nこの位に ${r[4]} を残し、左へ ${r[5]} を送ります。` +
                    (i === 3 ? '\n答えは100（二進数）、4（十進数）です。' : '')
            );
          }, 3);
          return;
        }
        if (kind === 'encoding') {
          start(
            '文字を2ビットずつに変換',
            'A、B、C、Dから三文字を選び、教材用の対応表に従って記録します。',
            [0, 1, 2]
              .map(i =>
                select(
                  'letter' + i,
                  ['A', 'B', 'C', 'D'],
                  ['C', 'A', 'B'][i],
                  `${i + 1}文字目`
                )
              )
              .join('')
          );
          let f = () => {
            let chars = [0, 1, 2].map(i => $('#letter' + i).value),
              bits = chars.map(c =>
                (c.charCodeAt(0) - 65).toString(2).padStart(2, '0')
              );
            vis(
              `<div class="chips">${['A', 'B', 'C', 'D'].map((c, i) => `<span>${c} ↔ ${i.toString(2).padStart(2, '0')}</span>`).join('')}</div><div class="weights">${chars.map((c, i) => `<div><strong>${c}</strong><span>↓</span><code>${bits[i]}</code></div>`).join('')}</div>`
            );
            out(
              `${chars.join('')} → ${bits.join(' ')} → ${bits.join('')}（6ビット）`
            );
          };
