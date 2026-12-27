
const $=id=>document.getElementById(id);
function el(tag,txt){let e=document.createElement(tag);if(txt!==undefined)e.textContent=txt;return e}
function text(id,v){$(id).textContent=v}
async function request(path,data){let res=await fetch(path,{method:data===undefined?"GET":"POST",headers:data===undefined?{}:{"Content-Type":"application/json"},body:data===undefined?undefined:JSON.stringify(data)});let j=await res.json();if(!res.ok)throw Error(typeof j.detail==="string"?j.detail:JSON.stringify(j.detail));return j}
async function run(button,status,fn){let b=$(button);if(b.disabled)return;b.disabled=true;text(status,"Running…");$(status).className="status";try{await fn();text(status,"Completed")}catch(e){text(status,e.message);$(status).className="status err"}finally{b.disabled=false}}
function metric(id,items){let root=$(id);root.replaceChildren();for(let [name,v] of items){let box=el("div");box.className="metric";box.append(el("small",name),el("strong",v));root.append(box)}}
function tab(id,cols,rows){let t=el("table"),tr=el("tr");for(let x of cols)tr.append(el("th",x));t.append(tr);for(let r of rows){let line=el("tr");for(let x of r)line.append(el("td",String(x??"—")));t.append(line)}$(id).replaceChildren(t)}
function pct(v){return (v*100).toFixed(1)+"%"}
function image(id,base64){if(base64)$(id).src="data:image/png;base64,"+base64;else $(id).removeAttribute("src")}
function trace(id,items){let root=$(id);root.replaceChildren();items.forEach((v,i)=>{let item=el("div");item.className="trace-item";item.append(el("b",(i+1)+". "+v[0]),el("small",v[1]));root.append(item)});if(!items.length)root.append(el("small","No tools called."))}
function bars(id,rows,scale=1,fmt=pct){let root=$(id);root.replaceChildren();for(let [k,v] of rows){let row=el("div");row.className="bar-row";let track=el("div");track.className="bar-track";let fill=el("div");fill.className="bar-fill";fill.style.width=Math.max(0,Math.min(100,v/scale*100))+"%";track.append(fill);let val=el("span",fmt(v));val.className="value";row.append(el("span",k),track,val);root.append(row)}}
function verdict(id,s,good){text(id,s);$(id).className="verdict"+(good?"":" failed")}
function activate(id){document.querySelectorAll(".section").forEach(s=>s.classList.toggle("active",s.id===id));document.querySelectorAll("[data-target]").forEach(b=>b.setAttribute("aria-selected",String(b.dataset.target===id)));window.scrollTo(0,0)}
document.querySelectorAll("[data-target]").forEach(b=>b.onclick=()=>activate(b.dataset.target));document.querySelectorAll("[data-open]").forEach(b=>b.onclick=()=>activate(b.dataset.open));
request("/health").then(x=>text("health",x.status==="ok"?"API online":"API status unknown")).catch(()=>text("health","API unavailable"));
