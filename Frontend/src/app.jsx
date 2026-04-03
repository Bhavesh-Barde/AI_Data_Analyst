import { useState } from 'react'
import Uploader from './components/Uploader'
import Dashboard from './components/Dashboard'
import './App.css'

export default function App() {
  const [file, setFile]       = useState(null)
  const [preview, setPreview] = useState(null)
  const [result, setResult]   = useState(null)

  function handleReset() {
    setFile(null)
    setPreview(null)
    setResult(null)
  }

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-inner">
          <div className="logo">
            <span className="logo-icon">◈</span>
            <span className="logo-text">DataMind</span>
            <span className="logo-tag">AI Analyst</span>
          </div>
          {file && (
            <button className="btn-ghost" onClick={handleReset}>
              ← New file
            </button>
          )}
        </div>
      </header>

      <main className="app-main">
        {!result ? (
          <Uploader
            file={file} setFile={setFile}
            preview={preview} setPreview={setPreview}
            setResult={setResult}
          />
        ) : (
          <Dashboard result={result} file={file} onReset={handleReset} />
        )}
      </main>
    </div>
  )
}
