import { useEffect, useState } from 'react'
import './Landing.css'

const FULL_TEXT = 'AI Trading Prediction \nSystem'

function Landing({ onGetStarted }) {
  const [displayedText, setDisplayedText] = useState('')
  const [isReversing, setIsReversing] = useState(false)

  useEffect(() => {
    const script = document.createElement('script')
    script.type = 'module'
    script.src = 'https://unpkg.com/@splinetool/viewer@1.12.46/build/spline-viewer.js'
    document.body.appendChild(script)
    return () => {
      document.body.removeChild(script)
    }
  }, [])

  useEffect(() => {
    if (displayedText.length === FULL_TEXT.length && !isReversing) {
      const startReverse = setTimeout(() => setIsReversing(true), 1500)
      return () => clearTimeout(startReverse)
    }
    if (displayedText.length === 0 && isReversing) {
      setIsReversing(false)
      return
    }
    if (isReversing) {
      const next = setTimeout(() => {
        setDisplayedText(FULL_TEXT.slice(0, displayedText.length - 1))
      }, 90)
      return () => clearTimeout(next)
    }
    const next = setTimeout(() => {
      setDisplayedText(FULL_TEXT.slice(0, displayedText.length + 1))
    }, 90)
    return () => clearTimeout(next)
  }, [displayedText, isReversing])

  return (
    <section className="landing" aria-label="Landing page">
      <spline-viewer
        url="https://prod.spline.design/OIAJaKyHvU0Dmrq4/scene.splinecode"
        aria-label="3D scene"
      />
      <div className="landing-hero">
        <h1 className="landing-title" aria-live="polite" aria-label={FULL_TEXT.replace(/\n/g, ' ')}>
          {displayedText.split('\n').map((part, i) => (
            <span key={i} className="landing-title-line">
              {part}
            </span>
          ))}
        </h1>
        {onGetStarted && (
          <button
            type="button"
            className="landing-continue"
            onClick={onGetStarted}
            aria-label="Get started"
          >
            Get started
          </button>
        )}
      </div>
    </section>
  )
}

export default Landing
