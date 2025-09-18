from quart import Blueprint, request
from main import MainApp

import json

class Main(Blueprint):
    def __init__(self, root: MainApp, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.root : MainApp = root
        
        @self.post('/discounts/after_promo_code')
        async def promo_codes_main():
            request.authorization = request.authorization or type('Auth', (), {'token': None})()
            if not request.authorization:
                return {"status": "error", "exitcode": 401, "message": "Unauthorized"}, 401
            if request.authorization.token != root.cfg.config.api_key:
                return {"status": "error", "exitcode": 401, "message": "Unauthorized"}, 401
            
            if request.is_json:
                products = await request.get_json()
            else:
                return {"status": "error", "exitcode": 403, "message": "Invalid request body, not an array format"}, 403
            
            promo_data = json.load(open('promo_codes.json'))
            
            if 'promo_code' not in products:
                return {"status": "error", "exitcode": 403, "message": "Promo code is required"}, 403
            if 'product_ids' not in products:
                return {"status": "error", "exitcode": 403, "message": "Product IDs are required"}, 403
            
            promo_code = products['promo_code']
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
            
            total_price = 0
            prd = root.db[1].get_products()
            
            for p in products['product_ids']:
                for q in prd:
                    if p[0] == q[0]:
                        total_price += (float(q[3].strip('$')) * p[1])
            
            return { 
                "status": "success",
                "exitcode": 200,
                "start_price": total_price,
                "end_price": total_price - (max(-max_discount_price_off_percentage, total_price * (discount_percentage / 100)) if max_discount_price_off_percentage != 0 else total_price * (discount_percentage / 100)) if discount_price == 0 else max(0, total_price - discount_price),
                "discount_applied": discount_applied,
                "discount_percentage": discount_percentage,
                "discount_price": discount_price,
                "discounted_price": total_price - (max(-max_discount_price_off_percentage, total_price * (discount_percentage / 100)) if max_discount_price_off_percentage != 0 else total_price * (discount_percentage / 100)) if discount_price == 0 else max(0, total_price - discount_price),
                "type": "percentage" if discount_percentage > 0 else "fixed" if discount_price > 0 else "none",
                "max_discount_price_off_percentage": max_discount_price_off_percentage
            }, 200