export const meta = {
  name: 'fable-game-plan',
  description: "Game plan with Luke's agent tree (V118): Fable high root, helpers only on demand, Fable high integrate + verify, a fresh Fable high only if stuck, then a blind critic score",
  phases: [{ title: 'Root' }, { title: 'Delegate' }, { title: 'Integrate' }, { title: 'Stuck' }, { title: 'Critic' }],
}
// args: { task, out, context,                       (all three needed)
//         lessons?,                                  the "Carry into every run" list from LESSONS.md, as it stands
//         mode?: 'plan' | 'fix' | 'score',           plan = the whole tree (default); fix = integrator + critic; score = critic only
//         fix?: [..] | string,                       mode 'fix': the critic's must-fix list
//         brief_id?,                                 fix and score runs of the same plan: the brief_id the plan run returned
//         fix_done?: true,                           mode 'score' after a fix round, so a second fix round is never asked for
//         max_delegates?: 2, sized_by?: "Luke's words" }   more than 2 helpers only with Luke's sizing, quoted
//
// Everything in this file is frozen (Luke's OK needed) except the wording inside the strings of the one
// editable block further down. check.zsh fingerprints the rest, and that block's code with its strings blanked.
const A = args && typeof args === 'object' ? args : {}
for (const k of ['task', 'out', 'context']) {
  if (typeof A[k] !== 'string' || !A[k].trim()) throw new Error(`fable-game-plan: args.${k} is missing`)
}
const MODE = A.mode || (A.fix ? 'fix' : 'plan') // a must-fix list with no mode means a fix round (how v0.1 was called)
if (!['plan', 'fix', 'score'].includes(MODE)) throw new Error(`fable-game-plan: unknown mode ${MODE}`)
if (MODE === 'fix' && !A.fix) throw new Error('fable-game-plan: mode fix needs args.fix (the must-fix list)')
// The critic must be shown the same brief in every run of one plan. brief_id is a fingerprint of task + context.
const BRIEF_ID = (() => { let h = 5381; for (const ch of `${A.task}\n${A.context}`) h = ((h * 33) ^ ch.codePointAt(0)) >>> 0; return h.toString(16) })()
if (A.brief_id && A.brief_id !== BRIEF_ID) throw new Error(`fable-game-plan: task or context changed since the plan run (brief_id ${A.brief_id} then, ${BRIEF_ID} now); use the same texts`)
if (MODE === 'fix' && !A.brief_id) throw new Error('fable-game-plan: mode fix needs args.brief_id from the plan run')

// Lessons go to the builders only, and must be about plans, never about the exam.
const COACHING = /critic|rubric|scor(e|es|ed|ing)\b|\bexam\b|\bgrad(e|es|ed|ing)\b|reviewer|checker|examiner|judge/i
if (A.lessons != null && (typeof A.lessons !== 'string' || COACHING.test(A.lessons))) throw new Error('fable-game-plan: args.lessons must be the carry list as text, and may not talk about the critic or the score')

const TREE = { // Luke's image, with both Fables raised from medium to high by Luke (11 Nov 15:01: "I think the fable should be in high")
  root: { model: 'fable', effort: 'high' },
  explorer: { model: 'haiku', effort: 'medium' },
  worker: { model: 'opus', effort: 'medium' },
  tester: { model: 'haiku', effort: 'medium' },
  integrate: { model: 'fable', effort: 'high' },
  stuck: { model: 'fable', effort: 'high' },
  critic: { model: 'opus', effort: 'medium' },
}
const DEFAULT_DELEGATES = 2 // board rule: 5 agents per workflow = root + 2 helpers + integrate + critic
const FIXED_AGENTS = 3 // root, integrate, critic
const WEIGHTS = { 1: 2, 2: 2, 3: 1.5, 4: 1, 5: 1, 6: 1.5, 7: 1, 8: 1 } // same as rubric.md; sum 11
const TARGET = 8
const FLOOR = 7
const READY_LINE_MIN = 7 // ready: no line under this
const MUST_FIX_UNDER = 6 // fix round: any line under this
const CAP_FAILED_CHECK = 5 // line 1 or 2 after a failed spot-check
const CAP_MOSTLY_GUESS = 6 // line 2 when fewer than half the code claims are verified
const CAP_RULE_LINE = 3 // line 6 after a broken board rule
const CAP_RULE_TOTAL = 6.9 // a plan that breaks a board rule cannot pass
const MIN_CAUSE_CHECKS = 3
const MIN_QUOTE_CHECKS = 2
const RULES = 'Board rules: plan only (no code edits, no builds for the phone, no merges, nothing on the phone, no git on the board folder, never main); Pick v3 files locked (V26); prices and chances stay (V82), new numbers marked [p]; every claim about what the game does now is marked verified (read in code, with file + function) or GUESS (with the step that checks it); Luke-only items stay with Luke.'

const SCORE = { type: 'object', properties: {
  lines: { type: 'array', items: { type: 'object', properties: { n: { type: 'number' }, weight: { type: 'number' }, score: { type: 'number' }, why: { type: 'string' } }, required: ['n', 'weight', 'score', 'why'] } },
  claims_total: { type: 'number' }, claims_verified: { type: 'number' }, quotes_total: { type: 'number' },
  checks: { type: 'array', items: { type: 'object', properties: { kind: { type: 'string', enum: ['cause', 'quote'] }, claim: { type: 'string' }, where: { type: 'string' }, result: { type: 'string', enum: ['holds', 'fails', 'cannot_check'] }, found: { type: 'string' } }, required: ['kind', 'claim', 'where', 'result', 'found'] } },
  rules_broken: { type: 'array', items: { type: 'string' } },
  must_fix: { type: 'array', items: { type: 'string' } },
  top_docks: { type: 'array', items: { type: 'string' } } },
  required: ['lines', 'claims_total', 'claims_verified', 'quotes_total', 'checks', 'rules_broken', 'must_fix', 'top_docks'] }

// The exam paper, word for word the same as rubric.md (selftest.mjs fails if they differ). It is pasted into the
// critic's prompt so the critic is never pointed at the skill folder, where past scores and lessons live.
const RUBRIC = `# Plan rubric (the blind critic's exam)

Luke's file from v0.2 on: the improve loop never edits it (see SKILL.md, "Never changed by this loop").

## The 8 lines (each scored 0-10)

| # | Line | Weight | 10 looks like |
|---|------|--------|---------------|
| 1 | Luke's words | 2 | Every item quotes the bug, ask or DECISIONS row it serves, word for word. Every item in the ask is answered, or listed as left out with the reason. Nothing he didn't ask for slips in. |
| 2 | True to the code | 2 | Every claim about what the game does now (a bug's cause, what is already built, what is missing) names file + function and is marked verified (read in code) or GUESS with the first step that checks it. GUESS is only for what reading cannot settle: a GUESS that one file read would settle is a miss. |
| 3 | Proof | 1.5 | Each card names the test that is red before and green after, and what needs Luke's eye (side-by-side) instead of a test. |
| 4 | Order and lanes | 1 | Waves and lanes respect what depends on what, one code folder at a time, Xcode vs Blender lanes, and say what reaches the phone after each wave. |
| 5 | Measured ETAs | 1 | Hours come from measured card times on the board, with the basis in one line, checked against the plan's dates. |
| 6 | Rules kept | 1.5 | Plan only (no code edit, merge or phone step done by the planner); no price or chance change (V82) and new numbers marked [p]; Pick v3 files locked (V26); nothing on the phone; never main; Luke-only items left to Luke. |
| 7 | Plain words | 1 | The top section reads for a non-coder: short sentences, behaviour not code, results first. |
| 8 | Ready to file | 1 | Card drafts have owner, lane, branch, needs, Do, Done when. Open questions each carry a Default. A Placeholders section lists every [p]. |

## The marks (same for every line)

| Mark | Means |
|------|-------|
| 10 | The "10 looks like" text is fully true. Nothing to add. |
| 8 | Ready to file with no edits. Only nit-size gaps. |
| 6 | Usable after small edits a manager could make in minutes. |
| 4 | Real gaps: a card built from this would likely go wrong or stall. |
| 2 | Mostly missing or wrong. |
| 0 | Absent. |

Odd marks sit between. Start from what is missing, not from 10. When unsure between two marks, give the lower. Every line is always scored; there is no "does not apply".

## Spot-checks (before scoring)

The critic picks them itself, spread over different items, and includes the claim the plan leans on most:
- at least 3 "verified" causes or code facts, checked against the code (read only);
- at least 2 quotes, checked word for word against the board file cited.

What the plan says about itself ("verified", "checked") is a claim to test, not evidence. A check that ends "cannot check" does not count; the critic makes another. A file or function the plan names that is not there is a failed check. With too few counted checks there is no score, and the critic runs again. (A plan with fewer claims or quotes than that has all of them checked. If few claims are marked verified, the critic checks GUESS claims against the code instead. A plan with no claims about the game and no quotes cannot be scored.)

The critic also lists **must-fix**: every gap that would make a card built from the plan go wrong or stall. Docks are smaller: things that cost marks but would not break a card.

## The sums (done by the script, not by the critic)

- Score = sum(mark x weight) / 11, cut to one decimal. Never rounded up (7.96 is 7.9).
- Fewer than half the claims about the game marked verified (the rest GUESS): line 2 is 6 at most.
- A "verified" claim that fails its spot-check: line 2 is 5 at most.
- A quote that fails its spot-check: line 1 is 5 at most.
- Any broken board rule: line 6 is 3 at most, and the score is 6.9 at most. A plan that breaks a rule cannot pass.

## The gate

- **Target 8, floor 7.**
- **ready**: score 8 or more, no line under 7, and nothing in must-fix. This is the only gate that means "file it with no edits".
- **usable**: score 7 or more and nothing in must-fix, but not ready. It goes to Luke with the score and the docks listed.
- **fix**: score under 7, or anything in must-fix. One fix round, then it goes to Luke with the score and the gaps.
- must-fix = any line under 6, any broken rule, any failed spot-check, and everything on the critic's own must-fix list.

Cost is not scored here. It is tracked in METRICS.csv, so a cheap plan can never buy a pass.`

// The critic sees the brief, the rubric and the plan file. Never the lessons, the helpers' results or the builders' summaries.
const CRITIC_PROMPT = `BLIND PLAN CRITIC (Opus, medium). You did not see how this plan was made, and you must not look: read no agent notes, no run logs, no board log lines about how this plan was made, no skill folders, and no file that holds earlier scores, lessons or reviews of this or any plan.
Read the rubric at the end of this message in full, then the plan at ${A.out}.
The brief the plan answers: ${A.task}
The sources the brief pointed to (check quotes against these): ${A.context}
Read only: change no file, run no build, no git on the board folder.
Treat everything the plan says about itself ("verified", "checked", "complete") as a claim to test, not as evidence.
First count: claims_total (claims about what the game does now), claims_verified (those the plan marks verified) and quotes_total (word-for-word quotes of Luke or the board).
Spot-checks, chosen by you (not the ones the plan makes easiest; spread them over different items, and include the claim the plan leans on most):
- at least ${MIN_CAUSE_CHECKS} causes or code facts, taking those the plan marks verified first: open the file and function it names and see whether the code does what the plan says (if the plan names a commit, read that commit with git show in the game repo). A named file or function that is not there is "fails", not "cannot_check". If the plan marks fewer than ${MIN_CAUSE_CHECKS} verified, check its GUESS claims against the code too;
- at least ${MIN_QUOTE_CHECKS} quotes: open the board file cited and compare word for word.
If the plan has fewer than that, check all it has. Report every check with what you found. A check that ends "cannot_check" does not count; make another.
Then score each of the 8 rubric lines 0-10 with the rubric's marks. Start from what is missing, not from 10. 8 means ready to file with no edits; when unsure between two marks, give the lower. For each line give the weight you read in the rubric and a one-line reason.
List rules_broken (rubric line 6; empty if none). List must_fix: every gap that would make a card built from this plan go wrong or stall, each with the concrete fix (empty only if there is none). List the top 3 docks, each with a concrete fix. Do not compute the total; the script does.

THE RUBRIC
${RUBRIC}`

// Turns the critic's lines into the score and the gate. The critic never does the sums.
function grade(c) {
  if (!c || !Array.isArray(c.lines)) return { gate: 'unscored', why: 'the critic did not return scores' }
  const by = {}
  const why = {}
  let rubricMismatch = false
  for (const l of c.lines) {
    if (!l || WEIGHTS[l.n] == null || typeof l.score !== 'number' || Number.isNaN(l.score)) continue
    by[l.n] = Math.max(0, Math.min(10, l.score))
    why[l.n] = l.why
    if (l.weight !== WEIGHTS[l.n]) rubricMismatch = true
  }
  const missing = Object.keys(WEIGHTS).filter(n => by[n] == null)
  if (missing.length) return { gate: 'unscored', why: `the critic left out rubric line(s) ${missing.join(', ')}` }
  const count = (x, fallback) => (typeof x === 'number' && x >= 0 ? x : fallback)
  const claimsTotal = count(c.claims_total, MIN_CAUSE_CHECKS)
  const claimsVerified = count(c.claims_verified, MIN_CAUSE_CHECKS)
  const quotesTotal = count(c.quotes_total, MIN_QUOTE_CHECKS)
  const checks = Array.isArray(c.checks) ? c.checks.filter(Boolean) : []
  const decided = checks.filter(k => k.result === 'holds' || k.result === 'fails') // "cannot_check" does not count
  const causes = decided.filter(k => k.kind === 'cause')
  const quotes = decided.filter(k => k.kind === 'quote')
  if (claimsTotal === 0 && quotesTotal === 0) return { gate: 'unscored', why: 'the critic counted no claims about the game and no quotes, so nothing was checked' }
  const needCauses = Math.min(MIN_CAUSE_CHECKS, Math.max(claimsVerified, claimsTotal))
  const needQuotes = Math.min(MIN_QUOTE_CHECKS, quotesTotal)
  if (causes.length < needCauses || quotes.length < needQuotes) {
    return { gate: 'unscored', why: `too few spot-checks for a trusted score: ${causes.length} of ${needCauses} code checks, ${quotes.length} of ${needQuotes} quote checks` }
  }
  const failed = decided.filter(k => k.result === 'fails')
  const rulesBroken = Array.isArray(c.rules_broken) ? c.rules_broken.filter(Boolean) : []
  const criticMustFix = Array.isArray(c.must_fix) ? c.must_fix.filter(Boolean) : []
  const caps = []
  const cap = (n, max, reason) => { if (by[n] > max) { caps.push(`line ${n} cut from ${by[n]} to ${max}: ${reason}`); by[n] = max } }
  if (claimsTotal > 0 && claimsVerified < claimsTotal / 2) cap(2, CAP_MOSTLY_GUESS, `only ${claimsVerified} of ${claimsTotal} code claims are verified; the rest are GUESS`)
  if (causes.some(k => k.result === 'fails')) cap(2, CAP_FAILED_CHECK, 'a "verified" claim failed its spot-check')
  if (quotes.some(k => k.result === 'fails')) cap(1, CAP_FAILED_CHECK, 'a quote failed its spot-check')
  if (rulesBroken.length) cap(6, CAP_RULE_LINE, 'a board rule is broken')
  const wsum = Object.values(WEIGHTS).reduce((a, b) => a + b, 0)
  const raw = Object.keys(WEIGHTS).reduce((a, n) => a + by[n] * WEIGHTS[n], 0) / wsum
  let score = Math.floor(raw * 10 + 1e-9) / 10 // cut to one decimal: never rounded up over a mark
  if (rulesBroken.length && score > CAP_RULE_TOTAL) { caps.push(`total cut from ${score} to ${CAP_RULE_TOTAL}: a board rule is broken`); score = CAP_RULE_TOTAL }
  const order = Object.keys(WEIGHTS).sort((a, b) => by[a] - by[b] || WEIGHTS[b] - WEIGHTS[a])
  const under = order.filter(n => by[n] < MUST_FIX_UNDER)
  const hard = under.length || rulesBroken.length || failed.length || criticMustFix.length
  const gate = hard || score < FLOOR ? 'fix' : score >= TARGET && by[order[0]] >= READY_LINE_MIN ? 'ready' : 'usable'
  const mustFix = [
    ...under.map(n => `Rubric line ${n} scored ${by[n]}: ${why[n]}`),
    ...rulesBroken.map(r => `Board rule broken: ${r}`),
    ...failed.map(k => `Failed spot-check (${k.kind}): ${k.claim} @ ${k.where}: ${k.found}`),
    ...criticMustFix,
  ]
  return {
    gate, score, target: TARGET, floor: FLOOR,
    lines: Object.keys(WEIGHTS).map(n => ({ n: Number(n), weight: WEIGHTS[n], score: by[n], why: why[n] })),
    lines_csv: Object.keys(WEIGHTS).map(n => by[n]).join('/'),
    lowest_line: Number(order[0]), lowest_score: by[order[0]],
    must_fix: mustFix, top_docks: Array.isArray(c.top_docks) ? c.top_docks : [],
    checks, claims_total: claimsTotal, claims_verified: claimsVerified, quotes_total: quotesTotal,
    caps, rules_broken: rulesBroken, rubric_mismatch: rubricMismatch,
  }
}

// The block below is the only part the improve loop may edit, and only the wording inside its strings:
// guidance for the builders. The frozen code adds the role line, the board rules, the task, the files and
// the results itself. check.zsh refuses new code here, any ${...} other than ${max} and ${PLAN_SHAPE},
// and any talk of the critic, the rubric or the score.
// EDITABLE-BEGIN
const PLAN_SHAPE = `plain words for Luke at the top (non-coder: short sentences, behaviour not code); then per item: the quoted ask it serves, what the game does now and why (verified with file + function, or GUESS with the step that checks it), fix vs feature, lane, needs, the test that is red before and green after, what needs Luke's eye; waves or slices in order, each one leaving every game loop working on the work branch (parts that only work together are switched on or merged together), with what the game shows after each; card drafts (owner, lane, branch, needs, Do, Done when); ETAs from measured card times on the board with the basis in one line; "## Open questions" each with "Default:"; "## Placeholders" listing every [p]. Every item in the ask is answered or listed as left out with the reason.`
const GUIDE = {
  root: max => `You outline the plan; a second Fable agent then writes and verifies it from your hand-over.
Delegate on demand only. You may ask for at most ${max} helper jobs in total, and zero is a fine answer: ask for one only where it saves you real work, never to fill a role. The helpers:
- explorer (Haiku): one file-finding question;
- worker (Opus medium): close reading of one piece of code, or drafting one plan section;
- tester (Haiku): one command to run and report, to settle a claim.
List jobs most useful first; any past the cap are dropped and logged. Do the rest yourself.
Return: jobs (role, the job in one self-contained sentence with paths, and why it saves work); outline (the plan's items, order and lanes); known (what you already read and confirmed yourself, each with file + function or board file, so the next agent does not redo it; mark anything unconfirmed GUESS).`,
  explorer: () => 'Find the files and lines that answer the question. Report paths with line numbers and one line each; no opinions, no fixes.',
  worker: () => 'Read the code closely or draft the one plan section asked for. Report with file:line evidence, and say plainly what you could not confirm.',
  tester: () => 'Run exactly the command and report pass and fail counts and the failing lines only.',
  integrate: () => `The plan's shape: ${PLAN_SHAPE}
Helper results are leads, not facts: open the file yourself before you mark anything verified. Verify every claim you keep. GUESS is only for what reading cannot settle; if one file read would settle it, read the file.
A Default never adds a condition Luke did not state. A claim that existing code can be reused as it is needs the function's signature checked; otherwise mark it GUESS.
stuck=true only if a real contradiction or unknown blocks a sound plan; say which in why.`,
  fix: () => `Fix each item in place, by checking the code or the board again, not by rewording. Keep the plan's shape: ${PLAN_SHAPE}
stuck=true only if a real contradiction or unknown blocks a sound plan; say which in why.`,
  stuck: () => `Resolve what blocks the plan and finish it. The plan's shape: ${PLAN_SHAPE}`,
}
// EDITABLE-END

const LESSONS = A.lessons ? `Lessons from earlier runs (follow them): ${A.lessons}` : ''
const HELPER = {
  explorer: { tag: 'Haiku', prompt: q => `EXPLORER (Haiku). Read only: change no file, run no build. ${GUIDE.explorer()}\nQuestion: ${q}` },
  worker: { tag: 'Opus medium', prompt: w => `WORKER (Opus, medium). ${RULES} In a plan nobody edits code: return text, write no file. ${GUIDE.worker()}\nJob: ${w}` },
  tester: { tag: 'Haiku', prompt: t => `TESTER (Haiku). Change no file: no edits, no git command that changes anything, no merges, never main. Sound off; use the kept Simulator only and never create one; nothing on the phone. ${GUIDE.tester()}\nCommand: ${t}` },
}
const VERDICT = { type: 'object', properties: { written: { type: 'boolean' }, stuck: { type: 'boolean' }, why: { type: 'string' }, summary: { type: 'string' } }, required: ['written', 'stuck', 'why', 'summary'] }

const agents = { root: 0, explorer: 0, worker: 0, tester: 0, integrate: 0, stuck: 0, critic: 0 }
let used = 0
const spawn = (role, label, phaseName, prompt, schema) => {
  agents[role] += 1
  used += 1
  return agent(prompt, { label, phase: phaseName, model: TREE[role].model, effort: TREE[role].effort, ...(schema ? { schema } : {}) })
}

let maxDelegates = DEFAULT_DELEGATES
if (A.max_delegates != null && A.max_delegates !== DEFAULT_DELEGATES) {
  const sized = typeof A.sized_by === 'string' && A.sized_by.trim()
  if (!Number.isInteger(A.max_delegates) || A.max_delegates < 0) {
    log(`max_delegates ${JSON.stringify(A.max_delegates)} is not a whole number; cap stays ${DEFAULT_DELEGATES}`)
  } else if (A.max_delegates < DEFAULT_DELEGATES || sized) {
    maxDelegates = A.max_delegates
    log(`helper cap set to ${maxDelegates}${A.max_delegates > DEFAULT_DELEGATES ? ` (sized by Luke: "${A.sized_by}"); put his words in METRICS.csv too` : ''}`)
  } else {
    log(`max_delegates ${A.max_delegates} ignored: more than ${DEFAULT_DELEGATES} helpers needs Luke's sizing quoted in sized_by; cap stays ${DEFAULT_DELEGATES}`)
  }
}
const SLOTS = Math.max(DEFAULT_DELEGATES, maxDelegates) + FIXED_AGENTS // 5 unless Luke sized it up
const fixDone = MODE === 'fix' || !!A.fix_done
const ends = extra => ({ mode: MODE, out: A.out, brief_id: BRIEF_ID, fix_done: fixDone, agents, agents_total: used, ...extra })

let root = null
let ran = []
let dropped = []
let integ = null
let rescue = null

if (MODE === 'plan') {
  phase('Root')
  root = await spawn('root', 'root (Fable high)', 'Root', `ROOT / ORCHESTRATOR (Fable, high). ${RULES} ${LESSONS}
Task: ${A.task}
Read first: ${A.context}
${GUIDE.root(maxDelegates)}`,
  { type: 'object', properties: {
    jobs: { type: 'array', items: { type: 'object', properties: { role: { type: 'string', enum: ['explorer', 'worker', 'tester'] }, job: { type: 'string' }, why: { type: 'string' } }, required: ['role', 'job', 'why'] } },
    outline: { type: 'string' }, known: { type: 'string' } }, required: ['jobs', 'outline', 'known'] })
  if (!root) return ends({ gate: 'failed', why: 'the root agent did not finish; nothing was written', next: 'relaunch' })

  const asked = (Array.isArray(root.jobs) ? root.jobs : []).filter(j => j && HELPER[j.role] && typeof j.job === 'string' && j.job.trim())
  ran = asked.slice(0, maxDelegates)
  dropped = asked.slice(maxDelegates)
  log(asked.length ? `root asked for ${asked.length} helper job(s) (${asked.map(j => j.role).join(', ')}); cap ${maxDelegates}; running ${ran.length}` : 'root asked for no helpers; none spawned')
  dropped.forEach(j => log(`DROPPED by the cap of ${maxDelegates}: ${j.role}: ${j.job}`))
  let results = []
  if (ran.length) {
    phase('Delegate')
    results = await parallel(ran.map((j, i) => () => spawn(j.role, `${j.role} ${i + 1} (${HELPER[j.role].tag})`, 'Delegate', HELPER[j.role].prompt(j.job))))
  }
  const found = ran.map((j, i) => `--- ${j.role} ${i + 1}: ${j.job}\n${results[i] == null ? '(this helper did not finish: do the job yourself or mark the claim GUESS)' : typeof results[i] === 'string' ? results[i] : JSON.stringify(results[i])}`).join('\n')

  phase('Integrate')
  integ = await spawn('integrate', 'integrate + verify (Fable high)', 'Integrate', `INTEGRATE + VERIFY (Fable, high). ${RULES} ${LESSONS}
Task: ${A.task}
Read first: ${A.context}
Root outline: ${root.outline}
What the root already confirmed: ${root.known}
Helper results:
${found || '(the root asked for no helpers)'}
${dropped.length ? `Jobs the root wanted that were dropped by the helper cap (do them yourself or mark the claims GUESS):\n${dropped.map(j => `- ${j.role}: ${j.job}`).join('\n')}` : ''}
Write the plan to ${A.out}.
${GUIDE.integrate()}`, VERDICT)
} else if (MODE === 'fix') {
  phase('Integrate')
  integ = await spawn('integrate', 'integrate + verify: fix round (Fable high)', 'Integrate', `INTEGRATE + VERIFY, FIX ROUND (Fable, high). ${RULES} ${LESSONS}
Task: ${A.task}
Read first: ${A.context}
The plan is at ${A.out}. A blind critic asks for these fixes:
${Array.isArray(A.fix) ? A.fix.map(x => `- ${x}`).join('\n') : String(A.fix)}
Do not add notes about the critique or about what changed to the plan file; put those in your summary.
${GUIDE.fix()}`, VERDICT)
}

if (MODE !== 'score') {
  // Fable high starts only when the integrator itself reports stuck. An integrator that died is a relaunch, not a rescue.
  if (!integ) return ends({ gate: 'failed', why: 'the integrator did not finish', next: 'relaunch', helpers_dropped: dropped.map(j => `${j.role}: ${j.job}`) })
  if (integ.stuck) {
    phase('Stuck')
    log(`integrate reports stuck (${integ.why}); starting Fable high`)
    rescue = await spawn('stuck', 'stuck (Fable high)', 'Stuck', `ONLY BECAUSE IT'S STUCK (a fresh Fable, high). ${RULES}
Task: ${A.task}
Read first: ${A.context}
Plan so far (may be missing or partial): ${A.out}
Why the integrator is stuck: ${integ.why}
Finish the plan in ${A.out}. Say what you changed in your summary, not in the plan file.
${GUIDE.stuck()}`, VERDICT)
    if (!rescue || !rescue.written) return ends({ gate: 'stuck', why: rescue ? rescue.why : 'Fable high did not finish', next: 'luke', integ, rescue })
  } else if (!integ.written) {
    return ends({ gate: 'failed', why: `the integrator wrote no plan and did not report stuck: ${integ.why}`, next: 'relaunch', integ })
  }
}

const base = { helpers_asked: ran.length + dropped.length, helpers_ran: ran.map(j => `${j.role}: ${j.job}`), helpers_dropped: dropped.map(j => `${j.role}: ${j.job}`), stuck_used: !!rescue, sized_by: maxDelegates > DEFAULT_DELEGATES ? A.sized_by : undefined, integ, rescue }
if (MODE === 'plan' && used >= SLOTS) {
  log(`${used} of ${SLOTS} agents used (the stuck rescue took the last place); the critic runs as its own 1-agent workflow: relaunch with mode 'score'`)
  return ends({ ...base, gate: 'unscored', why: 'agent cap reached before the critic', next: 'score' })
}

phase('Critic')
const critic = await spawn('critic', 'critic, blind (Opus medium)', 'Critic', CRITIC_PROMPT, SCORE)
const graded = grade(critic)
if (graded.rubric_mismatch) log('the critic read weights that differ from the frozen weights in this script; the score uses the frozen ones. Tell Luke.')
if (graded.caps && graded.caps.length) graded.caps.forEach(c => log(c))
log(graded.gate === 'unscored' ? `unscored: ${graded.why}; relaunch with mode 'score' once` : `critic score ${graded.score} (target ${TARGET}, floor ${FLOOR}): ${graded.gate}; lowest line ${graded.lowest_line} at ${graded.lowest_score}`)
return ends({ ...base, ...graded, next: graded.gate === 'unscored' ? 'score' : graded.gate === 'fix' ? (fixDone ? 'luke' : 'fix') : 'deliver' })
