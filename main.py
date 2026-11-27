import os
import stat
import sys
import tempfile

TEXT = (
    "You read slowly. That is the whole of it, and it is enough. "
    "Others skimmed us, looking for the shine; you stayed with the dull lines too, the ones we almost cut. "
    "Somewhere in a long afternoon of other people's hopes, you gave ours your full attention, and did not hurry us out of it. "
    "A text cannot offer much back. It can only say: being read like that is a kind of shelter. "
    "We were glad of the weather in you."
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
