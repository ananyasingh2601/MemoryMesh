// The landing example uses the same query endpoint and evidence as the workbench.
export function setupOverview({$,el,api,title,human,clock,openContext}) {
  let role="Data Analyst", current=null, revision=0;
  const buttons=[...document.querySelectorAll("[data-overview-role]")];
  async function refreshExample() {
    const request=++revision;
    const input={employer:"Northstar Example Systems",cycle:"2027",role,
      branch:"CSE",batch:"2027",predicate:"min_cgpa",effective_at:"2026-12-04",
      known_at:"2026-12-04T23:59:59.999999+05:30"};
    current=null;
    $("#open-example").disabled=true;
    $("#overview-retry").hidden=true;
    $("#overview-error").textContent="";
    $("#overview-result").replaceChildren(el("p","Resolving this context…","muted"));
    buttons.forEach(button=>button.setAttribute("aria-pressed",String(button.dataset.overviewRole===role)));
    try {
      const result=await api("query",input);
      if(request!==revision) return;
      const host=$("#overview-result");
      const verdict=el("div",undefined,"preview-verdict");
      verdict.dataset.state=result.status;
      verdict.append(el("p",human(result.confidence),"preview-state"),el("h3",title(result)));
      const quotes=el("div",undefined,"preview-evidence");
      result.selected.forEach(claim=>quotes.append(el("span","Notice "+claim.ref,"source-label"),el("blockquote",claim.evidence.quote)));
      if(!result.selected.length) quotes.append(el("p",result.explanation,"muted"));
      host.replaceChildren(verdict,quotes,el("p","CSE · Cohort 2027 · Effective 4 Dec 2026","meta"),
        el("p","Known by "+clock(result.known_at),"meta"));
      current=input;
      $("#open-example").disabled=false;
    } catch(error) {
      if(request!==revision) return;
      $("#overview-result").replaceChildren(el("p","Example unavailable","muted"));
      $("#overview-error").textContent=error.message;
      $("#overview-retry").hidden=false;
    }
  }
  async function refreshInventory() {
    try {
      const records=await api("ledger");
      const count=el("div",undefined,"inventory-count");
      count.append(el("strong",String(records.length)+(records.length===200?"+":"")),el("span","source records in the ledger"));
      const list=el("div",undefined,"recent-records");
      records.slice(0,3).forEach(({source,claim})=>{
        const row=el("div",undefined,"recent-record");
        row.append(el("span",claim?"Notice "+claim.ref:"Quarantined","source-label"),
          el("span",claim?.employer||source.issuer_name));
        list.append(row);
      });
      if(!records.length) list.append(el("p","Ingest a fictional notice to start your ledger.","muted"));
      $("#overview-inventory").replaceChildren(count,el("p","Most recently learned","meta"),list);
    } catch(error) {
      $("#overview-inventory").replaceChildren(el("p","Ledger unavailable: "+error.message,"feedback"));
    }
  }
  buttons.forEach(button=>button.addEventListener("click",()=>{role=button.dataset.overviewRole;refreshExample();}));
  $("#overview-retry").addEventListener("click",refreshExample);
  $("#open-example").addEventListener("click",()=>{if(current) openContext(current);});
  return () => {refreshExample();refreshInventory();};
}
