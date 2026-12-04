import { useState } from 'react'
import { ArrowRight, Loader2, ShieldAlert } from 'lucide-react'
import { useAuth } from '../hooks/useAuth.jsx'

export default function Login({ notify }) {
  const { refreshUser, login, register } = useAuth()
  const [mode, setMode] = useState('login') // login | register
  const [nombre, setNombre] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)

  async function submit(e) {
    e.preventDefault()
    setError(null)
    setBusy(true)
    try {
      if (mode === 'register') {
        await register(nombre.trim(), email.trim(), password)
      } else {
        await login(email.trim(), password)
      }
      await refreshUser()
      notify?.(mode === 'register' ? 'Cuenta creada correctamente' : 'Sesión iniciada')
    } catch (err) {
      setError(err.message || 'No se pudo completar la operación')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="auth-screen">
      <section className="auth-brand">
        <div>
          <div className="auth-wordmark">
            BetGO
            <span>ACADEMY</span>
          </div>
        </div>
        <div className="auth-hero">
          <span className="auth-kicker">APRENDE CON CRITERIO</span>
          <h1>
            Tu siguiente nivel
            <br />
            empieza con una
            <br />
            buena pregunta.
          </h1>
          <p>
            Entiende los números. Practica tus decisiones.
            <br />
            Demuestra lo que aprendiste.
          </p>
          <div className="auth-flow">
            Aprende <span>→</span> Responde <span>→</span> Simula <span>→</span> Analiza <span>→</span> Progresa
          </div>
        </div>
        <small className="auth-foot">Educación para mayores de 18 años · Sin dinero real</small>
      </section>

      <section className="auth-form-panel">
        <div className="auth-form-wrap">
          <span className="auth-kicker">{mode === 'login' ? 'ACCESO A LA PLATAFORMA' : 'NUEVA CUENTA'}</span>
          <h2>{mode === 'login' ? 'Continúa aprendiendo.' : 'Empieza tu recorrido.'}</h2>
          <p className="auth-sub">
            {mode === 'login'
              ? 'Entra con tu correo y contraseña para retomar tu progreso.'
              : 'Crea tu cuenta para guardar XP, niveles y avance de aprendizaje.'}
          </p>
          <form className="auth-form" onSubmit={submit}>
            {mode === 'register' ? (
              <label className="field">
                <span>Nombre completo</span>
                <input value={nombre} onChange={(e) => setNombre(e.target.value)} placeholder="Tu nombre" autoComplete="name" required minLength={2} maxLength={60} />
              </label>
            ) : null}
            <label className="field">
              <span>Correo electrónico</span>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="nombre@correo.com"
                autoComplete="email"
                required
                maxLength={120}
              />
            </label>
            <label className="field">
              <span>Contraseña</span>
              <div className="input-wrap">
                <input
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder={mode === 'register' ? 'Mínimo 8 caracteres' : 'Tu contraseña'}
                  autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
                  required
                  minLength={8}
                  maxLength={72}
                />
                <button type="button" className="btn btn-ghost btn-sm" onClick={() => setShowPassword((v) => !v)}>
                  {showPassword ? 'Ocultar' : 'Ver'}
                </button>
              </div>
            </label>

            {error ? (
              <p className="auth-local-note" style={{ borderColor: 'var(--danger)', color: 'var(--danger)' }}>
                {error}
              </p>
            ) : null}

            <button className="auth-submit" type="submit" disabled={busy}>
              {busy ? <Loader2 size={15} className="spin" /> : null}
              {mode === 'login' ? 'Entrar' : 'Crear cuenta'} <ArrowRight size={15} />
            </button>
          </form>

          <div className="auth-switch">
            {mode === 'login' ? '¿Aún no tienes cuenta?' : '¿Ya tienes una cuenta?'}{' '}
            <button
              type="button"
              onClick={() => {
                setMode(mode === 'login' ? 'register' : 'login')
                setError(null)
              }}
            >
              {mode === 'login' ? 'Regístrate' : 'Iniciar sesión'}
            </button>
          </div>

          <p className="auth-note row" style={{ justifyContent: 'center', gap: 6 }}>
            <ShieldAlert size={13} /> Plataforma educativa 18+ · el saldo virtual BG no es dinero real.
          </p>
        </div>
      </section>
    </div>
  )
}
