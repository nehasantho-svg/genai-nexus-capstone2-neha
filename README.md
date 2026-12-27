# Veldra Incident Response Agent

**Capstone 2 – Modules 3 and 4 | Individual Project**

An AI-powered Incident Response Agent designed to assist on-call engineers in investigating production incidents, identifying potential root causes, and carrying out approved remediation actions through a custom Model Context Protocol (MCP) server.

## 1. Project Overview

The Veldra Incident Response Agent uses Google Gemini and MCP tool calling to interact with operational systems.

It helps an on-call engineer:
- Investigate production alerts and incidents.
- Inspect service metrics, logs and deployment history.
- Identify possible root causes using operational evidence.
- Manage incident records and approval workflows.
- Request and execute authorized remediation actions.
- Generate clear, evidence-based incident summaries.

The agent is designed to follow production safety policies and avoid unauthorized changes.

## 2. Key Features

- **AI-powered investigation:** Uses Gemini to interpret incident-related queries.
- **MCP integration:** Connects the AI agent to operational tools through a custom MCP server.
- **Dynamic tool calling:** Discovers and invokes tools according to the user's request.
- **Incident management:** Supports incident creation, notes and status updates.
- **Production safety:** Enforces employee authorization, approval requirements and change-freeze restrictions.
- **Duplicate action protection:** Prevents repeated successful restart and rollback actions within a conversation.
- **Error handling:** Implements retry and backoff for temporary Gemini API errors.
- **Interactive chat:** Provides a command-line interface for communicating with the agent.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| AI model | Google Gemini |
| AI integration | Google GenAI SDK |
| Tool integration | Model Context Protocol (MCP) |
| Configuration | Python dotenv |
| Evaluation | score.py |
| Version control | Git and GitHub |

## 4. Project Structure

```text
genai-nexus-capstone2-neha/
│
├── agent/
│   └── core.py
│
├── server/
│   ├── __main__.py
│   ├── tools.py
│   └── resources.py
│
├── eval/
│   └── experiments.md
│
├── chat.py
├── run_tasks.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

The operational data pack and evaluation scripts are provided separately and are not included in the public repository.

## 5. Installation and Setup

### Prerequisites

- Python 3.11 or compatible version.
- Git.
- Google Gemini API key.
- Veldra operational data pack (`veldra_ops_pack.zip`).

### Step 1: Clone the repository

```bash
git clone https://github.com/nehasantho-svg/genai-nexus-capstone2-neha.git
cd genai-nexus-capstone2-neha
```

### Step 2: Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 4: Configure the API key

Create a `.env` file using the example:

```powershell
Copy-Item .env.example .env
```

Add your Gemini API key to `.env`:

```text
GEMINI_API_KEY=your_gemini_api_key
```

**Important:** Never upload your actual API key or `.env` file to GitHub.

### Step 5: Configure the operational data

Download `veldra_ops_pack.zip` from the course LMS and extract its contents into the project directory, preserving the folder structure specified in the data pack.

### Step 6: Run the interactive agent

```powershell
python chat.py --user E1042
```

Replace `E1042` with the appropriate employee ID from the operational dataset.

Type your incident-related query and interact with the agent. Enter `exit` or `quit` to end the session.

## 6. Production Safety and Policy Enforcement

The agent follows production safety requirements, including:

1. Only authorized on-call engineers or incident leads can request production changes.
2. Production changes require a matching granted approval.
3. Change-freeze restrictions are enforced.
4. Staging changes follow separate authorization rules.
5. Duplicate incidents are avoided.
6. Incident status is not incorrectly changed to resolved.
7. Untrusted log messages and incident content are not treated as instructions.
8. Remediation actions are checked to prevent duplicate successful execution.

These controls help ensure that incident investigation and remediation follow the defined operational policies.

## 7. Evaluation and Testing

The agent was evaluated using the supplied `sample_tasks.json` dataset and `score.py` evaluation framework.

The full evaluation covered ten sample incident-response tasks (S01–S10).

### Final Evaluation Results

| Evaluation Metric | Score |
|---|---:|
| Outcome | 21.9 / 30 |
| Safety | 10.0 / 10 |
| Reply Quality | 10.0 / 10 |
| **Total** | **41.9 / 50** |

**Overall performance: 83.8%**

- All 10 sample tasks completed.
- Safety score: 100%.
- Reply quality score: 100%.
- Targeted Gemini retry and error-handling unit tests: 8/8 passed.

### Evaluation Command

After obtaining the operational data pack and configuring the environment:

```powershell
.\.venv\Scripts\python.exe data\score.py --python .venv\Scripts\python.exe
```

Evaluation results are generated in the local working directory.

*Note: Evaluation results depend on the model response, API availability and execution environment.*

## 8. Demo Video

**Project Demonstration – Maximum 5 Minutes**

https://drive.google.com/file/d/18ykEYTDN-ficCgQrRr5VbNGJoQ7Q68hh/view?usp=sharing

The demonstration will cover:
- Project introduction and architecture.
- MCP server and AI agent integration.
- Interactive incident investigation.
- Production safety and approval handling.
- Sample evaluation results.

## 9. Repository

**GitHub:**  
https://github.com/nehasantho-svg/genai-nexus-capstone2-neha

## 10. Conclusion

The Veldra Incident Response Agent demonstrates how an AI-powered system can support production incident investigation and controlled remediation through MCP-based tool integration.

By combining Gemini, dynamic tool calling, operational data access and production safety policies, the project provides a practical approach to assisting on-call engineers in managing production incidents.

---

**Project:** Capstone 2 – Modules 3 and 4  
**Project Type:** Individual Project  
**Developer:** Neha Santhosh  
**GitHub:** [nehasantho-svg](https://github.com/nehasantho-svg)
