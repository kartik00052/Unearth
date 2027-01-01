import { useState } from 'react'
import { NavLink } from 'react-router'
import {
  Activity,
  ClipboardList,
  Database,
  FileText,
  GitBranch,
  Home,
  Menu,
  Shield,
  Upload,
  Wrench,
} from 'lucide-react'
import { useAuth } from '../../lib/auth'

const NAV = [
  { to: '/app', label: 'Home', icon: Home, end: true },
  { to: '/app/add-data', label: 'Add data', icon: Upload },
  { to: '/app/profile', label: 'Profile', icon: Database },
  { to: '/app/review', label: 'Decode', icon: FileText },
  { to: '/app/tools', label: 'Tools', icon: Wrench },
  { to: '/app/policies', label: 'Policies', icon: Shield },
  { to: '/app/drift', label: 'Drift', icon: Activity },
  { to: '/app/lineage', label: 'Lineage', icon: GitBranch },
  { to: '/app/audit', label: 'Audit', icon: ClipboardList },
]

export function Rail({
  motionEnabled,
  onToggleMotion,
}: {
  motionEnabled: boolean
  onToggleMotion: () => void
}) {
  const [collapsed, setCollapsed] = useState(false)
  const { session, logout } = useAuth()

  return (
    <nav
      aria-label="Main navigation"
      className="flex shrink-0 flex-col gap-2 p-3"
      style={{
        width: collapsed ? 'var(--space-8)' : '220px',
        borderRight: '1px solid var(--rule)',
        background: 'var(--void)',
      }}
    >
      <button
        type="button"
        className="u-btn"
        aria-expanded={!collapsed}
        onClick={() => setCollapsed((value) => !value)}
      >
        <Menu size={16} aria-hidden="true" />
        {collapsed ? null : <span>Menu</span>}
      </button>
      <div className="flex flex-col gap-1">
        {NAV.map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            title={label}
            className={({ isActive }) =>
              `u-btn justify-start ${isActive ? 'u-btn-primary' : ''}`
            }
          >
            <Icon size={16} aria-hidden="true" />
            {collapsed ? null : <span>{label}</span>}
          </NavLink>
        ))}
      </div>
      <div className="mt-auto flex flex-col gap-2">
        <button
          type="button"
          role="switch"
          aria-checked={motionEnabled}
          className="u-btn justify-start"
          onClick={onToggleMotion}
          title="Background motion"
        >
          <span aria-hidden="true">{motionEnabled ? '◉' : '○'}</span>
          {collapsed ? null : <span>Background motion</span>}
        </button>
        {collapsed ? null : (
          <div className="u-caption">
            <div>{session?.email ?? 'Signed out'}</div>
            <button
              type="button"
              className="u-btn mt-1"
              onClick={logout}
            >
              Sign out
            </button>
          </div>
        )}
      </div>
    </nav>
  )
}
