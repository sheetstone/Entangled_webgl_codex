#!/usr/bin/env python3
"""Reserved entry point for deterministic offline feature extraction (Milestone B)."""
import argparse
import json

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('audio', help='Final mastered audio file')
parser.add_argument('--output', default='exports/audio-features.json')
args = parser.parse_args()
raise SystemExit('Audio feature extraction is not implemented yet; no features were generated.')
