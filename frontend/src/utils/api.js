// API utility to handle different environments
export const getApiBaseUrl = () => {
  if (typeof window === 'undefined') {
    return 'http://localhost:8000'
  }
  
  if (window.location.hostname === 'localhost') {
    return 'http://localhost:8000'
  }
  
  // For Replit environment - same domain, just different endpoint
  const protocol = window.location.protocol
  const hostname = window.location.hostname
  
  return `${protocol}//${hostname}`
}

// Default fetch wrapper
export const apiRequest = async (endpoint, options = {}) => {
  const baseUrl = getApiBaseUrl()
  const url = endpoint.startsWith('/') ? `${baseUrl}${endpoint}` : `${baseUrl}/${endpoint}`
  
  const config = {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
    ...options,
  }
  
  if (config.body && typeof config.body === 'object') {
    config.body = JSON.stringify(config.body)
  }
  
  const response = await fetch(url, config)
  
  if (!response.ok) {
    throw new Error(`API Error: ${response.status}`)
  }
  
  return response.json()
}