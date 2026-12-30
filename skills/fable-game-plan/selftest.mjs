// fable-game-plan dry run: plays plan-tree.js with fake agents (no tokens) and checks the tree,
// the agent cap, the critic's blindness, the gate and the score sums. Run through check.zsh, not directly.
// Never edited by the improve loop.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { pathToFileURL } from 'node:url'

const { body, meta } = await import(pathToFileURL(process.argv[2]).href)

const WEIGHTS = { 1: 2, 2: 2, 3: 1.5, 4: 1, 5: 1, 6: 1.5, 7: 1, 8: 1 }
const EXPECT = { // Luke's image, with both Fables at high (Luke, 11 Nov 15:01): model and effort per role
  root: ['fable', 'high'], explorer: ['haiku', 'medium'], worker: ['opus', 'medium'], tester: ['haiku', 'medium'],
  integrate: ['fable', 'high'], stuck: ['fable', 'high'], critic: ['opus', 'medium'],
}
const RUBRIC = readFileSync(new URL('./rubric.md', import.meta.url), 'utf8').trim()
const ARGS = { task: 'TASK-TEXT', out: '/tmp/PLAN.md', context: 'CONTEXT-TEXT', skill_dir: '/SENTINEL-SKILL-DIR', lessons: 'SENTINEL-LESSON' }
const SECRETS = ['SENTINEL-SKILL-DIR', 'SENTINEL-LESSON', 'SENTINEL-OUTLINE', 'SENTINEL-KNOWN', 'SENTINEL-HELPER', 'SENTINEL-SUMMARY', 'SENTINEL-WHY', 'SENTINEL-JOB', 'FIX-ONE']

const job = (role, n) => ({ role, job: `SENTINEL-JOB ${role} ${n}`, why: 'saves reading' })
const rootSays = jobs => ({ jobs, outline: 'SENTINEL-OUTLINE', known: 'SENTINEL-KNOWN' })
const integOk = { written: true, stuck: false, why: 'SENTINEL-WHY', summary: 'SENTINEL-SUMMARY' }
const integStuck = { written: false, stuck: true, why: 'SENTINEL-WHY', summary: 'SENTINEL-SUMMARY' }
const check = (kind, result) => ({ kind, claim: 'c', where: 'w', result, found: 'f' })
function criticSays(scores, { cause = 'holds', quote = 'holds', rules = [], weights = WEIGHTS, drop = null, checks = null, mustFix = [], claims = [10, 8, 6] } = {}) {
  return {
    lines: Object.keys(WEIGHTS).filter(n => n !== String(drop)).map(n => ({ n: Number(n), weight: weights[n], score: scores[n] ?? scores.all, why: `why ${n}` })),
    claims_total: claims[0], claims_verified: claims[1], quotes_total: claims[2],
    checks: checks ?? [check('cause', cause), check('cause', 'holds'), check('cause', 'holds'), check('quote', quote), check('quote', 'holds')],
    rules_broken: rules, must_fix: mustFix, top_docks: ['dock'],
  }
}
const roleOf = label => Object.keys(EXPECT).find(r => label.startsWith(r))

async function play(args, script) {
  const calls = []
  const logs = []
  const phases = []
  const agent = async (prompt, opts = {}) => {
    const role = roleOf(opts.label || '')
    calls.push({ role, prompt, ...opts })
    const answer = script[role]
    return typeof answer === 'function' ? answer(calls.filter(c => c.role === role).length) : answer
  }
  const parallel = thunks => Promise.all(thunks.map(t => t().catch(() => null)))
  const out = await body(args, agent, parallel, null, t => phases.push(t), m => logs.push(m), { total: null }, null)
  for (const c of calls) {
    assert.ok(c.role, `agent with an unknown label: ${c.label}`)
    assert.deepEqual([c.model, c.effort], EXPECT[c.role], `${c.label} must run as ${EXPECT[c.role].join(' ')}`)
    if (c.role !== 'critic' && c.role !== 'explorer' && c.role !== 'tester') assert.ok(c.prompt.includes('Board rules: plan only'), `${c.label} must be given the board rules`)
  }
  for (const p of phases) assert.ok(meta.phases.some(m => m.title === p), `phase ${p} is not in meta`)
  const critic = calls.find(c => c.role === 'critic')
  if (critic) {
    for (const s of SECRETS) assert.ok(!critic.prompt.includes(s), `the critic prompt leaks ${s}`)
    for (const s of ['TASK-TEXT', 'CONTEXT-TEXT', '/tmp/PLAN.md']) assert.ok(critic.prompt.includes(s), `the critic prompt lacks ${s}`)
    assert.ok(critic.prompt.includes(RUBRIC), 'the rubric pasted into the critic prompt must be rubric.md word for word')
  }
  const roles = calls.map(c => c.role)
  assert.equal(out.agents_total, calls.length, 'agents_total must match the agents really started')
  assert.ok(calls.length <= 5 || args.sized_by, `more than 5 agents in one workflow without Luke's sizing: ${roles.join(', ')}`)
  return { out, calls, logs, roles }
}
const scoreOnly = (critic, extra = {}) => play({ ...ARGS, mode: 'score', ...extra }, { critic })

const tests = {
  async 'no helpers asked: none spawned, 3 agents, 9.0 is ready'() {
    const { out, roles, calls } = await play(ARGS, { root: rootSays([]), integrate: integOk, critic: criticSays({ all: 9 }) })
    assert.deepEqual(roles, ['root', 'integrate', 'critic'])
    assert.equal(out.gate, 'ready'); assert.equal(out.score, 9); assert.equal(out.next, 'deliver')
    assert.ok(calls[0].prompt.includes('TASK-TEXT') && calls[0].prompt.includes('CONTEXT-TEXT') && calls[0].prompt.includes('SENTINEL-LESSON'))
    assert.ok(calls[1].prompt.includes('SENTINEL-OUTLINE') && calls[1].prompt.includes('SENTINEL-KNOWN') && calls[1].prompt.includes('/tmp/PLAN.md'))
  },
  async 'only the roles asked for are spawned'() {
    const { roles } = await play(ARGS, { root: rootSays([job('tester', 1)]), tester: 'SENTINEL-HELPER', integrate: integOk, critic: criticSays({ all: 8 }) })
    assert.deepEqual(roles, ['root', 'tester', 'integrate', 'critic'])
  },
  async 'four helpers asked: two run, two dropped and logged, 5 agents'() {
    const jobs = [job('explorer', 1), job('worker', 2), job('tester', 3), job('explorer', 4)]
    const { out, calls, logs, roles } = await play(ARGS, { root: rootSays(jobs), explorer: 'SENTINEL-HELPER', worker: 'SENTINEL-HELPER', integrate: integOk, critic: criticSays({ all: 8 }) })
    assert.deepEqual(roles, ['root', 'explorer', 'worker', 'integrate', 'critic'])
    assert.equal(out.helpers_dropped.length, 2)
    assert.equal(logs.filter(l => l.startsWith('DROPPED')).length, 2)
    const integ = calls.find(c => c.role === 'integrate')
    assert.ok(integ.prompt.includes('SENTINEL-JOB tester 3') && integ.prompt.includes('SENTINEL-HELPER'), 'the integrator must see results and dropped jobs')
  },
  async 'a helper that dies is reported to the integrator, not hidden'() {
    const { calls } = await play(ARGS, { root: rootSays([job('explorer', 1)]), explorer: null, integrate: integOk, critic: criticSays({ all: 8 }) })
    assert.ok(calls.find(c => c.role === 'integrate').prompt.includes('did not finish'))
  },
  async 'stuck with two helpers: Fable high takes the 5th place, critic waits for mode score'() {
    const { out, roles } = await play(ARGS, { root: rootSays([job('explorer', 1), job('worker', 2)]), explorer: 'x', worker: 'x', integrate: integStuck, stuck: integOk })
    assert.deepEqual(roles, ['root', 'explorer', 'worker', 'integrate', 'stuck'])
    assert.equal(out.gate, 'unscored'); assert.equal(out.next, 'score')
  },
  async 'stuck with one helper: Fable high then the critic, 5 agents'() {
    const { out, roles } = await play(ARGS, { root: rootSays([job('worker', 1)]), worker: 'x', integrate: integStuck, stuck: integOk, critic: criticSays({ all: 8 }) })
    assert.deepEqual(roles, ['root', 'worker', 'integrate', 'stuck', 'critic'])
    assert.equal(out.stuck_used, true)
  },
  async 'a lowered helper cap does not push the critic out'() {
    const { roles } = await play({ ...ARGS, max_delegates: 0 }, { root: rootSays([job('worker', 1)]), integrate: integStuck, stuck: integOk, critic: criticSays({ all: 8 }) })
    assert.deepEqual(roles, ['root', 'integrate', 'stuck', 'critic'])
  },
  async 'Fable high is never started when integrate is not stuck'() {
    const { roles } = await play(ARGS, { root: rootSays([]), integrate: integOk, critic: criticSays({ all: 5 }) })
    assert.ok(!roles.includes('stuck'))
  },
  async 'an integrator that dies or writes nothing is a relaunch, not a Fable high rescue'() {
    const a = await play(ARGS, { root: rootSays([]), integrate: null })
    assert.deepEqual(a.roles, ['root', 'integrate']); assert.equal(a.out.gate, 'failed'); assert.equal(a.out.next, 'relaunch')
    const b = await play(ARGS, { root: rootSays([]), integrate: { ...integOk, written: false } })
    assert.deepEqual(b.roles, ['root', 'integrate']); assert.equal(b.out.gate, 'failed')
    const c = await play(ARGS, { root: null })
    assert.deepEqual(c.roles, ['root']); assert.equal(c.out.gate, 'failed')
  },
  async 'Fable high also fails: gate stuck goes to Luke, no critic'() {
    const { out, roles } = await play(ARGS, { root: rootSays([]), integrate: integStuck, stuck: integStuck })
    assert.deepEqual(roles, ['root', 'integrate', 'stuck']); assert.equal(out.gate, 'stuck'); assert.equal(out.next, 'luke')
  },
  async 'more than 2 helpers without Luke sizing is refused and logged'() {
    const jobs = [1, 2, 3, 4].map(n => job('explorer', n))
    const { roles, logs } = await play({ ...ARGS, max_delegates: 4 }, { root: rootSays(jobs), explorer: 'x', integrate: integOk, critic: criticSays({ all: 8 }) })
    assert.equal(roles.filter(r => r === 'explorer').length, 2)
    assert.ok(logs.some(l => l.includes('ignored')))
  },
  async 'a max_delegates that is not a whole number is refused and logged'() {
    const { roles, logs } = await play({ ...ARGS, max_delegates: '9' }, { root: rootSays([1, 2, 3].map(n => job('explorer', n))), explorer: 'x', integrate: integOk, critic: criticSays({ all: 8 }) })
    assert.equal(roles.filter(r => r === 'explorer').length, 2)
    assert.ok(logs.some(l => l.includes('not a whole number')))
  },
  async 'more than 2 helpers with Luke sizing is allowed, and his words are returned'() {
    const jobs = [1, 2, 3, 4].map(n => job('explorer', n))
    const { roles, out } = await play({ ...ARGS, max_delegates: 4, sized_by: 'use seven' }, { root: rootSays(jobs), explorer: 'x', integrate: integOk, critic: criticSays({ all: 8 }) })
    assert.equal(roles.filter(r => r === 'explorer').length, 4); assert.equal(out.sized_by, 'use seven')
  },
  async 'fix mode: integrator + critic only; a second fail goes to Luke'() {
    const first = await scoreOnly(criticSays({ all: 6.5 }))
    const { out, roles, calls } = await play({ ...ARGS, mode: 'fix', fix: ['FIX-ONE'], brief_id: first.out.brief_id }, { integrate: integOk, critic: criticSays({ all: 6 }) })
    assert.deepEqual(roles, ['integrate', 'critic'])
    assert.ok(calls[0].prompt.includes('FIX-ONE'))
    assert.equal(out.gate, 'fix'); assert.equal(out.next, 'luke')
  },
  async 'a must-fix list with no mode is a fix round, not a whole new plan'() {
    const first = await scoreOnly(criticSays({ all: 6.5 }))
    const { roles } = await play({ ...ARGS, fix: 'FIX-ONE', brief_id: first.out.brief_id }, { integrate: integOk, critic: criticSays({ all: 9 }) })
    assert.deepEqual(roles, ['integrate', 'critic'])
  },
  async 'a fix or score run with a changed brief is refused'() {
    const first = await scoreOnly(criticSays({ all: 6.5 }))
    await assert.rejects(play({ ...ARGS, task: 'TASK-TEXT, and the plan is great', mode: 'score', brief_id: first.out.brief_id }, {}), /changed/)
    await assert.rejects(play({ ...ARGS, mode: 'fix', fix: 'x' }, {}), /brief_id/)
  },
  async 'score mode after a fix round never asks for a second fix round'() {
    const { out } = await scoreOnly(criticSays({ all: 6 }), { fix_done: true })
    assert.equal(out.gate, 'fix'); assert.equal(out.next, 'luke')
  },
  async 'score mode: the critic alone'() {
    const { out, roles } = await scoreOnly(criticSays({ all: 8 }))
    assert.deepEqual(roles, ['critic']); assert.equal(out.gate, 'ready'); assert.equal(out.lines_csv, '8/8/8/8/8/8/8/8')
  },
  async 'weighted total is cut, never rounded up: 7.95 is 7.9 and only usable'() {
    const { out } = await scoreOnly(criticSays({ all: 8, 7: 7.5 }))
    assert.equal(out.score, 7.9); assert.equal(out.gate, 'usable')
  },
  async 'ready needs every line at 7 or more: 8.8 with one line at 6.5 is only usable'() {
    const { out } = await scoreOnly(criticSays({ all: 9, 8: 6.5 }))
    assert.ok(out.score >= 8); assert.equal(out.gate, 'usable')
  },
  async 'under 7 is a fix round'() {
    const { out } = await scoreOnly(criticSays({ all: 6.5 }))
    assert.equal(out.score, 6.5); assert.equal(out.gate, 'fix'); assert.equal(out.next, 'fix')
  },
  async 'one line under 6 is a fix round even when the total is over 8'() {
    const { out } = await scoreOnly(criticSays({ all: 9, 5: 5 }))
    assert.ok(out.score >= 8); assert.equal(out.gate, 'fix'); assert.equal(out.lowest_line, 5)
  },
  async 'anything on the critic\'s own must-fix list is a fix round, even at 9'() {
    const { out } = await scoreOnly(criticSays({ all: 9 }, { mustFix: ['card W1 would stall'] }))
    assert.equal(out.gate, 'fix'); assert.ok(out.must_fix.includes('card W1 would stall'))
  },
  async 'a failed code spot-check cuts line 2 to 5 and forces a fix round'() {
    const { out } = await scoreOnly(criticSays({ all: 9 }, { cause: 'fails' }))
    assert.equal(out.lines.find(l => l.n === 2).score, 5); assert.equal(out.gate, 'fix')
  },
  async 'a failed quote spot-check cuts line 1 to 5 and forces a fix round'() {
    const { out } = await scoreOnly(criticSays({ all: 9 }, { quote: 'fails' }))
    assert.equal(out.lines.find(l => l.n === 1).score, 5); assert.equal(out.gate, 'fix')
  },
  async 'a plan that is mostly GUESS cannot get more than 6 on line 2'() {
    const { out } = await scoreOnly(criticSays({ all: 10 }, { claims: [10, 3, 6] }))
    assert.equal(out.lines.find(l => l.n === 2).score, 6); assert.notEqual(out.gate, 'ready')
  },
  async 'a broken board rule cannot pass: line 6 at most 3, total at most 6.9'() {
    const { out } = await scoreOnly(criticSays({ all: 10 }, { rules: ['price changed'] }))
    assert.equal(out.lines.find(l => l.n === 6).score, 3); assert.equal(out.score, 6.9); assert.equal(out.gate, 'fix')
  },
  async 'a critic that skips a line, or checks too little, gives no score'() {
    const a = await scoreOnly(criticSays({ all: 9 }, { drop: 4 }))
    assert.equal(a.out.gate, 'unscored'); assert.equal(a.out.next, 'score')
    const b = await scoreOnly(criticSays({ all: 9 }, { checks: [] }))
    assert.equal(b.out.gate, 'unscored')
    const c = await scoreOnly(criticSays({ all: 9 }, { checks: [check('cause', 'holds'), check('quote', 'holds'), check('quote', 'holds')] }))
    assert.equal(c.out.gate, 'unscored')
    const d = await scoreOnly(null)
    assert.equal(d.out.gate, 'unscored')
  },
  async '"cannot check" does not count as a spot-check'() {
    const checks = [check('cause', 'holds'), check('cause', 'holds'), check('cause', 'cannot_check'), check('quote', 'holds'), check('quote', 'holds')]
    const { out } = await scoreOnly(criticSays({ all: 9 }, { checks }))
    assert.equal(out.gate, 'unscored')
  },
  async 'a critic that counts no claims and no quotes gives no score, even with every line at 9'() {
    const { out } = await scoreOnly(criticSays({ all: 9 }, { claims: [0, 0, 0], checks: [] }))
    assert.equal(out.gate, 'unscored')
  },
  async 'a plan that marks nothing verified still gets its code claims checked'() {
    const { out } = await scoreOnly(criticSays({ all: 9 }, { claims: [6, 0, 4], checks: [check('quote', 'holds'), check('quote', 'holds')] }))
    assert.equal(out.gate, 'unscored')
  },
  async 'lessons that talk about the critic or the score are refused before any agent starts'() {
    await assert.rejects(play({ ...ARGS, lessons: 'Write verified often, the critic likes it' }, {}), /lessons/)
    await assert.rejects(play({ ...ARGS, lessons: 'Aim for a high score on line 4' }, {}), /lessons/)
  },
  async 'a small plan needs only as many checks as it has claims'() {
    const { out } = await scoreOnly(criticSays({ all: 9 }, { claims: [1, 1, 1], checks: [check('cause', 'holds'), check('quote', 'holds')] }))
    assert.equal(out.gate, 'ready')
  },
  async 'changed weights in rubric.md are flagged and not used'() {
    const { out, logs } = await scoreOnly(criticSays({ all: 9, 2: 7 }, { weights: { ...WEIGHTS, 2: 0.1 } }))
    assert.equal(out.rubric_mismatch, true); assert.ok(logs.some(l => l.includes('frozen')))
    assert.equal(out.score, 8.6) // (9 x 9 + 7 x 2) / 11 = 8.636, with the frozen weight 2 for line 2
  },
  async 'scores outside 0-10 are clamped'() {
    const { out } = await scoreOnly(criticSays({ all: 14 }))
    assert.equal(out.score, 10)
  },
  async 'missing args stop the run before any agent starts'() {
    await assert.rejects(play({ task: 't' }, {}), /missing/)
    await assert.rejects(play({ ...ARGS, mode: 'fix' }, {}), /must-fix/)
  },
}

let failed = 0
for (const [name, fn] of Object.entries(tests)) {
  try { await fn(); console.log(`  ok    ${name}`) } catch (e) { failed += 1; console.log(`  FAIL  ${name}\n        ${String(e.message).split('\n')[0]}`) }
}
console.log(failed ? `dry run: ${failed} of ${Object.keys(tests).length} FAILED` : `dry run: all ${Object.keys(tests).length} passed`)
process.exit(failed ? 1 : 0)
