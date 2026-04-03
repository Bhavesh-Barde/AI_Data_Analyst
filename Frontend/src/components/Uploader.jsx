import { useState, useRef, useCallback } from 'react'
import { uploadFile, analyzeFile } from '../api'
import './Uploader.css'

export default function Uploader({ file, setFile, preview, setPreview, setResult }) {
  const [dragging, setDragging]   = useState(false)
  const [loading, setLoading]     = useState(false)
  const [question, setQuestion]   = useState('')
  const [error, setError]         = useState('')
  const [stage, setStage]         = useState('') // 'uploading' | 'analyzing'
  const inputRef = useRef()

  const handleFiles = useCallback(async (files) => {
    const f = files[0]
    if (!f) return
    if (!f.name.match(/\.(csv|xlsx|xls)$/i)) {
      setError('Please upload a CSV or Excel file.')
      return
    }
    setError('')
    setFile(f)
    setLoading(true)
    setStage('uploading')
    try {
      const data = await uploadFile(f)
      setPreview(data)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
      setStage('')
    }
  }, [setFile, setPreview])

  const onDrop = useCallback((e) => {
    e.preventDefault()
    setDragging(false)
    handleFiles(e.dataTransfer.files)
  }, [handleFiles])

  async function handleAnalyze() {
    if (!file) return
    setLoading(true)
    setStage('analyzing')
    setError('')
    try {
      const data = await analyzeFile(file, question)
      setResult(data)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
      setStage('')
    }
  }

  return (
    <div className="uploader fade-up">
      {!preview ? (
        <div className="upload-hero">
          <div className="hero-text">
            <h1>Drop your data.<br /><span className="accent">Get insights.</span></h1>
            <p>Upload a CSV or Excel file. No API key. No cloud. 100% local.</p>
          </div>

          <div
            className={`drop-zone ${dragging ? 'dragging' : ''}`}
            onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
            onDragLeave={() => setDragging(false)}
            onDrop={onDrop}
            onClick={() => inputRef.current.click()}
          >
            <input ref={inputRef} type="file" accept=".csv,.xlsx,.xls" hidden
              onChange={(e) => handleFiles(e.target.files)} />
            <div className="drop-icon">⬡</div>
            <div className="drop-title">
              {loading ? `${stage === 'uploading' ? 'Reading file…' : 'Analyzing…'}` : 'Drop file here or click to browse'}
            </div>
            <div className="drop-sub">CSV · XLSX · XLS</div>
            {loading && <div className="spinner" />}
          </div>

          <div className="demo-hint">
            <span className="mono">→</span> Try with{' '}
            <code>test_data.csv</code> in the backend folder
          </div>

          {error && <div className="error-box">{error}</div>}
        </div>
      ) : (
        <div className="preview-section fade-up">
          <div className="preview-header">
            <div>
              <div className="file-badge">
                <span className="mono">📄</span> {file.name}
              </div>
              <div className="file-meta">
                {preview.rows.toLocaleString()} rows · {preview.columns.length} columns
              </div>
            </div>
            <button className="btn-ghost-sm" onClick={() => { setFile(null); setPreview(null) }}>
              Change file
            </button>
          </div>

          <div className="col-pills">
            {preview.columns.map(col => (
              <span key={col} className={`pill pill-${preview.type_labels?.[col] || 'categorical'}`}>
                {col}
              </span>
            ))}
          </div>

          <div className="table-wrap">
            <table className="preview-table">
              <thead>
                <tr>{preview.columns.map(c => <th key={c}>{c}</th>)}</tr>
              </thead>
              <tbody>
                {preview.preview.map((row, i) => (
                  <tr key={i}>
                    {preview.columns.map(c => (
                      <td key={c}>{row[c] == null ? <span className="null-val">null</span> : String(row[c])}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="question-row">
            <input
              className="question-input"
              placeholder='Ask something: "Which region has highest revenue?" or leave blank for auto-insights'
              value={question}
              onChange={e => setQuestion(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && handleAnalyze()}
            />
            <button
              className="btn-analyze"
              onClick={handleAnalyze}
              disabled={loading}
            >
              {loading ? (
                <><span className="spinner-sm" /> {stage === 'analyzing' ? 'Analyzing…' : 'Working…'}</>
              ) : (
                '⚡ Analyze'
              )}
            </button>
          </div>

          {error && <div className="error-box">{error}</div>}
        </div>
      )}
    </div>
  )
}
