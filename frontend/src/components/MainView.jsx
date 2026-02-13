import { useEffect } from 'react'
import './MainView.css'

function MainView({ children }) {
  useEffect(() => {
    const script = document.createElement('script')
    script.type = 'module'
    script.src = 'https://unpkg.com/@splinetool/viewer@1.12.46/build/spline-viewer.js'
    document.body.appendChild(script)
    return () => {
      document.body.removeChild(script)
    }
  }, [])

  const splineUrl = 'https://prod.spline.design/c3QF0hSQ1QPPll59/scene.splinecode'

  return (
    <section className="main-view" aria-label="Main content">
      <div className="main-view-split">
        <div className="main-view-half">
          <spline-viewer
            url={splineUrl}
            aria-label="3D scene left"
            className="main-view-spline"
          />
        </div>
        <div className="main-view-half">
          <spline-viewer
            url={splineUrl}
            aria-label="3D scene right"
            className="main-view-spline"
          />
        </div>
      </div>
      <div className="main-view-content">
        {children}
      </div>
    </section>
  )
}

export default MainView
