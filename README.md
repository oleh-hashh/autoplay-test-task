# PostHog Event Pipeline

A near real-time event pipeline that ingests PostHog events, normalizes them into an LLM-friendly format, and exposes context for AI chatbots.

## Features

- **Event Ingestion**: Receive PostHog webhook events in near real-time
- **Normalization**: Convert raw events into structured, semantic data
- **Pattern Detection**: Identify user behavioral patterns (checkout abandonment, repeated visits, etc.)
- **Context API**: Generate LLM-ready context for personalized AI responses
- **Demo Frontend**: Interactive pages with PostHog tracking for testing

## Prerequisites

- Python 3.11+
- pip
- ngrok
- PostHog account (free tier)

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd autoplay-test-task
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**

   Windows:
   ```bash
   venv\Scripts\activate
   ```

   macOS/Linux:
   ```bash
   source venv/bin/activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

1. **Copy the example environment file**
   ```bash
   cp .env.example .env
   ```

2. **Edit `.env` with your PostHog credentials**
   ```env
   POSTHOG_API_KEY=phc_your_api_key_here
   POSTHOG_HOST=https://us.i.posthog.com
   ```

## Setting up ngrok

ngrok creates a secure tunnel to expose your local server to the internet, which is required for receiving PostHog webhooks.

1. **Download ngrok**
   - Go to https://ngrok.com/download
   - Download the version for your operating system
   - Extract and install ngrok

2. **Create a free ngrok account**
   - Sign up at https://ngrok.com/
   - Navigate to "Your Authtoken" in the dashboard

3. **Configure ngrok with your authtoken**
   ```bash
   ngrok config add-authtoken <your-authtoken>
   ```

4. **Start the ngrok tunnel on port 8000**
   ```bash
   ngrok http 8000
   ```

5. **Copy the HTTPS URL**

   ngrok will display something like:
   ```
   Forwarding    https://abc123.ngrok-free.app -> http://localhost:8000
   ```

   Save this HTTPS URL - you'll need it for the PostHog webhook configuration.

## Setting up PostHog (Free Account)

1. **Sign up for PostHog**
   - Go to https://posthog.com/
   - Click "Get started free"
   - Create an account (no credit card required)

2. **Create a new project**
   - After signing in, create a new project
   - Choose your data region (US or EU)

3. **Get your Project API Key**
   - Go to **Settings** (gear icon)
   - Navigate to **Project** > **Project API Key**
   - Copy the API key (starts with `phc_`)

4. **Note your PostHog Host**
   - US region: `https://us.i.posthog.com`
   - EU region: `https://eu.i.posthog.com`

5. **Update your `.env` file**
   ```env
   POSTHOG_API_KEY=phc_your_actual_api_key
   POSTHOG_HOST=https://us.i.posthog.com
   ```

## Configuring PostHog Webhook

1. **Open PostHog Dashboard**
   - Go to your PostHog project

2. **Navigate to Data Management**
   - Click on **Data Management** in the left sidebar
   - Select **Destinations**

3. **Create a new Webhook destination**
   - Click **+ New destination**
   - Select **HTTP Webhook**

4. **Configure the webhook**
   - **URL**: Enter your ngrok URL with the ingest endpoint:
     ```
     https://your-ngrok-url.ngrok-free.app/ingest
     ```
   - **Method**: POST
   - **Events**: Select which events to forward (select all)

5. **Test the connection**
   - Use the "Test" button to verify the webhook is working
   - Check your application logs for incoming events

## Running the Application

Start the server with uvicorn:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The application will be available at: http://localhost:8000

## Quick Start Summary

1. Install dependencies: `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and add PostHog credentials
3. Start the app: `uvicorn app.main:app --port 8000 --reload`
4. Start ngrok: `ngrok http 8000`
5. Configure PostHog webhook to point to `https://<ngrok-url>/ingest`

## API Endpoints

### Health & Status

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Returns service information and version |
| GET | `/health` | Health check with database connection status |

### Event Ingestion

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/ingest` | Receive a single PostHog webhook event. This is the endpoint to configure in PostHog webhooks. |
| POST | `/ingest/batch` | Receive multiple PostHog events in a single request for bulk processing. |

### User Context

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/context/user/{user_id}` | Retrieve comprehensive user context including recent events, detected patterns, navigation flow, and suggested help topics. Query param: `limit` (1-100, default: 20) |
| GET | `/context/user/{user_id}/formatted` | Get user context pre-formatted as a string optimized for LLM consumption. Query param: `limit` (1-100, default: 20) |

### Simulation (Testing)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/simulate/generate` | Generate mock event data for testing. Query params: `num_users` (1-20, default: 5), `sessions_per_user` (1-10, default: 3) |
| POST | `/simulate/user/{user_id}/session` | Generate a realistic user session with multiple page views and actions. |
| POST | `/simulate/user/{user_id}/checkout-abandonment` | Generate a checkout abandonment behavioral pattern for testing pattern detection. |

### Demo Frontend

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/demo/` | Home page with search functionality and quick action buttons |
| GET | `/demo/pricing` | Pricing page with plan selection and comparison features |
| GET | `/demo/features` | Features showcase page highlighting platform capabilities |
| GET | `/demo/contact` | Contact form page with live chat option |

## API Documentation

Interactive API documentation is automatically generated and available at:

- **Swagger UI**: http://localhost:8000/docs

- **ReDoc**: http://localhost:8000/redoc

## Frontend Demo

A demo frontend is available at http://localhost:8000/demo to test the PostHog integration.

### Tracked Events

The demo pages automatically track various user interactions via PostHog:
- `search_typed` / `search_submitted` - Search interactions
- `button_clicked` - Action button clicks
- `plan_selected` - Pricing plan selection
- `feature_learn_more` / `feature_tried` - Feature engagement
- `contact_form_submitted` - Contact submissions
- And more...

These events will be sent to your PostHog project and can be forwarded back via webhook to test the ingestion pipeline.

## Tutorial: Common Usage

This tutorial walks you through the typical workflow of generating events, viewing them in PostHog, and retrieving user context.

### Step 1: Generate Events via Demo Pages

1. Open your browser and navigate to http://localhost:8000/demo
2. Interact with the demo pages:
3. Each interaction triggers a PostHog event that gets sent to your PostHog project

### Step 2: Check Events in PostHog and Extract User ID

1. Open your **PostHog Dashboard** (https://app.posthog.com or your regional URL)
2. Navigate to **Activity** > **Events** in the left sidebar
3. You'll see a list of recent events from your demo interactions:
   - `$pageview` - Page views
   - `button_clicked` - Button interactions
   - `search_submitted` - Search queries
   - `plan_selected` - Pricing plan selections
   - etc.
4. Click on any event to view its details
5. Find the **`PERSON`** field in the event properties - this is the user ID
   - Example: `018f7a2b-3c4d-5e6f-7890-abcdef123456`
6. Copy this `PERSON` value for the next step

### Step 3: Retrieve User Context

Use the context endpoints to get comprehensive user data for AI/LLM consumption:

**Option A: Structured JSON Context**
```bash
curl http://localhost:8000/context/user/{user_id}
```

Returns detailed JSON with:
- Recent events
- Detected behavioral patterns
- Navigation flow
- Session information
- Suggested help topics

**Option B: LLM-Formatted Text**
```bash
curl http://localhost:8000/context/user/{user_id}/formatted
```

Returns a pre-formatted text string optimized for passing directly to an LLM prompt.

**Example with a real user ID:**
```bash
# Replace with your actual distinct_id from PostHog
curl http://localhost:8000/context/user/018f7a2b-3c4d-5e6f-7890-abcdef123456

# Or for LLM-ready format
curl http://localhost:8000/context/user/018f7a2b-3c4d-5e6f-7890-abcdef123456/formatted
```

You can also test these endpoints directly in the Swagger UI at http://localhost:8000/docs
