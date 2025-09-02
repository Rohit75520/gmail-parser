
import os
import json
import base64
import binascii
import io
import zipfile
import traceback

from flask import Flask, redirect, request, session, url_for, render_template, send_file
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'

app = Flask(__name__)
app.secret_key = "dev_secret_key"  # IMPORTANT: Replace with a real secret key in production

# OAuth 2.0 configuration
CLIENT_SECRETS_FILE = "client_secret.json"
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
API_SERVICE_NAME = "gmail"
API_VERSION = "v1"

@app.route("/")
def index():
    if "credentials" not in session:
        return redirect("authorize")
    return render_template("index.html")

@app.route("/authorize")
def authorize():
    flow = Flow.from_client_secrets_file(
        CLIENT_SECRETS_FILE,
        scopes=SCOPES,
        redirect_uri=url_for("oauth2callback", _external=True)
    )
    authorization_url, state = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent"
    )
    session["state"] = state
    return redirect(authorization_url)

@app.route('/oauth2callback')
def oauth2callback():
    # Get the authorization response from the URL
    authorization_response = request.url

    # Exchange the authorization code for tokens
    Flow.fetch_token(authorization_response=authorization_response)

    # Store the credentials in a session or a database
    credentials = Flow.credentials
    session['credentials'] = {
        'token': credentials.token,
        'refresh_token': credentials.refresh_token,
        'token_uri': credentials.token_uri,
        'client_id': credentials.client_id,
        'client_secret': credentials.client_secret,
        'scopes': credentials.scopes
    }

    return redirect(url_for('success'))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

def credentials_to_dict(credentials):
    return {
        "token": credentials.token,
        "refresh_token": credentials.refresh_token,
        "token_uri": credentials.token_uri,
        "client_id": credentials.client_id,
        "client_secret": credentials.client_secret,
        "scopes": credentials.scopes
    }

def get_query_from_period(period):
    """Constructs a Gmail API query based on the given time period."""
    query_parts = ["has:attachment"]
    time_mapping = {
        "1d": "1d",
        "1w": "7d",
        "1m": "1m",
        "6m": "6m",
    }
    if period in time_mapping:
        query_parts.append(f"newer_than:{time_mapping[period]}")
    
    return " ".join(query_parts)

@app.route("/api/emails")
def list_emails():
    if "credentials" not in session:
        return {"error": "User not logged in"}, 401

    try:
        period = request.args.get('period', '1w')
        query = get_query_from_period(period)

        credentials = Credentials(**session["credentials"])
        gmail = build(API_SERVICE_NAME, API_VERSION, credentials=credentials)

        messages_response = gmail.users().messages().list(userId="me", q=query, maxResults=50).execute()
        messages = messages_response.get("messages", [])
        
        email_data = []

        for message_info in messages:
            msg = gmail.users().messages().get(userId="me", id=message_info["id"]).execute()
            
            payload = msg.get("payload", {})
            headers = payload.get("headers", [])
            
            subject = next((header.get("value") for header in headers if header.get("name") == "Subject"), "No Subject")
            sender = next((header.get("value") for header in headers if header.get("name") == "From"), "Unknown Sender")

            attachments = []
            if "parts" in payload:
                for part in payload.get("parts", []):
                    if part.get("filename"):
                        body = part.get("body", {})
                        attachments.append({
                            "filename": part.get("filename"),
                            "mimeType": part.get("mimeType"),
                            "attachmentId": body.get("attachmentId"),
                            
                            
                            
                            
                            
                            
                        })

            for attachment in attachments:
                email_data.append({
                    "email_id": sender,
                    "subject": subject,
                    "no_of_attachments": len(attachments),
                    "attachment_name": attachment.get("filename"),
                    "file_type": attachment.get("mimeType"),
                    "message_id": msg.get("id"),
                    "attachment_id": attachment.get("attachmentId"),
                    
                    
                    
                    
                    
                    
                })

        return json.dumps(email_data)

    except HttpError as error:
        print(f"An error occurred: {error}")
        return {"error": f"An API error occurred: {error.reason}"}, getattr(error, 'resp', {}).get('status', 500)
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        print(traceback.format_exc()) # Print the full traceback
        return {"error": "An unexpected error occurred."}, 500


@app.route("/api/download_attachments", methods=['POST'])
def download_attachments():
    if "credentials" not in session:
        return {"error": "User not logged in"}, 401

    attachments_to_download = request.get_json()
    if not attachments_to_download:
        return {"error": "No attachments specified"}, 400

    try:
        credentials = Credentials(**session["credentials"])
        gmail = build(API_SERVICE_NAME, API_VERSION, credentials=credentials)

        memory_file = io.BytesIO()
        with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zf:
            for item in attachments_to_download:
                message_id = item.get('message_id')
                
                
                
                
                
                attachment_id = item.get('attachment_id')
                filename = item.get('filename')
                

                if not all([message_id, attachment_id, filename]):
                    continue

                try:
                    attachment_data = gmail.users().messages().attachments().get(
                        userId='me', messageId=message_id, id=attachment_id
                    ).execute()
                    
                    file_data = base64.urlsafe_b64decode(attachment_data['data'].encode('UTF-8'))
                    
                    
                    zip_filename = filename
                    
                    zf.writestr(zip_filename, file_data)
                except HttpError as error:
                    print(f"Error downloading attachment {filename}: {error}")
                    zf.writestr(f"ERROR_DOWNLOADING_{filename}.txt", f"Could not download this file. Error: {error.reason}")

        memory_file.seek(0)
        return send_file(
            memory_file,
            mimetype='application/zip',
            as_attachment=True,
            download_name='attachments.zip'
        )
    except HttpError as error:
        print(f"An API error occurred during download: {error}")
        return {"error": f"An API error occurred: {error.reason}"}, getattr(error, 'resp', {}).get('status', 500)
    except Exception as e:
        print(f"An unexpected error occurred during download: {e}")
        return {"error": "An unexpected error occurred."}, 500


@app.route("/api/download_attachment/<message_id>/<attachment_id>")
def download_single_attachment(message_id, attachment_id):
    if "credentials" not in session:
        return {"error": "User not logged in"}, 401

    filename = request.args.get('filename', 'downloaded_file')
    
    try:
        credentials = Credentials(**session["credentials"])
        gmail = build(API_SERVICE_NAME, API_VERSION, credentials=credentials)

        attachment_data = gmail.users().messages().attachments().get(
            userId='me', messageId=message_id, id=attachment_id
        ).execute()
        
        file_data = base64.urlsafe_b64decode(attachment_data['data'].encode('UTF-8'))
        
        return send_file(
            io.BytesIO(file_data),
            mimetype='application/octet-stream',
            as_attachment=True,
            download_name=filename
        )
    except HttpError as error:
        print(f"An API error occurred during single download: {error}")
        return {"error": f"An API error occurred: {error.reason}"}, getattr(error, 'resp', {}).get('status', 500)
    except Exception as e:
        print(f"An unexpected error occurred during single download: {e}")
        return {"error": "An unexpected error occurred."}, 500

if __name__ == "__main__":
    # This is used when running locally. When deploying to a production environment,
    # a production-ready WSGI server should be used.
    # Make sure to replace client_secret.json with your own credentials.
    if not os.path.exists(CLIENT_SECRETS_FILE):
        print("Missing client_secret.json file. Please create one with your Google API credentials.")
    else:
        app.run(debug=True)

