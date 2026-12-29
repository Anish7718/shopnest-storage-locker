"""Upload ShopNest M1 data into Azure Storage."""

from locker import (
    IMAGES,
    LAKE,
    clients,
    folder_tree,
    get_settings,
    load_zones,
    upload_all,
)

def main():
    settings = get_settings()
    blobs, tables = clients(settings)

    print("=" * 60)
    print("SHOPNEST STORAGE LOCKER - DATA UPLOAD")
    print("=" * 60)

    print(f"\nSource directory: {settings['source']}")

    done = upload_all(blobs, settings["source"])

    uploaded = [row for row in done if row["result"] == "uploaded"]

    lake_files = [
        row for row in uploaded
        if row["container"] == LAKE
    ]

    image_files = [
        row for row in uploaded
        if row["container"] == IMAGES
    ]

    print("\nUPLOAD SUMMARY")
    print("-" * 40)

    print(f"Lake files: {len(lake_files)}")
    print(f"Product images: {len(image_files)}")

    print(
        f"Lake size: "
        f"{sum(row['size_kb'] for row in lake_files):,.1f} KB"
    )

    print("\nDATA LAKE FOLDER TREE")
    print("-" * 40)

    tree = folder_tree(blobs, LAKE)

    print("\n".join(tree))

    print("\nTABLE STORAGE")
    print("-" * 40)

    count = load_zones(tables)

    print(f"Delivery zones loaded: {count}")

    print("\nUpload completed successfully!")


if __name__ == "__main__":
    main()
