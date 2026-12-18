const $=id=>document.getElementById(id);
let userId=1,currentDoc=null,canEdit=true,saveTimer=null;
async function api(path,opts={}){opts.headers={...(opts.headers||{}),'X-User-Id':String(userId)};if(opts.body&&!(opts.body instanceof FormData))opts.headers['Content-Type']='application/json';let r=await fetch(path,opts);let d=await r.json().catch(()=>({detail:'Unexpected server response'}));if(!r.ok)throw Error(d.detail||'Request failed');return d}
function toast(msg){$('toast').textContent=msg;$('toast').classList.add('show');setTimeout(()=>$('toast').classList.remove('show'),2400)}
function escapeHtml(s){return s.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
async function loadUsers(){let users=await fetch('/api/users').then(r=>r.json());$('userSelect').innerHTML=users.map(u=>`<option value="${u.id}">${escapeHtml(u.name)}</option>`).join('');$('userSelect').value=userId}
async function loadDocs(){try{let docs=await api('/api/docs');$('docCount').textContent=`${docs.length} document${docs.length===1?'':'s'}`;$('docList').innerHTML=docs.map(d=>`<div class="doc-card" data-id="${d.id}"><div class="doc-icon">▤</div><h3>${escapeHtml(d.title)}</h3><div class="doc-meta"><span>${d.access==='owner'?'Owned by you':`Shared by ${escapeHtml(d.owner_name)}`}</span><span class="pill">${d.access==='owner'?'Owner':'Shared'}</span></div></div>`).join('');$('empty').hidden=docs.length>0;$('docList').hidden=docs.length===0;document.querySelectorAll('.doc-card').forEach(el=>el.onclick=()=>openDoc(+el.dataset.id))}catch(e){toast(e.message)}}
async function createDoc(){try{let d=await api('/api/docs',{method:'POST',body:JSON.stringify({title:'Untitled document',content:''})});await loadDocs();openDoc(d.id)}catch(e){toast(e.message)}}
async function openDoc(id){try{let d=await api(`/api/docs/${id}`);currentDoc=id;canEdit=d.permission!=='viewer';$('docTitle').value=d.title;$('editor').innerHTML=d.content||'<p></p>';$('editor').contentEditable=canEdit;$('docTitle').disabled=!canEdit;$('saveDoc').hidden=!canEdit;$('shareOpen').hidden=d.access!=='owner';$('accessLabel').textContent=d.access==='owner'?'Owned by you':`Shared by ${d.owner_name} · ${d.permission}`;$('saveState').textContent='All changes saved';$('editorModal').hidden=false}catch(e){toast(e.message)}}
async function saveDoc(){if(!currentDoc||!canEdit)return;try{$('saveState').textContent='Saving…';await api(`/api/docs/${currentDoc}`,{method:'PUT',body:JSON.stringify({title:$('docTitle').value,content:$('editor').innerHTML})});$('saveState').textContent='All changes saved';await loadDocs()}catch(e){$('saveState').textContent='Save failed';toast(e.message)}}
function scheduleSave(){if(!canEdit)return;$('saveState').textContent='Unsaved changes';clearTimeout(saveTimer);saveTimer=setTimeout(saveDoc,900)}
document.querySelectorAll('[data-cmd]').forEach(b=>b.onclick=()=>{document.execCommand(b.dataset.cmd,false,null);$('editor').focus();scheduleSave()});
$('blockFormat').onchange=e=>{document.execCommand('formatBlock',false,e.target.value);$('editor').focus();scheduleSave()};
$('editor').oninput=scheduleSave;$('docTitle').oninput=scheduleSave;$('saveDoc').onclick=saveDoc;
$('newDoc').onclick=$('newDocTop').onclick=$('emptyCreate').onclick=createDoc;
$('closeEditor').onclick=async()=>{$('editorModal').hidden=true;currentDoc=null;await loadDocs()};
$('userSelect').onchange=async e=>{userId=+e.target.value;$('editorModal').hidden=true;currentDoc=null;await loadDocs()};
$('shareOpen').onclick=()=>{$('shareModal').hidden=false;$('shareMessage').textContent=''};
$('shareClose').onclick=()=>{$('shareModal').hidden=true};
$('shareSubmit').onclick=async()=>{try{let d=await api(`/api/docs/${currentDoc}/share`,{method:'POST',body:JSON.stringify({email:$('shareEmail').value,permission:$('sharePermission').value})});$('shareMessage').textContent=d.message;toast(d.message);$('shareEmail').value='';}catch(e){$('shareMessage').textContent=e.message}};
$('fileInput').onchange=async e=>{let f=e.target.files[0];if(!f)return;let fd=new FormData();fd.append('file',f);try{let d=await api('/api/upload',{method:'POST',body:fd});toast('File imported successfully');await loadDocs();openDoc(d.id)}catch(err){toast(err.message)}e.target.value=''};
loadUsers().then(loadDocs);
