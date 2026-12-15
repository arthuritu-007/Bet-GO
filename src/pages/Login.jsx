import { useState } from 'react'
import { ArrowRight, Loader2, ShieldAlert, MessageSquare, CheckCircle2, ArrowLeft } from 'lucide-react'
import { auth } from '../api/client.js'
import { useAuth } from '../hooks/useAuth.jsx'

const TEST_PHONE = '2711732174'
const TEST_CODE = '482910'

export default function Login({ notify }) {
  const { refreshUser, login, register } = useAuth()
  const [mode, setMode] = useState('login') // login | register | recover
  const [nombre, setNombre] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)

  // Verificación SMS (número de prueba precargado y código fijo de pruebas)
  const [telefono, setTelefono] = useState(TEST_PHONE)
  const [codigo, setCodigo] = useState('')
  const [sms, setSms] = useState({ status: 'idle', envio: null, detalle: '', codigo: null })

  async function sendSms() {
    setSms({ status: 'sending', envio: null, detalle: '', codigo: null })
    setError(null)
    try {
      const r = await auth.sendSms(telefono)
      setSms({
        status: 'sent',
        envio: r.envio,
        detalle: r.detalle,
        codigo: r.codigo_prueba,
      })
      notify?.(r.envio === 'real' ? 'SMS real enviado' : 'SMS simulado (cuota diaria usada)')
    } catch (e) {
      setSms({ status: 'error', envio: null, detalle: e.message, codigo: null })
    }
  }

  async function submit(e) {
    e.preventDefault()
    setError(null)
    setBusy(true)
    try {
      if (mode === 'register') {
        await register(nombre.trim(), email.trim(), password, { telefono, codigo_sms: codigo.trim() })
      } else if (mode === 'recover') {
        await auth.recover({
          email: email.trim(),
          telefono: telefono.trim(),
          codigo_sms: codigo.trim(),
          password_nueva: password,
        })
        notify?.('Contraseña restablecida. Inicia sesión con tu nueva contraseña.')
        setMode('login')
        setPassword('')
        setCodigo('')
        setBusy(false)
        return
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

  const needSms = mode === 'register' || mode === 'recover'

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
          <span className="auth-kicker">
            {mode === 'login' ? 'ACCESO A LA PLATAFORMA' : mode === 'register' ? 'NUEVA CUENTA' : 'RECUPERAR CONTRASEÑA'}
          </span>
          <h2>
            {mode === 'login' ? 'Continúa aprendiendo.' : mode === 'register' ? 'Empieza tu recorrido.' : 'Restablece tu acceso.'}
          </h2>
          <p className="auth-sub">
            {mode === 'login'
              ? 'Entra con tu correo y contraseña para retomar tu progreso.'
              : mode === 'register'
                ? 'Crea tu cuenta con verificación por SMS. Todo el progreso queda asociado a tu perfil.'
                : 'Recibirás un código por SMS para restablecer tu contraseña.'}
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

            {needSms ? (
              <>
                <label className="field">
                  <span>Celular para verificación (SMS)</span>
                  <div className="input-wrap">
                    <input
                      type="tel"
                      value={telefono}
                      onChange={(e) => setTelefono(e.target.value)}
                      placeholder={TEST_PHONE}
                      autoComplete="tel"
                      required
                      maxLength={24}
                    />
                    <button type="button" className="btn btn-secondary btn-sm" onClick={sendSms} disabled={sms.status === 'sending'}>
                      {sms.status === 'sending' ? <Loader2 size={14} className="spin" /> : <MessageSquare size={14} />}
                      Enviar código
                    </button>
                  </div>
                </label>

                {sms.status === 'sent' ? (
                  <p className="auth-local-note" style={{ borderColor: 'var(--mint)', color: 'var(--mint)' }}>
                    {sms.envio === 'real' ? '✓ SMS real enviado a ' : '✓ Envío simulado (el SMS real de hoy ya se usó) · '}
                    {sms.envio === 'real' ? `+52 ${TEST_PHONE.replace(/^(\d{3})(\d{3})(\d{4})$/, '$1 $2 $3')}` : ''}
                    {sms.codigo ? ` · Código de prueba: ${sms.codigo}` : ''}
                  </p>
                ) : null}
                {sms.status === 'error' ? (
                  <p className="auth-local-note" style={{ borderColor: 'var(--danger)', color: 'var(--danger)' }}>
                    {sms.detalle}
                  </p>
                ) : null}

                <label className="field">
                  <span>Código de verificación</span>
                  <div className="input-wrap">
                    <input
                      inputMode="numeric"
                      value={codigo}
                      onChange={(e) => setCodigo(e.target.value)}
                      placeholder={`Código de prueba: ${TEST_CODE}`}
                      required
                      maxLength={12}
                    />
                    {codigo.trim() === TEST_CODE ? <CheckCircle2 size={16} color="var(--mint)" /> : null}
                  </div>
                </label>
                <p className="auth-local-note">
                  Sistema de pruebas: el código es siempre <strong>{TEST_CODE}</strong> (registro y recuperación) y el número {TEST_PHONE} está
                  precargado. Se envía 1 SMS real al día como máximo; el resto de envíos se simulan.
                </p>
              </>
            ) : null}

            <label className="field">
              <span>{mode === 'recover' ? 'Nueva contraseña' : 'Contraseña'}</span>
              <div className="input-wrap">
                <input
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder={mode === 'recover' ? 'Tu nueva contraseña (mín. 8)' : mode === 'register' ? 'Mínimo 8 caracteres' : 'Tu contraseña'}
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
              {mode === 'login' ? 'Entrar' : mode === 'register' ? 'Crear cuenta' : 'Restablecer contraseña'} <ArrowRight size={15} />
            </button>
          </form>

          <div className="auth-switch">
            {mode === 'login' ? (
              <>
                ¿Aún no tienes cuenta?{' '}
                <button type="button" onClick={() => { setMode('register'); setError(null) }}>
                  Regístrate
                </button>
                <span style={{ margin: '0 8px', opacity: 0.4 }}>|</span>
                <button type="button" onClick={() => { setMode('recover'); setError(null) }}>
                  Olvidé mi contraseña
                </button>
              </>
            ) : (
              <button type="button" onClick={() => { setMode('login'); setError(null) }}>
                <ArrowLeft size={12} style={{ verticalAlign: -1 }} /> Volver a iniciar sesión
              </button>
            )}
          </div>

          <p className="auth-note row" style={{ justifyContent: 'center', gap: 6 }}>
            <ShieldAlert size={13} /> Plataforma educativa 18+ · el saldo virtual BG no es dinero real.
          </p>
        </div>
      </section>
    </div>
  )
}
