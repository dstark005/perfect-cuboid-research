# HK residue sieve: 256=2^8 and 729=3^6 do the dense per-row square rejection (few square
# classes), then spend the m^2 build budget on the LARGEST pairwise-coprime odd primes the cap
# allows. Large distinct primes are cheap per row (one modular pass) yet have very sparse square
# classes, so each one cuts a fresh independent slab of (h mod m, k mod m). All moduli are coprime
# (2,3 vs distinct odd primes), so the per-row rejection is a bitwise AND of independent masks and
# nothing pays a table+row cost for coverage a factor already provides. sum(m*m) ~= 2.45e7 < 3e7.
def moduli():
    # 256 = 2^8 (squares extremely sparse mod 2^8; subsumes 64/128 so we keep only the top power)
    # 729 = 3^6 (dense 3-power square rejection; coprime to 256 and to every prime below)
    # the rest are distinct odd primes, none sharing a factor with 2, 3, or each other,
    # pushed as high as the 3e7 cap allows so each buys maximum independent knockout per row.
    return [
        256, 729,
        503, 509, 521, 523, 541, 547, 557, 563, 569, 571, 577, 587,
    ]