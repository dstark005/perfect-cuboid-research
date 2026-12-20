# workstation GPU compute — pausing for games

The cuboid GPU work on this machine is one CUDA process at a time (`apgpu`, ~0.8 GB VRAM) driven
by `gpu_runner*.sh`. To free the RTX 5070 Ti instantly:

    bash ~/cuboid_ryzen/gpu/pause_gpu.sh     # freezes all cuboid GPU/CPU pipeline processes
    ... play ...
    bash ~/cuboid_ryzen/gpu/resume_gpu.sh    # continues exactly where it stopped

While paused: 0 % GPU utilisation, ~0.8 GB VRAM held (harmless), no CPU use from the pipeline.
The Ryzen's 7 PARI jobs are separate and unaffected (they use no GPU). If a game needs the VRAM
too, kill instead of pause (`pkill -f "apgpu "`): the runner will simply retry that fiber later
(results are appended only on success, and the runner skips completed fibers).
