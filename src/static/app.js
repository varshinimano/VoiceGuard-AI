const $ = (id) => document.getElementById(id);
async function api(path, options={}) {
  const response = await fetch(path, {headers:{"Content-Type":"application/json"}, ...options});
  const data = await response.json();
  if (!response.ok) throw new Error(data.message || data.error || "Request failed");
  return data;
}
function esc(value){return String(value ?? "").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
async function refresh(){
  try{
    const [s,c] = await Promise.all([api("/api/stats"),api("/api/calls?limit=30")]);
    $("total").textContent=s.total_calls;$("flagged").textContent=s.flagged_calls;
    $("critical").textContent=s.critical_calls;$("average").textContent=s.average_safety_score+"%";
    $("history").innerHTML=c.length?c.map(x=>`<tr><td>${esc(x.call_id)}</td><td>${esc(x.agent_id)}</td><td><span class="pill ${x.status}">${x.status.toUpperCase()}</span></td><td class="risk-${x.risk_level}">${x.risk_level.toUpperCase()}</td><td>${x.safety_score}%</td><td>${x.findings.length}</td></tr>`).join(""):'<tr><td colspan="6">No audited calls yet.</td></tr>';
  }catch(e){$("message").textContent=e.message;}
}
$("auditBtn").addEventListener("click",async()=>{
  const payload={call_id:$("callid").value.trim(),agent_id:$("agent").value.trim(),transcript:$("transcript").value};
  $("message").textContent="Analyzing transcript...";
  try{
    const r=await api("/api/audit",{method:"POST",body:JSON.stringify(payload)});
    $("result").classList.remove("hidden");
    $("result").innerHTML=`<h3>Audit result · <span class="pill ${r.status}">${r.status.toUpperCase()}</span></h3><p>Safety score: <b>${r.safety_score}%</b> &nbsp; Risk: <b class="risk-${r.risk_level}">${r.risk_level.toUpperCase()}</b> &nbsp; Findings: <b>${r.findings.length}</b></p>`+
      (r.findings.length?r.findings.map(f=>`<div class="finding ${f.severity}"><b>${esc(f.policy_id)} · ${esc(f.policy_name)}</b> <span class="pill">${esc(f.severity)}</span><p>${esc(f.rationale)}</p>${f.matched_text?`<small>Matched: “${esc(f.matched_text)}”</small>`:""}</div>`).join(""):'<p>No configured policy violations detected.</p>');
    $("message").textContent="Audit completed and saved.";
    await refresh();
  }catch(e){$("message").textContent=e.message;}
});
$("refresh").addEventListener("click",refresh);
refresh();
