
// API utility to handle different environments
export const getApiBaseUrl = () => {
  if (typeof window === 'undefined') {
    return 'http://localhost:8000'
  }
  
  if (window.location.hostname === 'localhost') {
    return 'http://localhost:8000'
  }
  
  // For Replit environment
  const hostname = window.location.hostname
  const protocol = window.location.protocol
  
  // Replace frontend port with backend port
  const backendHostname = hostname.replace('5173', '8000')
  
  return `${protocol}//${backendHostname}`
}

export const apiCall = async (endpoint, options = {}) => {
  const baseUrl = getApiBaseUrl()
  const url = `${baseUrl}${endpoint}`
  
  const defaultOptions = {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers
    }
  }
  
  const finalOptions = { ...defaultOptions, ...options }
  
  try {
    const response = await fetch(url, finalOptions)
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }
    
    return await response.json()
  } catch (error) {
    console.error(`API call failed for ${endpoint}:`, error)
    throw error
  }
}
