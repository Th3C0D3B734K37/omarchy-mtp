#!/usr/bin/python3
"""Behavioral tests with mocked GIO; no device or desktop required."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
A = 'mtp://[usb:001,006]/'
B = 'mtp://Vendor_Phone_serial=2/'
GIO = r'''#!/usr/bin/python3
import json, os, pathlib, sys
p = pathlib.Path(os.environ['TEST_STATE'])
s = json.loads(p.read_text()); args = sys.argv[1:]
with open(os.environ['TEST_CALLS'], 'a') as f: f.write(json.dumps(args)+'\n')
if args == ['mount', '-li']:
    if s.get('enum_fail'): sys.exit(3)
    print('Volume(0): camera\n  activation_root=gphoto2://camera/')
    for uri in s['devices']:
        print('Volume(1): Phone\n  activation_root='+uri)
        if uri in s['mounted']:
            print('Mount(0): Phone -> '+uri+'\n  default_location='+uri)
    for uri in s.get('mount_only', []): print('Mount(0): Phone -> '+uri+'\n  default_location='+uri)
elif args[0] == 'mount':
    if s.get('mount_fail'): sys.exit(2)
    if args[1] == '-u':
        if s.get('unmount_fail'): sys.exit(2)
        if args[2] in s['mounted']: s['mounted'].remove(args[2])
        if args[2] in s.get('mount_only', []): s['mount_only'].remove(args[2])
    else: s['mounted'].append(args[1])
    p.write_text(json.dumps(s))
elif args[0] == 'info':
    if s.get('no_path'): print('type: directory')
    else: print('local path: '+s['paths'][args[-1]])
else: sys.exit(99)
'''
SETSID = r'''#!/usr/bin/python3
import json, os, sys
with open(os.environ['TEST_LAUNCH'], 'w') as f: json.dump(sys.argv[1:], f)
'''

class PhoneTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.d = Path(self.tmp.name); self.home = self.d / 'home'; self.home.mkdir()
        self.fake = self.d / 'bin'; self.fake.mkdir()
        self.state = self.d / 'state.json'; self.calls = self.d / 'calls'; self.launch = self.d / 'launch'
        self.paths = {A: str(self.d / 'mtp:host=one with space'), B: str(self.d / 'mtp:host=two')}
        for path in self.paths.values(): Path(path).mkdir()
        self.env = dict(os.environ, HOME=str(self.home), XDG_STATE_HOME=str(self.d / 'logs'), PATH=str(self.fake)+':'+os.environ['PATH'], TEST_STATE=str(self.state), TEST_CALLS=str(self.calls), TEST_LAUNCH=str(self.launch))
        self.env.pop('PHONE_FM', None)
        self.script('gio', GIO); self.script('setsid', SETSID); self.script('folio', '#!/bin/sh\nexit 0\n'); self.script('thunar', '#!/bin/sh\nexit 0\n'); self.script('sleep', '#!/bin/sh\nexit 0\n')
        self.configure()
    def script(self, name, content):
        p = self.fake / name; p.write_text(content); p.chmod(0o755)
    def configure(self, **kw):
        self.state.write_text(json.dumps(dict(devices=[A], mounted=[], paths=self.paths) | kw))
    def run_cmd(self, path, *args):
        return subprocess.run([str(ROOT / path), *args], env=self.env, capture_output=True, text=True, timeout=10)
    def phone(self, *args): return self.run_cmd('bin/phone', *args)
    def called(self): return [json.loads(x) for x in self.calls.read_text().splitlines()] if self.calls.exists() else []
    def ok(self, result): self.assertEqual(result.returncode, 0, result.stderr)
    def bad(self, result, message): self.assertNotEqual(result.returncode, 0); self.assertIn(message, result.stderr)
    def test_help_no_gio(self): self.ok(self.phone('--help')); self.assertEqual(self.called(), [])
    def test_version(self): self.assertIn('0.1.0', self.phone('--version').stdout)
    def test_bad_option(self): self.bad(self.phone('--bad'), 'Unknown option')
    def test_conflicting_actions(self): self.bad(self.phone('--mount', '--unmount'), 'one action')
    def test_missing_option_value(self): self.bad(self.phone('--device'), 'requires')
    def test_no_device(self): self.configure(devices=[]); self.bad(self.phone(), 'No MTP'); self.ok(self.phone('--list')); self.bad(self.phone('--status'), 'No MTP')
    def test_enumeration_error(self): self.configure(enum_fail=True); self.bad(self.phone('--list'), 'Cannot enumerate')
    def test_list_deduplicates_and_preserves_equals(self):
        self.configure(devices=[A,B], mounted=[B]); r=self.phone('--list'); self.ok(r); self.assertEqual(r.stdout.splitlines(), ['1\tavailable\t'+A,'2\tmounted\t'+B])
    def test_mount_only(self): self.configure(devices=[], mount_only=[A]); self.assertIn('mounted', self.phone('--list').stdout)
    def test_ambiguous(self): self.configure(devices=[A,B]); self.bad(self.phone('--mount'), 'Multiple devices'); self.assertEqual(self.called(), [['mount','-li']])
    def test_bad_selection(self): self.bad(self.phone('--device','9'), 'not found')
    def test_mount_specific_not_other(self):
        self.configure(devices=[A,B], mounted=[A]); self.ok(self.phone('--mount','--device','2')); self.assertIn(['mount',B],self.called())
    def test_already_mounted(self): self.configure(mounted=[A]); self.ok(self.phone('--mount')); self.assertNotIn(['mount',A],self.called())
    def test_mount_failure(self): self.configure(mount_fail=True); self.bad(self.phone('--mount'), 'Mount failed')
    def test_unmount(self): self.configure(mounted=[A]); self.ok(self.phone('--unmount')); self.assertIn(['mount','-u',A],self.called())
    def test_unmount_already(self): self.ok(self.phone('--unmount')); self.assertNotIn(['mount','-u',A],self.called())
    def test_unmount_failure(self): self.configure(mounted=[A],unmount_fail=True); self.bad(self.phone('--unmount'),'Unmount failed')
    def test_missing_fm_no_mount(self): self.bad(self.phone('--fm','does-not-exist-omarchy'), 'not found'); self.assertNotIn(['mount',A],self.called())
    def test_path_exact(self): self.configure(devices=[A,B],mounted=[A,B]); r=self.phone('--path','--device',B); self.ok(r); self.assertEqual(r.stdout.strip(),self.paths[B])
    def test_default_open(self):
        self.ok(self.phone()); self.assertEqual(json.loads(self.launch.read_text()), ['-f','--',str(self.fake/'folio'),self.paths[A]])
        logs=list((self.d/'logs/omarchy-mtp').glob('launch.*')); self.assertEqual(len(logs),1); self.assertEqual(logs[0].stat().st_mode & 0o777,0o600)
    def test_uri_mode(self): self.configure(no_path=True); self.ok(self.phone('--uri','thunar')); self.assertEqual(json.loads(self.launch.read_text())[-1],A)
    def test_no_fuse_path(self): self.configure(no_path=True); self.bad(self.phone(),'no local GVFS path'); self.assertFalse(self.launch.exists())
    def test_environment_fm(self): self.env['PHONE_FM']='thunar'; self.ok(self.phone()); self.assertEqual(json.loads(self.launch.read_text())[-2],str(self.fake/'thunar'))

    @unittest.skipIf(os.geteuid()==0, 'installer must run unprivileged')
    def test_install_reinstall_uninstall(self):
        rc=self.home/'.bashrc'; rc.write_text('alias phone=unrelated\n'); dest=self.home/'.local/bin/phone'
        self.ok(self.run_cmd('install.sh','--skip-deps')); self.assertEqual(dest.read_bytes(),(ROOT/'bin/phone').read_bytes()); self.assertTrue(os.access(dest,os.X_OK))
        self.ok(self.run_cmd('omarchy-mtp.sh','--install','--skip-deps')); self.ok(self.run_cmd('omarchy-mtp.sh','--uninstall')); self.ok(self.run_cmd('uninstall.sh')); self.assertFalse(dest.exists()); self.assertEqual(rc.read_text(),'alias phone=unrelated\n')
    @unittest.skipIf(os.geteuid()==0, 'installer must run unprivileged')
    def test_unrelated_file_preserved(self):
        dest=self.home/'.local/bin/phone'; dest.parent.mkdir(parents=True); dest.write_text('unrelated')
        self.bad(self.run_cmd('install.sh','--skip-deps'),'Refusing'); self.bad(self.run_cmd('uninstall.sh'),'Refusing'); self.assertEqual(dest.read_text(),'unrelated')
    @unittest.skipIf(os.geteuid()==0, 'installer must run unprivileged')
    def test_symlink_preserved(self):
        dest=self.home/'.local/bin/phone'; dest.parent.mkdir(parents=True); target=self.home/'target'; target.write_text('untouched'); dest.symlink_to(target)
        self.bad(self.run_cmd('install.sh','--skip-deps'),'Refusing'); self.bad(self.run_cmd('uninstall.sh'),'Refusing'); self.assertTrue(dest.is_symlink()); self.assertEqual(target.read_text(),'untouched')
    @unittest.skipIf(os.geteuid()==0, 'installer must run unprivileged')
    def test_dependency_check_no_sudo(self):
        self.script('pacman','#!/bin/sh\nexit 1\n'); self.bad(self.run_cmd('install.sh'),'Missing dependencies'); self.assertFalse((self.home/'.local/bin/phone').exists())

if __name__ == '__main__': unittest.main(verbosity=2)
