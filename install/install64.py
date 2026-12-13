# v64: (1) ทุกงาน AI ใช้ Claude Haiku 5.5 (claude-haiku-5-5) · effort ตามงาน · เปลี่ยนกลับได้ที่ property VEE_MODEL
#      (2) รายการประจำเดือน (recurring) — ติ๊ก 🔁 ตอนจด/แก้รายการ → ลงให้เองทุกเดือนตามวันที่จริง (แท็บ "รายการประจำ")
#      (3) ตาราง "คำค่าใช้จ่าย" — คำที่พูด → ชื่อรายการ/บัญชี/หมวด/ยอดปกติ (แบบเดียวกับชื่อ รพ.สต.) ใช้แก้ผล AI + ช่วยถอดเสียง
# รันในโฟลเดอร์ที่มี Code.v63.gs : python patch64.py  → ได้ Code.v64.gs
import json,re
def ck(t):
    u=t.encode('utf-16-le'); s=0
    for k in range(0,len(u),2): s=(s+int.from_bytes(u[k:k+2],'little'))%9973
    return (len(u)//2,s)
B=open('Code.v63.gs',encoding='utf8').read()
assert ck(B)==(604862,3517),('base ไม่ใช่ v63',ck(B))
C=B[:B.find('\n/* APP_HTML')]+'\n'
H=json.loads(re.search(r'\nvar APP_HTML = (".*");\n',B).group(1))
MP4=re.search(r'\nvar CELEB_MP4 = "([^"]*)";',B).group(1)
def rep(s,o,n,cnt=1):
    assert s.count(o)==cnt,('ไม่เจอ/เจอซ้ำ',s.count(o),o[:70])
    return s.replace(o,n)
# ================= หลังบ้าน =================
C=rep(C,"var APP_VER = 'v63';","var APP_VER = 'v64';")
# ---------- (1) Haiku 5.5 ----------
C=rep(C,"var DEFAULT_MODEL = 'claude-haiku-4-5-20251001';",
"var DEFAULT_MODEL = 'claude-haiku-5-5';\nvar VEE_MODEL = 'claude-haiku-5-5'; // v64: ทุกงาน AI ใช้ตัวนี้ (ทับ property MODEL/SLIP_MODEL/ROSTER_MODEL/P4P_MODEL เดิม) · เปลี่ยนได้ที่ property VEE_MODEL")
C=rep(C,"var SLIP_MODEL = 'claude-sonnet-5-5';","var SLIP_MODEL = 'claude-haiku-5-5'; // v64")
C=rep(C,"var ROSTER_MODEL = 'claude-opus-5-5';","var ROSTER_MODEL = 'claude-haiku-5-5'; // v64 (เดิม opus) ·")
C=rep(C,"var P4P_MODEL = 'claude-sonnet-5-5';","var P4P_MODEL = 'claude-haiku-5-5';  // v64 (เดิม sonnet) ·")
C=rep(C,"""function callClaude(system, content, maxTokens, model) {
  var res = UrlFetchApp.fetch('https://api.anthropic.com/v1/messages', {
    method: 'post',
    contentType: 'application/json',
    headers: { 'x-api-key': prop('ANTHROPIC_API_KEY'), 'anthropic-version': '2023-06-01' },
    payload: JSON.stringify({
      model: model || prop('MODEL') || DEFAULT_MODEL,
      max_tokens: maxTokens || 1024,
      system: system,
      messages: [{ role: 'user', content: content }]
    }),""","""/* v64: Haiku 5.5 คิดก่อนตอบเสมอ (adaptive thinking) และคิดนับรวมใน max_tokens → เผื่อที่ให้คิด
 * effort: low = งานสั้น (แปลงวันที่/เวลา/สรุป) · medium = อ่านข้อความผู้ใช้/สลิป/P4P · high = ตารางเวร (เดือนละครั้ง ต้องแม่น) */
var THINK_ROOM = { low: 3000, medium: 8000, high: 16000 };
function callClaude(system, content, maxTokens, model, effort) {
  effort = effort || (model ? 'medium' : 'low');
  var mdl = prop('VEE_MODEL') || VEE_MODEL;
  var res = UrlFetchApp.fetch('https://api.anthropic.com/v1/messages', {
    method: 'post',
    contentType: 'application/json',
    headers: { 'x-api-key': prop('ANTHROPIC_API_KEY'), 'anthropic-version': '2023-06-01' },
    payload: JSON.stringify({
      model: mdl,
      max_tokens: (maxTokens || 1024) + (THINK_ROOM[effort] || 3000),
      output_config: { effort: effort },
      system: system,
      messages: [{ role: 'user', content: content }]
    }),""")
C=rep(C,"subsMark('anth', true, '', anthCost(body.model || model || prop('MODEL') || DEFAULT_MODEL, body.usage));",
"subsMark('anth', true, '', anthCost(body.model || mdl, body.usage));\n  if (body.stop_reason === 'refusal') log('claude', 'refusal', '', JSON.stringify(body.stop_details || {}).slice(0, 300));")
C=rep(C,"""  return body.content.map(function (c) { return c.text || ''; }).join('');
}""","""  return (body.content || []).map(function (c) { return c.type === 'text' ? c.text || '' : ''; }).join('');
}""")
C=rep(C,"try { raw = callClaude(parseSystem(), [{ type: 'text', text: ctx + '\\n\\nข้อความผู้ใช้:\\n' + text + hintTxt }], 1024); }",
"try { raw = callClaude(parseSystem(), [{ type: 'text', text: ctx + '\\n\\nข้อความผู้ใช้:\\n' + text + hintTxt }], 1024, null, 'medium'); }")
C=rep(C,"], 32000, prop('ROSTER_MODEL') || ROSTER_MODEL); // v39","], 32000, ROSTER_MODEL, 'high'); // v39")
C=rep(C,"4000, prop('SLIP_MODEL') || SLIP_MODEL);","4000, SLIP_MODEL);",2)
C=rep(C,"callClaude(p4pSystem(d, p4pCalCtx(d)), text, 800, prop('P4P_MODEL') || P4P_MODEL)","callClaude(p4pSystem(d, p4pCalCtx(d)), text, 800, P4P_MODEL)")
# ---------- แท็บใหม่ ----------
C=rep(C,"""  money:    { name: 'รายรับรายจ่าย', headers: ['ID', 'วันที่', 'ประเภท', 'รายการ', 'จำนวน', 'หมวด', 'ที่มา', 'หมายเหตุ', 'บัญชี', 'ทรัพย์สิน ID'] },""",
"""  money:    { name: 'รายรับรายจ่าย', headers: ['ID', 'วันที่', 'ประเภท', 'รายการ', 'จำนวน', 'หมวด', 'ที่มา', 'หมายเหตุ', 'บัญชี', 'ทรัพย์สิน ID', 'รายการประจำ ID'] },
  recur:    { name: 'รายการประจำ',   headers: ['ID', 'รายการ', 'จำนวน', 'ประเภท', 'หมวด', 'บัญชี', 'ทุกวันที่', 'ลงถึงเดือน', 'สถานะ', 'สร้างเมื่อ'] },
  mkeys:    { name: 'คำค่าใช้จ่าย',   headers: ['คำที่พูด/พิมพ์ (คั่นด้วย ,)', 'ชื่อรายการที่บันทึก', 'ประเภท', 'บัญชี', 'หมวด', 'ยอดปกติ', 'อัปเดตเมื่อ'] },""")
# ---------- addMoney + recur id ----------
C=rep(C,"""function addMoney(type, item, amount, category, source, note, date, acct, assetId) {
  var id = newId('M');
  var amt = Number(amount) || 0;
  acct = pickAcct(acct);
  sheet('money').appendRow([id, date || new Date(), type, item || '', amt, category || '', source || '', note || '', acct, assetId || '']);""",
"""function addMoney(type, item, amount, category, source, note, date, acct, assetId, recurId) {
  var id = newId('M');
  var amt = Number(amount) || 0;
  acct = pickAcct(acct);
  sheet('money').appendRow([id, date || new Date(), type, item || '', amt, category || '', source || '', note || '', acct, assetId || '', recurId || '']);""")
C=rep(C,"category: o.v[5], acct: String(o.v[8] || '').trim() || ACCT_DEFAULT, asset: String(o.v[9] || '') }; });",
"category: o.v[5], acct: String(o.v[8] || '').trim() || ACCT_DEFAULT, asset: String(o.v[9] || ''), recur: String(o.v[10] || '') }; });")
C=rep(C,"cat: m.category || 'อื่นๆ', a: m.acct, as: m.asset || '' }; });","cat: m.category || 'อื่นๆ', a: m.acct, as: m.asset || '', r: m.recur || '' }; });")
C=rep(C,"money: appMoney(), cats: moneyCats(),","money: appMoney(), recur: recurData(), mkeys: mkeyData(), cats: moneyCats(),")
C=rep(C,"""function appData(noSync) {
  if (!noSync) { try { syncFromCalendar(); } catch (e) {} }""","""function appData(noSync) {
  if (!noSync) { try { syncFromCalendar(); } catch (e) {} }
  try { recurRun(false); } catch (e) { log('recur', '', '', e.stack || e); } // v64: วันละครั้ง (สรุปเช้าก็เรียก)""")
C=rep(C,"""  try { var sa = subsAlerts(); if (sa) sendOwner(sa); } catch (e) { log('subs', '', '', e.stack || e); }""",
"""  try { var sa = subsAlerts(); if (sa) sendOwner(sa); } catch (e) { log('subs', '', '', e.stack || e); }
  try { var rr = recurRun(true); if (rr.length) sendOwner('🔁 ลงรายการประจำให้แล้ว\\n' + rr.join('\\n') + '\\n\\n(แก้/หยุดได้ในแอป → การเงิน → จด)'); } catch (e) { log('recur', '', '', e.stack || e); }""")
# ---------- AI อ่านค่าใช้จ่าย: prompt + keyword ----------
C=rep(C,"""  '{"type":"expense","item":"...","amount":123,"category":"..."}   รายจ่าย',""",
"""  '{"type":"expense","item":"...","amount":123,"category":"..."}   รายจ่าย (ถ้าผู้ใช้บอกว่าเป็นรายจ่ายประจำทุกเดือน เช่น "ทุกเดือน" "ประจำเดือน" "รายเดือน" ให้เติม "recurring":true และ "day":วันที่ของเดือนถ้าบอก เช่น "ทุกวันที่ 5" → 5 ไม่บอก null)',""")
C=rep(C,"""  '{"type":"income","item":"...","amount":123,"category":"..."}   รายรับ',""",
"""  '{"type":"income","item":"...","amount":123,"category":"..."}   รายรับ (รายรับประจำทุกเดือนเติม "recurring":true,"day":N|null เหมือนรายจ่าย)',""")
C=rep(C,"""function parseSystem() {
  return PARSE_SYSTEM.replace(/- category รายจ่าย เลือกจาก:[^\\n]*/, function () { return catLine(); })""",
"""function parseSystem() {
  return PARSE_SYSTEM.replace(/- category รายจ่าย เลือกจาก:[^\\n]*/, function () { return catLine() + mkeyLine(); })""")
C=rep(C,"    if (j && j.actions) fixActionYears(j.actions, hints);",
"    if (j && j.actions) { fixActionYears(j.actions, hints); applyMoneyKeys(j.actions, text); }")
C=rep(C,"""          var mty = a.type === 'income' ? 'รายรับ' : 'รายจ่าย';
          var m = addMoney(mty, a.item, a.amount, a.category, 'พิมพ์', '', null, a.account || acctOfCat(mty, a.category));
          fresh.money.push(m.id);""","""          var mty = a.type === 'income' ? 'รายรับ' : 'รายจ่าย';
          var m = addMoney(mty, a.item, a.amount, a.category, 'พิมพ์', '', null, a.account || acctOfCat(mty, a.category));
          fresh.money.push(m.id);
          if (a.recurring === true) { // v64: พูดว่า "ทุกเดือน" → ตั้งเป็นรายการประจำ
            var rcx = recurFromMoney(m.id, a.day);
            if (rcx) lines.push('🔁 ตั้งเป็นรายการประจำ: ' + rcx.item + ' ' + money(rcx.amount) + ' บ. ทุกวันที่ ' + rcx.day + ' · ครั้งต่อไป ' + thDateTime(recurNext(rcx), false));
          }""")
# ---------- แอป API ----------
C=rep(C,"""      var mm = addMoney(type, String(a.item || '').trim() || String(a.category || type), amt, String(a.category || '').trim(), a.source === 'สลิป' ? 'สลิป' : 'แอป', String(a.note || '').slice(0, 300), d || new Date(), a.acct, a.asset ? String(a.asset) : '');
      msg = (type === 'รายรับ' ? '💰 ' : '💸 ') + mm.item + ' ' + money(mm.amount) + ' บ.';""",
"""      var mm = addMoney(type, String(a.item || '').trim() || String(a.category || type), amt, String(a.category || '').trim(), a.source === 'สลิป' ? 'สลิป' : 'แอป', String(a.note || '').slice(0, 300), d || new Date(), a.acct, a.asset ? String(a.asset) : '');
      msg = (type === 'รายรับ' ? '💰 ' : '💸 ') + mm.item + ' ' + money(mm.amount) + ' บ.';
      if (a.recur) { var rca = recurFromMoney(mm.id); if (rca) msg += '\\n🔁 ประจำทุกวันที่ ' + rca.day + ' · ครั้งต่อไป ' + thDateTime(recurNext(rca), false); }""")
C=rep(C,"""      sheet('money').getRange(me.row, 9, 1, 2).setValues([[pickAcct(a.acct), etype === 'รายจ่าย' && a.asset ? String(a.asset) : '']]);
      msg = '✏️ แก้แล้ว: ' + eitem + ' ' + money(eamt) + ' บ.';""",
"""      sheet('money').getRange(me.row, 9, 1, 2).setValues([[pickAcct(a.acct), etype === 'รายจ่าย' && a.asset ? String(a.asset) : '']]);
      msg = '✏️ แก้แล้ว: ' + eitem + ' ' + money(eamt) + ' บ.';
      mkeyLearn(me.v[3], eitem); // v64: แก้ชื่อที่ AI ได้ยินเพี้ยน → จำเป็นคำเรียกอื่นของรายการนั้น
      if (a.recur && !String(me.v[10] || '')) { var rce = recurFromMoney(me.v[0]); if (rce) msg += '\\n🔁 ประจำทุกวันที่ ' + rce.day + ' · ครั้งต่อไป ' + thDateTime(recurNext(rce), false); }""")
C=rep(C,"""  } else if (action === 'cadd') {""","""  } else if (action === 'rcedit') {
    var rcr = recurEdit(a); msg = rcr ? '🔁 แก้แล้ว: ' + rcr : 'ไม่พบรายการประจำนี้'; warn = !rcr;
  } else if (action === 'rcstop') {
    var rcs = recurStop(a.id); msg = rcs ? '⏹ หยุดลงทุกเดือนแล้ว: ' + rcs + ' (รายการเก่ายังอยู่)' : 'ไม่พบรายการประจำนี้'; warn = !rcs;
  } else if (action === 'mkadd') {
    var mka = mkeySave(a); msg = mka ? '🗝 จำแล้ว: ' + mka : 'ใส่ชื่อรายการก่อนครับ'; warn = !mka;
  } else if (action === 'mkdel') {
    var mkd = mkeyDel(a.item); msg = mkd ? '🗑 ลบคำของ ' + a.item : 'ไม่พบรายการนี้'; warn = !mkd;
  } else if (action === 'cadd') {""")
C=C.rstrip('\n')+'\n'+r"""
/* ============================================================
 *  v64: รายการประจำเดือน (แท็บ "รายการประจำ")
 *  ติ๊ก 🔁 ตอนจด/แก้รายการ → ใช้วันที่ของรายการนั้นเป็น "ทุกวันที่ N" · ลงถึงเดือน = เดือนของรายการนั้น
 *  ทุกวัน (เปิดแอป/สรุปเช้า) ถ้าถึงวันที่ N ของเดือนถัดไปแล้ว → ลงรายการให้ (วันที่จริงของเดือนนั้น เดือนสั้นใช้วันสุดท้าย)
 * ============================================================ */
var _fin64 = false;
function ensureFin64() { if (_fin64) return; _fin64 = true; ensureFinance(); ensureTab('money'); ensureTab('recur'); ensureTab('mkeys'); }
function ymText(v) { if (isDate(v)) return fmt(v, 'yyyy-MM'); var m = /^(\d{4})-(\d{1,2})/.exec(String(v || '').replace(/^'/, '')); return m ? m[1] + '-' + ('0' + m[2]).slice(-2) : ''; }
function ymAdd(ym, n) { var y = +ym.slice(0, 4), m = +ym.slice(5, 7) - 1 + n; var d = new Date(y, m, 1); return fmt(d, 'yyyy-MM'); }
function recurDate(ym, day) { var y = +ym.slice(0, 4), m = +ym.slice(5, 7) - 1, last = new Date(y, m + 1, 0).getDate(); return new Date(y, m, Math.min(day, last), 8, 0, 0); }
function recurRows() {
  ensureFin64();
  return readRows('recur').map(function (o) {
    var day = Math.round(Number(o.v[6]) || 1);
    return { row: o.row, id: String(o.v[0]), item: String(o.v[1] || ''), amount: Number(o.v[2]) || 0, type: String(o.v[3] || '').trim() === 'รายรับ' ? 'รายรับ' : 'รายจ่าย',
      cat: String(o.v[4] || '').trim(), acct: String(o.v[5] || '').trim() || ACCT_DEFAULT, day: Math.max(1, Math.min(31, day)), upto: ymText(o.v[7]), on: String(o.v[8] || '').trim() !== 'หยุด' };
  });
}
function recurNext(r) { var ym = r.upto ? ymAdd(r.upto, 1) : fmt(new Date(), 'yyyy-MM'); return recurDate(ym, r.day); }
/** ตั้งรายการเงินที่จดแล้วเป็นรายการประจำ (day ว่าง = วันที่ของรายการนั้น) */
function recurFromMoney(moneyId, day) {
  ensureFin64();
  var m = findRow('money', moneyId); if (!m) return null;
  if (String(m.v[10] || '')) return recurRows().filter(function (r) { return r.id === String(m.v[10]); })[0] || null;
  var d = isDate(m.v[1]) ? m.v[1] : new Date(), dd = Math.round(Number(day));
  var r = { id: newId('RC'), item: String(m.v[3] || ''), amount: Number(m.v[4]) || 0, type: m.v[2] === 'รายรับ' ? 'รายรับ' : 'รายจ่าย', cat: String(m.v[5] || ''), acct: String(m.v[8] || '').trim() || ACCT_DEFAULT,
    day: dd >= 1 && dd <= 31 ? dd : d.getDate(), upto: fmt(d, 'yyyy-MM'), on: true };
  sheet('recur').appendRow([r.id, r.item, r.amount, r.type, r.cat, r.acct, r.day, "'" + r.upto, 'ใช้', new Date()]);
  sheet('money').getRange(m.row, 11).setValue(r.id);
  mkeySave({ item: r.item, type: r.type, acct: r.acct, cat: r.cat, amt: r.amount, keep: true }); // รายการประจำ = คำที่พูดบ่อย → เข้าตารางคำให้เลย
  return r;
}
/** ลงรายการประจำที่ถึงวันแล้ว · force=false ทำไม่เกินวันละครั้ง · คืนข้อความรายการที่ลง */
function recurRun(force) {
  var today = ymd(new Date()), out = [];
  if (!force && prop('RECUR_AT') === today) return out;
  setProp('RECUR_AT', today);
  var cur = fmt(new Date(), 'yyyy-MM');
  recurRows().forEach(function (r) {
    if (!r.on || !r.amount) return;
    var ym = r.upto ? ymAdd(r.upto, 1) : cur, g = 0, last = r.upto;
    while (ym <= cur && g++ < 24) {
      var d = recurDate(ym, r.day);
      if (ymd(d) > today) break;
      addMoney(r.type, r.item, r.amount, r.cat, 'ประจำ', '🔁 รายการประจำ', d, r.acct, '', r.id);
      out.push((r.type === 'รายรับ' ? '💰 ' : '💸 ') + r.item + ' ' + money(r.amount) + ' บ. · ' + thDateTime(d, false));
      last = ym; ym = ymAdd(ym, 1);
    }
    if (last !== r.upto) sheet('recur').getRange(r.row, 8).setValue("'" + last);
  });
  return out;
}
function recurData() {
  try { return recurRows().filter(function (r) { return r.on; }).map(function (r) { return { id: r.id, item: r.item, amt: r.amount, t: r.type === 'รายรับ' ? 'i' : 'e', cat: r.cat, a: r.acct, day: r.day, next: ymd(recurNext(r)) }; }); }
  catch (e) { log('recur', '', '', e.stack || e); return []; }
}
function recurEdit(a) {
  var r = recurRows().filter(function (x) { return x.id === String(a.id || ''); })[0]; if (!r) return '';
  var item = String(a.item || '').trim().slice(0, 80) || r.item, amt = Number(String(a.amount == null ? '' : a.amount).replace(/,/g, '')), day = Math.round(Number(a.day));
  if (!(amt > 0)) amt = r.amount; if (!(day >= 1 && day <= 31)) day = r.day;
  sheet('recur').getRange(r.row, 2, 1, 2).setValues([[item, amt]]);
  sheet('recur').getRange(r.row, 7).setValue(day);
  if (a.cat != null && String(a.cat).trim()) sheet('recur').getRange(r.row, 5).setValue(String(a.cat).trim());
  if (item !== r.item) mkeyLearn(r.item, item);
  return item + ' ' + money(amt) + ' บ. ทุกวันที่ ' + day;
}
function recurStop(id) {
  var r = recurRows().filter(function (x) { return x.id === String(id || ''); })[0]; if (!r) return '';
  sheet('recur').getRange(r.row, 9).setValue('หยุด');
  return r.item;
}

/* ============================================================
 *  v64: ตาราง "คำค่าใช้จ่าย" — ทำแบบเดียวกับชื่อ รพ.สต. (ชื่อหลัก + ชื่ออื่นคั่นด้วย ,)
 *  1) ส่งให้ AI ดูตอนอ่านข้อความ  2) หลัง AI ตอบ เทียบคำอีกรอบ (ตัดวรรณยุกต์/ช่องว่าง/คำว่า ค่า จ่าย) แล้วบังคับชื่อ/บัญชี/หมวด
 *  3) ไม่บอกยอด → ใช้ยอดปกติ  4) ใส่คำเหล่านี้ใน hint ถอดเสียง  5) แก้ชื่อรายการในแอป → จำชื่อที่ได้ยินผิดเป็นคำเรียกอื่น
 * ============================================================ */
function mkNorm(x) {
  return String(x || '').toLowerCase().replace(/\s+/g, '').replace(/สํา/g, 'สำ').replace(/[็-๎]/g, '')
    .replace(/[0-9๐-๙.,]+(บาท|บ\.?)?/g, '').replace(/^(จ่าย|ชำระ|โอน)/, '').replace(/^ค่า/, '').replace(/(แล้ว|ครับ|ค่ะ|นะ|เดือนนี้|ทุกเดือน|ประจำเดือน)+$/, '');
}
function mkeyRows() {
  try { ensureFin64(); } catch (e) { return []; }
  return readRows('mkeys').map(function (o) {
    var item = String(o.v[1] || '').trim(), words = String(o.v[0] || '').split(/[,،\n]/).map(function (x) { return x.trim(); }).filter(String);
    return { row: o.row, item: item || words[0] || '', words: words, type: String(o.v[2] || '').trim() === 'รายรับ' ? 'รายรับ' : String(o.v[2] || '').trim() ? 'รายจ่าย' : '',
      acct: String(o.v[3] || '').trim(), cat: String(o.v[4] || '').trim(), amt: Number(o.v[5]) || 0 };
  }).filter(function (k) { return k.item; });
}
/** ข้อความ → แถวคำที่ตรงที่สุด (ตรงเป๊ะก่อน แล้วค่อยคำที่อยู่ในข้อความ เลือกคำยาวสุด) ไม่เจอ → null */
function matchMoneyKey(text, keys) {
  var t = mkNorm(text); if (!t) return null;
  keys = keys || mkeyRows();
  var best = null, bestLen = 0;
  keys.forEach(function (k) { [k.item].concat(k.words).forEach(function (w) { var n = mkNorm(w); if (n && n === t && n.length + 1000 > bestLen) { best = k; bestLen = n.length + 1000; } }); });
  if (best) return best;
  keys.forEach(function (k) { [k.item].concat(k.words).forEach(function (w) { var n = mkNorm(w); if (n.length >= 3 && t.indexOf(n) >= 0 && n.length > bestLen) { best = k; bestLen = n.length; } }); });
  return best;
}
/** หลัง AI ตอบ: รายการเงินที่ตรงกับตารางคำ → ใช้ชื่อ/บัญชี/หมวด/ยอดปกติตามตาราง */
function applyMoneyKeys(actions, rawText) {
  var keys = mkeyRows(); if (!keys.length) return;
  var mon = actions.filter(function (a) { return a && (a.type === 'expense' || a.type === 'income'); });
  mon.forEach(function (a) {
    var k = matchMoneyKey(a.item, keys) || (mon.length === 1 ? matchMoneyKey(rawText, keys) : null);
    if (!k) return;
    a.item = k.item;
    if (k.type) a.type = k.type === 'รายรับ' ? 'income' : 'expense';
    if (k.acct) a.account = pickAcct(k.acct);
    if (k.cat) a.category = k.cat;
    if (!(Number(a.amount) > 0) && k.amt > 0) a.amount = k.amt;
  });
}
function mkeyLine() {
  var ks = mkeyRows().slice(0, 80); if (!ks.length) return '';
  return '\n- คำค่าใช้จ่ายที่เจ้าของกำหนดไว้ (คำที่พูด → ชื่อรายการ | บัญชี | หมวด | ยอดปกติ) ถ้าข้อความพูดถึงคำเหล่านี้ ให้ใช้ชื่อรายการ บัญชี หมวด ตามนี้ และถ้าไม่บอกยอดให้ใช้ยอดปกติ:\n' +
    ks.map(function (k) { return '  ' + [k.item].concat(k.words.filter(function (w) { return w !== k.item; })).join(' / ') + ' → ' + k.item + ' | ' + (k.acct || '-') + ' | ' + (k.cat || '-') + ' | ' + (k.amt || '-'); }).join('\n');
}
function mkeyData() { return mkeyRows().map(function (k) { return { item: k.item, w: k.words.filter(function (w) { return w !== k.item; }), t: k.type === 'รายรับ' ? 'i' : 'e', a: k.acct, cat: k.cat, amt: k.amt }; }); }
/** เพิ่ม/แก้แถว (ชื่อรายการเดียวกัน = แถวเดิม) · keep=true ไม่ทับค่าที่มีอยู่ */
function mkeySave(a) {
  ensureFin64();
  var item = String(a.item || '').trim().slice(0, 60); if (!item) return '';
  var words = String(a.words || '').split(/[,،\n]/).map(function (x) { return x.trim(); }).filter(String);
  var type = a.type === 'รายรับ' ? 'รายรับ' : 'รายจ่าย', acct = a.acct ? pickAcct(a.acct) : '', cat = String(a.cat || '').trim(), amt = Number(String(a.amt == null ? '' : a.amt).replace(/,/g, '')) || '';
  var ex = mkeyRows().filter(function (k) { return k.item === item; })[0];
  if (ex) {
    if (a.keep) return item;
    var all = ex.words.slice(); words.forEach(function (w) { if (all.indexOf(w) < 0) all.push(w); });
    sheet('mkeys').getRange(ex.row, 1, 1, 7).setValues([[all.join(', '), item, type, acct || ex.acct, cat || ex.cat, amt === '' ? (ex.amt || '') : amt, new Date()]]);
  } else sheet('mkeys').appendRow([words.join(', ') || item, item, type, acct, cat, amt, new Date()]);
  return item;
}
function mkeyDel(item) {
  var rows = mkeyRows().filter(function (k) { return k.item === String(item || '').trim(); });
  rows.sort(function (a, b) { return b.row - a.row; }).forEach(function (k) { sheet('mkeys').deleteRow(k.row); });
  return rows.length > 0;
}
/** แก้ชื่อรายการจาก oldItem → newItem: ถ้า newItem อยู่ในตาราง และ oldItem ยังไม่ตรง → เพิ่ม oldItem เป็นคำเรียกอื่น */
function mkeyLearn(oldItem, newItem) {
  try {
    oldItem = String(oldItem || '').trim(); newItem = String(newItem || '').trim();
    if (!oldItem || !newItem || oldItem === newItem || mkNorm(oldItem).length < 2) return false;
    var keys = mkeyRows(), k = keys.filter(function (x) { return x.item === newItem; })[0];
    if (!k) return false;
    var hit = matchMoneyKey(oldItem, keys); if (hit && hit.item === newItem) return false;
    sheet('mkeys').getRange(k.row, 1).setValue(k.words.concat([oldItem]).join(', '));
    return true;
  } catch (e) { log('mkeys', 'learn', oldItem + '→' + newItem, e.message); return false; }
}
"""
# sttHint: ใส่คำค่าใช้จ่ายให้ Groq สะกดถูก
C=rep(C,"""  roadmapList().forEach(function (r) { words.push(r.name); });
  return words.join(', ').slice(0, 800);""","""  try { mkeyRows().slice(0, 40).forEach(function (k) { words.splice(14, 0, k.item); }); } catch (e) {} // v64: คำค่าใช้จ่าย (ต่อจากคำหลัก)
  roadmapList().forEach(function (r) { words.push(r.name); });
  return words.join(', ').slice(0, 800);""")

# ================= แอป =================
H=rep(H,".chips{display:flex;flex-wrap:wrap;gap:8px;padding:12px 16px}",""".chips{display:flex;flex-wrap:wrap;gap:8px;padding:12px 16px}
.rcb{display:flex;align-items:center;gap:10px;min-height:44px;padding:8px 12px;border:1.5px dashed var(--fin);border-radius:10px;background:#fff;color:var(--fin-ink);font-size:14px;font-weight:600;text-align:left;width:100%}
.rcb .bx{width:22px;height:22px;border-radius:6px;border:2px solid var(--fin);flex-shrink:0;display:flex;align-items:center;justify-content:center;color:#fff;font-size:14px}
.rcb.on{border-style:solid;background:#FFF4E5}.rcb.on .bx{background:var(--fin)}
.rcb small{display:block;font-weight:400;color:var(--mute);font-size:12px}
.rcf{display:flex;flex-direction:column;gap:8px;padding:12px 16px;background:#FFF9F0;border-bottom:1px solid var(--soft)}
.rcf input,.rcf select,.mkf input,.mkf select{height:40px;border:1px solid #C7D1E0;border-radius:10px;padding:0 10px;background:#fff;min-width:0;font-size:15px}
.mkf{display:flex;flex-direction:column;gap:8px;padding:12px 16px;border-top:1px solid var(--soft)}
.mkw{font-size:12px;color:var(--mute)}""")
# ฟอร์มจด: ปุ่มติ๊ก 🔁
H=rep(H,"""    (S.f.note ? '<div style="font-size:12px;color:var(--mute)">จากสลิป: ' + esc(S.f.note) + '</div>' : '') +
    '<button class="btn" style="background:' + col + '">' + (ed ? 'บันทึกการแก้ไข' : 'บันทึก' + type) + ' · ' + esc(ac) + '</button></form>';""",
"""    (S.f.note ? '<div style="font-size:12px;color:var(--mute)">จากสลิป: ' + esc(S.f.note) + '</div>' : '') +
    recurTick(ed) +
    '<button class="btn" style="background:' + col + '">' + (ed ? 'บันทึกการแก้ไข' : 'บันทึก' + type) + ' · ' + esc(ac) + '</button></form>';
  if (!ed) h += recurList();""")
H=rep(H,"""function moneySum() {""","""/* v64: 🔁 รายการประจำเดือน */
function recurTick(ed) {
  if (ed && ed.r) return '<div class="rcb on" aria-disabled="true"><span class="bx">✓</span><span>🔁 เป็นรายการประจำอยู่แล้ว<small>แก้ยอด/หยุด ได้ที่ลิสต์ 🔁 ด้านล่างหน้าจด</small></span></div>';
  var on = !!S.f.recur, dd = +String(fv('date', todayStr())).slice(8, 10) || 1;
  return '<button type="button" class="rcb' + (on ? ' on' : '') + '" data-act="mrecur" aria-pressed="' + on + '"><span class="bx">' + (on ? '✓' : '') + '</span><span>🔁 ประจำทุกเดือน<small>' + (on ? 'วีจะลงรายการนี้ให้เองทุกวันที่ ' + dd + ' ของเดือน' : 'จดครั้งเดียว ติ๊กแล้ววีลงให้ทุกเดือน (วันที่ ' + dd + ')') + '</small></span></button>';
}
function recurList() {
  var ac = addAc(), L = (D.recur || []).filter(function (r) { return (r.a || ACCT0) === ac; });
  if (!L.length) return '';
  return '<section class="sec"><h2>🔁 รายการประจำ · บช.' + esc(ac) + ' <span style="font-weight:400;font-size:12px">(แตะเพื่อแก้/หยุด)</span></h2><div class="card">' + L.map(function (r) {
    if (S.rce && S.rce.id === r.id) {
      var f = S.rce, armed = S.arm === 'rc' + r.id;
      return '<form class="rcf" data-form="rcedit" data-id="' + esc(r.id) + '"><label class="sr" for="rc-item">รายการ</label><input id="rc-item" name="item" value="' + esc(f.item) + '" autocomplete="off">' +
        '<div class="grid2"><span style="display:flex;flex-direction:column;gap:4px"><label for="rc-amt" style="font-size:12px;color:var(--mute)">ยอด (บาท)</label><input id="rc-amt" name="amount" inputmode="decimal" value="' + esc(f.amount) + '"></span>' +
        '<span style="display:flex;flex-direction:column;gap:4px"><label for="rc-day" style="font-size:12px;color:var(--mute)">ทุกวันที่</label><select id="rc-day" name="day">' + Array.apply(null, Array(31)).map(function (x, i) { return '<option' + (i + 1 === +f.day ? ' selected' : '') + '>' + (i + 1) + '</option>'; }).join('') + '</select></span></div>' +
        '<div class="two"><button class="btn" style="background:var(--fin)">บันทึก</button><button type="button" data-act="rcstop" data-id="' + esc(r.id) + '" style="border:1px solid ' + (armed ? '#B42318;background:#B42318;color:#fff' : 'var(--line);background:#fff') + '">' + (armed ? 'ยืนยันหยุด' : '⏹ หยุด') + '</button><button type="button" data-act="rcx" style="border:1px solid var(--line);background:#fff">ปิด</button></div></form>';
    }
    return '<button class="mrow" data-act="rcopen" data-id="' + esc(r.id) + '" style="border-left:0;border-right:0;border-top:0;background:none;text-align:left;width:100%"><span class="col"><span style="font-size:15px;font-weight:500">' + esc(r.item) + '</span><span style="font-size:12px;color:var(--mute)">ทุกวันที่ ' + r.day + ' · ครั้งต่อไป ' + esc(beDMY(r.next)) + (r.cat ? ' · ' + esc(r.cat) : '') + '</span></span><span class="v" style="color:' + (r.t === 'i' ? 'var(--inc)' : 'var(--exp)') + '">' + (r.t === 'i' ? '+' : '−') + baht(r.amt) + '</span></button>';
  }).join('') + '</div></section>';
}
/* v64: 🗝 ตารางคำค่าใช้จ่าย (หน้า ⚙︎ หมวด) */
function mkeyPanel() {
  var L = (D.mkeys || []).filter(function (k) { return !S.acct || !k.a || k.a === S.acct; });
  var ac = S.mk && S.mk.acct && accNames().indexOf(S.mk.acct) >= 0 ? S.mk.acct : (S.acct || ACCT0), cats = catsOf(ac, 'รายจ่าย');
  return '<section class="sec"><h2 style="color:var(--fin)">🗝 คำอ่านค่าใช้จ่าย <span style="font-weight:400;font-size:12px;color:var(--mute)">พูดคำไหน → วีลงชื่อ บัญชี หมวด ตามนี้ (ไม่บอกยอด = ใช้ยอดปกติ)</span></h2><div class="card">' +
    (L.length ? L.map(function (k) {
      var armed = S.arm === 'mk' + k.item;
      return '<div class="mrow"><span class="col"><span style="font-size:15px;font-weight:500">' + esc(k.item) + (k.amt ? ' <span style="color:var(--exp);font-weight:700">' + baht(k.amt) + '</span>' : '') + '</span><span class="mkw">' + (k.w.length ? 'คำที่พูด: ' + esc(k.w.join(', ')) + ' · ' : '') + 'บช.' + esc(k.a || '-') + ' · ' + esc(k.cat || '-') + '</span></span>' +
        '<button class="del' + (armed ? ' arm' : '') + '" data-act="mkdel" data-id="' + esc(k.item) + '" aria-label="ลบคำของ ' + esc(k.item) + '">' + (armed ? 'ยืนยันลบ' : '✕') + '</button></div>';
    }).join('') : '<div class="empty">ยังไม่มีคำ — ติ๊ก 🔁 ประจำทุกเดือนตอนจด วีจะเพิ่มให้เอง หรือเพิ่มเองด้านล่าง</div>') +
    '<form class="mkf" data-form="mkadd"><b style="font-size:13px;color:var(--mute)">เพิ่มคำ</b>' +
      '<label class="sr" for="mk-item">ชื่อรายการที่บันทึก</label><input id="mk-item" name="item" autocomplete="off" placeholder="ชื่อรายการ เช่น ค่าเน็ตบ้าน">' +
      '<label class="sr" for="mk-words">คำที่พูด</label><input id="mk-words" name="words" autocomplete="off" placeholder="คำที่พูด คั่นด้วย , เช่น เน็ต, ทรูออนไลน์, ไวไฟ">' +
      '<div class="grid2"><select name="acct" data-act="mkacct" aria-label="บัญชี">' + accNames().map(function (a) { return '<option' + (a === ac ? ' selected' : '') + '>' + esc(a) + '</option>'; }).join('') + '</select>' +
      '<select name="cat" aria-label="หมวด">' + cats.map(function (c) { return '<option>' + esc(c) + '</option>'; }).join('') + '</select></div>' +
      '<div class="two"><input name="amt" inputmode="decimal" placeholder="ยอดปกติ (ไม่ใส่ก็ได้)" aria-label="ยอดปกติ" style="flex:1"><button class="btn" style="background:var(--fin);flex:0 0 96px">+ เพิ่ม</button></div></form></div></section>';
}
function moneySum() {""")
H=rep(H,"""  return h + '<div style="font-size:12px;color:var(--mute)">ลบหมวด/บัญชีแล้ว รายการเก่ายังอยู่ในชีทครบ</div>';""",
"""  return mkeyPanel() + h + '<div style="font-size:12px;color:var(--mute)">ลบหมวด/บัญชีแล้ว รายการเก่ายังอยู่ในชีทครบ</div>';""")
# ส่งค่า recur ตอนบันทึก
H=rep(H,"""    var rec = { type: ty, amount: amt, item: String(fv('item', '')).trim() || cat, category: cat, date: fv('date', todayStr()), note: S.f.note || '', source: S.f.source || 'แอป', acct: mac, asset: masset };""",
"""    var rec = { type: ty, amount: amt, item: String(fv('item', '')).trim() || cat, category: cat, date: fv('date', todayStr()), note: S.f.note || '', source: S.f.source || 'แอป', acct: mac, asset: masset, recur: !!S.f.recur };
    var rcTmp = rec.recur ? { id: 'tmp' + (++tmpN), item: rec.item, amt: amt, t: ty === 'รายรับ' ? 'i' : 'e', cat: cat, a: mac, day: +rec.date.slice(8, 10) || 1, next: '' } : null;
    if (rcTmp) { var nx = new Date(+rec.date.slice(0, 4), +rec.date.slice(5, 7), 1), ld = new Date(nx.getFullYear(), nx.getMonth() + 1, 0).getDate(); rcTmp.next = ymdL(new Date(nx.getFullYear(), nx.getMonth(), Math.min(rcTmp.day, ld))); }""")
H=rep(H,"""        D.money.forEach(function (m) { if (m.id === eid) { m.t = ty === 'รายรับ' ? 'i' : 'e'; m.item = rec.item; m.amt = amt; m.cat = cat; m.d = rec.date; m.a = mac; m.as = masset; } });""",
"""        D.money.forEach(function (m) { if (m.id === eid) { m.t = ty === 'รายรับ' ? 'i' : 'e'; m.item = rec.item; m.amt = amt; m.cat = cat; m.d = rec.date; m.a = mac; m.as = masset; if (rcTmp && !m.r) { m.r = rcTmp.id; D.recur = (D.recur || []).concat([rcTmp]); } } });""")
H=rep(H,"""    return api('money', rec, function () { D.money.unshift({ id: 'tmp' + (++tmpN), d: rec.date, t: ty === 'รายรับ' ? 'i' : 'e', item: rec.item, amt: amt, cat: cat, a: mac, as: masset });""",
"""    return api('money', rec, function () { D.money.unshift({ id: 'tmp' + (++tmpN), d: rec.date, t: ty === 'รายรับ' ? 'i' : 'e', item: rec.item, amt: amt, cat: cat, a: mac, as: masset, r: rcTmp ? rcTmp.id : '' }); if (rcTmp) D.recur = (D.recur || []).concat([rcTmp]);""")
H=rep(H,"""  if (kind === 'mquick') {""","""  if (kind === 'rcedit') {
    var rid = f.getAttribute('data-id'), ra = { id: rid, item: f.querySelector('[name=item]').value.trim(), amount: f.querySelector('[name=amount]').value.replace(/,/g, ''), day: f.querySelector('[name=day]').value };
    if (!(parseFloat(ra.amount) > 0)) return toast('ใส่ยอดก่อนครับ');
    S.rce = null; toast('🔁 แก้แล้ว: ' + ra.item);
    return api('rcedit', ra, function () { (D.recur || []).forEach(function (r) { if (r.id === rid) { r.item = ra.item || r.item; r.amt = parseFloat(ra.amount); r.day = +ra.day; } }); });
  }
  if (kind === 'mkadd') {
    var mk = { item: f.querySelector('[name=item]').value.trim(), words: f.querySelector('[name=words]').value.trim(), acct: f.querySelector('[name=acct]').value, cat: f.querySelector('[name=cat]').value, amt: f.querySelector('[name=amt]').value.replace(/,/g, ''), type: 'รายจ่าย' };
    if (!mk.item) return toast('ใส่ชื่อรายการก่อนครับ');
    S.mk = { acct: mk.acct }; toast('🗝 จำแล้ว: ' + mk.item);
    return api('mkadd', mk, function () { D.mkeys = (D.mkeys || []).filter(function (k) { return k.item !== mk.item; }).concat([{ item: mk.item, w: mk.words ? mk.words.split(',').map(function (x) { return x.trim(); }).filter(String) : [], t: 'e', a: mk.acct, cat: mk.cat, amt: parseFloat(mk.amt) || 0 }]); });
  }
  if (kind === 'mquick') {""")
H=rep(H,"""  if (act === 'mcancel') { S.medit = null; S.f = { type: S.f.type }; return render(); }""",
"""  if (act === 'mcancel') { S.medit = null; S.f = { type: S.f.type }; return render(); }
  if (act === 'mrecur') { S.f.recur = !S.f.recur; return render(); }
  if (act === 'rcopen') { if (String(id).indexOf('tmp') === 0) return toast('กำลังบันทึกรายการนี้ รอแป๊บนึง'); var ro = (D.recur || []).filter(function (r) { return r.id === id; })[0]; if (!ro) return; S.rce = { id: id, item: ro.item, amount: String(ro.amt), day: ro.day }; S.arm = null; return render(); }
  if (act === 'rcx') { S.rce = null; S.arm = null; return render(); }
  if (act === 'rcstop') {
    if (S.arm !== 'rc' + id) { S.arm = 'rc' + id; render(); clearTimeout(S.armT); S.armT = setTimeout(function () { S.arm = null; render(); }, 4000); return; }
    S.arm = null; S.rce = null; toast('⏹ หยุดลงทุกเดือนแล้ว');
    return api('rcstop', { id: id }, function () { D.recur = (D.recur || []).filter(function (r) { return r.id !== id; }); });
  }
  if (act === 'mkdel') {
    if (S.arm !== 'mk' + id) { S.arm = 'mk' + id; render(); clearTimeout(S.armT); S.armT = setTimeout(function () { S.arm = null; render(); }, 4000); return; }
    S.arm = null; toast('🗑 ลบคำของ ' + id);
    return api('mkdel', { item: id }, function () { D.mkeys = (D.mkeys || []).filter(function (k) { return k.item !== id; }); });
  }""")
# เปลี่ยนบัญชีในฟอร์มเพิ่มคำ → หมวดของบัญชีนั้น
H=rep(H,"""document.addEventListener('change', function (ev) {
  var t = ev.target, f = t.form;""","""document.addEventListener('change', function (ev) {
  var t = ev.target, f = t.form;
  if (ev.target && ev.target.getAttribute && ev.target.getAttribute('data-act') === 'mkacct') { var mf = ev.target.form, keep = { item: mf.querySelector('[name=item]').value, words: mf.querySelector('[name=words]').value, amt: mf.querySelector('[name=amt]').value }; S.mk = { acct: ev.target.value }; render(); var nf = document.querySelector('form[data-form="mkadd"]'); if (nf) { nf.querySelector('[name=item]').value = keep.item; nf.querySelector('[name=words]').value = keep.words; nf.querySelector('[name=amt]').value = keep.amt; } return; }""")
H=rep(H,"""  if (act === 'mtab') { S.mtab = v; S.arm = null; if (S.medit) { S.medit = null; S.f = {}; } return render(); }""",
"""  if (act === 'mtab') { S.mtab = v; S.arm = null; S.rce = null; if (S.medit) { S.medit = null; S.f = {}; } return render(); }""")
C2=C.rstrip('\n')+'\n/* APP_HTML: generated from app.html */\nvar APP_HTML = '+json.dumps(H,ensure_ascii=False)+';\n'+'\n/* CELEB_MP4: generated from assets/celeb.mp4 */\nvar CELEB_MP4 = "'+MP4+'";\n'
open('Code.v64.gs','w',encoding='utf8').write(C2)
print('ok',ck(C2))
