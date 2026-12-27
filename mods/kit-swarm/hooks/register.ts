import type { AgentInfo, EngineInterface, Register } from 'claude-code'

// Replaces the kit's subagentStatusLine, which the engine retires in favour of mods. Two jobs, as
// before: the row of each subagent carries its window fill, and a snapshot of the swarm lands in
// ~/.claude/ctx/<session>.swarm.json, which the monitor (kit/view.py) draws under the session.
const R = '\x1b[0m', DIM = '\x1b[2m', RED = '\x1b[31m', GRN = '\x1b[32m'

const bar = (pct: number, width: number) => {
  const n = Math.max(0, Math.min(width, Math.round((pct * width) / 100)))
  return '█'.repeat(n) + '░'.repeat(width - n)
}
const fill = (a: AgentInfo) =>
  a.tokenCount && a.contextWindowSize ? (a.tokenCount * 100) / a.contextWindowSize : null
const nameOf = (a: AgentInfo) => a.name || a.type || 'agent'

const st = { hardPct: 60, home: '', wasEmpty: true }

async function snapshot($: EngineInterface) {
  const agents = (await $.agent.list()).filter((a: AgentInfo) => a.kind === 'local_agent')
  if (agents.length === 0 && st.wasEmpty) return
  st.wasEmpty = agents.length === 0
  const swarm = agents.flatMap((a: AgentInfo) => {
    const pct = fill(a)
    return pct === null ? [] : [{ name: nameOf(a), pct: Math.round(pct * 10) / 10, status: a.taskStatus }]
  })
  const path = `${st.home}/.claude/ctx/${await $.session.id()}.swarm.json`
  // the monitor reads this file while it is written: a rename makes the swap whole
  await $.fs.write(`${path}.tmp`, JSON.stringify({ swarm, swarm_ts: (await $.clock.now()) / 1000 }))
  await $.fs.rename(`${path}.tmp`, path)
}

export const register: Register = on => {

  on('session.start', async ($, e, next) => {
    st.home = ((await $.env.get('USERPROFILE')) ?? (await $.env.get('HOME')) ?? '').replace(/\\/g, '/')
    try {
      const n = JSON.parse(await $.fs.read(`${st.home}/.claude/kit/config.json`)).hard_pct
      if (typeof n === 'number') st.hardPct = n
    } catch {}
    $.clock.every(5000, () => void snapshot($).catch(() => {}))
    return next(e)
  })

  on('ui.render', { component: 'AgentRow' }, ($, e, next) => {
    const a = e.props
    const parts = [nameOf(a), DIM + a.taskStatus + R]
    const pct = fill(a)
    if (pct !== null) parts.push(`${pct >= st.hardPct ? RED : GRN}${bar(pct, 8)} ${Math.round(pct)}%${R}`)
    const label = (a.label || a.description || '').split('\n')[0]
    if (label) parts.push(DIM + label.slice(0, 40) + R)
    return next({ ...e, props: { ...a, body: parts.join('  ') } })
  })
}
