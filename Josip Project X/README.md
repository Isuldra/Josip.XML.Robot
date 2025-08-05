# Josip Project X

A modern full-stack IDE project built with React, TypeScript, Node.js, and Express.

## 🚀 Features

- **Frontend**: React 18 with TypeScript and Vite
- **Backend**: Node.js with Express and TypeScript
- **Styling**: Tailwind CSS with custom components
- **State Management**: React Query for server state
- **Routing**: React Router for client-side routing
- **Icons**: Lucide React for beautiful icons
- **Development**: Hot reload, ESLint, Prettier
- **Testing**: Vitest for unit testing

## 📁 Project Structure

```
Josip Project X/
├── client/                 # React frontend
│   ├── src/
│   │   ├── components/    # Reusable components
│   │   ├── pages/        # Page components
│   │   ├── App.tsx       # Main app component
│   │   └── main.tsx      # Entry point
│   ├── package.json
│   └── vite.config.ts
├── server/                # Node.js backend
│   ├── src/
│   │   ├── routes/       # API routes
│   │   ├── middleware/   # Express middleware
│   │   └── index.ts      # Server entry point
│   └── package.json
├── package.json           # Root package.json
└── README.md
```

## 🛠️ Installation

### Prerequisites

- Node.js 18+ 
- npm or yarn

### Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/Isuldra/Josip-Project-X.git
   cd Josip-Project-X
   ```

2. **Install dependencies**
   ```bash
   npm run install:all
   ```

3. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

4. **Start development servers**
   ```bash
   npm run dev
   ```

This will start both the frontend (http://localhost:3000) and backend (http://localhost:5000) servers.

## 📜 Available Scripts

### Root Level
- `npm run dev` - Start both client and server in development mode
- `npm run build` - Build both client and server for production
- `npm run test` - Run tests for both client and server
- `npm run lint` - Lint both client and server code
- `npm run format` - Format code with Prettier

### Client (Frontend)
- `npm run dev:client` - Start React development server
- `npm run build:client` - Build React app for production
- `npm run preview:client` - Preview production build
- `npm run test:client` - Run frontend tests

### Server (Backend)
- `npm run dev:server` - Start Node.js development server
- `npm run build:server` - Build server for production
- `npm run start:server` - Start production server
- `npm run test:server` - Run backend tests

## 🌐 API Endpoints

### Projects
- `GET /api/projects` - Get all projects
- `GET /api/projects/:id` - Get project by ID
- `POST /api/projects` - Create new project
- `PUT /api/projects/:id` - Update project
- `DELETE /api/projects/:id` - Delete project

### Users
- `GET /api/users` - Get all users
- `GET /api/users/:id` - Get user by ID
- `POST /api/users` - Create new user
- `PUT /api/users/:id` - Update user
- `DELETE /api/users/:id` - Delete user

### Health Check
- `GET /api/health` - Server health status

## 🎨 UI Components

The project includes a comprehensive set of reusable UI components:

- **Layout**: Responsive sidebar navigation
- **Cards**: Project and stats cards
- **Buttons**: Primary and secondary button styles
- **Forms**: Input fields with validation
- **Navigation**: Mobile-friendly navigation menu

## 🔧 Development

### Adding New Features

1. **Frontend**: Add new components in `client/src/components/`
2. **Pages**: Add new pages in `client/src/pages/`
3. **API Routes**: Add new routes in `server/src/routes/`
4. **Styling**: Use Tailwind CSS classes or add custom styles

### Code Quality

- **ESLint**: Code linting with TypeScript support
- **Prettier**: Code formatting
- **TypeScript**: Type safety throughout the application

### Testing

- **Frontend**: Vitest with React Testing Library
- **Backend**: Jest for API testing

## 🚀 Deployment

### Frontend (Vercel/Netlify)
```bash
npm run build:client
# Deploy the client/dist folder
```

### Backend (Railway/Render)
```bash
npm run build:server
# Deploy the server/dist folder
```

## 📝 Environment Variables

Copy `env.example` to `.env` and configure:

- `PORT`: Server port (default: 5000)
- `NODE_ENV`: Environment (development/production)
- `CLIENT_URL`: Frontend URL for CORS
- `DATABASE_URL`: Database connection string
- `JWT_SECRET`: JWT signing secret
- `SMTP_*`: Email configuration

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 👨‍💻 Author

**Josip** - [GitHub](https://github.com/Isuldra)

---

Built with ❤️ using modern web technologies 