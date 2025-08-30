import { useEffect, useRef, useState } from 'react'
import { fabric } from 'fabric'

const StoryboardCanvas = () => {
  const canvasRef = useRef(null)
  const [canvas, setCanvas] = useState(null)
  const [isLoading, setIsLoading] = useState(false)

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

  // Function to add image to canvas from scene generation
  const addImageFromScene = async (sceneData) => {
    if (!canvas) return

    setIsLoading(true)
    try {
      // Create a scene description request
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
      
      // For now, create a visual representation of the generated scene
      // In a real implementation, you'd convert the text description to an actual image
      const sceneText = sceneResult.generated_description
      
      // Create a temporary image placeholder
      const rect = new fabric.Rect({
        left: 50 + Math.random() * 200,
        top: 50 + Math.random() * 200,
        width: 300,
        height: 200,
        fill: 'linear-gradient(45deg, #667eea 0%, #764ba2 100%)',
        stroke: '#4f46e5',
        strokeWidth: 2,
        rx: 10,
        ry: 10
      })

      // Add scene description as text on the rectangle
      const sceneTextObj = new fabric.Textbox(sceneText.substring(0, 150) + '...', {
        left: rect.left + 10,
        top: rect.top + 10,
        width: 280,
        fontSize: 12,
        fill: 'white',
        fontFamily: 'Arial',
        textAlign: 'left',
        selectable: false
      })

      // Group the rectangle and text together
      const group = new fabric.Group([rect, sceneTextObj], {
        left: 50 + Math.random() * 200,
        top: 50 + Math.random() * 200,
        selectable: true,
        hasControls: true
      })

      canvas.add(group)
      canvas.renderAll()
      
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

  // Sample scene data for testing
  const sampleSceneData = {
    entity_id: 1,
    phase_id: 1,
    scenario_entity_id: 2,
    style_entity_id: 3
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <h2 className="text-2xl font-bold mb-6 text-gray-800">Storyboard Canvas</h2>
      
      {/* Control Panel */}
      <div className="mb-6 p-4 bg-gray-50 rounded-lg">
        <h3 className="text-lg font-semibold mb-4 text-gray-700">Canvas Tools</h3>
        <div className="flex flex-wrap gap-3">
          <button
            onClick={addTextBox}
            className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
            data-testid="button-add-textbox"
          >
            📝 Add Text Box
          </button>
          
          <button
            onClick={() => addImageFromScene(sampleSceneData)}
            disabled={isLoading}
            className="px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 transition-colors disabled:opacity-50"
            data-testid="button-generate-scene"
          >
            {isLoading ? '🔄 Generating...' : '🎬 Generate Scene'}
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