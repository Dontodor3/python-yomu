          };
        };
        const steps =
          btn('next-step', '次の段階') + btn('reset-step', '最初に戻る');

        if (kind === 'modes') {
          start(
            '実行画面を比べる',
            '実行用の画面を簡略に再現します。対話モードの >>> は入力待ちの合図、スクリプトの左欄は保存する内容です。実際のPythonを動かす機能ではありません。',
            select(
              'mode',
              ['対話モード', 'スクリプト実行'],
              '対話モード',
              '渡し方'
            ) +
              select(
                'snippet',
                ['2 + 3', 'print(2 + 3)', 'print(4 * 6)'],
                '2 + 3',
                'コード'
              ) +
              btn('run-code', '実行する')
          );
          let mode = $('#mode'),
            snippet = $('#snippet'),
            run = $('#run-code');
          let f = (ran = false) => {
            let m = mode.value,
              c = snippet.value,
              interactive = m === '対話モード',
              result =
                c === 'print(4 * 6)'
                  ? '24'
                  : c === '2 + 3' && !interactive
                    ? ''
                    : '5';
            vis(
              interactive
                ? `<div class="mock-screen"><b>Python Shell（画面の再現）</b><pre>${esc('>>> ' + c + (ran ? '\n' + result + '\n>>> ' : '▏'))}</pre></div>`
                : `<div class="two screen-pair"><div class="mock-screen"><b>shopping.py（保存したコード）</b><pre>${esc(c)}</pre></div><div class="mock-screen"><b>実行結果の欄</b><pre>${ran ? result || '（何も表示されない）' : '（実行前）'}</pre></div></div>`
            );
            out(
              !ran
                ? 'コードを選んだだけです。「実行する」で結果を確認できます。'
                : interactive
                  ? 'Pythonが入力を受け取り、' +
                    result +
                    'を表示しました。次の入力を待っています。'
                  : result
                    ? 'ファイルのコードを実行し、printで' +
                      result +
                      'を表示しました。'
                    : '実行は完了しました。値の自動表示がないため、画面に何も出ません。'
            );
          };
          mode.onchange = snippet.onchange = () => f();
          run.onclick = () => f(true);
          f();
          return;
        }
        if (kind === 'test') {
          start(
            'テストの条件を変えて比較する',
            '価格と個数を選び、実行する道具の種類を切り替えます。最初に正しい合計がいくらか考えてから確認してください。',
            select('price', [120, 200, 350], 120, '単価（円）') +
              select('qty', [1, 2, 3, 4, 5], 3, '個数') +
              select(
                'method',
                ['足し算', 'いつも3個', '入力した個数を掛ける'],
                'いつも3個',
                '計算方法'
              ) +
              btn('test-run', '実行して比較')
          );
          let f = (ran = false) => {
            let p = +$('#price').value,
              q = +$('#qty').value,
              m = $('#method').value,
              actual =
                m === '足し算' ? p + q : m === 'いつも3個' ? p * 3 : p * q,
              calc =
                m === '足し算'
                  ? `${p} + ${q}`
                  : m === 'いつも3個'
                    ? `${p} * 3`
                    : `${p} * ${q}`;
            vis(
              `<div class="two"><div><b>期待結果（本来の規則）</b>${p} × ${q} = ${p * q}円</div><div><b>実際の結果</b>${ran ? esc(calc + ' = ' + actual + '円') : 'まだ実行していません'}</div></div>`
            );
            out(
              !ran
                ? '入力条件：単価' + p + '円、' + q + '個。実行前です。'
                : actual === p * q
                  ? '一致。この条件では合格。別の個数でも試してください。'
                  : '不一致。期待結果 ' + p * q + '円、実際 ' + actual + '円。'
            );
          };
          d.querySelectorAll('select').forEach(x => (x.onchange = () => f()));
          $('#test-run').onclick = () => f(true);
          f();
          return;
        }
        if (kind === 'radix') {
          let base = 3,
            digits = [1, 0, 2],
            sym = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ';
          start(
            '位取り記数法：基数と数字を変える',
            '右端は1の位、左へ進むたび基数を掛けます。各欄はその位に置く数字です。下には数字×位の大きさを示します。',
            select(
              'base',
              Array.from({ length: 35 }, (_, i) => i + 2),
              3,
              '基数'
            )
          );
          let f = () => {
            base = +$('#base').value;
            digits = digits.map(x => Math.min(x, base - 1));
            let weights = [base ** 2, base, 1];
            vis(
              `<div class="weights">${digits.map((v, i) => `<div><b>${weights[i]} の位</b><select aria-label="${weights[i]}の位の数字" data-digit="${i}">${Array.from({ length: base }, (_, j) => `<option value="${j}" ${j === v ? 'selected' : ''}>${sym[j]}</option>`).join('')}</select><small>${v}×${weights[i]}=${v * weights[i]}</small></div>`).join('')}</div><p>表記：<strong>(${digits.map(x => sym[x]).join('')})<sub>${base}</sub></strong></p>`
            );
            out(
              `${digits.map((v, i) => v + ' × ' + weights[i]).join(' ＋ ')} ＝ ${digits.reduce((s, v, i) => s + v * weights[i], 0)}（十進法）`
            );
            d.querySelectorAll('[data-digit]').forEach(
              x =>
                (x.onchange = () => {
                  digits[+x.dataset.digit] = +x.value;
                  f();
                })
            );
          };
          $('#base').onchange = f;
          f();
          return;
        }
        if (kind === 'radixconvert') {
          let sym = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ';
          start(
            '割り算と余りで進法を変換',
            '数を基数で割ります。余りはその段階の位の数字、商は一つ上の位にまとめた個数です。商が0になるまで続けます。',
            select(
              'base',
              Array.from({ length: 35 }, (_, i) => i + 2),
              3,
              '変換先の基数'
            ) +
              select(
                'number',
                Array.from({ length: 65 }, (_, i) => i),
                14,
                '十進法の数'
              ) +
              steps
          );
          let i = 0;
          let f = () => {
            let base = +$('#base').value,
              n = +$('#number').value,
              r = n,
              rows = [];
            do {
              let quotient = Math.floor(r / base),
                rem = r % base;
              rows.push([r, quotient, rem]);
              r = quotient;
            } while (r > 0);
            i = Math.min(i, rows.length);
            vis(
              `<table><thead><tr><th>割り算</th><th>商</th><th>余り</th><th>位</th></tr></thead><tbody>${rows.map((row, j) => `<tr class="${j === i - 1 ? 'active-row' : ''}"><td>${j < i ? row[0] + ' ÷ ' + base : '—'}</td><td>${j < i ? row[1] : '—'}</td><td>${j < i ? sym[row[2]] : '—'}</td><td>${base ** j}</td></tr>`).join('')}</tbody></table>`
            );
            let digits = rows.slice(0, i).map(x => sym[x[2]]);
            out(
              i === 0
                ? '「次の段階」で一の位から決めます。'
                : `余りを得た順（右端の位から）：${digits.join('、')}` +
                    (i === rows.length
                      ? `\n逆順に読む：${digits.reverse().join('')}（${base}進法）`
                      : '\n次は商を同じ基数で割ります。')
            );
            $('#next-step').disabled = i === rows.length;
          };
          $('#next-step').onclick = () => {
            i++;
            f();
          };
          $('#reset-step').onclick = () => {
            i = 0;
            f();
          };
          d.querySelectorAll('select').forEach(
            x =>
              (x.onchange = () => {
                i = 0;
                f();
              })
          );
          f();
          return;
        }
        if (kind === 'radixadd') {
          let sym = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ';
          start(
            'n進法の筆算',
            '二つの数は十進法で指定します。同じ数を選択した基数で表し、右端から足します。',
            select(
              'base',
              Array.from({ length: 35 }, (_, i) => i + 2),
              3,
              '基数'
            ) +
              select('first', [3, 5, 7, 12, 15, 23], 5, '上の数') +
              select('second', [1, 3, 7, 9, 15], 7, '下の数') +
              steps
          );
          let i = 0;
          let f = () => {
            let base = +$('#base').value,
              a = +$('#first').value,
              b = +$('#second').value,
              aa = a.toString(base).toUpperCase(),
              bb = b.toString(base).toUpperCase(),
              n = Math.max(aa.length, bb.length) + 1;
            aa = aa.padStart(n, '0');
            bb = bb.padStart(n, '0');
            let rows = [],
              carry = 0;
            for (let j = n - 1; j >= 0; j--) {
              let x = sym.indexOf(aa[j]),
                y = sym.indexOf(bb[j]),
                s = x + y + carry;
              rows.push([x, y, carry, s, s % base, Math.floor(s / base)]);
              carry = Math.floor(s / base);
            }
            i = Math.min(i, n);
            let result = rows
              .map(x => sym[x[4]])
              .reverse()
              .join('');
            vis(
              `<div class="mock-screen"><b>筆算（${base}進法）</b><pre>  ${aa}\n+ ${bb}\n  ${'─'.repeat(n)}\n  ${rows
                .map((r, j) => (j < i ? sym[r[4]] : '□'))
                .reverse()
                .join('')}</pre></div>`
            );
            let r = rows[i - 1];
            out(
              !i
                ? '右端（一の位）から始めます。'
                : `${r[0]} ＋ ${r[1]} ＋ 繰り上がり${r[2]} ＝ ${r[3]}（十進法の量）\n${r[3]} ÷ ${base}：商 ${r[5]}、余り ${r[4]}\nこの位に ${sym[r[4]]} を残し、左へ ${r[5]} を送ります。` +
                    (i === n
                      ? `\n答え：${result.replace(/^0+(?=.)/, '')}（${base}進法）＝ ${a + b}（十進法）`
                      : '')
            );
            $('#next-step').disabled = i === n;
          };
          $('#next-step').onclick = () => {
            i++;
            f();
          };
          $('#reset-step').onclick = () => {
            i = 0;
            f();
          };
          d.querySelectorAll('select').forEach(
            x =>
              (x.onchange = () => {
                i = 0;
                f();
              })
          );
          f();
          return;
        }
        if (kind === 'fixedflow') {
          start(
            '120円専用の計算道具',
            '1個120円と設定済みです。会計係は個数だけを選びます。次の段階で計算と表示を確認します。',
            select('qty', [1, 2, 3, 4, 5], 3, '個数') + steps
          );
          let st = stepper(i => {
            let q = +$('#qty').value;
            vis('<div class="edu-checkout"><div class="edu-device-title">注文の代金計算</div><p>設定済みの単価：120円</p><div class="edu-receipt"><span>注文個数</span><strong>'+q+' 個</strong><span>合計金額</span><strong>'+(i===2?120*q+' 円':'—')+'</strong></div></div><p>'+(i===0?'個数を受け取った段階':i===1?'内部で計算：120 × '+q+' = '+120*q:'画面に合計金額を表示')+'</p>');
            out(
              [
                '個数だけが入力されました。',
                '固定価格120円を使って計算しました。',
                '代金が表示されました。',
              ][i]
