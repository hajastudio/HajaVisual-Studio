import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import CarouselCanvas from './CarouselCanvas'

const CarouselWorkspace = () => {
  const [idea, setIdea] = useState('')
  const [selectedAgentId, setSelectedAgentId] = useState('')
  const [isGenerating, setIsGenerating] = useState(false)
  const [carouselSlides, setCarouselSlides] = useState([])
  const [generatedBy, setGeneratedBy] = useState('')
  const [currentView, setCurrentView] = useState('editor') // 'editor' or 'canvas'
  const [selectedBrandingKitId, setSelectedBrandingKitId] = useState('')
  const [brandingStyles, setBrandingStyles] = useState(null)
  const [isExporting, setIsExporting] = useState(false)
  const [showExportMenu, setShowExportMenu] = useState(false)
  const [canvasRef, setCanvasRef] = useState(null)
  const [sidebarTab, setSidebarTab] = useState('generator') // 'generator' or 'assets'
  const [selectedFormat, setSelectedFormat] = useState('default') // format selection

  // Format configurations
  const formatOptions = {
    default: {
      name: 'Default Canvas',
      canvasWidth: 1400,
      canvasHeight: 900,
      cardWidth: 320,
      cardHeight: 400
    },
    instagram_post: {
      name: 'Instagram Post (1080x1080)',
      canvasWidth: 1080,
      canvasHeight: 1080,
      cardWidth: 1080,
      cardHeight: 1080
    },
    instagram_portrait: {
      name: 'Instagram Portrait (1080x1350)',
      canvasWidth: 1080,
      canvasHeight: 1350,
      cardWidth: 1080,
      cardHeight: 1350
    },
    instagram_story: {
      name: 'Instagram Story (1080x1920)',
      canvasWidth: 1080,
      canvasHeight: 1920,
      cardWidth: 1080,
      cardHeight: 1920
    }
  }

  const currentFormat = formatOptions[selectedFormat]

  // Fetch agents for selection
  const { data: agents } = useQuery({
    queryKey: ['agents'],
    queryFn: async () => {
      const response = await fetch('http://localhost:8000/api/agents')
      if (!response.ok) throw new Error('Failed to fetch agents')
      return response.json()
    }
  })

  // Fetch branding kits
  const { data: brandingKits } = useQuery({
    queryKey: ['brandingKits'],
    queryFn: async () => {
      const response = await fetch('http://localhost:8000/api/entities?entity_type=branding_kit')
      if (!response.ok) throw new Error('Failed to fetch branding kits')
      return response.json()
    }
  })

  // Fetch image assets
  const { data: imageAssets } = useQuery({
    queryKey: ['imageAssets'],
    queryFn: async () => {
      const response = await fetch('http://localhost:8000/api/assets?asset_type=image')
      if (!response.ok) throw new Error('Failed to fetch image assets')
      return response.json()
    }
  })

  // Fetch assets for selected branding kit
  const { data: brandingKitAssets } = useQuery({
    queryKey: ['brandingKitAssets', selectedBrandingKitId],
    queryFn: async () => {
      if (!selectedBrandingKitId) return []
      const response = await fetch(`http://localhost:8000/api/assets?entity_id=${selectedBrandingKitId}`)
      if (!response.ok) throw new Error('Failed to fetch branding kit assets')
      return response.json()
    },
    enabled: !!selectedBrandingKitId
  })

  // Parse branding kit assets into styles
  const parseBrandingStyles = (assets) => {
    if (!assets || assets.length === 0) return null

    const styles = {
      primaryColor: '#3b82f6',
      secondaryColor: '#64748b', 
      backgroundColor: '#ffffff',
      titleColor: '#1f2937',
      contentColor: '#4b5563',
      fontFamily: 'Arial'
    }

    assets.forEach(asset => {
      if (asset.content) {
        const content = asset.content.toLowerCase()
        
        // Parse colors (expecting format like "primary_color: #ff0000" or "background: #ffffff")
        if (content.includes('primary') && content.includes('#')) {
          const colorMatch = content.match(/#[0-9a-f]{6}/i)
          if (colorMatch) styles.primaryColor = colorMatch[0]
        }
        
        if (content.includes('secondary') && content.includes('#')) {
          const colorMatch = content.match(/#[0-9a-f]{6}/i)
          if (colorMatch) styles.secondaryColor = colorMatch[0]
        }
        
        if (content.includes('background') && content.includes('#')) {
          const colorMatch = content.match(/#[0-9a-f]{6}/i)
          if (colorMatch) styles.backgroundColor = colorMatch[0]
        }
        
        if (content.includes('title') && content.includes('#')) {
          const colorMatch = content.match(/#[0-9a-f]{6}/i)
          if (colorMatch) styles.titleColor = colorMatch[0]
        }
        
        if (content.includes('content') && content.includes('#')) {
          const colorMatch = content.match(/#[0-9a-f]{6}/i)
          if (colorMatch) styles.contentColor = colorMatch[0]
        }
        
        // Parse font family (expecting format like "font: Inter" or "font_family: Roboto")
        if (content.includes('font')) {
          const fontMatch = content.match(/font[_-]?(?:family)?:\s*([a-zA-Z\s]+)/i)
          if (fontMatch) styles.fontFamily = fontMatch[1].trim()
        }
      }
    })

    return styles
  }

  // Update branding styles when assets change
  React.useEffect(() => {
    if (brandingKitAssets) {
      const styles = parseBrandingStyles(brandingKitAssets)
      setBrandingStyles(styles)
    } else {
      setBrandingStyles(null)
    }
  }, [brandingKitAssets])

  // Close export menu when clicking outside
  React.useEffect(() => {
    const handleClickOutside = (event) => {
      if (showExportMenu && !event.target.closest('[data-testid="button-export-dropdown"]')) {
        setShowExportMenu(false)
      }
    }

    document.addEventListener('mousedown', handleClickOutside)
    return () => {
      document.removeEventListener('mousedown', handleClickOutside)
    }
  }, [showExportMenu])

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

  // Export functions for different formats
  const handleExport = async (format) => {
    if (!canvasRef || !carouselSlides.length) return

    setIsExporting(true)
    setShowExportMenu(false)
    
    try {
      switch (format) {
        case 'png':
          await canvasRef.exportAsImages('png')
          break
        case 'jpg':
          await canvasRef.exportAsImages('jpeg')
          break
        case 'pdf':
          await canvasRef.exportAsPDF()
          break
        case 'mp4':
          await canvasRef.exportAsVideo()
          break
        default:
          await canvasRef.exportIndividualCards()
      }
    } catch (error) {
      console.error('Error exporting carousel cards:', error)
      alert('Failed to export carousel cards: ' + error.message)
    } finally {
      setIsExporting(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50 flex">
      {/* Sidebar */}
      <div className="w-80 bg-white shadow-lg border-r border-gray-200 flex flex-col">
        <div className="p-6 border-b border-gray-200">
          <h2 className="text-xl font-bold text-gray-800">Carousel Generator</h2>
          <p className="text-sm text-gray-600 mt-1">Create engaging social media carousels</p>
        </div>

        {/* Sidebar Tabs */}
        <div className="border-b border-gray-200">
          <div className="flex">
            <button
              onClick={() => setSidebarTab('generator')}
              className={`flex-1 px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
                sidebarTab === 'generator'
                  ? 'border-blue-500 text-blue-600 bg-blue-50'
                  : 'border-transparent text-gray-600 hover:text-gray-800 hover:border-gray-300'
              }`}
              data-testid="tab-generator"
            >
              ⚡ Generator
            </button>
            <button
              onClick={() => setSidebarTab('assets')}
              className={`flex-1 px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
                sidebarTab === 'assets'
                  ? 'border-blue-500 text-blue-600 bg-blue-50'
                  : 'border-transparent text-gray-600 hover:text-gray-800 hover:border-gray-300'
              }`}
              data-testid="tab-assets"
            >
              🖼️ Assets
            </button>
          </div>
        </div>

        <div className="flex-1 overflow-y-auto">
          {/* Generator Tab Content */}
          {sidebarTab === 'generator' && (
            <div className="p-6">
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

              {/* Branding Kit Selection */}
              <div className="mb-6">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Branding Kit
                </label>
                <select
                  value={selectedBrandingKitId}
                  onChange={(e) => setSelectedBrandingKitId(e.target.value)}
                  className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  data-testid="select-branding-kit"
                >
                  <option value="">No Branding Kit</option>
                  {brandingKits?.map(kit => (
                    <option key={kit.id} value={kit.id}>
                      {kit.name}
                    </option>
                  ))}
                </select>
                {selectedBrandingKitId && brandingStyles && (
                  <div className="mt-2 p-2 bg-gray-50 rounded text-xs">
                    <div className="text-gray-600 mb-1">Preview:</div>
                    <div className="flex items-center gap-2 mb-1">
                      <div className="w-4 h-4 rounded" style={{ backgroundColor: brandingStyles.primaryColor }}></div>
                      <span className="text-gray-700">Primary: {brandingStyles.primaryColor}</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <div className="w-4 h-4 rounded" style={{ backgroundColor: brandingStyles.backgroundColor }}></div>
                      <span className="text-gray-700">Background: {brandingStyles.backgroundColor}</span>
                    </div>
                    <div className="text-gray-700 mt-1">Font: {brandingStyles.fontFamily}</div>
                  </div>
                )}
              </div>

              {/* Format Selection */}
              <div className="mb-6">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Format
                </label>
                <select
                  value={selectedFormat}
                  onChange={(e) => setSelectedFormat(e.target.value)}
                  className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  data-testid="select-format"
                >
                  {Object.entries(formatOptions).map(([key, format]) => (
                    <option key={key} value={key}>
                      {format.name}
                    </option>
                  ))}
                </select>
                <div className="mt-2 p-2 bg-gray-50 rounded text-xs">
                  <div className="text-gray-600 mb-1">Canvas Size:</div>
                  <div className="text-gray-700">
                    {currentFormat.canvasWidth} × {currentFormat.canvasHeight} pixels
                  </div>
                  <div className="text-gray-700">
                    Card Size: {currentFormat.cardWidth} × {currentFormat.cardHeight} pixels
                  </div>
                </div>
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

                {carouselSlides.length > 0 && (
                  <div className="relative">
                    <button
                      onClick={() => setShowExportMenu(!showExportMenu)}
                      disabled={isExporting}
                      className="w-full py-2 px-4 bg-purple-500 text-white rounded-lg hover:bg-purple-600 transition-colors font-medium disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
                      data-testid="button-export-dropdown"
                    >
                      {isExporting ? '📤 Exporting...' : '📤 Export Carousel'}
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                      </svg>
                    </button>

                    {/* Export Dropdown Menu */}
                    {showExportMenu && !isExporting && (
                      <div className="absolute top-full mt-1 w-full bg-white rounded-lg shadow-lg border border-gray-200 z-10">
                        <div className="py-1">
                          <button
                            onClick={() => handleExport('png')}
                            className="w-full px-4 py-2 text-left text-sm text-gray-700 hover:bg-purple-50 hover:text-purple-600 flex items-center gap-2"
                            data-testid="export-png"
                          >
                            🖼️ Export as PNGs
                            <span className="text-xs text-gray-500 ml-auto">High quality images</span>
                          </button>
                          <button
                            onClick={() => handleExport('jpg')}
                            className="w-full px-4 py-2 text-left text-sm text-gray-700 hover:bg-purple-50 hover:text-purple-600 flex items-center gap-2"
                            data-testid="export-jpg"
                          >
                            📷 Export as JPGs
                            <span className="text-xs text-gray-500 ml-auto">Smaller file size</span>
                          </button>
                          <button
                            onClick={() => handleExport('pdf')}
                            className="w-full px-4 py-2 text-left text-sm text-gray-700 hover:bg-purple-50 hover:text-purple-600 flex items-center gap-2"
                            data-testid="export-pdf"
                          >
                            📄 Export as PDF
                            <span className="text-xs text-gray-500 ml-auto">Single document</span>
                          </button>
                          <button
                            onClick={() => handleExport('mp4')}
                            className="w-full px-4 py-2 text-left text-sm text-gray-700 hover:bg-purple-50 hover:text-purple-600 flex items-center gap-2"
                            data-testid="export-mp4"
                          >
                            🎬 Export as MP4
                            <span className="text-xs text-gray-500 ml-auto">Video format</span>
                          </button>
                        </div>
                      </div>
                    )}
                  </div>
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
          )}

          {/* Assets Tab Content */}
          {sidebarTab === 'assets' && (
            <div className="p-6">
              <div className="mb-4">
                <h3 className="text-lg font-semibold text-gray-800 mb-2">Image Gallery</h3>
                <p className="text-sm text-gray-600">Drag images to the canvas to add them to your carousel</p>
              </div>

              {imageAssets && imageAssets.length > 0 ? (
                <div className="grid grid-cols-2 gap-3">
                  {imageAssets.map((asset) => (
                    <div
                      key={asset.id}
                      className="relative group cursor-grab active:cursor-grabbing"
                      draggable="true"
                      onDragStart={(e) => {
                        e.dataTransfer.setData('application/json', JSON.stringify({
                          type: 'image',
                          asset: asset
                        }))
                      }}
                      data-testid={`asset-${asset.id}`}
                    >
                      <div className="aspect-square bg-gray-100 rounded-lg overflow-hidden border-2 border-gray-200 hover:border-blue-400 transition-colors">
                        <img
                          src={`http://localhost:8000/${asset.file_path}`}
                          alt={asset.name}
                          className="w-full h-full object-cover"
                        />
                      </div>
                      <div className="mt-2">
                        <p className="text-xs font-medium text-gray-800 truncate">{asset.name}</p>
                        <p className="text-xs text-gray-500 truncate">
                          {asset.entity_id && `Entity ${asset.entity_id}`}
                        </p>
                      </div>
                      
                      {/* Drag indicator */}
                      <div className="absolute inset-0 bg-blue-500 bg-opacity-20 opacity-0 group-hover:opacity-100 transition-opacity rounded-lg flex items-center justify-center">
                        <div className="bg-white bg-opacity-90 rounded-full p-2">
                          <svg className="w-4 h-4 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 11l5-5m0 0l5 5m-5-5v12" />
                          </svg>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-center py-12">
                  <div className="text-gray-400 text-4xl mb-4">🖼️</div>
                  <h3 className="text-lg font-medium text-gray-700 mb-2">No Images Yet</h3>
                  <p className="text-sm text-gray-500 mb-4">Upload images to see them in your gallery</p>
                  <p className="text-xs text-gray-400">
                    Tip: Use the file upload feature in your asset management to add images
                  </p>
                </div>
              )}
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
                ref={setCanvasRef}
                carouselSlides={carouselSlides} 
                onSlidesUpdate={setCarouselSlides}
                brandingStyles={brandingStyles}
                format={currentFormat}
              />
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default CarouselWorkspace