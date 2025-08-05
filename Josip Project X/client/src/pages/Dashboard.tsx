import { BarChart3, Users, FolderOpen, TrendingUp } from 'lucide-react'

const stats = [
  { name: 'Total Projects', value: '12', icon: FolderOpen, change: '+2.5%', changeType: 'positive' },
  { name: 'Active Users', value: '8', icon: Users, change: '+12.5%', changeType: 'positive' },
  { name: 'Tasks Completed', value: '156', icon: BarChart3, change: '+8.2%', changeType: 'positive' },
  { name: 'Growth Rate', value: '24%', icon: TrendingUp, change: '+4.1%', changeType: 'positive' },
]

export function Dashboard() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="mt-2 text-gray-600">Welcome to Josip Project X. Here's an overview of your workspace.</p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
        {stats.map((item) => (
          <div key={item.name} className="card">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <item.icon className="h-8 w-8 text-primary-600" />
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">{item.name}</dt>
                  <dd className="text-lg font-medium text-gray-900">{item.value}</dd>
                </dl>
              </div>
            </div>
            <div className="mt-4">
              <span className={`text-sm font-medium ${
                item.changeType === 'positive' ? 'text-green-600' : 'text-red-600'
              }`}>
                {item.change}
              </span>
              <span className="text-sm text-gray-500"> from last month</span>
            </div>
          </div>
        ))}
      </div>

      {/* Recent Activity */}
      <div className="card">
        <h3 className="text-lg font-medium text-gray-900 mb-4">Recent Activity</h3>
        <div className="space-y-4">
          <div className="flex items-center space-x-3">
            <div className="flex-shrink-0">
              <div className="h-8 w-8 rounded-full bg-primary-100 flex items-center justify-center">
                <FolderOpen className="h-4 w-4 text-primary-600" />
              </div>
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-gray-900">New project created</p>
              <p className="text-sm text-gray-500">Project "E-commerce Platform" was created</p>
            </div>
            <div className="flex-shrink-0">
              <span className="text-sm text-gray-500">2 hours ago</span>
            </div>
          </div>
          
          <div className="flex items-center space-x-3">
            <div className="flex-shrink-0">
              <div className="h-8 w-8 rounded-full bg-green-100 flex items-center justify-center">
                <BarChart3 className="h-4 w-4 text-green-600" />
              </div>
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-gray-900">Task completed</p>
              <p className="text-sm text-gray-500">"Design system implementation" was completed</p>
            </div>
            <div className="flex-shrink-0">
              <span className="text-sm text-gray-500">4 hours ago</span>
            </div>
          </div>
          
          <div className="flex items-center space-x-3">
            <div className="flex-shrink-0">
              <div className="h-8 w-8 rounded-full bg-blue-100 flex items-center justify-center">
                <Users className="h-4 w-4 text-blue-600" />
              </div>
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-gray-900">Team member added</p>
              <p className="text-sm text-gray-500">Sarah Johnson joined the project</p>
            </div>
            <div className="flex-shrink-0">
              <span className="text-sm text-gray-500">1 day ago</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
} 