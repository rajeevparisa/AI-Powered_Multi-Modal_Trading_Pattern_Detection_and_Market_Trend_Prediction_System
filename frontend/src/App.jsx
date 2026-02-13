import { useState } from 'react'
import FileUpload from './components/FileUpload'
import ResultsDisplay from './components/ResultsDisplay'
import Landing from './components/Landing'
import MainView from './components/MainView'
import { analyzeTradingData } from './services/api'
import './App.css'

function App() {
  const [loading, setLoading] = useState(false)
  const [results, setResults] = useState(null)
  const [error, setError] = useState(null)
  const [showLanding, setShowLanding] = useState(true)

  const handleAnalyze = async (chartImage, ohlcvCsv) => {
    setLoading(true)
    setError(null)
    setResults(null)

    try {
      const data = await analyzeTradingData(chartImage, ohlcvCsv)
      setResults(data)
    } catch (err) {
      setError(err.message || 'An error occurred during analysis')
      console.error('Analysis error:', err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app">
      {showLanding ? (
        <Landing onGetStarted={() => setShowLanding(false)} />
      ) : (
        <MainView>
          <header className="app-header">
            <h1>AI Trading Decision Engine</h1>
            <p>Upload a chart image and OHLCV data to get AI-powered trading insights</p>
          </header>

          <main className="app-main" aria-busy={loading ? 'true' : 'false'}>
            <FileUpload onAnalyze={handleAnalyze} loading={loading} />
            
            {error && (
              <div className="error-message" role="alert" aria-live="polite">
                <strong>Something went wrong.</strong> {error}
              </div>
            )}

            {results && <ResultsDisplay results={results} />}
          </main>
        </MainView>
      )}
    </div>
  )
}

export default App

