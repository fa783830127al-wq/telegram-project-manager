import os
import json
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
import asyncio
from concurrent.futures import ThreadPoolExecutor

class DriveService:
    def __init__(self):
        self.creds_json = os.getenv("GOOGLE_CREDENTIALS_JSON")
        self.executor = ThreadPoolExecutor(max_workers=5)
        self.service = self._authenticate()

    def _authenticate(self):
        if not self.creds_json:
            return None
        info = json.loads(self.creds_json)
        creds = service_account.Credentials.from_service_account_info(
            info, scopes=['https://www.googleapis.com/auth/drive']
        )
        return build('drive', 'v3', credentials=creds)

    def _create_folder_sync(self, name, parent_id=None):
        file_metadata = {
            'name': name,
            'mimeType': 'application/vnd.google-apps.folder'
        }
        if parent_id:
            file_metadata['parents'] = [parent_id]
        
        file = self.service.files().create(body=file_metadata, fields='id').execute()
        return file.get('id')

    async def create_folder(self, name, parent_id=None):
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, self._create_folder_sync, name, parent_id)

    def _upload_file_sync(self, file_path, name, folder_id):
        file_metadata = {
            'name': name,
            'parents': [folder_id]
        }
        media = MediaFileUpload(file_path, resumable=True)
        file = self.service.files().create(
            body=file_metadata,
            media_body=media,
            fields='id, webViewLink'
        ).execute()
        
        # Set permission to public as requested
        self.service.permissions().create(
            fileId=file.get('id'),
            body={'type': 'anyone', 'role': 'reader'}
        ).execute()
        
        return file.get('id'), file.get('webViewLink')

    async def upload_file(self, file_path, name, folder_id):
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, self._upload_file_sync, file_path, name, folder_id)

    def _get_storage_quota_sync(self):
        about = self.service.about().get(fields="storageQuota").execute()
        return about.get('storageQuota')

    async def get_storage_usage(self):
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, self._get_storage_quota_sync)
