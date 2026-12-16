import tempfile
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_adapters


class BuildAdapterSecurityTests(unittest.TestCase):
    def test_rejects_path_outside_repository(self):
        outside = Path(tempfile.gettempdir()) / "mopper-outside-test"
        with self.assertRaises(ValueError):
            build_adapters.ensure_inside(build_adapters.ROOT, outside)

    def test_rejects_symlink_in_destination_chain(self):
        with tempfile.TemporaryDirectory(dir=build_adapters.ROOT) as temp_dir:
            temp = Path(temp_dir)
            outside = temp / "outside"
            outside.mkdir()
            link = temp / "linked-output"
            try:
                link.symlink_to(outside, target_is_directory=True)
            except (OSError, NotImplementedError):
                self.skipTest("directory symlinks are not available")

            with self.assertRaises(ValueError):
                build_adapters.ensure_inside(build_adapters.ROOT, link / "generated.md")

    def test_rejects_symlinks_in_source_tree(self):
        with tempfile.TemporaryDirectory(dir=build_adapters.ROOT) as temp_dir:
            temp = Path(temp_dir)
            outside = temp / "outside-source.txt"
            outside.write_text("test")
            try:
                (temp / "source-link.txt").symlink_to(outside)
            except (OSError, NotImplementedError):
                self.skipTest("file symlinks are not available")

            with self.assertRaises(ValueError):
                build_adapters.ensure_no_symlinks(temp)


if __name__ == "__main__":
    unittest.main()
