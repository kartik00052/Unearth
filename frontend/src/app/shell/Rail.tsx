import { useState } from 'react'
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
import { NavLink } from 'react-router'
import { useAuth } from '../../lib/authSession'

const ITEMS = [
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
    <aside
      aria-label="Primary navigation"
      className="flex flex-col"
      style={{
        width: collapsed ? 'var(--space-8)' : '220px',
        borderInlineEnd: '1px solid var(--rule)',
        background: 'var(--void)',
      }}
    >
      <div className="flex items-center justify-between p-4" style={{ gap: 'var(--space-2)' }}>
        {!collapsed ? (
          <div>
            <p className="u-label" style={{ color: 'var(--electric-iris)' }}>Unearth</p>
            <p className="u-caption">{session?.email ?? 'Signed out'}</p>
          </div>
        ) : (
          <span className="u-label" style={{ color: 'var(--electric-iris)' }}>U</span>
        )}
        <button
          type="button"
          className="u-btn"
          aria-label={collapsed ? 'Expand navigation' : 'Collapse navigation'}
          aria-expanded={!collapsed}
          onClick={() => setCollapsed((value) => !value)}
        >
          <Menu size={16} aria-hidden="true" />
        </button>
      </div>
      <nav className="flex flex-1 flex-col gap-1 p-2" aria-label="Workbench views">
        {ITEMS.map((item) => {
          const Icon = item.icon
          return (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) =>
                `u-btn justify-start${isActive ? ' u-nav-active' : ''}`
              }
              style={{ width: '100%' }}
            >
              <Icon size={16} aria-hidden="true" />
              {!collapsed ? <span>{item.label}</span> : <span className="u-caption"> </span>}
            </NavLink>
          )
        })}
      </nav>
      <div className="flex flex-col gap-2 p-2" style={{ borderTop: '1px solid var(--rule)' }}>
        <button type="button" className="u-btn w-full" onClick={onToggleMotion}>
          {!collapsed ? (motionEnabled ? 'Motion on' : 'Motion off') : 'M'}
        </button>
        {session ? (
          <button type="button" className="u-btn w-full" onClick={logout}>
            {!collapsed ? 'Sign out' : 'Out'}
          </button>
        ) : null}
      </div>
    </aside>
  )
}
