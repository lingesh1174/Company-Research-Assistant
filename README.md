# Eightfold AI Agent: Conversational Account Plan Generator

This repository contains the implementation for the **Company Research Assistant (Account Plan Generator)**, which was selected from the assigned problem statements.

The objective is to build and demonstrate a conversational AI agent that can:

* Generate strategic account plans
* Exhibit intelligent agentic behavior (e.g., conflict detection)
* Allow user refinement and interactive updates

---

## 1. Project Overview

The application uses a **multi-step orchestration pipeline** powered by the **Gemini 2.5 Flash** model. It is implemented using **Streamlit** to deliver an interactive web-based workflow.

### **Problem Statement Addressed**

**Company Research Assistant (Account Plan Generator)**

### **Interaction Mode**

Step-based flow (simulating conversational progression through structured steps and user feedback).

---

## 2. Architecture and Design Decisions

The application follows a **Modular Agent Pattern**, breaking the workflow into clean, reusable Python classes for higher-quality prompting and control.

### **Modular Components**

| Component                | Responsibility              | Technical Implementation             | Design Justification (Agentic Behavior)                                |
| ------------------------ | --------------------------- | ------------------------------------ | ---------------------------------------------------------------------- |
| **app.py**               | Frontend / State Management | Streamlit, `st.session_state`        | Provides user interface, preserves generated content and user edits.   |
| **main_agent.py**        | Orchestrator & Flow Control | Python Class (`run()`)               | Manages pipeline: Scan → Detect → Write, streams progress updates.     |
| **research_scanner.py**  | Data Ingestion & Synthesis  | Gemini API (Google Search Grounding) | Fetches and synthesizes company insights from multiple online sources. |
| **conflict_detector.py** | Analytical Reasoning        | Dedicated LLM Prompt                 | Identifies risks, inconsistencies, and conflicting strategic points.   |
| **gemini_writer.py**     | Content Generation          | Dedicated LLM Prompts                | Formats and writes the final Account Plan and Executive Summary.       |
| **config.py**            | Congiguration of API        | Configure the Gemini API             | Cofiguration                                                           |

---

## 3. Meeting Evaluation Criteria

### **A. Conversational Quality & Agentic Behaviour**

This system is intentionally built for transparency, collaboration, and reasoning.

| Requirement                  | Implementation                                                                                                  |
| ---------------------------- | --------------------------------------------------------------------------------------------------------------- |
| Updates during research      | `on_update` callback streams progress logs (e.g., "Starting multi-source fetch", "Running conflict detection"). |
| Agentic Behavior             | Conflict Detection step acts as an internal reasoning pass, revealing hidden risks.                             |
| User updates select sections | Editable `st.text_area` + **Apply edits** button re-generates plan based on user's custom changes.              |
| Conversational quality       | Step-wise flow encourages discussion, review, and refinement.                                                   |

### **B. Demonstration Scenarios (User Personas)**

| User Persona       | Supported By                                                    |
| ------------------ | --------------------------------------------------------------- |
| **Efficient User** | One-click: "Run full report" mode.                              |
| **Confused User**  | Guided step labels + detailed Progress Log + Conflict Overview. |
| **Chatty User**    | Freeform refinement using "Apply edits".                        |
| **Edge Case User** | Raw data expander + correction via edits.                       |

---

## 4. Setup and Run Instructions

### **Prerequisites**

* Python 3.8+
* Google Gemini API Key

### **Installation**

```bash
git clone [your_repo_link]
cd [your_repo_name]
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Add your API key:
Create a `.env` file in the project root:

```bash
GEMINI_API_KEY="YOUR_API_KEY_HERE"
```

### **Run the Application**

```bash
streamlit run app.py
```

Then open the browser URL (usually `http://localhost:8501`).

Enter a company name (e.g., **Qualcomm**, **Rivian**, **Adobe**) and click **Start / Continue** to begin the research workflow.

---

### **End of README**
