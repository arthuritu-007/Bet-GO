import { X, ChevronLeft } from 'lucide-react'

export default function Ventana({ open, title, eyebrow, subtitle, onClose, onBack, size = 'md', children, footer }) {
  if (!open) return null
  const width = { sm: 520, md: 720, lg: 920, xl: 1100 }[size] || 720
  return (
    <div className="win-backdrop" onClick={onClose} role="presentation">
      <section
        className="win"
        style={{ width: `min(${width}px, 100%)` }}
        role="dialog"
        aria-modal="true"
        aria-label={title || 'Ventana'}
        onClick={(e) => e.stopPropagation()}
      >
        <header className="win-bar">
          {onBack ? (
            <button type="button" className="win-back" onClick={onBack} aria-label="Volver">
              <ChevronLeft size={17} />
            </button>
          ) : null}
          <div className="win-titles">
            {eyebrow ? <p className="eyebrow">{eyebrow}</p> : null}
            <h3>{title}</h3>
            {subtitle ? <p className="win-sub">{subtitle}</p> : null}
          </div>
          <button type="button" className="win-close" onClick={onClose} aria-label="Cerrar ventana">
            <X size={17} />
          </button>
        </header>
        <div className="win-body">{children}</div>
        {footer ? <footer className="win-foot">{footer}</footer> : null}
      </section>
    </div>
  )
}
