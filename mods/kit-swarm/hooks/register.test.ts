import { expect, test } from 'claude-code/testing'

const row = (over: object) => ({
  plugin: 'kit-swarm', surface: 'terminal', component: 'AgentRow',
  props: {
    id: 'a1', description: 'Blind judge', type: 'general-purpose', status: 'running',
    kind: 'local_agent', taskStatus: 'running', label: 'Reading sq.md\nmore', startTime: 0,
    cwd: '.', model: 'm', contextWindowSize: 200000, tokenCount: 130000, tokenSamples: [],
    hasRow: true, rowIds: ['a1'], ...over,
  },
}) as const

const seen = (on: any) => {
  const got: string[] = []
  on('ui.render', { component: 'AgentRow' }, (_: unknown, e: any, next: any) => {
    got.push(e.props.body ?? '')
    return next(e)
  })
  return got
}

test('a subagent row carries its window fill, red past the threshold', async ($, on) => {
  const got = seen(on)
  const ui = await $.ui.mount(row({}))
  const text = JSON.stringify(got)
  expect(text).toContain('65%')
  expect(text).toContain('Reading sq.md')
  expect(text).toContain('\\u001b[31m')
  await ui.unmount()
})

test('no window size, no bar', async ($, on) => {
  const got = seen(on)
  const ui = await $.ui.mount(row({ contextWindowSize: undefined }))
  expect(got.length).toBeGreaterThan(0)
  expect(JSON.stringify(got)).not.toContain('%')
  await ui.unmount()
})
