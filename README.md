# ML Stream

A complete Django-based YouTube streaming and social engagement platform with dark cyberpunk theme.

## Features

- **Role-Based Access**: User, Admin, and Super Admin roles
- **Video System**: Post YouTube videos and live streams
- **Engagement**: Like, comment, and share videos
- **Virtual Currency**: Rose (&#127801;) gifting system
- **Messaging**: Admin-to-user messaging system
- **Withdrawals**: Request and approve rose withdrawals
- **Search**: Global search for users and videos
- **User Blocking**: Block/unblock users
- **Admin Dashboards**: Role-based admin panels
- **Cyberpunk Theme**: Neon dark UI with glow effects

## Tech Stack

- Python 3.12+
- Django 5.x
- SQLite (default)
- Pillow for image handling

## Installation

1. **Clone the repository:**
```bash
cd mlstream
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Run migrations:**
```bash
python manage.py migrate
```

4. **Create a superuser:**
```bash
python manage.py createsuperuser
```

5. **Run the development server:**
```bash
python manage.py runserver
```

6. **Access the application:**
- Main site: http://127.0.0.1:8000/
- Admin panel: http://127.0.0.1:8000/admin/

## Project Structure

```
mlstream/
├── accounts/          # User authentication, profiles, blocking
├── videos/            # Video posting, playback, engagement
├── messaging/         # Internal messaging system
├── wallet/            # Rose currency, top-up, withdrawals
├── dashboard/         # Admin and Super Admin dashboards
├── templates/         # HTML templates
├── static/            # CSS, JS, images
├── media/             # User uploads
├── manage.py
└── requirements.txt
```

## Roles & Permissions

### User
- Post videos, watch, like, comment, share
- Gift roses, manage profile
- Request withdrawals, block other users

### Admin
- All User permissions
- Manage users and videos
- Approve withdrawals
- Send messages
- Edit user accounts

### Super Admin
- All Admin permissions
- Promote/demote users
- Manage rose economy
- Configure platform settings
- Full site control

## Default Top-Up Packages

- 10 Roses - Starter Pack
- 20 Roses - Bronze Pack
- 50 Roses - Silver Pack
- 100 Roses - Gold Pack

## Cyberpunk Theme

The UI features a dark cyberpunk aesthetic with:
- Neon cyan (#00f0ff) accents
- Neon magenta (#ff007f) highlights
- Dark backgrounds with glow effects
- Smooth hover animations
- Mobile-responsive design
