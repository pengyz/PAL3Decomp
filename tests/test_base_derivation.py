"""基类偏移/祖先名派生（#300）：由注释 `bases` 派生，不硬编码类名。"""
import os
import sys
import unittest

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(_REPO, 'pipeline', 'gen'))
os.environ.setdefault('PROJECT_ROOT', _REPO)


class TestBaseDerivation(unittest.TestCase):
    def test_nonzero_base_offset_derived(self):
        from annotation_view import base_offset_map
        self.assertEqual(base_offset_map('UICaption'), {'PalScriptWaitObj': 68})

    def test_zero_offset_base_not_in_map(self):
        from annotation_view import base_offset_map
        self.assertEqual(base_offset_map('CCBRoleState'), {})

    def test_ancestor_names_transitive(self):
        from annotation_view import ancestor_names
        names = ancestor_names('UICaption')
        self.assertIn('PalScriptWaitObj', names)
        self.assertIn('UIWnd', names)

    def test_ancestor_names_missing_class(self):
        from annotation_view import ancestor_names
        self.assertEqual(ancestor_names('NoSuchClass_ForTest'), set())


if __name__ == '__main__':
    unittest.main()
