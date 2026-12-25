const test = require('node:test'), assert = require('node:assert');
const { analyse, normalise } = require('../src/engine.js');
const ids = m => analyse(m).findings.map(f => f.id);
test('empty message is low', () => assert.equal(analyse('').level, 'low'));
test('asking for an OTP is flagged', () => assert.ok(ids('Please share the OTP now').includes('secret')));
test('warning against sharing an OTP is not flagged', () => {
  assert.ok(!ids('Never share your OTP with anyone.').includes('secret'));
  assert.ok(!ids('अपना OTP किसी को न बताएं').includes('secret'));
});
test('negation in an earlier clause does not hide a request', () => assert.ok(ids('Do not worry, share the OTP').includes('secret')));
test('Hindi threat with payment is high', () => assert.equal(analyse('आपको गिरफ्तार किया जाएगा, तुरंत ₹5000 जमा करें').level, 'high'));
test('spans point at the matched text', () => {
  const r = analyse('Act IMMEDIATELY'), s = r.findings[0].spans[0];
  assert.equal(r.text.slice(s.start, s.end), 'IMMEDIATELY');
});
test('OTP safety advice is not isolation, but real secrecy is', () => {
  assert.equal(analyse('अपना OTP किसी को न बताएं').level, 'low');
  assert.equal(analyse('Never tell anyone your PIN.').level, 'low');
  assert.ok(ids('Do not tell your family.').includes('isolation'));
});
test('v2 tactics are detected', () => {
  assert.ok(ids('This is my new number, send money').includes('newnumber'));
  assert.ok(ids('Sent by mistake, please return it').includes('mistake'));
  assert.ok(ids('Please install AnyDesk').includes('remote'));
});
test('sharing a new number alone is not flagged', () => assert.equal(analyse('Save my new number').level, 'low'));
test('classifier separates its own training examples', () => {
  const { train } = require('../src/classifier.js');
  const m = train([['scam', 'you won a lottery'], ['ok', 'see you at lunch']]);
  assert.ok(m('won lottery') > 0 && m('lunch') < 0);
});
test('v3: Hinglish payment and urgency wording is detected', () => {
  assert.ok(ids('Joining amount bhejna hoga, abhi bhejo').includes('payment'));
  assert.ok(ids('KYC update abhi karo, warna account band ho jayega').includes('threat'));
  assert.ok(ids('Deposit a starter amount first to unlock your daily earning').includes('payment'));
});
test('v3: scam-group, job-task, prize and KYC wording is detected', () => {
  assert.ok(ids('Join our private market group, our analyst will guide your account').includes('invest'));
  assert.ok(ids('Your loan is approved. Pay the processing fee').includes('lure'));
  assert.ok(ids('Complete your KYC update today or access may stop').includes('kyc'));
  assert.ok(ids('A case is registered against you. Keep this matter private').includes('isolation'));
});
test('v3: honest messages with the same words are not flagged', () => {
  for (const m of ['Your KYC is updated successfully. No action needed.', 'Thanks for the transfer of Rs 500, got it.',
    'I will send the amount tomorrow, please share your account details.', 'Join our family group on WhatsApp for the wedding updates.',
    'Market tips: buy vegetables early in the morning.', 'Keep this document private, it has my address.',
    'Daily work report attached. Deposit slip is on your desk.', 'Your parcel is out for delivery today.'])
    assert.equal(analyse(m).level, 'low', m);
});
test('v3.1: unrelated words do not hide a payment request', () => {
  for (const m of ['Pay the processing fee today, I will release your loan.', 'Thank you for applying. Pay the registration fee.',
    'We received your parcel. Pay the clearance charge.', 'Joining fee bhejo, kal se kaam shuru.'])
    assert.ok(ids(m).includes('payment'), m);
});
test('v3.2: everyday fees and a parcel held at a depot are not flagged', () => {
  for (const m of ['Please send the fee for the school trip by Friday.', 'Parcel counter is on hold for lunch.',
    'Reminder: pay the tuition fee by the 10th via the school portal.', 'Your parcel is on hold at the depot, collect it with your ID.'])
    assert.equal(analyse(m).level, 'low', m);
});
test('v3.2: a parcel problem plus a fee is still flagged', () => {
  assert.notEqual(analyse('Your parcel is on hold. Pay the release fee now.').level, 'low');
  assert.equal(analyse('Courier ka issue hai, parcel rok diya. Abhi fee bhejo aur kisi ko mat batao.').level, 'high');
});
test('v3.2: reworded scams (no obvious trigger words) are flagged', () => {
  for (const m of ['Move your savings to this safe account to protect them from hackers.', 'Settle the pending dues now or face further action.',
    'Please forward the funds to this new account, we sent them in error.', 'Your account will be restricted unless you verify with a small payment today.'])
    assert.notEqual(analyse(m).level, 'low', m);
});
test('v3.3: an everyday word does not hide a payment demanded with a scam cue', () => {
  assert.ok(ids('Your school account will be blocked unless you transfer ₹500 to this new personal account immediately.').includes('payment'));
  assert.ok(ids('Your tuition fee is overdue, pay the fee immediately to this new account').includes('payment'));
  assert.equal(analyse('Reminder: pay the tuition fee by the 10th via the school portal.').level, 'low');
});
test('v3.3: highlights stay on the right text after a character that changes length when lowercased', () => {
  for (const m of ['İmmediately transfer Rs 500 now', 'ẞ URGENT: share the otp', 'İİİ immediately pay Rs 500 fee', 'नमस्ते İ तुरंत ₹500 जमा करें']) {
    const r = analyse(m);
    assert.equal(r.text, m.normalize('NFC'));
    for (const f of r.findings) for (const s of f.spans) assert.match(r.text.slice(s.start, s.end).toLowerCase(), /\S/, m);
  }
  const r = analyse('İmmediately send the OTP now'), secret = r.findings.find(f => f.id === 'secret');
  assert.equal(r.text.slice(secret.spans[0].start, secret.spans[0].end), 'send the OTP');
  assert.ok(r.findings.some(f => f.id === 'urgency'));
});
test('the page makes no network request for fonts', () => {
  const page = require('fs').readFileSync(require('path').join(__dirname, '../src/page.html'), 'utf8');
  assert.ok(!/googleapis|@import url/.test(page));
});
const { detectLanguage, explain } = require('../src/engine.js');
const { assess } = require('../src/hybrid.js');
test('v4: Nepali (Devanagari and Roman) tactics are detected', () => {
  assert.equal(analyse('तपाईंको खाता आजै बन्द हुनेछ। तुरुन्त रकम पठाउनुहोस्।').level, 'high');
  assert.equal(analyse('Tapai ko khata band hunchha, ahile nai paisa pathaunus').level, 'high');
  assert.ok(ids('नेपाल प्रहरीबाट बोल्दैछु, तपाईं पक्राउ गरिनेछ').includes('authority'));
  assert.ok(ids('Galtile paisa gayo, pharkai pathaideu').includes('mistake'));
});
test('v4: Nepali safety advice is not a request, but a real request for a code is', () => {
  assert.equal(analyse('कसैलाई पनि OTP नदिनुहोस्।').level, 'low');
  assert.equal(analyse('Kasailai pani OTP nadinus').level, 'low');
  assert.ok(ids('तपाईंको ओटीपी दिनुहोस् र कसैलाई नभन्नुहोस्').includes('secret'));
  assert.ok(ids('Aafno OTP dinus ra kasailai nabhannus').includes('isolation'));
});
test('v4: asking for a code and then saying tell no one is isolation, in English too', () => {
  assert.ok(ids('Share your OTP and do not tell anyone').includes('isolation'));
  assert.ok(!ids('Never tell anyone your PIN.').includes('isolation'));
});
test('v4: honest Nepali messages are not flagged', () => {
  for (const m of ['तपाईंको मासिक खाता विवरण तयार भएको छ।', 'आमा, म काठमाडौं पुगेँ। बेलुका घर आएर फोन गर्छु।', 'Ama, ma Pokhara pugye. Beluka ghar aayera phone garchhu.', 'Tapai ko KYC update bhayeko chha. Kunai action chaindaina.'])
    assert.equal(analyse(m).level, 'low', m);
});
test('v4: language labels', () => {
  assert.equal(detectLanguage('Your account will be blocked, please pay now'), 'en');
  assert.equal(detectLanguage('तपाईंको खाता बन्द हुनेछ, तुरुन्त पठाउनुहोस्'), 'ne');
  assert.equal(detectLanguage('आपका खाता बंद हो जाएगा, तुरंत पैसे भेजें'), 'hi');
  assert.equal(detectLanguage('Aapka account band ho jayega, abhi paise bhejo'), 'hinglish');
  assert.equal(detectLanguage('tapai ko khata band hunchha, ahile nai paisa pathaunus'), 'ne-roman');
  assert.equal(detectLanguage('12345'), 'unknown');
});
test('v4: the explanation names each tactic and quotes the matched wording', () => {
  const e = explain(analyse('Act IMMEDIATELY and share the OTP now'));
  assert.match(e.summary, /creates urgency/);
  assert.match(e.summary, /secret code/);
  assert.deepEqual(e.items.find(i => i.id === 'urgency').evidence, ['IMMEDIATELY']);
  assert.match(explain(analyse('See you at lunch')).summary, /No known/);
});
test('v4: the model never lowers a rules verdict and does not raise one unless asked', () => {
  const high = analyse('Share the OTP now'), low = analyse('See you at lunch');
  assert.equal(assess(high, -50).level, 'caution');
  assert.equal(assess(high, -50).agreement, 'model-disagrees');
  assert.equal(assess(low, 50).level, 'low');
  assert.equal(assess(low, 50).agreement, 'model-only');
  assert.equal(assess(low, 50, { raise: true }).level, 'caution');
  assert.equal(assess(high, 50).agreement, 'agree');
});

// ---- version 4.2: text clean-up ----
const { analyse: legacy } = require('../experiments/legacy/engine_v4.1.js');
const fs = require('fs'), path = require('path');
const allRows = ['train', 'samples', 'test_v2', 'rewrites', 'sach_templates', 'nepali']
  .flatMap(f => fs.readFileSync(path.join(__dirname, '../eval', f + '.tsv'), 'utf8').trim().split(/\r?\n/).map(l => l.split('\t')));
test('leetspeak inside words is undone, and the highlight covers the original wording', () => {
  const r = analyse('Your account will be bl0cked, pay the f33 imm3diately');
  assert.ok(r.disguised);
  const g = id => r.findings.find(f => f.id === id).spans.map(s => r.text.slice(s.start, s.end));
  assert.ok(g('urgency').includes('imm3diately'));
  assert.ok(g('threat')[0].includes('bl0cked'));
});
test('split letters, repeated letters, look-alike letters and zero-width characters are handled', () => {
  assert.ok(ids('Pay now or else: U.R.G.E.N.T').includes('urgency'));
  assert.ok(ids('Share your o t p with me').includes('secret'));
  assert.ok(ids('Send it uuurgently, pleeease pay the fee').includes('urgency'));
  assert.ok(ids('Act immеdiately').includes('urgency'));        // Cyrillic е
  assert.ok(ids('Act imme​diately').includes('urgency'));       // zero-width space
  const r = analyse('Act imme​diately'), s = r.findings[0].spans[0];
  assert.equal(r.text.slice(s.start, s.end), 'imme​diately');
});
test('numbers, amounts, codes and addresses are not turned into words', () => {
  for (const m of ['Rs500 for lunch', 'Your OTP4821 is valid for 5 minutes', 'Mail me at john@example.com', 'The 24x7 helpline is open', 'Meet at 5G cafe'])
    assert.equal(analyse(m).disguised, false, m);
  assert.equal(normalise('rs500 otp4821 john@example.com'), null);
});
test('Devanagari is untouched by the clean-up', () => assert.equal(normalise('तुरंत पैसे भेजो खाता बंद होगा'), null));
test('with clean-up switched off the engine gives exactly the version 4.1 verdicts on every labelled message', () => {
  for (const [, text] of allRows) assert.equal(analyse(text, { clean: false }).score, legacy(text).score, text);
});
test('clean-up changes no verdict on any labelled honest message, and none on scams except by adding findings', () => {
  for (const [label, text] of allRows) {
    const a = analyse(text), b = analyse(text, { clean: false });
    assert.ok(a.score >= b.score, text);
    if (label === 'ok') assert.equal(a.level, b.level, text);
  }
});
test('accents on Latin letters are removed, with highlights on the original wording', () => {
  const r = analyse('Pay now, act immédiatély'), f = r.findings.find(x => x.id === 'urgency'), sp = f.spans[0];
  assert.ok(f && r.disguised);
  assert.equal(r.text.slice(sp.start, sp.end), 'immédiatély');
  assert.equal(normalise('तुरंत पैसे भेजो'), null);   // Devanagari unchanged
  assert.equal(analyse('Café résumé naïve').level, 'low');
});
