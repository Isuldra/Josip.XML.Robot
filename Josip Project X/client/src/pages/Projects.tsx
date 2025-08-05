import { Plus, Search, Filter, MoreVertical, FolderOpen } from 'lucide-react'
import { useState } from 'react'

const projects = [
  {
    id: 1,
    name: 'E-commerce Platform',
    description: 'Modern e-commerce platform with React and Node.js',
    status: 'In Progress',
    progress: 75,
    team: ['John Doe', 'Jane Smith', 'Mike Johnson'],
    lastUpdated: '2 hours ago',
  },
  {
    id: 2,
    name: 'Mobile App',
    description: 'Cross-platform mobile application using React Native',
    status: 'Planning',
    progress: 25,
    team: ['Sarah Wilson', 'Alex Brown'],
    lastUpdated: '1 day ago',
  },
  {
    id: 3,
    name: 'Dashboard Analytics',
    description: 'Real-time analytics dashboard with data visualization',
    status: 'Completed',
    progress: 100,
    team: ['David Lee', 'Emily Chen'],
    lastUpdated: '3 days ago',
  },
  {
    id: 4,
    name: 'API Gateway',
    description: 'Microservices API gateway with authentication',
    status: 'In Progress',
    progress: 60,
    team: ['Tom Anderson', 'Lisa Wang'],
    lastUpdated: '5 hours ago',
  },
]

const statusColors = {
  'Planning': 'bg-yellow-100 text-yellow-800',
  'In Progress': 'bg-blue-100 text-blue-800',
  'Completed': 'bg-green-100 text-green-800',
  'On Hold': 'bg-gray-100 text-gray-800',
}

export function Projects() {
  const [searchTerm, setSearchTerm] = useState('')

  const filteredProjects = projects.filter(project =>
    project.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    project.description.toLowerCase().includes(searchTerm.toLowerCase())
  )

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Projects</h1>
          <p className="mt-2 text-gray-600">Manage your projects and track their progress.</p>
        </div>
        <button className="btn btn-primary flex items-center">
          <Plus className="h-4 w-4 mr-2" />
          New Project
        </button>
      </div>

      {/* Search and Filters */}
      <div className="flex items-center space-x-4">
        <div className="flex-1 relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
          <input
            type="text"
            placeholder="Search projects..."
            className="input pl-10"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>
        <button className="btn btn-secondary flex items-center">
          <Filter className="h-4 w-4 mr-2" />
          Filter
        </button>
      </div>

      {/* Projects Grid */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {filteredProjects.map((project) => (
          <div key={project.id} className="card hover:shadow-md transition-shadow">
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <h3 className="text-lg font-semibold text-gray-900">{project.name}</h3>
                <p className="text-sm text-gray-600 mt-1">{project.description}</p>
                
                <div className="mt-4 flex items-center space-x-4">
                  <span className={`px-2 py-1 text-xs font-medium rounded-full ${statusColors[project.status as keyof typeof statusColors]}`}>
                    {project.status}
                  </span>
                  <span className="text-sm text-gray-500">{project.lastUpdated}</span>
                </div>

                <div className="mt-4">
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-gray-500">Progress</span>
                    <span className="font-medium">{project.progress}%</span>
                  </div>
                  <div className="mt-2 w-full bg-gray-200 rounded-full h-2">
                    <div
                      className="bg-primary-600 h-2 rounded-full transition-all duration-300"
                      style={{ width: `${project.progress}%` }}
                    />
                  </div>
                </div>

                <div className="mt-4">
                  <div className="flex items-center space-x-2">
                    <span className="text-sm text-gray-500">Team:</span>
                    <div className="flex -space-x-2">
                      {project.team.slice(0, 3).map((member, index) => (
                        <div
                          key={index}
                          className="h-6 w-6 rounded-full bg-primary-100 flex items-center justify-center text-xs font-medium text-primary-600 border-2 border-white"
                        >
                          {member.split(' ').map(n => n[0]).join('')}
                        </div>
                      ))}
                      {project.team.length > 3 && (
                        <div className="h-6 w-6 rounded-full bg-gray-100 flex items-center justify-center text-xs font-medium text-gray-600 border-2 border-white">
                          +{project.team.length - 3}
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>
              
              <button className="text-gray-400 hover:text-gray-600">
                <MoreVertical className="h-4 w-4" />
              </button>
            </div>
          </div>
        ))}
      </div>

      {filteredProjects.length === 0 && (
        <div className="text-center py-12">
          <FolderOpen className="mx-auto h-12 w-12 text-gray-400" />
          <h3 className="mt-2 text-sm font-medium text-gray-900">No projects found</h3>
          <p className="mt-1 text-sm text-gray-500">
            {searchTerm ? 'Try adjusting your search terms.' : 'Get started by creating a new project.'}
          </p>
        </div>
      )}
    </div>
  )
} 