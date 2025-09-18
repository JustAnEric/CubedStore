from db import DB

database = DB()

for x in database.get_products():
    print(x)

task_done = False
    
while task_done == False:
    action = input("What do you want to do? (add/delete/edit/view) ").strip().lower()
    if action == "view":
        product_id = input("Enter product ID to view: ")
        product = database.get_product_by_id(product_id)
        if product and database.product_id_exists(product_id):
            print(f"Product ID: {product[0]}\nName: {product[1]}\nDescription: {product[2]}\nPrice: {product[3]}\nImage: {product[4]}")
        else:
            print("Product not found.")
    elif action == "delete":
        product_id = input("Enter product ID to delete: ")
        database.delete_product(product_id)
        print(f"Product with ID {product_id} deleted.")
    elif action == "edit":
        product_id = input("Enter product ID to edit: ")
        if not database.product_id_exists(product_id):
            print("Product not found.")
            continue
        field = input("Which field do you want to edit? (name/description/price/image) ").strip().lower()
        if field == "name":
            new_value = input("Enter new name: ")
            database.edit_product_name(product_id, new_value)
        elif field == "description":
            new_value = input("Enter new description: ")
            database.edit_product_description(product_id, new_value)
        elif field == "price":
            new_value = input("Enter new price: ")
            database.edit_product_price(product_id, new_value)
        elif field == "image":
            new_value = input("Enter new image URL: ")
            database.edit_product_image(product_id, new_value)
        else:
            print("Invalid field.")
    elif action == "add":
        print("Adding a new product.")
        print("Please provide the following details:")
        product_name = input("Product name? ")
        product_description = input("Product description? ")
        product_price = input("Product price? ")
        product_image = input("Product image URL? ")

        database.add_product(product_name, product_description, product_price, product_image)
        print("Product added successfully.")
    else:
        task_done = True
print("Task done, exiting now.")