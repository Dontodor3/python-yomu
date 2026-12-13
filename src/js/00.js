// Only explicit, editorially reviewed source markers become inline glossary links.
function makeTermLink(id,word){
  const b=document.createElement('button');
  b.type='button';b.className='term';b.dataset.term=id;
  b.setAttribute('aria-label',word+'：'+terms[id].name+'の解説を開く');
  b.textContent=word;return b;
}
function addDetailToggle(summary){
  if(summary.querySelector(':scope > .detail-toggle')) return;
  const hint=document.createElement('span');
  hint.className='detail-toggle';hint.dataset.noTerm='1';
  hint.setAttribute('aria-hidden','true');hint.textContent='開閉';
  summary.append(hint);
}
// Inline links are a source-level editorial decision, never a word match.
// Unreviewed legacy buttons are rendered as ordinary text.
function linkLessonTerms(){
  const l=lessons[index],root=document.querySelector('#lesson-prose');
  if(!root)return;
  const approved=new Set(l.terms),seen=new Set();
  const forbidden='h1,h2,h3,h4,h5,h6,summary,pre,figure,table,svg,button,a,[data-no-term],.demo,.edu-terminal,.exercise';
  for(const b of document.querySelectorAll('#lesson button[data-term]'))b.replaceWith(...b.childNodes);
  for(const mark of root.querySelectorAll('[data-reviewed-term]')){
    const id=mark.dataset.reviewedTerm;
    if(!approved.has(id)||!terms[id]||seen.has(id)||mark.closest(forbidden)||!mark.closest('p,li')){
      mark.replaceWith(...mark.childNodes);continue;
    }
    const b=makeTermLink(id,mark.textContent);
    b.classList.remove('auto-term');b.classList.add('reviewed-term');
    b.replaceChildren(...mark.childNodes);mark.replaceWith(b);seen.add(id);
  }
  const list=document.querySelector('#lesson-glossary');
  if(list){
    list.replaceChildren();
    for(const k of l.terms){
      if(!terms[k])continue;
      const row=document.createElement('div');row.className='lesson-glossary-row';
      const b=makeTermLink(k,terms[k].name),d=document.createElement('p');
      d.textContent=terms[k].definition;row.append(b,d);list.append(row);
    }
  }
  root.querySelectorAll('summary').forEach(addDetailToggle);
}
function startTermLinks(){
  // Dictionary entries retain their authored cross-references and the related
  // terms list. Do not indiscriminately link every matching word in definitions.
  const root=document.getElementById('dict-body');
  const clean=()=>{
    for(const b of root.querySelectorAll(':is(h1,h2,h3,h4,h5,h6,summary) button[data-term]'))b.replaceWith(...b.childNodes);
    const seen=new Set();
    for(const b of root.querySelectorAll('p button[data-term]')){
      const id=b.dataset.term;
      if(seen.has(id))b.replaceWith(...b.childNodes);else seen.add(id);
    }
  };
  new MutationObserver(clean).observe(root,{subtree:true,childList:true});
}
// Answer choice text is outside the selection button so dictionary buttons
// are never nested inside another button. Tap the text (except a term) or 選ぶ.
function answerOption(o,j,handler,prefix){
  const label=prefix+'-choice-'+j;
  return `<div class="answer-row" onclick="if(!event.target.closest('button,a'))this.querySelector('.answer-option').click()"><span class="answer-text" id="${label}">${esc(o)}</span><button class="answer-option" type="button" aria-pressed="false" aria-labelledby="${label}" onclick="${handler}">選ぶ</button></div>`;
}
