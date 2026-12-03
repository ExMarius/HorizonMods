#!/usr/bin/env python3
"""Verified plugin/data/pack snapshot; does not stop or modify the server.

A live capture is not an atomic backup of the world and plugin data.
"""
import importlib.util,os,sys
from pathlib import Path
spec=importlib.util.spec_from_file_location('snapshot',Path(__file__).with_name('falix_recovery_backup.py'))
snapshot=importlib.util.module_from_spec(spec);spec.loader.exec_module(snapshot)
snapshot.EXPECTED_JAR='c0780000aa224b63c813a7a52dc9e58966f8565c2252c0c4cd620103bf090d0e'
snapshot.EXPECTED_PACK='4bedd7a919cf98afc736b1742d6753b749afad75'
run=os.environ.get('GITHUB_RUN_ID','')
if not run.isdecimal():raise ValueError('Invalid run id')
api=snapshot.f.Falix(snapshot.f.login());state=api.status()
if state not in ('running','offline','sleeping'):raise ValueError('Server transitioning, no backup')
snapshot.backup(api,Path(sys.argv[1]).read_bytes(),'pre-fleet-'+state,run)
snapshot.f.notice('Backup scope','Plugin JAR, seven data files, properties and pack only; no world and no atomic live snapshot')
