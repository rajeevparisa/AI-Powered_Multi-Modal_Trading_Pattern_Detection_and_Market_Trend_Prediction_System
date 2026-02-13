import './ResultsDisplay.css'

function ResultsDisplay({ results }) {
  const { patterns, market_structure, prediction, decision } = results

  const getDecisionColor = (decision) => {
    const upper = decision?.toUpperCase()
    if (upper === 'BUY') return '#4caf50'
    if (upper === 'SELL') return '#f44336'
    return '#ff9800'
  }

  const getConfidenceColor = (confidence) => {
    if (confidence >= 0.7) return '#4caf50'
    if (confidence >= 0.5) return '#ff9800'
    return '#f44336'
  }

  return (
    <div className="results-container">
      <h2 className="results-title">📊 Analysis Results</h2>

      {/* Final Decision */}
      {decision && (
        <div className="result-card decision-card" style={{ borderLeft: `5px solid ${getDecisionColor(decision.decision)}` }}>
          <h3>🎯 Final Decision</h3>
          <div className="decision-content">
            <div className="decision-badge" style={{ background: getDecisionColor(decision.decision) }}>
              {decision.decision || 'WAIT'}
            </div>
            <div className="confidence-meter">
              <span>Confidence: </span>
              <span style={{ color: getConfidenceColor(decision.confidence) }}>
                {(decision.confidence * 100).toFixed(1)}%
              </span>
            </div>
          </div>
          {decision.reasons && decision.reasons.length > 0 && (
            <div className="reasons-list">
              <strong>Reasons:</strong>
              <ul>
                {decision.reasons.map((reason, idx) => (
                  <li key={idx}>{reason}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {/* Prediction */}
      {prediction && (
        <div className="result-card">
          <h3>🔮 Price Prediction</h3>
          <div className="prediction-content">
            <div className="signal-badge" style={{ background: getDecisionColor(prediction.signal) }}>
              {prediction.signal}
            </div>
            <div className="confidence-meter">
              <span>Confidence: </span>
              <span style={{ color: getConfidenceColor(prediction.confidence) }}>
                {(prediction.confidence * 100).toFixed(1)}%
              </span>
            </div>
            {prediction.probabilities && (
              <div className="probabilities">
                <h4>Probabilities:</h4>
                <div className="prob-bars">
                  {Object.entries(prediction.probabilities).map(([key, value]) => (
                    <div key={key} className="prob-item">
                      <div className="prob-label">{key}</div>
                      <div className="prob-bar-wrapper">
                        <div
                          className="prob-bar"
                          style={{
                            width: `${value * 100}%`,
                            background: getDecisionColor(key)
                          }}
                        />
                        <span className="prob-value">{(value * 100).toFixed(1)}%</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Patterns (YOLO) */}
      {patterns && patterns.length > 0 && (
        <div className="result-card">
          <h3>🔍 Detected Patterns</h3>
          <div className="patterns-grid">
            {patterns.map((pattern, idx) => (
              <div key={idx} className="pattern-item">
                <div className="pattern-name">{pattern.class || pattern.name || 'Pattern'}</div>
                {pattern.confidence && (
                  <div className="pattern-confidence">
                    Confidence: {(pattern.confidence * 100).toFixed(1)}%
                  </div>
                )}
                {pattern.bbox && (
                  <div className="pattern-bbox">
                    Position: ({pattern.bbox.x?.toFixed(0)}, {pattern.bbox.y?.toFixed(0)})
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Market Structure */}
      {market_structure && (
        <div className="result-card">
          <h3>📈 Market Structure</h3>
          <div className="market-structure-grid">
            {market_structure.fvg && market_structure.fvg.length > 0 && (
              <div className="structure-section">
                <h4>Fair Value Gaps (FVG)</h4>
                <div className="structure-count">{market_structure.fvg.length} detected</div>
                {market_structure.fvg.slice(0, 5).map((fvg, idx) => (
                  <div key={idx} className="structure-item">
                    {fvg.price && <span>Price: {fvg.price.toFixed(2)}</span>}
                    {fvg.time && <span>Time: {fvg.time}</span>}
                  </div>
                ))}
              </div>
            )}

            {market_structure.order_blocks && market_structure.order_blocks.length > 0 && (
              <div className="structure-section">
                <h4>Order Blocks</h4>
                <div className="structure-count">{market_structure.order_blocks.length} detected</div>
                {market_structure.order_blocks.slice(0, 5).map((block, idx) => (
                  <div key={idx} className="structure-item">
                    {block.price && <span>Price: {block.price.toFixed(2)}</span>}
                    {block.type && <span>Type: {block.type}</span>}
                  </div>
                ))}
              </div>
            )}

            {market_structure.equal_highs && market_structure.equal_highs.length > 0 && (
              <div className="structure-section">
                <h4>Equal Highs</h4>
                <div className="structure-count">{market_structure.equal_highs.length} detected</div>
              </div>
            )}

            {market_structure.equal_lows && market_structure.equal_lows.length > 0 && (
              <div className="structure-section">
                <h4>Equal Lows</h4>
                <div className="structure-count">{market_structure.equal_lows.length} detected</div>
              </div>
            )}

            {(!market_structure.fvg || market_structure.fvg.length === 0) &&
             (!market_structure.order_blocks || market_structure.order_blocks.length === 0) &&
             (!market_structure.equal_highs || market_structure.equal_highs.length === 0) &&
             (!market_structure.equal_lows || market_structure.equal_lows.length === 0) && (
              <div className="no-structure">No market structure patterns detected</div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

export default ResultsDisplay

