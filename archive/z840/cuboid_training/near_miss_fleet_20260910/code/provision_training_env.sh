#!/bin/bash
set -euo pipefail
python3 -m venv /home/researcher/cuboid_training/near_miss_fleet_20260910/venv
/home/researcher/cuboid_training/near_miss_fleet_20260910/venv/bin/pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cu126
/home/researcher/cuboid_training/near_miss_fleet_20260910/venv/bin/pip install numpy==2.2.6 scikit-learn==1.7.2
/home/researcher/cuboid_training/near_miss_fleet_20260910/venv/bin/python -c "import torch,numpy,sklearn; print(torch.__version__,numpy.__version__,sklearn.__version__,torch.cuda.get_arch_list())"
