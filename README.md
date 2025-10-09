# MCA Sentiment Analysis Platform

[![Python Version](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![Flask Version](https://img.shields.io/badge/flask-2.x-blue.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

An AI-powered sentiment analysis platform for analyzing stakeholder feedback on e-consultations from the Ministry of Corporate Affairs (MCA).

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
- [Usage](#usage)
  - [Running the Application](#running-the-application)
  - [User Roles](#user-roles)
- [AI Integration](#ai-integration)
- [Dependencies](#dependencies)
- [Contributing](#contributing)

## Overview

This project is a web-based application designed to streamline the process of collecting and analyzing public feedback on government policies and acts. It provides a user-friendly interface for stakeholders to submit their comments and a powerful admin dashboard for officials to gain insights from the feedback using advanced AI-powered sentiment analysis.

The platform is built with Flask, a Python web framework, and integrates with an AI service for sentiment analysis, summarization, and insights generation.

## Features

### User-Facing Portal

- **User Authentication**: Secure login for stakeholders.
- **Browse Acts**: View a list of acts and policies open for consultation.
- **Submit Feedback**: A simple form to submit comments on various acts.
- **Track Submissions**: View the total number of comments and unique stakeholders.

### Admin Dashboard

- **Secure Admin Login**: Separate login for administrators.
- **Feedback Management**: View all submitted feedback in a centralized table.
- **AI-Powered Sentiment Analysis**: Automatically classify feedback into categories like `Supportive`, `Opposed`, `Suggesting an amendment`, or `Asking a question`.
- **On-Demand Analysis**: Re-run sentiment analysis on all comments with a single click.
- **Data Visualization**: View sentiment distribution through charts and graphs.
- **Word Cloud Generation**: Generate a word cloud from all comments to quickly identify key themes.
- **Enhanced Analytics**: Get insights on total comments, unique stakeholders, and recent activity.
- **Feedback Deletion**: Delete individual comments or all feedback at once.

## Project Structure

```
.
├── app/
│   ├── __init__.py
│   ├── ai_service.py      # AI service integration with Ollama LLM
│   └── app.py             # Merged admin dashboard and feedback form
├── static/
│   ├── css/               # CSS stylesheets
│   └── images/            # Image assets
├── templates/
│   ├── admin_dashboard.html # Admin dashboard template
│   ├── base.html          # Base template
│   ├── feedback/          # Feedback form templates
│   ├── home.html          # User home page
│   └── login.html         # Login page
├── data/
│   └── feedback.csv       # CSV file for storing feedback
├── app.py                 # Main Flask application file
├── pyproject.toml         # Project dependencies for Poetry
├── README.md              # This file
└── ...
```

## Getting Started

### Prerequisites

- [Python 3.12+](https://www.python.org/downloads/)
- [Poetry](https://python-poetry.org/docs/#installation) for dependency management.

### Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-username/mca-sentiment-analysis.git
    cd mca-sentiment-analysis
    ```

2.  **Install dependencies using Poetry:**
    ```bash
    poetry install
    ```

## Usage

### Running the Application

To run the application, use the following command:

```bash
poetry run flask run
```

The application will be available at `http://127.0.0.1:5000`.

### User Roles

-   **User**:
    -   **Username**: `Shubham`
    -   **Password**: `0604`
-   **Admin**:
    -   **Username**: `admin`
    -   **Password**: `admin123`

## AI Integration

The platform integrates with an AI service for sentiment analysis and summarization. The AI service is configured in `app/ai_service.py` and uses an external Ollama LLM endpoint.

-   **Sentiment Analysis**: The `analyze_sentiment` function sends a comment to the AI service and receives a classification.
-   **Summarization**: The `generate_summary` function generates a concise summary of a comment.
-   **Fallback Mechanism**: If the AI service is unavailable, a rule-based fallback mechanism is used for sentiment analysis.

## Dependencies

The project's dependencies are managed with Poetry and are listed in the `pyproject.toml` file. Key dependencies include:

-   `Flask`
-   `pandas`
-   `torch`
-   `transformers`
-   `wordcloud`
-   `requests`

## Contributing

Contributions are welcome! Please feel free to submit a pull request or open an issue for any bugs or feature requests.