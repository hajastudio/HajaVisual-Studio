import { useState, useEffect } from 'react'
import { ChakraProvider, defaultSystem } from '@chakra-ui/react'
import Header from './components/Header'
import ProjectGallery from './components/ProjectGallery'
import AgentSelector from './components/AgentSelector'
import StoryboardCanvas from './components/StoryboardCanvas'
import CarouselWorkspace from './components/CarouselWorkspace'

function App() {
  return (
    <ChakraProvider value={defaultSystem}>
      <Header />
      <div className="max-w-7xl mx-auto">
        <CarouselWorkspace />
        <hr className="my-8 border-gray-200" />
        <StoryboardCanvas />
        <hr className="my-8 border-gray-200" />
        <AgentSelector />
        <hr className="my-8 border-gray-200" />
        <ProjectGallery />
      </div>
    </ChakraProvider>
  )
}

export default App