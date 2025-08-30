import React, { useState } from 'react'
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
    { id: 4, name: 'Audio 2', clips: [] }
  ])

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
  }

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
            <h2 className="text-lg font-semibold text-white">Video Previewer</h2>
            <p className="text-sm text-gray-400">
              {selectedAsset ? selectedAsset.name : 'Select an asset to preview'}
            </p>
          </div>
          
          {/* Video Display Area */}
          <div className="flex-1 flex items-center justify-center relative">
            {selectedAsset ? (
              <div className="w-full max-w-4xl aspect-video bg-gray-900 rounded-lg border border-gray-600 flex items-center justify-center">
                <div className="text-center p-8">
                  <div className="w-16 h-16 mx-auto mb-4 bg-gray-700 rounded-full flex items-center justify-center">
                    <svg className="w-8 h-8 text-gray-400" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM9.555 7.168A1 1 0 008 8v4a1 1 0 001.555.832l3-2a1 1 0 000-1.664l-3-2z" clipRule="evenodd" />
                    </svg>
                  </div>
                  <h3 className="text-lg font-medium text-white mb-2">{selectedAsset.name}</h3>
                  <p className="text-sm text-gray-400 mb-4 max-w-md">
                    Video preview will appear here. Generate video clip to see the rendered content.
                  </p>
                  <button 
                    className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors"
                    data-testid="generate-video-clip"
                  >
                    Generate Video Clip
                  </button>
                </div>
              </div>
            ) : (
              <div className="text-center text-gray-500">
                <div className="w-20 h-20 mx-auto mb-4 bg-gray-800 rounded-full flex items-center justify-center">
                  <svg className="w-10 h-10 text-gray-600" fill="currentColor" viewBox="0 0 20 20">
                    <path d="M2 6a2 2 0 012-2h6l2 2h6a2 2 0 012 2v6a2 2 0 01-2 2H4a2 2 0 01-2-2V6z" />
                  </svg>
                </div>
                <p className="text-lg">Select an asset from the browser</p>
              </div>
            )}
            
            {/* Playback Controls Overlay */}
            {selectedAsset && (
              <div className="absolute bottom-4 left-4 right-4 bg-gray-900 bg-opacity-90 rounded-lg p-4">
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
            <div className="flex-1 relative">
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
                    {/* Track Clips */}
                    {track.clips.map((clip, clipIndex) => (
                      <div
                        key={clip.id}
                        className="absolute top-2 bottom-2 bg-blue-600 rounded border border-blue-500 flex items-center px-2 cursor-pointer hover:bg-blue-700 transition-colors"
                        style={{
                          left: `${clip.startTime * zoom * 2}%`,
                          width: `${clip.duration * zoom * 2}%`
                        }}
                        data-testid={`clip-${clip.id}`}
                      >
                        <span className="text-xs text-white truncate font-medium">
                          {clip.name}
                        </span>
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
    </div>
  )
}

export default VideoEditorWorkspace