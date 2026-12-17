window.__ModuleLoader__.load({
  id: '@local/dsh-opencode-console',
  factory(require) {
    const React = require('react');
    const h = React.createElement;
    const { useEffect, useState } = React;

    const PACKAGE_NAME = '@local/dsh-opencode-console';
    const REMOTE_NS = 'opencodeConsoleUsage';
    const PANEL_ID = 'opencode-console';
    const LOCALE_NS = 'opencodeConsole';
    const POLL_MS = 60000;

    const COLORS = {
      text: 'var(--dsw-alias-label-primary)',
      sub: 'var(--dsw-alias-label-secondary)',
      dim: 'var(--dsw-alias-label-dimmed)',
      border: 'var(--dsw-alias-border-l2)',
      borderSoft: 'var(--dsw-alias-border-l1)',
      layer1: 'var(--dsw-alias-bg-layer-1)',
      layer2: 'var(--dsw-alias-bg-layer-2)',
      base: 'var(--dsw-alias-bg-base)',
      error: 'var(--dsw-alias-state-error-primary)',
      success: 'var(--dsw-alias-state-success-primary)',
      primary: 'var(--dsw-alias-button-primary-fill)',
      inverted: 'var(--dsw-alias-label-primary-inverted)',
    };

    const EN = {
      nav: 'OpenCode Console',
      title: 'OpenCode Console',
      subtitle: 'Workspace usage and active models',
      refresh: 'Refresh',
      refreshing: 'Refreshing…',
      openConsole: 'Open Console',
      loading: 'Loading OpenCode Console…',
      signInTitle: "OpenCode Console isn't signed in",
      errorTitle: 'OpenCode Console is unavailable',
      retry: 'Retry',
      goUsage: 'Go usage',
      chipGo: 'Go {percent}%',
      chipSpend: '{cost} · 7d',
      chipTitle: 'OpenCode Console: {summary}. Open the usage panel.',
      chipUnavailable: 'Console —',
      chipUnavailableTitle: 'OpenCode Console is unavailable or signed out. Open the panel for details.',
      summaryGo: 'Go {percent}% of a limit used',
      summarySpend: '7-day spend {cost}',
      'meter.rolling': 'Rolling',
      'meter.weekly': 'Weekly',
      'meter.monthly': 'Monthly',
      limited: 'limit reached',
      resetsAt: 'Resets {date}',
      budgets: 'Budgets',
      noBudgets: 'No budget policies apply to this account.',
      budget: 'Budget',
      'scope.each': 'each member',
      'scope.combined': 'combined',
      'coverage.models': 'models only',
      'coverage.all': 'all spend',
      'per.set': 'one set',
      'per.model': 'per model',
      shared: 'shared',
      spend: 'Spend',
      range7d: 'Last 7 days',
      range30d: 'Last 30 days',
      requests: '{count} requests',
      tokens: '{input} in · {output} out',
      noUsage: 'No usage in this period.',
      topModels: 'Top models',
      models: 'Active models',
      noModels: 'No tool-capable chat models in this workspace.',
      otherModels: '{count} other models are not shown (media, embeddings, and other types).',
      chatModels: '{count} chat models',
      modelsUnavailable: 'The active model list is unavailable right now.',
      budgetsDenied: 'Budgets require an owner or admin session.',
      budgetsUnavailable: 'Budgets are unavailable right now.',
      spendDenied: 'Usage spend requires an owner or admin session.',
      spendUnavailable: 'Usage spend is unavailable right now.',
      spendChartLabel: 'Daily spend for the last 7 days: {total}',
      stale: "Couldn't refresh: {error}. Showing the snapshot from {time}.",
      free: 'Free',
      reasoning: 'Reasoning',
      image: 'Image',
      modelMeta: '{context} context · {output} output',
      modelEfforts: 'Efforts: {efforts}',
      billing: 'Billing',
      billingNote: 'The Console API does not expose the prepaid credit balance; open Console Activity, then Billing.',
      billingLink: 'Open Console Activity',
      updatedAt: 'Updated {time} · refreshes every {seconds}s',
      warnings: 'Some sources were unavailable:',
    };

    const ES = {
      nav: 'OpenCode Console',
      title: 'OpenCode Console',
      subtitle: 'Uso del workspace y modelos activos',
      refresh: 'Actualizar',
      refreshing: 'Actualizando…',
      openConsole: 'Abrir Console',
      loading: 'Cargando OpenCode Console…',
      signInTitle: 'OpenCode Console no tiene sesión iniciada',
      errorTitle: 'OpenCode Console no está disponible',
      retry: 'Reintentar',
      goUsage: 'Uso de Go',
      chipGo: 'Go {percent}%',
      chipSpend: '{cost} · 7d',
      chipTitle: 'OpenCode Console: {summary}. Abrir el panel de uso.',
      chipUnavailable: 'Console —',
      chipUnavailableTitle: 'OpenCode Console no está disponible o no tiene sesión iniciada. Abrí el panel para ver detalles.',
      summaryGo: 'Go {percent}% de un límite usado',
      summarySpend: 'Gasto de 7 días {cost}',
      'meter.rolling': 'Móvil',
      'meter.weekly': 'Semanal',
      'meter.monthly': 'Mensual',
      limited: 'límite alcanzado',
      resetsAt: 'Se reinicia {date}',
      budgets: 'Presupuestos',
      noBudgets: 'No hay presupuestos aplicables a esta cuenta.',
      budget: 'Presupuesto',
      'scope.each': 'por miembro',
      'scope.combined': 'combinado',
      'coverage.models': 'solo modelos',
      'coverage.all': 'todo el gasto',
      'per.set': 'un conjunto',
      'per.model': 'por modelo',
      shared: 'compartido',
      spend: 'Gasto',
      range7d: 'Últimos 7 días',
      range30d: 'Últimos 30 días',
      requests: '{count} solicitudes',
      tokens: '{input} entrada · {output} salida',
      noUsage: 'Sin uso en este período.',
      topModels: 'Modelos con más gasto',
      models: 'Modelos activos',
      noModels: 'No hay modelos de chat con herramientas en este workspace.',
      otherModels: '{count} modelos más no se muestran (media, embeddings y otros tipos).',
      chatModels: '{count} modelos de chat',
      modelsUnavailable: 'La lista de modelos activos no está disponible ahora.',
      budgetsDenied: 'Los presupuestos requieren una sesión de owner o admin.',
      budgetsUnavailable: 'Los presupuestos no están disponibles ahora.',
      spendDenied: 'El gasto de uso requiere una sesión de owner o admin.',
      spendUnavailable: 'El gasto de uso no está disponible ahora.',
      spendChartLabel: 'Gasto diario de los últimos 7 días: {total}',
      stale: 'No se pudo actualizar: {error}. Se muestra la instantánea de las {time}.',
      free: 'Gratis',
      reasoning: 'Razonamiento',
      image: 'Imagen',
      modelMeta: '{context} contexto · {output} salida',
      modelEfforts: 'Esfuerzos: {efforts}',
      billing: 'Facturación',
      billingNote: 'La API de Console no expone el saldo prepago de créditos; abrí Actividad de Console y luego Facturación.',
      billingLink: 'Abrir actividad de Console',
      updatedAt: 'Actualizado {time} · se refresca cada {seconds}s',
      warnings: 'Algunas fuentes no estuvieron disponibles:',
    };

    function formatUsd(value) {
      if (typeof value !== 'number' || !Number.isFinite(value)) return '—';
      if (value === 0) return '$0';
      if (Math.abs(value) < 0.01) return `$${value.toFixed(4)}`;
      return `$${value.toFixed(2)}`;
    }

    function formatTokens(value) {
      if (typeof value !== 'number' || !Number.isFinite(value)) return '—';
      if (value >= 1e9) return `${(value / 1e9).toFixed(1)}B`;
      if (value >= 1e6) return `${(value / 1e6).toFixed(1)}M`;
      if (value >= 1e3) return `${(value / 1e3).toFixed(1)}k`;
      return String(value);
    }

    function formatClock(timestamp) {
      try {
        return new Date(timestamp).toLocaleTimeString(undefined, { hour: '2-digit', minute: '2-digit' });
      } catch {
        return '';
      }
    }

    function formatReset(value, t) {
      if (!value) return '';
      const date = new Date(value);
      if (Number.isNaN(date.getTime())) return '';
      const text = date.toLocaleString(undefined, { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });
      return t('resetsAt', { date: text });
    }

    function GaugeIcon({ size = 14 }) {
      return h('svg', {
        width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor',
        strokeWidth: 1.9, strokeLinecap: 'round', strokeLinejoin: 'round', 'aria-hidden': true,
      },
        h('path', { d: 'M4 14a8 8 0 1 1 16 0' }),
        h('path', { d: 'M12 14l3.5-3.5' }),
      );
    }

    function PanelIcon({ size = 18 }) {
      return h('svg', {
        width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor',
        strokeWidth: 1.7, strokeLinecap: 'round', strokeLinejoin: 'round', 'aria-hidden': true,
      },
        h('rect', { x: 3, y: 4, width: 18, height: 16, rx: 3 }),
        h('path', { d: 'M7 15a4 4 0 0 1 8 0' }),
        h('path', { d: 'M11 15l2.2-2.2' }),
        h('path', { d: 'M16 9h2' }),
      );
    }

    function Card(props) {
      return h('section', {
        style: {
          background: COLORS.layer1,
          border: `1px solid ${COLORS.border}`,
          borderRadius: 'var(--dsw-radius-md)',
          padding: '14px 16px',
          display: 'flex',
          flexDirection: 'column',
          gap: 10,
          minWidth: 0,
          ...(props.style || {}),
        },
      }, props.children);
    }

    function SectionTitle({ children }) {
      return h('h2', { style: { margin: 0, fontSize: 14, fontWeight: 600, color: COLORS.text } }, children);
    }

    function Muted({ children, style }) {
      return h('span', { style: { fontSize: 12, color: COLORS.dim, ...(style || {}) } }, children);
    }

    function Pill({ children, tone }) {
      const color = tone === 'success' ? COLORS.success : tone === 'error' ? COLORS.error : COLORS.sub;
      return h('span', {
        style: {
          display: 'inline-flex',
          alignItems: 'center',
          height: 20,
          padding: '0 7px',
          borderRadius: 999,
          border: `1px solid ${COLORS.borderSoft}`,
          color,
          fontSize: 11,
          whiteSpace: 'nowrap',
        },
      }, children);
    }

    function ProgressBar({ ratio, color, label }) {
      const width = Math.max(0, Math.min(100, ratio * 100));
      return h('div', {
        role: 'progressbar',
        'aria-valuemin': 0,
        'aria-valuemax': 100,
        'aria-valuenow': Math.round(width),
        'aria-label': label || undefined,
        style: { height: 6, borderRadius: 999, background: COLORS.layer2, overflow: 'hidden' },
      }, h('div', {
        style: { height: '100%', width: `${width}%`, background: color, borderRadius: 999 },
      }));
    }

    function MeterRow({ label, meter, t }) {
      if (!meter) return null;
      const limited = meter.status === 'rate-limited';
      return h('div', { style: { display: 'flex', flexDirection: 'column', gap: 5 } },
        h('div', { style: { display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', gap: 8, fontSize: 13 } },
          h('span', null, label),
          h('span', { style: { color: limited ? COLORS.error : COLORS.sub, fontWeight: 600 } },
            `${Math.round(meter.percent)}%`, limited ? h('span', { style: { marginLeft: 6 } }, t('limited')) : null),
        ),
        h(ProgressBar, { ratio: meter.percent / 100, color: limited ? COLORS.error : COLORS.success, label }),
        meter.resetsAt ? h(Muted, null, formatReset(meter.resetsAt, t)) : null,
      );
    }

    function GoCard({ go, t }) {
      if (!go) return null;
      return h(Card, null,
        h('div', { style: { display: 'flex', justifyContent: 'space-between', alignItems: 'center' } },
          h(SectionTitle, null, t('goUsage')),
          h(Pill, null, 'OpenCode Go'),
        ),
        h(MeterRow, { label: t('meter.rolling'), meter: go.rolling, t }),
        h(MeterRow, { label: t('meter.weekly'), meter: go.weekly, t }),
        h(MeterRow, { label: t('meter.monthly'), meter: go.monthly, t }),
      );
    }

    function budgetTitle(budget, t) {
      const parts = [t('budget')];
      if (budget.scope === 'each' || budget.scope === 'combined') parts.push(t(`scope.${budget.scope}`));
      if (budget.coverage === 'models') parts.push(t('coverage.models'));
      if (budget.per === 'model') parts.push(t('per.model'));
      if (budget.shared) parts.push(t('shared'));
      return parts.join(' · ');
    }

    function BudgetsCard({ budgets, unavailable, t }) {
      return h(Card, null,
        h(SectionTitle, null, t('budgets')),
        budgets.length === 0
          ? h(Muted, null, unavailable || t('noBudgets'))
          : budgets.map((budget, index) => {
              const ratio = budget.limit > 0 ? budget.spent / budget.limit : 0;
              const over = budget.limit > 0 && budget.spent >= budget.limit;
              return h('div', { key: budget.id || `budget-${index}`, style: { display: 'flex', flexDirection: 'column', gap: 5 } },
                h('div', { style: { display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', gap: 8, fontSize: 13, flexWrap: 'wrap' } },
                  h('span', null, budgetTitle(budget, t)),
                  h('span', { style: { color: over ? COLORS.error : COLORS.sub, fontWeight: 600 } },
                    `${formatUsd(budget.spent)} / ${formatUsd(budget.limit)}`),
                ),
                h(ProgressBar, { ratio, color: over ? COLORS.error : COLORS.success, label: budgetTitle(budget, t) }),
                h('div', { style: { display: 'flex', flexWrap: 'wrap', gap: 6, fontSize: 12, color: COLORS.dim } },
                  budget.models.length > 0 ? h('span', null, budget.models.map((model) => model.name).join(', ')) : null,
                  budget.resetsAt ? h('span', null, formatReset(budget.resetsAt, t)) : null,
                ),
              );
            }),
      );
    }

    function SpendDayBars({ days, t }) {
      if (!days || days.length === 0) return h(Muted, null, t('noUsage'));
      const max = Math.max(...days.map((entry) => entry.cost), 0) || 1;
      const total = days.reduce((sum, entry) => sum + entry.cost, 0);
      return h('div', {
        role: 'img',
        'aria-label': t('spendChartLabel', { total: formatUsd(total) }),
        style: { display: 'flex', alignItems: 'flex-end', gap: 3, height: 36, marginTop: 2 },
      }, days.map((entry) => h('div', {
        key: entry.day,
        title: `${entry.day}: ${formatUsd(entry.cost)} · ${entry.requests}`,
        style: {
          flex: 1,
          minWidth: 3,
          height: `${Math.max(4, Math.round((entry.cost / max) * 32))}px`,
          borderRadius: 3,
          background: entry.cost > 0 ? COLORS.success : COLORS.borderSoft,
        },
      })));
    }

    function SpendCard({ title, spend, unavailable, t, showDays }) {
      return h(Card, { style: { flex: 1, minWidth: 220 } },
        h('div', { style: { display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', gap: 8 } },
          h(SectionTitle, null, title),
          h('span', { style: { fontSize: 18, fontWeight: 650, color: COLORS.text } }, formatUsd(spend?.cost)),
        ),
        unavailable
          ? h(Muted, null, unavailable)
          : spend
            ? h('div', { style: { display: 'flex', flexWrap: 'wrap', gap: 8, alignItems: 'center' } },
                h(Muted, null, t('requests', { count: spend.requests })),
                h(Muted, null, t('tokens', { input: formatTokens(spend.inputTokens), output: formatTokens(spend.outputTokens) })),
              )
            : h(Muted, null, t('noUsage')),
        spend && showDays ? h(SpendDayBars, { days: spend.days, t }) : null,
        spend && spend.models && spend.models.length > 0
          ? h('div', { style: { display: 'flex', flexDirection: 'column', gap: 4, marginTop: 2 } },
              h(Muted, null, t('topModels')),
              spend.models.slice(0, 5).map((entry) => h('div', {
                key: `${entry.provider}/${entry.model}`,
                style: { display: 'flex', justifyContent: 'space-between', gap: 8, fontSize: 12, color: COLORS.sub },
              },
                h('span', { style: { overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' } },
                  entry.provider ? `${entry.provider}/${entry.model}` : entry.model),
                h('span', { style: { whiteSpace: 'nowrap' } }, formatUsd(entry.cost)),
              )),
            )
          : null,
      );
    }

    function SpendSection({ spend, availability, t }) {
      const message = (state) => (state === 'denied' ? t('spendDenied') : state === 'unavailable' ? t('spendUnavailable') : '');
      return h('div', { style: { display: 'flex', gap: 12, flexWrap: 'wrap' } },
        h(SpendCard, { title: t('range7d'), spend: spend?.range7d, unavailable: message(availability?.usage7d), t, showDays: true }),
        h(SpendCard, { title: t('range30d'), spend: spend?.range30d, unavailable: message(availability?.usage30d), t, showDays: false }),
      );
    }

    function ModelRow({ model, t }) {
      const badges = [];
      if (model.free) badges.push(h(Pill, { key: 'free', tone: 'success' }, t('free')));
      if (model.reasoning) badges.push(h(Pill, { key: 'reasoning' }, t('reasoning')));
      if (model.input?.includes('image')) badges.push(h(Pill, { key: 'image' }, t('image')));
      return h('div', {
        style: {
          display: 'flex', flexDirection: 'column', gap: 3, padding: '8px 0',
          borderTop: `1px solid ${COLORS.borderSoft}`,
        },
      },
        h('div', { style: { display: 'flex', alignItems: 'baseline', gap: 8, flexWrap: 'wrap' } },
          h('span', { style: { fontSize: 13, fontWeight: 600, color: COLORS.text } }, model.name),
          h('span', { style: { fontSize: 11, color: COLORS.dim, fontFamily: 'ui-monospace, monospace' } }, model.id),
          badges,
        ),
        h(Muted, null, t('modelMeta', {
          context: model.contextWindow ? formatTokens(model.contextWindow) : '—',
          output: model.maxTokens ? formatTokens(model.maxTokens) : '—',
        })),
        Array.isArray(model.efforts) && model.efforts.length > 0
          ? h(Muted, null, t('modelEfforts', { efforts: model.efforts.join(' · ') }))
          : null,
      );
    }

    function ModelsSection({ providers, availability, t }) {
      return h('div', { style: { display: 'flex', flexDirection: 'column', gap: 12 } },
        h(SectionTitle, null, t('models')),
        availability?.models === 'unavailable'
          ? h(Card, null, h(Muted, null, t('modelsUnavailable')))
          : providers.length === 0
            ? h(Card, null, h(Muted, null, t('noModels')))
            : providers.map((provider) => h(Card, { key: provider.id },
              h('div', { style: { display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', gap: 8, flexWrap: 'wrap' } },
                h('span', { style: { fontSize: 13, fontWeight: 600 } }, provider.name),
                h(Muted, null, t('chatModels', { count: provider.chatCount })),
              ),
              provider.models.length === 0
                ? h(Muted, null, t('noModels'))
                : provider.models.map((model) => h(ModelRow, { key: `${provider.id}/${model.id}`, model, t })),
              provider.otherCount > 0 ? h(Muted, null, t('otherModels', { count: provider.otherCount })) : null,
            )),
      );
    }

    function BillingCard({ snapshot, t }) {
      return h(Card, null,
        h(SectionTitle, null, t('billing')),
        h(Muted, { style: { fontSize: 13 } }, t('billingNote')),
        snapshot.usageUrl
          ? h('div', null, h('a', {
              href: snapshot.usageUrl, target: '_blank', rel: 'noopener noreferrer',
              style: { color: COLORS.text, fontSize: 13, textDecoration: 'underline' },
            }, t('billingLink')))
          : null,
      );
    }

    const buttonStyle = {
      display: 'inline-flex', alignItems: 'center', gap: 6, height: 30, padding: '0 12px',
      borderRadius: 'var(--dsw-radius-md)', border: `1px solid ${COLORS.border}`,
      background: COLORS.layer1, color: COLORS.text, fontSize: 13, cursor: 'pointer',
    };

    function ConsolePage(props) {
      const t = props.t;
      const load = props.load;
      const refresh = props.refresh;
      const [snapshot, setSnapshot] = useState(null);
      const [error, setError] = useState('');
      const [busy, setBusy] = useState(false);

      useEffect(() => {
        let alive = true;
        const run = async () => {
          try {
            const next = await load();
            if (alive) { setSnapshot(next); setError(''); }
          } catch (err) {
            if (alive) setError(err?.message ?? String(err));
          }
        };
        void run();
        const timer = setInterval(() => { void run(); }, POLL_MS);
        return () => { alive = false; clearInterval(timer); };
      }, []);

      const onRefresh = async () => {
        setBusy(true);
        try { setSnapshot(await refresh()); setError(''); }
        catch (err) { setError(err?.message ?? String(err)); }
        finally { setBusy(false); }
      };

      const header = h('div', { style: { display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', gap: 12, flexWrap: 'wrap' } },
        h('div', { style: { display: 'flex', flexDirection: 'column', gap: 3, minWidth: 0 } },
          h('h1', { style: { margin: 0, fontSize: 21, fontWeight: 650, letterSpacing: '-0.01em' } }, t('title')),
          snapshot?.status === 'ok'
            ? h('div', { style: { fontSize: 13, color: COLORS.sub } },
                [snapshot.workspace?.name, snapshot.workspace?.role].filter(Boolean).join(' · '))
            : h('div', { style: { fontSize: 13, color: COLORS.sub } }, t('subtitle')),
        ),
        h('div', { style: { display: 'flex', alignItems: 'center', gap: 8 } },
          snapshot?.status === 'ok' && snapshot.usageUrl
            ? h('a', { href: snapshot.usageUrl, target: '_blank', rel: 'noopener noreferrer', style: { ...buttonStyle, textDecoration: 'none' } }, t('openConsole'))
            : null,
          h('button', { type: 'button', onClick: onRefresh, disabled: busy, style: { ...buttonStyle, cursor: busy ? 'default' : 'pointer' } },
            busy ? t('refreshing') : t('refresh')),
        ),
      );

      let body;
      if (error && !snapshot) {
        body = h(Card, null,
          h(SectionTitle, null, t('errorTitle')),
          h(Muted, { style: { fontSize: 13 } }, error),
          h('div', null, h('button', { type: 'button', onClick: onRefresh, style: buttonStyle }, t('retry'))),
        );
      } else if (!snapshot) {
        body = h(Muted, null, t('loading'));
      } else if (snapshot.status === 'signed-out') {
        body = h(Card, null,
          h(SectionTitle, null, t('signInTitle')),
          h(Muted, { style: { fontSize: 13 } }, snapshot.message || ''),
        );
      } else if (snapshot.status !== 'ok') {
        body = h(Card, null,
          h(SectionTitle, null, t('errorTitle')),
          h(Muted, { style: { fontSize: 13 } }, snapshot.message || ''),
          h('div', null, h('button', { type: 'button', onClick: onRefresh, style: buttonStyle }, t('retry'))),
        );
      } else {
        const warnings = Array.isArray(snapshot.warnings) ? snapshot.warnings : [];
        const availability = snapshot.availability || {};
        const budgetsUnavailable = availability.budgets === 'denied'
          ? t('budgetsDenied')
          : availability.budgets === 'unavailable' ? t('budgetsUnavailable') : '';
        body = h(React.Fragment, null,
          error ? h(Card, { style: { borderColor: COLORS.error } },
            h(Muted, { style: { fontSize: 13 } }, t('stale', { error, time: formatClock(snapshot.fetchedAt) }))) : null,
          warnings.length > 0 ? h(Card, { style: { borderColor: COLORS.error } },
            h(Muted, { style: { fontSize: 13 } }, `${t('warnings')} ${warnings.join(' · ')}`)) : null,
          snapshot.go ? h(GoCard, { go: snapshot.go, t }) : null,
          h(BudgetsCard, { budgets: snapshot.budgets || [], unavailable: budgetsUnavailable, t }),
          h(SpendSection, { spend: snapshot.spend, availability, t }),
          h(ModelsSection, { providers: snapshot.providers || [], availability, t }),
          h(BillingCard, { snapshot, t }),
          h(Muted, null, t('updatedAt', { time: formatClock(snapshot.fetchedAt), seconds: Math.round(POLL_MS / 1000) })),
        );
      }

      return h('div', {
        style: {
          display: 'flex', width: '100%', height: '100%', minWidth: 0, minHeight: 0, overflow: 'hidden',
          color: COLORS.text, background: COLORS.base, fontSize: 14, lineHeight: 1.5,
        },
      }, h('div', { style: { flex: 1, minHeight: 0, overflow: 'auto', position: 'relative' } },
        h('div', {
          style: {
            maxWidth: 1000, margin: '0 auto', width: '100%', boxSizing: 'border-box',
            padding: '26px clamp(14px, 3vw, 28px) 48px', display: 'flex', flexDirection: 'column', gap: 16,
          },
        }, header, body)));
    }

    function UsageChip(props) {
      const t = props.t;
      const load = props.load;
      const openPanel = props.openPanel;
      const [snapshot, setSnapshot] = useState(null);
      const [hover, setHover] = useState(false);

      useEffect(() => {
        let alive = true;
        const run = async () => {
          try {
            const next = await load();
            if (alive) setSnapshot(next);
          } catch {
            if (alive) setSnapshot({ status: 'error' });
          }
        };
        void run();
        const timer = setInterval(() => { void run(); }, POLL_MS);
        return () => { alive = false; clearInterval(timer); };
      }, []);

      if (!snapshot) return null;
      if (snapshot.status !== 'ok') {
        const unavailableTitle = t('chipUnavailableTitle');
        return h('button', {
          type: 'button',
          title: unavailableTitle,
          'aria-label': unavailableTitle,
          onClick: () => { if (typeof openPanel === 'function') openPanel(undefined); },
          onMouseEnter: () => setHover(true),
          onMouseLeave: () => setHover(false),
          style: {
            display: 'inline-flex', alignItems: 'center', gap: 6, height: 26, padding: '0 9px',
            borderRadius: 999, border: `1px solid ${COLORS.border}`,
            background: hover ? COLORS.layer2 : 'transparent', color: COLORS.dim,
            fontSize: 12, cursor: 'pointer', whiteSpace: 'nowrap',
          },
        }, h(GaugeIcon, { size: 13 }), h('span', null, t('chipUnavailable')));
      }
      const go = snapshot.go;
      const meters = [go?.rolling, go?.weekly, go?.monthly].filter(Boolean);
      const primary = meters.length > 0 ? meters.reduce((a, b) => (b.percent > a.percent ? b : a)) : null;
      const spend = snapshot.spend?.range7d?.cost;
      let label = null;
      if (primary) label = t('chipGo', { percent: Math.round(primary.percent) });
      else if (typeof spend === 'number') label = t('chipSpend', { cost: formatUsd(spend) });
      if (!label) return null;
      const summary = [];
      if (primary) summary.push(t('summaryGo', { percent: Math.round(primary.percent) }));
      if (typeof spend === 'number') summary.push(t('summarySpend', { cost: formatUsd(spend) }));
      const labelText = t('chipTitle', { summary: summary.join(' · ') });

      return h('button', {
        type: 'button',
        title: labelText,
        'aria-label': labelText,
        onClick: () => { if (typeof openPanel === 'function') openPanel(snapshot.usageUrl); },
        onMouseEnter: () => setHover(true),
        onMouseLeave: () => setHover(false),
        style: {
          display: 'inline-flex', alignItems: 'center', gap: 6, height: 26, padding: '0 9px',
          borderRadius: 999, border: `1px solid ${COLORS.border}`,
          background: hover ? COLORS.layer2 : 'transparent', color: COLORS.sub,
          fontSize: 12, cursor: 'pointer', whiteSpace: 'nowrap',
        },
      }, h(GaugeIcon, { size: 13 }), h('span', null, label));
    }

    function resultCodec(schema, typeSymbol) {
      return {
        mode: 'strict',
        typeSymbol,
        create: () => schema,
        jsonSchema: { type: 'object', properties: { json: { type: 'string' } }, required: ['json'] },
      };
    }

    let remoteContribution = null;
    try {
      const z = require('zod');
      const payload = z.object({ json: z.string() });
      remoteContribution = {
        package: PACKAGE_NAME,
        descriptors: ['snapshot', 'refresh'].map((method) => ({
          id: `${PACKAGE_NAME}#${REMOTE_NS}/${method}`,
          namespace: REMOTE_NS,
          method,
          service: REMOTE_NS,
          invocation: { kind: 'direct' },
          parameters: [],
          result: resultCodec(payload, `${PACKAGE_NAME}/${REMOTE_NS}#${method}`),
        })),
      };
    } catch {
      remoteContribution = null;
    }

    return {
      inject: ['slots', 'remote', 'locale'],
      async apply(ctx) {
        const disposers = [];
        if (ctx.locale && typeof ctx.locale.register === 'function') {
          try { disposers.push(ctx.locale.register(LOCALE_NS, 'en', EN)); } catch { /* locale is optional */ }
          try { disposers.push(ctx.locale.register(LOCALE_NS, 'es', ES)); } catch { /* locale is optional */ }
        }
        const t = ctx.locale && typeof ctx.locale.bind === 'function'
          ? ctx.locale.bind(LOCALE_NS)
          : (key, params) => {
              let text = EN[key] ?? key;
              if (params) for (const [name, value] of Object.entries(params)) text = text.replaceAll(`{${name}}`, String(value));
              return text;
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
          remoteError = 'The OpenCode Console Remote contribution is unavailable.';
        }

        const remote = () => {
          const namespace = typeof ctx.get === 'function' ? ctx.get(`remote.${REMOTE_NS}`) : undefined;
          if (!namespace || typeof namespace.snapshot !== 'function' || typeof namespace.refresh !== 'function') {
            throw new Error(remoteError || 'The OpenCode Console Remote namespace is not mounted.');
          }
          return namespace;
        };
        const unwrap = (result) => {
          if (!result || result.ok !== true) {
            const error = result && result.error;
            const message = error && (error.message || error.code) ? String(error.message || error.code) : 'OpenCode Console request failed.';
            throw new Error(message);
          }
          return JSON.parse(result.value.json);
        };
        const load = async () => unwrap(await remote().snapshot());
        const refresh = async () => unwrap(await remote().refresh());
        const openPanel = (url) => {
          try {
            const layout = typeof ctx.get === 'function' ? ctx.get('layout') : undefined;
            if (layout && typeof layout.selectPanel === 'function') {
              layout.selectPanel(PANEL_ID);
              return;
            }
          } catch {
            // Fall back to the Console website below.
          }
          if (url && typeof window !== 'undefined') window.open(url, '_blank', 'noopener,noreferrer');
        };

        ctx.slots.inject('conversation.input.left', () => ctx.slots.register({
          name: 'conversation.input.left',
          id: 'opencode-console-usage',
          order: 20,
          label: () => t('nav'),
          locale: LOCALE_NS,
          inject: () => ({ load, openPanel }),
        }, UsageChip));

        ctx.slots.inject('main', () => ctx.slots.register({
          name: 'main',
          key: PANEL_ID,
          locale: LOCALE_NS,
          inject: () => ({ load, refresh }),
        }, ConsolePage));

        ctx.slots.inject('sidebar.panellist', () => ctx.slots.register({
          name: 'sidebar.panellist',
          id: PANEL_ID,
          order: 31,
          label: () => t('nav'),
        }, PanelIcon));

        if (unmountRemote) ctx.effect(() => () => { void unmountRemote(); });
        for (const dispose of disposers) {
          if (typeof dispose === 'function') ctx.effect(() => dispose);
        }
        return () => { if (unmountRemote) void unmountRemote(); };
      },
    };
  },
});
