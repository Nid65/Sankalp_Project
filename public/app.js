const $ = (id) => document.getElementById(id);
async function getJSON(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${r.status} ${r.statusText}`);
  return r.json();
}
async function load() {
  try {
    const h = await getJSON("/api/health");
    $("health").textContent = h.data_loaded ? "Data loaded" : "Data missing";
    $("health").className = "pill " + (h.data_loaded ? "ok" : "warn");
    const s = await getJSON("/api/summary");
    $("summary").innerHTML = [
      ["Claims rows", s.claims_rows], ["Stock rows", s.stock_rows],
      ["Primary sales rows", s.sales_rows], ["Data sources", Object.values(s.datasets).filter(x=>x.present).length + " / 7"]
    ].map(([k,v])=>`<article class="metric"><span>${k}</span><strong>${v}</strong></article>`).join("");
    const inv = await getJSON("/api/inventory/risks?limit=100");
    $("risks").innerHTML = inv.items.length ? inv.items.map(x=>`<tr>
      <td>${esc(x.sku)}</td><td>${esc(x.batch)}</td><td>${esc(x.cfa)}</td><td>${esc(x.quantity)}</td>
      <td>${x.days_to_expiry ?? "Unknown"}</td><td><span class="tag">${esc(x.risk)}</span></td>
      <td>${esc(x.evidence.file)} row ${esc(x.evidence.row)}</td></tr>`).join("") :
      `<tr><td colspan="7">No inventory rows available. Check that cnf_stock_snapshot.csv is in data/.</td></tr>`;
  } catch(e) { $("health").textContent = "API unavailable"; $("answer").textContent = e.message; }
}
function esc(v) { return String(v ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])); }
$("refresh").addEventListener("click", load);
$("ask-form").addEventListener("submit", async (e) => {
  e.preventDefault(); $("answer").textContent = "Working…";
  try {
    const r = await fetch("/api/ask", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({question:$("question").value})});
    const data = await r.json(); $("answer").textContent = data.answer || data.detail || "No answer";
  } catch(err) { $("answer").textContent = err.message; }
});
load();
