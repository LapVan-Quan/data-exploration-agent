# LapVanQuan_Professional-Services-Challenge-2026

## Setup Instructions:

### 1. Clone the repository
- Open VSCode and open the target folder.
- Open the terminal there and run:
```bash
git clone https://github.com/LapVan-Quan/LapVanQuan_Professional-Services-Challenge-2026.git

cd LapVanQuan_Professional-Services-Challenge-2026
``` 

### 2. Setup environment
- Need to have Anaconda installed to use Conda environment.
- Recreate conda environment from the `environment.yml` file by opening the terminal and run:

```bash
make env
```

### 3. Install packages for UI components
- Open the terminal and run:

```bash
make package
```

### 4. Structure the .env file
- Due to privacy I could not provide my .env file with my API keys.
- First, create .env at the same location as .env.example file.
- Then structure your .env file by following the .env.example file.
- This application needs Cerebras API key and LangSmith API key.

    **1. Cerebras API key**
    - Go to https://cloud.cerebras.ai/
    - Sign up a Cerebras account.
    - Click on the **API Keys** section on the left menu to navigate to the API keys page.
    - Copy the API key and paste it to the `CEREBRAS_API_KEY` variable in the `.env` file.

    **2. LangSmith API key**
    - Go to https://smith.langchain.com/
    - Sign up a LangSmith account.
    - Click on the **Settings** button located in the bottom left corner of the page.
    - In the **Settings** menu, find and select the **API Keys** section.
    - Create the API key, then copy and paste it to the `LANGSMITH_API_KEY` variable in the `.env` file.

### 5. Load data from csv to SQLite database
- Open the terminal and run:

```bash
make load
```

### 6. Run the LangGraph API server in development mode
- Open the terminal and run:
```bash
make run
```
- The LangGraph API server will be available at http://localhost:3000 by default.

### 7. Open and connect the Chat UI to LangGraph API server
There are 2 ways to open the Chat UI:

#### 1. Use the site deployed by LangChain
- Go to https://agentchat.vercel.app/
- Make sure you allow your browser to access local network.
- Copy your LangSmith API key from .env file and paste to field `LangSmith API Key` for debugging (Optional).
- Click on **Continue** button, it will take to the Chat UI.
- Now, the application is ready to use, feel free to ask questions related to your database.

#### 2. Run the Chat UI locally
- Make sure you have Nodejs and npm (Node Package Manager) installed.
- Clone the Chat UI repo to your local machine by running:
```bash
git clone https://github.com/langchain-ai/agent-chat-ui.git

cd agent-chat-ui
```
- Install packages by running:
```bash
npm install
```
- Run the app by running:
```bash
npm run dev
```
- This app will be available at http://localhost:3000 by default.
- Copy your LangSmith API key from .env file and paste to field `LangSmith API Key` for debugging (Optional).
- Click on **Continue** button, it will take to the Chat UI.
- Now, the application is ready to use, feel free to ask questions related to your database.

## Design
### Ingestion Process
![Ingestion Process](images/IngestionProcess.drawio.png)

### Agent Workflow
![Agent Workflow](images/AgentWorkflow.drawio.png)
