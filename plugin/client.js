window.__ModuleLoader__.load({
  id: '@local/dsh-skills',
  factory(require) {
    const React = require('react');
    const h = React.createElement;
    const { useEffect, useState, useRef, useMemo } = React;

    const PANEL_ID = 'pstack';
    const ALIASES = ['inherit-parent', 'auto'];
    const BUDGETS = [
      { id: 'large', sublabel: 'xhigh' },
      { id: 'medium', sublabel: 'high' },
      { id: 'small', sublabel: 'medium' },
    ];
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
    const ALIAS_DESCRIPTIONS = {
      'inherit-parent': 'Parent session model',
      auto: 'Host picks',
    };
    const DEFAULT_BUDGET_REASONING = { large: 'xhigh', medium: 'high', small: 'medium' };
    const DEFAULT_BUDGET_LABEL = { large: 'xhigh', medium: 'high', small: 'medium' };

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

    function shortPath(p) {
      if (!p) return '';
      const parts = String(p).split('/').filter(Boolean);
      if (parts.length <= 2) return p;
      return `…/${parts.slice(-2).join('/')}`;
    }

    function modelProvider(m) {
      if (m && typeof m.provider === 'string' && m.provider.trim()) return m.provider;
      const id = m && typeof m.id === 'string' ? m.id : '';
      const slash = id.indexOf('/');
      return slash > 0 ? id.slice(0, slash) : 'Other';
    }

    function modelDisplay(m) {
      if (!m) return '';
      if (typeof m.name === 'string' && m.name.trim()) return m.name;
      return m.id ?? '';
    }

    function kindLabel(kind, count) {
      if (kind === 'panel') return `Panel · ${count || 1} seats`;
      if (kind === 'judge-pool') return `Judge pool · ${count || 0}`;
      return 'Single';
    }

    function Highlighted({ text, query }) {
      if (!text) return null;
      if (!query) return text;
      const lower = text.toLowerCase();
      const q = query.toLowerCase();
      const idx = lower.indexOf(q);
      if (idx < 0) return text;
      return h(React.Fragment, null,
        text.slice(0, idx),
        h('mark', {
          style: {
            background: 'transparent',
            color: 'var(--dsw-alias-label-primary)',
            textDecoration: 'underline',
          },
        }, text.slice(idx, idx + q.length)),
        text.slice(idx + q.length),
      );
    }

    // Custom dropdown for one seat. Keeps ~30 model rows off-screen until
    // asked; the old flat chip wall showed every option for every role.
    function ModelDropdown(props) {
      const {
        label, currentValue, isStale, disabled, busy,
        groups, aliases, filter, onFilterChange, onSelect,
      } = props;
      const [open, setOpen] = useState(false);
      const [highlight, setHighlight] = useState(0);
      const [hovered, setHovered] = useState(false);
      const rootRef = useRef(null);
      const buttonRef = useRef(null);
      const searchRef = useRef(null);
      const listRef = useRef(null);

      // Flattened visible options (current pinned + aliases + grouped
      // models) so Arrow keys walk one list regardless of group headings.
      const flat = useMemo(() => {
        const items = [];
        const q = (filter || '').trim().toLowerCase();
        const matches = (s) => !q || String(s || '').toLowerCase().includes(q);
        if (currentValue && matches(currentValue)) {
          items.push({ id: currentValue, section: 'Current', current: true });
        }
        const aliasItems = aliases.filter((a) => matches(a));
        if (aliasItems.length) {
          items.push({ section: 'Aliases' });
          aliasItems.forEach((a) => items.push({ id: a, alias: true }));
        }
        groups.forEach((g) => {
          const models = g.models.filter((m) => matches(m.id) || matches(m.name));
          if (models.length) {
            items.push({ section: g.provider });
            models.forEach((m) => items.push({ id: m.id, model: m }));
          }
        });
        return items;
      }, [filter, currentValue, aliases, groups]);

      const selectable = useMemo(
        () => flat.filter((it) => it && typeof it.id === 'string'),
        [flat],
      );

      useEffect(() => {
        if (!open) return;
        const onDocMouseDown = (e) => {
          if (rootRef.current && !rootRef.current.contains(e.target)) setOpen(false);
        };
        document.addEventListener('mousedown', onDocMouseDown);
        return () => document.removeEventListener('mousedown', onDocMouseDown);
      }, [open]);

      useEffect(() => {
        if (open && searchRef.current) {
          // Defer one frame so the menu is painted before focusing.
          const t = setTimeout(() => { try { searchRef.current?.focus(); } catch { /* noop */ } }, 0);
          return () => clearTimeout(t);
        }
        return undefined;
      }, [open]);

      useEffect(() => {
        if (!open) return;
        // Keep the highlighted row visible without stealing scroll.
        const el = listRef.current?.querySelector?.('[data-highlighted="true"]');
        if (el && typeof el.scrollIntoView === 'function') {
          try { el.scrollIntoView({ block: 'nearest' }); } catch { /* noop */ }
        }
      }, [highlight, open]);

      const closeAndRefocus = () => {
        setOpen(false);
        try { buttonRef.current?.focus(); } catch { /* noop */ }
      };

      const choose = (id) => {
        setOpen(false);
        onSelect(id);
        try { buttonRef.current?.focus(); } catch { /* noop */ }
      };

      const onKeyDown = (e) => {
        if (!open) {
          if (e.key === 'ArrowDown' || e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            setOpen(true);
          }
          return;
        }
        if (e.key === 'Escape') {
          e.preventDefault();
          closeAndRefocus();
        } else if (e.key === 'ArrowDown') {
          e.preventDefault();
          setHighlight((v) => Math.min(v + 1, Math.max(selectable.length - 1, 0)));
        } else if (e.key === 'ArrowUp') {
          e.preventDefault();
          setHighlight((v) => Math.max(v - 1, 0));
        } else if (e.key === 'Enter') {
          const item = selectable[highlight];
          if (item) {
            e.preventDefault();
            choose(item.id);
          }
        }
      };

      const btnStyle = {
        display: 'flex', alignItems: 'center', gap: 8, width: '100%',
        minHeight: 32, padding: '6px 10px', boxSizing: 'border-box',
        borderRadius: 'var(--dsw-radius-md)',
        border: `1px solid ${hovered || open ? 'var(--dsw-alias-border-l3)' : 'var(--dsw-alias-border-l2)'}`,
        background: open || hovered ? 'var(--dsw-alias-bg-layer-2)' : 'var(--dsw-alias-bg-layer-1)',
        color: 'var(--dsw-alias-label-primary)', cursor: disabled ? 'not-allowed' : 'pointer',
        fontSize: 13, textAlign: 'left',
      };

      let selIdx = -1;
      const menuItems = flat.map((item, i) => {
        if (item.section) {
          return h('div', {
            key: `sec-${item.section}-${i}`,
            style: {
              padding: '8px 10px 4px', fontSize: 11, fontWeight: 600,
              letterSpacing: '0.06em', textTransform: 'uppercase',
              color: 'var(--dsw-alias-label-dimmed)',
            },
          }, item.section);
        }
        selIdx += 1;
        const myIdx = selIdx;
        const isCurrent = item.id === currentValue;
        const isHighlighted = myIdx === highlight;
        const isItemStale = !!item.model && (() => {
          const known = new Set([...aliases, ...groups.flatMap((g) => g.models.map((m) => m.id))]);
          return !known.has(item.id);
        })();
        return h('div', {
          key: item.id,
          role: 'option', 'aria-selected': isCurrent ? true : false,
          'data-highlighted': isHighlighted ? 'true' : undefined,
          title: item.alias ? item.id : (item.model ? `${item.model.id}${item.model.name && item.model.name !== item.model.id ? ` — ${item.model.name}` : ''}` : item.id),
          onMouseEnter: () => setHighlight(myIdx),
          onMouseDown: (e) => { e.preventDefault(); },
          onClick: () => choose(item.id),
          style: {
            display: 'flex', alignItems: 'center', gap: 8,
            padding: '6px 10px', borderRadius: 'var(--dsw-radius-sm)',
            cursor: 'pointer', fontSize: 13, lineHeight: 1.4,
            background: isHighlighted ? 'var(--dsw-alias-bg-layer-3)' : 'transparent',
            color: 'var(--dsw-alias-label-primary)',
          },
        },
          h('span', {
            'aria-hidden': true,
            style: {
              width: 16, flex: '0 0 16px', textAlign: 'center',
              color: 'var(--dsw-alias-state-success-primary)', fontWeight: 700,
            },
          }, isCurrent ? '✓' : ''),
          h('span', {
            style: { flex: 1, minWidth: 0, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' },
          },
            item.alias
              ? item.id
              : (item.model ? modelDisplay(item.model) : item.id),
          ),
          item.alias && ALIAS_DESCRIPTIONS[item.id]
            ? h('span', {
                style: {
                  flex: '0 1 auto', minWidth: 0, fontSize: 12,
                  color: 'var(--dsw-alias-label-dimmed)',
                  overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap',
                },
              }, ALIAS_DESCRIPTIONS[item.id])
            : null,
          isItemStale
            ? h('span', {
                'aria-hidden': true, title: 'Not exposed by this host',
                style: {
                  width: 8, height: 8, borderRadius: 999, flex: '0 0 8px',
                  background: 'var(--dsw-alias-state-error-primary)',
                },
              })
            : null,
        );
      });

      return h('div', {
        ref: rootRef,
        style: { position: 'relative', width: '100%', minWidth: 0 },
      },
        h('button', {
          ref: buttonRef,
          type: 'button',
          disabled,
          'aria-haspopup': 'listbox',
          'aria-expanded': open,
          'aria-label': label,
          title: currentValue || label,
          onClick: () => { if (!disabled) setOpen((v) => !v); },
          onKeyDown,
          onMouseEnter: () => setHovered(true),
          onMouseLeave: () => setHovered(false),
          style: btnStyle,
        },
          h('span', {
            style: {
              flex: 1, minWidth: 0, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap',
              color: isStale ? 'var(--dsw-alias-state-error-primary)' : 'var(--dsw-alias-label-primary)',
            },
          }, currentValue || 'Select model…'),
          busy
            ? h('span', { style: { flex: '0 0 auto', fontSize: 12, color: 'var(--dsw-alias-label-dimmed)' } }, 'Saving…')
            : null,
          h('span', {
            'aria-hidden': true,
            style: { flex: '0 0 auto', color: 'var(--dsw-alias-label-dimmed)', fontSize: 11 },
          }, open ? '▴' : '▾'),
        ),
        open
          ? h('div', {
              style: {
                position: 'absolute', left: 0, right: 0, top: 'calc(100% + 4px)', zIndex: 40,
                border: '1px solid var(--dsw-alias-border-l2)', borderRadius: 'var(--dsw-radius-md)',
                background: 'var(--dsw-alias-bg-layer-2)',
                boxShadow: '0 8px 24px rgba(0,0,0,0.18)',
                display: 'flex', flexDirection: 'column', maxHeight: 320,
              },
            },
              h('div', { style: { padding: 8, borderBottom: '1px solid var(--dsw-alias-border-l1)' } },
                h('input', {
                  ref: searchRef,
                  type: 'text', value: filter,
                  'aria-label': 'Filter models',
                  placeholder: 'Filter models…',
                  onChange: (e) => { onFilterChange(e.target.value); setHighlight(0); },
                  onKeyDown,
                  style: {
                    width: '100%', boxSizing: 'border-box', height: 32, padding: '0 10px',
                    borderRadius: 'var(--dsw-radius-sm)',
                    border: '1px solid var(--dsw-alias-border-l2)',
                    background: 'var(--dsw-alias-bg-layer-1)',
                    color: 'var(--dsw-alias-label-primary)', fontSize: 13, outline: 'none',
                  },
                  onFocus: (e) => { e.currentTarget.style.borderColor = 'var(--dsw-alias-border-l3)'; },
                  onBlur: (e) => { e.currentTarget.style.borderColor = 'var(--dsw-alias-border-l2)'; },
                }),
              ),
              h('div', {
                ref: listRef, role: 'listbox', 'aria-label': label,
                style: { overflowY: 'auto', padding: 6 },
              },
                menuItems.length
                  ? menuItems
                  : h('div', {
                      style: { padding: '10px', fontSize: 13, color: 'var(--dsw-alias-label-dimmed)' },
                    }, 'No models match.'),
              ),
            )
          : null,
      );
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
      const [savingRole, setSavingRole] = useState(null);
      const [tab, setTab] = useState('models');
      const [query, setQuery] = useState('');
      const [modelFilter, setModelFilter] = useState('');
      const [hoveredSkill, setHoveredSkill] = useState(null);
      const [hoveredBtn, setHoveredBtn] = useState(null);
      const searchRef = useRef(null);
      const toastTimer = useRef(null);

      const refresh = async () => {
        if (typeof loadState !== 'function') { setError('pstack Remote unavailable.'); return; }
        const result = unwrap(await settle(() => loadState()));
        if (result.failed) { setError(result.failed); return; }
        setState(result.value);
        setError('');
      };

      useEffect(() => { void refresh(); }, []);

      // "/" focuses search unless the user is already typing somewhere.
      useEffect(() => {
        const onKey = (e) => {
          if (e.key !== '/') return;
          const t = e.target;
          const tag = t && t.tagName;
          if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || (t && t.isContentEditable)) return;
          e.preventDefault();
          try { searchRef.current?.focus(); } catch { /* noop */ }
        };
        document.addEventListener('keydown', onKey);
        return () => document.removeEventListener('keydown', onKey);
      }, []);

      const dismissToast = () => {
        setError('');
        setNotice('');
        if (toastTimer.current) { clearTimeout(toastTimer.current); toastTimer.current = null; }
      };

      const showSuccess = (msg) => {
        setNotice(msg);
        setError('');
        if (toastTimer.current) clearTimeout(toastTimer.current);
        toastTimer.current = setTimeout(() => { setNotice(''); }, 4000);
      };

      const run = async (operation) => {
        setBusy(true); setError(''); setNotice('');
        try { await operation(); }
        finally { setBusy(false); }
      };

      const onBudget = (budget) => run(async () => {
        const result = unwrap(await settle(() => applyBudget({ budget })));
        if (result.failed) { setError(result.failed); return; }
        setState(result.value);
        showSuccess(`Budget set to ${result.value.budget}.`);
      });

      // Seat-exact replacement: single -> [modelId]; panel/judge-pool ->
      // swap only seatIndex, keep length and other seats verbatim. Empty
      // current falls back to [modelId] so the first write seeds the role.
      // Never truncates: the wire model list length is preserved.
      const onModel = (role, seatIndex, modelId) => {
        const roleInfo = state?.roles?.[role];
        const current = Array.isArray(roleInfo?.models) ? roleInfo.models : [];
        const kind = roleInfo?.kind;
        const models = kind === 'single' || current.length === 0
          ? [modelId]
          : current.map((v, i) => (i === seatIndex ? modelId : v));
        setSavingRole(role);
        void run(async () => {
          const result = unwrap(await settle(() => applyRole({ role, models })));
          if (result.failed) { setError(result.failed); return; }
          setState(result.value);
          const seatLabel = kind === 'single' ? '' : ` seat ${seatIndex + 1}`;
          showSuccess(`${role}${seatLabel} set to ${modelId}.`);
        }).finally(() => setSavingRole(null));
      };

      const onRun = (skill, prompt) => {
        if (typeof runSkill === 'function') runSkill(skill, prompt);
      };

      const detectedModels = Array.isArray(state?.models) ? state.models : [];
      const aliases = Array.isArray(state?.aliases) && state.aliases.length ? state.aliases : ALIASES;
      const knownIds = useMemo(() => {
        const s = new Set(aliases);
        detectedModels.forEach((m) => { if (m && m.id) s.add(m.id); });
        return s;
      }, [detectedModels, aliases]);

      const modelGroups = useMemo(() => {
        const byProvider = new Map();
        detectedModels.forEach((m) => {
          if (!m || !m.id) return;
          const p = modelProvider(m);
          if (!byProvider.has(p)) byProvider.set(p, []);
          byProvider.get(p).push(m);
        });
        return [...byProvider.entries()]
          .sort((a, b) => a[0].localeCompare(b[0]))
          .map(([provider, models]) => ({
            provider,
            models: [...models].sort((a, b) => String(a.id).localeCompare(String(b.id))),
          }));
      }, [detectedModels]);

      // Global search (header) filters the Skills list. Model dropdowns
      // use only their own filter, so a skills query never empties a menu.
      const effectiveModelQuery = modelFilter;

      const skills = Array.isArray(state?.skills) ? state.skills : [];
      const skillDescriptions = (state && state.skillDescriptions) || {};
      const agents = Array.isArray(state?.agents) ? state.agents : [];

      const filteredSkills = useMemo(() => {
        const q = query.trim().toLowerCase();
        if (!q) return skills;
        return skills.filter((name) => {
          const desc = typeof skillDescriptions[name] === 'string' ? skillDescriptions[name] : '';
          return name.toLowerCase().includes(q) || desc.toLowerCase().includes(q);
        });
      }, [skills, query, skillDescriptions]);

      // --- Styles -------------------------------------------------------
      const pageStyle = {
        display: 'flex', width: '100%', height: '100%', minWidth: 0, minHeight: 0,
        overflow: 'hidden', color: 'var(--dsw-alias-label-primary)',
        background: 'var(--dsw-alias-bg-base)', fontSize: 14, lineHeight: 1.6,
      };
      const scrollStyle = { flex: 1, minHeight: 0, overflow: 'auto', position: 'relative' };
      const contentStyle = {
        maxWidth: 1100, margin: '0 auto', width: '100%',
        padding: '0 clamp(12px, 3vw, 24px) 40px', boxSizing: 'border-box',
        display: 'flex', flexDirection: 'column', minHeight: '100%',
      };

      const headerSub = state?.present
        ? [
            state.root ? shortPath(state.root) : '',
            state.modelsPath ? `config: ${shortPath(state.modelsPath)}` : '',
            state.budget ? `budget ${state.budget} (${DEFAULT_BUDGET_REASONING[state.budget] || DEFAULT_BUDGET_LABEL[state.budget] || ''})`.replace(/\s\(\s*\)$/, '') : '',
            skills.length ? `${skills.length} skills` : '',
            detectedModels.length ? `${detectedModels.length} models` : '',
          ].filter(Boolean).join(' · ')
        : 'Configure pstack models per role and run its skills.';

      const budgetControl = state?.present
        ? h('div', {
            role: 'group', 'aria-label': 'Budget preset',
            style: {
              display: 'inline-flex', padding: 2, gap: 2, borderRadius: 'var(--dsw-radius-md)',
              border: '1px solid var(--dsw-alias-border-l2)', background: 'var(--dsw-alias-bg-layer-1)',
            },
          }, BUDGETS.map(({ id: budget, sublabel }) => {
            const active = budget === state.budget;
            return h('button', {
              key: budget, type: 'button',
              disabled: busy,
              title: `${budget} · reasoning ${sublabel}`,
              'aria-pressed': active,
              onClick: () => onBudget(budget),
              style: {
                display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
                minWidth: 64, padding: '5px 10px', border: 0, borderRadius: 'var(--dsw-radius-sm)',
                cursor: busy ? 'not-allowed' : 'pointer',
                background: active ? 'var(--dsw-alias-button-primary-fill)' : 'transparent',
                color: active ? 'var(--dsw-alias-label-primary-inverted)' : 'var(--dsw-alias-label-secondary)',
                fontSize: 12, fontWeight: active ? 600 : 400, lineHeight: 1.25,
              },
            },
              budget,
              h('span', { style: { fontSize: 10, fontWeight: 400, opacity: 0.85 } }, sublabel),
            );
          }))
        : null;

      const actionBtn = (key, label, onClick, primary) => {
        const hov = hoveredBtn === key;
        return h('button', {
          type: 'button', disabled: busy || !state?.present,
          title: label, 'aria-label': label,
          onClick,
          onMouseEnter: () => setHoveredBtn(key),
          onMouseLeave: () => setHoveredBtn(null),
          style: primary
            ? {
                height: 32, fontSize: 13, fontWeight: 600, lineHeight: '20px', padding: '0 12px',
                borderRadius: 'var(--dsw-radius-md)',
                border: '1px solid var(--dsw-alias-button-primary-fill)',
                background: 'var(--dsw-alias-button-primary-fill)',
                color: 'var(--dsw-alias-label-primary-inverted)',
                cursor: busy || !state?.present ? 'not-allowed' : 'pointer',
                opacity: busy || !state?.present ? 0.6 : hov ? 0.92 : 1,
              }
            : {
                height: 32, fontSize: 13, lineHeight: '20px', padding: '0 12px',
                borderRadius: 'var(--dsw-radius-md)',
                border: `1px solid ${hov ? 'var(--dsw-alias-border-l3)' : 'var(--dsw-alias-border-l2)'}`,
                background: hov ? 'var(--dsw-alias-bg-layer-2)' : 'var(--dsw-alias-bg-layer-1)',
                color: 'var(--dsw-alias-label-primary)',
                cursor: busy || !state?.present ? 'not-allowed' : 'pointer',
              },
        }, label);
      };

      const header = h('div', {
        style: {
          position: 'sticky', top: 0, zIndex: 30,
          background: 'var(--dsw-alias-bg-base)',
          borderBottom: '1px solid var(--dsw-alias-border-l1)',
          paddingTop: 16, paddingBottom: 12, marginBottom: 0,
        },
      },
        h('div', {
          style: {
            display: 'flex', flexWrap: 'wrap', alignItems: 'flex-start',
            justifyContent: 'space-between', gap: 16,
          },
        },
          h('div', { style: { flex: '1 1 260px', minWidth: 0 } },
            h('h1', { style: { margin: 0, fontSize: 20, lineHeight: '28px', fontWeight: 600 } }, 'pstack'),
            h('p', {
              style: {
                margin: '2px 0 0', fontSize: 12, color: 'var(--dsw-alias-label-secondary)',
                overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap',
              },
              title: state?.present ? [state.root, state.modelsPath, state.budget].filter(Boolean).join(' · ') : undefined,
            }, headerSub),
          ),
          h('div', {
            style: { display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 8 },
          },
            budgetControl,
            actionBtn('poteto-mode', 'Run /poteto-mode', () => onRun('poteto-mode', '/poteto-mode '), true),
            actionBtn('poteto-help', 'Help', () => onRun('poteto-help', '/poteto-help '), false),
            actionBtn('setup', 'Setup', () => onRun('setup-pstack', '/setup-pstack '), false),
          ),
        ),
        // Tabs + global search.
        h('div', {
          style: {
            display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 12,
            marginTop: 14,
          },
        },
          h('div', {
            role: 'tablist', 'aria-label': 'pstack sections',
            style: {
              display: 'inline-flex', padding: 2, gap: 2, borderRadius: 'var(--dsw-radius-md)',
              border: '1px solid var(--dsw-alias-border-l2)', background: 'var(--dsw-alias-bg-layer-1)',
            },
          },
            ['models', 'skills'].map((t) => {
              const active = tab === t;
              return h('button', {
                key: t, type: 'button', role: 'tab', 'aria-selected': active,
                onClick: () => setTab(t),
                style: {
                  minWidth: 84, padding: '6px 14px', border: 0, borderRadius: 'var(--dsw-radius-sm)',
                  cursor: 'pointer', fontSize: 13, fontWeight: active ? 600 : 400,
                  background: active ? 'var(--dsw-alias-bg-layer-3)' : 'transparent',
                  color: active ? 'var(--dsw-alias-label-primary)' : 'var(--dsw-alias-label-secondary)',
                },
              }, t === 'models' ? 'Models' : 'Skills');
            }),
          ),
          h('div', { style: { flex: '1 1 200px', minWidth: 160, maxWidth: 420 } },
            h('input', {
              ref: searchRef, type: 'text', value: query,
              'aria-label': 'Search skills',
              placeholder: 'Search skills…  ( / )',
              onChange: (e) => setQuery(e.target.value),
              style: {
                width: '100%', boxSizing: 'border-box', height: 32, padding: '0 10px',
                borderRadius: 'var(--dsw-radius-md)',
                border: '1px solid var(--dsw-alias-border-l2)',
                background: 'var(--dsw-alias-bg-layer-1)',
                color: 'var(--dsw-alias-label-primary)', fontSize: 13, outline: 'none',
              },
              onFocus: (e) => { e.currentTarget.style.borderColor = 'var(--dsw-alias-border-l3)'; },
              onBlur: (e) => { e.currentTarget.style.borderColor = 'var(--dsw-alias-border-l2)'; },
            }),
          ),
          query
            ? h('button', {
                type: 'button', 'aria-label': 'Clear search',
                onClick: () => setQuery(''),
                style: {
                  height: 32, padding: '0 10px', borderRadius: 'var(--dsw-radius-md)',
                  border: '1px solid var(--dsw-alias-border-l2)',
                  background: 'var(--dsw-alias-bg-layer-1)',
                  color: 'var(--dsw-alias-label-secondary)', cursor: 'pointer', fontSize: 13,
                },
              }, 'Clear')
            : null,
        ),
      );

      const toast = (notice || error)
        ? h('div', {
            role: error ? 'alert' : 'status',
            style: {
              position: 'sticky', top: 0, zIndex: 40,
              display: 'flex', alignItems: 'flex-start', gap: 10,
              margin: '12px 0 0', padding: '10px 12px',
              borderRadius: 'var(--dsw-radius-md)',
              border: `1px solid ${error ? 'var(--dsw-alias-state-error-primary)' : 'var(--dsw-alias-state-success-primary)'}`,
              background: 'var(--dsw-alias-bg-layer-2)',
              color: error ? 'var(--dsw-alias-state-error-primary)' : 'var(--dsw-alias-state-success-primary)',
              fontSize: 13,
            },
          },
            h('span', { style: { flex: 1, minWidth: 0 } }, error || notice),
            h('button', {
              type: 'button', 'aria-label': 'Dismiss', title: 'Dismiss',
              onClick: dismissToast,
              style: {
                flex: '0 0 auto', width: 24, height: 24, padding: 0, border: 0, borderRadius: 'var(--dsw-radius-sm)',
                background: 'transparent', color: 'inherit', cursor: 'pointer', fontSize: 14, lineHeight: 1,
              },
            }, '×'),
          )
        : null;

      const loadingBlock = !state && !error
        ? h('div', { style: { display: 'flex', flexDirection: 'column', gap: 12, marginTop: 16 } },
            h('p', { style: { margin: 0, fontSize: 13, color: 'var(--dsw-alias-label-secondary)' } }, 'Loading pstack…'),
            [0, 1, 2].map((i) => h('div', {
              key: i,
              style: {
                height: 72, borderRadius: 'var(--dsw-radius-md)',
                border: '1px solid var(--dsw-alias-border-l1)',
                background: 'var(--dsw-alias-bg-layer-2)',
              },
            })),
          )
        : null;

      const errorBlock = !state && error
        ? h('div', {
            style: {
              marginTop: 16, padding: 16, borderRadius: 'var(--dsw-radius-md)',
              border: '1px solid var(--dsw-alias-border-l1)', background: 'var(--dsw-alias-bg-layer-1)',
            },
          },
            h('p', { style: { margin: '0 0 10px', fontSize: 13, color: 'var(--dsw-alias-state-error-primary)' } }, error),
            h('button', {
              type: 'button', disabled: busy,
              onClick: () => { setError(''); void refresh(); },
              style: {
                height: 32, padding: '0 12px', borderRadius: 'var(--dsw-radius-md)',
                border: '1px solid var(--dsw-alias-border-l2)',
                background: 'var(--dsw-alias-bg-layer-2)', color: 'var(--dsw-alias-label-primary)',
                cursor: busy ? 'not-allowed' : 'pointer', fontSize: 13,
              },
            }, 'Retry'),
          )
        : null;

      const notPresentBlock = state && !state.present
        ? h('div', {
            style: {
              marginTop: 16, padding: 16, borderRadius: 'var(--dsw-radius-md)',
              border: '1px solid var(--dsw-alias-border-l1)', background: 'var(--dsw-alias-bg-layer-1)',
            },
          },
            h('p', { style: { margin: 0, fontSize: 13, color: 'var(--dsw-alias-label-secondary)' } },
              `pstack skills not found under ${state.root}/skills. The panel reads the DSH port in this repository.`),
          )
        : null;

      // --- Models tab ---------------------------------------------------
      const roleCards = state?.present
        ? h('div', { style: { display: 'flex', flexDirection: 'column', gap: 10 } },
            h('p', {
              style: { margin: '12px 0 0', fontSize: 12, color: 'var(--dsw-alias-label-dimmed)' },
            }, 'Panel roles keep seat count · Judge pool saves preference order'),
            detectedModels.length === 0
              ? h('p', {
                  style: { margin: 0, fontSize: 13, color: 'var(--dsw-alias-label-secondary)' },
                }, 'No models detected from this host.')
              : null,
            ROLES.map((role) => {
              const roleInfo = state.roles?.[role];
              const kind = roleInfo?.kind ?? 'single';
              const current = Array.isArray(roleInfo?.models) ? roleInfo.models : [];
              const seatCount = kind === 'single' ? 1 : Math.max(current.length, 1);
              const seats = kind === 'single'
                ? [{ idx: 0, value: current[0] ?? null }]
                : Array.from({ length: seatCount }, (_, i) => ({ idx: i, value: current[i] ?? null }));
              const isSaving = savingRole === role;
              return h('div', {
                key: role,
                style: {
                  padding: 14, borderRadius: 'var(--dsw-radius-md)',
                  border: '1px solid var(--dsw-alias-border-l1)',
                  background: 'var(--dsw-alias-bg-layer-1)',
                  display: 'flex', flexDirection: 'column', gap: 10,
                },
              },
                h('div', {
                  style: { display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 8 },
                },
                  h('span', { style: { fontWeight: 600, fontSize: 14 } }, role),
                  h('span', {
                    style: {
                      fontSize: 11, fontWeight: 600, padding: '1px 8px', borderRadius: 999,
                      border: '1px solid var(--dsw-alias-border-l2)',
                      background: 'var(--dsw-alias-bg-layer-2)',
                      color: 'var(--dsw-alias-label-secondary)',
                    },
                  }, kindLabel(kind, kind === 'single' ? 1 : current.length)),
                  isSaving
                    ? h('span', { style: { fontSize: 12, color: 'var(--dsw-alias-label-dimmed)' } }, 'Saving…')
                    : null,
                ),
                // Current values as chips (read-only summary above editors).
                current.length > 0
                  ? h('div', { style: { display: 'flex', flexWrap: 'wrap', gap: 6 } },
                      current.map((v, i) => h('span', {
                        key: i, title: v,
                        style: {
                          fontSize: 12, padding: '2px 8px', borderRadius: 999,
                          border: '1px solid var(--dsw-alias-border-l2)',
                          background: 'var(--dsw-alias-bg-layer-2)',
                          color: knownIds.has(v) ? 'var(--dsw-alias-label-primary)' : 'var(--dsw-alias-state-error-primary)',
                          maxWidth: 320, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap',
                        },
                      }, kind === 'single' ? v : `${i + 1}: ${v}`)),
                    )
                  : h('span', { style: { fontSize: 12, color: 'var(--dsw-alias-label-dimmed)' } }, '(skill default — no line)'),
                seats.map((seat) => {
                  const stale = !!seat.value && !knownIds.has(seat.value);
                  const showStale = stale;
                  return h('div', {
                    key: seat.idx,
                    style: { display: 'flex', flexDirection: 'column', gap: 4 },
                  },
                    kind !== 'single'
                      ? h('label', { style: { fontSize: 12, color: 'var(--dsw-alias-label-dimmed)' } }, `Seat ${seat.idx + 1}/${seatCount}`)
                      : null,
                    h(ModelDropdown, {
                      label: `${role} seat ${seat.idx + 1}`,
                      currentValue: seat.value,
                      isStale: stale,
                      disabled: busy,
                      busy: isSaving,
                      groups: modelGroups,
                      aliases,
                      filter: effectiveModelQuery,
                      onFilterChange: setModelFilter,
                      onSelect: (modelId) => onModel(role, seat.idx, modelId),
                    }),
                    showStale
                      ? h('span', {
                          style: { fontSize: 12, color: 'var(--dsw-alias-state-error-primary)' },
                        }, `${seat.value} — not exposed by this host`)
                      : null,
                  );
                }),
              );
            }),
          )
        : null;

      // --- Skills tab ---------------------------------------------------
      const skillsBlock = state?.present
        ? h('div', { style: { marginTop: 12 } },
            h('p', { style: { margin: '0 0 10px', fontSize: 13, color: 'var(--dsw-alias-label-secondary)' } },
              `${filteredSkills.length} skill${filteredSkills.length === 1 ? '' : 's'}`,
              query ? ` matching “${query}”` : ''),
            filteredSkills.length > 0
              ? h('div', {
                  style: {
                    display: 'grid', gap: 8,
                    gridTemplateColumns: 'repeat(auto-fill,minmax(280px,1fr))',
                  },
                }, filteredSkills.map((name) => {
                  const desc = typeof skillDescriptions[name] === 'string' ? skillDescriptions[name] : '';
                  const hov = hoveredSkill === name;
                  return h('button', {
                    key: name, type: 'button',
                    title: desc ? `/${name} — ${desc}` : `/${name}`,
                    'aria-label': `Run /${name}`,
                    disabled: busy,
                    onClick: () => onRun(name, `/${name} `),
                    onMouseEnter: () => setHoveredSkill(name),
                    onMouseLeave: () => setHoveredSkill(null),
                    onFocus: () => setHoveredSkill(name),
                    onBlur: () => setHoveredSkill(null),
                    style: {
                      display: 'flex', alignItems: 'center', gap: 10,
                      padding: '10px 12px', textAlign: 'left', width: '100%', boxSizing: 'border-box',
                      borderRadius: 'var(--dsw-radius-md)',
                      border: `1px solid ${hov ? 'var(--dsw-alias-border-l3)' : 'var(--dsw-alias-border-l1)'}`,
                      background: hov ? 'var(--dsw-alias-bg-layer-2)' : 'var(--dsw-alias-bg-layer-1)',
                      color: 'var(--dsw-alias-label-primary)', cursor: busy ? 'not-allowed' : 'pointer',
                      fontSize: 13, minWidth: 0,
                    },
                  },
                    h('span', {
                      style: { flex: '0 0 auto', fontWeight: 600, fontFamily: 'ui-monospace, SFMono-Regular, Menlo, monospace' },
                    }, h(Highlighted, { text: `/${name}`, query })),
                    h('span', {
                      style: {
                        flex: 1, minWidth: 0, color: 'var(--dsw-alias-label-secondary)', fontSize: 12,
                        overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap',
                      },
                    }, desc ? h(Highlighted, { text: desc, query }) : ''),
                    h('span', {
                      'aria-hidden': true,
                      style: {
                        flex: '0 0 auto', fontSize: 14, lineHeight: 1,
                        color: hov ? 'var(--dsw-alias-label-primary)' : 'var(--dsw-alias-label-dimmed)',
                      },
                    }, hov ? '→' : '+'),
                  );
                }))
              : skills.length > 0
                ? h('div', {
                    style: {
                      padding: 16, borderRadius: 'var(--dsw-radius-md)',
                      border: '1px solid var(--dsw-alias-border-l1)', background: 'var(--dsw-alias-bg-layer-1)',
                      display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 10,
                    },
                  },
                    h('span', { style: { fontSize: 13, color: 'var(--dsw-alias-label-secondary)' } },
                      `No skills match “${query}”`),
                    h('button', {
                      type: 'button', onClick: () => setQuery(''),
                      style: {
                        height: 28, padding: '0 10px', borderRadius: 'var(--dsw-radius-md)',
                        border: '1px solid var(--dsw-alias-border-l2)',
                        background: 'var(--dsw-alias-bg-layer-2)', color: 'var(--dsw-alias-label-primary)',
                        cursor: 'pointer', fontSize: 12,
                      },
                    }, 'Clear'),
                  )
                : h('p', { style: { margin: 0, fontSize: 13, color: 'var(--dsw-alias-label-secondary)' } }, 'No skills found.'),
            agents.length > 0
              ? h('div', { style: { marginTop: 20 } },
                  h('h3', { style: { margin: '0 0 8px', fontSize: 13, fontWeight: 600 } }, 'Subagent briefs'),
                  h('div', { style: { display: 'flex', flexWrap: 'wrap', gap: 6 } },
                    agents.map((name) => h('span', {
                      key: name,
                      style: {
                        fontSize: 12, padding: '2px 8px', borderRadius: 999,
                        border: '1px solid var(--dsw-alias-border-l2)',
                        background: 'var(--dsw-alias-bg-layer-2)',
                        color: 'var(--dsw-alias-label-secondary)',
                      },
                    }, name)),
                  ),
                )
              : null,
          )
        : null;

      return h('div', { style: pageStyle },
        h('div', { style: scrollStyle },
          h('div', { style: contentStyle },
            header,
            toast,
            loadingBlock,
            errorBlock,
            notPresentBlock,
            tab === 'models' ? roleCards : skillsBlock,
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
