import requests
import logging

logger = logging.getLogger(__name__)

class NvidiaClient:
    """
    Client to communicate with NVIDIA NIM API using the Kimi-k2.6 model.
    """
    def __init__(self, api_key: str, model: str = "moonshotai/kimi-k2.6"):
        self.api_key = api_key
        self.model = model
        # Updated to the integrate URL provided by user
        self.url = "https://integrate.api.nvidia.com/v1/chat/completions"

    def call(self, system_prompt: str, user_prompt: str) -> str:
        """
        Sends a request to the NVIDIA API.
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        # Integrating the exact payload from the user's working snippet
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "max_tokens": 16384,
            "temperature": 1.0,
            "top_p": 1.0,
            "stream": False,
            "chat_template_kwargs": {"thinking": True}, # Enabling native thinking mode
        }

        try:
            response = requests.post(self.url, headers=headers, json=payload)
            response.raise_for_status()
            result = response.json()
            return result['choices'][0]['message']['content']
        except Exception as e:
            logger.error(f"Nvidia API Error: {e}")
            return f"API Error: {str(e)}"
