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
  PanelLeftClose,
  PanelLeftOpen,
  Sun,
  Moon,
  ShieldCheck,
} from 'lucide-react'
import { levelFromXp } from '../data/levels.js'
import { xpLabel } from '../api/client.js'

export const navItems = [
  { id: 'home', label: 'Inicio', icon: Home },
  { id: 'scores', label: 'Scores', icon: Newspaper },
  { id: 'fantasy', label: 'Fantasy', icon: Shield },
  { id: 'learn', label: 'Aprendizaje', icon: GraduationCap, tour: 'learn' },
  { id: 'simulation', label: 'Simulación', icon: Activity },
  { id: 'ranking', label: 'Ranking', icon: Trophy },
  { id: 'missions', label: 'Misiones', icon: Target },
  { id: 'achievements', label: 'Logros', icon: Award },
  { id: 'profile', label: 'Perfil', icon: User },
  { id: 'settings', label: 'Ajustes', icon: Settings },
]

const bottomIds = ['home', 'scores', 'learn', 'simulation', 'profile']

export function Sidebar({ active, onNavigate, user, collapsed, onToggleCollapse }) {
  const lvl = levelFromXp(user.xp)
  const isAdmin = user.rol === 'admin'
  const isEditor = user.rol === 'editor' || isAdmin
  return (
    <aside className={`sidebar ${collapsed ? 'collapsed' : ''}`}>
      <div className="brand" data-tour="brand" onClick={() => onNavigate('home')} role="button" tabIndex={0} onKeyDown={(e) => e.key === 'Enter' && onNavigate('home')}>
        <div className="brand-mark">BG</div>
        {!collapsed ? <strong>BetGo</strong> : null}
      </div>

      <button type="button" className="sidebar-toggle" onClick={onToggleCollapse} aria-label={collapsed ? 'Expandir menú' : 'Contraer menú'}>
        {collapsed ? <PanelLeftOpen size={17} /> : <PanelLeftClose size={17} />}
        {!collapsed ? <span>Contraer menú</span> : null}
      </button>

      <nav className="nav" aria-label="Navegación principal" data-tour="nav">
        {navItems.map((item) => (
          <button
            key={item.id}
            type="button"
            data-page={item.id}
            data-tour={item.tour}
            title={collapsed ? item.label : undefined}
            className={`nav-item ${active === item.id ? 'active' : ''}`}
            onClick={() => onNavigate(item.id)}
          >
            <item.icon size={17} />
            {!collapsed ? item.label : null}
          </button>
        ))}
        {isEditor ? (
          <button
            key="admin"
            type="button"
            data-page="admin"
            data-tour="admin"
            title={collapsed ? 'Administración' : undefined}
            className={`nav-item ${active === 'admin' ? 'active' : ''}`}
            onClick={() => onNavigate('admin')}
          >
            <ShieldCheck size={17} />
            {!collapsed ? 'Administración' : null}
          </button>
        ) : null}
      </nav>

      <div className="sidebar-foot">
        {!collapsed ? (
          <div className="sidebar-level">
            <div className="level-line">
              <strong>Nivel {lvl.level}</strong>
              <span className="xp">{xpLabel(user.xp)} XP</span>
            </div>
            <div className="progress thin">
              <span style={{ width: `${lvl.progress}%` }} />
            </div>
            <p className="muted small" style={{ marginTop: 8, fontSize: 11 }}>
              {lvl.isMax ? 'Nivel máximo alcanzado' : `${xpLabel(lvl.xpToNext)} XP para el nivel ${lvl.level + 1}`}
            </p>
          </div>
        ) : (
          <div className="sidebar-level collapsed-level" title={`Nivel ${lvl.level} · ${xpLabel(user.xp)} XP`}>
            <strong>{lvl.level}</strong>
          </div>
        )}
        {!collapsed ? (
          <p className="sidebar-note">
            {user.nombre ? `Sesión de ${user.nombre.split(' ')[0]} · ` : ''}Educación 18+
            <br />
            Sin dinero real · Saldo virtual BG
          </p>
        ) : null}
      </div>
    </aside>
  )
}

export function Topbar({ search, onSearch, user, onToggleTheme }) {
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
      <div className="topbar-chips" data-tour="stats">
        <span className="chip chip-accent">
          <Flame size={13} />
          Racha {user.racha_dias} {user.racha_dias === 1 ? 'día' : 'días'}
        </span>
        <span className="chip">
          <Star size={13} color="var(--accent)" />
          {xpLabel(user.xp)} XP
        </span>
        <button type="button" className="chip theme-toggle" onClick={onToggleTheme} aria-label="Cambiar tema">
          {user.tema === 'light' ? <Moon size={13} /> : <Sun size={13} />}
          {user.tema === 'light' ? 'Oscuro' : 'Claro'}
        </button>
      </div>
    </header>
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

export function AppShell({ active, onNavigate, user, search, onSearch, collapsed, onToggleCollapse, onToggleTheme, children }) {
  return (
    <div className={`app-shell ${collapsed ? 'sidebar-collapsed' : ''}`}>
      <Sidebar
        active={active}
        onNavigate={onNavigate}
        user={user}
        collapsed={collapsed}
        onToggleCollapse={onToggleCollapse}
      />
      <div className="main">
        <Topbar search={search} onSearch={onSearch} user={user} onToggleTheme={onToggleTheme} />
        <main className="content">{children}</main>
      </div>
      <BottomNav active={active} onNavigate={onNavigate} />
    </div>
  )
}
