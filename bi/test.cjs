const {test}=require("node:test");
const assert=require("node:assert/strict");
const {JSDOM}=require("jsdom");
const page=new JSDOM(require("node:fs").readFileSync("territory-ledger.html","utf8"),{runScripts:"dangerously"});
const el=id=>page.window.document.getElementById(id);
const set=(key,value)=>{el(key).value=value;el(key).onchange()};
test("published sales",()=>{
 assert.equal(el("sales").textContent,"$130.50");
 assert.equal(el("detail").rows.length,7);
 assert.equal(el("errors").textContent,"0");
});
test("West February drill and CSV",()=>{
 set("region","West");set("month","2025-02");
 assert.equal(el("paid").textContent,"$53.50");
 assert.equal(el("detail").rows.length,3);
 assert.equal(page.window.csv().split("\r\n").length,4);
 assert(!page.window.csv().includes("Pharmacy B"));
});
test("empty segment",()=>{
 set("month","2024-12");assert.equal(el("detail").rows.length,0);
 assert.match(el("notice").textContent,/No sales/);
});
test("offsetting errors",()=>{
 el("reset").click();set("scenario","offset");
 assert.equal(el("errors").textContent,"2");assert.equal(el("delta").textContent,"$0.00");
 assert.match(el("notice").textContent,/A, B/);
});
test("wrong recipient",()=>{
 set("scenario","identity");assert.equal(el("errors").textContent,"1");
 assert.equal(el("delta").textContent,"$0.00");
 assert.match(el("detail").textContent,/C1 → C2/);
});
test("reset preserves original data",()=>{
 el("reset").click();assert.equal(el("errors").textContent,"0");
 assert.equal(el("sales").textContent,"$130.50");
});
