import { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router'

const COMMANDS = [
  { label: 'Home', to: '/app' },
  { label: 'Add data', to: '/app/add-data' },
  { label: 'Profile', to: '/app/profile' },
  { label: 'Decode', to: '/app/review' },
  { label: 'Tools', to: '/app/tools' },
  { label: 'Policies', to: '/app/policies' },
  { label: 'Drift', to: '/app/drift' },
  { label: 'Lineage', to: '/app/lineage' },
  { label: 'Audit', to: '/app/audit' },
]

export function CommandPalette({
  open,
  onClose,
}: {
  open: boolean
  onClose: () => void
}) {
  const [query, setQuery] = useState('')
  const [activeIndex, setActiveIndex] = useState(0)
  const inputRef = useRef<HTMLInputElement>(null)
  const navigate = useNavigate()

  const matches = COMMANDS.filter((c) => c.label.toLowerCase().includes(query.toLowerCase()))

  useEffect(() => {
    if (open) {
      setQuery('')
      setActiveIndex(0)
      inputRef.current?.focus()
    }
  }, [open])

  if (!open) {
    return null
  }

  const choose = (to: string) => {
    navigate(to)
    onClose()
  }

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Command palette"
      className="u-panel p-4"
      style={{
        position: 'fixed',
        insetInlineStart: '50%',
        top: 'var(--space-10)',
        transform: 'translateX(-50%)',
        width: 'min(640px, calc(100vw - 2 * var(--space-4)))',
        zIndex: 50,
      }}
      onKeyDown={(event) => {
        if (event.key === 'Escape') {
          onClose()
        } else if (event.key === 'ArrowDown') {
          event.preventDefault()
          setActiveIndex((index) => Math.min(index + 1, matches.length - 1))
        } else if (event.key === 'ArrowUp') {
          event.preventDefault()
          setActiveIndex((index) => Math.max(index - 1, 0))
        } else if (event.key === 'Enter' && matches[activeIndex]) {
          event.preventDefault()
          choose(matches[activeIndex].to)
        }
      }}
    >
      <label className="u-label" htmlFor="command-palette-input">
        Navigate
      </label>
      <input
        id="command-palette-input"
        ref={inputRef}
        className="u-input mt-2"
        role="combobox"
        aria-expanded="true"
        aria-controls="command-palette-list"
        aria-activedescendant={matches[activeIndex] ? `cmd-${activeIndex}` : undefined}
        value={query}
        placeholder="Search a view"
        onChange={(event) => {
          setQuery(event.target.value)
          setActiveIndex(0)
        }}
      />
      <ul id="command-palette-list" role="listbox" className="mt-3 flex flex-col gap-1">
        {matches.map((command, index) => (
          <li key={command.to + command.label} role="option" aria-selected={index === activeIndex}>
            <button
              id={`cmd-${index}`}
              type="button"
              className="u-btn w-full justify-start"
              style={{
                borderColor: index === activeIndex ? 'var(--saffron-spark)' : 'var(--rule)',
              }}
              onClick={() => choose(command.to)}
            >
              {command.label}
            </button>
          </li>
        ))}
      </ul>
      {matches.length === 0 ? <p className="u-caption mt-3">No matching views.</p> : null}
    </div>
  )
}
