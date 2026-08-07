import pandas as pd
import os
import json

products = pd.read_csv("data/products.csv")
suppliers = pd.read_csv("data/suppliers.csv")
warehouses = pd.read_csv("data/warehouses.csv")
plants = pd.read_csv("data/plants.csv")
customers = pd.read_csv("data/customers.csv")
employees = pd.read_csv("data/employees.csv")
bom = pd.read_csv("data/bom.csv")
contracts = pd.read_csv("data/supplier_contracts.csv")


def product_to_document(row):
    storage = row.get("Storage_Condition", row.get("Storage_Type", ""))
    shelf_life = row.get("Shelf_Life_DAYS", row.get("Shelf_Life_Days", ""))
    content = f"""

Product Information

Product ID : {row["Product_ID"]}

Product Name : {row["Product_Name"]}

Category : {row["Category"]}

Brand : {row["Brand"]}

Shelf Life : {shelf_life}

Storage : {storage}

Plant : {row["Plant_ID"]}

"""
    metadata = {
        "dataset": "products",
        "product_id": row.get("Product_ID",""),
        "category": row.get("Category",""),
        "plant": row.get("Plant_ID",""),
    }
    return {"content": content, "metadata": metadata}

products_docs = products.apply(product_to_document, axis=1).tolist()
print("products docs:", len(products_docs))
print(products_docs[0]["metadata"])
print(products_docs[0]["content"][:200])


def supplier_to_document(row):
    content = f"""
Supplier Information

Supplier ID : {row.get('Supplier_ID','')}
Supplier Name : {row.get('Supplier_Name','')}
Category : {row.get('Supplier_Category','')}
Preferred Status : {row.get('Preferred_Status','')}
Contract : {row.get('Contract_ID','')}
Contact Email : {row.get('Email','')}
Contact Phone : {row.get('Phone','')}
Location : {row.get('City','')}, {row.get('State','')}, {row.get('Country','')}
Description : {row.get('Supplier_Description','')}
Capabilities : {row.get('Capabilities','')}
Certifications : {row.get('Certifications','')}
"""
    metadata = {
        "dataset": "suppliers",
        "supplier_id": row.get("Supplier_ID",""),
        "category": row.get("Supplier_Category",""),
        "city": row.get("City",""),
    }
    return {"content": content, "metadata": metadata}

def warehouse_to_document(row):
    content = f"""
Warehouse Information

Warehouse ID : {row.get('Warehouse_ID','')}
Name : {row.get('Warehouse_Name','')}
Type : {row.get('Warehouse_Type','')}
Plant : {row.get('Plant_ID','')}
Location : {row.get('City','')}, {row.get('State','')}, {row.get('Country','')}
Storage Capacity (pallets) : {row.get('Storage_Capacity_Pallets','')}
Temperature Zone : {row.get('Temperature_Zone','')}
Inventory Policy : {row.get('Inventory_Policy','')}
Manager : {row.get('Warehouse_Manager','')}
"""
    metadata = {
        "dataset": "warehouses",
        "warehouse_id": row.get("Warehouse_ID",""),
        "warehouse_type": row.get("Warehouse_Type",""),
        "plant_id": row.get("Plant_ID",""),
    }
    return {"content": content, "metadata": metadata}

def plant_to_document(row):
    content = f"""
Plant Information

Plant ID : {row.get('Plant_ID','')}
Plant Name : {row.get('Plant_Name','')}
Type : {row.get('Plant_Type','')}
Manufacturing Type : {row.get('Manufacturing_Type','')}
Specialization : {row.get('Specialization','')}
Location : {row.get('City','')}, {row.get('State','')}, {row.get('Country','')}
Daily Capacity : {row.get('Daily_Capacity','')}
Monthly Capacity : {row.get('Monthly_Capacity','')}
Annual Capacity : {row.get('Annual_Capacity','')}
Plant Manager : {row.get('Plant_Manager','')}
Operations Manager : {row.get('Operations_Manager','')}
"""
    metadata = {
        "dataset": "plants",
        "plant_id": row.get("Plant_ID",""),
        "plant_name": row.get("Plant_Name",""),
        "specialization": row.get("Specialization",""),
    }
    return {"content": content, "metadata": metadata}

def customer_to_document(row):
    content = f"""
Customer Information

Customer ID : {row.get('Customer_ID','')}
Customer Name : {row.get('Customer_Name','')}
Type : {row.get('Customer_Type','')}
Business Segment : {row.get('Business_Segment','')}
Location : {row.get('City','')}, {row.get('State','')}, {row.get('Country','')}
Primary Contact : {row.get('Primary_Contact','')}
Email : {row.get('Email','')}
Phone : {row.get('Phone','')}
Preferred Warehouse : {row.get('Preferred_Warehouse_ID','')}
Annual Revenue : {row.get('Annual_Revenue','')}
Credit Risk : {row.get('Credit_Risk','')}
Overall Risk : {row.get('Overall_Risk','')}
"""
    metadata = {
        "dataset": "customers",
        "customer_id": row.get("Customer_ID",""),
        "customer_name": row.get("Customer_Name",""),
        "preferred_warehouse": row.get("Preferred_Warehouse_ID",""),
    }
    return {"content": content, "metadata": metadata}

def employee_to_document(row):
    content = f"""
Employee Information

Employee ID : {row.get('Employee_ID','')}
Name : {row.get('Full_Name','')}
Email : {row.get('Email','')}
Department : {row.get('Department','')}
Designation : {row.get('Designation','')}
Plant : {row.get('Plant_ID','')}
Warehouse : {row.get('Warehouse_ID','')}
Manager ID : {row.get('Manager_ID','')}
Employment Type : {row.get('Employment_Type','')}
Experience Years : {row.get('Experience_Years','')}
Skills : {row.get('Skills','')}
Performance Rating : {row.get('Performance_Rating','')}
"""
    metadata = {
        "dataset": "employees",
        "employee_id": row.get("Employee_ID",""),
        "full_name": row.get("Full_Name",""),
        "department": row.get("Department",""),
    }
    return {"content": content, "metadata": metadata}

def contract_to_document(row):
    content = f"""
Contract Information

Contract ID : {row.get('Contract_ID','')}
Supplier ID : {row.get('Supplier_ID','')}
Title : {row.get('Contract_Title','')}
Type : {row.get('Contract_Type','')}
Category : {row.get('Category','')}
Status : {row.get('Status','')}
Start Date : {row.get('Start_Date','')}
End Date : {row.get('End_Date','')}
Auto Renewal : {row.get('Auto_Renewal','')}
Payment Terms : {row.get('Payment_Terms','')}
Min Order Value : {row.get('Minimum_Order_Value','')}
Max Commitment : {row.get('Maximum_CommitMENT','')}
SLA OTIF : {row.get('SLA_On_Time_Delivery','')}
Quality Target : {row.get('Quality_Target','')}
Penalty Clause : {row.get('Penalty_Clause','')}
Document Path : {row.get('Document_Path','')}
"""
    metadata = {
        "dataset": "contracts",
        "contract_id": row.get("Contract_ID",""),
        "supplier_id": row.get("Supplier_ID",""),
        "status": row.get("Status",""),
    }
    return {"content": content, "metadata": metadata}

def bom_to_document(row):
    content = f"""
BOM Item

BOM ID : {row.get('BOM_ID','')}
Version : {row.get('BOM_Version','')}
Finished Product : {row.get('Finished_Product_ID','')}
Component Seq : {row.get('Component_Sequence','')}
Component ID : {row.get('Component_ID','')}
Component Desc : {row.get('Component_Description','')}
Category : {row.get('Component_Category','')}
Quantity : {row.get('Quantity','')}
UOM : {row.get('UOM','')}
Scrap % : {row.get('Scrap_Percent','')}
Yield % : {row.get('Yield_Percent','')}
Plant : {row.get('Plant_ID','')}
"""
    metadata = {
        "dataset": "bom",
        "bom_id": row.get("BOM_ID",""),
        "finished_product": row.get("Finished_Product_ID",""),
        "component_id": row.get("Component_ID",""),
    }
    return {"content": content, "metadata": metadata}


supplier_docs = suppliers.apply(supplier_to_document, axis=1).tolist()
warehouse_docs = warehouses.apply(warehouse_to_document, axis=1).tolist()
plant_docs = plants.apply(plant_to_document, axis=1).tolist()
customer_docs = customers.apply(customer_to_document, axis=1).tolist()
employee_docs = employees.apply(employee_to_document, axis=1).tolist()
contract_docs = contracts.apply(contract_to_document, axis=1).tolist()
bom_docs = bom.apply(bom_to_document, axis=1).tolist()

print("supplier docs:", len(supplier_docs))
print(supplier_docs[0]["metadata"])
print(supplier_docs[0]["content"][:200])
print("warehouse docs:", len(warehouse_docs))
print(warehouse_docs[0]["metadata"])
print(warehouse_docs[0]["content"][:200])
print("plant docs:", len(plant_docs))
print(plant_docs[0]["metadata"])
print(plant_docs[0]["content"][:200])
print("customer docs:", len(customer_docs))
print(customer_docs[0]["metadata"])
print(customer_docs[0]["content"][:200])
print("employee docs:", len(employee_docs))
print(employee_docs[0]["metadata"])
print(employee_docs[0]["content"][:200])
print("contract docs:", len(contract_docs))
print(contract_docs[0]["metadata"])
print(contract_docs[0]["content"][:200])
print("bom docs:", len(bom_docs))
print(bom_docs[0]["metadata"])
print(bom_docs[0]["content"][:200])


# --- Embedding generation and export ---
try:
    from sentence_transformers import SentenceTransformer
except Exception as e:
    raise RuntimeError("sentence-transformers is required. Install with: pip install -U sentence-transformers")

model = SentenceTransformer("all-MiniLM-L6-v2")

datasets = {
    "products": products_docs,
    "suppliers": supplier_docs,
    "warehouses": warehouse_docs,
    "plants": plant_docs,
    "customers": customer_docs,
    "employees": employee_docs,
    "contracts": contract_docs,
    "bom": bom_docs,
}

os.makedirs("embeddings", exist_ok=True)

for name, docs in datasets.items():
    if not docs:
        continue
    contents = [d["content"] for d in docs]
    # compute embeddings in batches
    embeddings = model.encode(contents, show_progress_bar=False, convert_to_numpy=True)
    out_path = os.path.join("embeddings", f"{name}.ndjson")
    with open(out_path, "w", encoding="utf8") as f:
        for doc, emb in zip(docs, embeddings):
            out = {"content": doc["content"], "metadata": doc["metadata"], "embedding": emb.tolist()}
            f.write(json.dumps(out, ensure_ascii=False) + "\n")
    print(f"Wrote {len(docs)} embeddings to {out_path}")
