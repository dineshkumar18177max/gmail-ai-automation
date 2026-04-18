# Gmail AI Integration System

A production-ready FastAPI backend that integrates with the Gmail API and OpenAI to fetch, categorize, summarize, and reply to emails based on custom workflows.

## Features
- Google OAuth2 Authentication (Secure token storage with Fernet encryption)
- Read & Fetch Gmail conversations and unread emails
- Categorization, Summarization, and Auto-reply Draft generation via OpenAI GPT models
- Automated workflows via Celery tasks and Webhook triggers
- Postgres SQL storage for users, tokens, parsed emails, and interaction logs

## Setup & Running

### Requirements
- Docker and Docker Compose

### Fast Start
1. Clone the project.
2. Copy `.env.example` to `.env` and fill the variables. Obtain:
   - Google Client ID & Secret
   - OpenAI API Key
3. Boot the environment:
   ```bash
   docker-compose up --build
   ```
4. Access Swagger docs: `http://localhost:8000/docs`

## Usage Walkthrough
1. **Login**: Go to `http://localhost:8000/auth/login` to start the OAuth2 flow.
2. **Authorize via Google**: Agree to the requested scopes (`gmail.modify`).
3. **Fetch Emails**: Use `POST /api/emails/fetch` to sync unseen messages into the DB.
4. **Process Emails**: Use `POST /api/emails/process` to have OpenAI analyze the synced emails.
5. **Reply**: `POST /api/emails/reply` formats an AI draft and pushes it to Gmail as a draft.

## Testing via Postman
Import the provided `gmail_integration.postman_collection.json` to locally test the API endpoints rapidly.
