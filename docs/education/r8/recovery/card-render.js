        const details=__PART1_DETAILS__;
        if(Object.hasOwn(details,k)){
          const explain=details[k];
          const explain_html='<p>'+explain.split('\x60').map((s,i)=>i%2?'<code>'+esc(s)+'</code>':esc(s)).join('')+'</p>';
          t={...t,explain:explain.replaceAll('\x60',''),explain_html};
          if(k==='str_type')t.example='文字列の例は「東京」、三文字の「007」、文字を含まない空文字列。コードではそれぞれ "東京"、"007"、"" と書く。';
          if(k==='value')t.example='3 + 4 と 7 は異なる式だが、どちらからも整数7を得る。';
          if(k==='print')t.example='print(5) は通常、5を文字として出力して改行する。呼び出し元に返す値は None である。表示と戻り値の違いは4.2で扱う。';
        }
        const summaries = __SUMMARY_DATA__;
        const tabs = `<div class="dict-faces" role="group" aria-label="用語の説明"><button type="button" data-dict-face="brief" aria-pressed="${entry.face!=='full'}">初出の理解（必要十分）</button><button type="button" data-dict-face="full" aria-pressed="${entry.face==='full'}">詳しい定義（厳密・関連）</button></div>`;
        if(entry.face!=='full'){
          const fmt = s => s.split('\x60').map((x,i)=>i%2?'<code>'+esc(x)+'</code>':esc(x)).join('');
          const parts = summaries[k] ? [summaries[k]] : [...new Set([t.definition,t.explain].filter(Boolean))];
          const example = !summaries[k] && parts.join("").length < 115 && t.example && !parts.some(p=>p.includes(t.example)) ? `<h3>具体例・区別</h3><p>${esc(t.example)}</p>` : '';
          b.innerHTML=`<h2>${esc(t.name)}</h2><p class="small">${esc(t.en)}</p>${tabs}${parts.map(p=>`<p class="definition">${fmt(p)}</p>`).join('')}${example}`;
          b.scrollTop=0;dlg.scrollTop=0;return;
        }
