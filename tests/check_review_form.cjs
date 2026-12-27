// Exercise the actual offline form's state machine in memory. Never write returned votes.
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
for (const reviewer of ["A","B"]) {
  const html=fs.readFileSync("outputs/dis-denetim-v2/denetim_"+reviewer+".html","utf8");
  const scripts=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)];
  assert.equal(scripts.length,1);
  assert(html.includes("connect-src 'none'"));
  let memory=null;
  const element=()=>({
    style:{},children:[],disabled:false,
    setAttribute(){},appendChild(b){this.children.push(b)},replaceChildren(){this.children=[]},
    click(){if(!this.disabled)this.onclick()}
  });
  const elements=Object.fromEntries([...html.matchAll(/ id="(\w+)"/g)].map(m=>[m[1],element()]));
  const sandbox={document:{getElementById:id=>elements[id],createElement:element,addEventListener(){}},
    localStorage:{getItem:()=>memory,setItem:(_,v)=>{memory=v}}, confirm:()=>true};
  const create=()=>{const context=vm.createContext({...sandbox});vm.runInContext(scripts[0][1],context);return context};
  let context=create();
  const n=vm.runInContext("n",context);
  assert(n>0);
  assert(elements.next.disabled);
  for(let i=0;i<2*n;i++){
    elements.sentiment.children[i%4].click();
    if(i===5)context=create();
    assert.equal(JSON.parse(memory).pos,i);
    elements.next.click();
  }
  assert(JSON.parse(memory).locked && elements.prev.disabled);
  for(let i=0;i<n;i++){
    elements.valid.children[1].click();
    assert(elements.next.disabled);
    elements.meaning.children[0].click();
    elements.next.click();
  }
  assert.equal(elements.bar.value,3*n);
  assert(elements.save.textContent.startsWith("Tamamlanmış"));
  assert.equal(Object.keys(JSON.parse(memory).answers).length,2*n);
  assert.equal(Object.keys(JSON.parse(memory).quality).length,n);
  assert(!memory.includes('"raw"')&&!memory.includes('"text"'));
  assert(vm.runInContext('check(state) && !check({...state,form:"bad"})',context));
  console.log(reviewer,n,"pairs. Progress, resume, blinding, completion and backup shape passed.");
}
