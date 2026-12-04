import { useState } from 'react'
import { ArrowRight } from 'lucide-react'

export default function Login({ onEnter }) {
  const [mode, setMode] = useState('login') // login | register
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)

  function submit(e) {
    e.preventDefault()
    onEnter({
      name: (mode === 'register' ? name : email.split('@')[0] || 'Estudiante').replace(/[._-]/g, ' ').trim() || 'Estudiante',
      email: email || 'alumno@betgo.demo',
      mode: 'learn',
    })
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
          <span className="auth-kicker">BIENVENIDO A BETGO</span>
          <h2>{mode === 'login' ? 'Continúa aprendiendo.' : 'Empieza tu recorrido.'}</h2>
          <p className="auth-sub">
            {mode === 'login'
              ? 'Accede al prototipo y descubre tu punto de partida.'
              : 'Crea tu perfil local para guardar el avance en este navegador.'}
          </p>
          <form className="auth-form" onSubmit={submit}>
            {mode === 'register' ? (
              <label className="field">
                <span>Nombre visible</span>
                <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Cómo te llamamos" autoComplete="name" required />
              </label>
            ) : null}
            <label className="field">
              <span>Correo electrónico</span>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="alumno@betgo.demo"
                autoComplete="email"
                required
              />
            </label>
            <label className="field">
              <span>Contraseña</span>
              <div className="input-wrap">
                <input
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Ingresa una contraseña"
                  autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
                  required
                />
                <button type="button" className="btn btn-ghost btn-sm" onClick={() => setShowPassword((v) => !v)}>
                  {showPassword ? 'Ocultar' : 'Ver'}
                </button>
              </div>
            </label>
            {mode === 'register' ? (
              <p className="auth-local-note">
                Este registro es una demostración local. No se envían ni verifican credenciales y no existe una cuenta real.
              </p>
            ) : null}
            <button className="auth-submit" type="submit">
              {mode === 'login' ? 'Entrar' : 'Crear perfil'} <ArrowRight size={15} />
            </button>
          </form>
          <button
            type="button"
            className="auth-demo"
            onClick={() => onEnter({ name: 'Pengü', email: 'alumno@betgo.demo', mode: 'learn' })}
          >
            <strong>Cuenta de demostración</strong>
            <span>Completar datos de prueba</span>
          </button>
          <div className="auth-switch">
            {mode === 'login' ? '¿Primera vez en BetGO?' : '¿Ya tienes un perfil?'}{' '}
            <button type="button" onClick={() => setMode(mode === 'login' ? 'register' : 'login')}>
              {mode === 'login' ? 'Crear registro' : 'Volver al acceso'}
            </button>
          </div>
          <p className="auth-note">Acceso simulado para presentar el proyecto.</p>
        </div>
      </section>
    </div>
  )
}
