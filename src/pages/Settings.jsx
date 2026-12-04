import { useState } from 'react'
import { Sun, Moon, ShieldCheck, LogOut, RotateCcw, KeyRound, CheckCircle2 } from 'lucide-react'
import { api } from '../api/client.js'
import { PageHeader, Card, Button, Tag } from '../components/ui.jsx'

export default function Settings({ user, onNavigate, onLogout, onToggleTheme, notify, setUser }) {
  const [actual, setActual] = useState('')
  const [nueva, setNueva] = useState('')
  const [busy, setBusy] = useState(false)

  async function changePassword(e) {
    e.preventDefault()
    setBusy(true)
    try {
      await api.patch('/me/password', { actual, nueva })
      setActual('')
      setNueva('')
      notify?.('Contraseña actualizada correctamente')
    } catch (err) {
      notify?.(err.message)
    } finally {
      setBusy(false)
    }
  }

  async function replayTour() {
    try {
      await api.patch('/me', { tour_completado: 0 })
      setUser({ ...user, tour_completado: 0 })
      notify?.('El recorrido se mostrará de nuevo')
      onNavigate('home')
    } catch (e) {
      notify?.(e.message)
    }
  }

  return (
    <>
      <PageHeader eyebrow="Configuración" title="Ajustes" description="Personaliza tu experiencia de aprendizaje y administra tu cuenta." />

      <div className="home-grid">
        <div className="stack">
          <Card>
            <p className="eyebrow">Apariencia</p>
            <div className="row-between" style={{ padding: '14px 0', borderBottom: '1px solid var(--line-soft)' }}>
              <div className="row" style={{ gap: 12 }}>
                <div className="mission-icon" style={{ width: 38, height: 38 }}>
                  {user.tema === 'light' ? <Sun size={17} /> : <Moon size={17} />}
                </div>
                <div>
                  <strong style={{ fontSize: 13.5 }}>Tema de la interfaz</strong>
                  <div className="muted small">{user.tema === 'light' ? 'Modo claro activo' : 'Modo oscuro activo'}</div>
                </div>
              </div>
              <Button variant="secondary" size="sm" onClick={onToggleTheme}>
                Cambiar a {user.tema === 'light' ? 'oscuro' : 'claro'}
              </Button>
            </div>
            <div className="row-between" style={{ padding: '14px 0' }}>
              <div>
                <strong style={{ fontSize: 13.5 }}>Recorrido de bienvenida</strong>
                <div className="muted small">Vuelve a mostrar la guía de orientación de la plataforma.</div>
              </div>
              <Button variant="secondary" size="sm" onClick={replayTour}>
                <RotateCcw size={14} /> Repetir recorrido
              </Button>
            </div>
          </Card>

          <Card>
            <p className="eyebrow">Seguridad</p>
            <h3 style={{ fontSize: 17, margin: '8px 0 14px' }}>Cambiar contraseña</h3>
            <form onSubmit={changePassword} className="stack" style={{ gap: 12, maxWidth: 420 }}>
              <label className="field">
                <span>Contraseña actual</span>
                <input type="password" value={actual} onChange={(e) => setActual(e.target.value)} required minLength={8} autoComplete="current-password" />
              </label>
              <label className="field">
                <span>Nueva contraseña</span>
                <input type="password" value={nueva} onChange={(e) => setNueva(e.target.value)} required minLength={8} maxLength={72} autoComplete="new-password" />
              </label>
              <Button type="submit" disabled={busy}>
                <KeyRound size={14} /> Actualizar contraseña
              </Button>
            </form>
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
                  estadística y análisis; no constituye asesoramiento financiero.
                </p>
              </div>
            </div>
          </Card>

          <Card>
            <p className="eyebrow">Tu rol</p>
            <div className="row" style={{ marginTop: 8, gap: 8, flexWrap: 'wrap' }}>
              <Tag tone="lime">{user.rol === 'admin' ? 'Administrador' : user.rol === 'editor' ? 'Editor de contenido' : 'Estudiante'}</Tag>
              <Tag>{user.modo_inicio === 'test' ? 'Modo: comprobar conocimientos' : 'Modo: aprender desde el inicio'}</Tag>
            </div>
            {user.rol !== 'usuario' ? (
              <>
                <p className="muted small" style={{ marginTop: 12 }}>
                  Tienes acceso al panel de gestión de usuarios y contenido educativo.
                </p>
                <Button variant="secondary" size="sm" style={{ marginTop: 12 }} onClick={() => onNavigate('admin')}>
                  Abrir panel de administración
                </Button>
              </>
            ) : null}
          </Card>

          <Card>
            <p className="eyebrow">Acerca de</p>
            <p className="muted small row" style={{ gap: 6, flexWrap: 'wrap' }}>
              <CheckCircle2 size={14} color="var(--mint)" /> BetGO · Plataforma educativa con datos deportivos reales (ESPN)
            </p>
            <Button variant="ghost" size="sm" style={{ marginTop: 14 }} onClick={onLogout}>
              <LogOut size={14} /> Cerrar sesión
            </Button>
          </Card>
        </div>
      </div>
    </>
  )
}
