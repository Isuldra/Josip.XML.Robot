import { Router } from 'express'
import { body, validationResult } from 'express-validator'

const router = Router()

// Mock data for projects
let projects = [
  {
    id: 1,
    name: 'E-commerce Platform',
    description: 'Modern e-commerce platform with React and Node.js',
    status: 'In Progress',
    progress: 75,
    team: ['John Doe', 'Jane Smith', 'Mike Johnson'],
    createdAt: new Date('2024-01-15').toISOString(),
    updatedAt: new Date('2024-01-20').toISOString(),
  },
  {
    id: 2,
    name: 'Mobile App',
    description: 'Cross-platform mobile application using React Native',
    status: 'Planning',
    progress: 25,
    team: ['Sarah Wilson', 'Alex Brown'],
    createdAt: new Date('2024-01-10').toISOString(),
    updatedAt: new Date('2024-01-18').toISOString(),
  },
  {
    id: 3,
    name: 'Dashboard Analytics',
    description: 'Real-time analytics dashboard with data visualization',
    status: 'Completed',
    progress: 100,
    team: ['David Lee', 'Emily Chen'],
    createdAt: new Date('2024-01-05').toISOString(),
    updatedAt: new Date('2024-01-25').toISOString(),
  },
]

// GET /api/projects - Get all projects
router.get('/', (req, res) => {
  try {
    const { status, search } = req.query
    
    let filteredProjects = [...projects]
    
    // Filter by status
    if (status) {
      filteredProjects = filteredProjects.filter(project => 
        project.status.toLowerCase() === (status as string).toLowerCase()
      )
    }
    
    // Search by name or description
    if (search) {
      const searchTerm = (search as string).toLowerCase()
      filteredProjects = filteredProjects.filter(project =>
        project.name.toLowerCase().includes(searchTerm) ||
        project.description.toLowerCase().includes(searchTerm)
      )
    }
    
    res.json({
      success: true,
      data: filteredProjects,
      total: filteredProjects.length,
    })
  } catch (error) {
    res.status(500).json({
      success: false,
      error: 'Failed to fetch projects',
    })
  }
})

// GET /api/projects/:id - Get project by ID
router.get('/:id', (req, res) => {
  try {
    const projectId = parseInt(req.params.id)
    const project = projects.find(p => p.id === projectId)
    
    if (!project) {
      return res.status(404).json({
        success: false,
        error: 'Project not found',
      })
    }
    
    res.json({
      success: true,
      data: project,
    })
  } catch (error) {
    res.status(500).json({
      success: false,
      error: 'Failed to fetch project',
    })
  }
})

// POST /api/projects - Create new project
router.post('/', [
  body('name').notEmpty().withMessage('Project name is required'),
  body('description').notEmpty().withMessage('Project description is required'),
  body('status').isIn(['Planning', 'In Progress', 'Completed', 'On Hold']).withMessage('Invalid status'),
], (req, res) => {
  try {
    const errors = validationResult(req)
    if (!errors.isEmpty()) {
      return res.status(400).json({
        success: false,
        errors: errors.array(),
      })
    }
    
    const { name, description, status, team = [] } = req.body
    
    const newProject = {
      id: projects.length + 1,
      name,
      description,
      status,
      progress: 0,
      team,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    }
    
    projects.push(newProject)
    
    res.status(201).json({
      success: true,
      data: newProject,
    })
  } catch (error) {
    res.status(500).json({
      success: false,
      error: 'Failed to create project',
    })
  }
})

// PUT /api/projects/:id - Update project
router.put('/:id', [
  body('name').optional().notEmpty().withMessage('Project name cannot be empty'),
  body('description').optional().notEmpty().withMessage('Project description cannot be empty'),
  body('status').optional().isIn(['Planning', 'In Progress', 'Completed', 'On Hold']).withMessage('Invalid status'),
  body('progress').optional().isInt({ min: 0, max: 100 }).withMessage('Progress must be between 0 and 100'),
], (req, res) => {
  try {
    const errors = validationResult(req)
    if (!errors.isEmpty()) {
      return res.status(400).json({
        success: false,
        errors: errors.array(),
      })
    }
    
    const projectId = parseInt(req.params.id)
    const projectIndex = projects.findIndex(p => p.id === projectId)
    
    if (projectIndex === -1) {
      return res.status(404).json({
        success: false,
        error: 'Project not found',
      })
    }
    
    const updatedProject = {
      ...projects[projectIndex],
      ...req.body,
      updatedAt: new Date().toISOString(),
    }
    
    projects[projectIndex] = updatedProject
    
    res.json({
      success: true,
      data: updatedProject,
    })
  } catch (error) {
    res.status(500).json({
      success: false,
      error: 'Failed to update project',
    })
  }
})

// DELETE /api/projects/:id - Delete project
router.delete('/:id', (req, res) => {
  try {
    const projectId = parseInt(req.params.id)
    const projectIndex = projects.findIndex(p => p.id === projectId)
    
    if (projectIndex === -1) {
      return res.status(404).json({
        success: false,
        error: 'Project not found',
      })
    }
    
    const deletedProject = projects[projectIndex]
    projects.splice(projectIndex, 1)
    
    res.json({
      success: true,
      data: deletedProject,
      message: 'Project deleted successfully',
    })
  } catch (error) {
    res.status(500).json({
      success: false,
      error: 'Failed to delete project',
    })
  }
})

export { router as projectsRouter } 