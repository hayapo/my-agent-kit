import importlib.util
import sys
from pathlib import Path
import unittest
from unittest import mock


REPO = Path(__file__).resolve().parents[1]
SOURCE = REPO / 'agent-packages/chief-of-agents/scripts/orchestrate.py'
sys.path.insert(0, str(SOURCE.parent))
spec = importlib.util.spec_from_file_location('orchestration_templates', SOURCE)
orchestrate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(orchestrate)
TEMPLATES = REPO / 'herdr-core/templates'
BIN = '~/.config/agent-orchestration/bin/agent-orchestration'


def frontmatter(path):
    lines = path.read_text().splitlines()
    end = lines.index('---', 1)
    return dict(line.split(': ', 1) for line in lines[1:end])


class TemplateTests(unittest.TestCase):
    def test_a_template_for_chief_and_every_host_worker(self):
        workers = {f'orch-claude-{role}' for role in orchestrate.ROLES}
        workers |= {f'orch-codex-{role}' for role in orchestrate.ROLES if role != 'planner'}  # a Planner is always Claude
        self.assertEqual({p.stem for p in TEMPLATES.glob('*.md')}, workers | {'orch-claude-chief'})

    def test_templates_start_the_worker_of_their_name(self):
        for path in TEMPLATES.glob('orch-*.md'):
            _, harness, role = path.stem.split('-')
            meta = frontmatter(path)
            self.assertEqual(meta['command'], f'{BIN} chief' if role == 'chief' else f'{BIN} worker {harness} {role}', path.name)
            submit = orchestrate.submit_key(harness)
            self.assertEqual(meta.get('submit', 'enter'), submit, path.name)

    def test_worker_runs_the_host_launch_command(self):
        for envchain, want in ((True, ['envchain', 'litellm', 'claude', '--model', 'opus', '--permission-mode', 'plan']),
                               (False, ['claude', '--model', 'opus', '--permission-mode', 'plan'])):
            which = (lambda name: '/bin/' + name) if envchain else (lambda name: None)
            with mock.patch.object(sys, 'argv', ['orchestrate.py', 'worker', 'claude', 'planner']), \
                    mock.patch.object(orchestrate.shutil, 'which', which), \
                    mock.patch.object(orchestrate.os, 'execvp') as execvp:
                orchestrate.main()
            execvp.assert_called_once_with(want[0], want)
        with mock.patch.object(sys, 'argv', ['orchestrate.py', 'worker', 'codex', 'tester']), \
                mock.patch.object(orchestrate.shutil, 'which', lambda name: None), \
                mock.patch.object(orchestrate.os, 'execvp') as execvp:
            orchestrate.main()
        execvp.assert_called_once_with(str(orchestrate.BIN / 'codex-local'),
                                       [str(orchestrate.BIN / 'codex-local'), '--model', orchestrate.CODEX_MODEL])


if __name__ == '__main__':
    unittest.main()
