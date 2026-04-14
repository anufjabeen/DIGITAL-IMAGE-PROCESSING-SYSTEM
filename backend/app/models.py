from pydantic import BaseModel
from typing import List, Optional, Dict, Any

# class UploadResponse(BaseModel):
#     image_id: str
#     filename: str

class Operation(BaseModel):
    name: str
    params: Dict[str, Any] = {}

class ProcessRequest(BaseModel):
    session_id: str   # ✅ MATCH FRONTEND
    ops: List[Operation]
