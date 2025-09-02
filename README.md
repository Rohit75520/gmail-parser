# Gmail Attachment Reader

## Description

This is a simple web application built with Flask and Python that allows users to securely log in with their Google account and view emails that contain attachments from their Gmail inbox. The application provides features to filter emails by a specific time period and export the filtered list to a CSV file.

## Features

*   **Secure Google OAuth 2.0 Login:** Authenticates users securely using the official Google API client libraries.
*   **Attachment-focused:** Lists only emails that contain one or more attachments.
*   **Time-based Filtering:** Filter emails from the last day, week, month, or 6 months.
*   **CSV Export:** Export the list of emails and their attachments to a CSV file.
*   **Web-based UI:** Simple and intuitive interface to view and export email data.

## Prerequisites

*   Python 3.6+
*   pip (Python package installer)

## Setup and Installation

1.  **Clone the Repository** (or ensure you have the project files).

2.  **Create a Virtual Environment:**
    It is highly recommended to use a virtual environment to manage project dependencies.

    ```bash
    # Navigate to the project directory
    cd /path/to/gmail-reader

    # Create a virtual environment
    python -m venv venv

    # Activate the virtual environment
    # On Linux/macOS:
    source venv/bin/activate
    # On Windows:
    # venv\Scripts\activate
    ```

3.  **Install Dependencies:**
    Install all the required Python packages using the `requirements.txt` file.

    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up Google API Credentials:**
    This application requires Google API credentials to access the Gmail API.

    *   Go to the [Google Cloud Console](https://console.cloud.google.com/).
    *   Create a new project or select an existing one.
    *   Enable the **Gmail API** for your project. You can find it in the "APIs & Services" > "Library".
    *   Go to "APIs & Services" > "Credentials".
    *   Click "Create Credentials" and choose "OAuth client ID".
    *   Select "Web application" as the application type.
    *   Under "Authorized redirect URIs", add `http://localhost:5000/oauth2callback`.
    *   Click "Create". You will be shown a client ID and client secret.
    *   Click the "Download JSON" button to download your credentials.
    *   Rename the downloaded file to `client_secret.json` and place it in the root directory of this project (`/home/rohit/gmail-reader/`).

## Running the Application

Once the setup is complete, you can run the application with the following command:

```bash
python app.py
```

The application will be available at `http://localhost:5000` in your web browser.

## How to Use

1.  **Login:** When you first open the application, you will be redirected to a Google login page to authorize the application to access your Gmail account.
2.  **Fetch Emails:** Once logged in, you will see the main interface.
    *   Select a time period from the dropdown menu (e.g., "1 Week", "1 Month").
    *   Click the "Fetch Emails" button.
    *   The application will display a table listing all emails with attachments found within that time period.
3.  **Export Data:**
    *   After fetching the emails, click the "Export to CSV" button.
    *   A CSV file named `emails.csv` containing the data from the table will be downloaded to your computer.

---
