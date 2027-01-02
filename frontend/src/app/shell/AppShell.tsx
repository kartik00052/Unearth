import { useEffect, useState, type ReactNode } from 'react'
import { Outlet } from 'react-router'
import { CommandPalette } from './CommandPalette'
import { ContextBar } from './ContextBar'
import { Rail } from './Rail'

const MOTION_KEY = 'unearth_motion_enabled'

export function AppShell({ children }: { children?: ReactNode }) {
  const [paletteOpen, setPaletteOpen] = useState(false)
  const [motionEnabled, setMotionEnabled] = useState(() => {
    const saved = window.localStorage.getItem(MOTION_KEY)
    return saved === 'on'
  })

  useEffect(() => {
    window.localStorage.setItem(MOTION_KEY, motionEnabled ? 'on' : 'off')
    document.documentElement.dataset.motion = motionEnabled ? 'on' : 'off'
  }, [motionEnabled])

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
        event.preventDefault()
        setPaletteOpen((value) => !value)
      }
    }
    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [])

  return (
    <div className="flex min-h-screen" style={{ background: 'var(--void)' }}>
      <Rail
        motionEnabled={motionEnabled}
        onToggleMotion={() => setMotionEnabled((value) => !value)}
      />
      <div className="flex min-w-0 flex-1 flex-col">
        <ContextBar onOpenPalette={() => setPaletteOpen(true)} />
        <main className="min-w-0 flex-1 p-4" style={{ maxWidth: '1280px' }}>
          {children ?? <Outlet />}
        </main>
      </div>
      <CommandPalette key={paletteOpen ? 'open' : 'closed'} open={paletteOpen} onClose={() => setPaletteOpen(false)} />
    </div>
  )
}
