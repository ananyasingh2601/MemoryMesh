
const $ = selector => document.querySelector(selector);
const form = $("#query-form"), ingest = $("#ingest-form");
const dateFormat = new Intl.DateTimeFormat("en-IN", {timeZone:"Asia/Kolkata", day:"2-digit", month:"short", year:"numeric"});
const cases = [
  ["Analyst · 4 Dec","Northstar Example Systems","Data Analyst",4,4,"CSE","2027"],
  ["Cloud Ops · 4 Dec","Northstar Example Systems","Cloud Ops",4,4,"CSE","2027"],
  ["Analyst · 2 Dec","Northstar Example Systems","Data Analyst",2,4,"CSE","2027"],
  ["Cohort exception","Northstar Example Systems","Data Analyst",4,4,"ECE","2028"],
  ["Delayed notice","Lumen Example Systems","Data Analyst",4,4,"CSE","2027"],
  ["Official conflict","Harbor Example Systems","Data Analyst",4,4,"CSE","2027"]
];
let catalog, original, displayedContext;
function el(tag,text,cls) {
  const e=document.createElement(tag);
  if(text!==undefined) e.textContent=text;
  if(cls) e.className=cls;
  return e;
}
function action(text,callback,cls) {
  const e=el("button",text,cls);
  e.type="button";
  e.addEventListener("click",callback);
  return e;
}
async function api(path,data) {
  const response=await fetch("/api/"+path,data===undefined ? {} : {
    method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)
  });
  const body=await response.json();
  if(!response.ok) throw Error(Array.isArray(body.detail) ? body.detail.map(row=>row.msg).join(" · ") : body.detail || "Request failed");
  return body;
}
function day(value) { return value ? dateFormat.format(new Date(value)) : "Open"; }
function clock(value) {
  if(!value) return "Unspecified";
  const hhmm=new Date(value).toLocaleTimeString("en-IN",{timeZone:"Asia/Kolkata",hourCycle:"h23",hour:"2-digit",minute:"2-digit"});
  return day(value)+" · "+hhmm+" IST";
}
const reasons={UNVERIFIED_SOURCE:"Unverified forward",OUT_OF_SCOPE:"Outside this context",
  OUTSIDE_VALIDITY:"Outside effective dates",QUALIFIED_IN_OVERLAP:"Scoped change applies",
  SUPERSEDED_IN_OVERLAP:"Replaced in this scope",SELECTED:"Selected evidence",NOTICE_REF_COLLISION:"Notice reference already used"};
const human=value=>reasons[value] || value?.toLowerCase().replaceAll("_"," ") || "Considered";
const scope=claim=>Object.entries(claim.scope).map(([key, values])=>key+" "+(values?.join(", ") || "ALL")).join(" · ");
function rule(claim) {
  if(claim.value===null) return "Revocation";
  if(claim.operator==="gte") return claim.value+" minimum CGPA";
  return claim.value==="portal" ? "Apply through the portal" : "Apply at the campus desk";
}
function title(result) {
  return result.status==="RESOLVED" ? rule(result) : {
    CONFLICT:"Official notices disagree",REVIEW:"This rule needs review",
    NEED_CONTEXT:"More context needed",NO_EVIDENCE:"No applicable evidence"
  }[result.status];
}
function describe(entries) {
  const list=el("dl");
  entries.forEach(([k,v])=>list.append(el("dt",k),el("dd",v ?? "—")));
  return list;
}
function fill(select,values,blank) {
  select.replaceChildren(...(blank ? [new Option(blank,"")] : []),...values.map(v=>{
    const [text,id]=Array.isArray(v) ? v : [v,v];
    return new Option(text,id);
  }));
}
async function updateCatalog() {
  const current=form.elements.subject.value;
  catalog=await api("catalog");
  fill(form.elements.subject,catalog.subjects.map(s=>[s.employer+" · "+s.cycle,JSON.stringify(s)]));
  if([...form.elements.subject.options].some(option=>option.value===current)) form.elements.subject.value=current;
  $("#snapshot").textContent=clock(catalog.clock);
}
function example([,employer,role,day,known,branch,batch]) {
  const subject=catalog.subjects.find(item=>item.employer===employer);
  const date=d=>"2026-12-"+String(d).padStart(2,"0");
  const values={subject:JSON.stringify(subject),role,branch,batch,effective_at:date(day),known_at:date(known),predicate:"min_cgpa"};
  Object.entries(values).forEach(([key,value])=>{form.elements[key].value=value;});
  contextChanged();
}
function contextChanged() {
  $("#context-hint").hidden=!displayedContext || JSON.stringify(queryInput())===JSON.stringify(displayedContext);
}
function queryInput() {
  const {subject,role,branch,batch,effective_at,known_at,predicate}=Object.fromEntries(new FormData(form));
  return {...JSON.parse(subject), role:role||null,branch:branch||null,batch:batch||null,
    effective_at:effective_at||null,known_at:known_at ? known_at+"T23:59:59.999999+05:30" : null,predicate};
}
async function run(compare=false) {
  const buttons=[...form.querySelectorAll("button")];
  buttons.forEach(e=>{e.disabled=true;});
  $("#query-status").textContent="Resolving memory…";
  $("#query-error").textContent="";
  try {
    const input=queryInput();
    if(compare && original) {
      const {first,second}=await api("compare",{first:original,second:input});
      const changes=Object.keys(input).filter(k=>input[k]!==original[k]).map(human);
      const grid=el("div",undefined,"comparison-grid");
      [[first,"Original context"],[second,"Edited context"]].forEach(([result,label])=>{
        const box=el("section",undefined,"panel padded compare-cell");
        box.append(el("div",label,"flag"),el("h2",title(result)),el("p",result.explanation),
          describe([["Effective",clock(result.effective_at)],["Known by",clock(result.known_at)]]));
        result.selected.forEach(c=>box.append(el("blockquote","Notice "+c.ref+" · "+c.evidence.quote)));
        grid.append(box);
      });
      $("#comparison").replaceChildren(el("h2","Context comparison"),
        el("p",changes.length ? "Changed fields · "+changes.join(", ") : "Both queries use the same context.","comparison-change"),grid);
      render(second,input);
    } else {
      const result=await api("query",input);
      original=input;
      $("#comparison").replaceChildren();
      render(result,input);
    }
  } catch(error) {
    $("#query-error").textContent=error.message;
  } finally {
    buttons.forEach(e=>{e.disabled=false;});
    $("#compare").disabled=!original;
    $("#query-status").textContent="";
  }
}
function render(result,input) {
  displayedContext=input;
  contextChanged();
  $("#workspace").hidden=false;
  const graph=drawGraph($("#graph"),result.graph_claims,result.edges,result.events,result.selected);
  const verdict=el("div",undefined,"verdict");
  verdict.dataset.state=result.status;
  verdict.append(el("div",result.confidence.replaceAll("_"," "),"flag"),el("h2",title(result)),
    el("p",[input.employer,input.role||"Role unspecified",input.branch||"Branch unspecified",input.batch||"Cohort unspecified"].join(" · "),"result-context"),el("p",result.explanation));
  const clocks=el("div",undefined,"result-clocks");
  clocks.append(el("span","Effective · "+clock(result.effective_at),"meta"),el("span","Known by · "+clock(result.known_at),"meta"));
  verdict.append(clocks);
  const evidence=el("section",undefined,"evidence-section");
  evidence.append(el("h3","Source evidence"));
  if(!result.selected.length) evidence.append(el("p","No source selected for this query.","muted"));
  result.selected.forEach(c=>{
    const provenance=el("details");
    provenance.append(el("summary","Source record and validity"),describe([["Source ID",c.source_id],["Valid from",day(c.valid_from)],["Valid until",day(c.valid_until)]]));
    evidence.append(action("Inspect notice "+c.ref,()=>graph(c),"text-button"),el("blockquote",c.evidence.quote),provenance);
  });
  const decisions=el("section",undefined,"decisions");
  decisions.append(el("h3","Notice decisions"));
  if(!result.considered.length) decisions.append(el("p","No notices visible by this knowledge date.","muted"));
  [...result.considered].sort((a,b)=>a.ref.localeCompare(b.ref)).forEach(c=>{
    const line=el("div",undefined,"notice-line");
    const why=result.excluded[c.id] || (result.selected.some(x=>x.id===c.id) ? "SELECTED" : result.events[c.id]?.reason);
    line.append(action("Notice "+c.ref+" · "+(c.value || "Revocation"),()=>graph(c),"text-button"),el("span",human(why),"reason"));
    decisions.append(line);
  });
  $("#result").replaceChildren(verdict,evidence,decisions);
}
function svg(tag,attrs,text) {
  const e=document.createElementNS("http://www.w3.org/2000/svg",tag);
  Object.entries(attrs).forEach(([key,value])=>e.setAttribute(key,value));
  if(text) e.textContent=text;
  return e;
}
function drawGraph(host,claims,edges,events,selected=[]) {
  const panel=el("div",undefined,"node-inspector");
  let revision=0;
  async function inspect(c) {
    const expected=++revision;
    panel.replaceChildren(el("p","Loading evidence…","muted"));
    try {
      const {source}=await api("sources/"+c.source_id);
      if(expected!==revision) return;
      const original=el("details");
      original.append(el("summary","Read original notice"),el("pre",source.raw_text));
      panel.replaceChildren(el("h3","Notice "+c.ref+" · "+source.issuer_name),
        describe([["Claim",rule(c)],["Scope",scope(c)],["Issued",clock(source.issued_at)],
          ["Learned",clock(source.known_at)],["Operation",events[c.id]?.operation],["Extraction",source.model || "Offline template parser"]]),
        el("blockquote",c.evidence.quote),original);
      panel.scrollIntoView({block:"nearest"});
    } catch(error) {
      if(expected===revision) panel.replaceChildren(el("p",error.message,"feedback"));
    }
  }
  host.replaceChildren(el("h2","Memory graph"),el("p","Select a notice or claim to follow its evidence.","muted"));
  const ordered=[...claims].sort((a,b)=>a.known_at.localeCompare(b.known_at)||a.ref.localeCompare(b.ref));
  const nodes=new Map(), coords=new Map();
  ordered.forEach((c,i)=>{
    nodes.set(c.source_id,c); nodes.set(c.id,c);
    coords.set(c.source_id,[100,32+i*44]); coords.set(c.id,[330,32+i*44]);
  });
  const links=edges.filter(edge=>nodes.has(edge.source)&&nodes.has(edge.target));
  if(ordered.length && ordered.length<=16) {
    const columns=el("div",undefined,"graph-columns");
    columns.append(el("span","SOURCE NOTICES"),el("span","EXTRACTED CLAIMS"));
    host.append(columns);
    const canvas=svg("svg",{viewBox:"0 0 491 "+(ordered.length*44+20),"aria-label":"Source and claim graph"});
    links.forEach(edge=>{
      const [x,y]=coords.get(edge.source),[endX,endY]=coords.get(edge.target);
      const derived=edge.relation==="derived_from";
      const track=derived ? 214 : edge.relation==="depends_on" ? 470 : 430;
      const path=svg("path",{d:"M "+(x+(derived?-79:79))+" "+y+" H "+track+" V "+endY+" H "+(endX+79),
        fill:"none",stroke:edge.relation==="contradicts"?"var(--warn)":derived?"var(--strong-border)":"var(--accent)",
        "stroke-width":"1.5","stroke-dasharray":edge.relation==="depends_on"?"4 3":""});
      path.append(svg("title",{},human(edge.relation)));
      canvas.append(path);
    });
    coords.forEach(([x,y],id)=>{
      const c=nodes.get(id),active=selected.some(item=>item.id===c.id);
      const label=id===c.source_id?"Notice "+c.ref:"Claim "+c.ref+" · "+(c.value||"revoke");
      const node=svg("g",{role:"button",tabindex:"0","aria-label":"Inspect "+label,style:"cursor:pointer"});
      node.append(svg("rect",{x:x-79,y:y-15,width:158,height:30,rx:3,fill:active?"var(--accent-faint)":"#fff",stroke:active?"var(--accent)":"var(--strong-border)"}),
        svg("text",{x,y:y+4,"text-anchor":"middle","font-size":"11",fill:"var(--ink)"},label));
      node.addEventListener("click",()=>inspect(c));
      node.addEventListener("keydown",event=>{
        if(event.key==="Enter"||event.key===" ") { event.preventDefault(); inspect(c); }
      });
      canvas.append(node);
    });
    const box=el("div",undefined,"drawing");
    box.append(canvas);
    host.append(box);
  }
  if(ordered.length) {
    const details=el("details",undefined,"graph-list"), notices=el("ul"), relationships=el("ul");
    details.open=ordered.length>16;
    ordered.forEach(c=>{
      const line=el("li");
      line.append(action("Notice "+c.ref,()=>inspect(c),"text-button"),
        " · learned "+clock(c.known_at)+" · "+(events[c.id]?.operation||"Recorded"));
      notices.append(line);
    });
    links.forEach(edge=>relationships.append(el("li","Claim "+nodes.get(edge.source).ref+" "+human(edge.relation)+" "+
      (edge.target.startsWith("s-")?"notice ":"claim ")+nodes.get(edge.target).ref)));
    details.append(el("summary","Timeline and graph relationships"),notices,el("h3","Relationships"),relationships);
    host.append(details);
  } else host.append(el("p","No graph records are visible at this knowledge date.","muted"));
  host.append(panel);
  return inspect;
}
import {setupPages} from "./pages.js?v=5";
import {setupOverview} from "./overview.js?v=5";
async function start() {
  try {
    await updateCatalog();
    fill(form.elements.role,catalog.roles,"Unspecified");
    fill(form.elements.branch,catalog.branches,"Unspecified");
    fill(form.elements.batch,catalog.batches,"Unspecified");
    cases.forEach(item=>$("#examples").append(action(item[0],()=>{
      example(item);
      $(".scenario-picker").open=false;
      $(".scenario-picker summary").focus();
    })));
    example(cases[0]);
    form.addEventListener("submit",event=>{event.preventDefault();run();});
    form.addEventListener("input",contextChanged);
    form.addEventListener("change",contextChanged);
    $("#compare").addEventListener("click",()=>run(true));
    let openingExample=false;
    const onOverview=setupOverview({$,el,api,title,human,clock,openContext:input=>{
      Object.entries(input).forEach(([key,value])=>{
        if(form.elements[key]) form.elements[key].value=key==="known_at"?value.slice(0,10):value;
      });
      form.elements.subject.value=JSON.stringify({employer:input.employer,cycle:input.cycle});
      contextChanged();
      openingExample=true;
      location.hash="workbench";
    }});
    setupPages({$,el,action,api,day,clock,rule,describe,scope,human,drawGraph,fill,ingest,updateCatalog,catalog:()=>catalog,
      onOverview,onWorkbench:()=>{if(openingExample||!original){openingExample=false;run();}}});
    const health=await api("health");
    $("#runtime").textContent=health.ollama_available ? health.model+" available locally" : "Offline parser ready";
  } catch(error) {
    $("#global-error").hidden=false;
    $("#global-error").textContent=error.message;
    $("#runtime").textContent="Engine unavailable";
  }
}
start();
