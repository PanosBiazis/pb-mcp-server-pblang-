"""Fixed service profile validation; no desktop, service or external effects."""
import importlib.util
from test_browser_polyglot import generated_transport
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location("desktop_service", generated_transport() / "desktop_service.py")
service = importlib.util.module_from_spec(spec); spec.loader.exec_module(service)


class ServiceTests(unittest.TestCase):
    def test_property_path_quoting(self):
        self.assertEqual(service.quoted_path('/example/a b/"x"/%n'), '"/example/a b/\\"x\\"/%%n"')
        self.assertEqual(service.quoted_path('/example/a\\b'), '"/example/a\\\\b"')

    def test_unsupported_mount_names(self):
        for value in ["relative", "/a:b", "/a\n", "/a\r", "/a\0", "/a\x7f"]:
            with self.subTest(value=value), self.assertRaises(ValueError): service.quoted_path(value)

    def test_fixed_profile_and_clean_environment(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); launch = service.launch_module()
            runtime = Path('/run/user') / str(os.getuid())
            fake = type('Info', (), {'st_mode': 0o140600})()
            with patch.object(launch, 'verify', return_value=root), patch.object(launch, '_directory'), \
                 patch.object(launch, '_display', return_value={'DISPLAY': ':93', 'XAUTHORITY': str(root / 'auth')}), \
                 patch.object(Path, 'lstat', return_value=fake):
                args, env = service.command(root, 'a'*64, root, {'XDG_RUNTIME_DIR': str(runtime),
                    'LD_PRELOAD': '/untrusted', 'OPENAI_API_KEY': 'fixture', 'DBUS_SESSION_BUS_ADDRESS': 'tcp:host=remote'}, launch)
            self.assertEqual(args[0], '/usr/bin/systemd-run')
            self.assertIn('--unit='+service.UNIT, args)
            self.assertIn('--property=KillMode=control-group', args)
            self.assertIn('--property=Restart=no', args)
            self.assertIn('--property=ProtectHome=tmpfs', args)
            self.assertIn('--property=RestrictAddressFamilies=AF_UNIX', args)
            self.assertIn('--property=ProtectControlGroups=yes', args)
            self.assertNotIn('fixture', str((args, env)))
            self.assertNotIn('/untrusted', str((args, env)))
            self.assertEqual(env['DBUS_SESSION_BUS_ADDRESS'], 'unix:path='+str(runtime / 'bus'))
            self.assertEqual(args[-3:], [str(root / 'transport/desktop_launch.py'), 'a'*64, str(root)])
            self.assertNotIn('--scope', args)

    def test_runtime_must_be_own_user_manager(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); launch = service.launch_module()
            with patch.object(launch, 'verify', return_value=root), patch.object(launch, '_directory'), \
                 patch.object(launch, '_display', return_value={'DISPLAY': ':93', 'XAUTHORITY': str(root / 'auth')}):
                for value in ['', 'relative', temp, '/run/user/999999999']:
                    with self.subTest(value=value), self.assertRaises(ValueError):
                        service.command(root, 'a'*64, root, {'XDG_RUNTIME_DIR': value}, launch)


if __name__ == '__main__': unittest.main()
