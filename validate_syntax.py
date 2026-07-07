# -*- coding: utf-8 -*-
"""Validation script: kiểm tra syntax Python/XML cho toàn bộ addons
đã được nâng cấp. Chạy bằng:
   python validate_syntax.py
"""
import ast
import os
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.abspath(__file__))
ADDONS = ['nhan_su', 'quan_ly_khach_hang_cong_viec',
          'quan_ly_cham_cong_luong', 'quan_ly_van_ban']


def walk(root):
    files = []
    for dp, _, fns in os.walk(root):
        for fn in fns:
            if fn.endswith(('.py', '.xml')):
                files.append(os.path.join(dp, fn))
    return sorted(files)


def check_file(path):
    rel = os.path.relpath(path, ROOT)
    try:
        if path.endswith('.py'):
            with open(path, encoding='utf-8') as f:
                ast.parse(f.read(), filename=path)
            return ('OK', rel)
        if path.endswith('.xml'):
            ET.parse(path)
            return ('OK', rel)
        return ('SKIP', rel)
    except SyntaxError as e:
        return ('SYNTAX_ERROR', '%s: %s' % (rel, e))
    except ET.ParseError as e:
        return ('XML_ERROR', '%s: %s' % (rel, e))
    except Exception as e:
        return ('ERROR', '%s: %s' % (rel, e))


def main():
    failed = 0
    total = 0
    for addon in ADDONS:
        addon_path = os.path.join(ROOT, 'addons', addon)
        if not os.path.isdir(addon_path):
            print('MISSING_DIR %s' % addon_path)
            failed += 1
            continue
        print('=' * 60)
        print('Module: %s' % addon)
        print('=' * 60)
        files = walk(addon_path)
        for fp in files:
            status, msg = check_file(fp)
            total += 1
            if status == 'OK':
                print('  [OK]   %s' % msg)
            elif status == 'SKIP':
                pass
            else:
                print('  [%s] %s' % (status, msg))
                failed += 1
    print('=' * 60)
    print('TOTAL: %d files, %d errors' % (total, failed))
    return 0 if failed == 0 else 1


if __name__ == '__main__':
    sys.exit(main())