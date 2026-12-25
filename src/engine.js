/* Satya: rule-based detector of manipulation tactics in English and Hindi messages. */
const TACTICS = [
  { id: 'urgency', label: 'Rushing you', weight: 2, advice: 'Slow down. A real deadline survives a phone call to check it.',
    patterns: [/\b(urgent(ly)?|immediately|right now|within \d+ ?(minutes?|mins?|hours?|hrs?)|expires? (today|tonight|soon)|last chance|before midnight)\b/, /(तुरंत|अभी|आज ही|\d+ ?(मिनट|घंटे) (में|के अंदर))/, /\b(turant|abhi ke abhi|abhi (karo|bhejo|bhej do|jama|transfer|verify|update)|aaj hi|jaldi)\b/, /\b(today|aaj)\b[^.!?\n]{0,40}\b(or|warna|nahi toh)\b/, /\b(urgent|turant)\b/, /(तुरुन्त|तुरन्त|अहिले नै|आजै|छिटो|चाँडै|तत्काल)/, /\b(turunta?|ahile nai|aajai|chito|chadai|tatkal)\b/] },
  { id: 'threat', label: 'Threatening you', weight: 3, advice: 'Fear is the tool here. Contact the organisation on a number you find yourself.',
    patterns: [/\b((will be|has been|is being) (blocked|suspended|disconnected|frozen|deactivated|restricted|locked|terminated)|arrest(ed)?|legal action|warrant|penalty)\b/, /(गिरफ्तार|गिरफ़्तार|बंद (हो|कर) |ब्लॉक|कानूनी कार्रवाई|जुर्माना|काट दी जाएगी)/, /\b(band ho (jayega|jayegi)|block ho (jayega|jayegi)|giraftar)\b/, /\b(warna|nahi toh|otherwise)\b[^.!?\n]{0,40}\b(band|block|ruk|stop|suspend|freeze)\b/, /\b(access|account|service)\b[^.!?\n]{0,25}\b(may|might|will|sakta|jayega)\b[^.!?\n]{0,15}\b(stop|pause|lapse|ruk|band)\b/, /\bcase (is )?(registered|filed) against you\b/, /\b(face|avoid|or else)\b[^.!?\n]{0,15}\bfurther (legal )?action\b/, /(खाता[^।.!?\n]{0,12}(बन्द|ब्लक)[^।.!?\n]{0,6}(हुनेछ|हुन्छ|गरिनेछ)|(ब्लक|निलम्बन|रोक्का) (हुनेछ|गरिनेछ)|कारबाही (हुनेछ|गरिनेछ)|पक्राउ (गरिनेछ|पर्नुहुनेछ))/, /\b(khata|account)\b[^.!?\n]{0,15}\b(band|block) (huncha|hunchha|hunecha|hunechha|hune chha|garincha|garinchha)\b/, /\b(karbahi|karyabahi) (huncha|hunchha|hunecha|hunechha|garincha|garinchha)\b/, /\b(pakrau|giraftar) (parnu|garincha|garinchha|hunuhunchha)\w*/] },
  { id: 'authority', label: 'Claiming authority', weight: 1, advice: 'A name or title in a message proves nothing about the sender.',
    patterns: [/\b(police|cbi|customs|rbi|income tax|trai|cyber ?cell|bank manager|electricity (department|officer)|courier company|customs officer)\b/, /(पुलिस|सीबीआई|आयकर|बिजली विभाग|बैंक अधिकारी|कस्टम)/, /(नेपाल प्रहरी|प्रहरी|साइबर ब्यूरो|साइबर ब्युरो|राष्ट्र बैंक|भन्सार|आन्तरिक राजस्व|बैंक अधिकारी)/, /\b(prahari|cyber bureau|rastra bank|nrb|bhansar|bank officer)\b/] },
  { id: 'secret', label: 'Asking for secrets', weight: 4, advice: 'Never share an OTP, PIN, CVV or password with anyone.',
    patterns: [/\b(share|send|tell|enter|give|forward|bata(o|iye|ye)?|bhej(o|iye|ein)?)\b[^.!?\n]{0,30}\b(otp|pin|cvv|password)\b/, /\b(otp|pin|cvv|password)\b[^.!?\n]{0,30}\b(share|send|tell|enter|give|forward|bata(o|iye|ye)?|bhej(o|iye|ein)?)\b/, /(ओटीपी|OTP|otp|पिन|पासवर्ड)[^।.!?\n]{0,30}(बताएं|बताइए|बताओ|भेजें|भेजो|साझा करें|दर्ज करें)/i, /(ओटीपी|otp|पिन|पासवर्ड|कोड)[^।.!?\n]{0,30}?(दिनुहोस्|पठाउनुहोस्|भन्नुहोस्|बताउनुहोस्|सेयर गर्नुहोस्|हाल्नुहोस्)/, /\b(otp|pin|password|code)\b[^.!?\n]{0,30}?\b(dinus|dinuhos|deu|pathaunus|pathaideu|pathaidinus|bhannus|batainus|share garnus|halnus)\b/],
    safeIfNegated: true },
  { id: 'isolation', label: 'Cutting you off', weight: 4, advice: 'Anyone who tells you to hide this is a reason to tell someone now.',
    patterns: [/\b(do not|don'?t|never) (tell|inform|disconnect|hang up|discuss)\b|\b(keep (this|it) (secret|confidential)|stay on (the )?(call|line|video))\b/, /(किसी (को|से) (भी )?(न|मत|ना) ?(बताएं|बताना|बताइए|बताओ|कहें)|गोपनीय रखें|कॉल (न|मत) काटें)/, /\bkisi ko (mat|na) bata/, /\bkeep (this|it|the matter|this matter) (private|secret|quiet)\b/, /\b(raaz|secret) (rakho|rakhna)\b/, /(कसैलाई\s?(पनि\s?)?(नभन्नुहोस्|नभन्नु|नबताउनुहोस्)|गोप्य राख्नुहोस्|फोन नराख्नुहोस्|कल नकाट्नुहोस्)/, /\bkasailai (pani )?(nabhannus|nabhannu|nabatainus|nabhani)\b/, /\bgopya (rakhnus|rakhnu)\b/, /\b(phone|call) (nakatnus|nakatnu)\b/] },
  { id: 'payment', label: 'Asking for money', weight: 3, advice: 'Do not pay to unlock, verify, clear or release anything.',
    patterns: [/\b(pay|transfer|deposit|send)\b[^.!?\n]{0,40}(₹|\brs\.? ?\d|\binr\b|\b(fee|charge|amount|money|upi)\b)/, /\b(processing|registration|verification|clearance) (fee|charge)\b/, /(₹ ?[\d,]+|रुपये|शुल्क|पैसे)[^।.!?\n]{0,30}(भेजें|भेजो|जमा करें|भुगतान करें|ट्रांसफर करें)/, /\bpaise (bhej|transfer|jama)/, /\b(fee|charge|deposit|amount|funds|payment|joining)\b[^.!?\n]{0,40}\b(bhej\w*|jama kar\w*|transfer kar\w*|bhejna)\b/, /\b(bhej\w*|jama kar\w*|transfer kar\w*)\b[^.!?\n]{0,20}\b(fee|charge|deposit|amount|funds)\b/, /\b(pay|deposit|send)\b[^.!?\n]{0,25}\b(release|processing|verification|joining|starter|registration) (fee|charge|amount)\b/, /\b(deposit|send) (a |the )?(starter|small|initial|first) (amount|deposit)\b/, /\bsend funds\b/, /\b(route|forward|remit|settle|move|shift|wire|transfer|send|pay|deposit)\b[^.!?\n]{0,40}\b(amount|funds?|sum|money|savings|payment|balance|dues)\b[^.!?\n]{0,25}\b(to|into|in) (this|a|the following|another) (new |personal |savings |safe |different |secure |private )?(account|upi|wallet)\b/, /\b(settle|remit|clear)\b[^.!?\n]{0,25}\b(amount|sum|dues|balance|fee|charge)\b/, /\b(send|transfer|pay|settle|remit|forward)\b[^.!?\n]{0,20}\b(requested|required|pending|outstanding) (sum|amount|dues|balance)\b/, /\bpay (the )?(tax|gst|duty)\b/, /(पैसा|रकम|शुल्क|रु\.? ?[\d,०-९]+|रुपैयाँ)[^।.!?\n]{0,30}(पठाउनुहोस्|जम्मा गर्नुहोस्|तिर्नुहोस्|ट्रान्सफर गर्नुहोस्|पठाइदिनुहोस्)/, /\b(paisa|rakam|shulka|fee|charge|amount|rs\.? ?\d+)\b[^.!?\n]{0,30}\b(pathaunus|pathaideu|pathaidinus|jamma garnus|jamma gari|tirnus|transfer garnus)\b/, /\b(pathaunus|pathaideu|jamma garnus)\b[^.!?\n]{0,20}\b(paisa|rakam|shulka|fee|charge)\b/] },
  { id: 'lure', label: 'Promising a reward', weight: 3, advice: 'Prizes you did not enter and guaranteed returns are bait.',
    patterns: [/\b(you('ve| have)? won|lottery|jackpot|lucky winner|guaranteed (returns?|profit|income)|double your money|earn (₹|rs\.? ?)[\d,]+ (daily|per day)|work from home)\b/, /(लॉटरी|इनाम|आपने जीता|पक्का मुनाफा|रोज़? कमाएं|पैसा दोगुना)/, /\b(cash (reward|prize)|reward (reserve|waiting|ready)|selected for (a|an|the)? ?(cash|gift|reward|prize)|loan (turant |instantly )?(is )?(approved?|approve hai)|(earn|kamao)\b[^.!?\n]{0,15}\bfrom home|daily (earning|income))\b/, /(पुरस्कार|इनाम|जित्नुभयो|जित्नुभएको|घरबाटै कमाउ|दैनिक कमाइ|ऋण (तुरुन्त )?स्वीकृत)/, /\b(puraskar|jitnubhayo|jitnu bhayo|ghar baatai? kamau|rin (turunta )?swikrit)\b/] },
  { id: 'link', label: 'Pushing a link or app', weight: 2, advice: 'Do not open it. Type the official address yourself.',
    patterns: [/\b(bit\.ly|tinyurl\.com|t\.co|wa\.me)\/\S+/, /\bhttps?:\/\/\S+/, /\b(install|download)\b[^.!?\n]{0,30}\b(apk|app|anydesk|teamviewer|quicksupport)\b/, /\S+\.apk\b/, /(ऐप|लिंक)[^।.!?\n]{0,20}(डाउनलोड करें|इंस्टॉल करें|क्लिक करें|खोलें)/, /(लिङ्क|लिंक)[^।.!?\n]{0,20}(क्लिक गर्नुहोस्|खोल्नुहोस्|डाउनलोड गर्नुहोस्)|(एप|एप्प)[^।.!?\n]{0,20}(डाउनलोड गर्नुहोस्|इन्स्टल गर्नुहोस्)/, /\b(link|app)\b[^.!?\n]{0,20}\b(click garnus|download garnus|install garnus|kholnus)\b/] },
  { id: 'newnumber', label: 'Claiming a new number', weight: 3, advice: 'Call the person on the number you already have.',
    patterns: [/\b(new number|(friend'?s|another) (number|phone))\b[^\n]{0,60}\b(send|transfer|money|paise|bhej)/, /\bnaya number\b[^\n]{0,60}\b(paise|bhej)/, /नया नंबर[^\n]{0,60}(पैसे|भेज)/, /नयाँ नम्बर[^\n]{0,60}(पैसा|रकम|पठाउ|पठाइ|हजार)/, /\bnaya(n)? number\b[^\n]{0,60}\b(paisa|patha\w*|\d{3,})\b/] },
  { id: 'mistake', label: 'Asking you to return money', weight: 3, advice: 'Check your own bank statement. Let the bank reverse a real mistake.',
    patterns: [/\b(by mistake|wrongly|accidentally)\b[^\n]{0,60}\b(return|send|refund|back)\b/, /\bgalti se\b[^\n]{0,60}\b(wapas|bhej)/, /\b(in error|unexpectedly|erroneously|mistakenly)\b[^.!?\n]{0,60}\b(forward|return|send|refund|back)\b/, /\b(sent|credited|transferred)\b[^.!?\n]{0,30}\b(in error|erroneously|mistakenly)\b/, /गलती से[^\n]{0,60}(वापस|भेज)/, /(गल्तीले|भुलवश)[^\n]{0,60}(फिर्ता|पठाइदिनुहोस्|पठाउनुहोस्)/, /\b(galti ?le|galtile|bhulbasa)\b[^\n]{0,60}\b(pharka\w*|firta|pathai\w*|pathau\w*)\b/] },
  { id: 'invest', label: 'Promising unusual returns', weight: 3, advice: 'Check that the adviser is registered before sending anything.',
    patterns: [/\b\d+ ?% (profit|returns?)\b[^.\n]{0,20}\b(daily|weekly|monthly|every (day|week|month))\b/, /\b(trading|stock tips|crypto|investment) group\b/, /\bearn (₹|rs\.? ?)[\d,]+ per (like|task|review)\b/, /\b(private|vip|premium) (market|trading|stock|crypto|investment)? ?group\b/, /\b(stock|trading) tips?\b|\bnext (market|stock) tips?\b/, /\bportfolio guide\b/, /\b(analyst|expert)\b[^.!?\n]{0,30}\bguide your account\b/, /\b(task|assignment|work)\b[^.!?\n]{0,40}\b(deposit|joining amount|unlock)\b/, /(लगानी समूह|ट्रेडिङ समूह|दैनिक नाफा|पक्का नाफा)/, /\b(lagani (group|samuha)|trading (group|samuha)|pakka nafa|daily nafa)\b/] },
  { id: 'kyc', label: 'Claiming a problem with your account', weight: 2, advice: 'Banks do not ask you to verify or update details through a message. Open your bank\'s own app.',
    patterns: [/\bkyc\b[^.!?\n]{0,30}\b(update|pending|expire[sd]?|verify|karo)\b/, /\b(identity|profile|account) (update|verification)\b/, /\b(update|verify|complete) (your )?(kyc|identity|profile)\b/, /\b(profile|identity) verification\b[^.!?\n]{0,20}\b(karo|complete)\b/, /(केवाईसी|kyc)[^।.!?\n]{0,30}(अपडेट|नवीकरण|प्रमाणित)/] },
  { id: 'parcel', label: 'Claiming a problem with a parcel', weight: 2, advice: 'Couriers do not ask for fees by message. Track the parcel in the courier\'s own app.',
    patterns: [/\b(parcel|courier|package)\b[^.!?\n]{0,30}\b(on hold|hold (hai|kar)|seized|rok (diya|liya)|held|stopped at)\b/, /\b(courier|parcel)\b[^.!?\n]{0,15}\b(issue|problem)\b/, /(पार्सल|कुरियर)[^।.!?\n]{0,30}(रोकिएको|रोकियो|होल्ड|समस्या)/, /\b(parcel|courier)\b[^.!?\n]{0,30}\b(rokiyo|rokieko|hold bhayo|samasya)\b/] },
  { id: 'remote', label: 'Asking for control of your phone', weight: 4, advice: 'A screen-sharing app lets a stranger see your banking. Do not install it.',
    patterns: [/\b(install|download)\b[^.!?\n]{0,30}\b(anydesk|teamviewer|quicksupport|remote support)\b/, /(anydesk|teamviewer|एनीडेस्क)[^।.!?\n]{0,30}(इन्स्टल|डाउनलोड)/] },
];

const NEGATION = /(नदिनु|नपठाउ|नभन्नु|नगर्नु|कहिल्यै|\b(nadinu|napathau|nabhannu|nagarnu)\w*|\b(kahile|kahilei)\b|\b(never|do not|don'?t|will not|won'?t|mat|na)\b|(^|\s)(न|ना|मत|नहीं)(\s|$))/;

// "Never share your OTP" is a warning, not a request: look for negation in the same clause.
function negated(text, start, end) {
  const head = text.slice(0, start).split(/[.!?;,\n।]/).pop();
  return NEGATION.test(head + text.slice(start, end));
}

// "Thanks for the transfer of Rs 500" or "I will send it tomorrow" is not a request. Only words directly
// around the matched phrase count, so a stray "thank you" or "tomorrow" cannot hide a real request.
const NOT_ASKING_BEFORE = /(\b(thanks|thank you) for (the |your )?|\b(i will|i'll|i shall) )$/;
const NOT_ASKING_AFTER = /^ ?(kar )?(dunga|dungi|doonga|doongi|diya)\b/;

// Fees and bills in ordinary settings ("the school trip", "rent", "the official app") are not enough on their own.
const EVERYDAY = /\b(school|tuition|college|class|rent|landlord|emi|society|maintenance|electricity bill|water bill|portal|official app)\b/;

// ...unless the same clause also shows a scam cue: a new or personal payee, a threat, or a rush.
const SCAM_CUE = /\b(new|personal|another|different|unknown|safe) (account|upi|number|wallet)\b|\b(blocked|suspended|disconnected|restricted|locked|frozen|terminated|deactivated)\b|\b(immediately|urgent(ly)?|right now|unless|or else)\b|@[a-z]+\b|https?:\/\//;

const SECRET_WORD = /(otp|pin|cvv|password|ओटीपी|पिन|पासवर्ड)/;
function clause(text, start, end) {
  return text.slice(0, start).split(/[.!?;\n।]/).pop() + text.slice(start, end) + text.slice(end).split(/[.!?;\n।]/)[0];
}

// ---- Text clean-up (version 4.2) -------------------------------------------------------------------------------
// People disguise words: "urg3nt", "u.r.g.e.n.t", "uuurgent", Cyrillic "а" for Latin "a", zero-width characters.
// normalise() builds a cleaned copy of the (already lower-cased) text and a map from every cleaned character back
// to its place in the original, so highlights still point at the original wording. It never changes meaning for
// Devanagari. It does NOT fix typos or deleted letters. Rules run on both the original and the cleaned copy.
const CONFUSABLES = { 'а': 'a', 'е': 'e', 'о': 'o', 'р': 'p', 'с': 'c', 'х': 'x', 'у': 'y', 'і': 'i', 'ј': 'j', 'ѕ': 's', 'һ': 'h', 'ԁ': 'd', 'ɡ': 'g',
  'α': 'a', 'ο': 'o', 'ρ': 'p', 'ι': 'i', 'ν': 'v', 'τ': 't', 'κ': 'k', 'ε': 'e', 'υ': 'u', 'ı': 'i' };
const LEET = { '@': 'a', '4': 'a', '0': 'o', '1': 'i', '3': 'e', '5': 's', '$': 's', '7': 't' };
const ZERO_WIDTH = new Set(['​', '‌', '‍', '⁠', '﻿', '­']);
const isLat = c => c !== undefined && c >= 'a' && c <= 'z';
function normalise(lower) {
  let s = lower, map = Array.from({ length: lower.length }, (_, i) => i);
  const pass = fn => { const out = [], om = []; fn(s, (ch, i) => { out.push(ch); om.push(map[i]); }); s = out.join(''); map = om; };
  // 1. width forms, look-alike letters inside Latin words, invisible characters next to Latin letters
  const wordHasLatin = new Array(s.length).fill(false);
  for (const m of s.matchAll(/\S+/g)) if (/[a-z]/.test(m[0])) wordHasLatin.fill(true, m.index, m.index + m[0].length);
  pass((t, emit) => {
    for (let i = 0; i < t.length; i++) {
      let ch = t[i];
      if (ZERO_WIDTH.has(ch)) { if (isLat(t[i - 1]) || isLat(t[i + 1])) continue; emit(ch, i); continue; }
      const d = ch.normalize('NFD');                          // "á" -> "a"; only Latin letters, never Devanagari
      if (d.length > 1 && /^[a-z][\u0300-\u036f]+$/.test(d)) { emit(d[0], i); continue; }
      const nk = ch.normalize('NFKC');
      if (nk.length === 1 && nk !== ch) ch = nk.toLowerCase().length === 1 ? nk.toLowerCase() : ch;
      else if (CONFUSABLES[ch] && wordHasLatin[i]) ch = CONFUSABLES[ch];
      emit(ch, i);
    }
  });
  // 2. digits and symbols standing in for letters, only when they sit inside a word ("p@ssw0rd", "urg3nt");
  //    "rs500", "otp4821", e-mail addresses and UPI handles are left alone
  pass((t, emit) => {
    for (let i = 0; i < t.length;) {
      if (!LEET[t[i]]) { emit(t[i], i); i++; continue; }
      let j = i; while (j < t.length && LEET[t[j]]) j++;
      const tokStart = t.lastIndexOf(' ', i) + 1, tokEnd = (k => k < 0 ? t.length : k)(t.indexOf(' ', j));
      const tok = t.slice(tokStart, tokEnd);
      const skip = /https?:|www\.|[a-z0-9._-]{3,}@[a-z]{3,}/.test(tok);
      const alnum = c => c !== undefined && /[a-z0-9]/.test(c);
      // inside a word, or at its start or end when the rest of the word has no other digits ("f33", "0tp")
      const swap = j - i <= 2 && !skip && ((isLat(t[i - 1]) && isLat(t[j])) ||
        (!/[2689]/.test(tok) && ((isLat(t[i - 1]) && !alnum(t[j])) || (!alnum(t[i - 1]) && isLat(t[j])))));
      for (let k = i; k < j; k++) emit(swap ? LEET[t[k]] : t[k], k);
      i = j;
    }
  });
  // 3. three or more of the same letter in a row become one ("uuurgent", "pleeease")
  pass((t, emit) => { for (let i = 0; i < t.length; i++) { if (isLat(t[i]) && t[i] === t[i - 1] && t[i] === t[i + 1]) continue; if (isLat(t[i]) && t[i] === t[i - 1] && t[i] === t[i - 2]) continue; emit(t[i], i); } });
  // 4. punctuation inside a word ("u.r.g.e.n.t", "bl-ocked")
  const addressy = new Array(s.length).fill(false);              // links and e-mail addresses keep their punctuation
  for (const m of s.matchAll(/\S+/g)) if (/https?:|www\.|@|\.[a-z]{2,}\//.test(m[0])) addressy.fill(true, m.index, m.index + m[0].length);
  pass((t, emit) => { for (let i = 0; i < t.length; i++) { if ('.-_*'.includes(t[i]) && !addressy[i] && isLat(t[i - 1]) && isLat(t[i + 1])) continue; emit(t[i], i); } });
  // 5. three or more single letters separated by single spaces ("o t p", "u r g e n t")
  const drop = new Set();
  for (const m of s.matchAll(/(?<![a-z])[a-z]( [a-z]){2,}(?![a-z])/g)) for (let k = 1; k < m[0].length; k += 2) drop.add(m.index + k);
  if (drop.size) pass((t, emit) => { for (let i = 0; i < t.length; i++) if (!drop.has(i)) emit(t[i], i); });
  return s === lower ? null : { text: s, map };
}

// One scan of a lower-cased text: {tactic id -> spans}. Spans are [start, end) in the text that was scanned.
function scan(lower) {
  const found = new Map();
  let secretRequested = false;           // a real request for a code, so "tell no one" next to it is isolation
  for (const t of TACTICS) {
    const spans = [];
    for (const p of t.patterns) {
      for (const m of lower.matchAll(new RegExp(p.source, 'g'))) {
        const start = m.index, end = start + m[0].length;
        if (t.safeIfNegated && negated(lower, start, end)) continue;
        // "Never tell anyone your OTP" is ordinary safety advice, not isolation.
        if (t.id === 'isolation' && SECRET_WORD.test(clause(lower, start, end)) && !secretRequested) continue;
        if (t.id === 'payment' && EVERYDAY.test(clause(lower, start, end)) && !SCAM_CUE.test(clause(lower, start, end))) continue;
        if (t.id === 'payment' && (NOT_ASKING_BEFORE.test(lower.slice(0, start)) || NOT_ASKING_AFTER.test(lower.slice(end)))) continue;
        spans.push({ start, end });
      }
    }
    if (t.id === 'secret' && spans.length) secretRequested = true;
    if (spans.length) found.set(t.id, spans);
  }
  return found;
}

function analyse(message, { clean = true } = {}) {
  const text = String(message).normalize('NFC');
  // toLowerCase() is not length-preserving for every character ("İ" becomes two), which would shift every
  // highlight after it. Lowercase one character at a time and keep any character whose length would change.
  const lower = Array.from(text, ch => { const l = ch.toLowerCase(); return l.length === ch.length ? l : (ch === 'İ' ? 'i' : ch); }).join('');
  const original = scan(lower), merged = new Map([...original].map(([id, sp]) => [id, sp.slice()])), viaClean = new Set();
  const norm = clean ? normalise(lower) : null;
  if (norm) {
    for (const [id, sp] of scan(norm.text)) {
      const mapped = sp.map(x => ({ start: norm.map[x.start], end: norm.map[x.end - 1] + 1 }));
      const have = merged.get(id) || [];
      const fresh = mapped.filter(x => !have.some(h => x.start < h.end && h.start < x.end));
      if (!fresh.length) continue;
      if (!original.has(id)) viaClean.add(id);
      merged.set(id, have.concat(fresh).sort((a, b) => a.start - b.start));
    }
  }
  const findings = TACTICS.filter(t => merged.has(t.id)).map(t => {
    const f = { id: t.id, label: t.label, advice: t.advice, weight: t.weight, spans: merged.get(t.id) };
    if (viaClean.has(t.id)) f.viaCleanup = true;       // found only after undoing disguised spelling
    return f;
  });
  const score = findings.reduce((s, f) => s + f.weight, 0);
  const level = score >= 6 ? 'high' : score >= 3 ? 'caution' : 'low';
  return { text, score, level, findings, language: detectLanguage(text), disguised: viaClean.size > 0 };
}


// Language guess from the script and a few marker words. It is a heuristic for labelling and explanation;
// the rules above do not depend on it. Hindi and Nepali share the Devanagari script and many words.
const MARKERS = {
  ne: ['छ', 'छन्', 'हुन्छ', 'हुनेछ', 'गर्नुहोस्', 'तपाईं', 'तपाईँ', 'तपाईंको', 'तपाईँको', 'मलाई', 'हामी', 'पठाउनुहोस्', 'भन्नुहोस्', 'दिनुहोस्', 'तिर्नुहोस्', 'गरिनेछ', 'अहिले', 'भएको', 'हुनुभयो', 'नदिनुहोस्', 'नभन्नुहोस्'],
  hi: ['है', 'हैं', 'आप', 'आपका', 'आपको', 'करें', 'कीजिए', 'किया', 'जाएगा', 'जाएगी', 'मैं', 'हूँ', 'हूं', 'रहा', 'रही', 'नहीं', 'तुरंत', 'बताएं', 'भेजें', 'करो', 'और'],
  neRoman: ['cha', 'chha', 'chhan', 'chan', 'huncha', 'hunchha', 'hunecha', 'garnus', 'garnuhos', 'tapai', 'tapaiko', 'tapailai', 'pathaunus', 'pathaideu', 'dinus', 'dinuhos', 'bhannus', 'nabhannus', 'nadinus', 'haina', 'ahile', 'malai', 'hami', 'kasailai', 'khata', 'rakam', 'turunta', 'galtile', 'ra'],
  hinglish: ['hai', 'hain', 'aap', 'aapka', 'aapko', 'karo', 'kijiye', 'hoga', 'jayega', 'jayegi', 'nahi', 'mein', 'ka', 'ki', 'ke', 'bhejo', 'bhej', 'paise', 'abhi', 'turant', 'karein', 'kya', 'hoon', 'main', 'mera', 'aur'],
  en: ['the', 'your', 'you', 'is', 'are', 'to', 'and', 'will', 'please', 'this', 'that', 'be', 'of', 'for', 'now', 'not', 'with', 'on', 'it', 'have', 'has', 'we', 'i'],
};
function detectLanguage(message) {
  const text = String(message).normalize('NFC').toLowerCase();
  const dev = (text.match(/[ऀ-ॿ]/g) || []).length, latin = (text.match(/[a-z]/g) || []).length;
  if (dev + latin === 0) return 'unknown';
  const tokens = new Set(text.split(/[\s।,.!?;:'"()\-/]+/).filter(Boolean));
  const hits = k => MARKERS[k].filter(w => tokens.has(w)).length;
  if (dev >= latin) {
    const ne = hits('ne'), hi = hits('hi');
    return ne > hi ? 'ne' : hi > ne ? 'hi' : 'devanagari';   // 'devanagari' = Hindi or Nepali, not told apart
  }
  const en = hits('en'), hl = hits('hinglish'), nr = hits('neRoman');
  const top = Math.max(en, hl, nr);
  if (top === 0) return dev ? 'devanagari' : 'unknown';
  if (dev > 0) return 'mixed';
  const leaders = [['en', en], ['hinglish', hl], ['ne-roman', nr]].filter(([, n]) => n === top);
  return leaders.length === 1 ? leaders[0][0] : 'mixed';
}

// What each tactic means in a sentence, for the explanation.
const WHY = {
  urgency: 'creates urgency', threat: 'threatens consequences such as a blocked account or arrest', authority: 'claims to be an official body',
  secret: 'asks for a secret code or password', isolation: 'tells you to keep it from other people', payment: 'asks you to send money',
  lure: 'promises a reward or easy income', link: 'pushes a link or an app', newnumber: 'says it is a new number and asks for money',
  mistake: 'asks you to return money "sent by mistake"', invest: 'promises unusual investment returns', remote: 'asks to control your phone',
  kyc: 'claims a problem with your account', parcel: 'claims a problem with a parcel',
};
function explain(result) {
  const items = result.findings.map(f => ({ id: f.id, label: f.label, why: WHY[f.id] || f.label, advice: f.advice, weight: f.weight,
    evidence: [...new Set(f.spans.map(s => result.text.slice(s.start, s.end)))] }));
  const ph = items.map(i => i.why);
  const list = ph.length > 1 ? ph.slice(0, -1).join(', ') + ' and ' + ph[ph.length - 1] : ph[0];
  const summary = items.length ? `This message ${list}.` : 'No known manipulation tactic was found in this message.';
  return { summary, items };
}

if (typeof module !== 'undefined') module.exports = { analyse, TACTICS, detectLanguage, explain, normalise };
