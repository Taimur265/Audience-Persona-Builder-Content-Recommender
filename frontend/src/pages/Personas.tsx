import { useEffect, useState } from 'react'
import { useChannelStore } from '../hooks/useChannel'
import { personasAPI } from '../services/api'
import { Persona } from '../types'
import PersonaCard from '../components/personas/PersonaCard'
import { PlusIcon, SparklesIcon } from '@heroicons/react/24/outline'

export default function Personas() {
  const { selectedChannel } = useChannelStore()
  const [personas, setPersonas] = useState<Persona[]>([])
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [selectedPersona, setSelectedPersona] = useState<Persona | null>(null)

  useEffect(() => {
    if (selectedChannel) {
      loadPersonas()
    }
  }, [selectedChannel])

  const loadPersonas = async () => {
    if (!selectedChannel) return
    setLoading(true)
    try {
      const response = await personasAPI.list(selectedChannel.id)
      setPersonas(response.data)
    } catch (error) {
      console.error('Failed to load personas:', error)
    }
    setLoading(false)
  }

  const generatePersonas = async () => {
    if (!selectedChannel) return
    setGenerating(true)
    try {
      const response = await personasAPI.generate(selectedChannel.id, 3)
      setPersonas(response.data)
    } catch (error) {
      console.error('Failed to generate personas:', error)
    }
    setGenerating(false)
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Audience Personas</h1>
          <p className="text-gray-600">
            AI-generated profiles of your audience segments
          </p>
        </div>
        <button
          onClick={generatePersonas}
          disabled={generating}
          className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
        >
          {generating ? (
            <>
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
              Generating...
            </>
          ) : (
            <>
              <SparklesIcon className="w-5 h-5 mr-2" />
              Generate Personas
            </>
          )}
        </button>
      </div>

      {personas.length === 0 ? (
        <div className="text-center py-12 bg-white rounded-lg">
          <UserIcon className="w-12 h-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">No Personas Yet</h3>
          <p className="text-gray-600 mb-4">
            Generate personas to understand your audience better
          </p>
          <button
            onClick={generatePersonas}
            disabled={generating}
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            Generate Now
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {personas.map((persona) => (
            <PersonaCard
              key={persona.id}
              persona={persona}
              onSelect={setSelectedPersona}
              isSelected={selectedPersona?.id === persona.id}
            />
          ))}
        </div>
      )}

      {/* Persona Detail Modal would go here */}
    </div>
  )
}

function UserIcon({ className }: { className?: string }) {
  return (
    <svg className={className} fill="none" viewBox="0 0 24 24" stroke="currentColor">
      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
    </svg>
  )
}
