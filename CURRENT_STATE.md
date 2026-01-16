# Cloud PC Setup - Current Project State

**Last Updated:** 2026-01-15
**Current Phase:** Phase 4 Complete + Collections Feature + Identifier System
**Next Phase:** Phase 5 - Dotfiles & Environment Variables

---

## 🎯 Project Overview

A SaaS platform where users select software packages via a web interface, then use automated installation scripts on new PCs to set up their entire development environment including software, dotfiles, environment variables, and custom configurations.

**Tech Stack:**
- Backend: Python/FastAPI + PostgreSQL + Redis
- Frontend: Vue.js 3 (Composition API)
- Scripts: PowerShell (Windows) + Bash (Linux/macOS)
- Auth: OAuth 2.0 (GitHub/Google)

---

## ✅ Completed Phases

### Phase 1: Foundation ✅
- FastAPI backend with PostgreSQL database
- Docker Compose setup (backend, frontend, postgres, redis)
- Alembic migrations configured
- Vue.js 3 frontend with Vite
- Basic project structure and health check endpoints
- CORS configuration

**Key Files:**
- `backend/app/main.py` - FastAPI entry point
- `backend/app/database.py` - SQLAlchemy setup
- `backend/app/config.py` - Environment configuration
- `docker-compose.yml` - Local development environment

### Phase 2: Authentication ✅
- OAuth 2.0 integration (GitHub + Google)
- JWT token generation and validation
- User model with OAuth fields
- Protected routes with authentication middleware
- Login/logout functionality

**Key Files:**
- `backend/app/models/user.py` - User model
- `backend/app/schemas/auth.py` - Auth schemas
- `backend/app/api/v1/auth.py` - Auth endpoints
- `backend/app/services/auth_service.py` - OAuth logic
- `frontend/src/services/authService.js` - Frontend auth client

**Endpoints:**
- `POST /api/v1/auth/github/login` - GitHub OAuth
- `POST /api/v1/auth/github/callback` - GitHub callback
- `POST /api/v1/auth/google/login` - Google OAuth
- `POST /api/v1/auth/google/callback` - Google callback
- `GET /api/v1/auth/me` - Current user info

### Phase 3: Software Catalog ✅
- Software and InstallationMethod models
- CRUD operations for software
- Search and filtering by category
- Custom software support
- Pre-populated catalog with 23 applications
- Redis caching (5-minute TTL)

**Key Files:**
- `backend/app/models/software.py` - Software models with identifier field
- `backend/app/schemas/software.py` - Software schemas
- `backend/app/api/v1/software.py` - Software endpoints with caching
- `backend/app/utils/seeder.py` - Database seeder
- `frontend/src/views/SoftwareCatalog.vue` - Software browser UI

**Software Catalog (23 entries with identifiers):**
```
microsoft.vscode     → Visual Studio Code
git.git              → Git
nodejs.nodejs        → Node.js
python.python        → Python
docker.desktop       → Docker Desktop
postman.postman      → Postman
jetbrains.intellij   → JetBrains IntelliJ IDEA
google.chrome        → Google Chrome
mozilla.firefox      → Mozilla Firefox
microsoft.edge       → Microsoft Edge
slack.slack          → Slack
discord.discord      → Discord
zoom.zoom            → Zoom
notion.notion        → Notion
obsidian.obsidian    → Obsidian
1password.1password  → 1Password
videolan.vlc         → VLC Media Player
spotify.spotify      → Spotify
7zip.7zip            → 7-Zip
winrar.winrar        → WinRAR
gnu.wget             → wget
curl.curl            → curl
postgresql.postgresql → PostgreSQL
mongodb.compass      → MongoDB Compass
jupyter.notebook     → Jupyter Notebook
kubernetes.kubectl   → Kubernetes
obs.studio           → OBS Studio
```

**Endpoints:**
- `GET /api/v1/software` - List software (cached)
- `GET /api/v1/software/{id}` - Get software details (cached)
- `GET /api/v1/software/search` - Search software
- `POST /api/v1/software/custom` - Create custom software
- `GET /api/v1/software/{id}/methods` - Installation methods

### Phase 4: Configuration Management ✅
- Configuration model with software selection
- Many-to-many relationship (configuration ↔ software)
- Install order management with drag-and-drop
- Access token generation for scripts
- Configuration CRUD operations
- Redis caching with invalidation

**Key Files:**
- `backend/app/models/configuration.py` - Configuration models
- `backend/app/schemas/configuration.py` - Configuration schemas
- `backend/app/api/v1/configurations.py` - Configuration endpoints + apply-collection
- `frontend/src/views/ConfigurationEditor.vue` - Main configuration UI with collections modal

**Endpoints:**
- `GET /api/v1/configurations` - List user configurations
- `POST /api/v1/configurations` - Create configuration
- `GET /api/v1/configurations/{id}` - Get configuration details
- `PUT /api/v1/configurations/{id}` - Update configuration
- `DELETE /api/v1/configurations/{id}` - Delete configuration
- `POST /api/v1/configurations/{id}/software` - Add software
- `PUT /api/v1/configurations/{id}/software/{software_id}` - Update software
- `DELETE /api/v1/configurations/{id}/software/{software_id}` - Remove software
- `POST /api/v1/configurations/{id}/software/reorder` - Reorder software
- `POST /api/v1/configurations/{id}/token/regenerate` - Regenerate access token
- `POST /api/v1/configurations/{id}/apply-collection` - Apply collection template

---

## 🆕 Recent Additions

### Software Collections/Templates Feature ✅
**Added:** 2026-01-15

Allows users to quickly add multiple related software packages using pre-configured templates.

**Models:**
- `SoftwareCollection` - Collection metadata (name, description, category, is_public, is_featured)
- `CollectionSoftware` - Junction table with display_order field

**Key Files:**
- `backend/app/models/collection.py` - Collection models
- `backend/app/schemas/collection.py` - Collection schemas
- `backend/app/api/v1/collections.py` - Collection endpoints (9 endpoints)
- `frontend/src/services/collectionService.js` - Collection API client
- `frontend/src/views/ConfigurationEditor.vue` - Added collection browser modal

**Pre-seeded Collections (9 templates):**
1. **Frontend Development** - VS Code, Node.js, Git, Chrome, Firefox
2. **Backend Development - Python** - VS Code, Python, Git, Docker, Postman, PostgreSQL
3. **Backend Development - Node.js** - VS Code, Node.js, Git, Docker, Postman, MongoDB Compass
4. **DevOps Engineer** - VS Code, Docker, Git, Kubernetes
5. **Data Science** - Python, Jupyter Notebook, VS Code, Git
6. **Communication Tools** - Slack, Discord, Zoom, Notion
7. **Content Creation** - OBS Studio, VLC, Notion, Chrome
8. **Security & Password Management** - 1Password, Firefox, Chrome
9. **General Productivity** - Chrome, Notion, Obsidian, Spotify, VLC, 7-Zip

**Endpoints:**
- `GET /api/v1/collections` - List collections (cached, filters: public/owned/featured)
- `POST /api/v1/collections` - Create collection
- `GET /api/v1/collections/{id}` - Get collection details (cached)
- `PUT /api/v1/collections/{id}` - Update collection
- `DELETE /api/v1/collections/{id}` - Delete collection
- `POST /api/v1/collections/{id}/software` - Add software to collection
- `DELETE /api/v1/collections/{id}/software/{software_id}` - Remove software
- `PUT /api/v1/collections/{id}/software/reorder` - Reorder software
- `POST /api/v1/collections/{id}/clone` - Clone collection

**Frontend:**
- "Quick Add from Templates" button in ConfigurationEditor
- Collection browser modal with grid layout
- Featured badge for curated collections
- One-click apply with duplicate detection
- Software count display per collection

### Identifier System ✅
**Added:** 2026-01-15

Replaced name-based software lookups with stable unique identifiers.

**Changes:**
- Added `identifier` field to Software model (unique, indexed, required)
- Format: `vendor.product` (e.g., `microsoft.vscode`, `nodejs.nodejs`)
- Updated all 23 software entries in seeder with identifiers
- Changed collection seeder to use `get_software_by_identifier` instead of `get_software_by_name`
- Updated SoftwareBase schema to require identifier field

**Benefits:**
- More robust than display names which can change
- Prevents issues with translations or rebranding
- Easier to reference in code and configurations
- Industry standard format (similar to package managers)

**Files Modified:**
- `backend/app/models/software.py` - Added identifier column
- `backend/app/schemas/software.py` - Added identifier to base schema
- `backend/app/utils/seeder.py` - Updated all software + collection references

---

## 🗄️ Database Schema

### Tables Summary

**users** - User accounts
- OAuth integration (GitHub/Google)
- JWT token support

**software** - Software catalog
- Unique identifier field (e.g., `microsoft.vscode`)
- Display name, description, category
- Logo URL, official website
- is_curated flag (distinguishes pre-populated vs custom)

**installation_methods** - Installation methods per software
- Platform targeting (windows/linux/macos/all)
- Method types: package_manager, download, script
- Package manager fields (apt, yum, brew, chocolatey, winget)
- Download fields (URL, filename, install command)
- Script fields (content, interpreter)
- Priority and default flags

**configurations** - User configurations
- Name, description, platform
- Access token for script authentication
- Token expiration, is_public flag

**configuration_software** - Selected software (many-to-many)
- Links configuration → software
- Install order, preferred method
- Custom parameters (JSONB)

**software_collections** - Software templates
- Name, description, category
- is_public, is_featured flags
- Created by user

**collection_software** - Collection items (many-to-many)
- Links collection → software
- Display order for UI

---

## 🚀 How to Run

### Prerequisites
- Docker and Docker Compose
- Git

### Start Development Environment

```bash
cd /home/cristiano/repos/cloud-pc-setup

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

**Services:**
- Backend API: http://localhost:8000
- Frontend: http://localhost:5173
- PostgreSQL: localhost:5432
- Redis: localhost:6379

### API Documentation
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Initialize Database

```bash
# Run migrations
docker-compose exec backend alembic upgrade head

# Seed database with software and collections
docker-compose exec backend python -c "from app.utils.seeder import seed_database; seed_database()"
```

### Environment Variables

Create `.env` file in `backend/` directory:

```env
DATABASE_URL=postgresql://user:password@postgres:5432/cloudpcsetup
REDIS_URL=redis://redis:6379
SECRET_KEY=your-secret-key-here
GITHUB_CLIENT_ID=your-github-client-id
GITHUB_CLIENT_SECRET=your-github-client-secret
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
FRONTEND_URL=http://localhost:5173
```

---

## 🧪 Testing Current Features

### 1. Authentication Flow
```bash
# Navigate to frontend
open http://localhost:5173

# Click "Login with GitHub" or "Login with Google"
# Complete OAuth flow
# Verify token stored and user redirected to dashboard
```

### 2. Browse Software Catalog
```bash
# View all software
curl http://localhost:8000/api/v1/software

# Search software
curl "http://localhost:8000/api/v1/software/search?q=docker"

# Get software details
curl http://localhost:8000/api/v1/software/{software-id}
```

### 3. Create Configuration
```bash
# Frontend: Click "New Configuration"
# Fill in name, description, select platform
# Click "Create"

# Or via API:
curl -X POST http://localhost:8000/api/v1/configurations \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Dev Setup",
    "description": "Frontend development configuration",
    "platform": "windows"
  }'
```

### 4. Add Software to Configuration
```bash
# Frontend: Open configuration editor
# Click "Quick Add from Templates"
# Select "Frontend Development" collection
# Click "Apply Template"
# Or manually add software from catalog
# Drag and drop to reorder
```

### 5. Browse Collections
```bash
# List all public collections
curl http://localhost:8000/api/v1/collections?is_public=true

# Get collection details
curl http://localhost:8000/api/v1/collections/{collection-id}

# Apply collection to configuration
curl -X POST http://localhost:8000/api/v1/configurations/{config-id}/apply-collection \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "collection_id": "{collection-id}",
    "starting_order": 0
  }'
```

---

## 📋 Next Steps - Phase 5: Dotfiles & Environment Variables

**Not Yet Started**

### Planned Features

1. **Dotfile Management**
   - Model: Dotfile (name, content, target_path, platform)
   - CRUD endpoints for dotfiles
   - File editor with syntax highlighting in frontend
   - GitHub dotfiles import functionality
   - Backup existing files flag

2. **Environment Variables**
   - Model: EnvironmentVariable (name, value, scope, platform)
   - User vs system scope
   - Platform-specific variables
   - Append to existing flag

3. **Shell Aliases**
   - Model: ShellAlias (name, command, shell, platform)
   - Support for bash, zsh, PowerShell
   - Platform-specific aliases

4. **Custom Scripts**
   - Model: CustomScript (name, script_content, interpreter, execution_order)
   - Run as admin flag
   - Execution order management

### Files to Create/Modify

**Backend:**
- `backend/app/models/dotfile.py` - Dotfile model
- `backend/app/schemas/dotfile.py` - Dotfile schemas
- `backend/app/api/v1/dotfiles.py` - Dotfile endpoints
- Update `backend/app/models/configuration.py` - Add relationships

**Frontend:**
- `frontend/src/views/DotfileEditor.vue` - Dotfile editor component
- `frontend/src/services/dotfileService.js` - API client
- Update `frontend/src/views/ConfigurationEditor.vue` - Add dotfile tabs

### Endpoints to Implement

```
GET    /api/v1/configurations/{id}/dotfiles
POST   /api/v1/configurations/{id}/dotfiles
GET    /api/v1/configurations/{id}/dotfiles/{dotfile_id}
PUT    /api/v1/configurations/{id}/dotfiles/{dotfile_id}
DELETE /api/v1/configurations/{id}/dotfiles/{dotfile_id}
POST   /api/v1/configurations/{id}/dotfiles/import-github

GET    /api/v1/configurations/{id}/env-vars
POST   /api/v1/configurations/{id}/env-vars
PUT    /api/v1/configurations/{id}/env-vars/{var_id}
DELETE /api/v1/configurations/{id}/env-vars/{var_id}

GET    /api/v1/configurations/{id}/aliases
POST   /api/v1/configurations/{id}/aliases
PUT    /api/v1/configurations/{id}/aliases/{alias_id}
DELETE /api/v1/configurations/{id}/aliases/{alias_id}

GET    /api/v1/configurations/{id}/scripts
POST   /api/v1/configurations/{id}/scripts
PUT    /api/v1/configurations/{id}/scripts/{script_id}
DELETE /api/v1/configurations/{id}/scripts/{script_id}
```

---

## 📁 Critical File Locations

### Backend
```
backend/
├── app/
│   ├── main.py                           # FastAPI entry point
│   ├── config.py                         # Settings and environment
│   ├── database.py                       # SQLAlchemy setup
│   ├── models/
│   │   ├── user.py                       # User + OAuth
│   │   ├── software.py                   # Software catalog with identifiers
│   │   ├── configuration.py              # Configurations + software selection
│   │   └── collection.py                 # Software collections/templates
│   ├── schemas/
│   │   ├── auth.py                       # Auth request/response
│   │   ├── software.py                   # Software schemas with identifier
│   │   ├── configuration.py              # Configuration schemas
│   │   └── collection.py                 # Collection schemas
│   ├── api/v1/
│   │   ├── auth.py                       # OAuth endpoints
│   │   ├── users.py                      # User management
│   │   ├── software.py                   # Software CRUD with caching
│   │   ├── configurations.py             # Config CRUD + apply-collection
│   │   └── collections.py                # Collection CRUD with caching
│   ├── services/
│   │   └── auth_service.py               # OAuth logic
│   └── utils/
│       └── seeder.py                     # Database seeder with identifiers
```

### Frontend
```
frontend/
├── src/
│   ├── main.js                           # Vue app entry
│   ├── router.js                         # Vue Router
│   ├── store.js                          # Vuex store
│   ├── services/
│   │   ├── authService.js                # Auth API client
│   │   ├── softwareService.js            # Software API client
│   │   ├── configurationService.js       # Configuration API client
│   │   └── collectionService.js          # Collection API client
│   └── views/
│       ├── Dashboard.vue                 # User dashboard
│       ├── SoftwareCatalog.vue           # Browse software
│       └── ConfigurationEditor.vue       # Edit config + collections modal
```

---

## 🔧 Recent Commits

```
bb544bf - Add unique identifier field to Software model and update seeder
2f38073 - Software Collections/Templates Feature
87cedcc - Update project status - Phase 4 completed
6be3581 - Phase 4: Configuration Management Implementation
d810bb7 - Add current status document
```

---

## 🐛 Known Issues / Tech Debt

None currently. System is stable and working as expected.

---

## 💡 Design Decisions

### Why Identifiers Instead of Names?
- Display names can change over time
- Names may vary across languages/regions
- Identifiers provide stable references in code
- Format `vendor.product` is industry standard (similar to winget, chocolatey)

### Why Collections Feature?
- Improves UX by reducing clicks for common setups
- Users don't need to search for each tool individually
- Curated templates showcase platform capabilities
- Templates serve as examples for custom collections

### Why Redis Caching?
- Software catalog is mostly read-only
- Collections are read-heavy
- Reduces database load
- 5-minute TTL balances freshness vs performance
- Invalidation on writes keeps data consistent

### Why OAuth Only (No Email/Password)?
- Simpler implementation (no password reset flows)
- More secure (delegated to OAuth providers)
- Better UX (one-click login)
- Reduces liability (no password storage)

---

## 📊 Project Status

**Overall Progress:** ~40% complete

- ✅ Phase 1: Foundation
- ✅ Phase 2: Authentication
- ✅ Phase 3: Software Catalog
- ✅ Phase 4: Configuration Management
- ✅ Extra: Software Collections Feature
- ✅ Extra: Identifier System
- ⏳ Phase 5: Dotfiles & Environment Variables (NEXT)
- ⏳ Phase 6: Installation Scripts
- ⏳ Phase 7: Installation Monitoring
- ⏳ Phase 8: Testing & QA
- ⏳ Phase 9: Documentation
- ⏳ Phase 10: Deployment
- ⏳ Phase 11: Beta Testing

---

## 🎯 Success Metrics (Current)

- ✅ User can authenticate via GitHub/Google
- ✅ User can browse 23 pre-populated software packages
- ✅ User can search and filter software catalog
- ✅ User can create custom software entries
- ✅ User can create and manage configurations
- ✅ User can add software to configurations
- ✅ User can reorder software with drag-and-drop
- ✅ User can generate access tokens for scripts
- ✅ User can browse 9 pre-configured collections
- ✅ User can apply collections to configurations with one click
- ✅ System prevents duplicate software in configurations
- ✅ All endpoints have Redis caching where appropriate
- ⏳ User can configure dotfiles (Phase 5)
- ⏳ User can set environment variables (Phase 5)
- ⏳ Scripts can install software on target machines (Phase 6)
- ⏳ User can monitor installation progress (Phase 7)

---

**Ready to continue with Phase 5 when you return!**
