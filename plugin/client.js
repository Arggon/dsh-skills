window.__ModuleLoader__.load({
  id: '@local/dsh-skills',
  factory(require) {
    const React = require('react');
    const h = React.createElement;
    const { useEffect, useState } = React;

    const PANEL_ID = 'pstack';
    const ALIASES = ['inherit-parent', 'auto'];
    const BUDGETS = ['large', 'medium', 'small'];
    const ROLES = [
      'feature, refactoring',
      'bug-fix',
      'perf-issue',
      'hillclimb',
      'judgment and prose',
      'arena runners',
      'arena cross-judge pool',
      'swarm workers',
      'interrogate reviewers',
    ];

    const styles = {
      page: {
        display: 'flex', width: '100%', height: '100%', minWidth: 0, minHeight: 0,
        overflow: 'hidden', color: 'var(--dsw-alias-label-primary)',
        background: 'var(--dsw-alias-bg-base)', fontSize: 14, lineHeight: 1.6,
      },
      scroll: { flex: 1, minHeight: 0, overflow: 'auto' },
      content: {
        maxWidth: 'calc(960px + 2 * clamp(24px, 4vw, 48px))', margin: '0 auto',
        padding: '0 clamp(24px, 4vw, 48px) 48px', display: 'flex',
        flexDirection: 'column', boxSizing: 'border-box', minHeight: '100%',
      },
      heading: {
        display: 'flex', flexWrap: 'wrap', alignItems: 'center',
        justifyContent: 'space-between', gap: 16, paddingTop: 28, marginBottom: 8,
      },
      h1: { flex: '0 1 auto', minWidth: 0, margin: 0, fontSize: 20, lineHeight: '28px', fontWeight: 500 },
      subtitle: { color: 'var(--dsw-alias-label-secondary)', fontSize: 13, margin: '0 0 24px' },
      actions: { display: 'flex', flexWrap: 'wrap', gap: 8 },
      button: {
        height: 32, fontSize: 13, lineHeight: '20px', padding: '0 12px',
        borderRadius: 'var(--dsw-radius-md)', border: '1px solid var(--dsw-alias-border-l2)',
        background: 'var(--dsw-alias-bg-layer-1)', color: 'var(--dsw-alias-label-primary)',
        cursor: 'pointer',
      },
      primaryButton: {
        height: 32, fontSize: 13, fontWeight: 600, lineHeight: '20px', padding: '0 12px',
        borderRadius: 'var(--dsw-radius-md)', border: '1px solid var(--dsw-alias-label-primary)',
        background: 'var(--dsw-alias-label-primary)', color: 'var(--dsw-alias-bg-base)', cursor: 'pointer',
      },
      section: { marginTop: 28 },
      sectionTitle: { fontSize: 15, fontWeight: 500, margin: '0 0 8px' },
      muted: { color: 'var(--dsw-alias-label-secondary)', fontSize: 13 },
      card: {
        border: '1px solid var(--dsw-alias-border-l1)', borderRadius: 'var(--dsw-radius-md)',
        background: 'var(--dsw-alias-bg-layer-1)', padding: 16,
      },
      row: {
        display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 12,
        padding: '10px 0', borderTop: '1px solid var(--dsw-alias-border-l1)',
      },
      rowLabel: { flex: '1 1 220px', minWidth: 0 },
      chips: { display: 'flex', flexWrap: 'wrap', gap: 6 },
      chip: {
        fontSize: 12, padding: '2px 8px', borderRadius: 999,
        border: '1px solid var(--dsw-alias-border-l2)',
        background: 'var(--dsw-alias-bg-layer-2)', color: 'var(--dsw-alias-label-primary)',
      },
      chipButton: {
        fontSize: 12, padding: '2px 8px', borderRadius: 999, cursor: 'pointer',
        border: '1px solid var(--dsw-alias-border-l2)',
        background: 'var(--dsw-alias-bg-layer-2)', color: 'var(--dsw-alias-label-primary)',
      },
      chipActive: {
        fontSize: 12, fontWeight: 600, padding: '2px 8px', borderRadius: 999, cursor: 'pointer',
        border: '1px solid var(--dsw-alias-label-primary)',
        background: 'var(--dsw-alias-label-primary)', color: 'var(--dsw-alias-bg-base)',
      },
      list: { display: 'flex', flexDirection: 'column', gap: 2, margin: 0, padding: 0, listStyle: 'none' },
      listItem: {
        padding: '6px 10px', borderRadius: 'var(--dsw-radius-md)',
        background: 'var(--dsw-alias-bg-layer-1)', fontSize: 13,
      },
      skillItem: {
        display: 'flex', flexDirection: 'column', gap: 4, alignItems: 'flex-start',
        padding: '8px 10px', borderRadius: 'var(--dsw-radius-md)',
        background: 'var(--dsw-alias-bg-layer-1)', fontSize: 13,
      },
      // Two lines max in the list; the full text stays in the title tooltip.
      // Keeps the 60 rows scannable.
      skillDescription: {
        color: 'var(--dsw-alias-label-secondary)', fontSize: 12, lineHeight: 1.45,
        display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical',
        overflow: 'hidden',
      },
      error: { color: 'var(--dsw-alias-state-error-primary)', fontSize: 13 },
      notice: { color: 'var(--dsw-alias-state-success-primary)', fontSize: 13 },
    };

    function PanelIcon({ size }) {
      return h('svg', {
        width: size, height: size, viewBox: '0 0 24 24', 'aria-hidden': true,
        fill: 'none', stroke: 'currentColor', strokeWidth: 1.8, strokeLinecap: 'round', strokeLinejoin: 'round',
      },
        h('path', { d: 'M12 3l9 5-9 5-9-5 9-5z' }),
        h('path', { d: 'M3 13l9 5 9-5' }),
      );
    }

    async function settle(call) {
      try { return await call(); }
      catch (error) {
        // Keep the real reason visible: swallowing it here turned every
        // gateway rejection into an opaque "no response" in the panel.
        const message = error?.message ?? String(error);
        return { ok: false, error: { code: 'client/transport', message } };
      }
    }

    function unwrap(result) {
      if (result === undefined) return { failed: 'No response from the pstack service. Is the Host plugin loaded?' };
      if (!result.ok) {
        const err = result.error;
        const message = err?.message ?? err?.code ?? 'Request failed';
        return { failed: message };
      }
      return { value: result.value };
    }

    function PstackPage(props) {
      // The slot framework spreads the inject face flat onto props
      // (InjectFace: every non-hooks member passes through verbatim), so
      // callbacks arrive as props.loadState etc., NOT under props.inject.
      const injected = props ?? {};
      const loadState = injected.loadState;
      const applyBudget = injected.applyBudget;
      const applyRole = injected.applyRole;
      const runSkill = injected.runSkill;

      const [state, setState] = useState(null);
      const [error, setError] = useState('');
      const [notice, setNotice] = useState('');
      const [busy, setBusy] = useState(false);

      const refresh = async () => {
        if (typeof loadState !== 'function') { setError('pstack Remote unavailable.'); return; }
        const result = unwrap(await settle(() => loadState()));
        if (result.failed) { setError(result.failed); return; }
        setState(result.value);
        setError('');
      };

      useEffect(() => { void refresh(); }, []);

      const run = async (operation) => {
        setBusy(true); setError(''); setNotice('');
        try { await operation(); }
        finally { setBusy(false); }
      };

      const onBudget = (budget) => run(async () => {
        const result = unwrap(await settle(() => applyBudget({ budget })));
        if (result.failed) { setError(result.failed); return; }
        setState(result.value);
        setNotice(`Budget set to ${result.value.budget}.`);
      });

      const onModel = (role, model) => run(async () => {
        const roleInfo = state?.roles?.[role];
        const current = Array.isArray(roleInfo?.models) ? roleInfo.models : [];
        const kind = roleInfo?.kind;
        // Single roles take one model; panel roles swap the first seat and
        // keep their fan-out length; the judge pool replaces its head.
        const models = kind === 'single' ? [model] : [model, ...current.slice(1)];
        const result = unwrap(await settle(() => applyRole({ role, models })));
        if (result.failed) { setError(result.failed); return; }
        setState(result.value);
        setNotice(`${role} set to ${models.join(', ')}.`);
      });

      const onRun = (skill, prompt) => {
        if (typeof runSkill === 'function') runSkill(skill, prompt);
      };

      const headingActions = h('div', { style: styles.actions },
        h('button', {
          type: 'button', style: styles.primaryButton, disabled: busy || !state?.present,
          onClick: () => onRun('poteto-mode', '/poteto-mode '),
        }, 'Run /poteto-mode'),
        h('button', {
          type: 'button', style: styles.button, disabled: busy || !state?.present,
          onClick: () => onRun('poteto-help', '/poteto-help '),
        }, 'Open /poteto-help'),
        h('button', {
          type: 'button', style: styles.button, disabled: busy || !state?.present,
          onClick: () => onRun('setup-pstack', '/setup-pstack '),
        }, 'Open /setup-pstack'),
      );

      const detectedModels = Array.isArray(state?.models) ? state.models : [];
      const modelOptions = [...ALIASES.map((alias) => ({ id: alias, label: alias })), ...detectedModels.map((m) => ({ id: m.id, label: m.id }))];

      const budgetRow = state?.present
        ? h('div', { style: styles.row },
            h('div', { style: styles.rowLabel },
              h('div', null, 'Budget preset'),
              h('div', { style: styles.muted }, state.modelsPath ? `file: ${state.modelsPath} · current: ${state.budget}` : `current: ${state.budget}`),
            ),
            h('div', { style: styles.chips }, BUDGETS.map((budget) => h('button', {
              key: budget, type: 'button',
              style: budget === state.budget ? styles.chipActive : styles.chipButton,
              disabled: busy, onClick: () => onBudget(budget),
            }, budget))),
          )
        : null;

      const roleRows = state?.present
        ? ROLES.map((role) => {
            const roleInfo = state.roles?.[role];
            const current = Array.isArray(roleInfo?.models) ? roleInfo.models : [];
            const kind = roleInfo?.kind ?? 'single';
            return h('div', { key: role, style: styles.row },
              h('div', { style: styles.rowLabel },
                h('div', null, role),
                h('div', { style: styles.muted }, current.length > 0 ? current.join(', ') : '(skill default — no line)'),
              ),
              h('div', { style: styles.chips }, modelOptions.map((option) => h('button', {
                key: option.id, type: 'button',
                style: current[0] === option.id ? styles.chipActive : styles.chipButton,
                disabled: busy, onClick: () => onModel(role, option.id),
              }, option.label))),
              kind === 'panel' || kind === 'judge-pool'
                ? h('div', { style: styles.muted }, kind === 'panel' ? `${current.length || 1} seat(s)` : 'preference order')
                : null,
            );
          })
        : [];

      const skillsList = state?.present && state.skills?.length > 0
        ? h('ul', { style: styles.list }, state.skills.map((name) => {
            // Additive field from the Host. Older Hosts omit it entirely;
            // the row then renders the name only, exactly as before.
            const description = typeof state.skillDescriptions?.[name] === 'string'
              ? state.skillDescriptions[name]
              : '';
            return h('li', { key: name, style: styles.skillItem },
              h('button', {
                type: 'button',
                style: { ...styles.chipButton, fontSize: 13 },
                onClick: () => onRun(name, `/${name} `),
              }, `/${name}`),
              description
                ? h('span', { style: styles.skillDescription, title: description }, description)
                : null,
            );
          }))
        : h('p', { style: styles.muted }, 'No skills found.');

      const agentsList = state?.present && state.agents?.length > 0
        ? h('ul', { style: styles.list }, state.agents.map((name) => h('li', { key: name, style: styles.listItem }, name)))
        : h('p', { style: styles.muted }, 'No subagent definitions under agents/.');

      return h('div', { style: styles.page },
        h('div', { style: styles.scroll },
          h('div', { style: styles.content },
            h('div', { style: styles.heading },
              h('h1', { style: styles.h1 }, 'pstack'),
              headingActions,
            ),
            h('p', { style: styles.subtitle },
              state?.present
                ? `DSH port · ${state.root}${state.modelsPath ? ` · config: ${state.modelsPath}` : ''}`
                : 'Configure pstack models per role and run its skills.',
            ),
            error ? h('p', { style: styles.error, role: 'alert' }, error) : null,
            notice ? h('p', { style: styles.notice, role: 'status' }, notice) : null,
            !state && !error
              ? h('p', { style: styles.muted }, 'Loading…')
              : !state
                ? h('div', { style: styles.card },
                    h('p', { style: styles.muted }, 'Could not load the pstack state from the Host. The pstack_actions tool carries the same operations.'),
                  )
              : !state.present
                ? h('div', { style: styles.card },
                    h('p', { style: styles.muted }, `pstack skills not found under ${state.root}/skills. The panel reads the DSH port in this repository.`),
                  )
                : null,
            budgetRow,
            h('section', { style: styles.section },
              h('h2', { style: styles.sectionTitle }, 'Model per role'),
              h('p', { style: styles.muted }, 'Real models this host exposes, plus inherit-parent/auto (parent session model). Writes docs/pstack/pstack-models.md, which the ported skills read. Panel roles keep their seat count; the judge pool is preference order.'),
              h('div', { style: styles.card }, roleRows),
            ),
            h('section', { style: styles.section },
              h('h2', { style: styles.sectionTitle }, 'Skills'),
              h('p', { style: styles.muted }, 'Click a skill to start a Session with its slash command prefilled. Hover a description for its full text.'),
              skillsList,
            ),
            h('section', { style: styles.section },
              h('h2', { style: styles.sectionTitle }, 'Subagents'),
              agentsList,
            ),
          ),
        ),
      );
    }

    // Minimal hand-written Typert contribution for the pstack Host service.
    // dsh-api-remotes only mounts its fixed list, so this bundle must mount
    // its own namespace with ctx.remote.$mount (the exec-host pattern)
    // BEFORE registering UI that injects 'remote.pstack' — declaring the
    // namespace as a hard fiber inject without mounting leaves the fiber
    // pending forever ("waiting for activation").
    function codec(create, jsonSchema) {
      return { mode: 'strict', create, strictCodec: null, jsonSchema };
    }
    function paramCodec(schema) {
      return {
        mode: 'strict',
        typeSymbol: '@local/dsh-skills/pstack',
        create: () => schema,
        strictCodec: { mode: 'strict', typeSymbol: '@local/dsh-skills/pstack', create: () => schema },
        jsonSchema: { type: 'object' },
      };
    }
    function resultCodec(schema) {
      return { mode: 'strict', typeSymbol: '@local/dsh-skills/pstack#state', create: () => schema, jsonSchema: { type: 'object' } };
    }

    let remoteContribution = null;
    try {
      const z = require('zod');
      const stateSchema = z.object({
        present: z.boolean(),
        root: z.string(),
        modelsPath: z.string(),
        budget: z.string(),
        defaults: z.string(),
        roles: z.record(z.string(), z.object({
          kind: z.string(),
          models: z.array(z.string()).nullable(),
        })),
        models: z.array(z.object({
          id: z.string(),
          provider: z.string(),
          name: z.string(),
        })),
        aliases: z.array(z.string()),
        skills: z.array(z.string()),
        // Optional on purpose: an older Host that does not send descriptions
        // yet must still validate, and a newer Host field is inert under an
        // older client. The panel renders name only when the map is absent.
        skillDescriptions: z.record(z.string(), z.string()).optional(),
        agents: z.array(z.string()),
        version: z.string().nullable(),
      });
      const requestSchema = (fields) => z.object(fields);
      const jsonParam = (name, description, schema) => ({
        name,
        wire: name,
        description,
        source: 'json',
        codec: paramCodec(schema),
        strictCodec: paramCodec(schema),
      });
      remoteContribution = {
        package: '@local/dsh-skills',
        descriptors: [
          {
            id: '@local/dsh-skills#pstack/state',
            namespace: 'pstack',
            method: 'state',
            service: 'pstack',
            invocation: { kind: 'direct' },
            parameters: [],
            result: resultCodec(stateSchema),
          },
          {
            id: '@local/dsh-skills#pstack/applyBudget',
            namespace: 'pstack',
            method: 'applyBudget',
            service: 'pstack',
            invocation: { kind: 'direct' },
            parameters: [jsonParam('request', 'Budget request.', requestSchema({ budget: z.string() }))],
            result: resultCodec(stateSchema),
          },
          {
            id: '@local/dsh-skills#pstack/applyRole',
            namespace: 'pstack',
            method: 'applyRole',
            service: 'pstack',
            invocation: { kind: 'direct' },
            parameters: [jsonParam('request', 'Role request.', requestSchema({ role: z.string(), models: z.array(z.string()) }))],
            result: resultCodec(stateSchema),
          },
        ],
      };
    } catch {
      remoteContribution = null;
    }

    return {
      inject: ['slots', 'remote', 'uiWorkspace', 'locale'],
      async apply(ctx) {
        const startWithPrompt = (prompt) => {
          ctx.uiWorkspace.startSession(undefined, { prompt, whenDraftExists: 'append' });
        };

        let unmountRemote = null;
        let remoteError = '';
        if (remoteContribution && ctx.remote && typeof ctx.remote.$mount === 'function') {
          try {
            unmountRemote = await ctx.remote.$mount(remoteContribution);
          } catch (error) {
            remoteError = error?.message ?? String(error);
          }
        } else {
          remoteError = 'pstack Remote contribution unavailable (zod missing?).';
        }

        // Read the namespace through ctx.get(), never ctx.remote.pstack:
        // a plain property read goes through the Cordis proxy and throws
        // "cannot get property \"remote.pstack\" without inject" unless the
        // fiber declared it — and declaring it as a hard inject is what
        // wedged the fiber pending before $mount existed. ctx.get() returns
        // undefined when absent, which is exactly the guard needed here.
        const pstackRemote = () => {
          const ns = typeof ctx.get === 'function' ? ctx.get('remote.pstack') : undefined;
          if (!ns || typeof ns.state !== 'function') {
            throw new Error(remoteError || 'pstack Remote namespace not mounted.');
          }
          return ns;
        };

        const registerUi = () => {
          ctx.slots.inject('main', () => ctx.slots.register({
            name: 'main',
            key: PANEL_ID,
            inject: () => ({
              loadState: () => pstackRemote().state(),
              applyBudget: (request) => pstackRemote().applyBudget(request),
              applyRole: (request) => pstackRemote().applyRole(request),
              runSkill: (_skill, prompt) => startWithPrompt(prompt),
            }),
          }, PstackPage));

          ctx.slots.inject('sidebar.panellist', () => ctx.slots.register({
            name: 'sidebar.panellist',
            id: PANEL_ID,
            order: 30,
            label: () => 'pstack',
          }, PanelIcon));
        };

        // UI only after the namespace exists; on mount failure still show the
        // panel so the error is visible instead of a silent missing entry.
        if (unmountRemote) {
          ctx.effect(() => () => { void unmountRemote(); });
        }
        registerUi();
        return () => { if (unmountRemote) void unmountRemote(); };
      },
    };
  },
});
