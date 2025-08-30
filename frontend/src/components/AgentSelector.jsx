import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'

const AgentSelector = () => {
  const [selectedAgentId, setSelectedAgentId] = useState(null)

  const { data: agents, isLoading, error } = useQuery({
    queryKey: ['agents'],
    queryFn: async () => {
      const apiUrl = window.location.hostname === 'localhost' 
        ? 'http://localhost:8000/api/agents'
        : `${window.location.protocol}//${window.location.hostname.replace('-00-', '-00-').replace('5173', '8000')}/api/agents`
      
      const response = await fetch(apiUrl)
      if (!response.ok) {
        throw new Error('Failed to fetch agents')
      }
      return response.json()
    }
  })

  const handleAgentSelect = (agentId) => {
    setSelectedAgentId(agentId === selectedAgentId ? null : agentId)
  }

  if (isLoading) {
    return (
      <div className="container mx-auto px-4 py-8">
        <h2 className="text-2xl font-bold mb-6 text-gray-800">Select an AI Agent</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
          {[...Array(4)].map((_, index) => (
            <div
              key={index}
              className="bg-gray-200 rounded-xl shadow-md p-6 animate-pulse"
            >
              <div className="w-16 h-16 bg-gray-300 rounded-full mx-auto mb-4"></div>
              <div className="h-5 bg-gray-300 rounded mb-2"></div>
              <div className="h-4 bg-gray-300 rounded w-3/4 mx-auto"></div>
            </div>
          ))}
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="container mx-auto px-4 py-8">
        <h2 className="text-2xl font-bold mb-6 text-gray-800">Select an AI Agent</h2>
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
          Error loading agents: {error.message}
        </div>
      </div>
    )
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <h2 className="text-2xl font-bold mb-6 text-gray-800">Select an AI Agent</h2>
      
      {agents?.length === 0 ? (
        <div className="text-center py-12">
          <div className="text-gray-500 text-lg">No agents available</div>
          <p className="text-gray-400 mt-2">Create your first AI agent to get started!</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
          {agents?.map((agent) => (
            <div
              key={agent.id}
              onClick={() => handleAgentSelect(agent.id)}
              className={`
                relative bg-white rounded-xl shadow-md hover:shadow-xl 
                transition-all duration-300 cursor-pointer transform hover:scale-105
                border-2 p-6 text-center
                ${selectedAgentId === agent.id 
                  ? 'border-blue-500 bg-blue-50 ring-4 ring-blue-200' 
                  : 'border-transparent hover:border-gray-200'
                }
              `}
            >
              {/* Selection indicator */}
              {selectedAgentId === agent.id && (
                <div className="absolute top-3 right-3">
                  <div className="w-6 h-6 bg-blue-500 rounded-full flex items-center justify-center">
                    <svg className="w-4 h-4 text-white" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                    </svg>
                  </div>
                </div>
              )}

              {/* Agent Image */}
              <div className="mb-4">
                {agent.image_url ? (
                  <img
                    src={agent.image_url}
                    alt={agent.name}
                    className="w-16 h-16 rounded-full mx-auto object-cover border-2 border-gray-200"
                  />
                ) : (
                  <div className="w-16 h-16 rounded-full mx-auto bg-gradient-to-br from-purple-500 to-pink-500 flex items-center justify-center text-white text-xl font-bold border-2 border-gray-200">
                    {agent.name.charAt(0).toUpperCase()}
                  </div>
                )}
              </div>

              {/* Agent Name */}
              <h3 className="text-lg font-semibold text-gray-800 mb-2">
                {agent.name}
              </h3>

              {/* Agent Specialty */}
              <p className="text-sm text-gray-600 mb-3 min-h-[2rem]">
                {agent.specialty || agent.description || 'AI Assistant'}
              </p>

              {/* Model Badge */}
              <div className="flex justify-center">
                <span className="px-3 py-1 text-xs font-medium bg-gray-100 text-gray-800 rounded-full">
                  {agent.model_name}
                </span>
              </div>

              {/* Temperature indicator */}
              <div className="mt-2 flex items-center justify-center text-xs text-gray-500">
                <span className="mr-1">🌡️</span>
                <span>{agent.temperature}</span>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Selected agent info */}
      {selectedAgentId && (
        <div className="mt-8 p-4 bg-blue-50 border border-blue-200 rounded-lg">
          <h3 className="text-lg font-semibold text-blue-800 mb-2">Selected Agent</h3>
          <p className="text-blue-700">
            Agent ID: {selectedAgentId} - 
            {agents?.find(agent => agent.id === selectedAgentId)?.name}
          </p>
        </div>
      )}
    </div>
  )
}

export default AgentSelector