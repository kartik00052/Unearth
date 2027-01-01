export function Sparkline({ values }: { values: number[] }) {
  const max = Math.max(1, ...values)
  const width = 72
  const height = 20
  return (
    <svg width={width} height={height} role="img" aria-label="Top value frequencies">
      {values.map((value, index) => {
        const barWidth = Math.max(2, width / values.length - 2)
        const barHeight = Math.max(1, (value / max) * height)
        return (
          <rect
            key={index}
            x={index * (barWidth + 2)}
            y={height - barHeight}
            width={barWidth}
            height={barHeight}
            fill="var(--silver-mist)"
          />
        )
      })}
    </svg>
  )
}
