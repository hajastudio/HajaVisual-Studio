import { useState, useEffect } from 'react'
import { ChakraProvider, defaultSystem } from '@chakra-ui/react'
import Header from './components/Header'
import ProjectGallery from './components/ProjectGallery'
import AgentSelector from './components/AgentSelector'

function App() {
  return (
    <ChakraProvider value={defaultSystem}>
      <Header />
      <div className="max-w-7xl mx-auto">
        <AgentSelector />
        <hr className="my-8 border-gray-200" />
        <ProjectGallery />
      </div>
    </ChakraProvider>
  )
}

export default App