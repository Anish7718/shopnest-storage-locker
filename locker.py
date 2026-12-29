"""ShopNest Storage Locker - Azure Storage backend."""

import csv
import io
import json
import os
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from azure.core.exceptions import (
    HttpResponseError,
    ResourceExistsError,
    ResourceNotFoundError,
)
from azure.data.tables import TableServiceClient
from azure.identity import DefaultAzureCredential
from azure.storage.blob import (
    BlobSasPermissions,
    BlobServiceClient,
    ContentSettings,
    generate_blob_sas,
)
from dotenv import load_dotenv

load_dotenv()

HERE = Path(__file__).parent
LAKE = "lake"
IMAGES = "images"
ZONES_TABLE = "deliveryzones"

CONTENT_TYPES = {
    ".csv": "text/csv",
    ".json": "application/json",
    ".txt": "text/plain",
    ".svg": "image/svg+xml",
    ".parquet": "application/octet-stream",
}


def get_settings():
    conn_str = os.getenv("AZURE_STORAGE_CONNECTION_STRING", "").strip()
    account = os.getenv("AZURE_STORAGE_ACCOUNT", "").strip()

    if not conn_str and not account:
        raise RuntimeError("Missing AZURE_STORAGE_ACCOUNT in .env")

    source = Path(os.getenv(
        "SOURCE_DIR",
        "../shopnest-data-shapes/data/raw"
    ))

    if not source.is_absolute():
        source = (HERE / source).resolve()

    return {
        "account": account,
        "connection_string": conn_str,
        "source": source,
    }


def clients(settings):
    if settings["connection_string"]:
        return (
            BlobServiceClient.from_connection_string(
                settings["connection_string"]
            ),
            TableServiceClient.from_connection_string(
                settings["connection_string"]
            ),
        )

    credential = DefaultAzureCredential(
        exclude_interactive_browser_credential=True
    )

    account = settings["account"]

    return (
        BlobServiceClient(
            f"https://{account}.blob.core.windows.net",
            credential=credential,
        ),
        TableServiceClient(
            f"https://{account}.table.core.windows.net",
            credential=credential,
        ),
    )


def ensure_containers(blobs):
    for name in (LAKE, IMAGES):
        try:
            blobs.create_container(name)
        except ResourceExistsError:
            pass


def monthly_order_files(orders_csv):
    with orders_csv.open(
        newline="",
        encoding="utf-8-sig"
    ) as file:
        reader = csv.DictReader(file)
        fields = reader.fieldnames

        if not fields or "order_date" not in fields:
            raise ValueError("orders.csv must contain order_date column")

        by_month = {}

        for row in reader:
            month = row["order_date"][:7]
            by_month.setdefault(month, []).append(row)

    files = {}

    for month, rows in sorted(by_month.items()):
        output = io.StringIO()
        writer = csv.DictWriter(
            output,
            fieldnames=fields,
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)

        year, mm = month.split("-")

        path = (
            f"bronze/shopnest/orders/"
            f"year={year}/month={mm}/orders_{month}.csv"
        )

        files[path] = output.getvalue().encode("utf-8")

    return files


def product_svg(product):
    colours = {
        "Kitchen": "#f4a261",
        "Cleaning": "#2a9d8f",
        "Bedroom": "#8e7dbe",
        "Dining": "#e76f51",
        "Decor": "#457b9d",
    }

    fill = colours.get(product["category"], "#999999")
    name = (
        product["name"]
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="320" height="200">'
        f'<rect width="320" height="200" rx="16" fill="{fill}"/>'
        f'<text x="160" y="95" font-family="Arial" '
        f'font-size="18" fill="white" text-anchor="middle">'
        f'{name}</text>'
        f'<text x="160" y="125" font-family="Arial" '
        f'font-size="13" fill="white" text-anchor="middle">'
        f'{product["product_id"]} · {product["category"]}</text>'
        f'</svg>'
    ).encode("utf-8")


def plan_uploads(source):
    orders = source / "orders.csv"
    products_file = source / "products.json"
    reviews_dir = source / "reviews"

    for required in (orders, products_file):
        if not required.exists():
            raise FileNotFoundError(f"Missing source file: {required}")

    if not reviews_dir.exists():
        raise FileNotFoundError(f"Missing reviews directory: {reviews_dir}")

    plan = [
        (LAKE, path, data)
        for path, data in monthly_order_files(orders).items()
    ]

    plan.append((
        LAKE,
        "bronze/shopnest/products/products.json",
        products_file.read_bytes(),
    ))

    for review in sorted(reviews_dir.glob("*.txt")):
        plan.append((
            LAKE,
            f"bronze/shopnest/reviews/{review.name}",
            review.read_bytes(),
        ))

    products = json.loads(
        products_file.read_text(encoding="utf-8")
    )

    for product in products:
        plan.append((
            IMAGES,
            f"products/{product['product_id']}.svg",
            product_svg(product),
        ))

    return plan


def upload_all(blobs, source):
    ensure_containers(blobs)
    done = []

    for container, path, data in plan_uploads(source):
        suffix = Path(path).suffix

        blob = blobs.get_blob_client(container, path)

        blob.upload_blob(
            data,
            overwrite=True,
            content_settings=ContentSettings(
                content_type=CONTENT_TYPES.get(
                    suffix,
                    "application/octet-stream",
                )
            ),
            metadata={
                "source": "shopnest-export",
                "uploaded_by": "locker.py",
            },
        )

        done.append({
            "container": container,
            "blob": path,
            "size_kb": round(len(data) / 1024, 1),
            "result": "uploaded",
        })

    return done


def is_folder(blob):
    return (
        (blob.get("metadata") or {}).get("hdi_isfolder")
        == "true"
    )


def list_blobs(blobs, container, prefix=""):
    rows = []

    for blob in blobs.get_container_client(container).list_blobs(
        name_starts_with=prefix,
        include=["metadata"],
    ):
        if is_folder(blob):
            continue

        rows.append({
            "blob": blob.name,
            "size_kb": round(blob.size / 1024, 1),
            "tier": blob.blob_tier or "Default",
            "content_type": blob.content_settings.content_type,
        })

    return rows


def folder_tree(blobs, container, prefix="", depth=0):
    lines = []

    for item in blobs.get_container_client(container).walk_blobs(
        name_starts_with=prefix,
        delimiter="/",
        include=["metadata"],
    ):
        if not item.name.endswith("/") and is_folder(item):
            continue

        name = item.name[len(prefix):]

        if name.endswith("/"):
            lines.append("    " * depth + "📁 " + name)
            lines += folder_tree(
                blobs,
                container,
                item.name,
                depth + 1,
            )
        else:
            lines.append("    " * depth + "📄 " + name)

    return lines


def tier_plan(blob_name, today):
    if "/month=" not in blob_name:
        return "Hot"

    year = int(blob_name.split("year=")[1][:4])
    month = int(blob_name.split("month=")[1][:2])

    age = (today.year - year) * 12 + today.month - month

    if age <= 1:
        return "Hot"
    if age <= 5:
        return "Cool"
    return "Archive"


def apply_tiering(blobs, today):
    changes = []

    container = blobs.get_container_client(LAKE)

    for blob in container.list_blobs(
        name_starts_with="bronze/shopnest/orders/"
    ):
        if is_folder(blob):
            continue

        target = tier_plan(blob.name, today)
        current = blob.blob_tier or "Hot"

        if current != target:
            container.get_blob_client(
                blob.name
            ).set_standard_blob_tier(target)

            changes.append({
                "blob": blob.name,
                "from": current,
                "to": target,
            })

    return changes


def try_read(blobs, container, path):
    try:
        data = blobs.get_blob_client(
            container,
            path,
        ).download_blob().readall()

        return (
            "✅ "
            + data.decode(
                "utf-8",
                errors="replace",
            ).splitlines()[0][:120]
        )

    except HttpResponseError as exc:
        if exc.error_code == "BlobArchived":
            return (
                "🧊 Blob is in Archive tier. "
                "Rehydrate to Hot or Cool before reading."
            )
        raise


def share_link(blobs, settings, container, path, minutes=30):
    start = datetime.now(timezone.utc) - timedelta(minutes=5)
    expiry = datetime.now(timezone.utc) + timedelta(minutes=minutes)

    blob = blobs.get_blob_client(container, path)

    common = {
        "account_name": blob.account_name,
        "container_name": container,
        "blob_name": path,
        "permission": BlobSasPermissions(read=True),
        "start": start,
        "expiry": expiry,
    }

    if settings["connection_string"]:
        sas = generate_blob_sas(
            account_key=blobs.credential.account_key,
            **common,
        )
    else:
        key = blobs.get_user_delegation_key(
            key_start_time=start,
            key_expiry_time=expiry,
        )

        sas = generate_blob_sas(
            user_delegation_key=key,
            **common,
        )

    return f"{blob.url}?{sas}"


ZONES = [
    ("UttarPradesh", "201301", "Noida", 1, True),
    ("UttarPradesh", "201310", "Greater Noida", 2, True),
    ("UttarPradesh", "201001", "Ghaziabad", 2, True),
    ("UttarPradesh", "226001", "Lucknow", 3, True),
    ("Delhi", "110001", "New Delhi", 1, True),
    ("Delhi", "110017", "Saket", 1, True),
    ("Delhi", "110085", "Rohini", 2, True),
    ("Haryana", "122001", "Gurugram", 1, True),
    ("Haryana", "121001", "Faridabad", 2, True),
    ("Maharashtra", "400001", "Mumbai", 3, True),
    ("Maharashtra", "411001", "Pune", 3, True),
    ("Maharashtra", "440001", "Nagpur", 4, False),
    ("Karnataka", "560001", "Bengaluru", 3, True),
    ("Karnataka", "570001", "Mysuru", 4, False),
    ("Telangana", "500001", "Hyderabad", 3, True),
    ("TamilNadu", "600001", "Chennai", 4, True),
    ("WestBengal", "700001", "Kolkata", 4, True),
    ("Rajasthan", "302001", "Jaipur", 3, True),
    ("Rajasthan", "342001", "Jodhpur", 5, False),
    ("Kerala", "682001", "Kochi", 5, False),
]


def load_zones(tables):
    table = tables.create_table_if_not_exists(ZONES_TABLE)

    for state, pincode, city, days, cod in ZONES:
        table.upsert_entity({
            "PartitionKey": state,
            "RowKey": pincode,
            "City": city,
            "DeliveryDays": days,
            "CashOnDelivery": cod,
        })

    return len(ZONES)


def timed(fn):
    start = time.perf_counter()
    result = fn()

    return result, round(
        (time.perf_counter() - start) * 1000,
        1,
    )


def zone_point_lookup(tables, state, pincode):
    table = tables.get_table_client(ZONES_TABLE)

    try:
        return timed(
            lambda: dict(
                table.get_entity(
                    partition_key=state,
                    row_key=pincode,
                )
            )
        )

    except ResourceNotFoundError:
        return None, 0.0


def zones_in_state(tables, state):
    table = tables.get_table_client(ZONES_TABLE)

    return timed(
        lambda: [
            dict(entity)
            for entity in table.query_entities(
                "PartitionKey eq @s",
                parameters={"s": state},
            )
        ]
    )


def zones_without_cod(tables):
    table = tables.get_table_client(ZONES_TABLE)

    return timed(
        lambda: [
            dict(entity)
            for entity in table.query_entities(
                "CashOnDelivery eq false"
            )
        ]
    )


def account_info(blobs):
    info = blobs.get_account_information()

    return {
        "sku": info.get("sku_name"),
        "kind": info.get("account_kind"),
        "hierarchical_namespace": info.get(
            "is_hns_enabled",
            False,
        ),
    }


def rename_folder(blobs, settings, old, new):
    if not settings["connection_string"]:
        from azure.storage.filedatalake import (
            DataLakeServiceClient,
        )

        credential = DefaultAzureCredential(
            exclude_interactive_browser_credential=True
        )

        lake = DataLakeServiceClient(
            f"https://{settings['account']}.dfs.core.windows.net",
            credential=credential,
        )

        directory = lake.get_file_system_client(
            LAKE
        ).get_directory_client(old.rstrip("/"))

        _, ms = timed(
            lambda: directory.rename_directory(
                f"{LAKE}/{new.rstrip('/')}"
            )
        )

        return {
            "namespace": "hierarchical",
            "operations": 1,
            "ms": ms,
        }

    container = blobs.get_container_client(LAKE)

    names = [
        blob.name
        for blob in container.list_blobs(
            name_starts_with=old
        )
    ]

    def copy_then_delete():
        for name in names:
            source = container.get_blob_client(name)
            target = container.get_blob_client(
                new + name[len(old):]
            )

            props = source.get_blob_properties()

            target.upload_blob(
                source.download_blob().readall(),
                overwrite=True,
                content_settings=props.content_settings,
                metadata=props.metadata,
            )

            source.delete_blob()

    _, ms = timed(copy_then_delete)

    return {
        "namespace": "flat",
        "operations": 2 * len(names),
        "ms": ms,
    }
