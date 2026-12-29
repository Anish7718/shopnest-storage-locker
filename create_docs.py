from pathlib import Path

content = """# ShopNest Storage Locker — System Architecture

## 1. Project Overview

ShopNest Storage Locker is an Azure-based cloud storage management application for e-commerce datasets.

It demonstrates Blob Storage, Data Lake Storage Gen2, Azure Table Storage, Azure Files, lifecycle management and secure file sharing.

## 2. Technology Stack

- Python 3.12
- Microsoft Azure
- Azure Blob Storage
- Azure Data Lake Storage Gen2
- Azure Table Storage
- Azure Files
- Azure Identity
- Streamlit
- Pandas

## 3. Application Architecture

ShopNest Raw Dataset
    |
    v
Python Upload Pipeline
    |
    v
Azure Storage Account
    |
    +-- Blob Storage
    |       |
    |       +-- lake container
    |       +-- images container
    |
    +-- Table Storage
    |       |
    |       +-- DeliveryZones
    |
    +-- Azure Files
            |
            +-- warehouse share

Azure Storage Services
    |
    v
Streamlit Dashboard
    |
    v
User Interaction

## 4. Application Components

### app.py

Streamlit frontend providing five modules:

1. Upload and Browse
2. Access Tiers
3. Share a File
4. Delivery Zones
5. Flat vs Hierarchical

### locker.py

Azure backend responsible for:

- Azure authentication
- Blob Storage operations
- Data Lake operations
- SAS generation
- Table Storage queries
- Directory rename operations
- Storage account information

### upload.py

Responsible for:

- Preparing storage containers
- Reading source datasets
- Uploading project files
- Initializing delivery zone records

## 5. Azure Storage Services

### Azure Blob Storage

Containers:

- lake
- images

The lake container stores orders, products and customer reviews.

The images container stores product images.

### Azure Data Lake Storage Gen2

Hierarchical Namespace is enabled.

Data structure:

lake/
    bronze/
        shopnest/
            orders/
                year=2026/
                    month=01/
                    month=02/
            products/
            reviews/

Monthly partitions organize order data by year and month.

### Azure Table Storage

Table: DeliveryZones

| Property | Description |
|---|---|
| PartitionKey | State |
| RowKey | Pincode |
| City | Delivery city |
| DeliveryDays | Estimated delivery time |
| CashOnDelivery | COD availability |

Supported operations:

- Point lookup
- State-based queries
- Non-COD filtering

### Azure Files

File share: warehouse

Demonstrates SMB-based shared file storage for warehouse documents.

## 6. Authentication and Security

The application uses Microsoft Entra ID through Azure Identity.

DefaultAzureCredential is used for passwordless Azure authentication.

Security practices:

- Private Blob containers
- RBAC-based authorization
- Read-only User Delegation SAS
- Short-lived SAS links
- Environment-based configuration
- No credentials committed to Git

## 7. Lifecycle Management

Configured Azure lifecycle policy:

| Data Age | Action |
|---|---|
| More than 60 days | Cool tier |
| More than 180 days | Archive tier |
| More than 2555 days | Delete |

Azure evaluates lifecycle policies automatically.

## 8. Storage Access Tiers

Hot:
Used for frequently accessed data.

Cool:
Used for infrequently accessed data.

Archive:
Used for long-term storage. Archived blobs require rehydration before normal access.

## 9. Flat vs Hierarchical Namespace

Flat Namespace:
- Folder-like paths are represented using blob name prefixes.
- Renaming generally requires copy and delete operations.

Hierarchical Namespace:
- Supports directory-level operations.
- Directory renaming can be performed as a namespace operation.

## 10. End-to-End Data Flow

1. Read ShopNest source datasets.
2. Prepare monthly order partitions.
3. Upload data to Azure Blob Storage.
4. Organize data using Data Lake Gen2.
5. Store delivery records in Table Storage.
6. Store warehouse documents in Azure Files.
7. Manage historical data through lifecycle policies.
8. Access storage operations through Streamlit.

## 11. Learning Outcomes

- Cloud object storage
- Data Lake architecture
- Data partitioning
- Storage access tiers
- Lifecycle management
- SAS-based secure sharing
- NoSQL Table Storage
- Hierarchical Namespace
- Azure Files and SMB
- Python cloud integration

## 12. Project Summary

ShopNest Storage Locker demonstrates practical integration of Microsoft Azure Storage services through a Python-based interactive dashboard.
"""

Path("docs/architecture.md").write_text(content, encoding="utf-8")
print("Architecture documentation created successfully.")
print("Characters:", len(content))
