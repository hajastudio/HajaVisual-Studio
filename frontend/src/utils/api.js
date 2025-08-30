
<old_str>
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
</old_str>
<new_str>
// API utility to handle different environments
export const getApiBaseUrl = () => {
  if (typeof window === 'undefined') {
    return 'http://localhost:8000'
  }
  
  if (window.location.hostname === 'localhost') {
    return 'http://localhost:8000'
  }
  
  // For Replit environment - get the base hostname and use port 8000
  const hostname = window.location.hostname
  const protocol = window.location.protocol
  
  // Extract the base replit hostname (remove port info)
  const baseHostname = hostname.split('-')[0] + '-' + hostname.split('-')[1] + '-' + hostname.split('-')[2] + '-00-1hufwwrykkxx0.riker.replit.dev'
  const backendHostname = baseHostname.replace('.replit.dev', '-8000.replit.dev')
  
  return `${protocol}//${backendHostname}`
}
</new_str>
