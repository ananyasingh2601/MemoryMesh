
export function setupPages(ctx) {
  const {$,el,action,api,day,clock,rule,describe,scope,human,drawGraph,fill,ingest,updateCatalog,catalog,onWorkbench,onOverview}=ctx;
  function showExample(prose=false) {
    const data=catalog();
    Object.entries(data.template).forEach(([key,value])=>{ingest.elements[key].value=value;});
    if(prose) {
      ingest.elements.raw_text.value=data.prose;
      ingest.elements.mode.value="ollama";
    }
    const empty=el("div",undefined,"empty-preview");
    empty.append(el("h3","Ready when you are"),el("p","Run an extraction to see the claim, scope and source evidence here. Nothing is saved until you commit the notice."));
    $("#preview").replaceChildren(el("h2","Extraction preview"),empty);
    $("#ingest-error").textContent="";
  }
  async function preview(event) {
    event.preventDefault();
    const data=Object.fromEntries(new FormData(ingest));
    const submit=ingest.querySelector("[type=submit]"),host=$("#preview");
    $("#ingest-error").textContent="";
    $("#ingest-status").textContent=data.mode==="ollama"?"Extracting locally. A cold start may take up to 75 seconds.":"Checking notice fields…";
    host.replaceChildren(el("h2","Extraction preview"));
    submit.disabled=true;
    try {
      const {preview_id,claim,source}=await api("ingest/preview",data);
      const rejected=!claim||Boolean(claim.rejection);
      host.append(el("p",source.model||"Offline template parser","muted"));
      if(source.usage) host.append(describe([["Elapsed",source.usage.elapsed_ms+" ms"],
        ["Input / output tokens",(source.usage.input_tokens ?? "N/A")+" / "+(source.usage.output_tokens ?? "N/A")]]));
      if(rejected) host.append(el("p",source.error||human(claim.rejection),"feedback"));
      if(claim) {
        host.append(describe([["Notice",claim.ref+" · "+claim.employer],["Claim",rule(claim)],["Scope",scope(claim)],
          ["Valid from",clock(claim.valid_from)],["Valid until",claim.valid_until?clock(claim.valid_until):"Open"],
          ["Declared action",claim.action],["Target",claim.target],["Prerequisite",claim.requires]]),
          el("h3","Validated source span"),el("blockquote",claim.evidence.quote));
        const raw=el("pre"),points=Array.from(source.raw_text),{start,end}=claim.evidence;
        raw.append(points.slice(0,start).join(""),el("mark",claim.evidence.quote),points.slice(end).join(""));
        const detail=el("details");
        detail.append(el("summary","Inspect highlighted source text"),raw);
        host.append(detail);
      }
      const commit=action(rejected?"Save to quarantine":"Commit notice",async()=>{
        commit.disabled=true;
        try {
          const saved=await api("ingest/commit",{...Object.fromEntries(new FormData(ingest)),preview_id,quarantine:rejected});
          host.append(el("p",saved.operation+" · "+human(saved.reason),"flag"));
          (saved.edges||[]).filter(edge=>edge.relation!=="derived_from").forEach(edge=>{
            const overlap=edge.region?" · "+scope(edge.region)+" · from "+day(edge.region.valid_from):"";
            host.append(el("p",human(edge.relation)+overlap));
          });
          const link=el("a","Open memory ledger");
          link.href="#ledger";
          host.append(link);
          await updateCatalog();
        } catch(error) {
          $("#ingest-error").textContent=error.message;
          commit.disabled=false;
        }
      },"primary");
      host.append(commit);
    } catch(error) {
      $("#ingest-error").textContent=error.message;
    } finally {
      $("#ingest-status").textContent="";
      submit.disabled=false;
    }
  }
  function table(headers,rows) {
    const wrap=el("div",undefined,"table-wrap"),table=el("table"),head=el("thead"),line=el("tr"),body=el("tbody");
    headers.forEach(name=>{const th=el("th",name);th.scope="col";line.append(th);});
    head.append(line);
    rows.forEach(cells=>{
      const tr=el("tr");
      cells.forEach(value=>{const cell=el("td");cell.append(value??"—");tr.append(cell);});
      body.append(tr);
    });
    table.append(head,body);
    wrap.append(table);
    return wrap;
  }
  async function ledgerDetail(id) {
    const host=$("#ledger-detail");
    host.hidden=false;
    host.replaceChildren(el("p","Loading source…","muted"));
    try {
      const {source,claim}=await api("sources/"+id);
      host.replaceChildren(el("h2",claim?"Notice "+claim.ref:"Quarantined source"),
        describe([["Source ID",id],["Issuer",source.issuer_name],["Learned",clock(source.known_at)],
          ["Validation",source.error||(claim?.rejection&&human(claim.rejection))||"Evidence validated"]]),el("pre",source.raw_text));
      if(claim) {
        const graph=await api("graph?"+new URLSearchParams({employer:claim.employer,cycle:claim.cycle}));
        const section=el("section");
        host.append(section);
        drawGraph(section,graph.claims,graph.edges,graph.events);
      }
      host.scrollIntoView({block:"nearest"});
    } catch(error) { host.replaceChildren(el("p",error.message,"feedback")); }
  }
  async function ledger(term="") {
    const host=$("#ledger-results");
    host.replaceChildren(el("p","Loading records…","muted"));
    try {
      const rows=await api("ledger?term="+encodeURIComponent(term));
      host.replaceChildren(el("p",rows.length+" matching records"+(rows.length===200?" (display limit)":""),"meta"),
        table(["Notice","Claim","Scope","Validity","Learned","Issuer"],rows.map(({source,claim})=>[
          action(claim?claim.ref+" · "+claim.employer:"Quarantined source",()=>ledgerDetail(source.id),"text-button"),
          claim?rule(claim):source.error,claim?scope(claim):"—",claim?day(claim.valid_from)+" to "+day(claim.valid_until):"—",
          clock(source.known_at),source.issuer_name+(claim?.rejection?" · "+human(claim.rejection):"")
        ])));
    } catch(error) { host.replaceChildren(el("p",error.message,"feedback")); }
  }
  const names={lexical:"Lexical retrieval",latest:"Latest matching",latest_authorized:"Latest trusted",memorymesh:"MemoryMesh"};
  const metric=value=>value.percent===null?"N/A":value.count+"/"+value.n+" · "+value.percent+"%";
  async function evaluation() {
    const host=$("#evaluation-results");
    host.replaceChildren(el("p","Loading measured results…","muted"));
    try {
      const data=await api("benchmarks");
      if(data.status!=="measured") {host.replaceChildren(el("h2","Not evaluated"));return;}
      const variants=Object.entries(data.variants);
      const overview=el("section",undefined,"evaluation-section"), breakdown=el("section",undefined,"evaluation-section");
      const strip=el("div",undefined,"metrics-strip"), full=data.variants.memorymesh;
      [["Frozen queries",String(data.queries),"Developer-designed synthetic cases"],
        ["MemoryMesh exact accuracy",full.exact.count+" / "+full.exact.n,"Correct status and normalized value"],
        ["Unsafe resolutions",full.unsafe_resolution.count+" / "+full.unsafe_resolution.n,"On cases requiring abstention"]].forEach(([label,value,note])=>{
          const item=el("div",undefined,"metric");
          item.append(el("span",label),el("strong",value),el("span",note));
          strip.append(item);
        });
      overview.append(el("h2","Baseline comparison"),el("p",data.dataset+" · "+data.version,"muted"),strip,
        table(["Variant","Exact accuracy","Evidence","Abstention recall","Unsafe resolution","Median projection"],variants.map(([key,m])=>[
          names[key],metric(m.exact),metric(m.evidence),metric(m.abstention_recall),metric(m.unsafe_resolution),m.latency_ms.median+" ms"
        ])),el("p",data.timing,"muted"),el("p","These synthetic cases were authored by the same developer as the engine. Results demonstrate this fixture, not independent validation or production accuracy.","muted"));
      [...overview.querySelectorAll("tbody tr")].find(row=>row.firstChild.textContent==="MemoryMesh")?.classList.add("highlight-row");
      const groups=Object.keys(variants[0][1].category);
      breakdown.append(el("h2","Accuracy by category"),el("p","Inspect where each strategy succeeds or fails."),table(["Category",...variants.map(([key])=>names[key])],
        groups.map(group=>[human(group),...variants.map(([,m])=>metric(m.category[group]))])));
      const details=el("details",undefined,"graph-list");
      details.append(el("summary",data.failures.length+" prediction mismatches"),
        table(["Case","Variant","Prediction","Expected"],data.failures.map(r=>[
          r.case_id,names[r.variant],r.status+(r.value?" · "+r.value:""),r.gold.status+(r.gold.value?" · "+r.gold.value:"")
        ])));
      host.replaceChildren(overview,breakdown,details);
    } catch(error) {host.replaceChildren(el("p",error.message,"feedback"));}
  }
  const pages=new Set(["overview","workbench","ingest","ledger","evaluation"]);
  function route() {
    const hash=location.hash.slice(1);
    if(hash==="main") return;
    const page=pages.has(hash)?hash:"overview";
    document.body.dataset.view=page;
    document.querySelectorAll("[data-page]").forEach(section=>{section.hidden=section.id!==page;});
    document.querySelectorAll("nav a").forEach(link=>{
      if(link.hash==="#"+page) link.setAttribute("aria-current","page");
      else link.removeAttribute("aria-current");
    });
    if(page==="ledger") ledger($("#ledger-form").elements.term.value);
    if(page==="evaluation") evaluation();
    if(page==="workbench") onWorkbench();
    if(page==="overview") onOverview();
  }
  fill(ingest.elements.issuer,Object.entries(catalog().issuers).map(([key,name])=>[name,key]));
  showExample();
  $("#load-template").addEventListener("click",()=>showExample());
  $("#load-prose").addEventListener("click",()=>showExample(true));
  ingest.addEventListener("submit",preview);
  $("#ledger-form").addEventListener("submit",event=>{
    event.preventDefault();
    ledger(new FormData(event.currentTarget).get("term"));
  });
  addEventListener("hashchange",route);
  route();
}
