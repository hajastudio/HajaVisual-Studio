import React, { useState, useRef, useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'

const VideoEditorWorkspace = () => {
  const [selectedAsset, setSelectedAsset] = useState(null)
  const [currentTime, setCurrentTime] = useState(0)
  const [isPlaying, setIsPlaying] = useState(false)
  const [duration, setDuration] = useState(0)
  const [zoom, setZoom] = useState(1)
  const [selectedTrack, setSelectedTrack] = useState(0)
  const [timeline, setTimeline] = useState([
    { id: 1, name: 'Video 1', clips: [] },
    { id: 2, name: 'Video 2', clips: [] },
    { id: 3, name: 'Audio 1', clips: [] },
    { id: 4, name: 'Audio 2', clips: [] },
    { id: 5, name: 'Soundtrack', clips: [] }
  ])

  // AI Director Controls state
  const [directorControls, setDirectorControls] = useState({
    camera_movement: '',
    angle: '',
    lighting: '',
    style_reference: ''
  })
  const [isGenerating, setIsGenerating] = useState(false)
  const [generatedVideoUrl, setGeneratedVideoUrl] = useState(null)

  // Soundtrack suggestion state
  const [isSuggestingSoundtrack, setIsSuggestingSoundtrack] = useState(false)
  const [soundtrackSuggestions, setSoundtrackSuggestions] = useState(null)

  // Transition generation state
  const [isGeneratingTransition, setIsGeneratingTransition] = useState(false)
  const [transitionPair, setTransitionPair] = useState(null)

  // Clip trimming state
  const [isDragging, setIsDragging] = useState(false)
  const [dragData, setDragData] = useState(null) // { clipId, handle: 'start'|'end', startX, initialTrim }
  const [dragClipId, setDragClipId] = useState(null)

  // Clip properties panel state
  const [showClipProperties, setShowClipProperties] = useState(false)
  const [selectedTimelineClip, setSelectedTimelineClip] = useState(null)
  const [clipProperties, setClipProperties] = useState({
    speed: 1.0,
    filters: {
      brightness: 0,
      contrast: 0,
      saturation: 0,
      hue: 0
    },
    keyframes: []
  })

  // Keyframe editor state
  const [currentPlayheadTime, setCurrentPlayheadTime] = useState(0)
  const [selectedKeyframeProperty, setSelectedKeyframeProperty] = useState('scale')
  const [showAddKeyframe, setShowAddKeyframe] = useState(false)

  // Retouch mode state
  const [retouchMode, setRetouchMode] = useState(false)
  const [isDrawing, setIsDrawing] = useState(false)
  const [showPromptInput, setShowPromptInput] = useState(false)
  const [retouchPrompt, setRetouchPrompt] = useState('')
  const [brushSize, setBrushSize] = useState(20)
  const [isInpainting, setIsInpainting] = useState(false)
  const canvasRef = useRef(null)
  const maskCanvasRef = useRef(null)
  const videoRef = useRef(null)

  // Initialize canvas when retouch mode is enabled
  useEffect(() => {
    if (retouchMode && canvasRef.current && maskCanvasRef.current) {
      initializeCanvases()
      // Draw initial frame
      const ctx = canvasRef.current.getContext('2d')
      captureFrame()
    }
  }, [retouchMode])

  // Fetch storyboard assets (scenes)
  const { data: storyboardAssets, isLoading: assetsLoading } = useQuery({
    queryKey: ['storyboard-assets'],
    queryFn: async () => {
      const response = await fetch('http://localhost:8000/api/assets?asset_type=prompt')
      if (!response.ok) throw new Error('Failed to fetch storyboard assets')
      return response.json()
    }
  })

  // Handle asset selection
  const handleAssetSelect = (asset) => {
    setSelectedAsset(asset)
    setGeneratedVideoUrl(null) // Reset video when selecting new asset
  }

  // Handle director controls changes
  const handleDirectorControlChange = (field, value) => {
    setDirectorControls(prev => ({
      ...prev,
      [field]: value
    }))
  }

  // Generate video clip
  const handleGenerateClip = async () => {
    if (!selectedAsset) return

    setIsGenerating(true)
    try {
      const response = await fetch('http://localhost:8000/api/generate/video_clip', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          asset_id: selectedAsset.id,
          camera_movement: directorControls.camera_movement || null,
          angle: directorControls.angle || null,
          lighting: directorControls.lighting || null,
          additional_instructions: directorControls.style_reference || null,
          duration: 5 // Default 5 seconds
        })
      })

      if (!response.ok) {
        throw new Error('Failed to generate video clip')
      }

      const data = await response.json()
      setGeneratedVideoUrl(data.video_url)
      setDuration(data.duration)
      
    } catch (error) {
      console.error('Error generating video clip:', error)
      alert('Failed to generate video clip: ' + error.message)
    } finally {
      setIsGenerating(false)
    }
  }

  // Handle soundtrack suggestion
  const handleSuggestSoundtrack = async () => {
    setIsSuggestingSoundtrack(true)
    try {
      const response = await fetch('http://localhost:8000/api/generate/soundtrack_suggestion', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          project_script: storyboardAssets?.map(asset => asset.content).join(' ') || '',
          timeline_clips: timeline.flatMap(track => track.clips.map(clip => ({
            name: clip.name,
            track: track.name
          })))
        })
      })

      if (!response.ok) {
        throw new Error('Failed to generate soundtrack suggestions')
      }

      const data = await response.json()
      setSoundtrackSuggestions(data)
      
    } catch (error) {
      console.error('Error generating soundtrack suggestions:', error)
      alert('Failed to generate soundtrack suggestions: ' + error.message)
    } finally {
      setIsSuggestingSoundtrack(false)
    }
  }

  // Handle transition generation
  const handleGenerateTransition = async (clip1, clip2, trackId) => {
    setIsGeneratingTransition(true)
    setTransitionPair({ clip1: clip1.name, clip2: clip2.name })
    
    try {
      const response = await fetch('http://localhost:8000/api/generate/transition_scene', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          scene_1_content: clip1.content || clip1.name,
          scene_2_content: clip2.content || clip2.name,
          transition_style: 'smooth',
          duration: 2
        })
      })

      if (!response.ok) {
        throw new Error('Failed to generate transition scene')
      }

      const data = await response.json()
      
      // Add transition clip between the two clips
      const newTransitionClip = {
        id: `transition-${Date.now()}`,
        name: `Transition: ${clip1.name} → ${clip2.name}`,
        duration: data.duration,
        start: clip1.start + clip1.duration,
        type: 'transition',
        content: data.description,
        video_url: data.video_url
      }

      setTimeline(prev => prev.map(track => 
        track.id === trackId 
          ? {
              ...track,
              clips: track.clips
                .map(clip => clip.id === clip2.id 
                  ? { ...clip, start: clip.start + newTransitionClip.duration }
                  : clip
                )
                .concat(newTransitionClip)
                .sort((a, b) => a.start - b.start)
            }
          : track
      ))
      
    } catch (error) {
      console.error('Error generating transition:', error)
      alert('Failed to generate transition: ' + error.message)
    } finally {
      setIsGeneratingTransition(false)
      setTransitionPair(null)
    }
  }

  // Handle clip trimming via drag
  const handleTrimStart = (clipId, handle, event) => {
    event.preventDefault()
    event.stopPropagation()
    
    const rect = event.currentTarget.closest('.timeline-track').getBoundingClientRect()
    const startX = event.clientX - rect.left
    
    // Find the clip in timeline
    const track = timeline.find(t => t.clips.some(c => c.id === clipId))
    const clip = track?.clips.find(c => c.id === clipId)
    
    if (!clip) return
    
    setIsDragging(true)
    setDragClipId(clipId)
    setDragData({
      clipId,
      handle,
      startX,
      initialTrimStart: clip.trim_start || 0,
      initialTrimEnd: clip.trim_end || 0,
      originalStart: clip.start || clip.startTime || 0,
      originalDuration: clip.duration || 5,
      clipStart: (clip.start || clip.startTime || 0) * zoom * 2,
      clipWidth: (clip.duration || 5) * zoom * 2
    })
  }

  const handleTrimDrag = (event) => {
    if (!isDragging || !dragData) return
    
    const rect = event.currentTarget.getBoundingClientRect()
    const currentX = event.clientX - rect.left
    const deltaX = currentX - dragData.startX
    const deltaTime = deltaX / (zoom * 2) // Convert pixels to seconds
    
    // Update the clip visual position temporarily
    setTimeline(prev => prev.map(track => ({
      ...track,
      clips: track.clips.map(clip => {
        if (clip.id === dragData.clipId) {
          if (dragData.handle === 'start') {
            // Trim from start - increase trim_start, move clip start position
            const newTrimStart = Math.max(0, dragData.initialTrimStart + deltaTime)
            const maxTrimStart = dragData.originalDuration - (dragData.initialTrimEnd || 0) - 0.1 // Leave at least 0.1s
            
            return {
              ...clip,
              trim_start: Math.min(newTrimStart, maxTrimStart),
              start: dragData.originalStart + Math.min(newTrimStart, maxTrimStart),
              startTime: dragData.originalStart + Math.min(newTrimStart, maxTrimStart)
            }
          } else {
            // Trim from end - increase trim_end, keep start position
            const newTrimEnd = Math.max(0, dragData.initialTrimEnd - deltaTime)
            const maxTrimEnd = dragData.originalDuration - (dragData.initialTrimStart || 0) - 0.1 // Leave at least 0.1s
            
            return {
              ...clip,
              trim_end: Math.min(newTrimEnd, maxTrimEnd)
            }
          }
        }
        return clip
      })
    })))
  }

  const handleTrimEnd = async () => {
    if (!isDragging || !dragData) return
    
    try {
      // Find the updated clip
      const track = timeline.find(t => t.clips.some(c => c.id === dragData.clipId))
      const updatedClip = track?.clips.find(c => c.id === dragData.clipId)
      
      if (!updatedClip) return
      
      // Save to API
      await fetch(`http://localhost:8000/api/video-clips/${dragData.clipId}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          trim_start: updatedClip.trim_start,
          trim_end: updatedClip.trim_end,
          start_time: updatedClip.start || updatedClip.startTime
        })
      })
      
      console.log('Clip trim saved successfully')
      
    } catch (error) {
      console.error('Failed to save clip trim:', error)
      // Revert changes on error
      setTimeline(prev => prev.map(track => ({
        ...track,
        clips: track.clips.map(clip => {
          if (clip.id === dragData.clipId) {
            return {
              ...clip,
              trim_start: dragData.initialTrimStart,
              trim_end: dragData.initialTrimEnd,
              start: dragData.originalStart,
              startTime: dragData.originalStart
            }
          }
          return clip
        })
      })))
    } finally {
      setIsDragging(false)
      setDragData(null)
      setDragClipId(null)
    }
  }

  // Handle timeline clip selection
  const handleTimelineClipSelect = (clip) => {
    setSelectedTimelineClip(clip)
    setShowClipProperties(true)
    
    // Load clip properties from the clip data
    setClipProperties({
      speed: clip.speed || 1.0,
      filters: clip.filters ? (typeof clip.filters === 'string' ? JSON.parse(clip.filters) : clip.filters) : {
        brightness: 0,
        contrast: 0,
        saturation: 0,
        hue: 0
      },
      keyframes: clip.keyframes ? (typeof clip.keyframes === 'string' ? JSON.parse(clip.keyframes) : clip.keyframes) : []
    })
  }

  // Handle clip property updates
  const handleClipPropertyChange = async (property, value) => {
    if (!selectedTimelineClip) return

    const updatedProperties = { ...clipProperties }
    
    if (property === 'speed') {
      updatedProperties.speed = value
    } else if (property.startsWith('filters.')) {
      const filterName = property.split('.')[1]
      updatedProperties.filters[filterName] = value
    } else if (property === 'keyframes') {
      // For keyframes, the value is already a JSON string
      updatedProperties.keyframes = typeof value === 'string' ? JSON.parse(value) : value
    }
    
    setClipProperties(updatedProperties)
    
    try {
      // Save to API
      const updateData = {}
      if (property === 'speed') {
        updateData.speed = value
      } else if (property.startsWith('filters.')) {
        updateData.filters = JSON.stringify(updatedProperties.filters)
      } else if (property === 'keyframes') {
        updateData.keyframes = value
      }
      
      await fetch(`http://localhost:8000/api/video-clips/${selectedTimelineClip.id}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(updateData)
      })
      
      // Update timeline state
      setTimeline(prev => prev.map(track => ({
        ...track,
        clips: track.clips.map(clip => {
          if (clip.id === selectedTimelineClip.id) {
            return { ...clip, ...updateData }
          }
          return clip
        })
      })))
      
    } catch (error) {
      console.error('Failed to update clip property:', error)
    }
  }

  // Keyframe management functions
  const addKeyframe = (property, timestamp, value) => {
    const newKeyframe = {
      id: Date.now(),
      timestamp: parseFloat(timestamp),
      property,
      value
    }
    
    setClipProperties(prev => ({
      ...prev,
      keyframes: [...prev.keyframes, newKeyframe].sort((a, b) => a.timestamp - b.timestamp)
    }))
    
    // Save to backend
    handleClipPropertyChange('keyframes', JSON.stringify([...clipProperties.keyframes, newKeyframe]))
    setShowAddKeyframe(false)
  }

  const removeKeyframe = (keyframeId) => {
    const updatedKeyframes = clipProperties.keyframes.filter(kf => kf.id !== keyframeId)
    setClipProperties(prev => ({ ...prev, keyframes: updatedKeyframes }))
    handleClipPropertyChange('keyframes', JSON.stringify(updatedKeyframes))
  }

  const updateKeyframe = (keyframeId, updates) => {
    const updatedKeyframes = clipProperties.keyframes.map(kf => 
      kf.id === keyframeId ? { ...kf, ...updates } : kf
    )
    setClipProperties(prev => ({ ...prev, keyframes: updatedKeyframes }))
    handleClipPropertyChange('keyframes', JSON.stringify(updatedKeyframes))
  }

  const getCurrentKeyframeValue = (property) => {
    // Get the current value for a property at the current playhead time
    const relevantKeyframes = clipProperties.keyframes
      .filter(kf => kf.property === property)
      .sort((a, b) => a.timestamp - b.timestamp)
    
    if (relevantKeyframes.length === 0) {
      // Return default values
      switch (property) {
        case 'scale': return 1.0
        case 'opacity': return 1.0
        case 'position': return { x: 0, y: 0 }
        default: return 0
      }
    }
    
    // Find keyframes around current time
    const beforeKeyframe = relevantKeyframes.filter(kf => kf.timestamp <= currentPlayheadTime).pop()
    const afterKeyframe = relevantKeyframes.find(kf => kf.timestamp > currentPlayheadTime)
    
    if (!beforeKeyframe) return afterKeyframe.value
    if (!afterKeyframe) return beforeKeyframe.value
    
    // Interpolate between keyframes
    const progress = (currentPlayheadTime - beforeKeyframe.timestamp) / 
                    (afterKeyframe.timestamp - beforeKeyframe.timestamp)
    
    if (property === 'position') {
      return {
        x: beforeKeyframe.value.x + (afterKeyframe.value.x - beforeKeyframe.value.x) * progress,
        y: beforeKeyframe.value.y + (afterKeyframe.value.y - beforeKeyframe.value.y) * progress
      }
    } else {
      return beforeKeyframe.value + (afterKeyframe.value - beforeKeyframe.value) * progress
    }
  }

  // Load keyframes from selected clip
  useEffect(() => {
    if (selectedTimelineClip && selectedTimelineClip.keyframes) {
      try {
        const parsedKeyframes = typeof selectedTimelineClip.keyframes === 'string' 
          ? JSON.parse(selectedTimelineClip.keyframes) 
          : selectedTimelineClip.keyframes
        
        setClipProperties(prev => ({
          ...prev,
          keyframes: Array.isArray(parsedKeyframes) ? parsedKeyframes : []
        }))
      } catch (error) {
        console.error('Failed to parse keyframes:', error)
        setClipProperties(prev => ({ ...prev, keyframes: [] }))
      }
    }
  }, [selectedTimelineClip])

  // Handle timeline playback controls
  const handlePlay = () => {
    setIsPlaying(!isPlaying)
  }

  const handleTimeChange = (newTime) => {
    setCurrentTime(newTime)
  }

  const handleZoomChange = (newZoom) => {
    setZoom(Math.max(0.1, Math.min(5, newZoom)))
  }

  // Add asset to timeline
  const addToTimeline = (asset) => {
    const newClip = {
      id: Date.now(),
      assetId: asset.id,
      name: asset.name,
      duration: 5, // Default 5 seconds
      startTime: 0,
      content: asset.content
    }

    setTimeline(prev => prev.map(track => 
      track.id === selectedTrack + 1 
        ? { ...track, clips: [...track.clips, newClip] }
        : track
    ))
  }

  // Retouch mode functions
  const handleRetouchToggle = () => {
    setRetouchMode(!retouchMode)
    setShowPromptInput(false)
    setRetouchPrompt('')
    
    if (!retouchMode && canvasRef.current && maskCanvasRef.current) {
      // Initialize canvases when entering retouch mode
      setTimeout(() => initializeCanvases(), 100)
    }
  }

  const initializeCanvases = () => {
    if (!canvasRef.current || !maskCanvasRef.current) return

    const canvas = canvasRef.current
    const maskCanvas = maskCanvasRef.current
    const rect = canvas.getBoundingClientRect()
    
    canvas.width = rect.width
    canvas.height = rect.height
    maskCanvas.width = rect.width
    maskCanvas.height = rect.height

    // Clear mask canvas
    const maskCtx = maskCanvas.getContext('2d')
    maskCtx.fillStyle = 'black'
    maskCtx.fillRect(0, 0, maskCanvas.width, maskCanvas.height)
  }

  const startDrawing = (e) => {
    if (!retouchMode || !maskCanvasRef.current) return
    
    setIsDrawing(true)
    const rect = maskCanvasRef.current.getBoundingClientRect()
    const x = e.clientX - rect.left
    const y = e.clientY - rect.top
    
    const ctx = maskCanvasRef.current.getContext('2d')
    ctx.globalCompositeOperation = 'source-over'
    ctx.beginPath()
    ctx.arc(x, y, brushSize / 2, 0, 2 * Math.PI)
    ctx.fillStyle = 'white'
    ctx.fill()
  }

  const draw = (e) => {
    if (!isDrawing || !retouchMode || !maskCanvasRef.current) return
    
    const rect = maskCanvasRef.current.getBoundingClientRect()
    const x = e.clientX - rect.left
    const y = e.clientY - rect.top
    
    const ctx = maskCanvasRef.current.getContext('2d')
    ctx.globalCompositeOperation = 'source-over'
    ctx.beginPath()
    ctx.arc(x, y, brushSize / 2, 0, 2 * Math.PI)
    ctx.fillStyle = 'white'
    ctx.fill()
  }

  const stopDrawing = () => {
    if (!isDrawing) return
    setIsDrawing(false)
    
    // Check if user has drawn something
    const maskCanvas = maskCanvasRef.current
    if (!maskCanvas) return
    
    const ctx = maskCanvas.getContext('2d')
    const imageData = ctx.getImageData(0, 0, maskCanvas.width, maskCanvas.height)
    const data = imageData.data
    
    let hasWhitePixels = false
    for (let i = 0; i < data.length; i += 4) {
      if (data[i] > 128 || data[i + 1] > 128 || data[i + 2] > 128) {
        hasWhitePixels = true
        break
      }
    }
    
    if (hasWhitePixels) {
      setShowPromptInput(true)
    }
  }

  const clearMask = () => {
    if (!maskCanvasRef.current) return
    
    const ctx = maskCanvasRef.current.getContext('2d')
    ctx.fillStyle = 'black'
    ctx.fillRect(0, 0, maskCanvasRef.current.width, maskCanvasRef.current.height)
    
    setShowPromptInput(false)
    setRetouchPrompt('')
  }

  const captureFrame = () => {
    if (!canvasRef.current) return null
    
    // For now, create a placeholder frame since we don't have a real video
    const canvas = canvasRef.current
    const ctx = canvas.getContext('2d')
    
    // Create a sample frame (in real implementation, this would capture from video)
    ctx.fillStyle = '#2D3748'
    ctx.fillRect(0, 0, canvas.width, canvas.height)
    
    ctx.fillStyle = '#4A5568'
    ctx.fillRect(50, 50, canvas.width - 100, canvas.height - 100)
    
    ctx.fillStyle = '#E2E8F0'
    ctx.font = '24px Arial'
    ctx.textAlign = 'center'
    ctx.fillText('Sample Video Frame', canvas.width / 2, canvas.height / 2)
    
    return canvas.toDataURL('image/png')
  }

  const handleInpaint = async () => {
    if (!retouchPrompt.trim() || !maskCanvasRef.current) return
    
    setIsInpainting(true)
    
    try {
      // Capture current frame
      const frameData = captureFrame()
      if (!frameData) throw new Error('Failed to capture frame')
      
      // Get mask data
      const maskData = maskCanvasRef.current.toDataURL('image/png')
      
      // Convert base64 to blobs
      const frameBlob = await fetch(frameData).then(r => r.blob())
      const maskBlob = await fetch(maskData).then(r => r.blob())
      
      // Create FormData
      const formData = new FormData()
      formData.append('original_image', frameBlob, 'frame.png')
      formData.append('mask_image', maskBlob, 'mask.png')
      formData.append('prompt', retouchPrompt)
      
      // Call inpaint API
      const response = await fetch('http://localhost:8000/api/edit/inpaint', {
        method: 'POST',
        body: formData
      })
      
      if (!response.ok) {
        throw new Error('Failed to inpaint image')
      }
      
      const result = await response.json()
      
      // Update the frame with the result
      if (result.image_url && canvasRef.current) {
        const img = new Image()
        img.crossOrigin = 'anonymous'
        img.onload = () => {
          const ctx = canvasRef.current.getContext('2d')
          ctx.clearRect(0, 0, canvasRef.current.width, canvasRef.current.height)
          ctx.drawImage(img, 0, 0, canvasRef.current.width, canvasRef.current.height)
        }
        img.src = result.image_url
      }
      
      // Reset retouch state
      clearMask()
      setRetouchPrompt('')
      setShowPromptInput(false)
      
    } catch (error) {
      console.error('Inpainting failed:', error)
      alert('Failed to inpaint image: ' + error.message)
    } finally {
      setIsInpainting(false)
    }
  }

  return (
    <div className="h-screen bg-gray-900 text-white flex flex-col">
      {/* Top Panel Container */}
      <div className="flex-1 flex min-h-0">
        {/* Asset Browser Panel - Top Left */}
        <div className="w-1/3 bg-gray-800 border-r border-gray-700 flex flex-col">
          <div className="p-4 border-b border-gray-700">
            <h2 className="text-lg font-semibold text-white">Asset Browser</h2>
            <p className="text-sm text-gray-400">Storyboard Scenes</p>
          </div>
          
          <div className="flex-1 overflow-auto p-4">
            {assetsLoading ? (
              <div className="flex items-center justify-center h-32">
                <div className="text-gray-400">Loading assets...</div>
              </div>
            ) : (
              <div className="grid grid-cols-2 gap-3">
                {storyboardAssets?.map((asset) => (
                  <div
                    key={asset.id}
                    className={`aspect-video bg-gray-700 rounded-lg border-2 cursor-pointer transition-colors relative group ${
                      selectedAsset?.id === asset.id 
                        ? 'border-blue-500 bg-gray-600' 
                        : 'border-gray-600 hover:border-gray-500'
                    }`}
                    onClick={() => handleAssetSelect(asset)}
                    data-testid={`asset-${asset.id}`}
                  >
                    <div className="p-3 h-full flex flex-col">
                      <div className="text-xs font-medium text-white truncate mb-2">
                        {asset.name}
                      </div>
                      <div className="text-xs text-gray-300 line-clamp-4 overflow-hidden flex-1">
                        {asset.content}
                      </div>
                    </div>
                    
                    {/* Quick Add Button */}
                    <button
                      onClick={(e) => {
                        e.stopPropagation()
                        addToTimeline(asset)
                      }}
                      className="absolute top-2 right-2 w-6 h-6 bg-blue-600 hover:bg-blue-700 rounded-full flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity"
                      data-testid={`add-to-timeline-${asset.id}`}
                    >
                      <svg className="w-3 h-3 text-white" fill="currentColor" viewBox="0 0 20 20">
                        <path fillRule="evenodd" d="M10 3a1 1 0 011 1v5h5a1 1 0 110 2h-5v5a1 1 0 11-2 0v-5H4a1 1 0 110-2h5V4a1 1 0 011-1z" clipRule="evenodd" />
                      </svg>
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Video Previewer Panel - Top Right */}
        <div className="flex-1 bg-black border-r border-gray-700 flex flex-col">
          <div className="p-4 bg-gray-800 border-b border-gray-700">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-lg font-semibold text-white">Video Previewer</h2>
                <p className="text-sm text-gray-400">
                  {selectedAsset ? selectedAsset.name : 'Select an asset to preview'}
                </p>
              </div>
              
              {/* Retouch Mode Toggle */}
              {selectedAsset && generatedVideoUrl && (
                <div className="flex items-center gap-3">
                  <button
                    onClick={handleRetouchToggle}
                    className={`px-4 py-2 rounded-lg transition-colors font-medium ${
                      retouchMode 
                        ? 'bg-orange-600 hover:bg-orange-700 text-white' 
                        : 'bg-gray-600 hover:bg-gray-700 text-gray-300'
                    }`}
                    data-testid="retouch-toggle"
                  >
                    {retouchMode ? 'Exit Retouch' : 'Retouch'}
                  </button>
                </div>
              )}
            </div>
            
            {/* Retouch Controls */}
            {retouchMode && (
              <div className="mt-4 p-3 bg-gray-700 rounded-lg">
                <div className="flex items-center gap-4 mb-3">
                  <div className="flex items-center gap-2">
                    <label className="text-sm text-gray-300">Brush Size:</label>
                    <input
                      type="range"
                      min="5"
                      max="50"
                      value={brushSize}
                      onChange={(e) => setBrushSize(parseInt(e.target.value))}
                      className="w-20"
                      data-testid="brush-size-slider"
                    />
                    <span className="text-xs text-gray-400 w-8">{brushSize}px</span>
                  </div>
                  
                  <button
                    onClick={clearMask}
                    className="px-3 py-1 bg-red-600 hover:bg-red-700 text-white rounded text-sm transition-colors"
                    data-testid="clear-mask-button"
                  >
                    Clear
                  </button>
                </div>
                
                <p className="text-xs text-gray-400">
                  Paint over areas you want to modify, then enter a description of your changes.
                </p>
              </div>
            )}
          </div>
          
          {/* Video Display Area */}
          <div className="flex-1 flex">
            {selectedAsset ? (
              <div className="flex w-full">
                {/* Video Preview Area */}
                <div className="flex-1 flex items-center justify-center bg-black relative">
                  {generatedVideoUrl ? (
                    <div className="w-full max-w-3xl aspect-video bg-gray-900 rounded-lg border border-gray-600 flex items-center justify-center relative">
                      {retouchMode ? (
                        /* Retouch Canvas Mode */
                        <div className="relative w-full h-full rounded-lg overflow-hidden">
                          {/* Main canvas for displaying the frame */}
                          <canvas
                            ref={canvasRef}
                            className="absolute inset-0 w-full h-full bg-gray-800"
                            data-testid="retouch-canvas"
                          />
                          
                          {/* Mask canvas for brush painting */}
                          <canvas
                            ref={maskCanvasRef}
                            className="absolute inset-0 w-full h-full cursor-crosshair"
                            style={{ 
                              mixBlendMode: 'multiply',
                              opacity: 0.7,
                              cursor: retouchMode ? 'crosshair' : 'default'
                            }}
                            onMouseDown={startDrawing}
                            onMouseMove={draw}
                            onMouseUp={stopDrawing}
                            onMouseLeave={stopDrawing}
                            data-testid="mask-canvas"
                          />
                          
                          {/* Brush preview cursor */}
                          <div 
                            className="pointer-events-none absolute border border-white rounded-full"
                            style={{
                              width: brushSize,
                              height: brushSize,
                              transform: 'translate(-50%, -50%)',
                              left: '50%',
                              top: '50%'
                            }}
                          />
                        </div>
                      ) : (
                        /* Regular video display */
                        <div className="text-center p-8">
                          <div className="w-16 h-16 mx-auto mb-4 bg-green-700 rounded-full flex items-center justify-center">
                            <svg className="w-8 h-8 text-white" fill="currentColor" viewBox="0 0 20 20">
                              <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM9.555 7.168A1 1 0 008 8v4a1 1 0 001.555.832l3-2a1 1 0 000-1.664l-3-2z" clipRule="evenodd" />
                            </svg>
                          </div>
                          <h3 className="text-lg font-medium text-white mb-2">Video Generated!</h3>
                          <p className="text-sm text-gray-400 mb-4">
                            Video clip has been generated successfully. Click "Retouch" to modify frames.
                          </p>
                          <a
                            href={generatedVideoUrl}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="px-4 py-2 bg-green-600 hover:bg-green-700 text-white rounded-lg transition-colors"
                          >
                            View Video
                          </a>
                        </div>
                      )}
                    </div>
                  ) : (
                    <div className="w-full max-w-3xl aspect-video bg-gray-900 rounded-lg border border-gray-600 flex items-center justify-center">
                      <div className="text-center p-8">
                        <div className="w-16 h-16 mx-auto mb-4 bg-gray-700 rounded-full flex items-center justify-center">
                          <svg className="w-8 h-8 text-gray-400" fill="currentColor" viewBox="0 0 20 20">
                            <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM9.555 7.168A1 1 0 008 8v4a1 1 0 001.555.832l3-2a1 1 0 000-1.664l-3-2z" clipRule="evenodd" />
                          </svg>
                        </div>
                        <h3 className="text-lg font-medium text-white mb-2">{selectedAsset.name}</h3>
                        <p className="text-sm text-gray-400 mb-4 max-w-md">
                          Configure AI Director Controls and generate video clip to see the rendered content.
                        </p>
                      </div>
                    </div>
                  )}
                  
                  {/* Prompt Input Modal */}
                  {showPromptInput && (
                    <div className="absolute inset-0 bg-black bg-opacity-75 flex items-center justify-center z-50">
                      <div className="bg-gray-800 p-6 rounded-lg border border-gray-600 max-w-md w-full mx-4">
                        <h3 className="text-lg font-semibold text-white mb-4">Describe Your Changes</h3>
                        <textarea
                          value={retouchPrompt}
                          onChange={(e) => setRetouchPrompt(e.target.value)}
                          placeholder="Describe what you want to change in the masked area..."
                          className="w-full h-32 px-3 py-2 bg-gray-700 border border-gray-600 rounded-lg text-white resize-none focus:outline-none focus:border-blue-500"
                          data-testid="retouch-prompt-input"
                        />
                        <div className="flex gap-3 mt-4">
                          <button
                            onClick={handleInpaint}
                            disabled={!retouchPrompt.trim() || isInpainting}
                            className="flex-1 py-2 px-4 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 disabled:cursor-not-allowed text-white rounded-lg transition-colors font-medium"
                            data-testid="inpaint-submit-button"
                          >
                            {isInpainting ? (
                              <div className="flex items-center justify-center gap-2">
                                <svg className="animate-spin w-4 h-4" fill="none" viewBox="0 0 24 24">
                                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                                  <path className="opacity-75" fill="currentColor" d="m4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                                </svg>
                                Inpainting...
                              </div>
                            ) : (
                              'Apply Changes'
                            )}
                          </button>
                          <button
                            onClick={() => {
                              setShowPromptInput(false)
                              setRetouchPrompt('')
                            }}
                            className="px-4 py-2 bg-gray-600 hover:bg-gray-700 text-white rounded-lg transition-colors"
                            data-testid="cancel-prompt-button"
                          >
                            Cancel
                          </button>
                        </div>
                      </div>
                    </div>
                  )}
                </div>

                {/* AI Director Controls Panel */}
                <div className="w-80 bg-gray-800 border-l border-gray-700 p-4 overflow-auto">
                  <h3 className="text-lg font-semibold text-white mb-4">AI Director Controls</h3>
                  
                  <div className="space-y-4">
                    {/* Camera Movement */}
                    <div>
                      <label className="block text-sm font-medium text-gray-300 mb-2">
                        Camera Movement
                      </label>
                      <select
                        value={directorControls.camera_movement}
                        onChange={(e) => handleDirectorControlChange('camera_movement', e.target.value)}
                        className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded-lg text-white focus:outline-none focus:border-blue-500"
                        data-testid="camera-movement-select"
                      >
                        <option value="">Select movement...</option>
                        <option value="static">Static</option>
                        <option value="zoom in">Zoom In</option>
                        <option value="zoom out">Zoom Out</option>
                        <option value="pan left">Pan Left</option>
                        <option value="pan right">Pan Right</option>
                        <option value="tilt up">Tilt Up</option>
                        <option value="tilt down">Tilt Down</option>
                        <option value="dolly forward">Dolly Forward</option>
                        <option value="dolly backward">Dolly Backward</option>
                        <option value="orbit around">Orbit Around</option>
                      </select>
                    </div>

                    {/* Camera Angle */}
                    <div>
                      <label className="block text-sm font-medium text-gray-300 mb-2">
                        Camera Angle
                      </label>
                      <select
                        value={directorControls.angle}
                        onChange={(e) => handleDirectorControlChange('angle', e.target.value)}
                        className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded-lg text-white focus:outline-none focus:border-blue-500"
                        data-testid="camera-angle-select"
                      >
                        <option value="">Select angle...</option>
                        <option value="wide shot">Wide Shot</option>
                        <option value="medium shot">Medium Shot</option>
                        <option value="close-up">Close-up</option>
                        <option value="extreme close-up">Extreme Close-up</option>
                        <option value="bird's eye view">Bird's Eye View</option>
                        <option value="worm's eye view">Worm's Eye View</option>
                        <option value="high angle">High Angle</option>
                        <option value="low angle">Low Angle</option>
                        <option value="eye level">Eye Level</option>
                        <option value="over the shoulder">Over the Shoulder</option>
                      </select>
                    </div>

                    {/* Lighting */}
                    <div>
                      <label className="block text-sm font-medium text-gray-300 mb-2">
                        Lighting
                      </label>
                      <select
                        value={directorControls.lighting}
                        onChange={(e) => handleDirectorControlChange('lighting', e.target.value)}
                        className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded-lg text-white focus:outline-none focus:border-blue-500"
                        data-testid="lighting-select"
                      >
                        <option value="">Select lighting...</option>
                        <option value="natural daylight">Natural Daylight</option>
                        <option value="golden hour">Golden Hour</option>
                        <option value="blue hour">Blue Hour</option>
                        <option value="dramatic shadows">Dramatic Shadows</option>
                        <option value="soft diffused">Soft Diffused</option>
                        <option value="harsh direct">Harsh Direct</option>
                        <option value="backlit">Backlit</option>
                        <option value="rim lighting">Rim Lighting</option>
                        <option value="low key">Low Key</option>
                        <option value="high key">High Key</option>
                        <option value="warm tones">Warm Tones</option>
                        <option value="cool tones">Cool Tones</option>
                      </select>
                    </div>

                    {/* Style Reference */}
                    <div>
                      <label className="block text-sm font-medium text-gray-300 mb-2">
                        Style Reference
                      </label>
                      <textarea
                        value={directorControls.style_reference}
                        onChange={(e) => handleDirectorControlChange('style_reference', e.target.value)}
                        placeholder="Additional style instructions, mood, or reference descriptions..."
                        className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded-lg text-white focus:outline-none focus:border-blue-500 resize-none"
                        rows={3}
                        data-testid="style-reference-input"
                      />
                    </div>

                    {/* Generate Button */}
                    <button
                      onClick={handleGenerateClip}
                      disabled={isGenerating}
                      className="w-full py-3 px-4 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 disabled:cursor-not-allowed text-white rounded-lg transition-colors font-medium"
                      data-testid="generate-clip-button"
                    >
                      {isGenerating ? (
                        <div className="flex items-center justify-center gap-2">
                          <svg className="animate-spin w-4 h-4" fill="none" viewBox="0 0 24 24">
                            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                          </svg>
                          Generating...
                        </div>
                      ) : (
                        '🎬 Generate Clip'
                      )}
                    </button>

                    {/* Suggest Soundtrack Button */}
                    <button
                      onClick={handleSuggestSoundtrack}
                      disabled={isSuggestingSoundtrack}
                      className="w-full py-2 px-4 bg-purple-600 hover:bg-purple-700 disabled:bg-gray-600 disabled:cursor-not-allowed text-white rounded-lg transition-colors font-medium"
                      data-testid="suggest-soundtrack-button"
                    >
                      {isSuggestingSoundtrack ? (
                        <div className="flex items-center justify-center gap-2">
                          <svg className="animate-spin w-4 h-4" fill="none" viewBox="0 0 24 24">
                            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                          </svg>
                          Analyzing...
                        </div>
                      ) : (
                        '🎵 Suggest Soundtrack'
                      )}
                    </button>

                    {/* Soundtrack Suggestions */}
                    {soundtrackSuggestions && (
                      <div className="p-3 bg-gray-700 rounded-lg border border-purple-500">
                        <h4 className="text-sm font-medium text-purple-300 mb-2">Soundtrack Suggestions</h4>
                        <div className="space-y-2 text-xs text-gray-300">
                          <div>
                            <span className="font-medium">Genre:</span> {soundtrackSuggestions.genre}
                          </div>
                          <div>
                            <span className="font-medium">Mood:</span> {soundtrackSuggestions.mood}
                          </div>
                          <div>
                            <span className="font-medium">Tempo:</span> {soundtrackSuggestions.tempo}
                          </div>
                          <div>
                            <span className="font-medium">Instruments:</span> {soundtrackSuggestions.instruments?.join(', ')}
                          </div>
                          {soundtrackSuggestions.description && (
                            <div>
                              <span className="font-medium">Style:</span> {soundtrackSuggestions.description}
                            </div>
                          )}
                        </div>
                      </div>
                    )}

                    {/* Asset Info */}
                    <div className="pt-4 border-t border-gray-700">
                      <h4 className="text-sm font-medium text-gray-300 mb-2">Source Scene</h4>
                      <p className="text-xs text-gray-400 line-clamp-3">
                        {selectedAsset.content}
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            ) : (
              <div className="flex-1 flex items-center justify-center">
                <div className="text-center text-gray-500">
                  <div className="w-20 h-20 mx-auto mb-4 bg-gray-800 rounded-full flex items-center justify-center">
                    <svg className="w-10 h-10 text-gray-600" fill="currentColor" viewBox="0 0 20 20">
                      <path d="M2 6a2 2 0 012-2h6l2 2h6a2 2 0 012 2v6a2 2 0 01-2 2H4a2 2 0 01-2-2V6z" />
                    </svg>
                  </div>
                  <p className="text-lg">Select an asset from the browser</p>
                </div>
              </div>
            )}
            
            {/* Playback Controls Overlay */}
            {selectedAsset && generatedVideoUrl && (
              <div className="absolute bottom-4 left-4 right-80 bg-gray-900 bg-opacity-90 rounded-lg p-4">
                <div className="flex items-center gap-4">
                  <button
                    onClick={handlePlay}
                    className="w-10 h-10 bg-blue-600 hover:bg-blue-700 rounded-full flex items-center justify-center transition-colors"
                    data-testid="play-pause-button"
                  >
                    {isPlaying ? (
                      <svg className="w-5 h-5 text-white" fill="currentColor" viewBox="0 0 20 20">
                        <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zM7 8a1 1 0 012 0v4a1 1 0 11-2 0V8zm5-1a1 1 0 00-1 1v4a1 1 0 002 0V8a1 1 0 00-1-1z" clipRule="evenodd" />
                      </svg>
                    ) : (
                      <svg className="w-5 h-5 text-white ml-0.5" fill="currentColor" viewBox="0 0 20 20">
                        <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM9.555 7.168A1 1 0 008 8v4a1 1 0 001.555.832l3-2a1 1 0 000-1.664l-3-2z" clipRule="evenodd" />
                      </svg>
                    )}
                  </button>
                  
                  <div className="flex-1">
                    <input
                      type="range"
                      min="0"
                      max={duration}
                      value={currentTime}
                      onChange={(e) => handleTimeChange(Number(e.target.value))}
                      className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer"
                      data-testid="timeline-scrubber"
                    />
                  </div>
                  
                  <div className="text-sm text-gray-300 font-mono">
                    {Math.floor(currentTime / 60).toString().padStart(2, '0')}:
                    {Math.floor(currentTime % 60).toString().padStart(2, '0')} / 
                    {Math.floor(duration / 60).toString().padStart(2, '0')}:
                    {Math.floor(duration % 60).toString().padStart(2, '0')}
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Timeline Panel - Bottom */}
      <div className="h-80 bg-gray-800 border-t border-gray-700 flex flex-col">
        <div className="flex items-center justify-between p-4 border-b border-gray-700">
          <h2 className="text-lg font-semibold text-white">Timeline</h2>
          
          {/* Timeline Controls */}
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2">
              <span className="text-sm text-gray-400">Zoom:</span>
              <input
                type="range"
                min="0.1"
                max="5"
                step="0.1"
                value={zoom}
                onChange={(e) => handleZoomChange(Number(e.target.value))}
                className="w-20 h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer"
                data-testid="timeline-zoom"
              />
              <span className="text-sm text-gray-300 font-mono w-8">{zoom.toFixed(1)}x</span>
            </div>
            
            <button className="px-3 py-1 bg-gray-700 hover:bg-gray-600 text-white rounded text-sm transition-colors">
              Clear All
            </button>
          </div>
        </div>
        
        <div className="flex-1 overflow-auto">
          <div className="flex">
            {/* Track Labels */}
            <div className="w-32 bg-gray-900 border-r border-gray-700">
              {timeline.map((track, index) => (
                <div
                  key={track.id}
                  className={`h-16 border-b border-gray-700 flex items-center px-4 cursor-pointer transition-colors ${
                    selectedTrack === index ? 'bg-blue-600' : 'hover:bg-gray-800'
                  }`}
                  onClick={() => setSelectedTrack(index)}
                  data-testid={`track-label-${track.id}`}
                >
                  <div className="text-sm font-medium text-white truncate">
                    {track.name}
                  </div>
                </div>
              ))}
            </div>
            
            {/* Timeline Tracks */}
            <div 
              className="flex-1 relative"
              onMouseMove={isDragging ? handleTrimDrag : undefined}
              onMouseUp={isDragging ? handleTrimEnd : undefined}
              onMouseLeave={isDragging ? handleTrimEnd : undefined}
            >
              {/* Timeline Ruler */}
              <div className="h-8 bg-gray-900 border-b border-gray-700 relative">
                {/* Time markers */}
                {Array.from({ length: 21 }, (_, i) => (
                  <div
                    key={i}
                    className="absolute top-0 h-full border-l border-gray-600"
                    style={{ left: `${i * 5 * zoom}%` }}
                  >
                    <span className="absolute top-1 left-1 text-xs text-gray-400">
                      {i * 5}s
                    </span>
                  </div>
                ))}
              </div>
              
              {/* Tracks Container */}
              <div className="relative">
                {timeline.map((track, trackIndex) => (
                  <div
                    key={track.id}
                    className="h-16 border-b border-gray-700 relative bg-gray-800"
                    data-testid={`timeline-track-${track.id}`}
                  >
                    {/* Track Clips with Transition Buttons */}
                    {track.clips.map((clip, clipIndex) => (
                      <div key={`clip-group-${clip.id}`}>
                        {/* Clip */}
                        <div
                          className={`absolute top-2 bottom-2 rounded border flex items-center px-2 cursor-pointer transition-colors group ${
                            clip.type === 'transition' 
                              ? 'bg-green-600 border-green-500 hover:bg-green-700'
                              : 'bg-blue-600 border-blue-500 hover:bg-blue-700'
                          } ${dragClipId === clip.id ? 'ring-2 ring-yellow-400' : ''}`}
                          style={{
                            left: `${(clip.start || clip.startTime || clipIndex * 10) * zoom * 2}%`,
                            width: `${((clip.duration || 5) - (clip.trim_start || 0) - (clip.trim_end || 0)) * zoom * 2}%`
                          }}
                          data-testid={`clip-${clip.id}`}
                          onClick={() => handleTimelineClipSelect(clip)}
                        >
                          {/* Start trim handle */}
                          <div
                            className="absolute left-0 top-0 bottom-0 w-2 bg-yellow-400 opacity-0 group-hover:opacity-80 cursor-ew-resize transition-opacity z-30"
                            onMouseDown={(e) => handleTrimStart(clip.id, 'start', e)}
                            title="Drag to trim start"
                            data-testid={`trim-handle-start-${clip.id}`}
                          />
                          
                          {/* Clip content */}
                          <div className="flex-1 flex items-center px-1 relative">
                            <span className="text-xs text-white truncate font-medium">
                              {clip.name}
                            </span>
                            {/* Show trim info when dragging */}
                            {dragClipId === clip.id && (
                              <div className="absolute top-full left-0 mt-1 text-xs text-yellow-200 bg-gray-900 px-2 py-1 rounded whitespace-nowrap z-50">
                                Trim: {(clip.trim_start || 0).toFixed(1)}s - {(clip.trim_end || 0).toFixed(1)}s
                              </div>
                            )}
                          </div>
                          
                          {/* End trim handle */}
                          <div
                            className="absolute right-0 top-0 bottom-0 w-2 bg-yellow-400 opacity-0 group-hover:opacity-80 cursor-ew-resize transition-opacity z-30"
                            onMouseDown={(e) => handleTrimStart(clip.id, 'end', e)}
                            title="Drag to trim end"
                            data-testid={`trim-handle-end-${clip.id}`}
                          />
                        </div>

                        {/* Transition Button (between clips) */}
                        {clipIndex < track.clips.length - 1 && (
                          <div
                            className="absolute top-6 w-8 h-8 flex items-center justify-center z-20"
                            style={{
                              left: `${((clip.start || clip.startTime || clipIndex * 10) + (clip.duration || 5)) * zoom * 2}%`,
                              transform: 'translateX(-50%)'
                            }}
                          >
                            <button
                              onClick={() => handleGenerateTransition(clip, track.clips[clipIndex + 1], track.id)}
                              disabled={isGeneratingTransition}
                              className="w-6 h-6 bg-yellow-500 hover:bg-yellow-600 disabled:bg-gray-500 text-white rounded-full flex items-center justify-center text-sm font-bold transition-colors shadow-lg border-2 border-gray-800"
                              data-testid={`transition-button-${clip.id}`}
                              title="Generate Transition"
                            >
                              {isGeneratingTransition && transitionPair?.clip1 === clip.name ? (
                                <svg className="animate-spin w-3 h-3" fill="none" viewBox="0 0 24 24">
                                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                                </svg>
                              ) : (
                                '+'
                              )}
                            </button>
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                ))}
              </div>
              
              {/* Playhead */}
              <div
                className="absolute top-0 bottom-0 w-0.5 bg-red-500 pointer-events-none z-10"
                style={{ left: `${currentTime * zoom * 2}%` }}
                data-testid="timeline-playhead"
              >
                <div className="absolute top-0 -left-1 w-3 h-3 bg-red-500 transform rotate-45" />
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Clip Properties Panel */}
      {showClipProperties && selectedTimelineClip && (
        <div className="fixed inset-y-0 right-0 w-80 bg-gray-800 border-l border-gray-700 z-50 overflow-auto">
          <div className="p-4">
            {/* Panel Header */}
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-white">Clip Properties</h3>
              <button
                onClick={() => setShowClipProperties(false)}
                className="text-gray-400 hover:text-white transition-colors"
                data-testid="close-clip-properties"
              >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            {/* Clip Info */}
            <div className="mb-6 p-3 bg-gray-700 rounded-lg">
              <h4 className="font-medium text-white mb-2">{selectedTimelineClip.name || 'Untitled Clip'}</h4>
              <div className="text-sm text-gray-300 space-y-1">
                <div>Duration: {((selectedTimelineClip.duration || 5) - (selectedTimelineClip.trim_start || 0) - (selectedTimelineClip.trim_end || 0)).toFixed(1)}s</div>
                <div>Track: {selectedTimelineClip.track || 'Video 1'}</div>
                <div>Position: {(selectedTimelineClip.start || selectedTimelineClip.startTime || 0).toFixed(1)}s</div>
              </div>
            </div>

            {/* Speed Control */}
            <div className="mb-6">
              <h4 className="text-sm font-semibold text-white mb-3">Speed</h4>
              <div className="space-y-3">
                <div className="flex items-center gap-3">
                  <label className="text-sm text-gray-300 w-12">Speed:</label>
                  <input
                    type="range"
                    min="0.1"
                    max="3.0"
                    step="0.1"
                    value={clipProperties.speed}
                    onChange={(e) => handleClipPropertyChange('speed', parseFloat(e.target.value))}
                    className="flex-1 h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer"
                    data-testid="speed-slider"
                  />
                  <input
                    type="number"
                    min="0.1"
                    max="3.0"
                    step="0.1"
                    value={clipProperties.speed}
                    onChange={(e) => handleClipPropertyChange('speed', parseFloat(e.target.value))}
                    className="w-16 px-2 py-1 bg-gray-700 border border-gray-600 rounded text-white text-sm"
                    data-testid="speed-input"
                  />
                </div>
                <div className="flex gap-2">
                  <button
                    onClick={() => handleClipPropertyChange('speed', 0.5)}
                    className="px-2 py-1 bg-gray-700 hover:bg-gray-600 text-white rounded text-xs"
                  >
                    0.5x
                  </button>
                  <button
                    onClick={() => handleClipPropertyChange('speed', 1.0)}
                    className="px-2 py-1 bg-gray-700 hover:bg-gray-600 text-white rounded text-xs"
                  >
                    1.0x
                  </button>
                  <button
                    onClick={() => handleClipPropertyChange('speed', 2.0)}
                    className="px-2 py-1 bg-gray-700 hover:bg-gray-600 text-white rounded text-xs"
                  >
                    2.0x
                  </button>
                </div>
              </div>
            </div>

            {/* Color Correction */}
            <div className="mb-6">
              <h4 className="text-sm font-semibold text-white mb-3">Color Correction</h4>
              <div className="space-y-4">
                {/* Brightness */}
                <div className="flex items-center gap-3">
                  <label className="text-sm text-gray-300 w-20">Brightness:</label>
                  <input
                    type="range"
                    min="-100"
                    max="100"
                    value={clipProperties.filters.brightness}
                    onChange={(e) => handleClipPropertyChange('filters.brightness', parseInt(e.target.value))}
                    className="flex-1 h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer"
                    data-testid="brightness-slider"
                  />
                  <span className="text-sm text-gray-300 w-8 text-right">{clipProperties.filters.brightness}</span>
                </div>

                {/* Contrast */}
                <div className="flex items-center gap-3">
                  <label className="text-sm text-gray-300 w-20">Contrast:</label>
                  <input
                    type="range"
                    min="-100"
                    max="100"
                    value={clipProperties.filters.contrast}
                    onChange={(e) => handleClipPropertyChange('filters.contrast', parseInt(e.target.value))}
                    className="flex-1 h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer"
                    data-testid="contrast-slider"
                  />
                  <span className="text-sm text-gray-300 w-8 text-right">{clipProperties.filters.contrast}</span>
                </div>

                {/* Saturation */}
                <div className="flex items-center gap-3">
                  <label className="text-sm text-gray-300 w-20">Saturation:</label>
                  <input
                    type="range"
                    min="-100"
                    max="100"
                    value={clipProperties.filters.saturation}
                    onChange={(e) => handleClipPropertyChange('filters.saturation', parseInt(e.target.value))}
                    className="flex-1 h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer"
                    data-testid="saturation-slider"
                  />
                  <span className="text-sm text-gray-300 w-8 text-right">{clipProperties.filters.saturation}</span>
                </div>

                {/* Hue */}
                <div className="flex items-center gap-3">
                  <label className="text-sm text-gray-300 w-20">Hue:</label>
                  <input
                    type="range"
                    min="-180"
                    max="180"
                    value={clipProperties.filters.hue}
                    onChange={(e) => handleClipPropertyChange('filters.hue', parseInt(e.target.value))}
                    className="flex-1 h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer"
                    data-testid="hue-slider"
                  />
                  <span className="text-sm text-gray-300 w-8 text-right">{clipProperties.filters.hue}</span>
                </div>

                {/* Reset Button */}
                <button
                  onClick={() => {
                    const resetFilters = { brightness: 0, contrast: 0, saturation: 0, hue: 0 }
                    setClipProperties(prev => ({ ...prev, filters: resetFilters }))
                    handleClipPropertyChange('filters.brightness', 0)
                    handleClipPropertyChange('filters.contrast', 0)
                    handleClipPropertyChange('filters.saturation', 0)
                    handleClipPropertyChange('filters.hue', 0)
                  }}
                  className="w-full px-3 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded text-sm transition-colors"
                  data-testid="reset-filters"
                >
                  Reset All Filters
                </button>
              </div>
            </div>

            {/* Keyframes Editor */}
            <div className="mb-6">
              <div className="flex items-center justify-between mb-3">
                <h4 className="text-sm font-semibold text-white">Keyframes</h4>
                <button
                  onClick={() => setShowAddKeyframe(true)}
                  className="px-3 py-1 bg-blue-600 hover:bg-blue-700 text-white rounded text-xs transition-colors"
                  data-testid="add-keyframe-button"
                >
                  + Add
                </button>
              </div>
              
              {/* Keyframe Timeline */}
              <div className="bg-gray-700 rounded-lg p-3">
                {/* Timeline Header */}
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-2">
                    <label className="text-xs text-gray-300">Time:</label>
                    <input
                      type="range"
                      min="0"
                      max={selectedTimelineClip ? (selectedTimelineClip.duration || 5) : 5}
                      step="0.1"
                      value={currentPlayheadTime}
                      onChange={(e) => setCurrentPlayheadTime(parseFloat(e.target.value))}
                      className="w-20 h-1 bg-gray-600 rounded-lg appearance-none cursor-pointer"
                      data-testid="keyframe-timeline-slider"
                    />
                    <span className="text-xs text-gray-400 w-8">{currentPlayheadTime.toFixed(1)}s</span>
                  </div>
                  
                  <div className="flex items-center gap-2">
                    <label className="text-xs text-gray-300">Property:</label>
                    <select
                      value={selectedKeyframeProperty}
                      onChange={(e) => setSelectedKeyframeProperty(e.target.value)}
                      className="px-2 py-1 bg-gray-600 border border-gray-500 rounded text-xs text-white"
                      data-testid="keyframe-property-select"
                    >
                      <option value="scale">Scale</option>
                      <option value="position">Position</option>
                      <option value="opacity">Opacity</option>
                    </select>
                  </div>
                </div>
                
                {/* Current Property Value Display */}
                <div className="mb-4 p-2 bg-gray-600 rounded">
                  <div className="text-xs text-gray-300 mb-1">Current Value at {currentPlayheadTime.toFixed(1)}s:</div>
                  <div className="text-sm text-white">
                    {selectedKeyframeProperty === 'position' ? (
                      `X: ${getCurrentKeyframeValue('position').x}, Y: ${getCurrentKeyframeValue('position').y}`
                    ) : (
                      getCurrentKeyframeValue(selectedKeyframeProperty)
                    )}
                  </div>
                </div>
                
                {/* Keyframes List */}
                <div className="space-y-2 max-h-40 overflow-y-auto">
                  {clipProperties.keyframes && clipProperties.keyframes.length > 0 ? (
                    clipProperties.keyframes
                      .sort((a, b) => a.timestamp - b.timestamp)
                      .map((keyframe) => (
                        <div key={keyframe.id} className="flex items-center justify-between text-sm text-gray-300 bg-gray-600 p-2 rounded">
                          <div className="flex items-center gap-3">
                            <span className="text-blue-400 font-mono text-xs">{keyframe.timestamp.toFixed(1)}s</span>
                            <span className="text-xs text-yellow-400 uppercase">{keyframe.property}</span>
                            <span className="text-xs text-gray-300">
                              {keyframe.property === 'position' 
                                ? `X:${keyframe.value.x}, Y:${keyframe.value.y}`
                                : keyframe.value
                              }
                            </span>
                          </div>
                          <div className="flex items-center gap-1">
                            <button
                              onClick={() => {
                                setCurrentPlayheadTime(keyframe.timestamp)
                                setSelectedKeyframeProperty(keyframe.property)
                              }}
                              className="px-2 py-1 bg-blue-600 hover:bg-blue-700 text-white rounded text-xs transition-colors"
                              data-testid={`edit-keyframe-${keyframe.id}`}
                            >
                              Edit
                            </button>
                            <button
                              onClick={() => removeKeyframe(keyframe.id)}
                              className="px-2 py-1 bg-red-600 hover:bg-red-700 text-white rounded text-xs transition-colors"
                              data-testid={`remove-keyframe-${keyframe.id}`}
                            >
                              Remove
                            </button>
                          </div>
                        </div>
                      ))
                  ) : (
                    <div className="text-center py-4">
                      <div className="text-gray-400 text-sm mb-2">No keyframes added</div>
                      <div className="text-xs text-gray-500">Add keyframes to animate clip properties over time</div>
                    </div>
                  )}
                </div>
              </div>
            </div>

            {/* Transform Controls */}
            <div className="mb-6">
              <h4 className="text-sm font-semibold text-white mb-3">Transform</h4>
              <div className="space-y-3">
                <div className="grid grid-cols-2 gap-3 text-sm">
                  <div>
                    <label className="text-gray-300 mb-1 block">Position X:</label>
                    <input
                      type="number"
                      defaultValue="0"
                      className="w-full px-2 py-1 bg-gray-700 border border-gray-600 rounded text-white text-sm"
                      data-testid="position-x"
                    />
                  </div>
                  <div>
                    <label className="text-gray-300 mb-1 block">Position Y:</label>
                    <input
                      type="number"
                      defaultValue="0"
                      className="w-full px-2 py-1 bg-gray-700 border border-gray-600 rounded text-white text-sm"
                      data-testid="position-y"
                    />
                  </div>
                  <div>
                    <label className="text-gray-300 mb-1 block">Scale X:</label>
                    <input
                      type="number"
                      defaultValue="1"
                      step="0.1"
                      className="w-full px-2 py-1 bg-gray-700 border border-gray-600 rounded text-white text-sm"
                      data-testid="scale-x"
                    />
                  </div>
                  <div>
                    <label className="text-gray-300 mb-1 block">Scale Y:</label>
                    <input
                      type="number"
                      defaultValue="1"
                      step="0.1"
                      className="w-full px-2 py-1 bg-gray-700 border border-gray-600 rounded text-white text-sm"
                      data-testid="scale-y"
                    />
                  </div>
                  <div className="col-span-2">
                    <label className="text-gray-300 mb-1 block">Rotation:</label>
                    <input
                      type="number"
                      defaultValue="0"
                      className="w-full px-2 py-1 bg-gray-700 border border-gray-600 rounded text-white text-sm"
                      data-testid="rotation"
                    />
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
      
      {/* Add Keyframe Modal */}
      {showAddKeyframe && (
        <div className="fixed inset-0 bg-black bg-opacity-75 flex items-center justify-center z-50">
          <div className="bg-gray-800 p-6 rounded-lg border border-gray-600 max-w-md w-full mx-4">
            <h3 className="text-lg font-semibold text-white mb-4">Add Keyframe</h3>
            
            <div className="space-y-4">
              {/* Timestamp Input */}
              <div>
                <label className="block text-sm text-gray-300 mb-2">Timestamp (seconds)</label>
                <input
                  type="number"
                  min="0"
                  max={selectedTimelineClip ? (selectedTimelineClip.duration || 5) : 5}
                  step="0.1"
                  value={currentPlayheadTime}
                  onChange={(e) => setCurrentPlayheadTime(parseFloat(e.target.value))}
                  className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded text-white"
                  data-testid="keyframe-timestamp-input"
                />
              </div>
              
              {/* Property Selection */}
              <div>
                <label className="block text-sm text-gray-300 mb-2">Property</label>
                <select
                  value={selectedKeyframeProperty}
                  onChange={(e) => setSelectedKeyframeProperty(e.target.value)}
                  className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded text-white"
                  data-testid="add-keyframe-property-select"
                >
                  <option value="scale">Scale</option>
                  <option value="position">Position</option>
                  <option value="opacity">Opacity</option>
                </select>
              </div>
              
              {/* Value Inputs */}
              {selectedKeyframeProperty === 'position' ? (
                <div>
                  <label className="block text-sm text-gray-300 mb-2">Position</label>
                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <input
                        type="number"
                        placeholder="X"
                        id="keyframe-x"
                        className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded text-white"
                        data-testid="keyframe-position-x"
                      />
                    </div>
                    <div>
                      <input
                        type="number"
                        placeholder="Y"
                        id="keyframe-y"
                        className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded text-white"
                        data-testid="keyframe-position-y"
                      />
                    </div>
                  </div>
                </div>
              ) : (
                <div>
                  <label className="block text-sm text-gray-300 mb-2">
                    {selectedKeyframeProperty === 'scale' ? 'Scale (1.0 = 100%)' : 'Opacity (0.0 - 1.0)'}
                  </label>
                  <input
                    type="number"
                    min={selectedKeyframeProperty === 'opacity' ? '0' : '0.1'}
                    max={selectedKeyframeProperty === 'opacity' ? '1' : '3'}
                    step="0.1"
                    defaultValue={selectedKeyframeProperty === 'opacity' ? '1.0' : '1.0'}
                    id="keyframe-value"
                    className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded text-white"
                    data-testid="keyframe-value-input"
                  />
                </div>
              )}
            </div>
            
            <div className="flex gap-3 mt-6">
              <button
                onClick={() => {
                  let value
                  if (selectedKeyframeProperty === 'position') {
                    value = {
                      x: parseFloat(document.getElementById('keyframe-x').value) || 0,
                      y: parseFloat(document.getElementById('keyframe-y').value) || 0
                    }
                  } else {
                    value = parseFloat(document.getElementById('keyframe-value').value) || 1.0
                  }
                  addKeyframe(selectedKeyframeProperty, currentPlayheadTime, value)
                }}
                className="flex-1 py-2 px-4 bg-blue-600 hover:bg-blue-700 text-white rounded transition-colors font-medium"
                data-testid="confirm-add-keyframe"
              >
                Add Keyframe
              </button>
              <button
                onClick={() => setShowAddKeyframe(false)}
                className="px-4 py-2 bg-gray-600 hover:bg-gray-700 text-white rounded transition-colors"
                data-testid="cancel-add-keyframe"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default VideoEditorWorkspace