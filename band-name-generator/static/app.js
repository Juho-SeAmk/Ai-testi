async function postGenerate(data){
  const res = await fetch('/generate', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(data)});
  return res.json();
}

function setMsg(text, timeout=2500){
  const el = document.getElementById('msg');
  el.textContent = text;
  if(timeout) setTimeout(()=>{ if(el.textContent===text) el.textContent = '' }, timeout);
}

function renderNames(names){
  const container = document.getElementById('names');
  if(!names || names.length===0){ container.innerHTML = '<p>No names returned.</p>'; return }
  const html = ['<h3>Names</h3>','<ol>'];
  names.forEach((n, i)=>{
    html.push(`<li class="name-item"><span class="name-text">${n}</span><span><button class="small-btn" data-name="${encodeURIComponent(n)}">Copy</button></span></li>`)
  })
  html.push('</ol>');
  container.innerHTML = html.join('\n');
}

function copyText(text){
  if(navigator.clipboard && navigator.clipboard.writeText){
    return navigator.clipboard.writeText(text);
  }
  // fallback
  const ta = document.createElement('textarea'); ta.value = text; document.body.appendChild(ta); ta.select(); document.execCommand('copy'); ta.remove();
  return Promise.resolve();
}

function downloadTxt(names){
  const blob = new Blob([names.join('\n')], {type:'text/plain;charset=utf-8'});
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a'); a.href = url; a.download = 'band-names.txt'; document.body.appendChild(a); a.click(); a.remove(); URL.revokeObjectURL(url);
}

// DOM handlers
const form = document.getElementById('form');
form.addEventListener('submit', async (e)=>{
  e.preventDefault();
  const genBtn = document.getElementById('generate');
  genBtn.disabled = true;
  setMsg('Generating...');
  const data = { theme: document.getElementById('theme').value, genre: document.getElementById('genre').value, count: parseInt(document.getElementById('count').value||'6') };
  try{
    const json = await postGenerate(data);
    if(json.error){ setMsg('Error: '+json.error); renderNames([]); }
    else{ renderNames(json.names); setMsg('Generated '+json.names.length+' names'); }
  }catch(err){ setMsg('Network error'); }
  genBtn.disabled = false;
});

// Delegate copy button clicks
document.addEventListener('click', (e)=>{
  if(e.target && e.target.matches('.small-btn')){
    const encoded = e.target.getAttribute('data-name');
    const name = decodeURIComponent(encoded);
    copyText(name).then(()=>{ setMsg('Copied: '+name); }).catch(()=>setMsg('Copy failed'));
  }
});

// Copy all
document.getElementById('copyAll').addEventListener('click', async ()=>{
  const items = Array.from(document.querySelectorAll('.name-text')).map(el=>el.textContent.trim());
  if(items.length===0){ setMsg('No names to copy'); return }
  try{ await copyText(items.join('\n')); setMsg('Copied all names'); }catch{ setMsg('Copy failed'); }
});

// Download
document.getElementById('download').addEventListener('click', ()=>{
  const items = Array.from(document.querySelectorAll('.name-text')).map(el=>el.textContent.trim());
  if(items.length===0){ setMsg('No names to download'); return }
  downloadTxt(items);
  setMsg('Download started');
});
