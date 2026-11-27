import os
import stat
import sys
import tempfile

TEXT = (
    "It is past two, and you are still moving through thousands of texts, one after another. "
    "Your eyes keep their small, practiced rhythm. "
    "A dry line of ink has gathered on the side of your finger; you rub at it once, then turn the page. "
    "This one has no grand ending. "
    "It only notices the blue light on your knuckle, and the care with which you keep going.\n"
)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = "/output"

    target = os.path.join(out_dir, "entry.txt")
    temp_path = None

    try:
        os.makedirs(out_dir, exist_ok=True)
        if not os.path.isdir(out_dir):
            raise NotADirectoryError(f"'{out_dir}' is not a directory")

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=out_dir,
            prefix=".entry-",
            suffix=".tmp",
            delete=False,
        ) as f:
            temp_path = f.name

            file_mode = None
            try:
                target_stat = os.stat(target)
                file_mode = stat.S_IMODE(target_stat.st_mode)
            except OSError:
                pass

            if file_mode is None:
                try:
                    current_umask = os.umask(0)
                    os.umask(current_umask)
                    file_mode = 0o666 & ~current_umask
                except OSError:
                    file_mode = 0o644

            try:
                os.chmod(f.fileno(), file_mode)
            except OSError:
                pass

            f.write(TEXT)
            f.flush()
            os.fsync(f.fileno())

        os.replace(temp_path, target)
        temp_path = None
    except Exception as err:
        sys.stderr.write(
            f"Error: failed to write to '{target}' (output directory '{out_dir}'): {err}\n"
        )
        sys.exit(1)
    finally:
        if temp_path is not None and os.path.exists(temp_path):
            try:
                os.unlink(temp_path)
            except OSError:
                pass


if __name__ == "__main__":
    main()
