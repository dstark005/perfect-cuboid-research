#!/usr/bin/env python3
"""Select the validated extended native pair-cap backend while preserving the cohort writer."""
from pathlib import Path
import sys
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'backend_v2/code'))
import label_backend  # Imported before the immutable writer requests its adapter.
sys.path.insert(0,str(BASE/'code'))
import packed_worker
if __name__=='__main__':packed_worker.main()
