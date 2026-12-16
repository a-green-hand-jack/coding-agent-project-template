"""Exercise public checker failures, real symlink modes and migration coverage."""
from __future__ import annotations
import ast
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'.agents/scripts'))
sys.path.insert(0,str(ROOT/'.agents/tests'))
import content_registry as registry


class DevelopmentContractTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory(prefix='development-contract-')
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        listed=subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard'],cwd=ROOT).decode().split('\0')
        for name in set(filter(None,listed)):
            source=ROOT/name
            if not (source.exists() or source.is_symlink()):continue
            target=self.root/name;target.parent.mkdir(parents=True,exist_ok=True)
            if source.is_symlink():target.symlink_to(os.readlink(source))
            else:shutil.copy2(source,target)
        subprocess.run(['git','init','-q',str(self.root)],check=True)
        subprocess.run(['git','add','-A'],cwd=self.root,check=True)
        self.path=self.root/'.agents/content-registry.yaml'
        self.data=registry.loads(self.path.read_text())

    def check(self,*args):
        self.path.write_text(registry.dumps(self.data))
        return subprocess.run(['bash','.agents/scripts/check-development.sh',*args],cwd=self.root,text=True,capture_output=True)

    def rejected(self,fragment):
        result=self.check()
        self.assertNotEqual(result.returncode,0,result.stdout)
        self.assertIn(fragment,result.stderr)

    def entry(self, path):
        return next(e for e in self.data['entries'] if e['path']==path)

    def test_registry_accepts_undated_entries_and_validates_supplied_dates(self):
        entry=self.data['entries'][0]
        entry.pop('updated', None)
        result=self.check()
        self.assertEqual(result.returncode,0,result.stderr)
        entry['updated']='yesterday'
        self.rejected('invalid updated')

    def test_omission_records_are_checked_together(self):
        live=self.entry('.agents/memory/issue-close-out.md')
        self.data['omitted']=[
            {'id':'missing-reason','path':'.agents/memory/a.md'},
            {'id':live['id'],'path':live['path'],'reason':'Not adopted.'},
            {'id':'twice','path':'.agents/memory/b.md','reason':'Not adopted.'},
            {'id':'twice','path':'.agents/memory/c.md','reason':'Not adopted.'},
        ]
        errors=self.check().stderr
        self.assertIn('invalid omission: .agents/memory/a.md',errors)
        self.assertIn(f'omitted and registered: {live["path"]} ({live["id"]})',errors)
        self.assertIn('duplicate omission: twice',errors)

    def test_rejected_optional_units_need_no_shared_edits(self):
        rejected=('.agents/memory/credential-inventory.md','.agents/skills/credential-setup/',
                  '.agents/skills/long-running-supervision/','.agents/skills/public-showcase-audit/')
        for path in rejected:
            entry=self.entry(path)
            self.assertTrue(entry.get('optional'),path)
            self.data['entries'].remove(entry)
            self.data.setdefault('omitted',[]).append({'id':entry['id'],'path':path,'reason':'Not adopted here.'})
            target=self.root/path
            shutil.rmtree(target) if path.endswith('/') else target.unlink()
        shared=[p for p in subprocess.check_output(['git','ls-files'],cwd=self.root,text=True).split()
                if p.startswith('.agents/') and p.endswith('.md') and (self.root/p).exists()
                and registry.resolve(p,self.data['entries'])['scope'] in ('shared','shared_with_adaptation')]
        before={p:(self.root/p).read_text().split(registry.BEGIN)[0] for p in shared}
        subprocess.run(['git','add','-A'],cwd=self.root,check=True)
        self.check('--write-indexes')
        result=self.check()
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual({p:(self.root/p).read_text().split(registry.BEGIN)[0] for p in shared},before)

    def test_shared_records_do_not_link_to_other_optional_units(self):
        from markdown_it import MarkdownIt
        import posixpath, re
        entries=self.data['entries'];found=[]
        for p in registry.git_files(ROOT):
            if not p.endswith('.md'):continue
            try:owner=registry.resolve(p,entries)
            except registry.RegistryError:continue
            if owner['scope'] not in ('shared','shared_with_adaptation'):continue
            text=(ROOT/p).read_text()
            text=re.sub(re.escape(registry.BEGIN)+'.*?'+re.escape(registry.END),'',text,flags=re.S)
            for token in MarkdownIt('commonmark').parse(text):
                for child in token.children or []:
                    href=child.attrGet('href') if child.type=='link_open' else None
                    if not href or re.match(r'^[a-z]+:',href) or href.startswith('#'):continue
                    linked=posixpath.normpath(posixpath.join(posixpath.dirname(p),href.split('#')[0]))
                    try:target=registry.resolve(linked,entries)
                    except registry.RegistryError:continue
                    if target is not owner and target.get('optional'):found.append(f'{p} -> {linked}')
        self.assertEqual(found,[])

    def test_index_lists_memory_topic_subdirectories(self):
        rules=self.root/'.agents/memory/AGENTS.md'
        rules.write_text('# Local rules\n'+registry.BEGIN+'\n'+registry.END+'\n')
        (rules.parent/'CLAUDE.md').symlink_to('AGENTS.md')
        for name in ('AGENTS.md','CLAUDE.md'):
            self.data['entries'].append({**self.data['entries'][0],'id':'local-'+name,'path':'.agents/memory/'+name})
        note=self.root/'.agents/memory/topic/note.md'
        note.parent.mkdir();note.write_text('# Topic note\n')
        self.data['entries'].append({'path':'.agents/memory/topic/note.md','id':'topic-note','kind':'memory',
            'scope':'project','owner':'project-maintainers','summary':'A topic note.','status':'active',
            'source':'unknown','updated':'unknown','supersedes':[],'superseded_by':[]})
        subprocess.run(['git','add','-A'],cwd=self.root,check=True)
        self.assertEqual(self.check('--write-indexes').returncode,0)
        self.assertIn('[topic/note.md](topic/note.md)',(self.root/'.agents/memory/AGENTS.md').read_text())
        self.assertEqual(self.check().returncode,0)

    def test_duplicate_identity_names_its_paths(self):
        first,second=self.data['entries'][0],copy.deepcopy(self.data['entries'][1])
        second['id']=first['id']
        errors=registry.relationship_errors([first,second])
        self.assertIn(f"duplicate stable identity after migration: {first['id']} ({first['path']}, {second['path']})",errors)

    def test_python_language_names_only_the_module(self):
        package=self.root/'.agents/scripts/report-tool';package.mkdir()
        (package/'make_report.py').write_text('print(1)\n')
        self.data['entries'].append({'path':'.agents/scripts/report-tool/','id':'report-tool','kind':'code',
            'language':'python','scope':'project','owner':'project-maintainers','summary':'Report tool.',
            'status':'active','source':'unknown','updated':'unknown','supersedes':[],'superseded_by':[]})
        subprocess.run(['git','add','-A'],cwd=self.root,check=True)
        self.check('--write-indexes')
        result=self.check()
        self.assertEqual(result.returncode,0,result.stderr)

    def test_valid_catalog_and_relative_git_symlinks(self):
        result=self.check()
        self.assertEqual(result.returncode,0,result.stderr)
        modes=subprocess.check_output(['git','ls-files','-s','-z'],cwd=self.root,text=True)
        tracked={line.split('\t',1)[1]:line.split()[0] for line in modes.split('\0') if line}
        for path in tracked:
            if Path(path).name=='AGENTS.md' and (path=='AGENTS.md' or path.startswith('.agents/')):
                link=Path(path).with_name('CLAUDE.md')
                self.assertEqual(tracked.get(str(link)),'120000',str(link))
                self.assertEqual(os.readlink(self.root/link),'AGENTS.md')

    def test_product_edits_do_not_require_registration(self):
        product=self.root/'src'/'ExampleProduct.py'
        product.write_text('print("ready")\n')
        catalog=self.path.read_bytes()
        result=subprocess.run(['bash','.agents/scripts/check-development.sh'],
                              cwd=self.root,text=True,capture_output=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(self.path.read_bytes(),catalog)
        self.data['entries'].append({'path':'src/*.py','id':'explicit-product-files','kind':'code',
            'scope':'project','owner':'project','summary':'Explicitly managed files.',
            'status':'active','source':'fixture'})
        self.rejected('naming violation: src/ExampleProduct.py')

    def test_release_notes_retains_only_current_release_section(self):
        from markdown_it import MarkdownIt
        def check_headings(markdown_text, expected_version):
            tokens=MarkdownIt('commonmark').parse(markdown_text)
            headings=[tokens[i+1].content.strip() for i,tok in enumerate(tokens[:-1])
                      if tok.type=='heading_open' and tok.tag=='h2' and tokens[i+1].type=='inline']
            if not headings or headings[-1]!='Starting from this template':
                return False
            release_headings=headings[:-1]
            if release_headings and release_headings[0].split()[0]=='Unreleased':
                release_headings=release_headings[1:]
                if not release_headings:
                    return True
            if len(release_headings)!=1:
                return False
            return release_headings[0].split()[0]==expected_version
        notes=(ROOT/'RELEASE_NOTES.md').read_text(encoding='utf-8')
        version=self.data['template']['version']
        self.assertTrue(check_headings(notes,version),notes.splitlines()[:40])
        stale=notes.replace('## Starting from this template','## v0.1.0 — Old\n\nOld.\n\n## Starting from this template',1)
        self.assertFalse(check_headings(stale,version))

    def test_unregistered_memory_and_project_skill_are_not_covered_by_defaults(self):
        for path in ('.agents/memory/new-note.md','.agents/skills/new-skill/SKILL.md'):
            file=self.root/path;file.parent.mkdir(parents=True,exist_ok=True);file.write_text('# new\n')
        self.rejected('unregistered: .agents/memory/new-note.md')
        self.assertIn('unregistered: .agents/skills/new-skill/SKILL.md',self.check().stderr)

    def test_python_package_and_reasoned_naming_exception(self):
        package=self.root/'.agents/scripts/my_package';package.mkdir()
        (package/'__init__.py').write_text('')
        (package/'some_module.py').write_text('VALUE = 1\n')
        self.data['entries'].append({'path':'.agents/scripts/my_package/','id':'local-python-package','kind':'code','scope':'project','owner':'project','summary':'Python package.','status':'active','source':'fixture','updated':'unknown'})
        self.data['policy']['naming_exceptions'].append({'pattern':'__init__.py','reason':'Python package entrypoint.'})
        result=self.check('--write-indexes');self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(self.check().returncode,0)

    def test_conftest_requires_reasoned_exception(self):
        file=self.root/'.agents/tests/conftest.py';file.write_text('# pytest hook\n')
        self.data['entries'].append({'path':'.agents/tests/conftest.py','id':'local-conftest','kind':'code','scope':'project','owner':'project','summary':'Pytest hook.','status':'active','source':'fixture','updated':'unknown'})
        self.rejected('test module needs test_ prefix')
        self.data['policy']['naming_exceptions'].append({'pattern':'conftest.py','reason':'pytest discovery hook'})
        result=self.check('--write-indexes');self.assertEqual(result.returncode,0,result.stderr)

    def test_misplaced_shell_and_recursive_shell_failure(self):
        file=self.root/'.agents/scripts/wrong.sh';file.write_text('if then\n')
        self.rejected('unregistered:')
        nested=self.root/'.agents/scripts/nested';nested.mkdir()
        file.rename(nested/'wrong.sh')
        result=subprocess.run(['bash','.agents/scripts/check-shells.sh'],cwd=self.root,text=True,capture_output=True)
        self.assertNotEqual(result.returncode,0)
        self.assertIn('wrong.sh',result.stderr)

    def test_ignored_layout_entries_do_not_hide_visible_or_tracked_files(self):
        ignore=self.root/'.gitignore'
        ignore.write_text(ignore.read_text()+'\n.agents/memory/__pycache__/\n.agents/cache.tmp\n')
        cache=self.root/'.agents/memory/__pycache__';cache.mkdir()
        item=cache/'artifact.pyc';item.write_bytes(b'cache')
        (self.root/'.agents/cache.tmp').write_text('cache')
        result=self.check();self.assertEqual(result.returncode,0,result.stderr)
        subprocess.run(['git','add','-f',str(item)],cwd=self.root,check=True)
        self.rejected('unregistered:')
        subprocess.run(['git','rm','--cached','-q',str(item)],cwd=self.root,check=True)
        (self.root/'.agents/memory/illegal.txt').write_text('not ignored')
        self.rejected('unregistered:')

    def test_skill_frontmatter_yaml_and_directory_identity(self):
        file=self.root/'.agents/skills/cli-first-operations/SKILL.md'
        original=file.read_text()
        file.write_text('---\nname: cli-first-operations\ndescription: |\n  Valid: a multiline description.\n---\n\n# Body\n')
        result=self.check();self.assertEqual(result.returncode,0,result.stderr)
        for front in ('name: cli-first-operations\ndescription: bad: value',
                      'name: cli-first-operations', 'name: wrong\ndescription: Good',
                      'name: cli-first-operations\ndescription: first\ndescription: second'):
            file.write_text('---\n'+front+'\n---\n# Body\n')
            self.rejected('invalid skill frontmatter: .agents/skills/cli-first-operations/SKILL.md')
        file.write_text('# No frontmatter\n');self.rejected('missing YAML frontmatter')
        file.write_text(original)

    def test_registered_third_party_skill_frontmatter(self):
        folder=self.root/'.agents/skills/vendor-skill';folder.mkdir()
        file=folder/'SKILL.md'
        file.write_text('---\nname: vendor-skill\ndescription: "A quoted: description"\n---\n\n# Vendor skill\n')
        self.data['entries'].append({'path':'.agents/skills/vendor-skill/','id':'vendor-skill','kind':'skill','scope':'project','owner':'project','summary':'Vendored skill.','status':'active','source':'third-party fixture','updated':'unknown'})
        result=self.check('--write-indexes');self.assertEqual(result.returncode,0,result.stderr)
        file.write_text('---\nname: vendor-skill\ndescription: Invalid: unquoted\n---\n')
        self.rejected('invalid skill frontmatter: .agents/skills/vendor-skill/SKILL.md')

    def test_relative_markdown_links_and_anchors(self):
        file=self.root/'.agents/skills/cli-first-operations/SKILL.md'
        original=file.read_text()
        file.write_text(original+'\n[good](#cli-first-operations)\n`[historical](missing.md)`\n```md\n[x](old.md)\n```\n')
        result=self.check();self.assertEqual(result.returncode,0,result.stderr)
        file.write_text(original+'\n[bad](not-here.md)\n')
        self.rejected('broken Markdown link: .agents/skills/cli-first-operations/SKILL.md')
        file.write_text(original+'\n[bad](#not-a-heading)\n')
        self.rejected('broken Markdown anchor: .agents/skills/cli-first-operations/SKILL.md')
        target=file.parent/'destination.md';target.write_text('# Destination\n')
        file.write_text(original+'\n[moved](destination.md#destination)\n')
        result=self.check();self.assertEqual(result.returncode,0,result.stderr)
        target.rename(file.parent/'new-location.md')
        self.rejected('broken Markdown link: .agents/skills/cli-first-operations/SKILL.md')

    def test_conflicting_ownership_dangling_entries_and_naming_exceptions(self):
        self.data['entries'].append(copy.deepcopy(self.data['entries'][0]))
        self.data['entries'].append({**self.data['entries'][0],'id':'missing','path':'.agents/memory/missing.md'})
        self.data['policy']['naming_exceptions'].append({'pattern':'Bad_Name.md','reason':''})
        result=self.check()
        for fragment in ('duplicate id','conflicting ownership','dangling active entry','naming exception requires'):
            self.assertIn(fragment,result.stderr)
        self.assertNotEqual(result.returncode,0)

    def test_file_symlink_and_git_mode_are_distinct(self):
        file=self.root/'.agents/CLAUDE.md';file.unlink();file.write_text('AGENTS.md')
        self.rejected('bad CLAUDE link')
        subprocess.run(['git','add',str(file)],cwd=self.root,check=True)
        file.unlink();file.symlink_to('AGENTS.md')
        self.rejected('Git mode is not 120000')
        file.unlink();file.symlink_to('../../missing.md')
        self.rejected('bad CLAUDE link')

    def test_replacement_cycles_but_not_absent_replaced_records(self):
        a,b=self.data['entries'][:2]
        a['superseded_by']=[b['id']];b['superseded_by']=[a['id']]
        self.rejected('replacement cycle')
        # The replaced record is deleted; its identity stays only as provenance.
        b['superseded_by']=['missing-id']
        result=self.check();self.assertEqual(result.returncode,0,result.stderr)

    def test_current_records_only_rejects_history_fields_and_lifecycles(self):
        path='.agents/memory/obsolete-note.md'
        file=self.root/path;file.write_text('---\nname: obsolete-note\ndate: 2026-11\nsource: test\n---\n\n# Note\n')
        entry={'path':path,'id':'obsolete-note','kind':'memory','scope':'project','owner':'test',
               'summary':'An obsolete decision.','status':'active','source':'test','updated':'2026-11',
               'supersedes':[],'superseded_by':[]}
        self.data['entries'].append(entry)
        self.check('--write-indexes')
        entry['retention']='historical'
        entry['retention_reason']='Preserve the old decision body.'
        self.rejected('obsolete retention:')
        self.assertIn('keep the history in Git',self.check().stderr)
        del entry['retention'],entry['retention_reason']
        result=self.check();self.assertEqual(result.returncode,0,result.stderr)
        entry['status']='superseded'
        self.rejected('obsolete lifecycle superseded:')
        entry['status']='retired'
        self.rejected('obsolete lifecycle retired:')
        # Deleting the record and its file is the way to keep the history.
        self.data['entries'].remove(entry)
        file.unlink()
        self.check('--write-indexes')
        result=self.check();self.assertEqual(result.returncode,0,result.stderr)

    def test_schema_one_gets_explicit_migration_error(self):
        self.data['schema_version']=1
        self.rejected('use the target release upgrade command')

    def test_obsolete_history_blocks_are_named_and_refused(self):
        self.data['legacy_inventory']={'entries': []}
        self.data['migrations']=[]
        self.rejected('obsolete registry history blocks: legacy_inventory, migrations')
        self.assertIn('adopt the template again', self.check().stderr)

    def test_current_template_cases_are_discoverable(self):
        directory=ROOT/'.agents/tests'
        expected=set()
        for name in registry.git_files(ROOT):
            path=ROOT/name
            if not path.is_relative_to(directory) or not path.match('test_template_*.py') or not path.is_file():
                continue
            tree=ast.parse(path.read_text(encoding='utf-8'))
            module='.'.join(path.relative_to(directory).with_suffix('').parts)
            for cls in tree.body:
                if isinstance(cls,ast.ClassDef):
                    expected.update(f'{module}.{cls.name}.{method.name}' for method in cls.body
                                    if isinstance(method,(ast.FunctionDef,ast.AsyncFunctionDef))
                                    and method.name.startswith('test_'))

        def flatten(suite):
            for item in suite:
                if isinstance(item,unittest.TestSuite):yield from flatten(item)
                else:yield item.id()

        loader=unittest.TestLoader()
        discovered=set(flatten(loader.discover(str(directory),pattern='test_template_*.py')))
        self.assertFalse(loader.errors,loader.errors)
        self.assertFalse(expected-discovered,sorted(expected-discovered))


class BytecodePolicyTests(unittest.TestCase):
    """Direct invocations must not leave __pycache__ in the source tree; Git
    ignores it, so nothing detects or removes it."""

    def test_inherited_commands_export_the_policy(self):
        for name in ('check-development.sh','upgrade-template.sh','migrate-assets.sh','probe-credentials.sh'):
            self.assertIn('PYTHONDONTWRITEBYTECODE=1',(ROOT/'.agents/scripts'/name).read_text(),name)

    def test_check_development_disables_bytecode_writing_for_its_interpreter(self):
        with tempfile.TemporaryDirectory(prefix='bytecode-') as temp:
            stub=Path(temp)/'python'
            stub.write_text('#!/bin/sh\nprintf "%s\\n" "${PYTHONDONTWRITEBYTECODE:-unset}"\n')
            stub.chmod(0o755)
            result=subprocess.run(['bash',str(ROOT/'.agents/scripts/check-development.sh')],
                                  cwd=ROOT,env={**os.environ,'AGENTS_PYTHON':str(stub)},text=True,capture_output=True)
        self.assertEqual(result.stdout.strip(),'1',result.stderr)

    def test_registry_entry_point_stops_later_imports_from_caching(self):
        with tempfile.TemporaryDirectory(prefix='bytecode-') as temp:
            module=Path(temp)/'content_registry.py'
            shutil.copy2(ROOT/'.agents/scripts/content_registry.py',module)
            result=subprocess.run([sys.executable,'-I','-c',
                'import importlib.util, sys; spec=importlib.util.spec_from_file_location("c", %r); '
                'module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module); '
                'print(sys.dont_write_bytecode)' % str(module)],text=True,capture_output=True)
        self.assertEqual(result.stdout.strip(),'True',result.stderr)


if __name__=='__main__':unittest.main()
