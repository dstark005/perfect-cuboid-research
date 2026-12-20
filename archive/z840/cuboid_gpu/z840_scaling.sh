#!/bin/bash
# Z840 scaling runs of padic_join on the implicit product-Omega of (32,7), p=11: levels <= 8 (moduli up to 11^9 -> bitset <= 295 MB),
# host cap 8 GB, probe guard; 1 -> 2 -> 3 V100s with residue-class splitting (44 work units).
cd ~/cuboid_gpu; export PATH=/usr/local/cuda-12.9/bin:$PATH
for g in 0 0,1 0,1,2; do
  n=$(echo $g | tr -cd , | wc -c); n=$((n+1))
  echo "=== gpus $g ($n) start $(date -u +%T) ==="
  /usr/bin/time -v ./padic_join real_product.txt --gpus $g --split --levels 8 --bitset-bits 8589934592 --tile 4194304 --host-cap-gb 8 --max-probes 1e11 --out real_product_z840_${n}gpu.json 2>&1 | grep -E "^\[gpu|^wall|Maximum resident|Elapsed" | tail -12
  echo "=== gpus $g end $(date -u +%T) ==="
done
echo SCALING DONE
