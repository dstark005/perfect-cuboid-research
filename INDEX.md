# Research index

The 100 notes below are grouped by question. Each note retains its original date, arguments, caveats and links to related calculations. Start with the [findings guide](FINDINGS.md) for a short route through the evidence.

The formalization and the prose have different scopes. A link to Lean identifies a related module. Its declarations and hypotheses determine what was checked.

## Earlier work, the surface and finiteness

- [Global finiteness of primitive perfect cuboids](research/cuboid_absolute_finiteness.md) · [Lean](CuboidFiniteness.lean) · [Run record](research/vojta_replay_receipt.txt)
- [Curves of genus at most one in the positive cuboid locus](research/cuboid_positive_curves.md)
- [Which older cuboid arguments survive the new tests?](research/cuboid_archive_bridge.md) · [Lean](CuboidArchiveBridge.lean) · [Run record](research/cuboid_archive_receipt.txt)
- [Which points can the three-root construction supply?](research/cuboid_archive_maps.md) · [Lean](CuboidArchiveMaps.lean) · [Run record](research/cuboid_archive_receipt.txt)
- [The exact prime obstruction and a limit on forcing by local tests](research/cuboid_archive_patterns.md) · [Lean](CuboidArchiveBridge.lean) · [Run record](research/cuboid_archive_receipt.txt)
- [What finite prime tests can decide about the perfect cuboid](research/cuboid_local_density.md) · [Lean](CuboidPrimeEscape.lean)
- [One explicit cutoff for all primitive cuboids](research/cuboid_explicit_cutoff.md) · [Lean](CuboidExplicitCutoff.lean) · [Run record](research/cuboid_cutoff_receipt.txt)

## Gaussian factors, twists and height gaps

- [Gaussian allocation directions and the body-diagonal cutoff](research/gaussian_block_coupling.md)
- [A global cutoff through the cuboid's Gaussian twists](research/gaussian_twist_cutoff.md)
- [A conditional cutoff from a quartic cover](research/quartic_cover_cutoff.md) · [Lean](GaussianHeight.lean)
- [A global height comparison over quadratic fields](research/cuboid_double_cover_cutoff.md) · [Lean](CuboidDoubleCover.lean)
- [Cutoffs and prime restrictions from differences of adjacent lengths](research/cuboid_edge_separation.md) · [Lean](CuboidEdgeSeparation.lean)
- [An effective cutoff when the smallest edge grows slowly](research/cuboid_gap_cutoff.md) · [Lean](CuboidGapCutoff.lean)
- [A height obstruction to dependent cosine pairs](research/cuboid_gaussian_abc.md) · [Lean](CuboidGaussianABC.lean) · [Run record](research/cuboid_gaussian_abc_receipt.txt)
- [A lower bound for the shared elliptic label from six pairs of lengths](research/cuboid_shared_abc.md) · [Lean](CuboidSharedABC.lean) · [Run record](research/cuboid_shared_abc_receipt.txt)
- [All three first curves require rank at least two](research/cuboid_height_gap.md) · [Lean](CuboidHeightGap.lean) · [Run record](research/cuboid_height_gap_receipt.txt)
- [Six genus-two rank conditions for a perfect cuboid](research/cuboid_signed_faces.md) · [Lean](CuboidSignedFaces.lean)

## Rotations, companions and rational halves

- [Eliminating rotations and testing a largest perfect cuboid](research/cuboid_rotations.md) · [Lean](CuboidSignedFaces.lean) · [Run record](research/cuboid_rotation_receipt.txt)
- [Can a larger perfect cuboid be forced?](research/cuboid_companion_sieve.md) · [Lean](CuboidCompanionSieve.lean) · [Run record](research/cuboid_companion_receipt.txt)
- [What would force a successful rotation?](research/cuboid_rotation_forcing.md) · [Lean](CuboidRotationForcing.lean) · [Run record](research/cuboid_rotation_forcing_receipt.txt)
- [Exact division tests for a large cosine label](research/cuboid_rotation_index.md) · [Lean](CuboidRotationIndex.lean) · [Run record](research/cuboid_rotation_index_receipt.txt)
- [Three simultaneous twists and a way to recover the starting box from one point](research/cuboid_rotation_ranks.md) · [Lean](CuboidRotationRanks.lean) · [Run record](research/cuboid_rotation_ranks_receipt.txt)
- [A rotation changes only one of four integer factors](research/cuboid_rotation_walk.md) · [Lean](CuboidRotationWalk.lean) · [Run record](research/cuboid_rotation_walk_receipt.txt)
- [What a failed rotation costs, and why another direction cannot supply its point by a map](research/cuboid_cross_maps.md) · [Lean](CuboidCrossMaps.lean) · [Run record](research/cuboid_cross_maps_receipt.txt)
- [Comparing three points even when both second ranks are high](research/cuboid_paired_first.md) · [Lean](CuboidPairBound.lean) · [Run record](research/cuboid_paired_receipt.txt)
- [Two rows with rank at least two on both curves, above an explicit bound](research/cuboid_paired_halves.md) · [Lean](CuboidPairedHalves.lean) · [Run record](research/cuboid_paired_receipt.txt)
- [A cutoff using the two lower edge ratios regardless of the third rank](research/cuboid_linked_extension.md) · [Lean](CuboidLinkedBlocks.lean) · [Run record](research/cuboid_linked_receipt.txt)
- [Comparing the three edge ratios at every prime of the body](research/cuboid_linked_blocks.md) · [Lean](CuboidLinkedBlocks.lean) · [Run record](research/cuboid_linked_receipt.txt)
- [Four linked midpoints and the missing rational half](research/cuboid_reciprocal_frame.md) · [Lean](CuboidReciprocalFrame.lean) · [Run record](research/cuboid_reciprocal_frame_receipt.txt)

## Elliptic ranks, square classes and dependence

- [Two linked elliptic curves for one reduced edge ratio](research/cuboid_row_ranks.md) · [Lean](CuboidRowRanks.lean) · [Run record](research/cuboid_row_ranks_receipt.txt)
- [A rank-two condition linking the three edge ratios](research/cuboid_joint_ranks.md) · [Lean](CuboidJointRanks.lean) · [Run record](research/cuboid_joint_receipt.txt)
- [Two independent pairs and a rank-three test across the rows](research/cuboid_twin_ranks.md) · [Lean](CuboidTwinRanks.lean) · [Run record](research/cuboid_twin_receipt.txt)
- [A third independent point when the body has a residual factor](research/cuboid_shared_rank.md) · [Lean](CuboidSharedRank.lean) · [Run record](research/cuboid_shared_rank_receipt.txt)
- [At least two edge ratios require rank two](research/cuboid_rank_fork.md) · [Lean](CuboidRankFork.lean) · [Run record](research/cuboid_rank_fork_receipt.txt)
- [A rank-zero projection would suffice at every height](research/cuboid_projection_ranks.md) · [Run record](research/cuboid_projection_receipt.txt) · [Lean](CuboidProjectionRanks.lean)
- [Every reduced edge denominator must exceed 100,000](research/cuboid_mixed_quartics.md) · [Run record](research/cuboid_mixed_receipt.txt) · [Lean](CuboidMixedQuartics.lean)
- [Mixed relations on the four cuboid twists](research/cuboid_mixed_span.md) · [Lean](CuboidMixedSpan.lean) · [Run record](research/cuboid_mixed_span_receipt.txt)
- [One gcd triangle for all three dependence tests](research/cuboid_dependence.md) · [Lean](CuboidDependence.lean) · [Run record](research/cuboid_dependence_receipt.txt)
- [Three independent pairs with matching gcds and arbitrary finite local agreement](research/cuboid_dependence_controls.md) · [Run record](research/cuboid_dependence_receipt.txt) · [Lean](CuboidDependence.lean)
- [When two elliptic pairs are dependent, the triangle has small hypotenuse](research/cuboid_two_dependent.md) · [Lean](CuboidTwoDependent.lean) · [Run record](research/cuboid_two_dependent_receipt.txt)
- [A descent on the two indices of a dependent cuboid pair](research/cuboid_norm_descent.md) · [Lean](CuboidNormDescent.lean) · [Run record](research/cuboid_norm_receipt.txt)
- [The quartic-field certificate for the index ratios 4 to 1 and 5 to 3](research/cuboid_norm17.md) · [Run record](research/cuboid_norm_receipt.txt) · [Lean](CuboidNormDescent.lean)
- [Dependent cosine pairs across all twists](research/cuboid_cyclic_pairs.md) · [Lean](CuboidSevenCover.lean) · [Run record](research/cuboid_seven_receipt.txt)
- [Two distinct rows cannot both contain their proposed generators](research/cuboid_row_collision.md) · [Lean](CuboidRowCollision.lean) · [Run record](research/cuboid_row_collision_receipt.txt)
- [Exact division tests for the three shared points](research/cuboid_shared_index.md) · [Lean](CuboidSharedIndex.lean) · [Run record](research/cuboid_shared_index_receipt.txt)
- [Opposite gcds in the six cuboid rotations](research/cuboid_opposite.md) · [Lean](CuboidOpposite.lean) · [Run record](research/cuboid_opposite_receipt.txt)
- [A second pair of rotations cuts the simultaneous search](research/cuboid_complement.md) · [Lean](CuboidComplement.lean) · [Run record](research/cuboid_complement_receipt.txt)

## Search limits and sieves

- [A direct sieve for every perfect cuboid, including four failed rotations](research/cuboid_direct_pair.md) · [Lean](CuboidDirectPair.lean) · [Run record](research/cuboid_direct_pair_receipt.txt)
- [Recovering the body scale from one pair of signed sums](research/cuboid_lcm.md) · [Lean](CuboidLcm.lean) · [Run record](research/cuboid_lcm_receipt.txt)
- [A common square class for the four signed sums of faces](research/cuboid_signed_residual.md) · [Lean](CuboidSignedResidual.lean) · [Run record](research/cuboid_signed_residual_receipt.txt)
- [How small must the first mismatch be?](research/cuboid_cutoff_100m.md) · [Run record](research/cuboid_cutoff_receipt.txt) · [Lean](CuboidCutoffAudit.lean)
- [Which edges must carry the mismatch?](research/cuboid_cutoff_links.md) · [Lean](CuboidCutoffPairs.lean) · [Run record](research/cuboid_cutoff_receipt.txt)
- [A reversible version of the cutoff question](research/cuboid_cutoff_recovery.md) · [Lean](CuboidCutoffRecovery.lean) · [Run record](research/cuboid_cutoff_receipt.txt)
- [A compulsory square-class mismatch and an integer sieve for all scales](research/cuboid_cosine_sieve.md) · [Lean](CuboidCosineSieve.lean) · [Run record](research/cuboid_cosine_receipt.txt)
- [Two separate residue tests on the Gaussian factors](research/cuboid_cosine_characters.md)
- [Why adding a fixed list of primes cannot finish the eight-form test](research/cuboid_cosine_crt.md)
- [Auxiliary ranks when the cosine class agrees with the flat class](research/cuboid_cosine_ranks.md) · [Run record](research/cuboid_cosine_receipt.txt)
- [How many candidates survive the mismatch sieve?](research/cuboid_survivor_count.md) · [Lean](CuboidSurvivorCount.lean) · [Run record](research/cuboid_survivor_receipt.txt)
- [A moving-prime obstruction and its limit](research/cuboid_survivor_tangent.md) · [Lean](CuboidSurvivorCount.lean) · [Run record](research/cuboid_survivor_receipt.txt)
- [The class 21 obstruction at every scale through a 250-billion-bit exponent](research/cuboid_power_21.md) · [Lean](CuboidPowerCover.lean) · [Run record](research/cuboid_power_receipt.txt)

## Counting, covers and projections

- [A varying-index bound and a genus-two condition without dependence](research/cuboid_face_genus.md) · [Lean](CuboidFaceGenus.lean) · [Run record](research/cuboid_face_genus_receipt.txt)
- [An interval bound from conics and a small determinant](research/cuboid_conic_count.md) · [Lean](CuboidConicCount.lean) · [Run record](research/cuboid_conic_count_receipt.txt)
- [A search covering all primitive boxes with a power saving](research/cuboid_power_cover.md) · [Lean](CuboidPowerCover.lean) · [Run record](research/cuboid_power_receipt.txt)
- [A four-sevenths bound for the complete search](research/cuboid_seven_cover.md) · [Lean](CuboidSevenCover.lean) · [Run record](research/cuboid_seven_receipt.txt)
- [A conditional search smaller than the dependent-pair target](research/cuboid_curve_cover.md) · [Lean](CuboidCurveCover.lean) · [Run record](research/cuboid_curve_receipt.txt)
- [A two-stage determinant bound for all four cuboid labels](research/cuboid_grid_cover.md) · [Lean](CuboidGridCover.lean) · [Run record](research/cuboid_grid_receipt.txt)
- [Higher powers in the unrestricted cuboid count](research/cuboid_power_grid.md) · [Lean](CuboidPowerGrid.lean) · [Run record](research/cuboid_power_grid_receipt.txt)
- [One rational line section and an exact fourth-division test](research/cuboid_quartic_line.md) · [Lean](CuboidQuarticLine.lean) · [Run record](research/cuboid_quartic_line_receipt.txt)
- [A determinant on the quotient by a quadratic relation](research/cuboid_quotient_grid.md) · [Lean](CuboidQuotientGrid.lean) · [Run record](research/cuboid_quotient_grid_receipt.txt)
- [Removing all polynomial multiples in the four-root count](research/cuboid_full_quotient.md) · [Lean](CuboidFullQuotient.lean) · [Run record](research/cuboid_full_quotient_receipt.txt)
- [A smaller search bound that includes three independent pairs](research/cuboid_moment_cover.md) · [Lean](CuboidMomentCover.lean) · [Run record](research/cuboid_moment_receipt.txt)
- [Combining the two square divisors with a local determinant](research/cuboid_joint_det.md) · [Lean](CuboidJointDet.lean) · [Run record](research/cuboid_joint_det_receipt.txt)
- [Fixed-curve calculations for the projection argument](research/cuboid_projection_descent.md) · [Run record](research/cuboid_projection_receipt.txt) · [Lean](CuboidProjectionRanks.lean)
- [Why a bound on the raw projections cannot reach one sixteenth](research/cuboid_projection_floor.md) · [Lean](CuboidProjectionFloor.lean) · [Run record](research/cuboid_projection_floor_receipt.txt)
- [All nine points can be independent when a single face is irrational](research/cuboid_quadratic_control.md) · [Lean](CuboidQuarticLine.lean) · [Run record](research/cuboid_quartic_line_receipt.txt)
- [Removing the conics from the one-sixteenth solution count](research/cuboid_split_count.md) · [Lean](CuboidSplitCount.lean) · [Run record](research/cuboid_split_count_receipt.txt)
- [Local inverses before multiplying the normal errors](research/cuboid_local_product.md) · [Lean](CuboidLocalProduct.lean) · [Run record](research/cuboid_local_product_receipt.txt)

## Witt vectors, jets and lattices

- [A smaller conditional global cutoff using the length-twelve construction](research/cuboid_witt_bound.md) · [Lean](CuboidWittBound.lean) · [Run record](research/cuboid_witt_receipt.txt)
- [A conditional one-sixteenth search at the revised cuboid ceiling](research/cuboid_witt_cover.md) · [Lean](CuboidWittCover.lean) · [Run record](research/cuboid_witt_cover_receipt.txt)
- [A proposed length-eleven Witt construction on the cuboid surface](research/cuboid_eleven.md) · [Lean](CuboidEleven.lean) · [Run record](research/cuboid_eleven_receipt.txt)
- [Bounding one forced component by a tangent derivation](research/cuboid_tangent.md) · [Lean](CuboidTangent.lean) · [Run record](research/cuboid_tangent_receipt.txt)
- [Repeated tangent steps in the Witt elimination](research/cuboid_flag.md) · [Lean](CuboidFlag.lean) · [Run record](research/cuboid_flag_receipt.txt)
- [Counting the projections of Witt jet zeros by multiplicity](research/cuboid_jet_count.md) · [Lean](CuboidJetCount.lean) · [Run record](research/cuboid_jet_count_receipt.txt)
- [When a persistent jet component has to be a Witt lift](research/cuboid_jet_rigidity.md) · [Lean](CuboidJetCount.lean) · [Run record](research/cuboid_jet_count_receipt.txt)
- [Quantitative control of a persistent lifted branch](research/cuboid_jet_branches.md) · [Lean](CuboidLocalProduct.lean) · [Run record](research/cuboid_local_product_receipt.txt)
- [Using the next coefficient to count the cuboid projections](research/cuboid_next_coeff.md) · [Lean](CuboidNextCoeff.lean) · [Run record](research/cuboid_next_coeff_receipt.txt)
- [When the lifted equation is forced by the integral points](research/cuboid_natural_lifts.md) · [Lean](CuboidNaturalLifts.lean) · [Run record](research/cuboid_natural_lifts_receipt.txt)
- [A short rational point can replace a dependence proof](research/cuboid_short_lattice.md) · [Lean](CuboidShortLattice.lean) · [Run record](research/cuboid_short_lattice_receipt.txt)
- [An enumerable cover using all seven lengths](research/cuboid_length_lattice.md) · [Lean](CuboidLengthLattice.lean) · [Run record](research/cuboid_length_lattice_receipt.txt)
- [Dense seven-length vectors and a modular test before resultants](research/cuboid_dense.md) · [Lean](research/CuboidDense.lean) · [Run record](research/cuboid_dense_receipt.txt)
- [A common divisor test for the upper part of the cuboid range](research/cuboid_common_form.md) · [Lean](CuboidCommonForm.lean) · [Run record](research/cuboid_common_form_receipt.txt)
- [Separate error counts in the cuboid height argument](research/cuboid_channels.md) · [Lean](research/CuboidChannels.lean) · [Run record](research/cuboid_channels_receipt.txt)
- [Shortening the remaining slots and a limit of the transport estimate](research/cuboid_tail.md) · [Lean](CuboidTail.lean) · [Run record](research/cuboid_tail_receipt.txt)

## Prime selection, energy and amplification

- [One prime and a matrix of moments for a global cuboid bound](research/cuboid_prime.md) · [Lean](research/CuboidPrime.lean) · [Run record](research/cuboid_prime_receipt.txt)
- [How much of the projection equation is in the derivative ideal?](research/cuboid_prime_layers.md) · [Lean](research/CuboidPrimeLayers.lean) · [Run record](research/cuboid_prime_layers_receipt.txt)
- [Keeping the slot energy in the global cutoff](research/cuboid_energy.md) · [Lean](research/CuboidEnergy.lean) · [Run record](research/cuboid_energy_receipt.txt)
- [From a projection equation to a global derivative identity](research/cuboid_global_power.md) · [Lean](research/CuboidGlobalPower.lean) · [Run record](research/cuboid_global_power_receipt.txt)
- [Counting the degree and the multiplicities in the same slices](research/cuboid_joint_power.md) · [Lean](research/CuboidJointPower.lean) · [Run record](research/cuboid_joint_power_receipt.txt)
- [Different bounds for the base increments and the higher Witt slots](research/cuboid_slot_power.md) · [Lean](research/CuboidSlotPower.lean) · [Run record](research/cuboid_slot_power_receipt.txt)
- [Using a power of the short row in the second arithmetic step](research/cuboid_amplify.md) · [Lean](research/CuboidAmplify.lean) · [Run record](research/cuboid_amplify_receipt.txt)

