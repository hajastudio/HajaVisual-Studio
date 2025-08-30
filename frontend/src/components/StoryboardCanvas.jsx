import { useEffect, useRef, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import * as fabric from 'fabric'

const StoryboardCanvas = () => {
  const canvasRef = useRef(null)
  const [canvas, setCanvas] = useState(null)
  const [isLoading, setIsLoading] = useState(false)
  
  // Selection state for scene generation
  const [selectedEntityId, setSelectedEntityId] = useState('')
  const [selectedPhaseId, setSelectedPhaseId] = useState('')
  const [selectedScenarioId, setSelectedScenarioId] = useState('')
  const [selectedStyleId, setSelectedStyleId] = useState('')

  // Fetch entities for selection
  const { data: entities } = useQuery({
    queryKey: ['entities'],
    queryFn: async () => {
      const response = await fetch('http://localhost:8000/api/entities')
      if (!response.ok) throw new Error('Failed to fetch entities')
      return response.json()
    }
  })

  // Fetch phases for selected entity
  const { data: phases } = useQuery({
    queryKey: ['phases', selectedEntityId],
    queryFn: async () => {
      if (!selectedEntityId) return []
      const response = await fetch(`http://localhost:8000/api/phases?entity_id=${selectedEntityId}`)
      if (!response.ok) throw new Error('Failed to fetch phases')
      return response.json()
    },
    enabled: !!selectedEntityId
  })

  // Initialize Fabric.js canvas
  useEffect(() => {
    if (canvasRef.current) {
      const fabricCanvas = new fabric.Canvas(canvasRef.current, {
        width: 1200,
        height: 800,
        backgroundColor: '#f8fafc'
      })

      // Enable object controls for dragging and resizing
      fabricCanvas.on('object:added', (e) => {
        const obj = e.target
        obj.set({
          cornerColor: '#3b82f6',
          cornerSize: 12,
          transparentCorners: false,
          borderColor: '#3b82f6',
          borderScaleFactor: 2
        })
      })

      setCanvas(fabricCanvas)

      // Cleanup function
      return () => {
        fabricCanvas.dispose()
      }
    }
  }, [])

  // Function to generate scene using selected entities
  const generateScene = async () => {
    if (!canvas) return

    // Validate selections
    if (!selectedEntityId || !selectedPhaseId || !selectedScenarioId || !selectedStyleId) {
      alert('Please select Entity, Phase, Scenario, and Style before generating a scene.')
      return
    }

    setIsLoading(true)
    try {
      // Create scene generation request with selected entities
      const sceneData = {
        entity_id: parseInt(selectedEntityId),
        phase_id: parseInt(selectedPhaseId),
        scenario_entity_id: parseInt(selectedScenarioId),
        style_entity_id: parseInt(selectedStyleId)
      }

      const response = await fetch('http://localhost:8000/api/generate/scene', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(sceneData)
      })

      if (!response.ok) {
        throw new Error('Failed to generate scene')
      }

      const sceneResult = await response.json()
      
      // Create a visual representation of the generated scene
      const sceneText = sceneResult.generated_description
      
      // Create a styled scene card
      const rect = new fabric.Rect({
        left: 50 + Math.random() * 300,
        top: 50 + Math.random() * 200,
        width: 400,
        height: 250,
        fill: '#ffffff',
        stroke: '#e5e7eb',
        strokeWidth: 2,
        rx: 12,
        ry: 12,
        shadow: new fabric.Shadow({
          color: 'rgba(0, 0, 0, 0.1)',
          blur: 10,
          offsetX: 0,
          offsetY: 4
        })
      })

      // Add scene title
      const titleText = new fabric.Text(`Scene: ${sceneResult.entity_name} - ${sceneResult.phase_name}`, {
        left: rect.left + 15,
        top: rect.top + 15,
        fontSize: 16,
        fill: '#1f2937',
        fontFamily: 'Arial',
        fontWeight: 'bold',
        selectable: false
      })

      // Add scene description text (truncated for display)
      const descriptionText = new fabric.Textbox(sceneText.substring(0, 200) + '...', {
        left: rect.left + 15,
        top: rect.top + 45,
        width: 370,
        fontSize: 12,
        fill: '#4b5563',
        fontFamily: 'Arial',
        textAlign: 'left',
        selectable: false
      })

      // Add generation info
      const infoText = new fabric.Text(`Generated: ${new Date().toLocaleTimeString()}`, {
        left: rect.left + 15,
        top: rect.top + 220,
        fontSize: 10,
        fill: '#9ca3af',
        fontFamily: 'Arial',
        selectable: false
      })

      // Group all elements together
      const sceneGroup = new fabric.Group([rect, titleText, descriptionText, infoText], {
        left: 50 + Math.random() * 300,
        top: 50 + Math.random() * 200,
        selectable: true,
        hasControls: true
      })

      canvas.add(sceneGroup)
      canvas.renderAll()
      
      // Show success message
      console.log('Scene generated successfully:', sceneResult)
      
    } catch (error) {
      console.error('Error generating scene:', error)
      alert('Failed to generate scene: ' + error.message)
    } finally {
      setIsLoading(false)
    }
  }

  // Function to add URL-based image to canvas
  const addImageFromUrl = (imageUrl) => {
    if (!canvas) return

    fabric.Image.fromURL(imageUrl, (img) => {
      img.set({
        left: 50 + Math.random() * 200,
        top: 50 + Math.random() * 200,
        scaleX: 0.5,
        scaleY: 0.5,
        selectable: true,
        hasControls: true
      })
      canvas.add(img)
      canvas.renderAll()
    }, { crossOrigin: 'anonymous' })
  }

  // Function to add text box
  const addTextBox = () => {
    if (!canvas) return

    const textbox = new fabric.Textbox('Double-click to edit text', {
      left: 100 + Math.random() * 300,
      top: 100 + Math.random() * 200,
      width: 200,
      fontSize: 18,
      fill: '#1f2937',
      fontFamily: 'Arial',
      textAlign: 'left',
      backgroundColor: 'rgba(255, 255, 255, 0.9)',
      padding: 10,
      cornerStyle: 'circle',
      borderColor: '#3b82f6',
      editingBorderColor: '#ef4444'
    })

    canvas.add(textbox)
    canvas.setActiveObject(textbox)
    canvas.renderAll()
  }

  // Function to clear canvas
  const clearCanvas = () => {
    if (!canvas) return
    canvas.clear()
    canvas.backgroundColor = '#f8fafc'
    canvas.renderAll()
  }

  // Function to delete selected object
  const deleteSelected = () => {
    if (!canvas) return
    const activeObject = canvas.getActiveObject()
    if (activeObject) {
      canvas.remove(activeObject)
      canvas.renderAll()
    }
  }

  // Filter entities by type for selection dropdowns
  const characters = entities?.filter(e => e.entity_type === 'character') || []
  const scenarios = entities?.filter(e => e.entity_type === 'environment') || []
  const styles = entities?.filter(e => e.entity_type === 'style') || []

  return (
    <div className="container mx-auto px-4 py-8">
      <h2 className="text-2xl font-bold mb-6 text-gray-800">Storyboard Canvas</h2>
      
      {/* Entity Selection Panel */}
      <div className="mb-6 p-4 bg-gray-50 rounded-lg">
        <h3 className="text-lg font-semibold mb-4 text-gray-700">Scene Elements</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-4">
          {/* Character Selection */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Character</label>
            <select
              value={selectedEntityId}
              onChange={(e) => setSelectedEntityId(e.target.value)}
              className="w-full p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
              data-testid="select-character"
            >
              <option value="">Select Character</option>
              {characters.map(char => (
                <option key={char.id} value={char.id}>{char.name}</option>
              ))}
            </select>
          </div>

          {/* Phase Selection */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Phase</label>
            <select
              value={selectedPhaseId}
              onChange={(e) => setSelectedPhaseId(e.target.value)}
              disabled={!selectedEntityId}
              className="w-full p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100"
              data-testid="select-phase"
            >
              <option value="">Select Phase</option>
              {phases?.map(phase => (
                <option key={phase.id} value={phase.id}>{phase.name}</option>
              ))}
            </select>
          </div>

          {/* Scenario Selection */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Scenario</label>
            <select
              value={selectedScenarioId}
              onChange={(e) => setSelectedScenarioId(e.target.value)}
              className="w-full p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
              data-testid="select-scenario"
            >
              <option value="">Select Scenario</option>
              {scenarios.map(scenario => (
                <option key={scenario.id} value={scenario.id}>{scenario.name}</option>
              ))}
            </select>
          </div>

          {/* Style Selection */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Style</label>
            <select
              value={selectedStyleId}
              onChange={(e) => setSelectedStyleId(e.target.value)}
              className="w-full p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
              data-testid="select-style"
            >
              <option value="">Select Style</option>
              {styles.map(style => (
                <option key={style.id} value={style.id}>{style.name}</option>
              ))}
            </select>
          </div>
        </div>
      </div>
      
      {/* Control Panel */}
      <div className="mb-6 p-4 bg-gray-50 rounded-lg">
        <h3 className="text-lg font-semibold mb-4 text-gray-700">Canvas Tools</h3>
        <div className="flex flex-wrap gap-3">
          <button
            onClick={generateScene}
            disabled={isLoading || !selectedEntityId || !selectedPhaseId || !selectedScenarioId || !selectedStyleId}
            className="px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            data-testid="button-generate-scene"
          >
            {isLoading ? '🔄 Generating Scene...' : '🎬 Generate Scene'}
          </button>
          
          <button
            onClick={addTextBox}
            className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
            data-testid="button-add-textbox"
          >
            📝 Add Text Box
          </button>
          
          <button
            onClick={() => addImageFromUrl('https://images.unsplash.com/photo-1518709268805-4e9042af2176?w=400')}
            className="px-4 py-2 bg-purple-500 text-white rounded-lg hover:bg-purple-600 transition-colors"
            data-testid="button-add-sample-image"
          >
            🖼️ Add Sample Image
          </button>
          
          <button
            onClick={deleteSelected}
            className="px-4 py-2 bg-red-500 text-white rounded-lg hover:bg-red-600 transition-colors"
            data-testid="button-delete-selected"
          >
            🗑️ Delete Selected
          </button>
          
          <button
            onClick={clearCanvas}
            className="px-4 py-2 bg-gray-500 text-white rounded-lg hover:bg-gray-600 transition-colors"
            data-testid="button-clear-canvas"
          >
            🧹 Clear Canvas
          </button>
        </div>
      </div>

      {/* Instructions */}
      <div className="mb-4 p-3 bg-blue-50 border border-blue-200 rounded-lg">
        <p className="text-blue-800 text-sm">
          <strong>Instructions:</strong> Click elements to select them. Use the corner handles to resize. 
          Drag elements to move them around. Double-click text to edit.
        </p>
      </div>

      {/* Canvas Container */}
      <div className="border border-gray-300 rounded-lg overflow-hidden shadow-lg bg-white">
        <canvas
          ref={canvasRef}
          data-testid="storyboard-canvas"
          className="block"
        />
      </div>

      {/* Canvas Info */}
      <div className="mt-4 text-sm text-gray-600 text-center">
        Canvas Size: 1200 × 800 pixels | Use mouse or touch to interact with elements
      </div>
    </div>
  )
}

export default StoryboardCanvas