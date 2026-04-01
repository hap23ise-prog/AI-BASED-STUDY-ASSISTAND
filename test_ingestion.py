from ingestion.master_loader import load_any_file, get_supported_formats

def main():
    print("✅ Supported formats:", get_supported_formats())

    file_path = input("\nEnter file path: ").strip()

    try:
        print("\n⏳ Processing...\n")
        text = load_any_file(file_path)

        print("✅ Extraction Successful!\n")
        print("📄 Preview (first 1000 chars):\n")
        print(text[:1000])

    except Exception as e:
        print("❌ Error:", str(e))


if __name__ == "__main__":
    main()