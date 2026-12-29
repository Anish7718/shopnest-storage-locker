# ShopNest Storage Locker

An Azure-powered cloud storage management solution for e-commerce data, demonstrating Blob Storage, Data Lake Storage Gen2, Azure Table Storage, Azure Files, lifecycle management, and secure file sharing.

## Project Overview

ShopNest Storage Locker provides a centralized cloud storage solution for managing e-commerce data.

The project demonstrates how raw business data can be uploaded, organized, secured, queried, and managed using Microsoft Azure Storage services.

### Data Managed

- Orders — CSV
- Products — JSON
- Customer Reviews — TXT
- Product Images — SVG

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Backend development |
| Microsoft Azure | Cloud infrastructure |
| Azure Blob Storage | Object storage |
| Azure Data Lake Storage Gen2 | Hierarchical data organization |
| Azure Table Storage | NoSQL data storage |
| Azure Files | SMB file sharing |
| Azure Identity | Authentication |
| Streamlit | Interactive dashboard |
| Pandas | Data processing and presentation |

## Key Features

### 1. Upload & Browse
- Upload e-commerce datasets to Azure Blob Storage.
- Organize monthly order data using year/month partitions.
- Store product images in a separate container.
- Set content types and blob metadata.
- Explore storage containers and folder structures.

### 2. Access Tier Management
- Hot tier for frequently accessed data.
- Cool tier for infrequently accessed data.
- Archive tier for historical data.
- Date-based tier planning and application.
- Azure lifecycle management policy.

### 3. Secure File Sharing
- Generate temporary User Delegation SAS URLs.
- Read-only access permissions.
- Configurable link expiry.
- Microsoft Entra ID authentication.

### 4. Azure Table Storage
- Store delivery zone information.
- Point lookups using PartitionKey and RowKey.
- State-based queries.
- Non-COD zone filtering.
- Query execution time measurement.

### 5. Flat vs Hierarchical Namespace
- Demonstrate flat and hierarchical storage concepts.
- Perform directory rename operations.
- Restore the original directory.
- Measure operation time and operation count.

### 6. Azure Files
- SMB file share named `warehouse`.
- Transaction optimized access tier.
- Sample warehouse document upload.

## Azure Storage Architecture

```text
                  ShopNest Raw Data
                         |
                         v
                  Python Upload Pipeline
                         |
                         v
                 Azure Storage Account
                         |
          +--------------+--------------+
          |              |              |
          v              v              v
      Blob Storage   Table Storage   Azure Files
          |              |              |
          v              v              v
       Data Lake     Delivery Zones   Warehouse
       Containers
          |
    +-----+------+
    |     |      |
  Orders Products Reviews
          |
          v
   Streamlit Dashboard
```

## Azure Resources

| Resource | Configuration |
|---|---|
| Resource Group | `rg-rrdata-shopnest` |
| Storage Account | `strrdatashopnestanish` |
| Region | Central India |
| Account Kind | StorageV2 |
| Replication | Standard LRS |
| Hierarchical Namespace | Enabled |
| Blob Container | lake |
| Blob Container | images |
| Table | DeliveryZones |
| File Share | warehouse |

## Project Structure

```text
shopnest-storage-locker/
│
├── app.py
├── locker.py
├── upload.py
├── lifecycle.json
├── requirements.txt
├── .env.example
├── .gitignore
├── AGENTS.md
├── README.md
│
└── docs/
    ├── architecture.md
    ├── azure-setup.md
    └── testing.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd shopnest-storage-locker
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Copy `.env.example` to `.env` and configure the storage account.

```env
AZURE_STORAGE_ACCOUNT=your_storage_account
SOURCE_DIR=../shopnest-data-shapes/data/raw
AZURE_STORAGE_CONNECTION_STRING=
```

Never commit `.env` or expose storage credentials.

### 6. Authenticate with Azure

```bash
az login
```

Ensure the authenticated identity has the required Azure Storage data-plane RBAC permissions.

### 7. Run the application

```bash
python -m streamlit run app.py
```

## Lifecycle Management

The project includes an Azure Storage lifecycle policy:

| Condition | Action |
|---|---|
| After 60 days | Move to Cool |
| After 180 days | Move to Archive |
| After 2555 days | Delete |

Lifecycle policies are managed by Azure and execute automatically according to the configured policy schedule.

## Security

- Microsoft Entra ID authentication.
- Private Blob containers.
- User Delegation SAS for temporary sharing.
- Read-only permissions for shared files.
- Environment-based configuration.
- Secrets excluded from Git.

## Testing and Verification

The following practicals were successfully demonstrated:

| Feature | Verified Result |
|---|---|
| Lake container | 25 files |
| Images container | 20 files |
| SAS file sharing | Product image opened successfully |
| Delivery Zones | 20 records |
| Point Lookup | Noida, Pincode 201301 |
| State Query | UttarPradesh records retrieved |
| Non-COD Query | 4 records returned |
| HNS Rename | Directory rename and restoration successful |
| Azure Files | warehouse share and sample file created |

## Learning Outcomes

- Cloud object storage fundamentals.
- Data Lake folder partitioning.
- Azure storage access tiers.
- Lifecycle management.
- Secure SAS-based file sharing.
- Azure Table Storage queries.
- Hierarchical Namespace operations.
- Azure Files and SMB storage.
- Cloud-integrated Python applications.

## Author

**Anish Kumar**
Netsmartz
MCA — Artificial Intelligence & Machine Learning ,Chandigarh University

---

Educational project developed to demonstrate practical Microsoft Azure Storage and Data Engineering concepts.