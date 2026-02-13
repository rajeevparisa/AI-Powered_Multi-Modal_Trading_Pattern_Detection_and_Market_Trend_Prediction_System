import { useState, useRef } from 'react'
import './FileUpload.css'

function FileUpload({ onAnalyze, loading }) {
  const [chartImage, setChartImage] = useState(null)
  const [ohlcvCsv, setOhlcvCsv] = useState(null)
  const [imagePreview, setImagePreview] = useState(null)
  const chartInputRef = useRef(null)
  const csvInputRef = useRef(null)

  const handleChartImageChange = (e) => {
    const file = e.target.files[0]
    if (file) {
      setChartImage(file)
      // Create preview
      const reader = new FileReader()
      reader.onloadend = () => {
        setImagePreview(reader.result)
      }
      reader.readAsDataURL(file)
    }
  }

  const handleCsvChange = (e) => {
    const file = e.target.files[0]
    if (file) {
      setOhlcvCsv(file)
    }
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    if (chartImage && ohlcvCsv) {
      onAnalyze(chartImage, ohlcvCsv)
    }
  }

  const handleReset = () => {
    setChartImage(null)
    setOhlcvCsv(null)
    setImagePreview(null)
    if (chartInputRef.current) chartInputRef.current.value = ''
    if (csvInputRef.current) csvInputRef.current.value = ''
  }

  const isReady = chartImage && ohlcvCsv

  return (
    <section className="file-upload-container" aria-label="Upload inputs">
      <form onSubmit={handleSubmit} className="upload-form">
        <div className="upload-section">
          <div className="section-header">
            <h3>Chart image</h3>
            <p className="section-subtitle" id="chart-help">
              Upload a screenshot of your chart (PNG/JPG). Clear, high-contrast images work best.
            </p>
          </div>
          <div className="file-input-wrapper">
            <input
              ref={chartInputRef}
              type="file"
              accept="image/*"
              onChange={handleChartImageChange}
              disabled={loading}
              className="file-input"
              id="chart-image-input"
              aria-describedby="chart-help"
            />
            <label
              htmlFor="chart-image-input"
              className="file-label"
              aria-disabled={loading ? 'true' : 'false'}
            >
              <span className="file-label-title">
                {chartImage ? 'Chart selected' : 'Choose chart image'}
              </span>
              <span className="file-label-meta">
                {chartImage ? chartImage.name : 'Click to browse • PNG, JPG, GIF'}
              </span>
            </label>
          </div>
          {imagePreview && (
            <div className="image-preview">
              <img src={imagePreview} alt="Chart preview" />
            </div>
          )}
        </div>

        <div className="upload-section">
          <div className="section-header">
            <h3>OHLCV CSV data</h3>
            <p className="section-subtitle" id="csv-help">
              CSV must include columns: open, high, low, close, volume.
            </p>
          </div>
          <div className="file-input-wrapper">
            <input
              ref={csvInputRef}
              type="file"
              accept=".csv"
              onChange={handleCsvChange}
              disabled={loading}
              className="file-input"
              id="csv-input"
              aria-describedby="csv-help"
            />
            <label
              htmlFor="csv-input"
              className="file-label"
              aria-disabled={loading ? 'true' : 'false'}
            >
              <span className="file-label-title">
                {ohlcvCsv ? 'CSV selected' : 'Choose CSV file'}
              </span>
              <span className="file-label-meta">
                {ohlcvCsv ? ohlcvCsv.name : 'Click to browse • .csv'}
              </span>
            </label>
          </div>
          {ohlcvCsv && (
            <div className="file-info">
              <span>✓ {ohlcvCsv.name}</span>
              <span className="file-size">({(ohlcvCsv.size / 1024).toFixed(2)} KB)</span>
            </div>
          )}
        </div>

        <div className="form-actions">
          <button
            type="button"
            onClick={handleReset}
            disabled={loading}
            className="btn btn-secondary"
          >
            Reset
          </button>
          <button
            type="submit"
            disabled={!isReady || loading}
            className="btn btn-primary"
          >
            {loading ? 'Analyzing...' : 'Analyze Trading Data'}
          </button>
        </div>

        {!isReady && !loading && (
          <p className="helper-text" role="status" aria-live="polite">
            Upload both files to enable analysis.
          </p>
        )}
      </form>
    </section>
  )
}

export default FileUpload

