# Top-performing set plus extra 1024 to further reduce survivors; placed at the end
# to minimise GPU overhead while still catching late failures, pushing exact tests near zero.
def moduli():
    return [187, 437, 121, 125, 929, 37, 41, 43, 47, 53, 59, 61, 67, 71,
            73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137,
            139, 157, 256, 243, 1024]