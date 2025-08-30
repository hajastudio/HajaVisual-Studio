import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import CarouselCanvas from './CarouselCanvas'

const CarouselWorkspace = () => {
  const [idea, setIdea] = useState('')
  const [selectedAgentId, setSelectedAgentId] = useState('')
  const [isGenerating, setIsGenerating] = useState(false)
  const [carouselSlides, setCarouselSlides] = useState([])
  const [generatedBy, setGeneratedBy] = useState('')
  const [currentView, setCurrentView] = useState('editor') // 'editor' or 'canvas'

  // Fetch agents for selection
  const { data: agents } = useQuery({
    queryKey: ['agents'],
    queryFn: async () => {
      const response = await fetch('http://localhost:8000/api/agents')
      if (!response.ok) throw new Error('Failed to fetch agents')
      return response.json()
    }
  })

  // Generate carousel function
  const generateCarousel = async () => {
    if (!idea.trim() || !selectedAgentId) {
      alert('Please enter an idea and select an agent before generating.')
      return
    }

    setIsGenerating(true)
    try {
      const response = await fetch('http://localhost:8000/api/generate/carousel', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          idea: idea.trim(),
          agent_id: parseInt(selectedAgentId)
        })
      })

      if (!response.ok) {
        throw new Error('Failed to generate carousel')
      }

      const carouselData = await response.json()
      setCarouselSlides(carouselData.slides)
      setGeneratedBy(carouselData.agent_name)
      
    } catch (error) {
      console.error('Error generating carousel:', error)
      alert('Failed to generate carousel: ' + error.message)
    } finally {
      setIsGenerating(false)
    }
  }

  // Clear carousel function
  const clearCarousel = () => {
    setCarouselSlides([])
    setGeneratedBy('')
  }

  // Update slide content
  const updateSlide = (index, field, value) => {
    const updatedSlides = [...carouselSlides]
    updatedSlides[index][field] = value
    setCarouselSlides(updatedSlides)
  }

  // Add new slide
  const addSlide = () => {
    setCarouselSlides([...carouselSlides, { title: 'New Slide', content: 'Add your content here...' }])
  }

  // Remove slide
  const removeSlide = (index) => {
    const updatedSlides = carouselSlides.filter((_, i) => i !== index)
    setCarouselSlides(updatedSlides)
  }

  return (
    <div className="min-h-screen bg-gray-50 flex">
      {/* Sidebar */}
      <div className="w-80 bg-white shadow-lg border-r border-gray-200 flex flex-col">
        <div className="p-6 border-b border-gray-200">
          <h2 className="text-xl font-bold text-gray-800">Carousel Generator</h2>
          <p className="text-sm text-gray-600 mt-1">Create engaging social media carousels</p>
        </div>

        <div className="flex-1 p-6 overflow-y-auto">
          {/* Idea Input */}
          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Your Idea
            </label>
            <textarea
              value={idea}
              onChange={(e) => setIdea(e.target.value)}
              placeholder="Describe your carousel idea... (e.g., 'Tips for starting an online business', 'Benefits of morning meditation', etc.)"
              className="w-full h-32 p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 resize-none"
              data-testid="textarea-idea"
            />
            <div className="text-xs text-gray-500 mt-1">
              {idea.length}/500 characters
            </div>
          </div>

          {/* Agent Selection */}
          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              AI Agent
            </label>
            <select
              value={selectedAgentId}
              onChange={(e) => setSelectedAgentId(e.target.value)}
              className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              data-testid="select-agent"
            >
              <option value="">Select an AI Agent</option>
              {agents?.map(agent => (
                <option key={agent.id} value={agent.id}>
                  {agent.name} {agent.specialty && `- ${agent.specialty}`}
                </option>
              ))}
            </select>
          </div>

          {/* Generation Controls */}
          <div className="space-y-3">
            <button
              onClick={generateCarousel}
              disabled={isGenerating || !idea.trim() || !selectedAgentId}
              className="w-full py-3 px-4 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed font-medium"
              data-testid="button-generate-carousel"
            >
              {isGenerating ? '🔄 Generating Carousel...' : '✨ Generate Carousel'}
            </button>

            {carouselSlides.length > 0 && (
              <button
                onClick={clearCarousel}
                className="w-full py-2 px-4 bg-gray-500 text-white rounded-lg hover:bg-gray-600 transition-colors font-medium"
                data-testid="button-clear-carousel"
              >
                🗑️ Clear Carousel
              </button>
            )}

            {carouselSlides.length > 0 && (
              <button
                onClick={addSlide}
                className="w-full py-2 px-4 bg-green-500 text-white rounded-lg hover:bg-green-600 transition-colors font-medium"
                data-testid="button-add-slide"
              >
                ➕ Add Slide
              </button>
            )}
          </div>

          {/* Generation Info */}
          {generatedBy && (
            <div className="mt-6 p-3 bg-blue-50 border border-blue-200 rounded-lg">
              <p className="text-sm text-blue-800">
                <strong>Generated by:</strong> {generatedBy}
              </p>
              <p className="text-xs text-blue-600 mt-1">
                {carouselSlides.length} slides created
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Main Carousel Editor Area */}
      <div className="flex-1 flex flex-col">
        {/* Header with Tabs */}
        <div className="bg-white border-b border-gray-200 px-6 py-4">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h1 className="text-2xl font-bold text-gray-800">Carousel Editor</h1>
              <p className="text-sm text-gray-600">Create and edit your carousel slides</p>
            </div>
            
            {/* View Toggle Tabs */}
            <div className="flex bg-gray-100 rounded-lg p-1">
              <button
                onClick={() => setCurrentView('editor')}
                className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                  currentView === 'editor' 
                    ? 'bg-white text-blue-600 shadow-sm' 
                    : 'text-gray-600 hover:text-gray-800'
                }`}
                data-testid="tab-text-editor"
              >
                📝 Text Editor
              </button>
              <button
                onClick={() => setCurrentView('canvas')}
                className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                  currentView === 'canvas' 
                    ? 'bg-white text-blue-600 shadow-sm' 
                    : 'text-gray-600 hover:text-gray-800'
                }`}
                data-testid="tab-visual-canvas"
              >
                🎨 Visual Canvas
              </button>
            </div>
          </div>
        </div>

        {/* Content Area */}
        <div className="flex-1 overflow-y-auto">
          {/* Text Editor View */}
          {currentView === 'editor' && (
            <div className="p-6">
              {carouselSlides.length === 0 ? (
                // Empty State
                <div className="flex items-center justify-center h-full text-center min-h-96">
                  <div className="max-w-md">
                    <div className="text-6xl mb-4">📱</div>
                    <h3 className="text-xl font-semibold text-gray-700 mb-2">
                      No Carousel Created Yet
                    </h3>
                    <p className="text-gray-500 mb-6">
                      Enter your idea in the sidebar and select an AI agent to generate your first carousel.
                    </p>
                    <div className="text-sm text-gray-400">
                      Tip: Try ideas like "5 tips for productivity" or "Benefits of exercise"
                    </div>
                  </div>
                </div>
              ) : (
                // Carousel Slides
                <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6">
                  {carouselSlides.map((slide, index) => (
                    <div
                      key={index}
                      className="bg-white rounded-lg shadow-md border border-gray-200 overflow-hidden"
                    >
                      {/* Slide Header */}
                      <div className="px-4 py-3 bg-gray-50 border-b border-gray-200 flex items-center justify-between">
                        <span className="text-sm font-medium text-gray-700">
                          Slide {index + 1}
                        </span>
                        <button
                          onClick={() => removeSlide(index)}
                          className="text-red-500 hover:text-red-700 text-sm"
                          data-testid={`button-remove-slide-${index}`}
                        >
                          ✕
                        </button>
                      </div>

                      {/* Slide Content */}
                      <div className="p-4">
                        {/* Title Input */}
                        <div className="mb-4">
                          <label className="block text-xs font-medium text-gray-700 mb-1">
                            Title
                          </label>
                          <input
                            type="text"
                            value={slide.title}
                            onChange={(e) => updateSlide(index, 'title', e.target.value)}
                            className="w-full p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm"
                            data-testid={`input-slide-title-${index}`}
                          />
                        </div>

                        {/* Content Input */}
                        <div>
                          <label className="block text-xs font-medium text-gray-700 mb-1">
                            Content
                          </label>
                          <textarea
                            value={slide.content}
                            onChange={(e) => updateSlide(index, 'content', e.target.value)}
                            className="w-full p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm resize-none"
                            rows={4}
                            data-testid={`textarea-slide-content-${index}`}
                          />
                        </div>

                        {/* Character Count */}
                        <div className="text-xs text-gray-500 mt-2 text-right">
                          {slide.content.length} characters
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Visual Canvas View */}
          {currentView === 'canvas' && (
            <div className="p-6">
              <CarouselCanvas 
                carouselSlides={carouselSlides} 
                onSlidesUpdate={setCarouselSlides}
              />
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default CarouselWorkspace