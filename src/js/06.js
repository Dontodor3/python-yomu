          d.querySelectorAll('select').forEach(b => (b.onchange = f));
          f();
          return;
        }
        if (kind === 'pixels') {
          let bits = [0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0, 1, 1, 0];
          start(
            '白黒のマスとビット列',
            '絵のマスを押すと、対応する数字だけが変化します。',
            btn('clear', '全て白にする')
          );
          let f = () => {
            vis(
              `<div class="pixelgrid">${bits.map((b, i) => `<button data-pixel="${i}" aria-label="${Math.floor(i / 4) + 1}行${(i % 4) + 1}列" aria-pressed="${!!b}" class="${b ? 'black' : ''}">${b}</button>`).join('')}</div><div class="pixelgrid bit-grid">${bits.map(b => `<span>${b}</span>`).join('')}</div>`
            );
            out(
              [0, 4, 8, 12].map(i => bits.slice(i, i + 4).join('')).join('\n') +
                '\n4 × 4 × 1 = 16ビット'
            );
            d.querySelectorAll('[data-pixel]').forEach(
              b =>
                (b.onclick = () => {
                  bits[+b.dataset.pixel] ^= 1;
                  f();
                })
            );
          };
          $('#clear').onclick = () => {
            bits.fill(0);
            f();
          };
          f();
          return;
        }
        if (kind === 'sampling') {
          start(
            '測定する時点と丸める細かさ',
            '二つの条件を独立して変えます。灰色の線は元の温度、青は測った値、緑は記録する値です。',
            select('interval', [1, 2, 4], 2, '測る間隔（時間）') +
              select('precision', [1, 0.5, 0.1], 1, '記録の刻み（℃）')
          );
          let f = () => {
            let gap = +$('#interval').value,
              prec = +$('#precision').value,
              fn = t => 25 + 1.35 * Math.sin(t * 0.65) + 0.12 * t,
              ys = v => 138 - (v - 23) * 26,
              xs = t => 34 + t * 33;
            let path = Array.from(
                { length: 81 },
                (_, i) =>
                  `${i ? 'L' : 'M'}${xs(i / 10).toFixed(1)},${ys(fn(i / 10)).toFixed(1)}`
              ).join(' '),
              pts = [];
            for (let t = 0; t <= 8; t += gap) {
              let v = fn(t),
                r = Math.round(v / prec) * prec;
              pts.push([t, v, r]);
            }
            vis(
              `<svg class="lesson-svg" viewBox="0 0 320 190" role="img" aria-label="温度の測定点と丸めた記録のグラフ"><path d="M34 12 V138 H300" fill="none" stroke="#89949b"/><path d="${path}" stroke="#919ba1" stroke-width="2" fill="none"/>${[23, 24, 25, 26, 27].map(v => `<text x="26" y="${ys(v) + 4}" text-anchor="end" font-size="11">${v}</text>`).join('')}${[0, 2, 4, 6, 8].map(t => `<text x="${xs(t)}" y="154" text-anchor="middle" font-size="11">${t}</text>`).join('')}<text x="165" y="176" font-size="11" text-anchor="middle">時刻（時間）</text><text x="7" y="10" font-size="10">℃</text>${pts.map(([t, v, r]) => `<path d="M${xs(t)} ${ys(v)} V${ys(r)}" stroke="#247a61" stroke-width="1.5"/><circle cx="${xs(t)}" cy="${ys(v)}" r="4.5" fill="#2c609e"/><rect x="${xs(t) - 3}" y="${ys(r) - 3}" width="6" height="6" fill="#36865f"/>`).join('')}</svg>`
            );
            out(
              `${pts.length}回測定。0時間の測定値：${pts[0][1].toFixed(2)}℃、記録：${pts[0][2].toFixed(1)}℃\n各測定値を ${prec}℃ 刻みに丸めています。`
            );
          };
          d.querySelectorAll('select').forEach(b => (b.onchange = f));
          f();
          return;
        }
        if (kind === 'logic') {
          start(
            '二つの条件と論理演算',
            '会員・クーポンの有無を変更し、四通りの真理値表のどこに当たるか確認します。',
            btn('a', '会員：なし') + btn('b', 'クーポン：なし')
          );
          let a = 0,
            b = 0;
          let f = () => {
            $('#a').textContent = '会員：' + (a ? 'あり' : 'なし');
            $('#b').textContent = 'クーポン：' + (b ? 'あり' : 'なし');
            vis(
              `<table><thead><tr><th>A</th><th>B</th><th>AND</th><th>OR</th><th>NOT A</th></tr></thead><tbody>${[
                [0, 0],
                [0, 1],
                [1, 0],
                [1, 1],
              ]
                .map(
                  ([x, y]) =>
                    `<tr class="${x === a && y === b ? 'active-row' : ''}"><td>${x}</td><td>${y}</td><td>${x & y}</td><td>${x | y}</td><td>${1 - x}</td></tr>`
                )
                .join('')}</tbody></table>`
            );
            out(
              `AND（両方）：${a & b ? '真' : '偽'}\nOR（少なくとも一方）：${a | b ? '真' : '偽'}\nNOT A（会員でない）：${a ? '偽' : '真'}`
            );
          };
          $('#a').onclick = () => {
            a ^= 1;
            f();
          };
          $('#b').onclick = () => {
            b ^= 1;
            f();
          };
          f();
          return;
        }
        if (kind === 'sets') {
          let names = ['アキ', 'ユウ', 'ミナ', 'ソラ'],
            a = [1, 1, 1, 0],
            b = [0, 1, 1, 1];
          start(
            '二つの集合の重なり',
            '各名前の横のA・Bを切り替えます。下の分類欄が変わります。',
            ''
          );
          let f = () => {
            let part = (x, y) =>
              names.filter((n, i) => a[i] === x && b[i] === y).join('、') ||
              'なし';
            vis(
              `<table><thead><tr><th>人</th><th>読書会A</th><th>工作会B</th></tr></thead><tbody>${names.map((n, i) => `<tr><td>${n}</td><td><button data-s="a${i}" aria-pressed="${!!a[i]}">${a[i] ? '参加' : '不参加'}</button></td><td><button data-s="b${i}" aria-pressed="${!!b[i]}">${b[i] ? '参加' : '不参加'}</button></td></tr>`).join('')}</tbody></table><div class="three"><div><b>Aだけ</b>${part(1, 0)}</div><div class="active-row"><b>両方</b>${part(1, 1)}</div><div><b>Bだけ</b>${part(0, 1)}</div></div><p class="small">どちらにもいない：${part(0, 0)}</p>`
            );
            out(
              `共通部分：${part(1, 1)}\n和集合：${names.filter((n, i) => a[i] || b[i]).join('、') || 'なし'}`
            );
            d.querySelectorAll('[data-s]').forEach(
              el =>
                (el.onclick = () => {
                  let v = el.dataset.s,
                    arr = v[0] === 'a' ? a : b;
                  arr[+v[1]] ^= 1;
                  f();
                })
            );
          };
          f();
          return;
        }
        if (kind === 'mathfunc') {
          start(
            '個数と代金の対応',
            '一個120円という規則を変えずに、個数だけを選びます。',
            select('q', [0, 1, 2, 3, 4, 5], 3, '個数')
          );
          let f = () => {
            let n = +$('#q').value;
            vis(
              `<div class="sequence"><div>入力：${n}個</div><span>↓ 120 × 個数</span><div>対応する値：${120 * n}円</div></div><table><thead><tr><th>個数</th><th>代金</th></tr></thead><tbody>${[0, 1, 2, 3, 4, 5].map(i => `<tr class="${i === n ? 'active-row' : ''}"><td>${i}</td><td>${120 * i}円</td></tr>`).join('')}</tbody></table>`
            );
            out(`入力${n}に対応する値は${120 * n}だけです。`);
          };
          $('#q').onchange = f;
          f();
          return;
        }
        if (kind === 'graph') {
          let edges = [
              ['A', 'B', true],
              ['B', 'D', true],
              ['A', 'C', true],
              ['C', 'D', true],
              ['B', 'C', false],
            ],
            pos = { A: [42, 78], B: [150, 23], C: [150, 133], D: [258, 78] };
          start(
            '駅のつながり',
            '線を利用できる状態・できない状態に切り替えます。青い線が通れる区間です。',
            ''
          );
          let f = () => {
            let q = [['A']],
              seen = new Set(['A']),
              path = null;
            while (q.length) {
              let p = q.shift(),
                v = p.at(-1);
              if (v === 'D') {
                path = p;
                break;
              }
              for (let [a, b, on] of edges) {
                if (!on) continue;
                let w = v === a ? b : v === b ? a : null;
                if (w && !seen.has(w)) {
                  seen.add(w);
                  q.push([...p, w]);
                }
              }
            }
            vis(
              `<svg class="lesson-svg" viewBox="0 0 300 160" role="img" aria-label="駅のつながり">${edges.map(([a, b, on]) => `<line x1="${pos[a][0]}" y1="${pos[a][1]}" x2="${pos[b][0]}" y2="${pos[b][1]}" stroke="${on ? '#3f739a' : '#b7b7b7'}" stroke-width="${on ? 3 : 1}" stroke-dasharray="${on ? 'none' : '4 3'}"/>`).join('')}${Object.entries(
                pos
              )
                .map(
                  ([n, [x, y]]) =>
                    `<circle cx="${x}" cy="${y}" r="17" fill="#fff" stroke="#286b60" stroke-width="2"/><text x="${x}" y="${y + 5}" text-anchor="middle" font-size="14">${n}</text>`
                )
                .join(
                  ''
                )}</svg><div class="actions">${edges.map(([a, b, on], i) => `<button data-edge="${i}" aria-pressed="${on}">${a}―${b}：${on ? '通れる' : '通れない'}</button>`).join('')}</div>`
            );
            out(
              path
                ? 'AからDへの経路の一例：' + path.join(' → ')
                : 'AからDに到達できる経路はありません。'
            );
            d.querySelectorAll('[data-edge]').forEach(
              b =>
                (b.onclick = () => {
                  let e = edges[+b.dataset.edge];
                  e[2] = !e[2];
                  f();
                })
            );
          };
          f();
          return;
        }
        if (kind === 'info') {
          start(
            '八つの候補を半分ずつ減らす',
            '鍵が入る箱を選びます。次の段階を押すたび、はい・いいえの答えで候補が半分になります。',
            select('key', [1, 2, 3, 4, 5, 6, 7, 8], 3, '鍵の箱') + steps
          );
          let st = stepper(i => {
            let k = +$('#key').value,
              lo = 1,
              hi = 8,
              qs = [];
            for (let j = 0; j < i; j++) {
              let mid = Math.floor((lo + hi) / 2),
                yes = k <= mid;
              qs.push(`${lo}〜${mid}の箱ですか？ → ${yes ? 'はい' : 'いいえ'}`);
              if (yes) hi = mid;
              else lo = mid + 1;
            }
            vis(
              `<div class="chips">${Array.from({ length: 8 }, (_, j) => `<span class="${j + 1 >= lo && j + 1 <= hi ? 'active-row' : 'removed'}">${j + 1}</span>`).join('')}</div>`
            );
            out(
              (qs.join('\n') || 'まだ質問していません。') +
                `\n残り ${hi - lo + 1} 候補` +
                (i === 3 ? `：箱${lo}。3回の質問で確定。` : '')
            );
          }, 3);
          $('#key').onchange = st.reset;
          return;
        }
        if (kind === 'rounding') {
          start(
            '記録する桁数を変える',
            '小数点以下の桁数を選びます。近い値と正確な1/3を区別して見ます。',
            select('digits', [1, 2, 3, 4, 5], 2, '小数点以下の桁数')
          );
          let f = () => {
            let n = +$('#digits').value,
              scale = 10 ** n,
              v = Math.round(scale / 3);
            vis(
              `<div class="sequence"><div>正確な値：1 ÷ 3</div><span>↓ 小数点以下${n}桁に丸める</span><div>${(v / scale).toFixed(n)}</div><span>↓ 3を掛けて確かめる</span><div>${((3 * v) / scale).toFixed(n)}</div></div>`
            );
            out(
              `1との差：${((scale - 3 * v) / scale).toFixed(n)}。桁を増やすと差が小さくなります。`
            );
          };
          $('#digits').onchange = f;
          f();
          return;
        }
        legacyDemo(kind);
      }

      const terms = JSON.parse(
          document.getElementById('term-data').textContent
        ),
        dlg = document.getElementById('dictionary');
      let historyTerms = [],
        dictTrigger = null;
      function openDict(k, lessonId = null) {
        if (!dlg.open) {
          dictTrigger = document.activeElement;
          historyTerms = [];
          dlg.showModal();
        }
        historyTerms.push({key:k || '', lessonId, face:lessonId && k && lessons.find(l=>l.id===lessonId)?.term_context?.[k] ? 'context' : 'full'});
        drawDict(k || '');
      }
      function drawDict(k) {
        let b = document.getElementById('dict-body');
        document.getElementById('dict-back').disabled = historyTerms.length < 2;
        if (!k) {
          b.innerHTML =
            '<h2>用語辞典</h2><p>Python本編・情報数学コースの共通辞典です。未学習の用語は必要な場合だけ参照してください。</p><input class="term-search" id="dict-search" placeholder="用語名・英語で検索" aria-label="用語検索"><div class="dict-list" id="dict-list"></div>';
          let s = b.querySelector('input');
          let f = () => {
            let q = s.value.toLowerCase().trim();
            b.querySelector('#dict-list').innerHTML =
              Object.entries(terms)
