import React from 'react'

// ── Badge Component ──────────────────────────────────────────────────────────
export const Badge: React.FC<{
  variant?: 'success' | 'warning' | 'danger' | 'ai' | 'default'
  children: React.ReactNode
  className?: string
}> = ({ variant = 'default', children, className = '' }) => {
  const variantClass = {
    success: 'badge-success',
    warning: 'badge-warning',
    danger: 'badge-danger',
    ai: 'badge-ai',
    default: 'badge bg-bg-tertiary text-text-secondary',
  }[variant]

  return <span className={`badge ${variantClass} ${className}`}>{children}</span>
}

// ── Button Component ─────────────────────────────────────────────────────────
export const Button: React.FC<{
  variant?: 'primary' | 'secondary' | 'danger' | 'success'
  size?: 'sm' | 'md' | 'lg'
  onClick?: () => void
  disabled?: boolean
  loading?: boolean
  children: React.ReactNode
  className?: string
  type?: 'button' | 'submit' | 'reset'
}> = ({
  variant = 'primary',
  size = 'md',
  onClick,
  disabled,
  loading,
  children,
  className = '',
  type = 'button',
}) => {
  const variantClass = `btn-${variant}`
  const sizeClass = {
    sm: 'px-3 py-1 text-sm',
    md: 'px-4 py-2',
    lg: 'px-6 py-3 text-lg',
  }[size]

  return (
    <button
      type={type}
      onClick={onClick}
      disabled={disabled || loading}
      className={`${variantClass} ${sizeClass} ${className} disabled:opacity-50 disabled:cursor-not-allowed`}
    >
      {loading && <span className="animate-spin mr-2">⟳</span>}
      {children}
    </button>
  )
}

// ── Input Component ──────────────────────────────────────────────────────────
export const Input: React.FC<{
  type?: string
  placeholder?: string
  value?: string
  onChange?: (e: React.ChangeEvent<HTMLInputElement>) => void
  disabled?: boolean
  className?: string
  name?: string
  id?: string
  defaultValue?: string
}> = ({ type = 'text', placeholder, value, onChange, disabled, className = '', name, id, defaultValue }) => {
  return (
    <input
      type={type}
      placeholder={placeholder}
      value={value}
      onChange={onChange}
      disabled={disabled}
      name={name}
      id={id}
      defaultValue={defaultValue}
      className={`input ${className}`}
    />
  )
}

// ── Select Component ─────────────────────────────────────────────────────────
export const Select: React.FC<{
  options: { value: string; label: string }[]
  value?: string
  onChange?: (value: string) => void
  placeholder?: string
  className?: string
}> = ({ options, value, onChange, placeholder, className = '' }) => {
  return (
    <select
      value={value || ''}
      onChange={(e) => onChange?.(e.target.value)}
      className={`input ${className}`}
    >
      {placeholder && <option value="">{placeholder}</option>}
      {options.map((opt) => (
        <option key={opt.value} value={opt.value}>
          {opt.label}
        </option>
      ))}
    </select>
  )
}

// ── Modal Component ──────────────────────────────────────────────────────────
export const Modal: React.FC<{
  isOpen: boolean
  onClose: () => void
  title?: string
  children: React.ReactNode
  size?: 'sm' | 'md' | 'lg' | 'xl' | '2xl'
}> = ({ isOpen, onClose, title, children, size = 'md' }) => {
  if (!isOpen) return null

  const sizeClass = {
    sm:  'max-w-md',
    md:  'max-w-xl',
    lg:  'max-w-3xl',
    xl:  'max-w-4xl',
    '2xl': 'max-w-5xl',
  }[size]

  return (
    <div
      className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4 overflow-y-auto"
      onClick={onClose}
    >
      <div
        className={`card rounded-lg ${sizeClass} w-full flex flex-col max-h-[90vh] my-auto`}
        onClick={(e) => e.stopPropagation()}
      >
        {title && (
          <div className="px-6 pt-6 pb-4 flex items-start justify-between flex-shrink-0 border-b border-bg-tertiary">
            <h2 className="text-xl font-bold leading-tight pr-4">{title}</h2>
            <button
              onClick={onClose}
              className="text-text-muted hover:text-text-primary -mt-1 -mr-1 p-1 rounded-md hover:bg-bg-tertiary transition-colors"
              aria-label="Close"
            >
              <span className="text-2xl leading-none">×</span>
            </button>
          </div>
        )}
        <div className="px-6 py-4 overflow-y-auto flex-1 min-h-0">{children}</div>
        <div className="px-6 py-4 flex justify-end gap-3 flex-shrink-0 border-t border-bg-tertiary">
          <Button variant="secondary" onClick={onClose}>
            Close
          </Button>
        </div>
      </div>
    </div>
  )
}

// ── Card Component ───────────────────────────────────────────────────────────
export const Card: React.FC<{
  children: React.ReactNode
  className?: string
  hoverable?: boolean
}> = ({ children, className = '', hoverable = false }) => {
  return (
    <div className={`card p-4 ${hoverable ? 'card-hover' : ''} ${className}`}>
      {children}
    </div>
  )
}

// ── Loading Skeleton ─────────────────────────────────────────────────────────
export const Skeleton: React.FC<{ width?: string; height?: string; className?: string }> = ({
  width = 'w-full',
  height = 'h-4',
  className = '',
}) => {
  return <div className={`skeleton ${width} ${height} ${className}`}></div>
}

// ── Empty State ──────────────────────────────────────────────────────────────
export const EmptyState: React.FC<{
  title: string
  description?: string
  action?: { label: string; onClick: () => void }
  icon?: string
}> = ({ title, description, action, icon }) => {
  return (
    <div className="flex flex-col items-center justify-center py-12">
      {icon && <div className="text-5xl mb-4">{icon}</div>}
      <h3 className="text-xl font-semibold text-text-primary">{title}</h3>
      {description && <p className="text-text-secondary mt-2">{description}</p>}
      {action && (
        <Button variant="primary" onClick={action.onClick} className="mt-6">
          {action.label}
        </Button>
      )}
    </div>
  )
}

// ── Toast/Notification ───────────────────────────────────────────────────────
export const Toast: React.FC<{
  message: string
  type?: 'success' | 'error' | 'warning' | 'info'
  onClose?: () => void
}> = ({ message, type = 'info', onClose }) => {
  React.useEffect(() => {
    if (!onClose) return
    const timer = setTimeout(onClose, 4000)
    return () => clearTimeout(timer)
  }, [onClose])

  const bgColor = {
    success: 'bg-accent-success',
    error: 'bg-accent-danger',
    warning: 'bg-accent-warning',
    info: 'bg-accent-primary',
  }[type]

  return (
    <div className={`${bgColor} text-white px-4 py-3 rounded-md shadow-lg flex items-center justify-between`}>
      <span>{message}</span>
      <button onClick={onClose} className="ml-4 text-lg">
        ×
      </button>
    </div>
  )
}
