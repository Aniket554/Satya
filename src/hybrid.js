/* Hybrid decision: the rule engine decides; the trained model is a second opinion that is reported explicitly.
   - By default the model never changes the verdict. On the 120 messages in eval/ it caught no scam the rules
     missed, and letting it raise "low" to "caution" added 6 to 10 false alarms (see README, version 4).
   - Pass { raise: true } to let a strong model lean (log-odds >= margin) raise "low" to "caution" (labelled model-only).
   - The model can never lower a rules verdict. Agreement and disagreement are returned either way.
   `modelLogOdds` comes from the classifier (above 0 leans scam). It is not a calibrated probability. */
const HYBRID_MARGIN = 6;
function assess(analysis, modelLogOdds, { margin = HYBRID_MARGIN, raise = false } = {}) {
  const leans = modelLogOdds >= margin ? 'scam' : modelLogOdds <= -margin ? 'not scam' : 'unsure';
  const rulesFlag = analysis.level !== 'low';
  let level = analysis.level, agreement = 'rules-only', note = '';
  if (rulesFlag && leans === 'scam') { agreement = 'agree'; note = 'The rules and the trained model both point to a scam.'; }
  else if (rulesFlag && leans === 'not scam') { agreement = 'model-disagrees'; note = 'The rules found manipulation tactics, but the trained model leans the other way. Its training data is small, so the rules decide; read the reasons yourself.'; }
  else if (!rulesFlag && leans === 'scam') {
    agreement = 'model-only';
    if (raise) level = 'caution';
    note = 'No known tactic matched, but the trained model leans scam. That is weak evidence' + (raise ? '; the verdict was raised to "be careful".' : ' and does not change the verdict; check the message another way.');
  }
  return { level, rulesLevel: analysis.level, model: { logOdds: modelLogOdds, leans }, agreement, note };
}
if (typeof module !== 'undefined') module.exports = { assess, HYBRID_MARGIN };
