import pandas as pd

products = pd.read_csv("data/products.csv")


def product_to_document(row):
    storage = row.get("Storage_Condition", row.get("Storage_Type", ""))
    return f"""

Product Information

Product ID : {row["Product_ID"]}

Product Name : {row["Product_Name"]}

Category : {row["Category"]}

Brand : {row["Brand"]}

Shelf Life : {row["Shelf_Life_Days"]}

Storage : {storage}

Plant : {row["Plant_ID"]}

"""

documents = products.apply(product_to_document, axis=1).tolist()
print("documents count:", len(documents))
print(documents[0][:200])
