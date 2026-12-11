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
            '商品名の文字列を選んで、lenからprintへ値が渡る様子を順に見ます。',
            sel('choice', ['apple', 'cat', 'banana']) +
              btn('next-step', '次の段階') +
              btn('reset-step', '最初に戻る')
          );
          function f() {
            let s = ['apple', 'cat', 'banana'][+$('#choice').value],
              n = s.length;
            vis(
              code(`print(len("${s}"))`) +
                `<div class="sequence"><div><b>文字列</b><br>${s}</div><span>↓ lenへ渡す</span><div>${i >= 1 ? '戻り値 ' + n : 'まだ呼び出していない'}</div><span>↓ printへ渡す</span><div>${i >= 2 ? '出力 ' + n : 'まだ出力していない'}</div></div>`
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
            '人数を選び、1200円を何人で分けるか変えます。',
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
                  desc: '強調された行が直前に実行した文です。名前と値の対応と、出力を分けて確認します。',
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
                    desc: '出力欄はprintが外へ出した内容、名前の欄はresultを調べたときに得られる値です。',
                    lines: ['result = print(360)', 'print(result)'],
                    states: [
                      ['resultは未束縛', 'なし', 'まだ実行していない'],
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
                    desc: 'stockが5を指している状態から始め、右辺を先に評価してから名前の関連付けを変えます。',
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
            '在庫数を変更します。囲まれた部分がif文の構造で、表示欄には実行された文の出力だけが現れます。',
            [
              ['在庫3', '3', true],
              ['在庫0', '0', false],
            ],
            x => {
              vis(
                code('stock = ' + x[1]) +
                  `<div class="syntax-box"><b>if文（複合文）</b>${code('if stock > 0:')}<div class="syntax-box inner"><b>内側の式文（${x[2] ? '実行' : '実行しない'}）</b>${code('    print("販売できます")')}</div></div>${code('print("確認終了")')}<p class="small">外側の式文：常に実行</p>`
              );
              out('画面出力：\n' + (x[2] ? '販売できます\n' : '') + '確認終了');
            }
          );
          return;
        }
        if (kind === 'c2layers') {
          choose(
            '同じコードを三つの観点から見る',
            '字句・構文・実行を切り替えてください。枠や矢印が何を表すかは観点によって違います。',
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
                  `<div class="syntax-box"><b>代入文</b><div class="tree-parts">${panel('代入対象', 'total')}<span>=</span><div class="syntax-box inner"><b>掛け算の式</b>${code('120 * 3')}</div></div></div>`
                );
                out('枠の内側は構成要素。右辺に式が含まれます。');
              } else {
                vis(
                  `<div class="sequence"><div>右辺の評価：120 × 3 → 360</div><span>↓ 名前を関連付ける</span><div><b>total → 360</b></div></div>`
                );
                out('矢印は名前と値の関連。画面出力はありません。');
              }
            }
          );
          return;
        }
        if (kind === 'c2lines') {
          choose(
            '行の数と文の数',
            'コードを選び、元の改行と文のまとまりを比較します。ifの例ではBの開始位置と出力を見ます。',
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
