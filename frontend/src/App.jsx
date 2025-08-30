import { useState, useEffect } from 'react'
import { ChakraProvider, defaultSystem } from '@chakra-ui/react'
import Header from './components/Header'
import ProjectGallery from './components/ProjectGallery'

function App() {
  return (
    <ChakraProvider value={defaultSystem}>
      <Header />
      <ProjectGallery />
    </ChakraProvider>
  )
}

export default App