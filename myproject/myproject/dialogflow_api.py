import os
import google.cloud.dialogflow as dialogflow
from google.oauth2 import service_account

# Set up Google authentication
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CREDENTIALS_PATH = os.path.join(BASE_DIR, "dialogflow_credentials.json")

credentials = service_account.Credentials.from_service_account_file(CREDENTIALS_PATH)

def get_dialogflow_response(text, session_id="123456"):
    """ Sends user message to Dialogflow and gets response """
    
    client = dialogflow.SessionsClient(credentials=credentials)
    session = client.session_path("crickhub-xqum", session_id)
    
    text_input = dialogflow.TextInput(text=text, language_code="en")
    query_input = dialogflow.QueryInput(text=text_input)
    
    response = client.detect_intent(request={"session": session, "query_input": query_input})
    
    return response.query_result.fulfillment_text
