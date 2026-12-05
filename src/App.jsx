import { useCallback, useEffect, useState } from 'react'
import { AuthProvider, useAuth } from './hooks/useAuth.jsx'
import { api } from './api/client.js'
import { AppShell } from './components/Layout.jsx'
import Chatbot from './components/Chatbot.jsx'
import Tour from './components/Tour.jsx'
import Login from './pages/Login.jsx'
import Home from './pages/Home.jsx'
import Scores from './pages/Scores.jsx'
import Fantasy from './pages/Fantasy.jsx'
import Learn from './pages/Learn.jsx'
import Simulation from './pages/Simulation.jsx'
import Ranking from './pages/Ranking.jsx'
import Missions from './pages/Missions.jsx'
import Achievements from './pages/Achievements.jsx'
import Profile from './pages/Profile.jsx'
import Settings from './pages/Settings.jsx'
import Admin from './pages/Admin.jsx'

function Workspace() {
  const { user, setUser, booting, logout, refreshUser } = useAuth()
  const [page, setPage] = useState('home')
  const [search, setSearch] = useState('')
  const [collapsed, setCollapsed] = useState(() => {
    try {
      return window.localStorage.getItem('betgo-sidebar') === '1'
    } catch {
      return false
    }
  })
  const [toast, setToast] = useState(null)

  useEffect(() => {
    if (!toast) return
    const t = setTimeout(() => setToast(null), 2600)
    return () => clearTimeout(t)
  }, [toast])

  const toggleCollapse = useCallback(() => {
    setCollapsed((v) => {
      try {
        window.localStorage.setItem('betgo-sidebar', v ? '0' : '1')
      } catch {
        // Preferencia solo de esta sesión.
      }
      return !v
    })
  }, [])

  const toggleTheme = useCallback(async () => {
    const tema = user.tema === 'light' ? 'dark' : 'light'
    document.documentElement.dataset.theme = tema
    setUser({ ...user, tema })
    try {
      await api.patch('/me', { tema })
    } catch {
      // El cambio visual ya se aplicó; se reintenta con la próxima operación.
    }
  }, [user, setUser])

  const finishTour = useCallback(async () => {
    setUser({ ...user, tour_completado: 1 })
    try {
      await api.patch('/me', { tour_completado: 1 })
    } catch {
      // sin interacción
    }
    setToast('Recorrido completado · ¡bienvenido!')
  }, [user, setUser])

  if (booting) {
    return (
      <div className="tour-veil" style={{ display: 'grid', placeItems: 'center' }}>
        <p className="muted">Cargando BetGO…</p>
      </div>
    )
  }

  if (!user) {
    return (
      <>
        <Login onDone={refreshUser} notify={setToast} />
        {toast ? <div className="xp-toast">{toast}</div> : null}
      </>
    )
  }

  let content = null
  switch (page) {
    case 'home':
      content = <Home user={user} search={search} onNavigate={setPage} notify={setToast} />
      break
    case 'scores':
      content = <Scores user={user} search={search} onNavigate={setPage} notify={setToast} />
      break
    case 'fantasy':
      content = <Fantasy user={user} notify={setToast} onXp={refreshUser} />
      break
    case 'learn':
      content = <Learn user={user} search={search} notify={setToast} onXp={refreshUser} />
      break
    case 'simulation':
      content = <Simulation user={user} notify={setToast} onXp={refreshUser} />
      break
    case 'ranking':
      content = <Ranking user={user} />
      break
    case 'missions':
      content = <Missions user={user} notify={setToast} onXp={refreshUser} />
      break
    case 'achievements':
      content = <Achievements user={user} />
      break
    case 'profile':
      content = <Profile user={user} onNavigate={setPage} onLogout={logout} />
      break
    case 'settings':
      content = <Settings user={user} onNavigate={setPage} onLogout={logout} onToggleTheme={toggleTheme} notify={setToast} setUser={setUser} />
      break
    case 'admin':
      content = user.rol === 'usuario' ? <Home user={user} onNavigate={setPage} notify={setToast} /> : <Admin user={user} notify={setToast} />
      break
    default:
      content = <Home user={user} search={search} onNavigate={setPage} notify={setToast} />
  }

  return (
    <>
      <AppShell
        active={page}
        onNavigate={setPage}
        user={user}
        search={search}
        onSearch={setSearch}
        collapsed={collapsed}
        onToggleCollapse={toggleCollapse}
        onToggleTheme={toggleTheme}
      >
        {content}
      </AppShell>
      <Chatbot />
      {!user.tour_completado ? <Tour isAdmin={user.rol !== 'usuario'} onDone={finishTour} /> : null}
      {toast ? <div className="xp-toast">{toast}</div> : null}
    </>
  )
}

export default function App() {
  return (
    <AuthProvider>
      <Workspace />
    </AuthProvider>
  )
}
