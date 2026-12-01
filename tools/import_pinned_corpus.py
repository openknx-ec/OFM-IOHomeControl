#!/usr/bin/env python3
"""Import reviewed 868 MHz originals from a pinned local upstream git checkout."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import yaml

ROOT = Path(__file__).resolve().parents[1]
PIN = '78385ecdbf18cb7b78a963aad9486bc22f4e5f8e'

def sha(data):
    return hashlib.sha256(data).hexdigest()

def inventory(rows):
    return sha('\n'.join(r['upstream_path']+' '+r['git_blob_sha1'] for r in rows).encode())

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repository', type=Path)
    args = parser.parse_args()
    def git(*args_):
        return subprocess.check_output(['git', '-C', str(args.repository), *args_])
    path = ROOT/'test/corpus/laberning-manifest.json'
    manifest = json.loads(path.read_text())
    if manifest['commit'] == PIN:
        return
    old = copy.deepcopy(manifest)
    archive = ROOT/f"test/corpus/manifests/{old['commit']}.json"
    archive.parent.mkdir(parents=True, exist_ok=True)
    archive.write_text(json.dumps(old, indent=2)+'\n')
    entries = {row['upstream_path']: row for row in manifest['entries']}
    for row in entries.values():
        row['in_upstream_snapshot'] = False
    changes, excluded = [], []
    tree = git('ls-tree', '-r', PIN, '--', manifest['upstream_capture_root']).decode()
    for line in tree.splitlines():
        meta, source = line.split('\t', 1)
        if not source.endswith('.yaml'):
            continue
        blob = meta.split()[2]
        data = git('show', PIN+':'+source)
        doc = yaml.safe_load(data)
        if doc.get('phy', 'io_868') != 'io_868':
            excluded.append({'upstream_path': source, 'git_blob_sha1': blob, 'reason': '2.4 GHz excluded'})
            continue
        previous = entries.get(source)
        if previous and previous['git_blob_sha1'] == blob:
            previous['in_upstream_snapshot'] = True
            continue
        local = ROOT/'test/corpus/laberning-78385ec'/Path(source).relative_to(manifest['upstream_capture_root'])
        local.parent.mkdir(parents=True, exist_ok=True)
        local.write_bytes(data)
        row = dict(id=doc['id'], upstream_path=source, git_blob_sha1=blob, sha256=sha(data),
            local_path=str(local.relative_to(ROOT)), classification='original_imported', artifact_status='original_imported',
            reused_existing=False, origin=doc['source']['origin'], radio=doc['source']['captured_with'],
            key_mode=doc['key'], crc_modes=sorted({f['crc'] for f in doc['frames']}), frame_count=len(doc['frames']),
            phy_support='no_new_hardware_qualification', physical_motion_evidence='unknown',
            coverage=dict(source_integrity='all_original_bytes', host_schema_crc_key_safety='all_frames',
                native_parser='all_frames' if len(doc['frames'])<=32 else 'bounded_sample',
                public_crypto='public_key_vectors' if doc['key']=='corpus' else 'not_verified_key_unknown',
                behavior_tests=[], correlation_radio_publication='selected tests only; other fixtures parser/crypto only', physical_motion='unknown'),
            in_upstream_snapshot=True, evidence=['source_frame_sequence'],
            source_url=f"{manifest['repository']}/blob/{PIN}/{source}")
        if previous:
            row['history'] = previous.get('history', []) + [{k:previous[k] for k in ('local_path','sha256','git_blob_sha1')}]
            row['evidence'] = previous['evidence']
            row['coverage']['behavior_tests'] = previous['coverage']['behavior_tests']
            if 'policy_era' in previous:
                row['policy_era'] = previous['policy_era']
        entries[source] = row
        changes.append(dict(upstream_path=source, status='modified' if previous else 'added'))
    for source, row in entries.items():
        if not row['in_upstream_snapshot'] and next((r['in_upstream_snapshot'] for r in old['entries'] if r['upstream_path']==source), False):
            changes.append(dict(upstream_path=source, status='removed'))
    manifest.update(previous_commit=old['commit'], commit=PIN, entries=[entries[k] for k in sorted(entries)],
        inventory_delta=changes, excluded_inventory=excluded, historical_manifest=str(archive.relative_to(ROOT)))
    for helper in manifest['helper_sources']:
        data = git('show', PIN+':'+helper['upstream_path'])
        (ROOT/helper['local_path']).write_bytes(data)
        helper['sha256'] = sha(data)
        helper['git_blob_sha1'] = hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    manifest['inventory_sha256'] = inventory(manifest['entries'])
    manifest['upstream_inventory_sha256'] = inventory([r for r in manifest['entries'] if r['in_upstream_snapshot']])
    path.write_text(json.dumps(manifest, indent=2)+'\n')
    print(f"Imported {len(changes)} inventory changes; excluded {len(excluded)} 2.4 GHz captures")

if __name__ == '__main__':
    main()
