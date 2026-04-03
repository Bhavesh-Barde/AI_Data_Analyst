import {
  BarChart, Bar, LineChart, Line, ScatterChart, Scatter,
  PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, Legend
} from 'recharts'
import './ChartCard.css'

const COLORS = ['#7c6fff', '#2dd4bf', '#fbbf24', '#f87171', '#4ade80', '#a78bfa', '#fb923c', '#38bdf8']

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null
  return (
    <div className="chart-tooltip">
      {label && <div className="tt-label">{label}</div>}
      {payload.map((p, i) => (
        <div key={i} className="tt-row">
          <span style={{ color: p.color || COLORS[0] }}>{p.name}:</span>
          <span className="tt-val">
            {typeof p.value === 'number' ? p.value.toLocaleString(undefined, { maximumFractionDigits: 2 }) : p.value}
          </span>
        </div>
      ))}
    </div>
  )
}

export default function ChartCard({ chart }) {
  if (!chart || chart.error) {
    return (
      <div className="chart-card chart-error">
        <p>Could not render chart{chart?.error ? `: ${chart.error}` : '.'}</p>
      </div>
    )
  }

  const { type, labels, datasets, title } = chart

  // Recharts needs data as array of objects
  const buildData = () => {
    if (type === 'scatter') {
      return datasets[0]?.data || []
    }
    return labels.map((label, i) => {
      const obj = { label }
      datasets.forEach(ds => { obj[ds.label] = ds.data[i] })
      return obj
    })
  }

  const data = buildData()

  return (
    <div className="chart-card">
      <div className="chart-title">{title}</div>
      <div className="chart-type-badge">{type}</div>
      <ResponsiveContainer width="100%" height={220}>
        {type === 'bar' ? (
          <BarChart data={data} margin={{ top: 4, right: 12, left: 0, bottom: 32 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#2a2a35" vertical={false} />
            <XAxis dataKey="label" tick={{ fill: '#9090a8', fontSize: 11, fontFamily: 'DM Mono' }}
              angle={-30} textAnchor="end" interval={0} />
            <YAxis tick={{ fill: '#9090a8', fontSize: 11 }} tickFormatter={v => v >= 1000 ? `${(v/1000).toFixed(1)}k` : v} />
            <Tooltip content={<CustomTooltip />} />
            {datasets.map((ds, i) => (
              <Bar key={ds.label} dataKey={ds.label} fill={COLORS[i % COLORS.length]}
                radius={[3, 3, 0, 0]} />
            ))}
          </BarChart>
        ) : type === 'line' ? (
          <LineChart data={data} margin={{ top: 4, right: 12, left: 0, bottom: 32 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#2a2a35" vertical={false} />
            <XAxis dataKey="label" tick={{ fill: '#9090a8', fontSize: 11, fontFamily: 'DM Mono' }}
              angle={-30} textAnchor="end" interval={0} />
            <YAxis tick={{ fill: '#9090a8', fontSize: 11 }} tickFormatter={v => v >= 1000 ? `${(v/1000).toFixed(1)}k` : v} />
            <Tooltip content={<CustomTooltip />} />
            {datasets.map((ds, i) => (
              <Line key={ds.label} type="monotone" dataKey={ds.label}
                stroke={COLORS[i % COLORS.length]} strokeWidth={2}
                dot={{ r: 3, fill: COLORS[i % COLORS.length] }} />
            ))}
          </LineChart>
        ) : type === 'scatter' ? (
          <ScatterChart margin={{ top: 4, right: 12, left: 0, bottom: 4 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#2a2a35" />
            <XAxis dataKey="x" type="number" tick={{ fill: '#9090a8', fontSize: 11 }} name={datasets[0]?.label?.split(' vs ')[0]} />
            <YAxis dataKey="y" type="number" tick={{ fill: '#9090a8', fontSize: 11 }} name={datasets[0]?.label?.split(' vs ')[1]} />
            <Tooltip cursor={{ strokeDasharray: '3 3' }} content={<CustomTooltip />} />
            <Scatter data={data} fill={COLORS[0]} opacity={0.75} />
          </ScatterChart>
        ) : type === 'pie' ? (
          <PieChart>
            <Pie data={data.map((d, i) => ({ name: d.label, value: datasets[0]?.data[i] }))}
              dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={85}
              paddingAngle={2}>
              {data.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
            </Pie>
            <Tooltip content={<CustomTooltip />} />
            <Legend wrapperStyle={{ fontSize: 11, color: '#9090a8' }} />
          </PieChart>
        ) : <div />}
      </ResponsiveContainer>
    </div>
  )
}
