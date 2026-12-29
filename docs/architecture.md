# ShopNest Storage Locker â€” Architecture

## 1. Two execution modes

### Public demo (`app.py`)
An offline Streamlit showcase with sample data. It does not instantiate Azure clients, read Azure credentials, or perform cloud writes.

### Azure implementation (`azure_app.py`)
The original Azure-connected Streamlit application. It uses `locker.py` for authentication and storage operations. Developers must configure their own Azure subscription and resources.

## 2. Azure implementation components

- `azure_app.py`: Streamlit user interface for upload/browse, tiering, SAS sharing, delivery-zone queries, and flat-versus-hierarchical demonstrations.
- `locker.py`: Azure authentication, Blob/Data Lake operations, tier planning, SAS generation, Table Storage queries, and directory operations.
- `upload.py`: invokes the upload pipeline and initializes delivery-zone records.
- `lifecycle.json`: example lifecycle policy artifact; review before applying.

## 3. Storage layout

The practical design uses:
- Blob container `lake` for orders, products, and reviews.
- Blob container `images` for product SVG images.
- Table `DeliveryZones` for delivery-zone data.
- Azure Files share `warehouse` as a companion file-share practical.

Example lake paths:

```text
lake/
â””â”€â”€ bronze/
    â””â”€â”€ shopnest/
        â”œâ”€â”€ orders/
        â”‚   â””â”€â”€ year=YYYY/
        â”‚       â””â”€â”€ month=MM/
        â”œâ”€â”€ products/
        â””â”€â”€ reviews/
```

Monthly order partitions use year/month path components.

## 4. Authentication and authorization

`locker.py` uses `DefaultAzureCredential`. Local developers can authenticate with Azure CLI (`az login`). Assign the required data-plane RBAC roles at the narrowest practical scope. Do not place credentials in source code or commit `.env`.

## 5. Public demo boundary

The public demo uses sample data only. It must not be described as live-connected to the author's Azure account. Azure resources and credentials are not required to deploy `app.py`.
