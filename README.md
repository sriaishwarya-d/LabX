# LabX – Smart Laboratory Monitoring System

A starter full-stack LabX application built with Node.js, Express, SQLite, HTML, CSS and JavaScript.

## Features in this starter
- Login with role-based accounts (student, faculty, technician and admin).
- Overview of the four laboratories and their computer availability.
- System status display.
- Technician/admin system status updates.
- Admin API for creating accounts.
- SQLite database created automatically on first run.

## Requirements
- Node.js 18 or later
- npm

## Run locally
1. Open this project folder in VS Code.
2. Install dependencies:
   ```bash
   npm install
   ```
3. Copy `.env.example` to `.env`.
4. Change `JWT_SECRET` and set a strong `ADMIN_PASSWORD`.
5. Start the application:
   ```bash
   npm start
   ```
6. Open http://localhost:3000

The first run creates the database and the admin account using `ADMIN_USERNAME` and `ADMIN_PASSWORD` from `.env`.

## Default lab configuration
- AIZORA: AI-01 to AI-65 (60 regular + 5 reserve)
- INTELLINOVA: IT-01 to IT-65 (60 regular + 5 reserve)
- DATA SCIENCE: DS-01 to DS-35 (30 regular + 5 reserve)
- CLOUD: CL-01 to CL-35 (30 regular + 5 reserve)

## Important
This is a starter implementation, not the complete production LabX specification. It does not yet include faculty approval workflows, barcode entry/exit, automatic PC monitoring agents, password reset email, or full session tracking. Do not deploy it publicly with real student data until authentication, authorization, validation, logging and security have been reviewed.

Never commit `.env`, database files containing real information, or real passwords. The `.env.example` file contains placeholders only.
