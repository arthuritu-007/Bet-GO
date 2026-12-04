import { useEffect, useState } from 'react'
import { useAppState } from './hooks/useAppState.js'
import { levelFromXp } from './data/levels.js'
import { AppShell } from './components/Layout.jsx'
import Chatbot from './components/Chatbot.jsx'
import Login from './pages/Login.jsx'
import Onboarding from './pages/Onboarding.jsx'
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

export default function App() {
  const app = useAppState()
  const { state } = app
  const [page, setPage] = useState('home')
  const [search, setSearch] = useState('')
  const [toast, setToast] = useState(null)

  const authed = state.session.authComplete
  const onboarded = state.session.onboardingComplete

  useEffect(() => {
    if (!toast) return
    const t = setTimeout(() => setToast(null), 2400)
    return () => clearTimeout(t)
  }, [toast])

  useEffect(() => {
    // Desbloqueo de logros derivados del estado actual.
    const ids = []
    if (state.completedLessons.length >= 1) ids.push('ach-1')
    if (state.completedLessons.length >= 5) ids.push('ach-2')
    if (Object.values(state.quizResults).some((r) => r && r.correct === r.total)) ids.push('ach-4')
    if (state.simulationHistory.length >= 1) ids.push('ach-7')
    if (state.simulationHistory.length >= 10) ids.push('ach-8')
    if (state.streak >= 3) ids.push('ach-9')
    if (state.streak >= 7) ids.push('ach-10')
    if (levelFromXp(state.xp).level >= 5) ids.push('ach-11')
    if (state.fantasyLineups.length >= 1) ids.push('ach-12')
    if (ids.length) app.unlockAchievements(ids)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [state.completedLessons.length, state.simulationHistory.length, state.streak, state.xp, state.fantasyLineups.length])

  function handleEnter({ name, email, mode }) {
    app.updateSession({
      authComplete: true,
      name: name.charAt(0).toUpperCase() + name.slice(1),
      email,
      mode: mode || 'learn',
    })
    setToast('Bienvenido a BetGO')
    setPage('home')
  }

  function handleOnboarding({ name, mode }) {
    app.updateSession({
      onboardingComplete: true,
      name: name.charAt(0).toUpperCase() + name.slice(1),
      mode,
    })
    setToast('Perfil listo · +10 XP de bienvenida')
    app.addXp(10, 'onboarding')
    setPage(mode === 'test' ? 'learn' : 'home')
  }

  function handleCompleteLesson(lessonId, correct, total) {
    app.completeLesson(lessonId, correct, total)
    setToast('Progreso registrado · XP ganado')
  }

  function handleRunSimulation(entry) {
    app.runSimulation(entry)
    setToast('Simulación registrada · +20 XP')
  }

  function handleClaimMission(id, xp) {
    app.claimMission(id, xp)
    setToast(`Misión reclamada · +${xp} XP`)
  }

  function handleSaveLineup(ids) {
    app.saveFantasyLineup(ids)
    setToast('Plantilla publicada · +12 XP')
  }

  if (!authed) {
    return (
      <>
        <Login onEnter={handleEnter} />
        {toast ? <div className="xp-toast">{toast}</div> : null}
      </>
    )
  }

  if (!onboarded) {
    return (
      <>
        <Onboarding initialName={state.session.name} onComplete={handleOnboarding} />
        {toast ? <div className="xp-toast">{toast}</div> : null}
      </>
    )
  }

  let content = null
  switch (page) {
    case 'home':
      content = (
        <Home
          state={state}
          search={search}
          onNavigate={setPage}
          onRegisterLiveView={app.registerLiveView}
        />
      )
      break
    case 'scores':
      content = <Scores search={search} onNavigate={setPage} />
      break
    case 'fantasy':
      content = <Fantasy state={state} onSaveLineup={handleSaveLineup} />
      break
    case 'learn':
      content = <Learn state={state} search={search} onCompleteLesson={handleCompleteLesson} />
      break
    case 'simulation':
      content = <Simulation state={state} onRunSimulation={handleRunSimulation} />
      break
    case 'ranking':
      content = <Ranking state={state} />
      break
    case 'missions':
      content = <Missions state={state} onClaimMission={handleClaimMission} />
      break
    case 'achievements':
      content = <Achievements state={state} />
      break
    case 'profile':
      content = <Profile state={state} onNavigate={setPage} onLogout={app.logout} />
      break
    case 'settings':
      content = (
        <Settings
          state={state}
          onUpdateSettings={app.updateSettings}
          onReset={app.resetProgress}
          onLogout={app.logout}
          onNavigate={setPage}
        />
      )
      break
    case 'admin':
      content = <Admin onBack={() => setPage('home')} />
      break
    default:
      content = <Home state={state} search={search} onNavigate={setPage} onRegisterLiveView={app.registerLiveView} />
  }

  return (
    <>
      <AppShell
        active={page === 'admin' ? 'settings' : page}
        onNavigate={setPage}
        xp={state.xp}
        streak={state.streak}
        name={state.session.name}
        search={search}
        onSearch={setSearch}
      >
        {content}
      </AppShell>
      <Chatbot />
      {toast ? <div className="xp-toast">{toast}</div> : null}
    </>
  )
}
