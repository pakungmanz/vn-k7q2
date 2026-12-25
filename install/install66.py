# v66: ➕ Project ใหม่ จากในแอป + เลือกปฏิทินของแต่ละ project
#      หน้า Projects มีปุ่ม "➕ Project ใหม่" → ฟอร์ม ชื่อ / รายละเอียด / หมวด Roadmap / ปฏิทินที่ใช้ลงงาน
#      ทำอยู่ครบ MAX_ACTIVE แล้ว → project ใหม่ไปอยู่กลุ่ม ⏸ พัก (บอกในฟอร์มก่อนกด) · เลือกเก็บเป็นพักเองก็ได้
#      ปฏิทินของ project เก็บในชีท Roadmap คอลัมน์ 12 "ปฏิทิน" · ว่าง = ใช้ปฏิทินของหมวด Roadmap เหมือนเดิม
#      ✏️ แก้ไข project แก้ปฏิทินได้ด้วย (มีผลกับงานที่จดใหม่ งานเดิมอยู่ปฏิทินเดิม)
# รันในโฟลเดอร์ที่มี Code.v65.gs : python patch66.py  → ได้ Code.v66.gs
import json,re
def ck(t):
    u=t.encode('utf-16-le'); s=0
    for k in range(0,len(u),2): s=(s+int.from_bytes(u[k:k+2],'little'))%9973
    return (len(u)//2,s)
B=open('Code.v65.gs',encoding='utf8').read().replace('\r\n','\n')
assert ck(B)==(676114,9338),('base ไม่ใช่ v65',ck(B))
C=B[:B.find('\n/* APP_HTML')]+'\n'
H=json.loads(re.search(r'\nvar APP_HTML = (".*");\n',B).group(1))
MP4=re.search(r'\nvar CELEB_MP4 = "([^"]*)";',B).group(1)
def rep(s,o,n,cnt=1):
    assert s.count(o)==cnt,('ไม่เจอ/เจอซ้ำ',s.count(o),o[:70])
    return s.replace(o,n)
# ================= หลังบ้าน =================
C=rep(C,"var APP_VER = 'v65';","var APP_VER = 'v66';")
C=rep(C,"'Last progress', 'สร้างเมื่อ', 'Progress %'] },","'Last progress', 'สร้างเมื่อ', 'Progress %', 'ปฏิทิน'] },")
C=rep(C,"""      created: isDate(o.v[9]) ? o.v[9] : null };
    if (isParked(r)""","""      created: isDate(o.v[9]) ? o.v[9] : null, cal: String(o.v[11] == null ? '' : o.v[11]).trim() };
    if (isParked(r)""")
C=rep(C,"""/** ปฏิทินที่ใช้ลงงานย่อยของ roadmap นั้น (แท็บ "Roadmap หมวด" คอลัมน์ 6) */""","""/** v66: ปฏิทินของ project — ตั้งเองไว้ (Roadmap คอลัมน์ 12) ใช้อันนั้น ไม่งั้นตามหมวด roadmap */
function projectCalendar(p) {
  var c = p && p.cal ? calName66(p.cal) : '';
  return c || roadmapCalendar(p ? p.roadmap : '');
}
/** ชื่อปฏิทินที่อยู่ในแท็บ "ปฏิทิน" จริง (ไม่ตรง = '') */
function calName66(n) {
  var norm = function (x) { return String(x || '').toLowerCase().replace(/\\s+/g, ''); };
  var hit = calendarList().filter(function (c) { return norm(c.name) === norm(n); })[0];
  return hit ? hit.name : '';
}
/** ปฏิทินที่ใช้ลงงานย่อยของ roadmap นั้น (แท็บ "Roadmap หมวด" คอลัมน์ 6) */""")
for o in ["roadmapCalendar(pjOf.roadmap)","roadmapCalendar(pp.roadmap)","roadmapCalendar(pc.roadmap)"]:
    C=rep(C,o,'projectCalendar('+o[16:o.index('.')]+')')
C=rep(C,"roadmapCalendar(r.roadmap)","projectCalendar(r)",2)
assert C.count('roadmapCalendar(')==2,C.count('roadmapCalendar(')
# ส่งให้แอป: ปฏิทินของ project + รายชื่อปฏิทิน + ปฏิทินของแต่ละหมวด
C=rep(C,"""    return { id: r.id, no: actOrd.indexOf(String(r.id)) + 1, title: r.title, rm: rmName(r), status: st,""","""    return { id: r.id, no: actOrd.indexOf(String(r.id)) + 1, title: r.title, rm: rmName(r), status: st, cal: calName66(r.cal), calUse: projectCalendar(r), // v66""")
C=rep(C,"""return { name: String(rm.name).trim(), goal: g.length > 90 ? g.slice(0, 90) + '…' : g }; })
    .concat([{ name: 'อื่นๆ', goal: '' }]);""","""return { name: String(rm.name).trim(), goal: g.length > 90 ? g.slice(0, 90) + '…' : g, cal: roadmapCalendar(rm.name) }; })
    .concat([{ name: 'อื่นๆ', goal: '', cal: defaultCalendarName() }]);""")
C=rep(C,"""    tasksProject: tp.map(item), tasksOther: to.map(item), projects: projects, roadmaps: roadmaps,""","""    tasksProject: tp.map(item), tasksOther: to.map(item), projects: projects, roadmaps: roadmaps, cals: calendarList().map(function (c) { return c.name; }),""")
# action ใหม่ pnew + pedit แก้ปฏิทิน
C=rep(C,"""  } else if (action === 'start') {
    var p = projectById(a.id);""","""  } else if (action === 'pnew') { // v66: ➕ Project ใหม่จากแอป
    var pnt = String(a.title || '').trim().slice(0, 200);
    if (!pnt) { msg = 'ใส่ชื่อ project ก่อนครับ'; warn = true; }
    else {
      ensureTab('roadmap');
      var pnw = String(a.roadmap || '').trim(), pnr = roadmapList().filter(function (x) { return String(x.name).trim() === pnw && !isParked({ roadmap: x.name }); })[0];
      var pnc = calName66(a.cal), pnFull = activeProjects().length >= MAX_ACTIVE, pnSt = a.pause || pnFull ? ST_PAUSE : ST_ACTIVE, pnow = new Date();
      sheet('roadmap').appendRow([newId('R'), pnr ? pnr.name : '', pnt, String(a.detail || '').trim().slice(0, 5000), dmy(pnow) + ' ➕ สร้างในแอป', '', '', pnSt, pnow, pnow, '', pnc]);
      msg = '📁 สร้าง project: ' + pnt + ' · 📆 ' + projectCalendar({ cal: pnc, roadmap: pnr ? pnr.name : '' }) + (pnSt === ST_PAUSE ? (pnFull && !a.pause ? ' (ทำอยู่ครบ ' + MAX_ACTIVE + ' เลยอยู่กลุ่มพัก)' : ' (พักไว้ก่อน)') : '');
    }
  } else if (action === 'start') {
    var p = projectById(a.id);""")
C=rep(C,"""      if (wantRm && rmName({ roadmap: po.v[1] }) !== wantRm) psh.getRange(po.row, 2).setValue(prm ? prm.name : '');
      msg = '✏️ แก้แล้ว: ' + nt;""","""      if (wantRm && rmName({ roadmap: po.v[1] }) !== wantRm) psh.getRange(po.row, 2).setValue(prm ? prm.name : '');
      if (a.cal != null) { ensureTab('roadmap'); psh.getRange(po.row, 12).setValue(calName66(a.cal)); } // v66: '' = ตามหมวด
      msg = '✏️ แก้แล้ว: ' + nt;""")
# ================= หน้าแอป =================
# ปุ่ม ➕ บนหน้า Projects
H=rep(H,"""  var P = D.projects.filter(function (p) { return p.status !== 'i'; }), groups; // v54""","""  h += '<button class="pjnew" data-act="pnopen">➕ Project ใหม่</button>'; // v66
  var P = D.projects.filter(function (p) { return p.status !== 'i'; }), groups; // v54""")
H=rep(H,"""function viewIdeas() {""","""/* v66: ฟอร์ม ➕ Project ใหม่ + ตัวเลือกปฏิทิน */
function rmCal(rm) { var r = (D.roadmaps || []).filter(function (x) { return x.name === rm; })[0]; return r && r.cal ? r.cal : ''; }
function calSel(id, key, cur, rm) {
  var rc = rmCal(rm);
  return '<select id="' + id + '" ' + key + '="cal" style="height:44px;border:1px solid #C7D1E0;border-radius:10px;padding:0 12px;background:#fff;width:100%">' +
    '<option value=""' + (!cur ? ' selected' : '') + '>ตามหมวด Roadmap' + (rc ? ' (' + esc(rc) + ')' : '') + '</option>' +
    (D.cals || []).map(function (c) { return '<option value="' + esc(c) + '"' + (c === cur ? ' selected' : '') + '>📆 ' + esc(c) + '</option>'; }).join('') + '</select>';
}
function viewPNew() {
  var f = S.pn, full = D.projects.filter(function (p) { return p.status === 'a'; }).length >= D.max;
  var sel = 'height:44px;border:1px solid #C7D1E0;border-radius:10px;padding:0 12px;background:#fff;width:100%';
  return '<div class="sheet" data-act="pnclose"><div class="box" role="dialog" aria-label="Project ใหม่"><div class="blk"><h4>➕ Project ใหม่</h4>' +
    '<label for="pn-title">ชื่อ project</label><input id="pn-title" data-pn="title" autocomplete="off" placeholder="เช่น คอร์สออนไลน์แพนิค" value="' + esc(f.title) + '">' +
    '<label for="pn-detail">รายละเอียด (ไม่ใส่ก็ได้)</label><textarea id="pn-detail" data-pn="detail" style="min-height:90px" placeholder="เป้าหมาย / สิ่งที่อยากทำ">' + esc(f.detail) + '</textarea>' +
    '<label for="pn-rm">หมวด Roadmap</label><select id="pn-rm" data-pn="rm" style="' + sel + '">' +
    D.roadmaps.map(function (r) { return '<option' + (r.name === f.rm ? ' selected' : '') + '>' + esc(r.name) + '</option>'; }).join('') + '</select>' +
    '<label for="pn-cal">ปฏิทินที่ใช้ลงงานของ project นี้</label>' + calSel('pn-cal', 'data-pn', f.cal, f.rm) +
    '<div class="pnst" role="group" aria-label="สถานะเริ่มต้น"><button data-act="pnst" data-v="a" class="' + (!f.pause && !full ? 'on' : '') + '"' + (full ? ' disabled' : '') + '>▶️ เริ่มทำเลย</button><button data-act="pnst" data-v="p" class="' + (f.pause || full ? 'on' : '') + '">⏸ พักไว้ก่อน</button></div>' +
    (full ? '<div style="font-size:13px;color:var(--warn);line-height:1.5">ทำอยู่ครบ ' + D.max + ' อันแล้ว project ใหม่จะไปอยู่กลุ่ม ⏸ พัก ก่อน · พักหรือปิดอันไหน แล้วกด ▶️ เริ่มทำ ได้เลย</div>' : '') +
    '<div class="two"><button data-act="pnsave" style="border:0;background:var(--pj);color:#fff">สร้าง project</button><button data-act="pncancel" style="border:1px solid var(--line);background:#fff;color:var(--mute)">ยกเลิก</button></div></div></div></div>';
}
function viewIdeas() {""")
H=rep(H,"(S.sheet ? viewSheet() : '') +","(S.sheet ? viewSheet() : '') + (S.pn ? viewPNew() : '') +")
# click
H=rep(H,"""  if (act === 'pecancel') { S.pe = null; return render(); }""","""  if (act === 'pecancel') { S.pe = null; return render(); }
  if (act === 'pnopen') { S.pn = { title: '', detail: '', rm: 'อื่นๆ', cal: '', pause: false }; render(); setTimeout(function () { var t = $('pn-title'); if (t) t.focus(); }, 50); return; }
  if (act === 'pnclose') { if (ev.target !== el) return; S.pn = null; return render(); }
  if (act === 'pncancel') { S.pn = null; return render(); }
  if (act === 'pnst') { if (S.pn) S.pn.pause = v === 'p'; return render(); }
  if (act === 'pnsave') {
    var pn = S.pn; if (!pn) return;
    var pnt = String(pn.title || '').trim(); if (!pnt) { toast('ใส่ชื่อ project ก่อนครับ'); var tt1 = $('pn-title'); if (tt1) tt1.focus(); return; }
    var pnFull = D.projects.filter(function (p) { return p.status === 'a'; }).length >= D.max, pnSt = pn.pause || pnFull ? 'p' : 'a';
    S.pn = null; toast(pnSt === 'a' ? '📁 สร้าง project แล้ว' : '⏸ สร้างแล้ว อยู่กลุ่มพัก');
    return api('pnew', { title: pnt, detail: String(pn.detail || '').trim(), roadmap: pn.rm, cal: pn.cal, pause: !!pn.pause }, function () {
      D.projects.push({ id: 'tmp' + (++tmpN), no: 0, title: pnt, rm: pn.rm, status: pnSt, next: '', plan: '', pct: null, done: 0, ms: [], dn: [], log: [], detail: String(pn.detail || '').trim().slice(0, 300), dfull: '', tasks: [], cal: pn.cal, calUse: pn.cal || rmCal(pn.rm) });
    });
  }""")
# แก้ไข project: เพิ่มปฏิทิน
H=rep(H,"""S.pe = { title: px.title, detail: px.dfull || px.detail || '', rm: px.rm }; return render(); }""","""S.pe = { title: px.title, detail: px.dfull || px.detail || '', rm: px.rm, cal: px.cal || '' }; return render(); }""")
H=rep(H,"""      D.roadmaps.map(function (r) { return '<option' + (r.name === pe.rm ? ' selected' : '') + '>' + esc(r.name) + '</option>'; }).join('') + '</select>' +
      '<div class="two"><button data-act="pesave\"""","""      D.roadmaps.map(function (r) { return '<option' + (r.name === pe.rm ? ' selected' : '') + '>' + esc(r.name) + '</option>'; }).join('') + '</select>' +
      (p.status !== 'i' ? '<label for="pe-cal">ปฏิทินที่ใช้ลงงาน</label>' + calSel('pe-cal', 'data-pe', pe.cal, pe.rm) + '<div style="font-size:12px;color:var(--mute)">มีผลกับงานที่จดใหม่ · งานเดิมอยู่ปฏิทินเดิม</div>' : '') +
      '<div class="two"><button data-act="pesave\"""")
H=rep(H,"""    if (nt === py.title && nd === String(py.dfull || py.detail || '').trim() && ne.rm === py.rm) return render();
    toast('✏️ บันทึกแล้ว');
    return api('pedit', { id: id, title: nt, detail: nd, roadmap: ne.rm }, function () { py.title = nt; py.detail = nd.length > 300 ? nd.slice(0, 300) + '…' : nd; py.dfull = nd.length > 300 ? nd : ''; py.rm = ne.rm; });""","""    var ncal = String(ne.cal || '');
    if (nt === py.title && nd === String(py.dfull || py.detail || '').trim() && ne.rm === py.rm && ncal === String(py.cal || '')) return render();
    toast('✏️ บันทึกแล้ว');
    return api('pedit', { id: id, title: nt, detail: nd, roadmap: ne.rm, cal: py.status === 'i' ? undefined : ncal }, function () { py.title = nt; py.detail = nd.length > 300 ? nd.slice(0, 300) + '…' : nd; py.dfull = nd.length > 300 ? nd : ''; py.rm = ne.rm; if (py.status !== 'i') { py.cal = ncal; py.calUse = ncal || rmCal(ne.rm); } });""")
# การ์ด project บอกปฏิทิน
H=rep(H,"""esc(p.rm) + ' · ' + st + '</div>' +""","""esc(p.rm) + ' · ' + st + (p.status !== 'i' && p.calUse ? ' · 📆 ' + esc(p.calUse) : '') + '</div>' +""")
# input / change ของฟอร์มใหม่ (เปลี่ยนหมวด → ป้าย "ตามหมวด (…)" เปลี่ยนตาม)
H=rep(H,"""  var pek = el.getAttribute && el.getAttribute('data-pe'); if (pek && S.pe) S.pe[pek] = el.value;""","""  var pek = el.getAttribute && el.getAttribute('data-pe'); if (pek && S.pe) S.pe[pek] = el.value;
  var pnk = el.getAttribute && el.getAttribute('data-pn'); if (pnk && S.pn) S.pn[pnk] = el.value; // v66""")
H=rep(H,"""  var pek2 = el.getAttribute && el.getAttribute('data-pe'); if (pek2 && S.pe) { S.pe[pek2] = el.value; return; }""","""  var pek2 = el.getAttribute && el.getAttribute('data-pe'); if (pek2 && S.pe) { S.pe[pek2] = el.value; if (pek2 === 'rm') render(); return; }
  var pnk2 = el.getAttribute && el.getAttribute('data-pn'); if (pnk2 && S.pn) { S.pn[pnk2] = el.value; if (pnk2 === 'rm') render(); return; } // v66""")
# css
H=rep(H,"</style>",""".pjnew{width:100%;height:46px;border-radius:14px;border:1.5px dashed var(--pj);background:#fff;color:var(--pj);font-size:15px;font-weight:700;margin-bottom:12px}
.pnst{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:4px}.pnst button{height:42px;border-radius:12px;border:1px solid var(--line);background:#fff;color:var(--mute);font-weight:600;font-size:14px}.pnst button.on{border-color:var(--pj);background:var(--pj);color:#fff}.pnst button:disabled{opacity:.4}
</style>""")
C2=C.rstrip('\n')+'\n/* APP_HTML: generated from app.html */\nvar APP_HTML = '+json.dumps(H,ensure_ascii=False)+';\n'+'\n/* CELEB_MP4: generated from assets/celeb.mp4 */\nvar CELEB_MP4 = "'+MP4+'";\n'
import os,time
if os.path.exists('Code.v66.gs'): os.rename('Code.v66.gs','Code.v66.old-'+time.strftime('%Y%m%d-%H%M%S')+'.gs')  # กันทับร่าง v66 เดิมบนเครื่อง
open('Code.v66.gs','w',encoding='utf8',newline='\n').write(C2)
print('ok',ck(C2))
