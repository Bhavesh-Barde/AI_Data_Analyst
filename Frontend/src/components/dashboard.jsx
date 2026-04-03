import { useState } from 'react'
import ChartCard from './ChartCard'
import QAPanel from './QAPanel'
import { downloadCleanUrl } from '../api'
import './Dashboard.css'

export default function Dashboard({ result, file, onReset }) {
  const [activeTab, setActiveTab] = useState('insights')

  async function handleDownload() {
    const form = new FormData()
    form.append('file', file)
    const res = await fetch(downloadCleanUrl(), { method: 'POST', body: form })
    const blob = await res.blob()
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `cleaned_${file.name}`
    a.click()
    URL.revokeObjectURL(url)
  }

  const tabs = ['insights', 'charts', 'data', 'ask']

  return (
    <div className="dashboard fade-up">
      {/* Top summary bar */}
      <div className="summary-bar fade-up">
        <div className="summary-stats">
          <div className="stat">
            <span className="stat-val">{result.rows.toLocaleString()}</span>
            <span className="stat-label">rows</span>
          </div>
          <div className="stat-divider" />
          <div className="stat">
            <span className="stat-val">{result.columns.length}</span>
            <span className="stat-label">columns</span>
          </div>
          <div className="stat-divider" />
          <div className="stat">
            <span className="stat-val">{result.insights?.length || 0}</span>
            <span className="stat-label">insights</span>
          </div>
          <div className="stat-divider" />
          <div className="stat">
            <span className="stat-val">{result.charts?.length || 0}</span>
            <span className="stat-label">charts</span>
          </div>
          <div className="stat-divider" />
          <div className={`engine-badge ${result.engine?.includes('ollama') ? 'ollama' : 'rule'}`}>
            {result.engine?.includes('ollama') ? '🦙 Ollama' : '⚙ Rule-based'}
          </div>
        </div>
        <div className="summary-actions">
          <button className="btn-dl" onClick={handleDownload}>↓ Clean CSV</button>
          <button className="btn-ghost" onClick={onReset}>← New file</button>
        </div>
      </div>

      {/* Tabs */}
      <div className="tabs fade-up-1">
        {tabs.map(t => (
          <button
            key={t}
            className={`tab ${activeTab === t ? 'active' : ''}`}
            onClick={() => setActiveTab(t)}
          >
            {t === 'insights' && '◈ '}
            {t === 'charts'   && '▦ '}
            {t === 'data'     && '≡ '}
            {t === 'ask'      && '◎ '}
            {t.charAt(0).toUpperCase() + t.slice(1)}
          </button>
        ))}
      </div>

      {/* Tab content */}
      <div className="tab-content fade-up-2">

        {activeTab === 'insights' && (
          <div className="insights-grid">
            {/* Answer card if question was asked */}
            {result.answer && (
              <div className="answer-card">
                <div className="card-label">Answer</div>
                <div className="answer-text">{result.answer}</div>
              </div>
            )}

            {/* Insights */}
            <div className="card-section">
              <div className="section-title">
                <span className="dot dot-accent" /> Key insights
              </div>
              <div className="insight-list">
                {result.insights?.length ? result.insights.map((ins, i) => (
                  <div className="insight-item" key={i}>
                    <span className="insight-num mono">{String(i + 1).padStart(2, '0')}</span>
                    <p>{ins}</p>
                  </div>
                )) : <p className="empty">No insights generated.</p>}
              </div>
            </div>

            {/* Anomalies */}
            {result.anomalies?.length > 0 && (
              <div className="card-section">
                <div className="section-title">
                  <span className="dot dot-red" /> Anomalies detected
                </div>
                <div className="anomaly-list">
                  {result.anomalies.map((a, i) => (
                    <div className="anomaly-item" key={i}>
                      <span className="warn-icon">⚠</span>
                      <p>{a}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Clean actions */}
            {result.clean_actions?.length > 0 && (
              <div className="card-section">
                <div className="section-title">
                  <span className="dot dot-teal" /> Cleaning applied
                </div>
                <div className="clean-list">
                  {result.clean_actions.map((a, i) => (
                    <div className="clean-item" key={i}>
                      <span className="check mono">✓</span> {a}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === 'charts' && (
          <div className="charts-grid">
            {result.charts?.length ? result.charts.map((chart, i) => (
              <ChartCard key={i} chart={chart} />
            )) : <p className="empty">No charts generated.</p>}
          </div>
        )}

        {activeTab === 'data' && (
          <div className="data-tab">
            <div className="table-wrap">
              <table className="preview-table">
                <thead>
                  <tr>{result.columns.map(c => <th key={c}>{c}</th>)}</tr>
                </thead>
                <tbody>
                  {/* We only have the first 8 rows from the upload preview — re-show them */}
                  <tr>
                    <td colSpan={result.columns.length} className="data-note">
                      Showing column names. Upload again with "Download Clean CSV" to get full cleaned data.
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
            <div className="col-details">
              {result.columns.map(col => (
                <div className="col-detail-item" key={col}>
                  <span className="col-name mono">{col}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {activeTab === 'ask' && (
          <QAPanel file={file} />
        )}

      </div>
    </div>
  )
}