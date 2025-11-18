import { Persona } from '../../types'

interface PersonaCardProps {
  persona: Persona
  onSelect: (persona: Persona) => void
  isSelected: boolean
}

export default function PersonaCard({ persona, onSelect, isSelected }: PersonaCardProps) {
  return (
    <div
      onClick={() => onSelect(persona)}
      className={`
        p-6 rounded-lg border-2 cursor-pointer transition-all bg-white
        ${isSelected
          ? 'border-blue-500 bg-blue-50'
          : 'border-gray-200 hover:border-gray-300'
        }
      `}
    >
      {/* Header */}
      <div className="flex items-center gap-4 mb-4">
        <div className="w-12 h-12 rounded-full bg-gradient-to-br from-blue-400 to-purple-500 flex items-center justify-center text-white font-bold">
          {persona.persona_name?.charAt(0) || 'P'}
        </div>
        <div>
          <h3 className="font-semibold text-lg">{persona.persona_name}</h3>
          <p className="text-sm text-gray-500">
            {persona.cluster_size_percentage?.toFixed(1)}% of audience
          </p>
        </div>
      </div>

      {/* Description */}
      <p className="text-sm text-gray-600 mb-4 line-clamp-2">
        {persona.persona_description}
      </p>

      {/* Demographics */}
      <div className="grid grid-cols-2 gap-2 mb-4 text-sm">
        <div>
          <span className="text-gray-500">Age:</span>
          <span className="ml-1 font-medium">{persona.age_range || 'N/A'}</span>
        </div>
        <div>
          <span className="text-gray-500">Gender:</span>
          <span className="ml-1 font-medium">{persona.primary_gender || 'N/A'}</span>
        </div>
        <div>
          <span className="text-gray-500">Device:</span>
          <span className="ml-1 font-medium">{persona.primary_devices?.[0] || 'N/A'}</span>
        </div>
        <div>
          <span className="text-gray-500">Location:</span>
          <span className="ml-1 font-medium">{persona.primary_locations?.[0] || 'N/A'}</span>
        </div>
      </div>

      {/* Interests */}
      <div className="mb-4">
        <p className="text-xs text-gray-500 mb-2">Interests</p>
        <div className="flex flex-wrap gap-1">
          {persona.interests?.slice(0, 4).map((interest, i) => (
            <span
              key={i}
              className="px-2 py-1 bg-gray-100 rounded-full text-xs"
            >
              {interest}
            </span>
          ))}
          {(persona.interests?.length || 0) > 4 && (
            <span className="px-2 py-1 text-xs text-gray-500">
              +{(persona.interests?.length || 0) - 4}
            </span>
          )}
        </div>
      </div>

      {/* Best posting time */}
      <div className="text-sm">
        <span className="text-gray-500">Best time:</span>
        <span className="ml-1 font-medium">
          {persona.preferred_posting_times?.[0]?.day || 'N/A'} at{' '}
          {persona.preferred_posting_times?.[0]?.time || 'N/A'}
        </span>
      </div>

      {/* Confidence score */}
      <div className="mt-4 pt-4 border-t">
        <div className="flex justify-between items-center">
          <span className="text-xs text-gray-500">Confidence</span>
          <div className="flex items-center gap-2">
            <div className="w-20 h-2 bg-gray-200 rounded-full overflow-hidden">
              <div
                className="h-full bg-green-500 rounded-full"
                style={{ width: `${(persona.confidence_score || 0) * 100}%` }}
              />
            </div>
            <span className="text-xs font-medium">
              {((persona.confidence_score || 0) * 100).toFixed(0)}%
            </span>
          </div>
        </div>
      </div>
    </div>
  )
}
