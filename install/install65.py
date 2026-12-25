# v65: 🔮 วางแผนการเงินล่วงหน้า — แท็บที่ 4 ในหน้าการเงิน (จด / สรุป / ทรัพย์สิน / วางแผน)
#      ทำนายเงินสด 12 เดือนข้างหน้า: รายรับคงที่ (เดือนที่รับน้อยสุด) − รายจ่ายประจำ − เงินกันออม/ลงทุน − จ่ายก้อน (+ โอนระหว่างบัญชี)
#      frame แรกขึ้น "รอด" / "ไม่รอด" → ดูกราฟ + ตาราง · แยกบัญชี ส่วนตัว/คลินิก/อสังหา/ทุกบัญชี
#      แก้ตัวเลขได้ 3 ทาง: ✏️ ช่อง · พิมพ์ · พูด (Haiku แปลงคำพูดเป็นการแก้) → คำนวณใหม่ทันทีในเครื่อง
#      คิดเลขด้วยโค้ดในแอป (ไม่ให้ AI คิดเลข) · หลังบ้านเก็บค่าที่แก้ในแท็บ "แผนการเงิน"
# รันในโฟลเดอร์ที่มี Code.v64.gs : python patch65.py  → ได้ Code.v65.gs
import json,re
def ck(t):
    u=t.encode('utf-16-le'); s=0
    for k in range(0,len(u),2): s=(s+int.from_bytes(u[k:k+2],'little'))%9973
    return (len(u)//2,s)
B=open('Code.v64.gs',encoding='utf8').read().replace('\r\n','\n')
assert ck(B)==(628721,1675),('base ไม่ใช่ v64',ck(B))
C=B[:B.find('\n/* APP_HTML')]+'\n'
H=json.loads(re.search(r'\nvar APP_HTML = (".*");\n',B).group(1))
MP4=re.search(r'\nvar CELEB_MP4 = "([^"]*)";',B).group(1)
def rep(s,o,n,cnt=1):
    assert s.count(o)==cnt,('ไม่เจอ/เจอซ้ำ',s.count(o),o[:70])
    return s.replace(o,n)
# ================= หลังบ้าน =================
C=rep(C,"var APP_VER = 'v64';","var APP_VER = 'v65';")
C=rep(C,"""  subs:     { name: 'ค่าบริการระบบ',""","""  plan:     { name: 'แผนการเงิน',     headers: ['บัญชี', 'เงินสดตั้งต้น', 'กองทุนสะสม', 'รายรับ/เดือน', 'รายจ่ายประจำ/เดือน', 'กันออม-ลงทุน/เดือน', 'จ่ายก้อน (JSON)', 'เปลี่ยนตั้งแต่ (JSON)', 'โอนออกทุกเดือน (JSON)', 'อัปเดตเมื่อ'] },
  subs:     { name: 'ค่าบริการระบบ',""")
C=rep(C,"kinds: ASSET_KINDS, pkinds: PROPERTY_KINDS };","kinds: ASSET_KINDS, pkinds: PROPERTY_KINDS, plan: planData() };")
C=rep(C,"""  } else if (action === 'subsave') {""","""  } else if (action === 'planset') { // v65
    var pls = planApply(a.acct, a.ops || []); msg = pls.length ? '🔮 ' + pls.join(' · ') : 'ไม่มีอะไรเปลี่ยน'; warn = !pls.length;
  } else if (action === 'plantext' || action === 'planvoice') {
    var ptx2 = String(a.text || '').trim();
    if (action === 'planvoice') {
      var plb = String(a.b64 || '');
      if (!plb || plb.length > 8000000) throw new Error('เสียงยาวเกินไป พูดสั้นลงหน่อยครับ');
      var plm = String(a.mime || 'audio/webm').split(';')[0], plx = /mp4|m4a|aac/.test(plm) ? 'm4a' : /ogg/.test(plm) ? 'ogg' : /wav/.test(plm) ? 'wav' : 'webm';
      var plh = groqStt(Utilities.newBlob(Utilities.base64Decode(plb), plm, 'plan.' + plx), 'plan ' + (a.sec || '?') + 's');
      if (!plh.ok) { msg = plh.error; warn = true; ptx2 = ''; } else { ptx2 = plh.text; heardTxt = plh.text; }
    }
    if (ptx2) { var pai = planAi(ptx2, a.acct, a.snap); msg = (action === 'planvoice' ? '🎤 ' + ptx2 + '\\n' : '') + pai.msg; warn = !pai.done; wask = pai.msg; }
  } else if (action === 'subsave') {""")
C=C.rstrip('\n')+r"""

/* =====================================================================
 *  v65: วางแผนการเงินล่วงหน้า (แท็บ "แผนการเงิน")
 *  แอปคิดเลขเองทั้งหมด (ไว + แม่น + ไม่เสียค่า AI) · หลังบ้านแค่เก็บค่าที่เจ้าของแก้ + ให้ AI แปลงคำพูดเป็นการแก้
 *  แถวละบัญชี (แถว "ทุกบัญชี" = ภาพรวม) · ช่องว่าง = ใช้ค่าที่แอปคำนวณจากที่จดไว้
 * ===================================================================== */
var PLAN_ALL = 'ทุกบัญชี';
var PLAN_F = ['cash0', 'fund0', 'inc', 'exp', 'save'];
var PLAN_FN = { cash0: 'เงินสดตั้งต้น', fund0: 'กองทุนสะสม', inc: 'รายรับ/เดือน', exp: 'รายจ่ายประจำ/เดือน', save: 'กันออม/ลงทุน/เดือน' };
var _plan65 = false;
function ensurePlan() { if (_plan65) return; _plan65 = true; ensureFinance(); ensureTab('plan'); }
function planNum(x) { if (x === '' || x == null) return null; var n = Number(String(x).replace(/[,\s฿]/g, '')); return isFinite(n) ? Math.round(n * 100) / 100 : undefined; }
function planYm(x) {
  var m = String(x || '').match(/^(\d{4})-(\d{1,2})/); if (!m) return '';
  var y = +m[1], mo = +m[2]; if (y > 2400) y -= 543; if (mo < 1 || mo > 12) return '';
  return y + '-' + (mo < 10 ? '0' : '') + mo;
}
function planAcct(x) {
  x = String(x == null ? '' : x).trim().replace(/^บช\.?\s*|^บัญชี\s*/, '');
  if (!x || x === PLAN_ALL || x === 'ทั้งหมด' || x === 'รวม') return '';
  var ns = accounts().map(function (a) { return a.name; });
  if (ns.indexOf(x) >= 0) return x;
  var hit = ns.filter(function (n) { return n.indexOf(x) >= 0 || x.indexOf(n) >= 0; });
  return hit.length === 1 ? hit[0] : null;
}
function planRows() {
  ensurePlan();
  var out = {}, js = function (x) { try { var j = JSON.parse(String(x || '') || '[]'); return Array.isArray(j) ? j : []; } catch (e) { return []; } };
  readRows('plan').forEach(function (o) {
    var ac = String(o.v[0] || '').trim(); if (!ac) return;
    var r = { row: o.row, lump: js(o.v[6]), ch: js(o.v[7]), tr: js(o.v[8]) };
    PLAN_F.forEach(function (k, i) { var n = planNum(o.v[i + 1]); r[k] = n === undefined ? null : n; });
    out[ac] = r;
  });
  return out;
}
function planData() {
  try { var r = planRows(), o = {}; Object.keys(r).forEach(function (k) { var x = r[k]; delete x.row; o[k === PLAN_ALL ? '' : k] = x; }); return { acc: o, fx: Number(prop('PLAN_FX')) || 35 }; }
  catch (e) { log('plan', '', '', e.stack || e); return { acc: {}, fx: 35 }; }
}
/** ops = [{t:'set',k,v} | {t:'ch+',k,v,from} | {t:'ch-',i} | {t:'lump+',n,amt,ym} | {t:'lump-',i} | {t:'tr+',to,amt} | {t:'tr-',i} | {t:'reset'}] · คืนข้อความสิ่งที่เปลี่ยน */
function planApply(acct, ops) {
  var ac = planAcct(acct); if (ac === null) return [];
  var key = ac || PLAN_ALL, rows = planRows(), cur = rows[key] || { cash0: null, fund0: null, inc: null, exp: null, save: null, lump: [], ch: [], tr: [] }, done = [];
  var lab = ac ? 'บช.' + ac + ' ' : '';
  (ops || []).forEach(function (op) {
    if (!op) return;
    var t = String(op.t || ''), k = String(op.k || '');
    if (t === 'set' && PLAN_F.indexOf(k) >= 0) {
      var v = op.v === null || op.v === '' || op.v === 'auto' ? null : planNum(op.v); if (v === undefined) return;
      cur[k] = v; done.push(lab + PLAN_FN[k] + (v == null ? ' ใช้ค่าอัตโนมัติ' : ' = ' + money(v)));
    } else if (t === 'ch+' && /^(inc|exp|save)$/.test(k)) {
      var cv = planNum(op.v), fm = planYm(op.from); if (cv == null || !fm) return;
      cur.ch = cur.ch.filter(function (c) { return !(c.k === k && c.from === fm); }).concat([{ k: k, v: cv, from: fm }]);
      done.push(lab + PLAN_FN[k] + ' ตั้งแต่ ' + fm + ' = ' + money(cv));
    } else if (t === 'lump+') {
      var la = planNum(op.amt), ly = planYm(op.ym), ln = String(op.n || '').trim().slice(0, 60) || 'จ่ายก้อน'; if (!la || !ly) return;
      cur.lump.push({ n: ln, amt: la, ym: ly }); done.push(lab + (la < 0 ? 'รับก้อน ' : 'จ่ายก้อน ') + ln + ' ' + money(Math.abs(la)) + ' (' + ly + ')');
    } else if (t === 'tr+' && ac) {
      var to = planAcct(op.to), ta = planNum(op.amt); if (!to || to === ac || !ta) return;
      cur.tr = cur.tr.filter(function (x) { return x.to !== to; }).concat(ta > 0 ? [{ to: to, amt: ta }] : []);
      done.push('🔄 โอน บช.' + ac + ' → บช.' + to + ' เดือนละ ' + money(ta));
    } else if (/^(ch|lump|tr)-$/.test(t)) {
      var L = cur[t.slice(0, -1)], i = Math.round(Number(op.i)); if (!L || !(i >= 0 && i < L.length)) return;
      var gone = L.splice(i, 1)[0]; done.push(lab + 'ลบ ' + (gone.n || PLAN_FN[gone.k] || ('โอนไป ' + gone.to)));
    } else if (t === 'reset') {
      PLAN_F.forEach(function (f) { cur[f] = null; }); cur.lump = []; cur.ch = [];
      done.push(lab + 'กลับไปใช้ค่าอัตโนมัติทั้งหมด');
    }
  });
  if (!done.length) return done;
  var val = [key].concat(PLAN_F.map(function (f) { return cur[f] == null ? '' : cur[f]; })).concat([JSON.stringify(cur.lump), JSON.stringify(cur.ch), JSON.stringify(cur.tr), new Date()]);
  if (cur.row) sheet('plan').getRange(cur.row, 1, 1, val.length).setValues([val]); else sheet('plan').appendRow(val);
  return done;
}
function planSystem(acct, snap) {
  var now = new Date(), first = ymAdd(fmt(now, 'yyyy-MM'), 1), last = ymAdd(first, 11);
  return 'คุณช่วยแก้ตัวเลขในแผนการเงินล่วงหน้า 12 เดือนของเจ้าของ (หน่วยบาท) ตามข้อความที่เจ้าของพิมพ์หรือพูด\n' +
    'บัญชีที่มี: ' + accounts().map(function (a) { return a.name; }).join(', ') + ' · "' + PLAN_ALL + '" = ภาพรวม\n' +
    'บัญชีที่เปิดดูอยู่: ' + (acct || PLAN_ALL) + ' (ใช้บัญชีนี้ถ้าข้อความไม่ได้บอกบัญชี)\n' +
    'วันนี้ ' + ymd(now) + ' · แผนเริ่ม ' + first + ' ถึง ' + last + ' (ym เป็น ค.ศ. เสมอ)\n' +
    'ค่าปัจจุบันบนจอ: ' + JSON.stringify(snap || {}).slice(0, 4000) + '\n' +
    'ช่อง k: cash0 = เงินสดที่มีตอนนี้ · fund0 = เงินกองทุน/เงินออมที่สะสมไว้แล้ว · inc = รายรับคงที่ต่อเดือน (เช่น เงินเดือน ค่าเช่าที่ได้รับ) · exp = รายจ่ายประจำต่อเดือน (ค่างวด ค่าเช่าที่จ่าย ค่าบริการ ค่าใช้จ่ายบ้าน) · save = เงินที่กันไปออม/ลงทุนทุกเดือน\n' +
    'ตอบเป็น JSON อย่างเดียว: {"ops":[...],"reply":"สรุปสั้นๆ ว่าแก้อะไร หรือถามกลับถ้าไม่ชัด"}\n' +
    'op ที่ใช้ได้ (ทุก op ใส่ "acct" เสมอ):\n' +
    '{"t":"set","acct":"ส่วนตัว","k":"inc","v":80000}  ตั้งค่าทั้งปี (v:null = กลับไปใช้ค่าที่ระบบคำนวณจากที่จดไว้)\n' +
    '{"t":"ch+","acct":"ส่วนตัว","k":"inc","v":80000,"from":"YYYY-MM"}  เปลี่ยนตั้งแต่เดือนนั้นเป็นต้นไป (k ได้แค่ inc/exp/save)\n' +
    '{"t":"lump+","acct":"ส่วนตัว","n":"ภาษี","amt":30000,"ym":"YYYY-MM"}  จ่ายก้อนครั้งเดียว · รับเงินก้อน (โบนัส ขายของ) ให้ amt ติดลบ\n' +
    '{"t":"tr+","acct":"บัญชีต้นทาง","to":"บัญชีปลายทาง","amt":8400}  โอนทุกเดือนระหว่างบัญชี (amt 0 = เลิกโอน)\n' +
    '{"t":"lump-"|"ch-"|"tr-","acct":"...","i":0}  ลบรายการเดิมตามลำดับในค่าปัจจุบัน · {"t":"reset","acct":"..."} กลับไปค่าอัตโนมัติทั้งหมดของบัญชีนั้น\n' +
    'กฎ: "2 หมื่น"=20000 "1.5 แสน"=150000 "ล้านนึง"=1000000 · เดือนไม่บอกปี = เดือนนั้นที่อยู่ในช่วงแผน · "เพิ่ม/ลด X" ให้คิดจากค่าปัจจุบันแล้วใส่ค่าใหม่ใน v · ' +
    'บอกหลายเรื่องในข้อความเดียวได้หลาย op · ไม่ชัดว่าหมายถึงช่องไหนหรือตัวเลขเท่าไหร่ → ops ว่าง แล้วถามใน reply · ห้ามเดาตัวเลขเอง';
}
function planAi(text, acct, snap) {
  var ac = planAcct(acct); if (ac === null) ac = '';
  var raw = '', j = null;
  try { raw = callClaude(planSystem(ac, snap), [{ type: 'text', text: 'ข้อความเจ้าของ:\n' + text }], 900, null, 'medium'); j = extractJson(raw); }
  catch (e) { log('plan', text, raw, e.stack || e); return { done: false, msg: 'วีอ่านไม่สำเร็จ ลองพิมพ์ใหม่อีกครั้งครับ' }; }
  log('plan', text, raw, '');
  if (!j) return { done: false, msg: 'วีไม่แน่ใจว่าจะแก้ตัวไหน ลองบอกเป็นตัวเลขชัดๆ ครับ เช่น "รายรับเดือนละ 80,000"' };
  var by = {}, order = [];
  (j.ops || []).forEach(function (op) { var a = op && op.acct != null ? planAcct(op.acct) : ac; if (a === null) return; if (!(a in by)) { by[a] = []; order.push(a); } by[a].push(op); });
  var done = []; order.forEach(function (a) { done = done.concat(planApply(a, by[a])); });
  var reply = String(j.reply || '').trim();
  return { done: done.length > 0, msg: done.length ? '🔮 ' + done.join(' · ') : (reply || 'ไม่มีอะไรเปลี่ยนครับ') };
}
"""
# ================= แอป =================
# ---------- CSS ----------
H=rep(H,".chips{display:flex;flex-wrap:wrap;gap:8px;padding:12px 16px}",""".chips{display:flex;flex-wrap:wrap;gap:8px;padding:12px 16px}
/* v65: วางแผนการเงิน */
.plr{display:flex;align-items:center;gap:10px;padding:10px 14px;border-bottom:1px solid var(--soft)}.plr:last-child{border-bottom:0}
.plr .l{flex:1;min-width:0}.plr .l b{display:block;font-size:15px;font-weight:600}.plr .l small{display:block;font-size:12px;color:var(--mute);line-height:1.45}
.plr .l small.me{color:var(--fin);font-weight:600}
.plr .v{font-weight:700;font-size:16px;white-space:nowrap}
.plr .e{width:36px;height:36px;border-radius:18px;border:1px solid var(--line);background:#fff;font-size:14px;flex:none;padding:0}
.plin{color:var(--inc)}.plex{color:var(--exp)}.plfd{color:#6B4FBB}.plbad{color:#B42318}
.plf{display:flex;flex-direction:column;gap:8px;padding:10px 14px 12px;background:#FFF9F0;border-bottom:1px solid var(--soft)}
.plf input,.plf select{height:44px;border:1px solid #C7D1E0;border-radius:10px;padding:0 12px;background:#fff;min-width:0;font-size:16px}
.plf .bt{display:flex;gap:6px}.plf .bt button{flex:1;height:42px;border-radius:10px;border:1px solid var(--line);background:#fff;font-weight:600;font-size:14px}
.plf .bt button.p{background:var(--fin);border-color:var(--fin);color:#fff}
.plli{display:flex;align-items:center;gap:8px;font-size:14px;padding:4px 0}.plli span{flex:1;min-width:0}.plli small{color:var(--mute)}
.plli button{width:32px;height:32px;border-radius:16px;border:1px solid var(--line);background:#fff;color:var(--mute);flex:none;padding:0}
.plchk{display:flex;flex-direction:row;flex-wrap:wrap;gap:6px;padding:10px 14px}
.plchk span{font-size:12px;padding:4px 10px;border-radius:12px;background:#E7F4EC;color:var(--inc);font-weight:600}.plchk span.no{background:#FFF1E0;color:var(--exp)}
.plgo{width:100%;min-height:58px;border:0;border-radius:16px;background:var(--fin);color:#fff;font-size:17px;font-weight:700;box-shadow:0 4px 12px rgba(160,86,10,.28);display:flex;align-items:center;justify-content:center;gap:8px}
.plnote{font-size:13px;line-height:1.55;background:#FFF8EC;border-radius:12px;padding:10px 12px;color:var(--fin-ink);display:flex;gap:8px;align-items:flex-start}
.plnote button{margin-left:auto;border:0;background:none;color:var(--mute);font-size:16px;padding:0 2px}
.plst{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}
.plst div{background:var(--bg);border-radius:12px;padding:8px 4px;text-align:center}.plst small{display:block;font-size:11px;color:var(--mute)}.plst b{font-size:15px}
.plbdg{display:inline-flex;align-items:center;height:26px;padding:0 10px;border-radius:13px;font-size:13px;font-weight:800;color:#fff}
.plbdg.ok{background:#2E7D5B}.plbdg.no{background:#B42318}
.ghd .plbdg{color:#fff;font-size:13px}
.pltbl{font-size:13px}.pltbl .tr{display:grid;grid-template-columns:62px 1fr 1fr 1fr;gap:4px;padding:7px 14px;border-bottom:1px solid var(--soft);text-align:right}
.pltbl .tr:last-child{border-bottom:0}.pltbl .tr>div:first-child{text-align:left;font-weight:600}.pltbl .th{color:var(--mute);font-size:11px}
.pltbl .tr small{display:block;font-size:10.5px;color:var(--mute);font-weight:400;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pllg{display:flex;flex-wrap:wrap;gap:12px;font-size:12px;padding:0 14px 10px;color:var(--mute)}.pllg i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:4px;vertical-align:-1px}
.plac{border-radius:14px;background:#fff;overflow:hidden;border:0;padding:0;text-align:left;width:100%;font:inherit;color:inherit}
.plac .hd{display:flex;justify-content:space-between;align-items:center;padding:8px 14px}
.plac .bd{display:flex;gap:8px;align-items:center;padding:8px 14px 4px}
.plsw{display:flex;align-items:center;gap:10px;background:#fff;border-radius:12px;padding:10px 14px;border:0;width:100%;font:inherit;font-size:14px;text-align:left;color:inherit}
.plsw i{width:44px;height:26px;border-radius:13px;background:#C5CCD8;position:relative;flex:none;transition:background .2s}
.plsw i::after{content:'';position:absolute;left:3px;top:3px;width:20px;height:20px;border-radius:10px;background:#fff;transition:left .2s}
.plsw.on i{background:var(--inc)}.plsw.on i::after{left:21px}
.plfr{position:fixed;inset:0;background:rgba(20,27,43,.45);z-index:6;display:flex;align-items:center;justify-content:center;padding:18px}
.plfr .bx{background:#fff;border-radius:22px;width:100%;max-width:420px;padding:22px 18px 18px;display:flex;flex-direction:column;align-items:center;gap:12px;text-align:center;max-height:92%;overflow:auto}
.plbig{width:148px;height:148px;border-radius:74px;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff;flex:none;animation:plpop .5s cubic-bezier(.3,1.6,.5,1)}
.plbig.ok{background:radial-gradient(circle at 35% 30%,#5FC48A,#2E7D5B);box-shadow:0 0 0 8px #DDF2E5}
.plbig.no{background:radial-gradient(circle at 35% 30%,#F07A6E,#B42318);box-shadow:0 0 0 8px #FBE1DE}
.plbig img{width:68px;height:68px;margin-top:-6px}.plbig b{font-size:34px;line-height:1.1;font-weight:800}
@keyframes plpop{0%{transform:scale(.3) rotate(-10deg);opacity:0}100%{transform:none;opacity:1}}
@media (prefers-reduced-motion:reduce){.plbig{animation:none}}
.plfr .two{display:flex;gap:8px;width:100%}.plfr .two button{flex:1;height:48px;border-radius:12px;border:1px solid var(--line);background:#fff;font-weight:700;font-size:15px}
.plfr .two button.p{background:var(--fin);border-color:var(--fin);color:#fff}""")
# ---------- แท็บ + ไอคอน ----------
H=rep(H,"""  asset: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/></svg>'
};""","""  asset: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/></svg>',
  plan: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 6-7"/><path d="M16 7h4v4"/></svg>'
};""")
H=rep(H,"""[['add', 'จด'], ['sum', 'สรุป'], ['asset', 'ทรัพย์สิน']].map(function (x) {""","""[['add', 'จด'], ['sum', 'สรุป'], ['asset', 'ทรัพย์สิน'], ['plan', 'วางแผน']].map(function (x) {""")
H=rep(H,"""else if (S.mtab === 'asset') h += moneyAssets(); else if (S.mtab === 'sub')""","""else if (S.mtab === 'asset') h += moneyAssets(); else if (S.mtab === 'plan') h += moneyPlan(); else if (S.mtab === 'sub')""")
H=rep(H,"""(S.vsheet ? viewVoice() : '')""","""(S.vsheet ? viewVoice() : '') + (S.pfr != null && S.tab === 'money' && S.mtab === 'plan' ? viewPlanFr() : '')""")
# ปุ่มไมค์ใหญ่: หน้าวางแผน = พูดแก้แผน
H=rep(H,"""    if (S.tab === 'work') { S.wpend = (S.wpend || 0) + 1; S.wask = ''; render(); return api('p4pvoice', { b64: String(fr.result).split(',')[1], mime: type, sec: sec, date: S.wdate || todayStr() }); }""",
"""    if (S.tab === 'work') { S.wpend = (S.wpend || 0) + 1; S.wask = ''; render(); return api('p4pvoice', { b64: String(fr.result).split(',')[1], mime: type, sec: sec, date: S.wdate || todayStr() }); }
    if (S.tab === 'money' && S.mtab === 'plan') { S.pbusy = (S.pbusy || 0) + 1; render(); return api('planvoice', { b64: String(fr.result).split(',')[1], mime: type, sec: sec, acct: S.acct, snap: plSnap() }); }""")
H=rep(H,"""  if (kind === 'vtext' && S.tab === 'work') { var wv = f.text.value.trim(); if (!wv) return; S.vsheet = false; return wkSend(wv); }""",
"""  if (kind === 'vtext' && S.tab === 'work') { var wv = f.text.value.trim(); if (!wv) return; S.vsheet = false; return wkSend(wv); }
  if (kind === 'vtext' && S.tab === 'money' && S.mtab === 'plan') { var pvv = f.text.value.trim(); if (!pvv) return; S.vsheet = false; return plSend(pvv); }
  if (/^pl(set|lump|tr|text)$/.test(kind)) return plForm(kind, f);""")
# ผลลัพธ์จากหลังบ้าน → โน้ตแมว + คำนวณใหม่
H=rep(H,"""    if (job.action === 'p4p' || job.action === 'p4pvoice') {""","""    if (/^plan(text|voice)$/.test(job.action)) { S.pbusy = Math.max(0, (S.pbusy || 0) - 1); S.pnote = res ? res.wask || res.msg || '' : '⚠️ ' + ((err && err.message) || err) + ' — ยังไม่ได้แก้'; if (res && !res.warn) S.pcmp = plKey(); }
    if (job.action === 'p4p' || job.action === 'p4pvoice') {""")
H=rep(H,"""  if (/^sub(open|edit|new|cancel|go|check|paid|del)$/.test(act)) return sbAct(act, id);""","""  if (/^sub(open|edit|new|cancel|go|check|paid|del)$/.test(act)) return sbAct(act, id);
  if (/^pl[a-z]+$/.test(act)) return plAct(act, id, v);""")
H=rep(H,"""  if (act === 'acct') { S.acct = v; S.arm = null;""","""  if (act === 'acct') { S.acct = v; S.arm = null; S.ped = null; S.pexp = null;""")
H=rep(H,"""  if (act === 'mtab') { S.mtab = v; S.arm = null; S.rce = null;""","""  if (act === 'mtab') { S.mtab = v; S.arm = null; S.rce = null; S.ped = null; S.pexp = null;""")
# ---------- หน้าวางแผน ----------
H=rep(H,"""/* บ้าน: เติมสีจากล่างขึ้นบนตาม % equity */""",r"""/* v65: 🔮 วางแผนการเงินล่วงหน้า — คิดเลขในเครื่องทั้งหมด (ไว ไม่เสียค่า AI) · หลังบ้านเก็บแค่ค่าที่แก้ (แท็บ "แผนการเงิน")
 * รายรับ = เดือนที่รับน้อยสุดใน 6 เดือนที่ผ่านมา (ไม่นับเดือนนี้/เดือนที่ไม่ได้จดรายรับ) · ถ้าจดไม่ถึง 2 เดือน ใช้ 🔁 รายรับประจำ
 * รายจ่ายประจำ = 🔁 รายจ่ายประจำ (ไม่รวมหมวดออม/ลงทุน) + ค่างวดหนี้ที่ยังไม่ได้ตั้ง 🔁 + 🔌 ค่าบริการรายเดือน (ตัวที่ชื่อซ้ำกับ 🔁 ไม่นับซ้ำ)
 * 🔌 รายปี = จ่ายก้อนตามเดือนต่ออายุ · รอด = เงินสดคงเหลือไม่ติดลบเลยทั้ง 12 เดือน */
var PL_F = ['cash0', 'fund0', 'inc', 'exp', 'save'];
var PL_FN = { cash0: 'เงินสดตั้งต้น', fund0: 'กองทุน/เงินออมสะสม', inc: 'รายรับคงที่/เดือน', exp: 'รายจ่ายประจำ/เดือน', save: 'กันออม/ลงทุน/เดือน' };
var PL_IC = { cash0: '💵', fund0: '🏦', inc: '⬇️', exp: '⬆️', save: '🐷' };
var PL_SAVE = /ออม|ลงทุน|กองทุน|SSF|RMF|ESG|หุ้น|ทองคำ|ฝากประจำ|สะสม/i;
function plD() { return (D && D.plan) || { acc: {}, fx: 35 }; }
function plO(ac) { var o = plD().acc[ac || ''] || {}; return { cash0: o.cash0, fund0: o.fund0, inc: o.inc, exp: o.exp, save: o.save, lump: o.lump || [], ch: o.ch || [], tr: o.tr || [] }; }
function plMonths() { var d = new Date(), o = []; for (var i = 1; i <= 12; i++) { var x = new Date(d.getFullYear(), d.getMonth() + i, 1); o.push(x.getFullYear() + '-' + ('0' + (x.getMonth() + 1)).slice(-2)); } return o; }
function plMi(ym) { return +ym.slice(0, 4) * 12 + (+ym.slice(5, 7)); }
function plSubAc(o) { var a = o.acct || (o.sys === 'ส่วนตัว' ? 'ส่วนตัว' : 'คลินิก'); return accNames().indexOf(a) >= 0 ? a : ACCT0; }
function plSame(a, b) { var f = function (x) { return String(x || '').toLowerCase().replace(/\s|ค่า/g, ''); }; a = f(a); b = f(b); return a.length > 1 && b.length > 1 && (a.indexOf(b) >= 0 || b.indexOf(a) >= 0); }
function plSum(L, k) { return L.reduce(function (s, x) { return s + (+x[k] || 0); }, 0); }
/** ตัวเลขอัตโนมัติจากที่จดไว้ ของบัญชีเดียว */
function plAuto(ac) {
  var rc = (D.recur || []).filter(function (r) { return (r.a || ACCT0) === ac; });
  var rInc = rc.filter(function (r) { return r.t === 'i'; }), rSave = rc.filter(function (r) { return r.t === 'e' && PL_SAVE.test((r.cat || '') + ' ' + r.item); });
  var rExp = rc.filter(function (r) { return r.t === 'e' && rSave.indexOf(r) < 0; });
  var as = (D.assets || []).filter(function (a) { return a.acct === ac; });
  var cash = as.filter(function (a) { return a.kind === 'เงินฝาก'; }), fund = as.filter(function (a) { return a.kind === 'ลงทุน'; });
  var debts = as.filter(function (a) { return a.debt > 0 && a.inst > 0; });
  var loans = debts.filter(function (a) { return !rExp.some(function (r) { return /ผ่อน|งวด|สินเชื่อ/.test((r.cat || '') + ' ' + r.item) || plSame(r.item, a.name); }); });
  var fx = plD().fx || 35, subM = [], subY = [];
  (D.subs || []).forEach(function (o) {
    if (!o.price || plSubAc(o) !== ac || !/รายเดือน|รายปี|พื้นที่|โควต้า/.test(o.kind)) return;
    if (rc.some(function (r) { return plSame(r.item, o.name); })) return;
    var cyc = o.cycle || (/ปี/.test(o.kind) ? 12 : 1), thb = o.price * (o.cur === 'USD' ? fx : 1);
    if (cyc >= 12 && o.date) subY.push({ n: '🔌 ' + o.name, amt: Math.round(thb), ym: o.date.slice(0, 7), cyc: cyc, auto: true }); else subM.push({ n: o.name, amt: thb / cyc });
  });
  var ms = lastMonths(7).slice(0, 6), got = ms.map(function (m) { return { m: m, v: sumBy(m, 'i', ac) }; }).filter(function (x) { return x.v > 0; }), inc, incSrc;
  if (got.length >= 2) { var lo = got.reduce(function (a, x) { return x.v < a.v ? x : a; }); inc = lo.v; incSrc = 'เดือนที่รับน้อยสุด ' + ymLabel(lo.m) + ' (ดูย้อน ' + got.length + ' เดือน)'; }
  else if (rInc.length) { inc = plSum(rInc, 'amt'); incSrc = '🔁 รายรับประจำ ' + rInc.length + ' รายการ'; }
  else if (got.length) { inc = got[0].v; incSrc = 'จดรายรับไว้เดือนเดียว (' + ymLabel(got[0].m) + ')'; }
  else { inc = 0; incSrc = 'ยังไม่มีรายรับที่จดไว้ · แตะ ✏️ ใส่เอง'; }
  var eL = plSum(rExp, 'amt'), eA = plSum(loans, 'inst'), eS = plSum(subM, 'amt'), ep = [];
  if (rExp.length) ep.push('🔁 ประจำ ' + baht(eL)); if (loans.length) ep.push('ค่างวด ' + baht(eA)); if (subM.length) ep.push('🔌 ' + baht(eS));
  return { cash0: plSum(cash, 'value'), fund0: plSum(fund, 'value'), inc: inc, exp: Math.round(eL + eA + eS), save: plSum(rSave, 'amt'), yl: subY,
    src: { cash0: cash.length ? 'เงินฝากใน 🏠 ทรัพย์สิน ' + cash.length + ' รายการ' : 'ยังไม่มีเงินฝากใน 🏠 ทรัพย์สิน · แตะ ✏️ ใส่เอง', fund0: fund.length ? 'ทรัพย์สินชนิด "ลงทุน" ' + fund.length + ' รายการ' : 'ยังไม่มีทรัพย์สินชนิด "ลงทุน" · แตะ ✏️ ใส่เอง',
      inc: incSrc, exp: ep.join(' · ') || 'ยังไม่มีรายจ่ายประจำ · ติ๊ก 🔁 ตอนจด หรือแตะ ✏️ ใส่เอง', save: rSave.map(function (r) { return r.item + ' ' + baht(r.amt); }).join(' · ') || 'ยังไม่มี 🔁 หมวดออม/ลงทุน' },
    n: { inc: got.length || rInc.length, exp: rExp.length, debt: debts.length, sub: subM.length + subY.length, cash: cash.length, fund: fund.length } };
}
function plVal(O, k, ym, base) { var x = base; O.ch.filter(function (c) { return c.k === k && c.from <= ym; }).sort(function (a, b) { return a.from < b.from ? -1 : 1; }).forEach(function (c) { x = +c.v; }); return x; }
function plLumps(L, ym) { var amt = 0, n = []; L.forEach(function (l) { var d = plMi(ym) - plMi(l.ym); if (l.cyc ? d >= 0 && d % l.cyc === 0 : d === 0) { amt += +l.amt; n.push(l.n); } }); return { amt: amt, n: n }; }
/** บัญชีเดียว: ค่าที่ใช้ + แถวรายเดือน */
function plSeries(ac) {
  var A = plAuto(ac), O = plO(ac), v = {}, M = plMonths();
  PL_F.forEach(function (k) { v[k] = O[k] != null ? O[k] : A[k]; });
  var L = O.lump.concat(A.yl), tin = [];
  accNames().forEach(function (b) { if (b !== ac) plO(b).tr.forEach(function (t) { if (t.to === ac) tin.push({ from: b, amt: +t.amt }); }); });
  var rows = M.map(function (ym) { var lp = plLumps(L, ym); return { ym: ym, inc: plVal(O, 'inc', ym, v.inc), exp: plVal(O, 'exp', ym, v.exp), save: plVal(O, 'save', ym, v.save), lump: lp.amt, ln: lp.n, tin: plSum(tin, 'amt'), tout: plSum(O.tr, 'amt') }; });
  return { ac: ac, A: A, O: O, v: v, L: L, tin: tin, rows: rows };
}
/** ทุกบัญชี = ผลรวมรายบัญชี · ถ้าแก้ที่หน้า "ทุกบัญชี" ค่านั้นทับผลรวม (ไม่กระทบรายบัญชี) · โอนระหว่างบัญชีหักล้างกันเอง */
function plAll() {
  var parts = accNames().map(plSeries), O = plO(''), v = {}, M = plMonths(), A = { src: {}, n: { inc: 0, exp: 0, debt: 0, sub: 0, cash: 0, fund: 0 }, yl: [] };
  PL_F.forEach(function (k) { var s = plSum(parts.map(function (p) { return p.v; }), k); A[k] = s; v[k] = O[k] != null ? O[k] : s; A.src[k] = 'รวม ' + parts.map(function (p) { return p.ac + ' ' + baht(p.v[k]); }).join(' · '); });
  parts.forEach(function (p) { Object.keys(A.n).forEach(function (k) { A.n[k] += p.A.n[k]; }); });
  var rows = M.map(function (ym, i) {
    var r = { ym: ym, inc: 0, exp: 0, save: 0, lump: 0, ln: [], tin: 0, tout: 0 };
    parts.forEach(function (p) { var x = p.rows[i]; r.inc += x.inc; r.exp += x.exp; r.save += x.save; r.lump += x.lump; r.ln = r.ln.concat(x.ln); });
    ['inc', 'exp', 'save'].forEach(function (k) { r[k] = plVal(O, k, ym, O[k] != null ? O[k] : r[k]); });
    var lp = plLumps(O.lump, ym); r.lump += lp.amt; r.ln = r.ln.concat(lp.n);
    return r;
  });
  return { ac: '', A: A, O: O, v: v, L: O.lump.concat([].concat.apply([], parts.map(function (p) { return p.L.map(function (l) { return { n: l.n + ' · ' + p.ac, amt: l.amt, ym: l.ym, cyc: l.cyc, auto: true }; }); }))), tin: [], rows: rows, parts: parts };
}
function plRun(ac) {
  var P = ac ? plSeries(ac) : plAll(), trOn = S.ptr !== false, bal = +P.v.cash0 || 0, fd = +P.v.fund0 || 0;
  var m = P.rows.map(function (r) { var tr = ac && trOn ? r.tin - r.tout : 0, net = r.inc - r.exp - r.save - r.lump + tr; bal += net; fd += r.save; return { ym: r.ym, inc: r.inc, exp: r.exp, save: r.save, lump: r.lump, ln: r.ln, tr: tr, net: net, bal: bal, fd: fd }; });
  var low = m.reduce(function (a, x) { return x.bal < a.bal ? x : a; }, m[0]), fail = m.filter(function (x) { return x.bal < 0; })[0], need = 0;
  if (fail) m.forEach(function (x, i) { need = Math.max(need, -x.bal / (i + 1)); });
  return { P: P, m: m, ok: !fail, low: low, fail: fail, need: Math.ceil(need / 100) * 100, end: m[11], net0: m[0].inc - m[0].exp - m[0].save + m[0].tr };
}
function plKey() { return S.acct || ''; }
function plYmL(ym) { return ymLabel(ym); }
/** ค่าที่โชว์บนจอ ส่งให้ AI ใช้อ้างอิงตอนพิมพ์/พูดแก้ */
function plSnap() {
  var o = {}; [''].concat(accNames()).forEach(function (ac) { var R = plRun(ac), x = {}; PL_F.forEach(function (k) { x[k] = Math.round(R.P.v[k]); }); x.lump = R.P.O.lump; x.ch = R.P.O.ch; x.tr = R.P.O.tr; o[ac || 'ทุกบัญชี'] = x; });
  return o;
}
function plSend(text) { S.pbusy = (S.pbusy || 0) + 1; S.pnote = ''; toast('🔮 รับแล้ว วีกำลังแก้ตัวเลข…'); api('plantext', { text: text, acct: S.acct, snap: plSnap() }); }
/** แก้แผนในเครื่องทันที (optimistic) แล้วส่งไปเก็บ */
function plLocal(ac, ops) {
  var p = D.plan = D.plan || { acc: {}, fx: 35 }, o = p.acc[ac] = p.acc[ac] || { lump: [], ch: [], tr: [] };
  ['lump', 'ch', 'tr'].forEach(function (k) { o[k] = o[k] || []; });
  ops.forEach(function (op) {
    if (op.t === 'set') o[op.k] = op.v == null ? null : +op.v;
    else if (op.t === 'lump+') o.lump.push({ n: op.n, amt: +op.amt, ym: op.ym });
    else if (op.t === 'ch+') { o.ch = o.ch.filter(function (c) { return !(c.k === op.k && c.from === op.from); }); o.ch.push({ k: op.k, v: +op.v, from: op.from }); }
    else if (op.t === 'tr+') { o.tr = o.tr.filter(function (x) { return x.to !== op.to; }); if (+op.amt > 0) o.tr.push({ to: op.to, amt: +op.amt }); }
    else if (/^(ch|lump|tr)-$/.test(op.t)) o[op.t.slice(0, -1)].splice(op.i, 1);
    else if (op.t === 'reset') { PL_F.forEach(function (k) { o[k] = null; }); o.lump = []; o.ch = []; }
  });
}
function plDo(ops, msg) { var ac = plKey(); S.ped = null; toast(msg); api('planset', { acct: ac, ops: ops }, function () { plLocal(ac, ops); }); }
function plAct(act, id, v) {
  if (act === 'pled') { S.ped = S.ped === v ? null : v; S.pexp = null; return render(); }
  if (act === 'plx') { S.ped = null; return render(); }
  if (act === 'plauto') return plDo([{ t: 'set', k: v, v: null }], '↺ ' + PL_FN[v] + ' ใช้ค่าอัตโนมัติ');
  if (act === 'plexp') { S.pexp = S.pexp === v ? null : v; S.ped = null; return render(); }
  if (act === 'pldel') return plDo([{ t: v + '-', i: +id }], '🗑 ลบแล้ว');
  if (act === 'plreset') { if (S.arm !== 'plr') { S.arm = 'plr'; render(); clearTimeout(S.armT); S.armT = setTimeout(function () { S.arm = null; render(); }, 4000); return; } S.arm = null; return plDo([{ t: 'reset' }], '↺ กลับไปใช้ค่าอัตโนมัติทั้งหมด'); }
  if (act === 'plgo') { var ac = plKey(); (S.pdone = S.pdone || {})[ac] = 1; S.pfr = ac; S.pcmp = null; return render(); }
  if (act === 'plclose') { S.pfr = null; return render(); }
  if (act === 'plgraph') { S.pfr = null; render(); var g = document.getElementById('plchart'); if (g) g.scrollIntoView({ behavior: 'smooth', block: 'start' }); return; }
  if (act === 'pledit') { S.pfr = null; render(); var mm = document.querySelector('main'); if (mm) mm.scrollTop = 0; return; }
  if (act === 'pltr') { S.ptr = S.ptr === false; return render(); }
  if (act === 'placc') { S.acct = v; S.ped = null; S.pexp = null; render(); var m2 = document.querySelector('main'); if (m2) m2.scrollTop = 0; return; }
  if (act === 'plnotex') { S.pnote = ''; return render(); }
}
function plForm(kind, f) {
  var num = function (n) { return parseFloat(String(f.elements[n] ? f.elements[n].value : '').replace(/[,\s]/g, '')); };
  if (kind === 'pltext') { var tx = f.elements.text.value.trim(); if (!tx) return; f.elements.text.value = ''; return plSend(tx); }
  if (kind === 'plset') { var k = f.getAttribute('data-v'), x = num('v'); if (!isFinite(x)) return toast('ใส่ตัวเลขก่อนครับ'); var fm = f.elements.from ? f.elements.from.value : ''; return plDo(fm ? [{ t: 'ch+', k: k, v: x, from: fm }] : [{ t: 'set', k: k, v: x }], '🔮 ' + PL_FN[k] + (fm ? ' ตั้งแต่ ' + plYmL(fm) : '') + ' = ' + baht(x)); }
  if (kind === 'pllump') { var a = num('amt'), n = f.elements.n.value.trim() || 'จ่ายก้อน', ym = f.elements.ym.value, inc = f.elements.dir && f.elements.dir.value === 'i'; if (!(a > 0)) return toast('ใส่ยอดก่อนครับ'); S.pexp = 'lump'; return plDo([{ t: 'lump+', n: n, amt: inc ? -a : a, ym: ym }], (inc ? '⬇️ รับก้อน ' : '📅 จ่ายก้อน ') + n + ' ' + baht(a)); }
  if (kind === 'pltr') { var ta = num('amt'), to = f.elements.to.value; if (!(ta >= 0) || !to) return toast('ใส่ยอดก่อนครับ'); S.pexp = 'tr'; return plDo([{ t: 'tr+', to: to, amt: ta }], '🔄 โอนไป บช.' + to + ' เดือนละ ' + baht(ta)); }
}
function plChart(R) {
  var m = R.m, W = 340, H = 200, PL = 40, PR = 8, PT = 12, PB = 26;
  var vals = m.map(function (x) { return x.bal; }).concat(m.map(function (x) { return x.fd; })).concat([0, R.P.v.cash0]);
  var mx = Math.max.apply(null, vals), mn = Math.min.apply(null, vals); if (mx === mn) mx = mn + 1; var pad = (mx - mn) * .08; mx += pad; mn = Math.min(0, mn - (mn < 0 ? pad : 0));
  var X = function (i) { return PL + i * (W - PL - PR) / 11; }, Y = function (v) { return PT + (mx - v) * (H - PT - PB) / (mx - mn); };
  var pl = function (k) { return m.map(function (x, i) { return X(i).toFixed(1) + ',' + Y(x[k]).toFixed(1); }).join(' '); };
  var kf = function (v) { var a = Math.abs(v); return (v < 0 ? '-' : '') + (a >= 1e6 ? (a / 1e6).toFixed(a >= 1e7 ? 0 : 1) + 'M' : a >= 1e3 ? Math.round(a / 1e3) + 'k' : Math.round(a)); };
  var ticks = [mx - pad, (mx - pad + Math.max(mn, 0)) / 2, 0].filter(function (t, i, a) { return a.indexOf(t) === i; });
  var nmx = Math.max.apply(null, m.map(function (x) { return Math.abs(x.net); }).concat([1])), bh = (H - PT - PB) * .22;
  var bars = m.map(function (x, i) { var h = Math.max(2, Math.abs(x.net) / nmx * bh), y0 = Y(0); return '<rect x="' + (X(i) - 6).toFixed(1) + '" y="' + (x.net < 0 ? y0 : y0 - h).toFixed(1) + '" width="12" height="' + h.toFixed(1) + '" rx="2" fill="' + (x.net < 0 ? '#F4B8B1' : '#BFE3CC') + '"><title>' + plYmL(x.ym) + ' สุทธิ ' + baht(x.net) + '</title></rect>'; }).join('');
  return '<svg viewBox="0 0 ' + W + ' ' + H + '" width="100%" role="img" aria-label="กราฟเงินสดคงเหลือ 12 เดือน" style="display:block">' +
    ticks.map(function (t) { return '<line x1="' + PL + '" x2="' + (W - PR) + '" y1="' + Y(t).toFixed(1) + '" y2="' + Y(t).toFixed(1) + '" stroke="' + (t === 0 ? '#9AA4B5' : '#E1E6EF') + '"' + (t === 0 ? ' stroke-dasharray="3 3"' : '') + '/><text x="' + (PL - 6) + '" y="' + (Y(t) + 4).toFixed(1) + '" font-size="10" text-anchor="end" fill="#566174">' + kf(t) + '</text>'; }).join('') +
    bars + '<polyline points="' + pl('fd') + '" fill="none" stroke="#6B4FBB" stroke-width="2.5" stroke-linejoin="round"/>' +
    '<polyline points="' + pl('bal') + '" fill="none" stroke="#A0560A" stroke-width="3" stroke-linejoin="round"/>' +
    m.map(function (x, i) { return '<circle cx="' + X(i).toFixed(1) + '" cy="' + Y(x.bal).toFixed(1) + '" r="3.5" fill="' + (x.bal < 0 ? '#B42318' : '#A0560A') + '"><title>' + plYmL(x.ym) + ' เงินสด ' + baht(x.bal) + '</title></circle>'; }).join('') +
    m.map(function (x, i) { return i % 2 ? '' : '<text x="' + X(i).toFixed(1) + '" y="' + (H - 8) + '" font-size="10" text-anchor="middle" fill="#566174">' + TH_M[+x.ym.slice(5, 7) - 1] + '</text>'; }).join('') + '</svg>';
}
function plSpark(R) {
  var m = R.m, W = 110, H = 34, b = m.map(function (x) { return x.bal; }), mx = Math.max.apply(null, b.concat([R.P.v.cash0, 1])), mn = Math.min.apply(null, b.concat([0]));
  var X = function (i) { return i * W / 11; }, Y = function (v) { return 3 + (mx - v) * (H - 6) / ((mx - mn) || 1); };
  return '<svg width="' + W + '" height="' + H + '" aria-hidden="true"><line x1="0" x2="' + W + '" y1="' + Y(0).toFixed(1) + '" y2="' + Y(0).toFixed(1) + '" stroke="#C5CCD8" stroke-dasharray="2 2"/><polyline points="' + m.map(function (x, i) { return X(i).toFixed(1) + ',' + Y(x.bal).toFixed(1); }).join(' ') + '" fill="none" stroke="' + (R.ok ? '#2E7D5B' : '#C2362B') + '" stroke-width="2.2"/></svg>';
}
function plTip(R, ac) {
  var low = R.low, lp = low.ln.length ? ' (' + low.ln.join(' + ') + ')' : '';
  if (R.ok) return 'ต่อเดือนเหลือ ' + baht(R.net0) + ' บ.' + (R.m[0].save ? ' หลังกันออม/ลงทุน ' + baht(R.m[0].save) : '') + (R.m[0].tr ? ' (นับโอน ' + (R.m[0].tr > 0 ? '+' : '') + baht(R.m[0].tr) + ')' : '') + ' · เดือนที่ตึงสุดคือ ' + plYmL(low.ym) + lp + ' ยังเหลือ ' + baht(low.bal) + ' บ.';
  var t = 'เงินสดติดลบตั้งแต่ ' + plYmL(R.fail.ym) + (R.net0 < 0 ? ' · ขาดเดือนละ ' + baht(-R.net0) + ' บ.' : lp ? ' เพราะจ่ายก้อน' + lp : '') + ' · ถ้าจะรอด ต้องเพิ่มรายรับหรือลดรายจ่าย/เงินกันลงทุนรวมกันอย่างน้อย ' + baht(R.need) + ' บ./เดือน';
  if (ac && S.ptr === false && R.P.tin.length) t += ' · ลองเปิด 🔄 นับเงินโอนดูครับ';
  return t;
}
function plMonthSel(name, sel) { return '<select name="' + name + '">' + plMonths().map(function (ym) { return '<option value="' + ym + '"' + (ym === sel ? ' selected' : '') + '>' + plYmL(ym) + '</option>'; }).join('') + '</select>'; }
function plRow(R, k) {
  var P = R.P, mine = P.O[k] != null, on = S.ped === k, v = P.v[k], cls = k === 'inc' ? 'plin' : k === 'exp' ? 'plex' : k === 'save' || k === 'fund0' ? 'plfd' : '';
  var chs = P.O.ch.filter(function (c) { return c.k === k; });
  var h = '<div class="plr"><div class="l"><b>' + PL_IC[k] + ' ' + PL_FN[k] + '</b>' + (mine ? '<small class="me">แก้เอง · ระบบคิดได้ ' + baht(P.A[k]) + '</small>' : '<small>' + esc(P.A.src[k] || '') + '</small>') +
    chs.map(function (c) { return '<small class="me">ตั้งแต่ ' + plYmL(c.from) + ' = ' + baht(c.v) + '</small>'; }).join('') + '</div><span class="v ' + cls + '">' + baht(v) + '</span>' +
    '<button class="e" data-act="pled" data-v="' + k + '" aria-label="แก้' + PL_FN[k] + '" aria-expanded="' + on + '">✏️</button></div>';
  if (!on) return h;
  return h + '<form class="plf" data-form="plset" data-v="' + k + '"><label for="pl-' + k + '" style="font-size:13px;font-weight:600;color:var(--mute)">' + PL_FN[k] + ' (บาท)</label><input id="pl-' + k + '" name="v" inputmode="decimal" value="' + Math.round(v) + '" autocomplete="off">' +
    (/^(inc|exp|save)$/.test(k) ? '<label style="font-size:13px;color:var(--mute)">ใช้ตั้งแต่<select name="from" style="margin-left:8px;height:38px"><option value="">ทั้งปี</option>' + plMonths().slice(1).map(function (ym) { return '<option value="' + ym + '">' + plYmL(ym) + ' เป็นต้นไป</option>'; }).join('') + '</select></label>' : '') +
    chs.map(function (c) { return '<div class="plli"><span>ตั้งแต่ ' + plYmL(c.from) + ' = ' + baht(c.v) + '</span><button type="button" data-act="pldel" data-v="ch" data-id="' + P.O.ch.indexOf(c) + '" aria-label="ลบ">×</button></div>'; }).join('') +
    '<div class="bt"><button class="p">บันทึก</button>' + (mine ? '<button type="button" data-act="plauto" data-v="' + k + '">↺ ค่าอัตโนมัติ</button>' : '') + '<button type="button" data-act="plx">ปิด</button></div></form>';
}
function plLumpRow(R) {
  var P = R.P, on = S.pexp === 'lump', M = plMonths(), tot = 0;
  R.m.forEach(function (x) { tot += x.lump; });
  var list = P.L.map(function (l, i) { return { l: l, i: i }; }).filter(function (x) { var d = plMi(M[11]) - plMi(x.l.ym); return x.l.cyc ? d >= 0 : x.l.ym >= M[0] && x.l.ym <= M[11]; });
  var h = '<div class="plr"><div class="l"><b>📅 จ่ายก้อน / รับก้อน</b><small>' + (list.length ? esc(list.slice(0, 3).map(function (x) { return x.l.n.replace(/^🔌 /, '') + ' ' + (x.l.cyc ? '' : plYmL(x.l.ym)); }).join(' · ')) + (list.length > 3 ? ' …' : '') : 'เช่น ภาษี ประกัน โบนัส · 🔌 รายปีใส่ให้เอง') + '</small></div><span class="v ' + (tot > 0 ? 'plex' : 'plin') + '">' + baht(Math.abs(tot)) + '</span>' +
    '<button class="e" data-act="plexp" data-v="lump" aria-label="จัดการจ่ายก้อน" aria-expanded="' + on + '">' + (on ? '▴' : '✏️') + '</button></div>';
  if (!on) return h;
  return h + '<div class="plf">' + (list.length ? list.map(function (x) { var l = x.l, own = !l.auto && x.i < P.O.lump.length; return '<div class="plli"><span>' + esc(l.n) + ' <small>' + (l.cyc ? 'ทุก ' + l.cyc + ' เดือน จาก ' + plYmL(l.ym) : plYmL(l.ym)) + (own ? '' : ' · อัตโนมัติ') + '</small></span><b class="' + (l.amt < 0 ? 'plin' : 'plex') + '">' + (l.amt < 0 ? '+' : '-') + baht(Math.abs(l.amt)) + '</b>' + (own ? '<button type="button" data-act="pldel" data-v="lump" data-id="' + x.i + '" aria-label="ลบ ' + esc(l.n) + '">×</button>' : '') + '</div>'; }).join('') : '<div style="font-size:13px;color:var(--mute)">ยังไม่มี</div>') +
    '</div><form class="plf" data-form="pllump" style="padding-top:0"><input name="n" placeholder="รายการ เช่น ภาษีเงินได้" autocomplete="off"><div style="display:grid;grid-template-columns:1fr 1fr;gap:6px"><input name="amt" inputmode="decimal" placeholder="ยอด (บาท)">' + plMonthSel('ym', M[0]) + '</div>' +
    '<select name="dir"><option value="e">จ่ายออก</option><option value="i">รับเข้า (โบนัส ขายของ)</option></select><div class="bt"><button class="p">＋ เพิ่ม</button><button type="button" data-act="plexp" data-v="lump">ปิด</button></div></form>';
}
function plTrRow(R) {
  var P = R.P, ac = P.ac, on = S.pexp === 'tr', out = P.O.tr, others = accNames().filter(function (a) { return a !== ac; });
  var s = out.map(function (t) { return '→ ' + t.to + ' ' + baht(t.amt); }).concat(P.tin.map(function (t) { return '← ' + t.from + ' ' + baht(t.amt); })).join(' · ');
  var net = plSum(P.tin, 'amt') - plSum(out, 'amt');
  var h = '<div class="plr"><div class="l"><b>🔄 โอนระหว่างบัญชี/เดือน</b><small>' + (s ? esc(s) : 'เช่น เอาเงินส่วนตัวไปโปะค่างวดอสังหา') + '</small></div><span class="v ' + (net < 0 ? 'plex' : 'plin') + '">' + (net > 0 ? '+' : '') + baht(net) + '</span>' +
    '<button class="e" data-act="plexp" data-v="tr" aria-label="จัดการเงินโอน" aria-expanded="' + on + '">' + (on ? '▴' : '✏️') + '</button></div>';
  if (!on) return h;
  return h + '<div class="plf">' + out.map(function (t, i) { return '<div class="plli"><span>โอนไป บช.' + esc(t.to) + '</span><b class="plex">-' + baht(t.amt) + '</b><button type="button" data-act="pldel" data-v="tr" data-id="' + i + '" aria-label="เลิกโอน">×</button></div>'; }).join('') +
    P.tin.map(function (t) { return '<div class="plli"><span>รับจาก บช.' + esc(t.from) + ' <small>(แก้ที่หน้า บช.' + esc(t.from) + ')</small></span><b class="plin">+' + baht(t.amt) + '</b></div>'; }).join('') +
    '</div><form class="plf" data-form="pltr" style="padding-top:0"><div style="display:grid;grid-template-columns:1fr 1fr;gap:6px"><select name="to">' + others.map(function (a) { return '<option value="' + esc(a) + '">โอนไป บช.' + esc(a) + '</option>'; }).join('') + '</select><input name="amt" inputmode="decimal" placeholder="เดือนละ (บาท)"></div>' +
    '<div class="bt"><button class="p">บันทึก</button><button type="button" data-act="plexp" data-v="tr">ปิด</button></div></form>';
}
function plChecks(R) {
  var n = R.P.A.n, v = R.P.v, c = [];
  c.push([v.inc > 0, v.inc > 0 ? 'รายรับ' : 'ยังไม่มีรายรับ']);
  c.push([n.exp > 0 || R.P.O.exp != null, n.exp ? 'รายจ่ายประจำ ' + n.exp : 'ยังไม่มีรายจ่ายประจำ 🔁']);
  if (n.debt) c.push([true, 'ค่างวด ' + n.debt]);
  if (n.sub) c.push([true, 'ค่าบริการ 🔌 ' + n.sub]);
  c.push([n.cash > 0 || R.P.O.cash0 != null, n.cash || R.P.O.cash0 != null ? 'เงินสดตั้งต้น' : 'ยังไม่ใส่เงินสดตั้งต้น']);
  c.push([n.fund > 0 || R.P.O.fund0 != null || v.save > 0, n.fund || R.P.O.fund0 != null ? 'กองทุนสะสม' : 'ยังไม่ใส่กองทุนสะสมเดิม']);
  return '<div class="card plchk">' + c.map(function (x) { return '<span class="' + (x[0] ? '' : 'no') + '">' + (x[0] ? '✓ ' : '! ') + esc(x[1]) + '</span>'; }).join('') + '</div>';
}
function plTrSw(P) { if (!P.ac || !(P.tin.length || P.O.tr.length)) return ''; var on = S.ptr !== false; return '<button class="plsw' + (on ? ' on' : '') + '" data-act="pltr" aria-pressed="' + on + '"><span style="flex:1">🔄 นับเงินโอนระหว่างบัญชี</span><i></i></button>'; }
function plAccCards() {
  var trOn = S.ptr !== false, anyTr = accNames().some(function (a) { return plO(a).tr.length; });
  var h = '<h2>แยกตามบัญชี · 12 เดือนข้างหน้า</h2>' + (anyTr ? '<button class="plsw' + (trOn ? ' on' : '') + '" data-act="pltr" aria-pressed="' + trOn + '"><span style="flex:1">🔄 นับเงินโอนระหว่างบัญชี</span><i></i></button>' : '');
  return h + accNames().map(function (a) {
    var R = plRun(a), c = acCol(a), w = worth(a), sumA = assetsIn(a).length;
    return '<button class="plac" data-act="placc" data-v="' + esc(a) + '"><div class="hd" style="background:' + c.bg + ';color:' + c.ink + '"><b style="font-size:15px">บช.' + esc(a) + '</b><span class="plbdg ' + (R.ok ? 'ok' : 'no') + '">' + (R.ok ? 'รอด' : 'ไม่รอด') + '</span></div>' +
      '<div class="bd"><div style="flex:1;min-width:0"><b style="font-size:14px">' + (sumA ? 'สินทรัพย์สุทธิ ' + baht(w.n) : 'ยังไม่มีสินทรัพย์ใน 🏠') + '</b>' + (w.d ? '<div style="font-size:11.5px;color:var(--mute)">มูลค่า ' + baht(w.v) + ' · หนี้ ' + baht(w.d) + '</div>' : '') + '</div>' + plSpark(R) + '</div>' +
      '<div class="plst" style="padding:4px 10px 10px"><div><small>cash flow/เดือน</small><b class="' + (R.net0 < 0 ? 'plbad' : 'plin') + '">' + (R.net0 > 0 ? '+' : '') + baht(R.net0) + '</b></div><div><small>fix cost/เดือน</small><b class="plex">' + baht(R.m[0].exp) + '</b></div><div><small>' + (R.ok ? 'สิ้นปีเหลือ' : 'เงินหมด') + '</small><b class="' + (R.ok ? '' : 'plbad') + '">' + (R.ok ? baht(R.end.bal) : plYmL(R.fail.ym)) + '</b></div></div></button>';
  }).join('');
}
function moneyPlan() {
  var ac = plKey(), R = plRun(ac), M = plMonths(), done = S.pdone && S.pdone[ac];
  var h = '<section class="sec"><div class="ghd"><h3>🔮 วางแผนการเงินล่วงหน้า' + (ac ? ' · บช.' + esc(ac) : ' · ทุกบัญชี') + '</h3><span>' + plYmL(M[0]) + '–' + plYmL(M[11]) + '</span></div>';
  if (S.pbusy) h += '<div class="plnote">⏳ วีกำลังแก้ตัวเลขตามที่บอก…</div>';
  else if (S.pnote) h += '<div class="plnote"><span>🐱 ' + esc(S.pnote) + '</span><button data-act="plnotex" aria-label="ปิด">×</button></div>';
  h += '<form class="quick" data-form="pltext" style="border-radius:14px;background:#fff;padding:8px"><label class="sr" for="pl-text">พิมพ์แก้ตัวเลข</label><input id="pl-text" name="text" autocomplete="off" placeholder="พิมพ์แก้ เช่น เงินเดือนลดเหลือ 80,000 ตั้งแต่มีนา"><button class="send" style="background:var(--fin)" aria-label="ส่งให้วีแก้">✓</button></form>' +
    '<div style="font-size:12px;color:var(--mute);margin:-2px 4px 0">หรือกดปุ่มไมค์ด้านล่างแล้วพูด · แตะ ✏️ เพื่อใส่ตัวเลขเอง</div></section>';
  h += '<section class="sec"><h2>ตัวเลขตั้งต้น <span style="font-weight:400">(ดึงจากที่จดไว้)</span></h2><div class="card">' + PL_F.map(function (k) { return plRow(R, k); }).join('') + plLumpRow(R) + (ac ? plTrRow(R) : '') + '</div>' +
    (ac ? '' : '<div style="font-size:12px;color:var(--mute);margin:0 4px">หน้านี้ = ผลรวมทุกบัญชี · แก้ตัวเลขที่นี่จะทับผลรวม ไม่กระทบรายบัญชี</div>') +
    plTrSw(R.P) + '<h2>ข้อมูลครบไหม</h2>' + plChecks(R) +
    '<button class="plgo" data-act="plgo">🔮 ทำนาย cash flow ล่วงหน้า 1 ปี</button>' +
    (PL_F.some(function (k) { return R.P.O[k] != null; }) || R.P.O.lump.length || R.P.O.ch.length ? '<button class="alink" data-act="plreset">' + (S.arm === 'plr' ? 'แตะอีกครั้งเพื่อยืนยัน' : '↺ กลับไปใช้ค่าอัตโนมัติทั้งหมด') + '</button>' : '') + '</section>';
  if (done) {
    h += '<section class="sec" id="plchart"><div class="ghd"><h3>ผลทำนาย ' + (S.pcmp === ac ? '<span style="font-size:12px;color:var(--inc);font-weight:600">· คำนวณใหม่แล้ว</span>' : '') + '</h3><span class="plbdg ' + (R.ok ? 'ok' : 'no') + '">' + (R.ok ? 'รอด' : 'ไม่รอด') + '</span></div>' +
      '<div class="plst"><div><small>สิ้นปีเหลือ</small><b class="' + (R.end.bal < 0 ? 'plbad' : 'plin') + '">' + baht(R.end.bal) + '</b></div><div><small>ต่ำสุด (' + plYmL(R.low.ym) + ')</small><b class="' + (R.low.bal < 0 ? 'plbad' : '') + '">' + baht(R.low.bal) + '</b></div><div><small>เงินสะสม/กองทุน</small><b class="plfd">' + baht(R.end.fd) + '</b></div></div>' +
      '<div class="plnote">🐱 ' + esc(plTip(R, ac)) + '</div>' +
      '<div class="card" style="padding-top:10px">' + plChart(R) + '<div class="pllg"><span><i style="background:#A0560A"></i>เงินสดคงเหลือ</span><span><i style="background:#6B4FBB"></i>เงินสะสม/กองทุน</span><span><i style="background:#F4B8B1"></i>สุทธิ/เดือน</span></div></div>' +
      '<div class="card pltbl"><div class="tr th"><div>เดือน</div><div>สุทธิ</div><div>เงินสด</div><div>กองทุน</div></div>' + R.m.map(function (x) {
        return '<div class="tr"><div>' + plYmL(x.ym) + (x.ln.length ? '<small>📅 ' + esc(x.ln.join(' + ').replace(/🔌 /g, '')) + '</small>' : '') + '</div><div class="' + (x.net < 0 ? 'plbad' : 'plin') + '">' + (x.net > 0 ? '+' : '') + baht(x.net) + '</div><div' + (x.bal < 0 ? ' class="plbad" style="font-weight:700"' : '') + '>' + baht(x.bal) + '</div><div class="plfd">' + baht(x.fd) + '</div></div>'; }).join('') + '</div></section>';
    if (!ac && accNames().length > 1) h += '<section class="sec">' + plAccCards() + '</section>';
  }
  return h;
}
function viewPlanFr() {
  var ac = S.pfr, R = plRun(ac), cat = typeof CAT_IMG === 'string' && CAT_IMG.length > 40 ? '<img src="' + CAT_IMG + '" alt="">' : '', c = ac ? acCol(ac) : null;
  return '<div class="plfr"><div data-act="plclose" style="position:absolute;inset:0" aria-hidden="true"></div><div class="bx" role="dialog" aria-modal="true" aria-label="ผลทำนาย" style="position:relative">' +
    '<div style="font-size:13px;font-weight:700;border-radius:10px;padding:4px 12px;background:' + (c ? c.bg : '#F4F6FA') + ';color:' + (c ? c.ink : 'var(--fin-ink)') + '">' + (ac ? 'บช.' + esc(ac) : 'ทุกบัญชี') + ' · ' + plYmL(R.m[0].ym) + '–' + plYmL(R.end.ym) + '</div>' +
    '<div class="plbig ' + (R.ok ? 'ok' : 'no') + '">' + cat + '<b>' + (R.ok ? 'รอด!' : 'ไม่รอด') + '</b></div>' +
    '<div style="font-size:15px;font-weight:600">' + (R.ok ? 'เงินสดไม่ติดลบเลยทั้ง 12 เดือน' : 'เงินสดติดลบตั้งแต่ ' + plYmL(R.fail.ym)) + '</div>' +
    '<div class="plst" style="width:100%"><div><small>สิ้นปีเหลือ</small><b class="' + (R.end.bal < 0 ? 'plbad' : 'plin') + '">' + baht(R.end.bal) + '</b></div><div><small>cash flow/เดือน</small><b class="' + (R.net0 < 0 ? 'plbad' : 'plin') + '">' + (R.net0 > 0 ? '+' : '') + baht(R.net0) + '</b></div><div><small>เงินสะสม/กองทุน</small><b class="plfd">' + baht(R.end.fd) + '</b></div></div>' +
    '<div class="plnote" style="text-align:left;width:100%">🐱 ' + esc(plTip(R, ac)) + '</div>' + (plTrSw(R.P) ? '<div style="width:100%;border:1px solid var(--line);border-radius:12px">' + plTrSw(R.P) + '</div>' : '') +
    '<div class="two"><button data-act="pledit">✏️ ปรับตัวเลข</button><button class="p" data-act="plgraph">📈 ดูกราฟ</button></div></div></div>';
}
/* บ้าน: เติมสีจากล่างขึ้นบนตาม % equity */""")
# ปุ่มไมค์ใหญ่บนหน้าวางแผน
H=rep(H,"""S.tab === 'work' ? 'พูดภาระงาน' : 'พูดกับ Vee') + '">'""","""S.tab === 'work' ? 'พูดภาระงาน' : S.tab === 'money' && S.mtab === 'plan' ? 'พูดแก้แผน' : 'พูดกับ Vee') + '">'""")
H=rep(H,"""V.busy ? 'กำลังฟัง…' : S.tab === 'work' ? 'พูดภาระงาน' : 'พูดกับ Vee') + '</span></button>';""","""V.busy ? 'กำลังฟัง…' : S.tab === 'work' ? 'พูดภาระงาน' : S.tab === 'money' && S.mtab === 'plan' ? 'พูดแก้แผน' : 'พูดกับ Vee') + '</span></button>';""")
C2=C.rstrip('\n')+'\n/* APP_HTML: generated from app.html */\nvar APP_HTML = '+json.dumps(H,ensure_ascii=False)+';\n'+'\n/* CELEB_MP4: generated from assets/celeb.mp4 */\nvar CELEB_MP4 = "'+MP4+'";\n'
open('Code.v65.gs','w',encoding='utf8').write(C2)
print('ok',ck(C2))
