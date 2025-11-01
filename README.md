# School Management System

A comprehensive school management system with role-based access control, approval workflows, and integration with Microsoft Teams/Outlook.

## Features

- **Role-based permissions** with approval workflows
- **Secure data management** (PDPA-compliant)
- **Audit trails** for all critical operations
- **Two-factor authentication (2FA)**
- **Student Management** - Information, development, case management
- **Staff Management** - Employment tracking, curriculum planning
- **Admin Features** - FAS, volunteers, requisitions, HR recruitment
- **Reports** - Export to Excel/PDF
- **Parent Portal** - Secure access to student information
- **Microsoft Teams/Outlook Integration**

## Technology Stack

- **Backend:** Django, Django REST Framework, Celery, PostgreSQL
- **Frontend:** Next.js 14, TypeScript, Tailwind CSS, shadcn/ui
- **Infrastructure:** Docker, Docker Compose, Redis, Nginx

## Getting Started

### Prerequisites

- Docker and Docker Compose
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)

### Quick Start

```bash
# Clone the repository
git clone <repository-url>
cd school-management-system

# Start all services
docker-compose up -d

# Run migrations
docker-compose exec backend python manage.py migrate

# Create superuser
docker-compose exec backend python manage.py createsuperuser

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# Django Admin: http://localhost:8000/admin
```

## Development

See individual README files in `backend/` and `frontend/` directories for detailed development instructions.

## Project Structure

```
school-management-system/
├── backend/          # Django backend application
├── frontend/         # Next.js frontend application
├── docker-compose.yml
└── README.md
```

## License

Proprietary - All rights reserved


