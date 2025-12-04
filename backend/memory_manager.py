"""
Memory Management Layer
Handles saving and loading user memories
MVP: Uses JSON file storage (can be upgraded to Google Sheets or DB)
"""
import json
import os
from datetime import datetime
from typing import List, Dict
from difflib import SequenceMatcher

MEMORY_FILE = "memories.json"

class MemoryManager:
    """Manages user memories with simple JSON file storage"""

    def __init__(self, storage_file: str = MEMORY_FILE):
        self.storage_file = storage_file
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        """Create storage file if it doesn't exist"""
        if not os.path.exists(self.storage_file):
            with open(self.storage_file, "w", encoding="utf-8") as f:
                json.dump({}, f)

    def save_memory(self, user_id: str, content: str) -> bool:
        """
        Save a memory for a user

        Args:
            user_id: User identifier
            content: Memory content to save

        Returns:
            True if successful
        """
        try:
            # Load existing memories
            data = self._load_all_data()

            if user_id not in data:
                data[user_id] = []

            # Create new memory entry
            memory = {
                "content": content,
                "timestamp": datetime.now().isoformat(),
                "active": True
            }

            data[user_id].append(memory)

            # Save back to file
            with open(self.storage_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            return True
        except Exception as e:
            print(f"Error saving memory: {e}")
            return False

    def load_memories(self, user_id: str) -> List[Dict[str, str]]:
        """
        Load all active memories for a user

        Args:
            user_id: User identifier

        Returns:
            List of memory dictionaries
        """
        try:
            data = self._load_all_data()

            if user_id not in data:
                return []

            # Return only active memories
            return [
                mem for mem in data[user_id]
                if mem.get("active", True)
            ]
        except Exception as e:
            print(f"Error loading memories: {e}")
            return []

    def forget_memory(self, user_id: str, text: str) -> bool:
        """
        Mark a memory as inactive based on text similarity

        Args:
            user_id: User identifier
            text: Text to match against memories

        Returns:
            True if a memory was forgotten
        """
        try:
            data = self._load_all_data()

            if user_id not in data:
                return False

            # Find most similar active memory
            best_match_idx = -1
            best_similarity = 0.0

            for idx, memory in enumerate(data[user_id]):
                if not memory.get("active", True):
                    continue

                similarity = self._text_similarity(text.lower(), memory["content"].lower())
                if similarity > best_similarity:
                    best_similarity = similarity
                    best_match_idx = idx

            # If we found a good match (>50% similarity), mark as inactive
            if best_match_idx >= 0 and best_similarity > 0.5:
                data[user_id][best_match_idx]["active"] = False

                # Save back to file
                with open(self.storage_file, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)

                return True

            return False
        except Exception as e:
            print(f"Error forgetting memory: {e}")
            return False

    def _load_all_data(self) -> Dict:
        """Load all data from storage file"""
        try:
            with open(self.storage_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    @staticmethod
    def _text_similarity(text1: str, text2: str) -> float:
        """Calculate similarity between two texts (0.0 to 1.0)"""
        return SequenceMatcher(None, text1, text2).ratio()


# Google Sheets adapter (optional, for future upgrade)
class GoogleSheetsMemoryManager(MemoryManager):
    """
    Alternative implementation using Google Sheets
    TODO: Implement using gspread library
    """

    def __init__(self, spreadsheet_id: str, credentials_path: str):
        """
        Initialize Google Sheets memory manager

        Args:
            spreadsheet_id: Google Sheets spreadsheet ID
            credentials_path: Path to Google service account credentials JSON
        """
        # TODO: Initialize Google Sheets client
        # import gspread
        # from oauth2client.service_account import ServiceAccountCredentials
        #
        # scope = ['https://spreadsheets.google.com/feeds']
        # creds = ServiceAccountCredentials.from_json_keyfile_name(credentials_path, scope)
        # self.client = gspread.authorize(creds)
        # self.sheet = self.client.open_by_key(spreadsheet_id).sheet1
        pass

    def save_memory(self, user_id: str, content: str) -> bool:
        """Save memory to Google Sheets"""
        # TODO: Implement
        # timestamp = datetime.now().isoformat()
        # self.sheet.append_row([user_id, content, timestamp, True])
        return True

    def load_memories(self, user_id: str) -> List[Dict[str, str]]:
        """Load memories from Google Sheets"""
        # TODO: Implement
        # all_records = self.sheet.get_all_records()
        # return [r for r in all_records if r['user_id'] == user_id and r['active']]
        return []
