import { useState } from 'react'
import {
  Sparkles, BrainCircuit, RefreshCw, Loader2, Send, Scale, BookOpen,
  AlertTriangle, Database, Users, MessageSquare, Activity, Plus,
} from 'lucide-react'
import { api, xpLabel } from '../api/client.js'
import { Card, Tag, Button, EmptyState, StatCard, ProgressBar } from '../components/ui.jsx'

const QUICK_PROMPTS = [
  '¡Hola!',
  '¿Qué puedes hacer?',
  '¿Qué es la probabilidad implícita?',
  '¿Cómo se calcula una cuota decimal?',
  'Gracias',
]

function StateBlock({ state, idleText, children }) {
  if (state.status === 'loading') {
    return (
      <p className="muted small">
        <Loader2 size={14} className="spin" /> {state.loadingText || 'Procesando…'}
      </p>
    )
  }
  if (state.status === 'error') {
    return (
      <p className="muted small" style={{ color: 'var(--danger)' }}>
        <AlertTriangle size={13} style={{ verticalAlign: -2 }} /> {state.error}
      </p>
    )
  }
  if (state.status !== 'ok') return <p className="muted small">{idleText}</p>
  return children
}

export default function AiLab({ notify }) {
  const [status, setStatus] = useState({ status: 'loading', data: null, error: null })
  const [loaded, setLoaded] = useState(false)

  // Consola: asistente
  const [msg, setMsg] = useState('')
  const [assistant, setAssistant] = useState({ status: 'idle', data: null, error: null })
  // Consola: análisis
  const [matchId, setMatchId] = useState('')
  const [pick, setPick] = useState('local')
  const [stake, setStake] = useState(50)
  const [analysis, setAnalysis] = useState({ status: 'idle', data: null, error: null })
  // Consola: recomendaciones
  const [userId, setUserId] = useState('')
  const [recs, setRecs] = useState({ status: 'idle', data: null, error: null })
  const [users, setUsers] = useState([])
  const [matches, setMatches] = useState([])
  // Gestión del dataset de conversación
  const [conv, setConv] = useState({ status: 'idle', data: null, error: null })
  const [convForm, setConvForm] = useState({ intent: 'saludo', ejemplo_usuario: '', variante_respuesta: '', tono: 'neutro' })
  const [convBusy, setConvBusy] = useState(false)

  async function loadConv() {
    try {
      const data = await api.get('/ai/conversacion')
      setConv({ status: 'ok', data, error: null })
    } catch (e) {
      setConv({ status: 'error', data: null, error: e.message })
    }
  }

  async function addConv(e) {
    e.preventDefault()
    setConvBusy(true)
    try {
      await api.post('/ai/conversacion', {
        intent: convForm.intent.trim(),
        ejemplo_usuario: convForm.ejemplo_usuario.trim(),
        variante_respuesta: convForm.variante_respuesta.trim(),
        tono: convForm.tono.trim() || 'neutro',
      })
      notify?.('Entrada añadida al dataset de conversación')
      setConvForm({ intent: convForm.intent, ejemplo_usuario: '', variante_respuesta: '', tono: 'neutro' })
      await loadConv()
      await loadStatus()
    } catch (err) {
      notify?.(err.message)
    } finally {
      setConvBusy(false)
    }
  }

  async function loadStatus() {
    setStatus({ status: 'loading', data: null, error: null })
    try {
      const data = await api.get('/ai/status')
      setStatus({ status: 'ok', data, error: null })
    } catch (e) {
      setStatus({ status: 'error', data: null, error: e.message })
    }
  }

  async function ensureData() {
    if (loaded) return
    setLoaded(true)
    loadStatus().catch(() => {})
    loadConv().catch(() => {})
    try {
      const u = await api.get('/admin/users')
      setUsers(Array.isArray(u) ? u : u.items || [])
    } catch { /* sin acceso a usuarios: la consola de recomendaciones usa el usuario actual */ }
    try {
      const m = await api.get('/matches')
      const list = Array.isArray(m) ? m : m.items || []
      setMatches(list.filter((x) => x.equipo_local).slice(0, 60))
    } catch { /* lista vacía */ }
  }

  async function testAssistant(text) {
    const mensaje = (text ?? msg).trim()
    if (!mensaje) return
    if (text) setMsg(text)
    setAssistant({ status: 'loading', data: null, error: null, loadingText: 'Consultando al asistente…' })
    try {
      const data = await api.post('/ai/assistant', { mensaje })
      setAssistant({ status: 'ok', data, error: null })
    } catch (e) {
      setAssistant({ status: 'error', data: null, error: e.message })
    }
  }

  async function testAnalysis() {
    setAnalysis({ status: 'loading', data: null, error: null, loadingText: 'Analizando escenario…' })
    try {
      const data = await api.post('/ai/analyze-scenario', {
        partido_id: matchId ? Number(matchId) : undefined,
        resultado_elegido: pick,
        stake: Number(stake),
      })
      setAnalysis({ status: 'ok', data, error: null })
    } catch (e) {
      setAnalysis({ status: 'error', data: null, error: e.message })
    }
  }

  async function testRecs() {
    setRecs({ status: 'loading', data: null, error: null, loadingText: 'Calculando recomendaciones…' })
    try {
      const data = await api.get('/ai/recommendations', userId ? { usuario_id: Number(userId) } : undefined)
      setRecs({ status: 'ok', data, error: null })
    } catch (e) {
      setRecs({ status: 'error', data: null, error: e.message })
    }
  }

  const s = status.data

  return (
    <div className="stack" style={{ gap: 18 }} onMouseEnter={ensureData}>
      {/* Estado del módulo */}
      <div className="row-between" style={{ flexWrap: 'wrap', gap: 10 }}>
        <div>
          <p className="eyebrow">
            <Sparkles size={12} style={{ verticalAlign: -2 }} /> Laboratorio de IA
          </p>
          <h3 style={{ fontSize: 18 }}>Estado del módulo y consola de pruebas</h3>
        </div>
        <Button variant="secondary" size="sm" onClick={loadStatus}>
          <RefreshCw size={14} /> Actualizar estado
        </Button>
      </div>

      <div className="grid-4">
        <StatCard
          label="Modelo"
          value={s?.model_loaded ? `v${s.model_version}` : '—'}
          hint={s?.model_loaded ? 'Cargado y listo' : status.status === 'error' ? 'Servicio no disponible' : 'Consultando…'}
          icon={BrainCircuit}
        />
        <StatCard
          label="Proveedor del asistente"
          value={s?.llm_provider === 'llm' ? 'LLM' : s?.llm_provider === 'conversacion_local' ? 'Conversación' : 'Contenido'}
          hint={s?.llm_provider === 'llm' ? 'Modelo de lenguaje activo' : 'Recuperación de material / conversación local'}
          icon={MessageSquare}
        />
        <StatCard label="Modelo ganador" value={s?.ganador ? s.ganador.replace(/_/g, ' ') : '—'} hint="Selección por F1-macro CV" icon={Scale} />
        <StatCard
          label="Interacciones de chat"
          value={xpLabel(s?.uso?.interacciones_chat ?? 0)}
          hint="Registradas en la base de datos"
          icon={Activity}
        />
      </div>

      {s?.advertencia ? (
        <p className="muted small" style={{ opacity: 0.85 }}>{s.advertencia}</p>
      ) : null}

      {/* Métricas reales */}
      <Card>
        <p className="eyebrow">Entrenamiento</p>
        <h3 style={{ fontSize: 16, margin: '6px 0 12px' }}>Métricas reales del modelo</h3>
        {s?.metricas ? (
          <>
            <div className="row" style={{ gap: 8, flexWrap: 'wrap', marginBottom: 12 }}>
              <Tag tone="lime">Accuracy {Math.round((s.metricas.accuracy ?? 0) * 1000) / 10}%</Tag>
              <Tag tone="lime">F1-macro {Math.round((s.metricas.f1_macro ?? 0) * 1000) / 10}%</Tag>
              <Tag tone="mint">ROC-AUC {Math.round((s.metricas.roc_auc_ovr_macro ?? 0) * 1000) / 10}%</Tag>
              <Tag>Log-loss {s.metricas.log_loss ?? '—'}</Tag>
            </div>
            {s.comparativa_modelos?.length ? (
              <table className="table">
                <thead>
                  <tr><th>Modelo</th><th>F1-macro</th><th>Accuracy</th><th>ROC-AUC</th><th>F1 CV</th></tr>
                </thead>
                <tbody>
                  {s.comparativa_modelos.map((m) => (
                    <tr key={m.modelo}>
                      <td><strong>{m.modelo.replace(/_/g, ' ')}</strong>{m.modelo === s.ganador ? ' · ganador' : ''}</td>
                      <td>{m.f1_macro ?? '—'}</td>
                      <td>{m.accuracy ?? '—'}</td>
                      <td>{m.roc_auc_ovr_macro ?? '—'}</td>
                      <td>{m.cv_f1_macro_mean ?? '—'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : null}
            {s.entrenamiento?.fecha ? (
              <p className="muted small" style={{ marginTop: 10 }}>
                Entrenado el {new Date(s.entrenamiento.fecha).toLocaleString('es-ES')} · {s.entrenamiento.features?.length ?? 0} features · clases: {Object.keys(s.entrenamiento.clases || {}).join(', ')}
              </p>
            ) : null}
          </>
        ) : (
          <StateBlock state={status} idleText="Pulsa «Actualizar estado» para cargar las métricas.">
            <span />
          </StateBlock>
        )}
      </Card>

      {/* Datasets y uso */}
      <div className="grid-2">
        <Card>
          <p className="eyebrow">
            <Database size={12} style={{ verticalAlign: -2 }} /> Datasets
          </p>
          <h3 style={{ fontSize: 16, margin: '6px 0 12px' }}>Datos del módulo</h3>
          {s?.datasets?.length ? (
            <table className="table">
              <thead>
                <tr><th>Archivo</th><th>Filas</th><th>Columnas</th><th>Fuente</th></tr>
              </thead>
              <tbody>
                {s.datasets.map((d) => (
                  <tr key={d.archivo}>
                    <td className="mono" style={{ fontSize: 11 }}>{d.archivo}</td>
                    <td>{xpLabel(d.filas ?? 0)}</td>
                    <td>{d.columnas ?? '—'}</td>
                    <td><Tag tone={d.fuente === 'sintetico' ? 'neutral' : 'mint'}>{d.fuente || '—'}</Tag></td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p className="muted small">Sin información de datasets cargada.</p>
          )}
          {s?.conversacion ? (
            <p className="muted small" style={{ marginTop: 10 }}>
              Conversación: {s.conversacion.intents} intents · {s.conversacion.ejemplos} ejemplos · {s.conversacion.variantes} variantes de respuesta.
            </p>
          ) : null}
        </Card>

        <Card>
          <p className="eyebrow">
            <Users size={12} style={{ verticalAlign: -2 }} /> Uso de la plataforma
          </p>
          <h3 style={{ fontSize: 16, margin: '6px 0 12px' }}>Datos reales de la base</h3>
          {s?.uso ? (
            <div className="stack" style={{ gap: 10 }}>
              {[
                ['Usuarios activos', s.uso.usuarios],
                ['Lecciones', s.uso.lecciones],
                ['Preguntas', s.uso.preguntas],
                ['Partidos en caché', s.uso.partidos_cache],
                ['Simulaciones', s.uso.simulaciones],
                ['Respuestas de quiz', s.uso.respuestas_quiz],
              ].map(([k, v]) => (
                <div key={k} className="row-between">
                  <span className="muted small">{k}</span>
                  <strong>{xpLabel(v ?? 0)}</strong>
                </div>
              ))}
            </div>
          ) : (
            <p className="muted small">Sin datos de uso cargados.</p>
          )}
        </Card>
      </div>

      {/* Consola de pruebas */}
      <Card>
        <p className="eyebrow">Consola de pruebas</p>
        <h3 style={{ fontSize: 16, margin: '6px 0 4px' }}>Probar el asistente educativo</h3>
        <p className="muted small" style={{ marginBottom: 12 }}>
          Envía mensajes reales al asistente (saludos, conceptos, dudas de lecciones) y revisa la respuesta, sus fuentes y el proveedor utilizado.
        </p>
        <div className="row" style={{ gap: 8, flexWrap: 'wrap', marginBottom: 10 }}>
          {QUICK_PROMPTS.map((p) => (
            <button key={p} type="button" className="chip" onClick={() => testAssistant(p)} style={{ cursor: 'pointer' }}>
              {p}
            </button>
          ))}
        </div>
        <div className="row" style={{ gap: 10, alignItems: 'flex-end', flexWrap: 'wrap' }}>
          <label className="field" style={{ flex: 1, minWidth: 240 }}>
            <span>Mensaje</span>
            <input value={msg} onChange={(e) => setMsg(e.target.value)} placeholder="Escribe una consulta para el asistente…" maxLength={500} />
          </label>
          <Button onClick={() => testAssistant()} disabled={!msg.trim() || assistant.status === 'loading'}>
            <Send size={14} /> Probar asistente
          </Button>
        </div>
        <div style={{ marginTop: 12 }}>
          <StateBlock state={assistant} idleText="La respuesta aparecerá aquí.">
            {assistant.data ? (
              <div className="detail-hero">
                <div className="row" style={{ gap: 8, flexWrap: 'wrap', marginBottom: 8 }}>
                  <Tag tone="lime">
                    {assistant.data.proveedor === 'llm' ? 'LLM' : assistant.data.proveedor === 'conversacion_local' ? 'Conversación local' : 'Contenido del curso'}
                  </Tag>
                  {assistant.data.fuentes?.length ? (
                    <Tag tone="mint">{assistant.data.fuentes.length} fuente(s): {assistant.data.fuentes.map((f) => f.titulo).join(' · ')}</Tag>
                  ) : null}
                </div>
                <p style={{ fontSize: 13.5, lineHeight: 1.65, whiteSpace: 'pre-wrap' }}>{assistant.data.respuesta}</p>
              </div>
            ) : null}
          </StateBlock>
        </div>
      </Card>

      <Card>
        <div className="row-between" style={{ flexWrap: 'wrap', gap: 10 }}>
          <div>
            <p className="eyebrow">Dataset de conversación</p>
            <h3 style={{ fontSize: 16, margin: '6px 0 4px' }}>Ampliar respuestas orgánicas</h3>
            <p className="muted small">
              Añade variantes de respuesta (saludos, despedidas, etc.) o suelta CSVs extra en <span className="mono" style={{ fontSize: 11 }}>ai/data/conversacion_*.csv</span>: el servicio los fusiona al arrancar.
            </p>
          </div>
          <Button variant="secondary" size="sm" onClick={loadConv}>
            <RefreshCw size={14} /> Recargar dataset
          </Button>
        </div>

        {conv.status === 'ok' && conv.data ? (
          <>
            <div className="row" style={{ gap: 8, flexWrap: 'wrap', margin: '12px 0' }}>
              {(conv.data.intents || []).map((i) => (
                <span key={i.intent} className="chip">
                  {i.intent} · {i.variantes.length} variante(s)
                </span>
              ))}
            </div>
            <p className="muted small" style={{ marginBottom: 12 }}>
              Total: {conv.data.total_filas} filas · archivos: {(conv.data.archivos || []).join(', ') || '—'}
            </p>
          </>
        ) : conv.status === 'error' ? (
          <p className="muted small" style={{ color: 'var(--danger)' }}>{conv.error}</p>
        ) : null}

        <form onSubmit={addConv} className="form-grid">
          <label className="field">
            <span>Intent</span>
            <input
              list="ai-intents"
              value={convForm.intent}
              onChange={(e) => setConvForm({ ...convForm, intent: e.target.value })}
              placeholder="saludo"
              required
              maxLength={40}
            />
            <datalist id="ai-intents">
              {(conv.data?.intents || []).map((i) => (
                <option key={i.intent} value={i.intent} />
              ))}
            </datalist>
          </label>
          <label className="field">
            <span>Tono</span>
            <input value={convForm.tono} onChange={(e) => setConvForm({ ...convForm, tono: e.target.value })} placeholder="cercano / motivador…" maxLength={40} />
          </label>
          <label className="field span-2">
            <span>Ejemplo de mensaje del usuario</span>
            <input
              value={convForm.ejemplo_usuario}
              onChange={(e) => setConvForm({ ...convForm, ejemplo_usuario: e.target.value })}
              placeholder="hola, buen día"
              required
              maxLength={300}
            />
          </label>
          <label className="field span-2">
            <span>Variante de respuesta del asistente</span>
            <input
              value={convForm.variante_respuesta}
              onChange={(e) => setConvForm({ ...convForm, variante_respuesta: e.target.value })}
              placeholder="¡Hola! ¿Qué te gustaría explorar hoy?"
              required
              maxLength={300}
            />
          </label>
          <div className="span-2">
            <Button type="submit" disabled={convBusy}>
              {convBusy ? <Loader2 size={14} className="spin" /> : <Plus size={14} />} Añadir al dataset
            </Button>
          </div>
        </form>
      </Card>

      <div className="grid-2">
        <Card>
          <p className="eyebrow">Consola de pruebas</p>
          <h3 style={{ fontSize: 16, margin: '6px 0 12px' }}>Analizar un escenario</h3>
          <label className="field" style={{ marginBottom: 10 }}>
            <span>Partido</span>
            <select value={matchId} onChange={(e) => setMatchId(e.target.value)}>
              <option value="">— Selecciona un partido —</option>
              {matches.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.equipo_local} vs {m.equipo_visitante} ({m.liga})
                </option>
              ))}
            </select>
          </label>
          <div className="grid-2" style={{ gap: 10 }}>
            <label className="field">
              <span>Resultado analizado</span>
              <select value={pick} onChange={(e) => setPick(e.target.value)}>
                <option value="local">Local</option>
                <option value="empate">Empate</option>
                <option value="visitante">Visitante</option>
              </select>
            </label>
            <label className="field">
              <span>Stake virtual</span>
              <input type="number" min={10} max={500} value={stake} onChange={(e) => setStake(e.target.value)} />
            </label>
          </div>
          <Button style={{ marginTop: 12 }} onClick={testAnalysis} disabled={!matchId || analysis.status === 'loading'}>
            <BrainCircuit size={14} /> Ejecutar análisis
          </Button>
          <div style={{ marginTop: 12 }}>
            <StateBlock state={analysis} idleText="El análisis del modelo aparecerá aquí.">
              {analysis.data ? (
                analysis.data.datos_suficientes ? (
                  <div className="detail-hero">
                    <div className="row" style={{ gap: 8, flexWrap: 'wrap', marginBottom: 8 }}>
                      <Tag tone="lime">Local {Math.round((analysis.data.probabilidades?.local || 0) * 100)}%</Tag>
                      <Tag>Empate {Math.round((analysis.data.probabilidades?.empate || 0) * 100)}%</Tag>
                      <Tag>Visitante {Math.round((analysis.data.probabilidades?.visitante || 0) * 100)}%</Tag>
                    </div>
                    {analysis.data.comparativa_cuota ? (
                      <p className="muted small" style={{ marginBottom: 8 }}>
                        Implícita: {analysis.data.comparativa_cuota.prob_implicita != null ? `${Math.round(analysis.data.comparativa_cuota.prob_implicita * 100)}%` : '—'} ·
                        Margen: {analysis.data.comparativa_cuota.margen_pct ?? '—'}% ·
                        EV: {analysis.data.comparativa_cuota.valor_esperado_bg ?? '—'} BG
                      </p>
                    ) : null}
                    <p className="muted small">{analysis.data.explicacion}</p>
                    {analysis.data.variables_influyentes?.length ? (
                      <p className="muted small" style={{ marginTop: 6 }}>
                        Variables: {analysis.data.variables_influyentes.map((v) => v.variable).join(', ')}
                      </p>
                    ) : null}
                  </div>
                ) : (
                  <div className="detail-hero">
                    <p className="eyebrow">Datos insuficientes</p>
                    <p className="muted small">{analysis.data.explicacion}</p>
                  </div>
                )
              ) : null}
            </StateBlock>
          </div>
        </Card>

        <Card>
          <p className="eyebrow">Consola de pruebas</p>
          <h3 style={{ fontSize: 16, margin: '6px 0 12px' }}>Recomendaciones personalizadas</h3>
          <label className="field" style={{ marginBottom: 12 }}>
            <span>Usuario analizado</span>
            <select value={userId} onChange={(e) => setUserId(e.target.value)}>
              <option value="">— Mi usuario (el actual) —</option>
              {users.map((u) => (
                <option key={u.id} value={u.id}>
                  {u.nombre} ({u.email})
                </option>
              ))}
            </select>
          </label>
          <Button onClick={testRecs} disabled={recs.status === 'loading'}>
            <BookOpen size={14} /> Calcular recomendaciones
          </Button>
          <div style={{ marginTop: 12 }}>
            <StateBlock state={recs} idleText="Las recomendaciones aparecerán aquí.">
              {recs.data ? (
                <div className="detail-hero">
                  {recs.data.temas_debiles?.length ? (
                    <div className="row" style={{ gap: 6, flexWrap: 'wrap', marginBottom: 8 }}>
                      {recs.data.temas_debiles.map((t) => (
                        <Tag key={t.tema} tone="lime">{t.tema} · {Math.round((t.tasa_acierto || 0) * 100)}%</Tag>
                      ))}
                    </div>
                  ) : null}
                  {recs.data.recomendaciones?.length ? (
                    <ul style={{ paddingLeft: 18, margin: '6px 0' }}>
                      {recs.data.recomendaciones.slice(0, 6).map((r, i) => (
                        <li key={i} className="muted small" style={{ marginBottom: 6 }}>
                          <strong style={{ color: 'var(--text)' }}>{r.titulo}</strong> — {r.razon}
                        </li>
                      ))}
                    </ul>
                  ) : (
                    <p className="muted small">Sin refuerzos pendientes para este usuario.</p>
                  )}
                  <p className="muted small">{recs.data.explicacion}</p>
                </div>
              ) : null}
            </StateBlock>
          </div>
        </Card>
      </div>
    </div>
  )
}
