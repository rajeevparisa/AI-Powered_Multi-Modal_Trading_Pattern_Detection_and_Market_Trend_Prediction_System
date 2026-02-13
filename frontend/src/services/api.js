const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

/**
 * Analyze trading data by uploading chart image and OHLCV CSV
 * @param {File} chartImage - Chart image file
 * @param {File} ohlcvCsv - OHLCV CSV file
 * @returns {Promise<Object>} Analysis results
 */
export async function analyzeTradingData(chartImage, ohlcvCsv) {
  const formData = new FormData()
  formData.append('chart_image', chartImage)
  formData.append('ohlcv_csv', ohlcvCsv)

  try {
    const response = await fetch(`${API_BASE_URL}/analyze`, {
      method: 'POST',
      body: formData,
    })

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}))
      throw new Error(errorData.detail || `HTTP error! status: ${response.status}`)
    }

    return await response.json()
  } catch (error) {
    // Handle network errors (failed to fetch, connection refused, etc.)
    if (
      error instanceof TypeError || 
      error.message.includes('fetch') || 
      error.message.includes('Failed to fetch') ||
      error.message.includes('NetworkError') ||
      error.message.includes('Network request failed')
    ) {
      throw new Error(
        `Failed to connect to the API server at ${API_BASE_URL}. ` +
        `Please make sure the backend server is running on port 8000. ` +
        `You can start it by running: python run.py`
      )
    }
    // Re-throw other errors
    throw error
  }
}

/**
 * Check API health status
 * @returns {Promise<Object>} Health status
 */
export async function checkHealth() {
  try {
    const response = await fetch(`${API_BASE_URL}/health`)
    
    if (!response.ok) {
      throw new Error(`Health check failed: ${response.status}`)
    }
    
    return await response.json()
  } catch (error) {
    // Handle network errors
    if (
      error instanceof TypeError || 
      error.message.includes('fetch') || 
      error.message.includes('Failed to fetch') ||
      error.message.includes('NetworkError') ||
      error.message.includes('Network request failed')
    ) {
      throw new Error(
        `Failed to connect to the API server at ${API_BASE_URL}. ` +
        `Please make sure the backend server is running.`
      )
    }
    throw error
  }
}

