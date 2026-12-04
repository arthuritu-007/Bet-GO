import { X } from 'lucide-react'

export function Button({ children, variant = 'primary', size = 'md', icon: Icon, block = false, ...rest }) {
  const cls = ['btn', `btn-${variant}`, size === 'sm' ? 'btn-sm' : '', block ? 'btn-block' : ''].filter(Boolean).join(' ')
  return (
    <button className={cls} {...rest}>
      {Icon ? <Icon size={15} /> : null}
      {children}
    </button>
  )
}

export function Card({ children, className = '', hover = false, selected = false, ...rest }) {
  const cls = ['card', hover ? 'card-hover' : '', selected ? 'card-selected' : '', className].filter(Boolean).join(' ')
  return (
    <div className={cls} {...rest}>
      {children}
    </div>
  )
}

export function Chip({ children, tone = 'neutral', icon: Icon }) {
  const cls = ['chip', tone === 'accent' ? 'chip-accent' : '', tone === 'mint' ? 'chip-mint' : ''].filter(Boolean).join(' ')
  return (
    <span className={cls}>
      {Icon ? <Icon size={13} /> : null}
      {children}
    </span>
  )
}

export function Tag({ children, tone = 'neutral' }) {
  const cls = ['tag', tone === 'mint' ? 'tag-mint' : '', tone === 'lime' ? 'tag-lime' : ''].filter(Boolean).join(' ')
  return <span className={cls}>{children}</span>
}

export function ProgressBar({ value = 0, tone = 'default', thin = false }) {
  const cls = ['progress', tone === 'mint' ? 'mint' : '', thin ? 'thin' : ''].filter(Boolean).join(' ')
  return (
    <div className={cls} role="progressbar" aria-valuenow={Math.round(value)} aria-valuemin={0} aria-valuemax={100}>
      <span style={{ width: `${Math.min(100, Math.max(0, value))}%` }} />
    </div>
  )
}

export function PageHeader({ eyebrow, title, description, action = null }) {
  return (
    <header className="page-head">
      {eyebrow ? <p className="eyebrow">{eyebrow}</p> : null}
      <h1>{title}</h1>
      {description ? <p>{description}</p> : null}
      {action}
    </header>
  )
}

export function SectionHeader({ eyebrow, title, actionLabel, onAction }) {
  return (
    <div className="section-head">
      <div>
        {eyebrow ? <p className="eyebrow">{eyebrow}</p> : null}
        <h2>{title}</h2>
      </div>
      {actionLabel ? (
        <button type="button" className="section-link" onClick={onAction}>
          {actionLabel}
        </button>
      ) : null}
    </div>
  )
}

export function StatCard({ label, value, hint, icon: Icon }) {
  return (
    <Card className="stat-card">
      {Icon ? <Icon size={17} color="var(--accent)" /> : null}
      <span className="value">{value}</span>
      <span className="label">{label}</span>
      {hint ? <span className="muted small">{hint}</span> : null}
    </Card>
  )
}

export function EmptyState({ title, text, actionLabel, onAction }) {
  return (
    <div className="empty">
      <h4>{title}</h4>
      <p className="small">{text}</p>
      {actionLabel ? (
        <Button variant="secondary" size="sm" onClick={onAction} style={{ marginTop: 12 }}>
          {actionLabel}
        </Button>
      ) : null}
    </div>
  )
}

export function Modal({ open, onClose, children, label }) {
  if (!open) return null
  return (
    <div className="modal-backdrop" onClick={onClose} role="presentation">
      <div
        className="modal"
        role="dialog"
        aria-modal="true"
        aria-label={label || 'Ventana'}
        onClick={(e) => e.stopPropagation()}
        style={{ position: 'relative' }}
      >
        <button className="btn btn-ghost modal-close" onClick={onClose} aria-label="Cerrar">
          <X size={18} />
        </button>
        {children}
      </div>
    </div>
  )
}
