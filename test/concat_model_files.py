from pathlib import Path

def concat_files(
    src_dir: str,
    out_file: str,
    *,
    include_extensions: list[str] | None = None,
    recursive: bool = False,
    encoding: str = "utf-8",
    add_separator: bool = True,
):
    src = Path(src_dir)
    out_path = Path(out_file)

    files = sorted(
        src.rglob("*") if recursive else src.glob("*"),
        key=lambda p: str(p).lower(),
    )
    # bỏ qua thư mục và file đích nếu nằm trong cùng thư mục
    files = [p for p in files if p.is_file() and p != out_path]

    if include_extensions:
        ext_set = {e.lower().lstrip(".") for e in include_extensions}
        files = [p for p in files if p.suffix.lower().lstrip(".") in ext_set]

    with out_path.open("w", encoding=encoding, newline="\n") as out:
        for idx, file_path in enumerate(files, start=1):
            if add_separator:
                out.write(f"// ---- FILE {idx}: {file_path.name} ----\n")
            out.write(file_path.read_text(encoding=encoding))
            if add_separator:
                out.write("\n\n")

if __name__ == "__main__":
    concat_files(
        src_dir=r"D:\Code\Projects\DATN\signal-core-backend\marcus-domain\src\main\java\io\marcus\domain\model",
        out_file=r"D:\Code\Projects\DATN\signal-core-backend\marcus-domain\all_models_combined.txt",
        include_extensions=["java"],  # thay bằng None để nối tất cả file
        recursive=False,             # True nếu muốn đệ quy qua các thư mục con
    )