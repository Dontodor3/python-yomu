        const summaries = __SUMMARY_DATA__;
        const tabs = `<div class="dict-faces" role="group" aria-label="用語の説明"><button type="button" data-dict-face="brief" aria-pressed="${entry.face!=='full'}">要点</button><button type="button" data-dict-face="full" aria-pressed="${entry.face==='full'}">詳しい定義・関連</button></div>`;
        if(entry.face!=='full'){
          const parts = summaries[k] ? [summaries[k]] : [...new Set([t.definition,t.explain].filter(Boolean))];
          const example = !summaries[k] && parts.join("").length < 115 && t.example && !parts.some(p=>p.includes(t.example)) ? `<h3>具体例・区別</h3><p>${esc(t.example)}</p>` : '';
          b.innerHTML=`<h2>${esc(t.name)}</h2><p class="small">${esc(t.en)}</p>${tabs}${parts.map(p=>`<p class="definition">${esc(p)}</p>`).join('')}${example}`;
          b.scrollTop=0;dlg.scrollTop=0;return;
        }
