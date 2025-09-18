from quart import Blueprint, request
from main import MainApp

import json, uuid, asyncio

class Main(Blueprint):
    def __init__(self, root: MainApp, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.root : MainApp = root
        self.orders = []
        
        @self.post('/processing/payment')
        async def processing_payment_main():
            request.authorization = request.authorization or type('Auth', (), {'token': None})()
            if not request.authorization:
                return {"status": "error", "exitcode": 401, "message": "Unauthorized"}, 401
            if request.authorization.token != root.cfg.config.api_key:
                return {"status": "error", "exitcode": 401, "message": "Unauthorized"}, 401
            
            if request.is_json:
                products = await request.get_json()
            else:
                return {"status": "error", "exitcode": 403, "message": "Invalid request body, not an array format"}, 403
            
            o_id = str(uuid.uuid4())
            prd = root.db[1].get_products()
            total_price = 0
            
            self.orders.append({
                "order_id": o_id,
                "client_info": {},
                "products_requested": [
                    {"Id": x[0], "Name": x[1], "Description": x[2], "Price": x[3], "Image": x[4], "Quantity": y[1]} 
                    for x in prd for y in products if x[0] == y[0]
                ],
                "product_ids": products
            })
            
            for p in products:
                for q in prd:
                    if p[0] == q[0]:
                        total_price += (float(q[3].strip('$')) * p[1])
                        
            self.orders[-1]['total_price'] = total_price
            self.orders[-1]['end_price'] = total_price
            
            print(self.orders[-1])
            
            return { 
                "status": "success", 
                "exitcode": 200, 
                "order_id": o_id,
                "price": total_price,
            }, 200
        
        @self.post('/processing/payment/complete')
        async def processing_payment_complete():
            if not request.is_json:
                return {"status": "error", "exitcode": 403, "message": "Invalid request body, not an object format"}, 403
            data = await request.get_json()
            request.authorization = request.authorization or type('Auth', (), {'token': None})()
            if not request.authorization:
                return {"status": "error", "exitcode": 401, "message": "Unauthorized"}, 401
            if request.authorization.token != root.cfg.config.api_key:
                return {"status": "error", "exitcode": 401, "message": "Unauthorized"}, 401
            if not data:
                return {"status": "error", "exitcode": 403, "message": "Invalid request body, not an object format"}, 403
            if 'order_id' not in data or 'client_info' not in data:
                return {"status": "error", "exitcode": 403, "message": "Invalid request body, missing required fields"}, 403
            
            order = next((o for o in self.orders if o['order_id'] == data['order_id']), None)
            if not order:
                return {"status": "error", "exitcode": 404, "message": "Order not found"}, 404
            
            if 'discount_code' in data:
                promo_data = json.load(open('promo_codes.json'))
                
                promo_code = data['discount_code']
                max_discount_price_off_percentage = 0
                discount_percentage = 0
                discount_price = 0
                discount_applied = False
                
                for code in promo_data['promo_codes']:
                    if code['code'] == promo_code and code['valid']:
                        if 'discount_percentage' in code:
                            max_discount_price_off_percentage = code.get('max_discount_price', 0)
                            discount_percentage = code['discount_percentage']
                            discount_applied = True
                            break
                        elif 'discount_price' in code:
                            discount_price = code['discount_price']
                            discount_applied = True
                            break
                    
                if not discount_applied:
                    return {"status": "error", "exitcode": 404, "message": "Promo code not found or invalid"}, 404
                
                total_price = order['total_price']
                discounted_price = total_price - (max(-max_discount_price_off_percentage, total_price * (discount_percentage / 100)) if max_discount_price_off_percentage != 0 else total_price * (discount_percentage / 100)) if discount_price == 0 else max(0, total_price - discount_price)
                order['end_price'] = discounted_price
            
            order['client_info'] = data['client_info']
            
            # Simulate processing delay
            await asyncio.sleep(2)
            
            # Here you would typically save the order to the database
            
            self.orders.remove(order)
            
            return {
                "status": "success",
                "exitcode": 200,
                "currency": "AUD",
                "message": "Payment processed and order completed",
                "order_details": order,
                "final_price": order['end_price']
            }, 200