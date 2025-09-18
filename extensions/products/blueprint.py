from quart import Blueprint, request
from main import MainApp

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd

import json

class Main(Blueprint):
    def __init__(self, root: MainApp, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.root : MainApp = root
        
        @self.get('/products')
        async def products_main():
            request.authorization = request.authorization or type('Auth', (), {'token': None})()
            if not request.authorization:
                return {"status": "error", "exitcode": 401, "message": "Unauthorized"}, 401
            if request.authorization.token != root.cfg.config.api_key:
                return {"status": "error", "exitcode": 401, "message": "Unauthorized"}, 401
            return { 
                "status": "success", 
                "exitcode": 200, 
                "products": [
                    {"Id": x[0], "Name": x[1], "Description": x[2], "Price": x[3], "Image": x[4]} 
                for x in root.db[1].get_products()] or json.load(open('default_products.json'))
            }
        
        @self.get('/products/<product_id>')
        async def products_detail(product_id):
            request.authorization = request.authorization or type('Auth', (), {'token': None})()
            if not request.authorization:
                return {"status": "error", "exitcode": 401, "message": "Unauthorized"}, 401
            if request.authorization.token != root.cfg.config.api_key:
                return {"status": "error", "exitcode": 401, "message": "Unauthorized"}, 401
            product = root.db[1].get_product_by_id(product_id)
            if product:
                return {
                    "status": "success",
                    "exitcode": 200,
                    "product": {
                        "Id": product[0],
                        "Name": product[1],
                        "Description": product[2],
                        "Price": product[3],
                        "Image": product[4]
                    }
                }
            else:
                return {
                    "status": "error",
                    "exitcode": 404,
                    "message": "Product not found"
                }, 404
        
        @self.post('/products/<product_id>/edit')
        async def products_edit(product_id):
            data = await request.get_json()
            request.authorization = request.authorization or type('Auth', (), {'token': None})()
            if not request.authorization:
                return {"status": "error", "exitcode": 401, "message": "Unauthorized"}, 401
            if request.authorization.token != root.cfg.config.api_key:
                return {"status": "error", "exitcode": 401, "message": "Unauthorized"}, 401
            if not data:
                return {"status": "error", "exitcode": 400, "message": "No data provided"}, 400
            
            if 'Name' in data:
                root.db[1].edit_product_name(product_id, data['Name'])
            if 'Description' in data:
                root.db[1].edit_product_description(product_id, data['Description'])
            if 'Price' in data:
                root.db[1].edit_product_price(product_id, data['Price'])
            if 'Image' in data:
                root.db[1].edit_product_image(product_id, data['Image'])
            
            return {"status": "success", "exitcode": 200, "message": "Product updated successfully"}
        
        @self.get('/products/algo/recommended')
        async def products_recommended():
            request.authorization = request.authorization or type('Auth', (), {'token': None})()
            if not request.authorization:
                return {"status": "error", "exitcode": 401, "message": "Unauthorized"}, 401
            if request.authorization.token != root.cfg.config.api_key:
                return {"status": "error", "exitcode": 401, "message": "Unauthorized"}, 401
            
            product_id = request.headers.get('Derivative')
            
            products = [
                {"Id": x[0], "Name": x[1], "Description": x[2], "Price": x[3], "Image": x[4]} 
                for x in root.db[1].get_products()
            ]
            
            products_data = pd.DataFrame(products)
            products_data["Text"] = products_data["Name"] + " " + products_data["Description"]
            
            vectorizer = TfidfVectorizer(stop_words='english')
            tfidf_matrix = vectorizer.fit_transform(products_data["Text"])
            cos_sim = cosine_similarity(tfidf_matrix)
            
            def recommend_similar_products(product_id, top_n=4):
                index = products_data.index[products_data["Id"] == int(product_id)].tolist()[0]
                similarity_scores = list(enumerate(cos_sim[index]))
                sorted_scores = sorted(similarity_scores, key=lambda x: x[1], reverse=True)
                
                # skip the first one (it's the same product), take top_n
                similar_indices = [i for i, score in sorted_scores[1:top_n+1]]
                return products_data.iloc[similar_indices][["Id", "Name", "Price", "Image"]]
            
            recommended_products = recommend_similar_products(product_id)
            recommended_list = recommended_products.to_dict(orient='records')
            rl = []
            
            for x in recommended_list:
                for y in products:
                    rl.append(y) if x['Id'] == y['Id'] else None
            
            return {
                "status": "success",
                "exitcode": 200,
                "products": rl
            }