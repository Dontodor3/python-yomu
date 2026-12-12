// Dictionary links are generated from the authoritative glossary on every render.
// Preserve explicit author links, code, output, controls and the original text.
let termLexicons = new Map();
const termSkip = 'h1,h2,h3,h4,h5,h6,summary,[data-no-term],button,a,[data-term],pre,.edu-code-group,.edu-logical-lines,.edu-indent-demo,.concept-tokens,.token-cards,.indent-code,.concept-lined,textarea,input,select,option,svg,script,style,footer,[contenteditable],.eyebrow,.term-note,.terms-list,.related,#dict-list,#live-status,.edu-terminal,.mock-screen,.concept-screen';
const termAliases = {
  source:['コード','ソースコード'], implementation:['言語処理系','Python処理系'],
  binding:['名前束縛'], rebinding:['再代入','再束縛'],
  variable:['変数名'], name:['名前'], call:['関数の呼び出し','関数呼出し'],
  argument:['引数','実引数'], return_value:['返り値','戻り値'],
  indentation:['字下げ','インデント'], conversion:['型変換','型の変換'],
  list_type:['リスト','list型'], int_type:['整数型','int型'],
  float_type:['浮動小数点数型','float型'], str_type:['文字列型','str型'],
  bool_type:['真偽値型','bool型'], none_type:['None型'],
  type_builtin:['type()'], id_builtin:['id()'], repr_builtin:['repr()'],
  isinstance_builtin:['isinstance()'], boolean:['真偽値','Boolean value'],
  class_concept:['クラス'], instance_concept:['インスタンス'],
  subclass_concept:['サブクラス','派生クラス'],
  mutable:['可変','ミュータブル'], immutable:['不変','イミュータブル'],
  syntax_error:['構文エラー','SyntaxError'], name_error:['名前エラー','NameError'],
  type_error:['TypeError'], value_error:['ValueError'],
  identifier:['識別子'], lexing:['字句解析'], parsing:['構文解析'],
  ast:['抽象構文木','AST'], expression_statement:['式文'],
  simple_statement:['単純文'], compound_statement:['複合文'],
  assignment_expression:['代入式'], keyword_argument:['キーワード引数'],
  assignment:['代入文','代入'], assignment_target:['代入先','代入対象'],
  chained_assignment:['連鎖代入'], unpacking:['アンパック','アンパッキング'],
  augmented_assignment:['累算代入','拡張代入'], shallow_copy:['浅いコピー','シャローコピー'],
  positional:['位取り記数法'], decimal:['十進法','十進数'],
  binary:['二進法','二進数'], hex:['十六進法','十六進数'],
  pixel:['画素','ピクセル'], app:['アプリケーション','アプリ'],
  interactive:['対話モード','対話型モード'], extension:['拡張子'],
  mathfunc:['数学の関数'], logic:['論理演算'],
  print:['print()'], none:['None'], is_operator:['is演算子'],
  cpu:['中央処理装置'], os:['オペレーティングシステム']
};
const termRegexEscape = s=>s.replace(/[.*+?^$(){}|[\]\\]/g,'\\$&');
function termLexicon(track) {
  if(termLexicons.has(track)) return termLexicons.get(track);
  const map=new Map(), scores=new Map();
  const put=(surface,id,score)=>{
    surface=String(surface||'').trim();
    if(!surface || surface.length>100 || !terms[id]) return;
    // Avoid generic English words from translations; canonical identifiers and
    // explicit aliases are still recognized, as are Japanese names.
    if((scores.get(surface)??-1)>score) return;
    if(scores.get(surface)===score && map.get(surface)!==id) return;
    scores.set(surface,score);map.set(surface,id);
  };
  for(const [id,t] of Object.entries(terms)){
    put(t.name,id,40);
    // The parenthesized portion of a glossary title is often a translation.
    const stem=t.name.replace(/[（(][^（）()]+[）)]$/u,'').trim();
    if(stem!==t.name) put(stem,id,25);
    for(const part of t.name.matchAll(/（([^（）]+)）/g)){
      if(/^[A-Za-z][A-Za-z0-9_]*$/.test(part[1])) put(part[1],id,20);
    }
    if(typeof t.en==='string'){
      for(const en of t.en.split(/\s*\/\s*/)){
        // Parenthetical technical English, acronyms and multiword terminology.
        if(/^[A-Za-z][A-Za-z0-9_ -]+$/.test(en) && !/^(?:a|an|the|is|and|or|not|in|if|as|of|to|for|by|on|at|from|with)$/i.test(en))
          put(en,id,10);
      }
    }
  }
  for(const [id,aliases] of Object.entries(termAliases)) for(const a of aliases) put(a,id,30);
  put('関数',track==='math'?'mathfunc':'function',100);
  for(const op of ['and','or','not']) put(op,track==='math'?op:'boolean_operator',100);
  put('短絡', 'short_circuit', 30);
  if(track==='python'){
    put('if','if_statement',100);put('elif','elif_clause',100);put('else','else_clause',100);
    put('pass','pass_statement',100);put('format','format_builtin',60);put('bytes','bytes_type',60);
    put('コードポイント','code_point',60);put('制御フロー','control_flow',60);
  }
  put('要素',track==='math'?'element':'collection_element',100);
  put('element',track==='math'?'element':'collection_element',100);
  put('集合', 'set',100);
  put('set',track==='math'?'set':'set_type',100);
  put('集合型','set_type',100);put('dict','dict_type',100);put('辞書','dict_type',100);
  put('辞書型','dict_type',100);put('tuple','tuple',100);
  put('type','type',100);
  put('type()','type_builtin',100);
  put('文字列','string',100);
  put('list','list_type',100);put('str','str_type',100);put('int','int_type',100);put('float','float_type',100);put('bool','bool_type',100);
  // Match the most specific spelling first: 型変換 before 型, 式文 before 式.
  const ordered=[...map.keys()].sort((a,b)=>b.length-a.length||a.localeCompare(b));
  const pattern=new RegExp(ordered.map(termRegexEscape).join('|'),'gu');
  const result={map,pattern};termLexicons.set(track,result);return result;
}
function termTrack(node) {
  if(node.closest?.('#dict-body')){
    const k=historyTerms.at(-1);
    if(k && terms[k]) return terms[k].section?.startsWith('M')?'math':'python';
  }
  return lessons[index]?.track||'python';
}
const termSegmenter=typeof Intl.Segmenter==='function'?new Intl.Segmenter('ja',{granularity:'word'}):null;
// Two-stage linking: detect candidates, then exclude context-specific false positives.
// A rule only suppresses the listed term(s) inside the exact phrase. Other
// occurrences of the same term remain linked. Keep specific rules scoped.
const termExclusions = [
  {ids:['test'],phrases:['テストの点数','テストの得点','テストの成績','テストの答案','テストを受け','テストを受ける','学校のテスト','数学のテスト','英語のテスト','筆記テスト','学力テスト','定期テスト','テストで80点','テストで点数']},
  {ids:['name'],phrases:['利用者の番号、名前','利用者の名前','商品の名前','人の名前','名前欄','名前を記録']},
  {ids:['dict_key'],phrases:['キー操作','キーを押','キーで操作','キーボード','キーを打']},
  {ids:['dict_key'],phrases:['キーボード','キーを入力','キーを押す','キー操作','キーワード','キーボード入力','ショートカットキー','Enterキー','Ctrlキー','Shiftキー','キーの入力']},
  {ids:['dict_type'],phrases:['用語辞書','英和辞書','国語辞書','辞書を引く','辞書の解説を開く']},
  {ids:['collection_element','element'],phrases:['要素技術']},
  {ids:['input'],phrases:['検索欄に文字が入力','対話入力','実行中の対話入力']},
  {ids:['name'],phrases:['都市名','商品名','市名','都道府県名','機能の名称']},
  {ids:['header_concept'],phrases:['ファイルヘッダー','HTTPヘッダー']},
  {ids:['input'],phrases:['手入力','未入力','再入力','入力欄','入力画面','入力フォーム','入力ボックス','入力待ち','入力用の画面','入力用の欄','入力するコード','コードを入力','コードの入力','コードを手入力','文字を手入力','キーを入力','入力し直す']},
  {ids:['name'],phrases:['名前入力欄','人の名前','利用者の名前','顧客の名前','名前を入力','名前を手入力','例外の名前','装置の名前','言語の名前','ファイルの名前','名前で保存','名前を付けて保存']},
  // The phrase is ordinary prose in this section, not a Python identifier lesson.
  {scope:'lesson:1.6',ids:['name'],phrases:['名前などで区別']},
  {scope:'lesson:1.5',ids:['name'],phrases:['機能の名前']},
  {ids:['statement'],phrases:['文章','文書','例文','英文','日本文','文中','文末','文頭','本文','文面','文言']},
  {ids:['type'],phrases:['模型','典型','原型','大型','小型','同型の図']},
  {ids:['expression'],phrases:['形式','方式','図式','様式','書式','正式','数式の書式']}
];
function termContext(node){
  if(node.closest?.('#dict-body')) return 'term:'+(historyTerms.at(-1)||'');
  return 'lesson:'+(lessons[index]?.id||'');
}
function termExcluded(value,match,scope){
  for(const rule of termExclusions){
    if(rule.scope && rule.scope!==scope) continue;
    if(!rule.ids.includes(match.id)) continue;
    for(const phrase of rule.phrases){
      // A phrase can occur more than once; test the actual match range.
      let pos=value.indexOf(phrase);
      while(pos!==-1){
        if(pos<=match.at && match.after<=pos+phrase.length) return true;
        pos=value.indexOf(phrase,pos+1);
      }
    }
  }
  return false;
}
// Resolve terminology whose surface spelling has more than one technical meaning.
function contextualTerm(id,word,scope){
  if(id==='conditional_expression' && word==='条件式' &&
     scope!=='lesson:7.8' && scope!=='term:conditional_expression') return 'condition';
  if(word==='input' && (scope==='lesson:6.10'||scope==='term:input_builtin')) return 'input_builtin';
  return id;
}
function termMatches(value,track,scope='',includeExcluded=false) {
  const {map,pattern}=termLexicon(track);
  const found=[];
  let boundaries=null;
  for(const m of value.matchAll(pattern)){
    const word=m[0],at=m.index,after=at+word.length,id=contextualTerm(map.get(word),word,scope);
    // Do not link a substring inside an identifier or English word.
    if(/^[A-Za-z0-9_]/.test(word) && /[A-Za-z0-9_]/.test(value[at-1]||'')) continue;
    if(/[A-Za-z0-9_]$/.test(word) && /[A-Za-z0-9_]/.test(value[after]||'')) continue;
    if(word.length===1 && /[\p{Script=Han}]/u.test(word)){
      // E.g. 文 is not the term statement in 文章 or 文字.
      if(!boundaries && termSegmenter) boundaries=new Set([...termSegmenter.segment(value)].filter(x=>x.segment.length===1).map(x=>x.index));
      if(boundaries && !boundaries.has(at)) continue;
      if(!boundaries && (/[\p{Script=Han}]/u.test(value[at-1]||'') || /[\p{Script=Han}]/u.test(value[after]||''))) continue;
    }
    // A bare "テスト" may refer to a school examination. Require local software
    // evidence, not a match against the entire dictionary or lesson title.
    if(id==='test' && word==='テスト' && !includeExcluded){
      const nearby=value.slice(Math.max(0,at-24),Math.min(value.length,after+24));
      if(!/(コード|プログラム|ソフトウェア|期待結果|実行|動作|検証|検査|仕様|不具合|ケース|修正|境界値)/.test(nearby)) continue;
    }
    const candidate={at,after,id,word};
    if(!includeExcluded && termExcluded(value,candidate,scope)) continue;
    found.push(candidate);
  }
  return found;
}
function eligibleTermText(node){
  const p=node.parentElement;
  return !!p && !!p.closest('#lesson,#dict-body') && !p.closest(termSkip) &&
    !p.closest('code') && !!node.data.trim();
}
function makeTermLink(id,word){
  const b=document.createElement('button');
  b.type='button';b.className='term auto-term';b.dataset.term=id;
  b.setAttribute('aria-label',word+'：'+terms[id].name+'の解説を開く');
  b.textContent=word;return b;
}
function linkTermText(node){
  if(!eligibleTermText(node)) return;
  const value=node.data,scope=termContext(node.parentElement);
  const previous=node.previousSibling?.textContent||'',next=node.nextSibling?.textContent||'';
  const surrounding=previous+value+next;
  const matches=termMatches(value,termTrack(node.parentElement),scope).filter(m=>!termExcluded(surrounding,{...m,at:m.at+previous.length,after:m.after+previous.length},scope));
  if(!matches.length) return;
  const f=document.createDocumentFragment();let last=0;
  for(const m of matches){
    f.append(value.slice(last,m.at),makeTermLink(m.id,m.word));last=m.after;
  }
  f.append(value.slice(last));node.replaceWith(f);
}
function linkInlineCode(el){
  if(el.closest(termSkip) || !el.closest('#lesson,#dict-body') || el.children.length) return;
  const lex=termLexicon(termTrack(el)),s=el.textContent;
  // Whole-term inline code can be linked; actual expressions and code blocks stay untouched.
  if(!lex.map.has(s)) return;
  const id=contextualTerm(lex.map.get(s),s,termContext(el));
  const previous=el.previousSibling?.textContent||'', next=el.nextSibling?.textContent||'';
  const joined=previous+s+next;
  if(termExcluded(joined,{id,at:previous.length,after:previous.length+s.length},termContext(el))) return;
  const b=makeTermLink(id,s);b.textContent='';
  el.replaceWith(b);b.append(el);
}
function addDetailToggle(summary){
  if(summary.querySelector(':scope > .detail-toggle')) return;
  const hint=document.createElement('span');
  hint.className='detail-toggle';hint.dataset.noTerm='1';
  hint.setAttribute('aria-hidden','true');hint.textContent='開閉';
  summary.append(hint);
}
function linkTermsIn(root){
  if(root.nodeType===Node.TEXT_NODE){linkTermText(root);return;}
  if(root.nodeType!==Node.ELEMENT_NODE || root.closest(termSkip)) return;
  if(root.matches('summary')) addDetailToggle(root);
  root.querySelectorAll('summary').forEach(addDetailToggle);
  const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
  const nodes=[];while(walker.nextNode()) if(eligibleTermText(walker.currentNode)) nodes.push(walker.currentNode);
  nodes.forEach(linkTermText);
  if(root.matches('code')) linkInlineCode(root);
  root.querySelectorAll('code').forEach(linkInlineCode);
}
// The lesson author selects relevant technical concepts in l.terms. Automatic
// matching is only a candidate generator within this approved set. The actual
// lesson links exactly one occurrence per concept, in reading order. Exercises,
// controls, code blocks, examples' output, and runner UI are not link targets.
function linkLessonTerms(){
  const l=lessons[index],root=document.querySelector('#lesson-prose');
  if(!root)return;
  const approved=new Set(l.terms),seen=new Set(),scope='lesson:'+l.id;
  // Keep the original wording and inline code; remove old repeated authored
  // links before making the first occurrence decision.
  const authored=new Map();
  for(const b of root.querySelectorAll('button[data-term]')){
    const k=b.dataset.term;
    const s=document.createElement('span');s.dataset.authoredTerm=k;
    while(b.firstChild)s.append(b.firstChild);
    b.replaceWith(s);
    if(terms[k] && !s.closest(termSkip)) {approved.add(k);authored.set(s,k);}
  }
  const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT),nodes=[];
  while(walker.nextNode())nodes.push(walker.currentNode);
  for(const node of nodes){
    const el=node.parentElement;
    if(!el||el.closest(termSkip))continue;
    const explicit=el.closest('[data-authored-term]');
    if(explicit && authored.has(explicit)){
      const id=authored.get(explicit);
      if(seen.has(id))continue;
      // Old explicit buttons are evidence of author intent, but exclusions
      // still apply to the actual phrase including adjacent characters.
      const s=explicit.textContent,prev=explicit.previousSibling?.textContent||'',next=explicit.nextSibling?.textContent||'';
      if(termExcluded(prev+s+next,{id,at:prev.length,after:prev.length+s.length},scope))continue;
      const b=makeTermLink(id,s);b.replaceChildren(...explicit.childNodes);explicit.replaceWith(b);seen.add(id);continue;
    }
    if(el.closest('code')){
      if(el.tagName!=='CODE'||el.children.length||el.textContent!==node.data)continue;
      const s=el.textContent,lex=termLexicon(l.track),id=contextualTerm(lex.map.get(s),s,scope);
      if(!approved.has(id)||seen.has(id))continue;
      const prev=el.previousSibling?.textContent||'',next=el.nextSibling?.textContent||'';
      if(termExcluded(prev+s+next,{id,at:prev.length,after:prev.length+s.length},scope))continue;
      const b=makeTermLink(id,s);b.textContent='';el.replaceWith(b);b.append(el);seen.add(id);continue;
    }
    const value=node.data,prev=node.previousSibling?.textContent||'',next=node.nextSibling?.textContent||'';
    const matches=termMatches(value,l.track,scope).filter(m=>approved.has(m.id)&&!termExcluded(prev+value+next,{...m,at:m.at+prev.length,after:m.after+prev.length},scope));
    let last=0;const f=document.createDocumentFragment();
    for(const m of matches){
      if(seen.has(m.id))continue;
      seen.add(m.id);f.append(value.slice(last,m.at),makeTermLink(m.id,m.word));last=m.after;
    }
    if(last){f.append(value.slice(last));node.replaceWith(f);}
  }
  // No automatic links for ordinary words in exercises. A persistent reference
  // list contains the selected concepts, including those discussed only in code.
  const list=document.querySelector('#lesson-glossary');
  if(list){
    list.replaceChildren();
    for(const k of new Set([...seen,...l.terms,...approved])){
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
