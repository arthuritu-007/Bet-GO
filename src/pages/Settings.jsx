import { Volume2, Bell, LayoutGrid, RotateCcw, ShieldCheck, LogOut } from 'lucide-react'
import { PageHeader, Card, Button, Tag } from '../components/ui.jsx'

function Toggle({ checked, onChange, label, description, icon: Icon }) {
  return (
    <div className="row-between" style={{ padding: '14px 0', borderBottom: '1px solid var(--line-soft)' }}>
      <div className="row" style={{ gap: 12 }}>
        <div className="mission-icon" style={{ width: 38, height: 38 }}>
          <Icon size={17} />
        </div>
        <div>
          <strong style={{ fontSize: 13.5 }}>{label}</strong>
          <div className="muted small">{description}</div>
        </div>
      </div>
      <button
        type="button"
        role="switch"
        aria-checked={checked}
        aria-label={label}
        onClick={() => onChange(!checked)}
        style={{
          width: 46,
          height: 26,
          borderRadius: 999,
          background: checked ? 'var(--accent)' : 'var(--panel-3)',
          border: '1px solid var(--line)',
          position: 'relative',
          transition: '0.15s ease',
          flexShrink: 0,
        }}
      >
        <span
          style={{
            position: 'absolute',
            top: 2,
            left: checked ? 22 : 2,
            width: 20,
            height: 20,
            borderRadius: '50%',
            background: checked ? 'var(--accent-ink)' : 'var(--muted)',
            transition: '0.15s ease',
          }}
        />
      </button>
    </div>
  )
}

export default function Settings({ state, onUpdateSettings, onReset, onLogout, onNavigate }) {
  return (
    <>
      <PageHeader
        eyebrow="Configuración"
        title="Ajustes"
        description="Personaliza tu experiencia de aprendizaje. Los cambios se guardan en este navegador."
      />

      <div className="home-grid">
        <div className="stack">
          <Card>
            <p className="eyebrow">Preferencias</p>
            <Toggle
              checked={state.settings.sound}
              onChange={(v) => onUpdateSettings({ sound: v })}
              label="Sonidos de la interfaz"
              description="Efectos al completar lecciones y ganar XP."
              icon={Volume2}
            />
            <Toggle
              checked={state.settings.notifications}
              onChange={(v) => onUpdateSettings({ notifications: v })}
              label="Recordatorios de racha"
              description="Avisos para mantener tu racha de aprendizaje."
              icon={Bell}
            />
            <Toggle
              checked={state.settings.compact}
              onChange={(v) => onUpdateSettings({ compact: v })}
              label="Vista compacta"
              description="Reduce el espaciado de tarjetas y listas."
              icon={LayoutGrid}
            />
          </Card>

          <Card>
            <p className="eyebrow">Datos locales</p>
            <h3 style={{ fontSize: 17, margin: '8px 0' }}>Progreso guardado</h3>
            <p className="muted small">
              Tu XP, lecciones, misiones y simulaciones se guardan solo en este navegador (localStorage). No se envían a
              servidores ni existe una cuenta real en esta demostración.
            </p>
            <div className="row" style={{ marginTop: 16, gap: 10, flexWrap: 'wrap' }}>
              <Button variant="danger" onClick={onReset}>
                <RotateCcw size={14} /> Reiniciar progreso
              </Button>
              <Button variant="secondary" onClick={onLogout}>
                <LogOut size={14} /> Cerrar sesión
              </Button>
            </div>
          </Card>
        </div>

        <div className="stack">
          <Card>
            <div className="row" style={{ gap: 10, alignItems: 'flex-start' }}>
              <ShieldCheck size={20} color="var(--mint)" style={{ marginTop: 2 }} />
              <div>
                <p className="eyebrow">Uso responsable</p>
                <p className="muted small">
                  BetGO es una plataforma educativa para mayores de 18 años. No ofrece apuestas con dinero real, no acepta
                  depósitos ni retiros, y el saldo virtual BG carece de valor monetario. El contenido enseña probabilidad,
                  estadística y análisis; no constituye asesoramiento financiero ni predicción de resultados reales.
                </p>
              </div>
            </div>
          </Card>

          <Card>
            <p className="eyebrow">Rol</p>
            <div className="row" style={{ marginTop: 8, gap: 8 }}>
              <Tag tone="lime">{state.session.mode === 'test' ? 'Modo: comprobar conocimientos' : 'Modo: aprender desde el inicio'}</Tag>
            </div>
            <p className="muted small" style={{ marginTop: 12 }}>
              ¿Eres administrador del proyecto? Accede al panel de gestión desde el perfil de demostración.
            </p>
            <Button variant="secondary" size="sm" style={{ marginTop: 12 }} onClick={() => onNavigate('admin')}>
              Abrir panel de administración
            </Button>
          </Card>

          <Card>
            <p className="eyebrow">Acerca de</p>
            <p className="muted small">
              BetGO v2.0 · Prototipo académico
              <br />
              Aprende → Responde → Simula → Analiza → Progresa
            </p>
          </Card>
        </div>
      </div>
    </>
  )
}
