"""
Odoo JSON-RPC Client.

Provides abstraction over Odoo's JSON-RPC interface for read/write operations.
Used by the API Gateway to interact with OpenEduCat backend.
"""
from typing import Any, Dict, List, Optional
import json

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings


class OdooClient:
    """
    Async JSON-RPC client for Odoo.
    
    Handles authentication, session management, and CRUD operations.
    """

    def __init__(
        self,
        url: Optional[str] = None,
        db: Optional[str] = None,
    ):
        self.url = url or settings.odoo_url
        self.db = db or settings.odoo_db
        self._uid: Optional[int] = None
        self._password: Optional[str] = None
        self._session_id: Optional[str] = None

    async def authenticate(
        self,
        username: str,
        password: str,
    ) -> bool:
        """
        Authenticate with Odoo and store session.
        
        Returns True if authentication successful, False otherwise.
        """
        result = await self._call(
            "/web/session/authenticate",
            {
                "db": self.db,
                "login": username,
                "password": password,
            },
        )
        
        if result and result.get("uid"):
            self._uid = result["uid"]
            self._password = password
            return True
        return False

    async def search_read(
        self,
        model: str,
        domain: List = None,
        fields: List[str] = None,
        limit: int = 80,
        offset: int = 0,
        order: str = None,
    ) -> List[Dict]:
        """
        Search and read records from Odoo.
        
        Args:
            model: Odoo model name (e.g., 'res.partner')
            domain: Search domain filter
            fields: Fields to return
            limit: Maximum records to return
            offset: Record offset for pagination
            order: Sort order
            
        Returns:
            List of matching records
        """
        return await self._call_model(
            model,
            "search_read",
            [domain or []],
            {
                "fields": fields or [],
                "limit": limit,
                "offset": offset,
                "order": order,
            },
        )

    async def read(
        self,
        model: str,
        ids: List[int],
        fields: List[str] = None,
    ) -> List[Dict]:
        """Read specific records by ID."""
        return await self._call_model(
            model,
            "read",
            [ids],
            {"fields": fields or []},
        )

    async def create(
        self,
        model: str,
        values: Dict,
    ) -> int:
        """
        Create a new record.
        
        Returns: ID of created record
        """
        return await self._call_model(model, "create", [values])

    async def write(
        self,
        model: str,
        ids: List[int],
        values: Dict,
    ) -> bool:
        """Update existing records."""
        return await self._call_model(model, "write", [ids, values])

    async def unlink(
        self,
        model: str,
        ids: List[int],
    ) -> bool:
        """Delete records."""
        return await self._call_model(model, "unlink", [ids])

    async def search_count(
        self,
        model: str,
        domain: List = None,
    ) -> int:
        """Count matching records."""
        return await self._call_model(model, "search_count", [domain or []])

    async def execute_kw(
        self,
        model: str,
        method: str,
        args: List = None,
        kwargs: Dict = None,
    ) -> Any:
        """Execute any model method."""
        return await self._call_model(model, method, args or [], kwargs or {})

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
    )
    async def _call_model(
        self,
        model: str,
        method: str,
        args: List,
        kwargs: Dict = None,
    ) -> Any:
        """Call an Odoo model method via JSON-RPC."""
        if not self._uid:
            raise RuntimeError("Not authenticated. Call authenticate() first.")
        
        return await self._call(
            "/web/dataset/call_kw",
            {
                "model": model,
                "method": method,
                "args": args,
                "kwargs": kwargs or {},
            },
        )

    async def _call(
        self,
        endpoint: str,
        params: Dict,
    ) -> Any:
        """Make JSON-RPC call to Odoo."""
        url = f"{self.url}{endpoint}"
        
        payload = {
            "jsonrpc": "2.0",
            "method": "call",
            "params": params,
            "id": None,
        }

        headers = {"Content-Type": "application/json"}
        if self._session_id:
            headers["Cookie"] = f"session_id={self._session_id}"

        async with httpx.AsyncClient() as client:
            response = await client.post(
                url,
                content=json.dumps(payload),
                headers=headers,
                timeout=30.0,
            )
            
            # Store session cookie
            if "session_id" in response.cookies:
                self._session_id = response.cookies["session_id"]

            result = response.json()

        if "error" in result:
            error = result["error"]
            message = error.get("data", {}).get("message", str(error))
            raise OdooError(message)

        return result.get("result")


class OdooError(Exception):
    """Odoo API error."""
    pass


# Singleton client instance
_odoo_client: Optional[OdooClient] = None


async def get_odoo_client() -> OdooClient:
    """Get or create Odoo client instance."""
    global _odoo_client
    if _odoo_client is None:
        _odoo_client = OdooClient()
    return _odoo_client


# OpenEduCat-specific operations
class OpenEduCatClient:
    """
    High-level client for OpenEduCat operations.
    
    Provides domain-specific methods for education management.
    """

    def __init__(self, odoo: OdooClient):
        self.odoo = odoo

    async def get_students(
        self,
        limit: int = 50,
        offset: int = 0,
        program_id: Optional[int] = None,
    ) -> List[Dict]:
        """Get students from OpenEduCat."""
        domain = []
        if program_id:
            domain.append(("course_id", "=", program_id))
        
        return await self.odoo.search_read(
            "op.student",
            domain=domain,
            fields=[
                "id", "name", "student_code", "email", "mobile",
                "birth_date", "course_id", "batch_id", "state",
            ],
            limit=limit,
            offset=offset,
        )

    async def get_student(self, student_id: int) -> Optional[Dict]:
        """Get single student by ID."""
        students = await self.odoo.read(
            "op.student",
            [student_id],
            fields=[
                "id", "name", "student_code", "email", "mobile",
                "birth_date", "course_id", "batch_id", "state",
                "partner_id", "parent_ids",
            ],
        )
        return students[0] if students else None

    async def get_courses(self) -> List[Dict]:
        """Get all courses/programs."""
        return await self.odoo.search_read(
            "op.course",
            fields=["id", "name", "code", "department_id"],
        )

    async def get_batches(
        self,
        course_id: Optional[int] = None,
    ) -> List[Dict]:
        """Get batches/classes."""
        domain = []
        if course_id:
            domain.append(("course_id", "=", course_id))
        
        return await self.odoo.search_read(
            "op.batch",
            domain=domain,
            fields=["id", "name", "code", "course_id", "start_date", "end_date"],
        )

    async def get_fees(
        self,
        student_id: Optional[int] = None,
    ) -> List[Dict]:
        """Get fee records."""
        domain = []
        if student_id:
            domain.append(("student_id", "=", student_id))
        
        return await self.odoo.search_read(
            "op.student.fees.details",
            domain=domain,
            fields=[
                "id", "student_id", "fees_line_id", "amount",
                "date", "product_id", "state",
            ],
        )
