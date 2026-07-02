""" 
STT     Dữ liệu/Endpoint gửi lên                        Kết quả hiện tại (Mã HTTP + Body)       Kết quả đúng mong muốn              Lỗi phát hiện
1       PUT /orders/999/status với status="SHIPPING"    HTTP 200                                HTTP 404                            không dừng khi order_id không tồn tại
                                                        "statusCode": 200,                      "detail":"Order not found"
                                                        "data": null
2       PUT /orders/1/status với status="TRONG_SANG"    HTTP 200                                HTTP 400                            trả lỗi bằng return thay vì raise
                                                        "error": "Trạng thái không hợp lệ"      "detail":"Trạng thái không hợp lệ"            
"""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()

orders_db = [
    {"id": 1, "customer_name": "Nguyen Van A", "status": "PENDING"},
    {"id": 2, "customer_name": "Tran Thi B", "status": "SHIPPING"}
]


class StatusUpdate(BaseModel):
    status: str


@app.get("/orders/{order_id}")
def get_order(order_id: int):
    return next((o for o in orders_db if o["id"] == order_id), None)


@app.put("/orders/{order_id}/status")
def update_order_status(order_id: int, data: StatusUpdate):
    order = next((o for o in orders_db if o["id"] == order_id), None)

    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    if data.status not in ["PENDING", "SHIPPING", "DELIVERED"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Trạng thái không hợp lệ"
        )

    if order:
        order["status"] = data.status

    return {"statusCode": 200, "message": "Cập nhật thành công", "data": order}
