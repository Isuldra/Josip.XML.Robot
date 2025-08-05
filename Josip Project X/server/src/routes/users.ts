import { Router } from 'express'
import { body, validationResult } from 'express-validator'

const router = Router()

// Mock data for users
let users = [
  {
    id: 1,
    name: 'Josip',
    email: 'josip@example.com',
    role: 'admin',
    avatar: 'JD',
    createdAt: new Date('2024-01-01').toISOString(),
  },
  {
    id: 2,
    name: 'Sarah Wilson',
    email: 'sarah@example.com',
    role: 'user',
    avatar: 'SW',
    createdAt: new Date('2024-01-05').toISOString(),
  },
  {
    id: 3,
    name: 'David Lee',
    email: 'david@example.com',
    role: 'user',
    avatar: 'DL',
    createdAt: new Date('2024-01-10').toISOString(),
  },
]

// GET /api/users - Get all users
router.get('/', (req, res) => {
  try {
    const { role, search } = req.query
    
    let filteredUsers = [...users]
    
    // Filter by role
    if (role) {
      filteredUsers = filteredUsers.filter(user => 
        user.role.toLowerCase() === (role as string).toLowerCase()
      )
    }
    
    // Search by name or email
    if (search) {
      const searchTerm = (search as string).toLowerCase()
      filteredUsers = filteredUsers.filter(user =>
        user.name.toLowerCase().includes(searchTerm) ||
        user.email.toLowerCase().includes(searchTerm)
      )
    }
    
    res.json({
      success: true,
      data: filteredUsers,
      total: filteredUsers.length,
    })
  } catch (error) {
    res.status(500).json({
      success: false,
      error: 'Failed to fetch users',
    })
  }
})

// GET /api/users/:id - Get user by ID
router.get('/:id', (req, res) => {
  try {
    const userId = parseInt(req.params.id)
    const user = users.find(u => u.id === userId)
    
    if (!user) {
      return res.status(404).json({
        success: false,
        error: 'User not found',
      })
    }
    
    res.json({
      success: true,
      data: user,
    })
  } catch (error) {
    res.status(500).json({
      success: false,
      error: 'Failed to fetch user',
    })
  }
})

// POST /api/users - Create new user
router.post('/', [
  body('name').notEmpty().withMessage('Name is required'),
  body('email').isEmail().withMessage('Valid email is required'),
  body('role').isIn(['admin', 'user']).withMessage('Role must be admin or user'),
], (req, res) => {
  try {
    const errors = validationResult(req)
    if (!errors.isEmpty()) {
      return res.status(400).json({
        success: false,
        errors: errors.array(),
      })
    }
    
    const { name, email, role } = req.body
    
    // Check if email already exists
    const existingUser = users.find(u => u.email === email)
    if (existingUser) {
      return res.status(400).json({
        success: false,
        error: 'Email already exists',
      })
    }
    
    const avatar = name.split(' ').map(n => n[0]).join('').toUpperCase()
    
    const newUser = {
      id: users.length + 1,
      name,
      email,
      role,
      avatar,
      createdAt: new Date().toISOString(),
    }
    
    users.push(newUser)
    
    res.status(201).json({
      success: true,
      data: newUser,
    })
  } catch (error) {
    res.status(500).json({
      success: false,
      error: 'Failed to create user',
    })
  }
})

// PUT /api/users/:id - Update user
router.put('/:id', [
  body('name').optional().notEmpty().withMessage('Name cannot be empty'),
  body('email').optional().isEmail().withMessage('Valid email is required'),
  body('role').optional().isIn(['admin', 'user']).withMessage('Role must be admin or user'),
], (req, res) => {
  try {
    const errors = validationResult(req)
    if (!errors.isEmpty()) {
      return res.status(400).json({
        success: false,
        errors: errors.array(),
      })
    }
    
    const userId = parseInt(req.params.id)
    const userIndex = users.findIndex(u => u.id === userId)
    
    if (userIndex === -1) {
      return res.status(404).json({
        success: false,
        error: 'User not found',
      })
    }
    
    const { name, email, role } = req.body
    
    // Check if email already exists (excluding current user)
    if (email && email !== users[userIndex].email) {
      const existingUser = users.find(u => u.email === email)
      if (existingUser) {
        return res.status(400).json({
          success: false,
          error: 'Email already exists',
        })
      }
    }
    
    const avatar = name ? name.split(' ').map(n => n[0]).join('').toUpperCase() : users[userIndex].avatar
    
    const updatedUser = {
      ...users[userIndex],
      ...(name && { name }),
      ...(email && { email }),
      ...(role && { role }),
      ...(name && { avatar }),
    }
    
    users[userIndex] = updatedUser
    
    res.json({
      success: true,
      data: updatedUser,
    })
  } catch (error) {
    res.status(500).json({
      success: false,
      error: 'Failed to update user',
    })
  }
})

// DELETE /api/users/:id - Delete user
router.delete('/:id', (req, res) => {
  try {
    const userId = parseInt(req.params.id)
    const userIndex = users.findIndex(u => u.id === userId)
    
    if (userIndex === -1) {
      return res.status(404).json({
        success: false,
        error: 'User not found',
      })
    }
    
    const deletedUser = users[userIndex]
    users.splice(userIndex, 1)
    
    res.json({
      success: true,
      data: deletedUser,
      message: 'User deleted successfully',
    })
  } catch (error) {
    res.status(500).json({
      success: false,
      error: 'Failed to delete user',
    })
  }
})

export { router as usersRouter } 