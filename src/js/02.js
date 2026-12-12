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
