import {
  Home,
  Newspaper,
  Shield,
  GraduationCap,
  Activity,
  Trophy,
  Target,
  Award,
  User,
  Settings,
  Search,
  Flame,
  Star,
} from 'lucide-react'
import { levelFromXp } from '../data/levels.js'
import { formatNumber } from '../utils/format.js'

export const navItems = [
  { id: 'home', label: 'Inicio', icon: Home },
  { id: 'scores', label: 'Scores', icon: Newspaper },
  { id: 'fantasy', label: 'Fantasy', icon: Shield },
  { id: 'learn', label: 'Aprendizaje', icon: GraduationCap },
  { id: 'simulation', label: 'Simulación', icon: Activity },
  { id: 'ranking', label: 'Ranking', icon: Trophy },
  { id: 'missions', label: 'Misiones', icon: Target },
  { id: 'achievements', label: 'Logros', icon: Award },
  { id: 'profile', label: 'Perfil', icon: User },
  { id: 'settings', label: 'Ajustes', icon: Settings },
]

const bottomIds = ['home', 'scores', 'learn', 'simulation', 'profile']

export function Sidebar({ active, onNavigate, xp, name }) {
  const lvl = levelFromXp(xp)
  return (
    <aside className="sidebar">
      <div className="brand" onClick={() => onNavigate('home')} role="button" tabIndex={0} onKeyDown={(e) => e.key === 'Enter' && onNavigate('home')}>
        <div className="brand-mark">BG</div>
        <strong>BetGo</strong>
      </div>
      <nav className="nav" aria-label="Navegación principal">
        {navItems.map((item) => (
          <button
            key={item.id}
            type="button"
            className={`nav-item ${active === item.id ? 'active' : ''}`}
            onClick={() => onNavigate(item.id)}
          >
            <item.icon size={17} />
            {item.label}
          </button>
        ))}
      </nav>
      <div className="sidebar-foot">
        <div className="sidebar-level">
          <div className="level-line">
            <strong>Nivel {lvl.level}</strong>
            <span className="xp">{formatNumber(xp)} XP</span>
          </div>
          <div className="progress thin">
            <span style={{ width: `${lvl.progress}%` }} />
          </div>
          <p className="muted small" style={{ marginTop: 8, fontSize: 11 }}>
            {lvl.isMax ? 'Nivel máximo alcanzado' : `${formatNumber(lvl.xpToNext)} XP para el nivel ${lvl.level + 1}`}
          </p>
        </div>
        <p className="sidebar-note">
          {name ? `Sesión de ${name} · ` : ''}Educación 18+
          <br />
          Sin dinero real · Saldo virtual BG
        </p>
      </div>
    </aside>
  )
}

export function Topbar({ search, onSearch }) {
  return (
    <header className="topbar">
      <div className="search">
        <Search size={16} />
        <input
          type="search"
          placeholder="Buscar equipos, ligas, conceptos..."
          value={search}
          onChange={(e) => onSearch(e.target.value)}
          aria-label="Buscar"
        />
      </div>
    </header>
  )
}

export function TopChips({ streak, xp }) {
  return (
    <div className="topbar-chips">
      <span className="chip chip-accent">
        <Flame size={13} />
        Racha {streak} {streak === 1 ? 'día' : 'días'}
      </span>
      <span className="chip">
        <Star size={13} color="var(--accent)" />
        {formatNumber(xp)} XP
      </span>
    </div>
  )
}

export function BottomNav({ active, onNavigate }) {
  return (
    <nav className="bottom-nav" aria-label="Navegación inferior">
      {navItems
        .filter((n) => bottomIds.includes(n.id))
        .map((item) => (
          <button
            key={item.id}
            type="button"
            className={`nav-item ${active === item.id ? 'active' : ''}`}
            onClick={() => onNavigate(item.id)}
          >
            <item.icon size={18} />
            {item.label}
          </button>
        ))}
    </nav>
  )
}

export function AppShell({ active, onNavigate, xp, streak, name, search, onSearch, children }) {
  return (
    <div className="app-shell">
      <Sidebar active={active} onNavigate={onNavigate} xp={xp} name={name} />
      <div className="main">
        <div className="topbar">
          <div className="search">
            <Search size={16} />
            <input
              type="search"
              placeholder="Buscar equipos, ligas, conceptos..."
              value={search}
              onChange={(e) => onSearch(e.target.value)}
              aria-label="Buscar"
            />
          </div>
          <TopChips streak={streak} xp={xp} />
        </div>
        <main className="content">{children}</main>
      </div>
      <BottomNav active={active} onNavigate={onNavigate} />
    </div>
  )
}
