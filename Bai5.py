from fastapi import FastAPI, HTTPException, status, Request
from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

app = FastAPI()

orders_db = [
    {"id": 1, "code": "SP001", "status": "PENDING"},
    {"id": 2, "code": "SP002", "status": "DELIVERED"}
]

class ResponseOrder(BaseModel):
    status_code: int
    message: str
    data: Optional[Any] = None
    error: Optional[str] = None
    timestamp: str
    path: str

def create_response(status_code: int, message: str, data:Any , error: str , path: str):
    return ResponseOrder(
        status_code =status_code,
        message = message,
        data = data,
        error = error,
        timestamp = datetime.now().isoformat(),
        path = path
    )

def make_response(status_code: int, message: str, data: Any = None, error:str = None, path:str = None):
    return JSONResponse(
        status_code = status_code,
        content = {
            "statusCode" : status_code,
            "message" : message,
            "data" : data,
            "error": error,
            "timestamp": datetime.now().isoformat(),
            "path": path
        }
    )

@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exception: HTTPException):
    return make_response(
        status_code=exception.status_code,
        message=exception.detail,
        path=request.url.path
    )

@app.exception_handler(Exception)
def global_exception_handler(request: Request, exception: Exception):
    return make_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message="He thong gap su co loi",
        error=str(exception),
        path=request.url.path
    )

@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exception: RequestValidationError):
    return make_response(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        message="Dữ liệu gửi lên không hợp lệ (Validation Error)",
        error=exception.errors(),
        path=request.url.path
    )

@app.delete("/orders/{order_id}")
def delete_order(order_id: int, request: Request):
    order = next((o for o in orders_db if o["id"] == order_id), None)
    if not order:
        raise HTTPException(
            status_code= status.HTTP_404_NOT_FOUND,
            detail="Khong tim thay don hang"
        )
        
    if order["status"] == "DELIVERED":
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail="Đơn hàng đã ở trạng thái DELIVERED"
        )
    
    order["status"] = "CANCELLED"
    return create_response(
        status_code = status.HTTP_200_OK,
        message = "Huy don hang thanh cong",
        data = order,
        error = None,
        path = request.url.path
    )