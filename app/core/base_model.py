import urllib.request
import os

class BaseModel:
    def _download_with_headers(self, url: str, file_path: str):
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            with open(file_path, 'wb') as f:
                f.write(response.read())
