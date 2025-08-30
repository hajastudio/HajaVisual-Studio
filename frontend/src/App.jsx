import { useState, useEffect } from 'react'

function App() {
  const [message, setMessage] = useState('Carregando...')

  useEffect(() => {
    fetch('/api/health')
      .then(res => res.json())
      .then(data => {
        setMessage(`API funcionando: ${data.status}`)
      })
      .catch(err => {
        setMessage(`Erro na API: ${err.message}`)
      })
  }, [])

  return (
    <div style={{padding: '20px', fontFamily: 'Arial', textAlign: 'center'}}>
      <h1>Sistema de Gestão Criativa</h1>
      <p>{message}</p>
      <div style={{marginTop: '20px'}}>
        <button onClick={() => window.location.reload()}>
          Recarregar
        </button>
      </div>
    </div>
  )
}

export default App