# Research tracks

The Rivers Era develops and tests ambitious technologies through coherent research programmes. The table connects each programme to what the repository actually demonstrates. The [release index](../publication/index.json) preserves every publication and its download.

| Programme | Engineering question | Evidence in this repository |
| --- | --- | --- |
| Space structures | Which gravity, rotation and material limits rule out an Earth space-elevator tether design? | [TetherForge](../projects/tetherforge/README.md) checks a radial-load and taper model against an independent numerical calculation. [TetherSegments](../projects/tethersegments/README.md) extends that baseline to material interfaces, discrete axial loads and total static tether mass. |
| Orbital energy and storage | How much useful energy can a distributed solar collector deliver across sunlight, shadow, and storage losses? | [SunLedger](../projects/sunledger/README.md) models phased collection and eclipse. See the [feasibility baseline below](#orbital-energy-and-storage-feasibility). |
| Human interfaces and thought-to-code | Can an intentional input be converted into an editable code proposal without turning uncertain signals into executed commands? | [SwitchDraft](../projects/switchdraft/README.md) establishes an explicit keyboard-input and approval baseline. That release is not evidence of neural decoding. [SwitchReview](../projects/switchreview/README.md) tests synthetic noisy-input calibration with revision-bound preview, confirmation and undo. |
| Noninvasive neural interfaces and assistive cybernetics | What signal features remain reliable across people and sessions? | The evidence threshold is documented public recordings, subject-separated evaluation, artifact rejection, and explicit comparison to a non-neural baseline. No device or neural decoding result is credited here. |
| Quantum information | How accurately can shared entanglement and classical communication transfer a quantum state within a simulation? | [StateRelay](../projects/staterelay/README.md) reports ideal and noisy simulated state fidelity. The result concerns a quantum state, not matter transport. [BellSignal](../projects/bellsignal/README.md) isolates correlated classical correction flips, complete erasure and Bell resource noise and checks their effects against a second circuit implementation. |
| Closed-loop habitats | How do conservation, recovery limits, and outages affect a habitat’s water reserve? | [HabitatWater](../projects/habitatwater/README.md) tests a water mass-balance simulation with explicit reserve and recovery outages. |

[BellRepeat](../projects/bellrepeat/README.md) calculates whether repeating correction bits is worthwhile when consecutive transmissions share persistent errors, verified against independent path enumeration.

[PauliShot](../projects/paulishot/README.md) extends the quantum information programme to simultaneous confidence bounds from finite simulated axis shot counts.

[DistillPlan](../projects/distillplan/README.md) jointly evaluates conditional Bell quality and finite independent-batch availability in a modeled purification workflow.

[SwitchHoldout](../projects/switchholdout/README.md) adds independent synthetic validation before a revision-bound assistive text replay.

[ReviewDesk](../projects/reviewdesk/README.md) brings explicit text previews, matching approval bindings and undo to the durable local assistive journal.

## Orbital energy and storage feasibility

**Next evidence priority.** SunLedger establishes the time-varying energy supply and load assumptions. [OrbitReserve](../projects/orbitreserve/README.md), [OrbitLoadCeiling](../projects/orbitloadceiling/README.md) and [OrbitWitness](../projects/orbitwitness/README.md) provide ideal-storage mathematical reference cases. Those results answer reserve and demand questions under their stated ideal assumptions; they do not qualify an engineering storage design.

The integrated energy-balance milestone is now implemented in [EclipseBuffer](../projects/eclipsebuffer/README.md). Its NASA-timed illustrative case sustains 672.030 W with 1,568,070 J of usable storage. The verification standard for these cases is: record a traceable eclipse and collection case, add bounded charge/discharge efficiency, finite rate and reserve limits, and check energy conservation and infeasibility against an independent reference. Report which assumptions move the feasible range and contrast the result with the exact ideal cases. This question comes before expanding the concept to collector-scale, thermal, or delivery claims.

[BetaStorage](../projects/betastorage/README.md) now couples the prior geometry and electrical storage models and checks the altitude and sunlight transition against an independent ray-crossing calculation.

[ChargeFront](../projects/chargefront/README.md) adds exact charge-rating and capacity thresholds for a varying periodic generation and demand profile.

[RetainBuffer](../projects/retainbuffer/README.md) adds interval carryover loss to finite charge/discharge power and conversion efficiency. The same illustrative orbit reaches 670.547 W with loss versus 672.030 W without it.

[OrbitMenuGuard](../projects/orbitmenuguard/README.md) extends RetainBuffer to cycles that switch among supplied profiles. A verified common reserve can be stricter than the separate repeated-cycle limits.

[OrbitGraphReserve](../projects/orbitgraphreserve/README.md) extends OrbitMenuGuard to a declared transition graph. A finite-grid viability check makes the resulting reserve conservative for the continuous model.

[OrbitBracket](../projects/orbitbracket/README.md) adds an optimistic ceiling to the conservative graph result and certifies a sustained-load interval with explicit grid uncertainty.

[DutySlot](../projects/dutyslot/README.md) extends OrbitBracket to independently scheduled work windows while protecting a separate mandatory load.

[OrbitQuota](../projects/orbitquota/README.md) adds discrete optional work choices and hard service quotas for a known repeating profile.

[OrbitFiniteEnvelope](../projects/orbitfiniteenvelope/README.md) gives the exact load-to-storage curve for complete reachable walks within a finite horizon, separate from indefinite fixed-load sizing.

[CommonQuota](../projects/commonquota/README.md) keeps hard quotas under unpredictable profile switching by certifying one common fixed schedule.

[OrbitSwitchRisk](../projects/orbitswitchrisk/README.md) computes finite-horizon first-shortfall probabilities under a fully specified stochastic switching law, separate from worst-case sizing and optional-work menus.

[AdaptQuota](../projects/adaptquota/README.md) compares profile-aware dispatch after observation with a single fixed schedule.

[OrbitRiskBounds](../projects/orbitriskbounds/README.md) bounds finite-horizon first-shortfall probability when transition probabilities vary by state and step within stated intervals; this complements the point-law OrbitSwitchRisk and deterministic OrbitFiniteEnvelope.

[ClassQuota](../projects/classquota/README.md) advances AdaptQuota using a coarse observation class and in-orbit service deadlines, quantifying the gap between no and full profile information.

[OrbitLawSet](../projects/orbitlawset/README.md) compares a finite set of fixed switching laws with the row-wise rectangular relaxation, clarifying when OrbitRiskBounds can overstate required reserve.

[DelayQuota](../projects/delayquota/README.md) extends ClassQuota to delayed observation after a common irrevocable action sequence, preserving hard service deadlines.

[ParamOrbit](../projects/paramorbit/README.md) extends OrbitLawSet beyond finite snapshots to exact continuous shared-parameter risk for two affine transitions and compares separate step choices.

[AmbiguQuota](../projects/ambiguquota/README.md) extends ClassQuota beyond disjoint observations to overlapping profile labels and clarifies which ambiguity materially limits optional work.

[CubicOrbit](../projects/cubicorbit/README.md) extends ParamOrbit from two to three affine transitions using rigorous rational risk enclosures with attained witness values.

[SignalBudget](../projects/signalbudget/README.md) extends AmbiguQuota from single ambiguities to costed clarification portfolios, distinguishing joint gains from individual gains.

[OrbitRiskWindow](../projects/orbitriskwindow/README.md) extends CubicOrbit from global extrema enclosures to risk-threshold window inversion with certified safe, unsafe, and unresolved cells.

[AdaptiveSignal](../projects/adaptivesignal/README.md) extends SignalBudget by choosing a second clarification conditional on the first label.

[OrbitJointWindow](../projects/orbitjointwindow/README.md) extends OrbitRiskWindow to simultaneous caps and pair-sum exclusion certificates.

[CausalSignalCost](../projects/causalsignalcost/README.md) extends AdaptiveSignal by debiting profile- and branch-dependent observation costs at hard reserve checkpoints.

[OrbitRiskBox](../projects/orbitriskbox/README.md) extends OrbitRiskWindow to a tensor basis over two fixed shared parameters.

[OverlapSignalCost](../projects/overlapsignalcost/README.md) extends CausalSignalCost to set-valued labels on every reachable history.

[OrbitRiskSlice](../projects/orbitriskslice/README.md) extends OrbitRiskBox with exact quadratic extrema on a correlated parameter polygon.

[TraceSignalCost](../projects/tracesignalcost/README.md) extends OverlapSignalCost with declared cross-test correlation on full possible traces.

[OrbitMomentLaw](../projects/orbitmomentlaw/README.md) extends CubicOrbit to exact expected risk given finite support and a fixed parameter mean.

[ErrorQuota](../projects/errorquota/README.md) studies hard quotas under fixed error-ball ambiguity and metered report redundancy.

[OrbitSecondMoment](../projects/orbitsecondmoment/README.md) extends OrbitMomentLaw by conditioning the exact expectation bounds on the second raw moment.

[ReportPuncture](../projects/reportpuncture/README.md) extends ErrorQuota from fixed report codes to the exact metered coordinate-selection frontier.

[OrbitMomentBand](../projects/orbitmomentband/README.md) extends OrbitSecondMoment to an interval mean and explicit active or interior extremal laws.

[BellFlag](../projects/bellflag/README.md) extends BellSignal with optimal exact recovery conditioned on a declared classical flag.

[OrbitContinuumMoment](../projects/orbitcontinuummoment/README.md) extends OrbitSecondMoment from prescribed finite support to all laws on the unit interval for cubic risk.

[BellMix](../projects/bellmix/README.md) extends BellFlag with exact randomized worst-state recovery rather than average optimization.

[OrbitTailMoment](../projects/orbittailmoment/README.md) extends OrbitContinuumMoment from expected cubic risk to the worst bounded-parameter inclusive tail.

[BellSimplex](../projects/bellsimplex/README.md) extends BellMix from two-policy recovery to an exact unrestricted mixture optimum.

[OrbitGapMass](../projects/orbitgapmass/README.md) extends OrbitTailMoment to exact moment feasibility with a known support gap and band mass.

[BellEraseBudget](../projects/bellerasebudget/README.md) extends BellFlag with a bounded correlated erasure relation and a separately chosen fallback.

[OrbitMultiBand](../projects/orbitmultiband/README.md) extends OrbitGapMass to multiple bands using clipped common means and greedy endpoint mixtures.

[BellJointFrame](../projects/belljointframe/README.md) extends BellFlag to exact joint-versus-separated frame choice for independent cascaded links.

[OrbitMassBox](../projects/orbitmassbox/README.md) extends the moment programme to finite variable masses with explicit per-atom upper and lower bounds.

[BellFrameBudget](../projects/bellframebudget/README.md) extends BellJointFrame to intermediate one-way message limits.

[BellCouplingBounds](../projects/bellcouplingbounds/README.md) extends the two-link programme by removing the independent error assumption.

[OrbitTariff](../projects/orbittariff/README.md) extends the orbital storage programme with exact time-varying procurement pricing.

[TariffKink](../projects/tariffkink/README.md) extends the orbital storage programme with exact all-price affine regimes and tied schedules in the bounded synthetic model.

[UniformExcess](../projects/uniformexcess/README.md) extends the orbital storage programme with exact probability and conditional severity under stipulated independent uniform contributors.

[BellBinaryGuard](../projects/bellbinaryguard/README.md) extends the quantum programme with exact binary Pauli minimax recovery under marginal-only information.

[UniformTailContributors](../projects/uniformtailcontributors/README.md) extends the orbital storage programme with exact conditional component accounting under stipulated independent uniform contributors.

[SwitchOrder](../projects/switchorder/README.md) extends the accessible keyboard-only programme with exact two-profile scan ordering.

[UniformTailCovariance](../projects/uniformtailcovariance/README.md) extends the orbital storage programme with exact conditional dependence checks under stipulated uniform contributors.

[SwitchOrderMix](../projects/switchordermix/README.md) extends the accessible keyboard-only programme with exact two-profile session-level scan-order mixtures.

[SwitchPhaseOrder](../projects/switchphaseorder/README.md) extends the accessible keyboard-only programme with exact cyclic scan order under declared mid-cycle arrival phases.

[UniformTailSpread](../projects/uniformtailspread/README.md) extends the orbital storage programme with exact conditional overshoot spread under stipulated uniform contributors.

[SwitchJointPhase](../projects/switchjointphase/README.md) extends the accessible keyboard-only programme with exact cyclic scan order under a declared joint arrival and request law.

[SwitchDeadline](../projects/switchdeadline/README.md) extends the accessible keyboard-only programme with exact deadline-first and mean-first cyclic timing witnesses.

[UniformExcessInverse](../projects/uniformexcessinverse/README.md) extends the orbital storage programme with exact expected-excess cap inversion under stipulated uniform contributors.

[OrbitTie](../projects/orbittie/README.md) extends the orbital storage programme with exact peak transfer and cyclic witnesses for two separately located storage reserves.

[UniformDualCap](../projects/uniformdualcap/README.md) extends the orbital storage programme with exact simultaneous probability and mean-excess cap inversion under stipulated uniforms.

[OrbitTieScenarios](../projects/orbittiescenarios/README.md) extends the orbital storage programme with exact shared-start scenario-dependent cyclic transfer witnesses.

[UniformEnsembleCaps](../projects/uniformensemblecaps/README.md) extends the orbital storage programme with exact uniform risk-envelope caps and separate adverse profile witnesses.

[OrbitTieReveal](../projects/orbittiereveal/README.md) extends the orbital storage programme with exact shared-prefix cyclic transfer witnesses after delayed disclosure.

[UniformMeanBlend](../projects/uniformmeanblend/README.md) extends the orbital storage programme with sharp probability and severity bounds for mean-calibrated finite profile mixtures.

[OrbitTiePartitions](../projects/orbittiepartitions/README.md) extends the orbital storage programme with exact staged observation and common information action witnesses.

[UniformMomentBlend](../projects/uniformmomentblend/README.md) extends the orbital storage programme with sharp probability and severity bounds for first- and second-moment calibrated finite profile mixtures.

[OrbitTieSignalPlan](../projects/orbittiesignalplan/README.md) extends the orbital storage programme with exact predeclared signal portfolio cost versus minimum peak transfer.

[UniformConditionalWindow](../projects/uniformconditionalwindow/README.md) extends the orbital storage programme with rigorous nonmonotone conditional excess threshold window certificates.

[OrbitTieSignalLoss](../projects/orbittiesignalloss/README.md) extends the orbital storage programme with one-visible-erasure robust acquisition versus minimum peak transfer.

[UniformTailMatch](../projects/uniformtailmatch/README.md) extends the orbital storage programme with strict tail-frequency calibrated severity identification.

[OrbitTieSignalError](../projects/orbittiesignalerror/README.md) extends the orbital storage programme with one-substitution robust acquisition versus minimum peak transfer.

[UniformTailMeasure](../projects/uniformtailmeasure/README.md) extends the orbital storage programme with minimax design of one informative frequency measurement.

[OrbitTieSignalDomains](../projects/orbittiesignaldomains/README.md) extends the orbital storage programme with same-domain correlated acquisition outages versus minimum peak transfer.

[UniformTailNoise](../projects/uniformtailnoise/README.md) extends the orbital storage programme with minimax frequency measurement with bounded deterministic error.

[OrbitTieCoDesign](../projects/orbittiecodesign/README.md) extends the orbital storage programme with joint exact storage and robust observation procurement versus peak transfer.

[UniformTailCommonBias](../projects/uniformtailcommonbias/README.md) extends the orbital storage programme with two-rate identification under shared bounded measurement bias.

[OrbitTieJointFault](../projects/orbittiejointfault/README.md) extends the orbital storage programme with joint versus exclusive physical and information fault coverage.

[UniformTailAffineProbe](../projects/uniformtailaffineprobe/README.md) extends the orbital storage programme with exact three-probe scheduling under affine drift.

[OrbitTieRepairBound](../projects/orbittierepairbound/README.md) extends the orbital storage programme with exact storage-versus-transfer response to bounded repair time.

[UniformTailDroppedProbe](../projects/uniformtaildroppedprobe/README.md) extends the orbital storage programme with exact erasure-resilient probe scheduling under affine drift.

[OrbitTieOutageBlocks](../projects/orbittieoutageblocks/README.md) extends the orbital storage programme with exact storage-versus-transfer response to outage fragmentation.

[UniformTailUnflaggedProbe](../projects/uniformtailunflaggedprobe/README.md) extends the orbital storage programme with exact unknown-location value error correction under affine drift.

[OrbitTieReserveDeadline](../projects/orbittiereservedeadline/README.md) extends the orbital storage programme with exact procurement and peak under post-repair reserve deadlines.

[UniformTailProbeStability](../projects/uniformtailprobestability/README.md) extends the orbital storage programme with minimax robust probe stability under regular noise and one outlier.

[OrbitTiePriorityRecovery](../projects/orbittiepriorityrecovery/README.md) extends the orbital storage programme with exact site-specific staggered reserve recovery deadlines.

[UniformTailQuantizedProbe](../projects/uniformtailquantizedprobe/README.md) extends the orbital storage programme with finite-resolution probe design under one unflagged wrong code.

[OrbitTieReserveHold](../projects/orbittiereservehold/README.md) extends the orbital storage programme with exact site-specific staggered reserve recovery deadlines.

[UniformTailResolutionBudget](../projects/uniformtailresolutionbudget/README.md) extends the orbital storage programme with mixed-resolution budget allocation under one unflagged wrong code.

[OrbitTieReserveStagger](../projects/orbittiereservestagger/README.md) extends the orbital storage programme with exact site-specific staggered reserve recovery deadlines.

[UniformTailGroupResolution](../projects/uniformtailgroupresolution/README.md) extends the orbital storage programme with mixed-resolution guarantees under one unknown measurement-group fault.

[OrbitTieReserveDirectional](../projects/orbittiereservedirectional/README.md) extends the orbital storage programme with exact site-specific staggered reserve recovery deadlines.

[UniformTailSourceLayout](../projects/uniformtailsourcelayout/README.md) extends the orbital storage programme with joint source placement and measurement precision.

[OrbitTieReserveDirectionalFault](../projects/orbittiereservedirectionalfault/README.md) extends the orbital storage programme with exact site-specific staggered reserve recovery deadlines.

[UniformTailMixedSourceLoss](../projects/uniformtailmixedsourceloss/README.md) extends the orbital storage programme with mixed source-level erasure and unmarked error.

[OrbitTieReserveRepairClocks](../projects/orbittiereserverepairclocks/README.md) extends the orbital storage programme with exact site-specific staggered reserve recovery deadlines.

[UniformTailAdaptiveSourcePrecision](../projects/uniformtailadaptivesourceprecision/README.md) extends the orbital storage programme with adaptive measurement precision given marked missing-source information.

[OrbitTieReserveConfirmation](../projects/orbittiereserveconfirmation/README.md) extends the orbital storage programme with exact site-specific staggered reserve recovery deadlines.

[UniformTailHybridPrecision](../projects/uniformtailhybridprecision/README.md) extends the orbital storage programme with two-stage precision procurement with shared marked erasure.

[OrbitTieReserveDisclosure](../projects/orbittiereservedisclosure/README.md) extends the orbital storage programme with exact site-specific staggered reserve recovery deadlines.

[UniformTailAvailabilityLabels](../projects/uniformtailavailabilitylabels/README.md) extends the orbital storage programme with joint coarse availability encoding and precision recourse.

[OrbitTieReserveRoutedNotice](../projects/orbittiereserveroutednotice/README.md) extends the orbital storage programme with exact site-specific staggered reserve recovery deadlines.

[UniformTailStatusCodePrecision](../projects/uniformtailstatuscodeprecision/README.md) extends the orbital storage programme with binary availability-code robustness with exact precision acquisition.

[OrbitTieReserveDelivery](../projects/orbittiereservedelivery/README.md) extends the orbital storage programme with exact site-specific staggered reserve recovery deadlines.

[UniformTailPuncturedStatusPrecision](../projects/uniformtailpuncturedstatusprecision/README.md) extends the orbital storage programme with mixed marked and unmarked binary-status faults with exact precision acquisition.

[OrbitTieReserveTimedDelivery](../projects/orbittiereservetimeddelivery/README.md) extends the orbital storage programme with exact site-specific staggered reserve recovery deadlines.

[UniformTailProtectedStatusPrecision](../projects/uniformtailprotectedstatusprecision/README.md) extends the orbital storage programme with protected ordinary status-bit tradeoffs under mixed status loss.

[OrbitTieReserveCoupledDelivery](../projects/orbittiereservecoupleddelivery/README.md) extends the orbital storage programme with exact site-specific staggered reserve recovery deadlines.

[UniformTailErasureLocality](../projects/uniformtailerasurelocality/README.md) extends the orbital storage programme with exact marked-erasure locality bounds for mixed-protection status bits.

[OrbitTieReserveDownObservation](../projects/orbittiereservedownobservation/README.md) extends the orbital storage programme by separating the value of an outage-time signal from the direct effect of energy loss on an unavailable tie.

[OrbitTieMonitoringBudget](../projects/orbittiemonitoringbudget/README.md) extends the orbital storage programme with a precise minimum outage-signal schedule that preserves the observation histories modeled by OrbitTieReserveDownObservation.

[UniformTailErasureFlipFrontier](../projects/uniformtailerasureflipfrontier/README.md) extends UniformTailErasureBudget from fixed error models to class-localized joint menus, with a proof via one erasure allocation and two flip allocations.

[OrbitTieCheckpointMonitoring](../projects/orbittiecheckpointmonitoring/README.md) extends OrbitTieMonitoringBudget with prices and decision checkpoints, trading possible earlier distinctions for any equivalent information available in time for a decision.

[UniformTailJointFaultCodebook](../projects/uniformtailjointfaultcodebook/README.md) extends UniformTailErasureFlipFrontier from isolated pairs to whole codebooks, with live-width menu comparisons and exact literal validation.

[OrbitTieAdaptiveMonitoring](../projects/orbittieadaptivemonitoring/README.md) extends OrbitTieCheckpointMonitoring with adaptive minimax paid readings, matched accounting, and an independently replayable observation policy.

[UniformTailStatusListWidth](../projects/uniformtailstatuslistwidth/README.md) continues UniformTailJointFaultCodebook by optimizing list width instead of requiring unique decoding.

[OrbitTieNestedMonitoringGap](../projects/orbittienestedmonitoringgap/README.md) gives a scalable weighted separation for OrbitTieAdaptiveMonitoring at matched actual-reading prices.

[UniformTailDeletionListWidth](../projects/uniformtaildeletionlistwidth/README.md) extends UniformTailStatusListWidth by comparing marked and unmarked losses on matched channel budgets.

[OrbitTieMonitoringTemplateMenu](../projects/orbittiemonitoringtemplatemenu/README.md) extends the nested monitoring gap with a finite menu limit and an exact partition formula.

[UniformTailBlockDeletionLists](../projects/uniformtailblockdeletionlists/README.md) extends UniformTailDeletionListWidth with explicit intermediate block-level loss labels and a refinement proof.

[OrbitTieChronologicalTemplateMenu](../projects/orbittiechronologicaltemplatemenu/README.md) extends the nested outage template menu with chronological bands and an independently checked exact greedy feasibility proof.

[UniformTailDeletionBoundaryBudget](../projects/uniformtaildeletionboundarybudget/README.md) extends UniformTailBlockDeletionLists by optimizing the contiguous cut layout as well as the codebook.

[OrbitTieCyclicTemplateMenu](../projects/orbittiecyclictemplatemenu/README.md) extends chronological template bands to a circular label partition while retaining actual physical reading costs.

[UniformTailBoundaryFailureBudget](../projects/uniformtailboundaryfailurebudget/README.md) extends UniformTailDeletionBoundaryBudget by optimizing one shared codebook across all single-boundary failure states.

[OrbitTiePermittedPhaseCuts](../projects/orbittiepermittedphasecuts/README.md) extends circular monitoring bands to explicit legal cut sets and exact atomic interval costs.

[UniformTailHiddenBoundaryIdentity](../projects/uniformtailhiddenboundaryidentity/README.md) extends the single-boundary failure model to a receiver that does not learn failure identity.

[OrbitTiePhaseCutCostFrontier](../projects/orbittiephasecutcostfrontier/README.md) extends permitted phase cuts with one-time installation fees and exact nondominated peak reading costs.

[UniformTailBoundaryTagBudget](../projects/uniformtailboundarytagbudget/README.md) extends reported and hidden boundary identities with exactly optimized compressed tags for an installed codebook.

[OrbitTieJointPriceProfiles](../projects/orbittiejointpriceprofiles/README.md) extends circular monitoring with common-template robust costs over jointly declared phase-price vectors.

[UniformTailPrefixTagCost](../projects/uniformtailprefixtagcost/README.md) extends compressed boundary tags to exact expected prefix length under a hard worst-case shortlist cap.

[OrbitTieJointPriceRegret](../projects/orbittiejointpriceregret/README.md) extends joint-price monitoring to a separate exact regret objective with certified scenario-specific floors.

[UniformTailAsymmetricTagCost](../projects/uniformtailasymmetrictagcost/README.md) extends the prefix-tag budget with ordered tree optimization for unequal symbol costs.

[OrbitTieBillRegretFrontier](../projects/orbittiebillregretfrontier/README.md) extends the two OrbitTieJointPriceRegret endpoints to a complete efficient frontier through exact threshold scanning.

## Supporting research inventory

Chronological publication is independent of programme progress. The entries below help with archival validation or data preparation. Their existing evidence, source, and pinned bundles stay in the [release index](../publication/index.json); none is counted as a programme milestone.

- Archival and metadata review: [ArchiveWindow](../projects/archivewindow/README.md), [BookIDReview](../projects/bookidreview/README.md), [OffsetFolio](../projects/offsetfolio/README.md).
- Data and handoff checks: [RowDocket](../projects/rowdocket/README.md), [BagDocket](../projects/bagdocket/README.md).
- Media and publication checks: [PCMLedger](../projects/pcmledger/README.md), [FolioLinks](../projects/foliolinks/README.md), [GrayLedger](../projects/grayledger/README.md).

ATHOS standalone mathematics remains a distinct research stream. Its publications can be cited as reference methods when they substantiate a named engineering question; release counts do not stand in for research milestones.

See [research and evidence](research-method.md) for the acceptance standard.

### Marked-erasure budget geometry

[UniformTailErasureBudget](../projects/uniformtailerasurebudget/README.md) establishes different exact encoding requirements when the same nominal erasure count has independent class caps or one pooled cap.

- [UniformTailTagPriceCeiling](../projects/uniformtailtagpriceceiling/README.md): Compute the exact average tag price achievable under each hard individual tag ceiling. [Immutable ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/ebb45ac43323ff3088a66775988335978e49b3f0/releases/RE-ATHOS-UNIFORMTAILTAGPRICECEILING-001/UniformTailTagPriceCeiling-v0.1.0.zip).

- [OrbitTieTwoWorldMix](../projects/orbittietwoworldmix/README.md): Find the exact best repeated schedule mix across two fixed price profiles. [Immutable ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/bc756079d19ea8794c5c3774b38864904f48caef/releases/RE-SPACE-ORBITTIETWOWORLDMIX-001/OrbitTieTwoWorldMix-v0.1.0.zip).

- [UniformTailFailureTagDeadlines](../projects/uniformtailfailuretagdeadlines/README.md): Optimize unequal-price failure tags under state-specific deadlines and exact receipt shortlists. [Immutable ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/98ed7bb0161bbb858eb3dd2bb01229a360a891ef/releases/RE-ATHOS-UNIFORMTAILFAILURETAGDEADLINES-001/UniformTailFailureTagDeadlines-v0.1.0.zip).

- [OrbitTieFiniteRepeatMix](../projects/orbittiefiniterepeatmix/README.md): Compute the exact deterministic optimum for a fixed integer number of repeated schedule assignments. [Immutable ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/c4c8364c52aad63fdbf117b885a078768073aa1b/releases/RE-SPACE-ORBITTIEFINITEREPEATMIX-001/OrbitTieFiniteRepeatMix-v0.1.0.zip).

- [UniformTailPooledTagGrace](../projects/uniformtailpooledtaggrace/README.md): Compute the exact tradeoff between pooled deadline grace and expected failure-tag cost. [Immutable ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/07f756fc9d6c610bdff17fe07d04c7a2993ffff7/releases/RE-ATHOS-UNIFORMTAILPOOLEDTAGGRACE-001/UniformTailPooledTagGrace-v0.1.0.zip).

- [OrbitTieCyclicChangeBudget](../projects/orbittiecyclicchangebudget/README.md): Optimize fixed two-world repeated monitoring with an explicit closing schedule change.

- [UniformTailRobustGrace](../projects/uniformtailrobustgrace/README.md): Measure exact pooled tag grace across whole joint deadline profiles.

- [OrbitTieDirectedSwitchPrice](../projects/orbittiedirectedswitchprice/README.md): Price directed schedule changes including the closing seam.

- [UniformTailGraceRegret](../projects/uniformtailgraceregret/README.md): Distinguish worst absolute grace from excess grace relative to each deadline profile's optimum.

- [OrbitTieMaintenanceWindows](../projects/orbittiemaintenancewindows/README.md): Find the exact cyclic campaign with boundary-specific permitted transitions.

- [UniformTailMultiProfileGraceFrontier](../projects/uniformtailmultiprofilegracefrontier/README.md): Find the exact reserve, regret and tag-price frontier across multiple deadline profiles.

- [OrbitTieWindowOpeningFrontier](../projects/orbittiewindowopeningfrontier/README.md): Find the nondominated cost of opening maintenance windows and the worst average reading bill.

- [UniformTailGraceCoverage](../projects/uniformtailgracecoverage/README.md): Optimize the number of complete deadline profiles covered by a fixed reserve versus expected tag price.

- [OrbitTieSharedWindowPermits](../projects/orbittiesharedwindowpermits/README.md): Compute upfront spend versus worst reading cost when window permits are shared across calendars.

- [UniformTailGuaranteedProfileMass](../projects/uniformtailguaranteedprofilemass/README.md): Compute minimum covered probability over all distributions satisfying supplied deadline-profile bounds.

- [OrbitTieCalendarCommitment](../projects/orbittiecalendarcommitment/README.md): Measure the value of calendar information after upfront purchase of shared permissions.

- [UniformTailStratifiedProfileMass](../projects/uniformtailstratifiedprofilemass/README.md): Compute exact guaranteed covered probability when disjoint deadline-profile strata have specified total masses.

- [OrbitTieCalendarSignals](../projects/orbittiecalendarsignals/README.md): Compute exact permit-price frontiers for partial calendar information.

- [UniformTailIntervalStratumMass](../projects/uniformtailintervalstratummass/README.md): Guarantee covered profile probability with interval constraints on disjoint stratum masses.

- [OrbitTieAmbiguousCalendarSignals](../projects/orbittieambiguouscalendarsignals/README.md): Compute cyclic permit frontiers when different calendar reports have overlapping candidate sets.

- [UniformTailNestedStratumMass](../projects/uniformtailnestedstratummass/README.md): Compute exact guaranteed covered probability under a hierarchy of nested stratum bounds.

- [OrbitTieCalendarVerification](../projects/orbittiecalendarverification/README.md): Measure when paying for exact calendar verification beats dispatch under an ambiguous report.

- [UniformTailCrossingProfileBounds](../projects/uniformtailcrossingprofilebounds/README.md): Compute guaranteed covered mass with crossing deadline-profile probability bounds.

- [OrbitTieImperfectVerification](../projects/orbittieimperfectverification/README.md): Find when imperfect paid calendar verification improves a fixed cycle menu.

- [UniformTailUncoveredGraceExposure](../projects/uniformtailuncoveredgraceexposure/README.md): Optimize worst expected uncovered grace rather than just failure-to-cover probability.

- [OrbitTieSequentialCalendarChecks](../projects/orbittiesequentialcalendarchecks/README.md): Find exact adaptive sequences of diagnostic checks under a hard per-path fee cap.

- [UniformTailQuantileReserve](../projects/uniformtailquantilereserve/README.md): Compute the smallest robust grace reserve for each required probability coverage level.

- [OrbitTieDiagnosticOrderValue](../projects/orbittiediagnosticordervalue/README.md): Quantify adaptive versus precommitted diagnostic order under the same per-path fee cap.

- [UniformTailWorstTailGrace](../projects/uniformtailworsttailgrace/README.md): Compute the worst conditional tail mean of grace under bounded deadline-profile probabilities.

- [OrbitTieDiagnosticSkipValue](../projects/orbittiediagnosticskipvalue/README.md): Measure the value of irreversible free skips in a fixed diagnostic order.

- [UniformTailSharedTailSpectrum](../projects/uniformtailsharedtailspectrum/README.md): Compute a weighted upper-tail risk spectrum under one shared worst-case probability distribution.

- [OrbitTieDiagnosticAdaptivityGap v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICADAPTIVITYGAP-001/v0.1.0/README.md) Exact 10-calendar example: three adaptive diagnostics suffice, while every fixed order with irreversible free skips needs four. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/4b24799bb4fdbacc6f8bb8a351de59a5bb640fae/releases/RE-SPACE-ORBITTIEDIAGNOSTICADAPTIVITYGAP-001/OrbitTieDiagnosticAdaptivityGap-v0.1.0.zip).

- [UniformTailPreferenceEnvelope v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCEENVELOPE-001/v0.1.0/README.md) Exact benchmark-relative tail risk for uncertain severity weights: at price 36/11 the shared-law score rises from 24/5 to 123/25. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/8b42bf3f010e03c9b5217f018b369488c87abc87/releases/RE-ATHOS-UNIFORMTAILPREFERENCEENVELOPE-001/UniformTailPreferenceEnvelope-v0.1.0.zip).

- [OrbitTieDiagnosticRecallBudget v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICRECALLBUDGET-001/v0.1.0/README.md) With a three-check cap, recalling one passed diagnostic makes 408 of 720 fixed orders succeed; a second makes all 720 succeed. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/afef437d3b109fd64270210f527f1c9c55c98af9/releases/RE-SPACE-ORBITTIEDIAGNOSTICRECALLBUDGET-001/OrbitTieDiagnosticRecallBudget-v0.1.0.zip).

- [UniformTailWeightSwitch v0.1.0](../releases/RE-ATHOS-UNIFORMTAILWEIGHTSWITCH-001/v0.1.0/README.md) Exact tail-weight sensitivity map: the steady plan overtakes the spiky plan when weight on the worst fifth exceeds 1/6. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/228c4956517f16cb3696da92b1a47dab6dc8dac1/releases/RE-ATHOS-UNIFORMTAILWEIGHTSWITCH-001/UniformTailWeightSwitch-v0.1.0.zip).

- [OrbitTieDiagnosticRetentionCapacity v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICRETENTIONCAPACITY-001/v0.1.0/README.md) With two recalls and three checks per path, one, two and three retained slots qualify 180, 552 and 720 of 720 fixed orders. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/558ef6a34fe80240aa7ce40fd0ca3a2c12a063d0/releases/RE-SPACE-ORBITTIEDIAGNOSTICRETENTIONCAPACITY-001/OrbitTieDiagnosticRetentionCapacity-v0.1.0.zip).

- [UniformTailPreferenceRegions v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCEREGIONS-001/v0.1.0/README.md) Exact three-tail preference regions: the steady and spiky plans tie along 9x + 21y = 11 within the weight simplex. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/e3d432f4a804e3c9539944d1f09e6d9bfe4fcab9/releases/RE-ATHOS-UNIFORMTAILPREFERENCEREGIONS-001/UniformTailPreferenceRegions-v0.1.0.zip).

- [OrbitTieDiagnosticFreshnessWindow v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICFRESHNESSWINDOW-001/v0.1.0/README.md) Three-check exact fixture: with two recalls, extending shelf life from two to six checklist advances grows feasible orders from 56 to all 720. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/7618c6fc1bde342691e34e641325358f35727862/releases/RE-SPACE-ORBITTIEDIAGNOSTICFRESHNESSWINDOW-001/OrbitTieDiagnosticFreshnessWindow-v0.1.0.zip).

- [UniformTailPreferenceRegret v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCEREGRET-001/v0.1.0/README.md) In an exact three-profile example, minimax risk picks steady while minimax regret against the known-preference robust winner picks spiky. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/1f29d512e492f6eec224ae70107a7b65f52c062f/releases/RE-ATHOS-UNIFORMTAILPREFERENCEREGRET-001/UniformTailPreferenceRegret-v0.1.0.zip).

- [OrbitTieDiagnosticCalendarGaps v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICCALENDARGAPS-001/v0.1.0/README.md) Equal total elapsed time is not enough: moving one long observation gap changes the number of viable fixed orders from 36 to 348 of 720. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/7c07599f06468f052dabddae85d0b094f9652d36/releases/RE-SPACE-ORBITTIEDIAGNOSTICCALENDARGAPS-001/OrbitTieDiagnosticCalendarGaps-v0.1.0.zip).

- [UniformTailPreferenceQuestion v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCEQUESTION-001/v0.1.0/README.md) One optimized yes/no preference threshold at rare-tail weight 13/33 cuts exact worst robust regret from 2 to 6/11 in the worked example. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/3ef9d15f22eefd80452e20dd5f3d5d389c548fc6/releases/RE-ATHOS-UNIFORMTAILPREFERENCEQUESTION-001/UniformTailPreferenceQuestion-v0.1.0.zip).

- [OrbitTieDiagnosticRecallService v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICRECALLSERVICE-001/v0.1.0/README.md) Timed recall must finish before expiry: a two-tick service duration lowers first-gap feasibility from 348 to 56 of 720 fixed orders. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/535cafb0a43a294cd52cfc246a42e1a35ebb9772/releases/RE-SPACE-ORBITTIEDIAGNOSTICRECALLSERVICE-001/OrbitTieDiagnosticRecallService-v0.1.0.zip).

- [UniformTailAmbiguousPreference v0.1.0](../releases/RE-ATHOS-UNIFORMTAILAMBIGUOUSPREFERENCE-001/v0.1.0/README.md) An ambiguous yes/no preference answer shifts the optimal threshold: at ambiguity 1/10, the exact cut is 139/330 and worst regret 234/275. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/654c3d7b39389721399ecf72ba497655f510b0b9/releases/RE-ATHOS-UNIFORMTAILAMBIGUOUSPREFERENCE-001/UniformTailAmbiguousPreference-v0.1.0.zip).

- [OrbitTieDiagnosticFastPaths v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICFASTPATHS-001/v0.1.0/README.md) Two fast recall paths: widest pooled coverage and strongest worst-timetable coverage select different pairs, but all pairs leave 12 common fixed orders. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/4f054d17d5088fc96d90da8b635677efac834e84/releases/RE-SPACE-ORBITTIEDIAGNOSTICFASTPATHS-001/OrbitTieDiagnosticFastPaths-v0.1.0.zip).

- [UniformTailPreferenceDialogue v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCEDIALOGUE-001/v0.1.0/README.md) Two adaptive questions on a specified finite threshold menu give exact worst regret 0 with precise answers and 3/50 with overlap 1/40. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/193a4c606d691c631695ba617a44cd64231f16a9/releases/RE-ATHOS-UNIFORMTAILPREFERENCEDIALOGUE-001/UniformTailPreferenceDialogue-v0.1.0.zip).

- [OrbitTieDiagnosticTimetableInformation v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICTIMETABLEINFORMATION-001/v0.1.0/README.md) A common policy with clock observations qualifies 76 fixed orders versus 72 without timing in an equal-horizon stress fixture. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/7df655a59f8899317e25a03d825be84753cc7626/releases/RE-SPACE-ORBITTIEDIAGNOSTICTIMETABLEINFORMATION-001/OrbitTieDiagnosticTimetableInformation-v0.1.0.zip).

- [UniformTailPreferenceCredit v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCECREDIT-001/v0.1.0/README.md) Reply-specific costs cut exact credits for zero preference regret from five to three in the two-question benchmark. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/2cf732c5202814fb62445863481a04efbb862a70/releases/RE-ATHOS-UNIFORMTAILPREFERENCECREDIT-001/UniformTailPreferenceCredit-v0.1.0.zip).

- [OrbitTieDiagnosticGapFlag v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICGAPFLAG-001/v0.1.0/README.md) One bit on the first elapsed gap recovers all 76 timing-qualified orders; exact timings at two later positions recover none of the four lost orders. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/fb983b1ac5f64d9859614202be923856e164422b/releases/RE-SPACE-ORBITTIEDIAGNOSTICGAPFLAG-001/OrbitTieDiagnosticGapFlag-v0.1.0.zip).

- [UniformTailPreferencePortfolio v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCEPORTFOLIO-001/v0.1.0/README.md) At fixed question credit three, increasing prepared plans from one to two to three gives clean-answer regret 1, 1/5, then 0. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/46d63424c452b1b29eba7c4ca48b54f205af5523/releases/RE-ATHOS-UNIFORMTAILPREFERENCEPORTFOLIO-001/UniformTailPreferencePortfolio-v0.1.0.zip).

- [OrbitTieDiagnosticFlagRedundancy v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICFLAGREDUNDANCY-001/v0.1.0/README.md) With one possible wrong report, only flags after advances 1, 3, and 5 recover all 76 qualifying orders among tested placements of up to three bits. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/bb2799f334e6de83b047db1512193da33cce6788/releases/RE-SPACE-ORBITTIEDIAGNOSTICFLAGREDUNDANCY-001/OrbitTieDiagnosticFlagRedundancy-v0.1.0.zip).

- [UniformTailPreferenceTariffs v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCETARIFFS-001/v0.1.0/README.md) With preparation tariffs 2/5/1, clean worst-case regret drops at preparation budgets 3 and 8; budgets 4 through 7 buy no further improvement. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/ad145ca5b88108bc56c1e6cccb07c916879d735d/releases/RE-ATHOS-UNIFORMTAILPREFERENCETARIFFS-001/UniformTailPreferenceTariffs-v0.1.0.zip).

- [OrbitTieDiagnosticHybridFlags v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICHYBRIDFLAGS-001/v0.1.0/README.md) Under one wrong and one missing report, lowering only the second threshold from three to two restores all 76 stress orders instead of 72. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/6417e253b0851a7e03067263aaca29a5d4486078/releases/RE-SPACE-ORBITTIEDIAGNOSTICHYBRIDFLAGS-001/OrbitTieDiagnosticHybridFlags-v0.1.0.zip).

- [UniformTailPreferencePool v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCEPOOL-001/v0.1.0/README.md) Pooling preparation tariffs and reachable question charges puts the first clean improvement at 5 units and zero regret at 11; flat question charges move zero regret to 13. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/78cd66bb91b263086df6b9c40b5fbcbd2bb61582/releases/RE-ATHOS-UNIFORMTAILPREFERENCEPOOL-001/UniformTailPreferencePool-v0.1.0.zip).

- [OrbitTieDiagnosticFlagCalibration v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICFLAGCALIBRATION-001/v0.1.0/README.md) Exactly one of 135 four-reporter calibrations preserved all 76 informed orders under joint faults, matching the two qualifying six-reporter uniform configurations. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/093014f7f28beec8015c7eea37066501966a022e/releases/RE-SPACE-ORBITTIEDIAGNOSTICFLAGCALIBRATION-001/OrbitTieDiagnosticFlagCalibration-v0.1.0.zip).

- [UniformTailPreferenceExchange v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCEEXCHANGE-001/v0.1.0/README.md) At regret ceiling 1, the cheapest choice switches at exchange rate 3/2: prepare two cheap plans and ask, or prepare the standalone middle plan. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/b7edcb4811d6786efea6b2b700ae5f4c51300bca/releases/RE-ATHOS-UNIFORMTAILPREFERENCEEXCHANGE-001/UniformTailPreferenceExchange-v0.1.0.zip).

- [OrbitTieDiagnosticUniformFlagMinimum v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICUNIFORMFLAGMINIMUM-001/v0.1.0/README.md) For joint timing faults, shared threshold 2 needs exactly four flags; threshold 3 needs five; the remaining positive integer threshold classes cannot recover all 76 informed orders. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/d90b695ddec6179cfd91d540a2c8da7641bae5ec/releases/RE-SPACE-ORBITTIEDIAGNOSTICUNIFORMFLAGMINIMUM-001/OrbitTieDiagnosticUniformFlagMinimum-v0.1.0.zip).

- [UniformTailPreferenceRateHedge v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCERATEHEDGE-001/v0.1.0/README.md) Over question exchange rates 1–2, the two exact reserve-plan quotes mix equally to reduce worst expected cost regret from 1 to 1/2. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/1acadec8a250fe0568aa8b4a5008b1e4d7e097bb/releases/RE-ATHOS-UNIFORMTAILPREFERENCERATEHEDGE-001/UniformTailPreferenceRateHedge-v0.1.0.zip).

- [OrbitTieDiagnosticRecallTelemetry v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICRECALLTELEMETRY-001/v0.1.0/README.md) In the frozen stress workload, speeding diagnostic 4 raises viable orders from 40 to 48 at expiry six, while robust timing flags matter at expiry seven but not six. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/0cedf50bc33d2dcd5e504aabac9e64f6c11a25cd/releases/RE-SPACE-ORBITTIEDIAGNOSTICRECALLTELEMETRY-001/OrbitTieDiagnosticRecallTelemetry-v0.1.0.zip).

- [UniformTailPreferenceQuoteCoverage v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCEQUOTECOVERAGE-001/v0.1.0/README.md) With two competing quotes and unknown rate 1–2, exact worst-rate confidence of no excess cost is one-half; three distinct winning rate regions can reduce it to one-third. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/d312a42f8c812f809ff8c211d6a43f3e8686abcc/releases/RE-ATHOS-UNIFORMTAILPREFERENCEQUOTECOVERAGE-001/UniformTailPreferenceQuoteCoverage-v0.1.0.zip).

- [OrbitTieDiagnosticRecallCeiling v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICRECALLCEILING-001/v0.1.0/README.md) Perfect timing and instant recall cannot exceed 48 reference orders at expiry six; at expiry seven, speeding diagnostics 3 and 5 is the unique smallest blind substitute for reports. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/c26ab88c8c61dcf32ce270e7b48d00e333de4ca8/releases/RE-SPACE-ORBITTIEDIAGNOSTICRECALLCEILING-001/OrbitTieDiagnosticRecallCeiling-v0.1.0.zip).

- [UniformTailPreferenceQuoteTolerance v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCEQUOTETOLERANCE-001/v0.1.0/README.md) For the three-quote stress case, one-third confidence requires zero tolerance, but even a request for one-half requires tolerance one and then certainty is possible. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/a7928f00356192a81ed813b355737fc6b848679a/releases/RE-ATHOS-UNIFORMTAILPREFERENCEQUOTETOLERANCE-001/UniformTailPreferenceQuoteTolerance-v0.1.0.zip).

- [OrbitTieDiagnosticSelectiveGrace v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICSELECTIVEGRACE-001/v0.1.0/README.md) At age six, giving one tick of expiry grace only to diagnostic 2 raises feasible orders from 40 to 58; exactly five selected diagnostic identities recover all 76. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/106a189d8a55a928135ebae541d2010540a03bd4/releases/RE-SPACE-ORBITTIEDIAGNOSTICSELECTIVEGRACE-001/OrbitTieDiagnosticSelectiveGrace-v0.1.0.zip).

- [UniformTailPreferenceFiniteTickets v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCEFINITETICKETS-001/v0.1.0/README.md) When three quotes are needed, four equal tickets guarantee only 1/4 confidence while six guarantee 1/3; the 30% tolerance requirement changes from one to zero. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/a6675dba6d4298df4789f407090d79e838287a9f/releases/RE-ATHOS-UNIFORMTAILPREFERENCEFINITETICKETS-001/UniformTailPreferenceFiniteTickets-v0.1.0.zip).

- [OrbitTieDiagnosticCombinedGrace v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICCOMBINEDGRACE-001/v0.1.0/README.md) Joint selective grace and service upgrade retains 66 of 76 reference orders, versus 58 or 48 with either alone. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/113fbdd3bcb6fb3cdcdebaf02a99b5e3aeef4f55/releases/RE-SPACE-ORBITTIEDIAGNOSTICCOMBINEDGRACE-001/OrbitTieDiagnosticCombinedGrace-v0.1.0.zip).

- [UniformTailPreferenceStableTickets v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCESTABLETICKETS-001/v0.1.0/README.md) With three necessary quotes, 17 tickets miss 30% confidence, but every size from 18 onward passes; at confidence 1/3 only multiples of three qualify. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/b498a8df281dc6666892e65b350df207174e5e89/releases/RE-ATHOS-UNIFORMTAILPREFERENCESTABLETICKETS-001/UniformTailPreferenceStableTickets-v0.1.0.zip).

- [OrbitTieDiagnosticExpirySubstitution v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICEXPIRYSUBSTITUTION-001/v0.1.0/README.md) Two grace changes and the mixed grace/speed change retain the identical 66 orders at expiry six; at expiry five the blind mixed strategy strictly contains the grace-only set, 30 versus 24. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/a9ece2709abbb3bdfdb6a713996d13448167ab34/releases/RE-SPACE-ORBITTIEDIAGNOSTICEXPIRYSUBSTITUTION-001/OrbitTieDiagnosticExpirySubstitution-v0.1.0.zip).

- [UniformTailPreferenceTicketBand v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETBAND-001/v0.1.0/README.md) For three necessary quotes, endpoints 13 and 16 pass 30% but interior budget 14 fails at 2/7; the certified safe cover size is two. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/ed4301e2e49f59b7331aec5fcff6b0c64baa10a8/releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETBAND-001/UniformTailPreferenceTicketBand-v0.1.0.zip).

- [OrbitTieDiagnosticForwardShortening v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICFORWARDSHORTENING-001/v0.1.0/README.md) Shortening phase 3 leads ideal recall 76 versus 70, but shortening phase 4 leads the attainable robust policy 66 versus 60. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/ee8cf5f93b5ed7fb41c14084b95e701ac41f3ae2/releases/RE-SPACE-ORBITTIEDIAGNOSTICFORWARDSHORTENING-001/OrbitTieDiagnosticForwardShortening-v0.1.0.zip).

- [UniformTailPreferenceTicketStride v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETSTRIDE-001/v0.1.0/README.md) From budget 13, batches of three guarantee 4/13 confidence across all aligned sizes, whereas unrestricted 13–16 falls to 2/7. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/d8444294596be1c4e9b6e4706152db4922aad75d/releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETSTRIDE-001/UniformTailPreferenceTicketStride-v0.1.0.zip).

- [OrbitTieDiagnosticForwardPairs v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICFORWARDPAIRS-001/v0.1.0/README.md) One phase pair benefits from flags (66 to 70), but three other pairs already reach 72 with or without flags. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/2709341887fdef2c525c212287a41bcdcbe5b926/releases/RE-SPACE-ORBITTIEDIAGNOSTICFORWARDPAIRS-001/OrbitTieDiagnosticForwardPairs-v0.1.0.zip).

- [UniformTailPreferenceTicketAlignment v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETALIGNMENT-001/v0.1.0/README.md) With lower bound 14 and three quote regions, start at 15 under stride three; at 30%, stride one needs 18. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/c975caca1566f202752af6ff3473623d3f1ace8d/releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETALIGNMENT-001/UniformTailPreferenceTicketAlignment-v0.1.0.zip).

- [OrbitTieDiagnosticPhaseFactorial v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICPHASEFACTORIAL-001/v0.1.0/README.md) Recall duration reverses the phase 3 versus 4 ranking while the exact retained-order sets are invariant across three timing-information modes. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/4c87ad53950af0b8ea97509bf662c72c92c88e77/releases/RE-SPACE-ORBITTIEDIAGNOSTICPHASEFACTORIAL-001/OrbitTieDiagnosticPhaseFactorial-v0.1.0.zip).

- [UniformTailPreferenceTicketUncertainStart v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETUNCERTAINSTART-001/v0.1.0/README.md) At 30% with three quote regions, one extra launch ticket allows nominal start 15 but uncertainty of up to two extra requires 18. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/33fc7b6c69ea2445e34e474f87b5b079bc21cb1c/releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETUNCERTAINSTART-001/UniformTailPreferenceTicketUncertainStart-v0.1.0.zip).

- [OrbitTieDiagnosticPhaseSpeedPivot v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICPHASESPEEDPIVOT-001/v0.1.0/README.md) A single one-tick speedup on diagnostic 4 is sufficient to reverse the phase 3/4 ranking; none of the other single-speed interventions does. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/668086ce3176276f565fe2131133325ac3c0c87f/releases/RE-SPACE-ORBITTIEDIAGNOSTICPHASESPEEDPIVOT-001/OrbitTieDiagnosticPhaseSpeedPivot-v0.1.0.zip).

- [UniformTailPreferenceTicketVariableStride v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETVARIABLESTRIDE-001/v0.1.0/README.md) At confidence 30% with three quote regions, allowed batches 3 or 4 can start at 15; batches 2 or 3 require 16. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/a916e52e0c74b7bc6a1207a7894730371a9c2384/releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETVARIABLESTRIDE-001/UniformTailPreferenceTicketVariableStride-v0.1.0.zip).

- [OrbitTieDiagnosticPhaseFrontier v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICPHASEFRONTIER-001/v0.1.0/README.md) The new 70-order optimum and old 66-order optimum share only 64 orders; accelerating diagnostic 4 below one tick changes none of the six phase sets. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/a0bd50b6e03e3f69e588b470ba9b754d4adc6dac/releases/RE-SPACE-ORBITTIEDIAGNOSTICPHASEFRONTIER-001/OrbitTieDiagnosticPhaseFrontier-v0.1.0.zip).

- [UniformTailPreferenceTicketExceptionQuota v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETEXCEPTIONQUOTA-001/v0.1.0/README.md) At 30% confidence for three regions, a single exceptional one-ticket increase allows starting at 15; two exceptions require 18. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/e154d80970feaf04faa8281d595b89501cb147ca/releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETEXCEPTIONQUOTA-001/UniformTailPreferenceTicketExceptionQuota-v0.1.0.zip).

- [OrbitTieDiagnosticPhaseRetention v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICPHASERETENTION-001/v0.1.0/README.md) Under incumbent retention, the only nondominated choices keep all 66 with no gains or lose two old orders and gain six; a second shortening tick changes no set. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/b9f383442c62d0e3783fd51ea785990b096ef6ea/releases/RE-SPACE-ORBITTIEDIAGNOSTICPHASERETENTION-001/OrbitTieDiagnosticPhaseRetention-v0.1.0.zip).

- [UniformTailPreferenceTicketCooldown v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETCOOLDOWN-001/v0.1.0/README.md) One regular action between two exceptional ticket additions moves the earliest 30% starting budget from 18 to 15; exact one-third remains impossible. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/cd89a069504fc7491bb25addfc8d7c46fa3876b1/releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETCOOLDOWN-001/UniformTailPreferenceTicketCooldown-v0.1.0.zip).

- [OrbitTieDiagnosticPhasePairs v0.1.0](../releases/RE-ORBITTIEDIAGNOSTICPHASEPAIRS-001/v0.1.0/README.md) Three two-phase combinations keep every incumbent order and add six, resolving the one-phase retention tradeoff in the synthetic example. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/6bd6847b98a29559943618c3aa90192dd040376c/releases/RE-ORBITTIEDIAGNOSTICPHASEPAIRS-001/OrbitTieDiagnosticPhasePairs-v0.1.0.zip).

- [UniformTailPreferenceTicketCooldownVolume v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETCOOLDOWNVOLUME-001/v0.1.0/README.md) A four-slot rest between exceptions lowers the earliest certified 30% start from 15 to 12 compared with one regular event in a mixed-size fixture. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/db5f14b88fc47bcd0228ae3572b39a892d98d4b3/releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETCOOLDOWNVOLUME-001/UniformTailPreferenceTicketCooldownVolume-v0.1.0.zip).

- [OrbitTieDiagnosticPhasePairService v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICPHASEPAIRSERVICE-001/v0.1.0/README.md) All three qualified phase-pair order sets remain exactly unchanged at zero, one and the original two service ticks, so no speed upgrade is needed for their six additional orders. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/f48047c9d58e96bfbecdc0f54b71a63490288a6e/releases/RE-SPACE-ORBITTIEDIAGNOSTICPHASEPAIRSERVICE-001/OrbitTieDiagnosticPhasePairService-v0.1.0.zip).

- [UniformTailPreferenceTicketRestPlacement v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETRESTPLACEMENT-001/v0.1.0/README.md) The same four-unit safeguard permits a 12-unit starting budget when placed before the second exception, but requires 18 if placed before the third. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/3ece3b45011aad97ef302df507bea0a6e7be6006/releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETRESTPLACEMENT-001/UniformTailPreferenceTicketRestPlacement-v0.1.0.zip).

- [OrbitTieDiagnosticPhasePairSurvival v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICPHASEPAIRSURVIVAL-001/v0.1.0/README.md) When either one of two cuts can be delayed, three formerly tied plans guarantee 40, 54 and 40 preselected orders; none of six gains is guaranteed. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/26b0157f777ca7a3ec9e3a2ba233832a651095e2/releases/RE-SPACE-ORBITTIEDIAGNOSTICPHASEPAIRSURVIVAL-001/OrbitTieDiagnosticPhasePairSurvival-v0.1.0.zip).

- [UniformTailPreferenceTicketRestBudget v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETRESTBUDGET-001/v0.1.0/README.md) With four total units of inter-exception safeguard, placing all four between the first two exceptions uniquely reaches a 12-unit start; budgets one through three only reach 15. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/347856f9e8e8f5f053f10a3c29e38189ade7db71/releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETRESTBUDGET-001/UniformTailPreferenceTicketRestBudget-v0.1.0.zip).
- [OrbitTieDiagnosticPhasePairConfirmation v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICPHASEPAIRCONFIRMATION-001/v0.1.0/README.md) Asking whether one named phase cut is ready raises the best guaranteed menu from 54 to 60; asking whether both are ready gives no gain. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/34ad8a5df80bdb19533c9117cb6dba835cd75da9/releases/RE-SPACE-ORBITTIEDIAGNOSTICPHASEPAIRCONFIRMATION-001/OrbitTieDiagnosticPhasePairConfirmation-v0.1.0.zip).
- [UniformTailPreferenceTicketRestRounding v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETRESTROUNDING-001/v0.1.0/README.md) A fixed stride rounds each positive rest to a whole action; splitting four units across two intervals permits start 20, versus 24 when concentrated. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/3d960f497cd682b3d965613ceb15cd048ea8ab0a/releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETRESTROUNDING-001/UniformTailPreferenceTicketRestRounding-v0.1.0.zip).
- [OrbitTieDiagnosticPhasePairNoisyConfirmation v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICPHASEPAIRNOISYCONFIRMATION-001/v0.1.0/README.md) With one wrong answer, the best 60-order guarantee needs three named-cut readiness questions; two or fewer leave 54. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/29eb721e2a05812bd7f37d7e4ff0c3740894b81e/releases/RE-SPACE-ORBITTIEDIAGNOSTICPHASEPAIRNOISYCONFIRMATION-001/OrbitTieDiagnosticPhasePairNoisyConfirmation-v0.1.0.zip).
- [UniformTailPreferenceTicketFixedActionFrontload v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETFIXEDACTIONFRONTLOAD-001/v0.1.0/README.md) At fixed whole-action budget, frontloading shrinks reachable increments; the worked starting count is 12 instead of 15. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/dbbc2d5f4ad604eab933620ae4467a2430485fd1/releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETFIXEDACTIONFRONTLOAD-001/UniformTailPreferenceTicketFixedActionFrontload-v0.1.0.zip).
- [OrbitTieDiagnosticPhasePairErasedConfirmation v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICPHASEPAIRERASEDCONFIRMATION-001/v0.1.0/README.md) With one wrong and one visibly missing answer, four named readiness questions recover 60 viable choices; three guarantee only 54. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/848a62a39b6ede811abeeb43f25e506d29fc0a0a/releases/RE-SPACE-ORBITTIEDIAGNOSTICPHASEPAIRERASEDCONFIRMATION-001/OrbitTieDiagnosticPhasePairErasedConfirmation-v0.1.0.zip).
- [UniformTailPreferenceTicketPricedAction v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETPRICEDACTION-001/v0.1.0/README.md) With unequal action prices, a mixed placement permits start 16, while buying only early actions requires 24. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/9628231df0e533f861892536dea21a84cc42679d/releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETPRICEDACTION-001/UniformTailPreferenceTicketPricedAction-v0.1.0.zip).
- [OrbitTieDiagnosticPhasePairReportThreshold v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICPHASEPAIRREPORTTHRESHOLD-001/v0.1.0/README.md) The exact report length is 2f+e+1 for the full-information menu under f wrong answers and e visible omissions in the established three-pair fixture. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/912578ff7af5d7178ec47952865bce3bc432ffed/releases/RE-SPACE-ORBITTIEDIAGNOSTICPHASEPAIRREPORTTHRESHOLD-001/OrbitTieDiagnosticPhasePairReportThreshold-v0.1.0.zip).
- [UniformTailPreferenceTicketTariffInverse v0.1.0](../releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETTARIFFINVERSE-001/v0.1.0/README.md) Exact prefix quota pricing yields minimum costs 8, 5, 2, and 1 for starting counts 12, 16, 20, and 24 in the four-need example. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/de02d4d7163cb0afc44a7428b400e555c8feed78/releases/RE-ATHOS-UNIFORMTAILPREFERENCETICKETTARIFFINVERSE-001/UniformTailPreferenceTicketTariffInverse-v0.1.0.zip).
- [OrbitTieDiagnosticPhasePairEarlyStop v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICPHASEPAIREARLYSTOP-001/v0.1.0/README.md) Stop after f+1 matching answers, reducing the clean one-error test from four queries to two without changing the worst-case bound. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/6d1351e41a38d416cc2e9a1cc0fb0491d2520c39/releases/RE-SPACE-ORBITTIEDIAGNOSTICPHASEPAIREARLYSTOP-001/OrbitTieDiagnosticPhasePairEarlyStop-v0.1.0.zip).
- [OrbitTieDiagnosticDirectionalReadiness v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICDIRECTIONALREADINESS-001/v0.1.0/README.md) Directional fault limits give distinct stopping counts for ready and not ready, with an exact worst-case report length of a+b+e+1. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/2a32cfa4aff6bcd57c93bf41436ff7119c2dacd2/releases/RE-SPACE-ORBITTIEDIAGNOSTICDIRECTIONALREADINESS-001/OrbitTieDiagnosticDirectionalReadiness-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessOrientation v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSORIENTATION-001/v0.1.0/README.md) Exact directional ambiguity formula shows four repeated named questions withstand one omission where alternating names can be ambiguous even with none. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/1b5379010be34feea5428b042fd2d0873ede8abd/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSORIENTATION-001/OrbitTieDiagnosticReadinessOrientation-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessCapacity v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSCAPACITY-001/v0.1.0/README.md) Capacity limits move a four-question readiness certificate to six at caps 3+3, and make it infeasible at caps 3+2 in the example. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/cb9026dca0accedc32707e54e4e8e3d54227c4cf/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSCAPACITY-001/OrbitTieDiagnosticReadinessCapacity-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessCost v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSCOST-001/v0.1.0/README.md) Under unequal source prices, six readiness questions can cost 15 units while the shortest four-question plan costs 16. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/ca31e12f70d47ac60d923d48c7d36ef132f1f5a8/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSCOST-001/OrbitTieDiagnosticReadinessCost-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessCostCorners v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSCOSTCORNERS-001/v0.1.0/README.md) At most three candidate plans suffice to minimize two-source readiness cost exactly, with no scan over cap sizes. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/4574ed0050a05e3e75ebbbff6d5a424745c17d3d/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSCOSTCORNERS-001/OrbitTieDiagnosticReadinessCostCorners-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessPriceBreaks v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSPRICEBREAKS-001/v0.1.0/README.md) Exactly locates the price ratio where the shorter or longer readiness script becomes cheapest. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/58c333c804b24d5f13c609b562c254ae8417b4b5/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSPRICEBREAKS-001/OrbitTieDiagnosticReadinessPriceBreaks-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessPriceRegret v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSPRICEREGRET-001/v0.1.0/README.md) Under an uncertain input price, an interior readiness script minimizes worst-case regret and beats both priced candidate endpoints. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/f4b0010a8b40fb591a4be80ffe069bbdbca62ba0/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSPRICEREGRET-001/OrbitTieDiagnosticReadinessPriceRegret-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessMixedRegret v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSMIXEDREGRET-001/v0.1.0/README.md) Mixing fully certifying plans reduces worst expected price regret from 1.5 to 1 in the exact example. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/15572681f57fd5853062938bba37579f45cec77a/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSMIXEDREGRET-001/OrbitTieDiagnosticReadinessMixedRegret-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessCohortRegret v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSCOHORTREGRET-001/v0.1.0/README.md) Exactly rounds the chosen readiness mixture for a finite cohort; three or six cases reach the fractional regret bound without randomness. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/bfea6e54ccf5baaa943a1a995376516ad49ca3d9/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSCOHORTREGRET-001/OrbitTieDiagnosticReadinessCohortRegret-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessCohortFrontier v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSCOHORTFRONTIER-001/v0.1.0/README.md) Global finite-cohort optimization improves exact average worst regret from 2.25 to 2.125 relative to rounding the selected pair. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/ba3a58163d4ac923a1aac7de965869a0f376f881/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSCOHORTFRONTIER-001/OrbitTieDiagnosticReadinessCohortFrontier-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessCohortInterval v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSCOHORTINTERVAL-001/v0.1.0/README.md) Computes the exact entire-cohort regret by compressing mixed count combinations into integer intervals; 400-case fixture reaches 1.8. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/613727634b16cfd4952ab5417e6bbef2a76e9403/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSCOHORTINTERVAL-001/OrbitTieDiagnosticReadinessCohortInterval-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessCohortLinear v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSCOHORTLINEAR-001/v0.1.0/README.md) Uses translated intervals to solve whole-cohort readiness regret with linearly many type-count evaluations instead of a quadratic split scan. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/6b54f71ffc7eeb474b52a71342dffba6add74fd8/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSCOHORTLINEAR-001/OrbitTieDiagnosticReadinessCohortLinear-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessCohortSchedule v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSCOHORTSCHEDULE-001/v0.1.0/README.md) Turns exact cohort aggregates into direct-index individually certifying case schedules with checked prefix-balance bounds. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/2db4618cd73a1b8bdac0b5cdda5941e11f5a3732/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSCOHORTSCHEDULE-001/OrbitTieDiagnosticReadinessCohortSchedule-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessCohortPrefix v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSCOHORTPREFIX-001/v0.1.0/README.md) Computes exact aggregate counts and worst average price regret for any realized prefix or window without walking the cohort. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/b90d65f2eeb64c56c4df5dd7b1e5f487569de0b9/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSCOHORTPREFIX-001/OrbitTieDiagnosticReadinessCohortPrefix-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessCohortBudget v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSCOHORTBUDGET-001/v0.1.0/README.md) Finds the longest guaranteed and possible readiness prefixes under price uncertainty using exact budget crossing. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/bc7e55c7e52e8730e35a90595dbe57a07f3d1c35/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSCOHORTBUDGET-001/OrbitTieDiagnosticReadinessCohortBudget-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessCohortTriage v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSCOHORTTRIAGE-001/v0.1.0/README.md) Maximizes affordable equal-priority cases when reordering is allowed, using compact script multiplicities rather than expanding the cohort. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/488cb3a7536696268323cdff0e9777085c10922f/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSCOHORTTRIAGE-001/OrbitTieDiagnosticReadinessCohortTriage-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessPriorityTriage v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSPRIORITYTRIAGE-001/v0.1.0/README.md) Optimizes weighted readiness case selection under a guaranteed budget, rather than maximizing case count. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/596b80e7c0938e186dfa71939d3446caedd25f7f/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSPRIORITYTRIAGE-001/OrbitTieDiagnosticReadinessPriorityTriage-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessPriorityBudgetFrontier v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSPRIORITYBUDGETFRONTIER-001/v0.1.0/README.md) Computes an exact spend-to-priority curve for a certified cohort and returns the least budget needed for a requested priority. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/cf253305e4e30a4ec9fe3a1e9b90e2234dea3b88/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSPRIORITYBUDGETFRONTIER-001/OrbitTieDiagnosticReadinessPriorityBudgetFrontier-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessPriorityCoverage v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSPRIORITYCOVERAGE-001/v0.1.0/README.md) Adds exact minimum-case coverage to priority budgeting; the worked two-case priority-five target needs twelve instead of nine. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/3a72e59420f7d09eacd8e85b73be9a4ffcadbf85/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSPRIORITYCOVERAGE-001/OrbitTieDiagnosticReadinessPriorityCoverage-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessPriorityQuota v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSPRIORITYQUOTA-001/v0.1.0/README.md) Plans the least-cost certifying cohort subset under both aggregate targets and explicit per-script representation quotas. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/8fa898f47e5fdd060e62342b55c7eb3c432d9293/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSPRIORITYQUOTA-001/OrbitTieDiagnosticReadinessPriorityQuota-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessPriorityReserve v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSPRIORITYRESERVE-001/v0.1.0/README.md) Computes the least-cost readiness selection preserving coverage, priority and representation after bounded cancellation. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/f1b6de74bd831dd74e53b1f1b0b62e4271f27951/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSPRIORITYRESERVE-001/OrbitTieDiagnosticReadinessPriorityReserve-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessPriorityScenarios v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSPRIORITYSCENARIOS-001/v0.1.0/README.md) Optimizes readiness reserve separately over listed typed loss scenarios instead of forcing mutually exclusive losses to occur together. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/683972b722161a0c066df2fc5c26b9a8a54e6abb/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSPRIORITYSCENARIOS-001/OrbitTieDiagnosticReadinessPriorityScenarios-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessScenarioReduction v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSSCENARIOREDUCTION-001/v0.1.0/README.md) Reduces typed loss scenarios by exact dominance with an auditable cover map, preserving separate incomparable outages. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/eb523c29beae402fb67c85ce8c35af02f4503a9e/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSSCENARIOREDUCTION-001/OrbitTieDiagnosticReadinessScenarioReduction-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessScenarioCore v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSSCENARIOCORE-001/v0.1.0/README.md) Finds a deletion-irreducible scenario core preserving a fixed budget optimum while returning the full-scenario certified plan. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/5ce8741b27f663f7e3dc1555e92c6b1bbcae8ae8/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSSCENARIOCORE-001/OrbitTieDiagnosticReadinessScenarioCore-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessScenarioMinimum v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSSCENARIOMINIMUM-001/v0.1.0/README.md) Finds the smallest scenario subset preserving a fixed planning optimum, while retaining the original all-scenario plan. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/d7d42140add054836e3a417508856def28a82c0c/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSSCENARIOMINIMUM-001/OrbitTieDiagnosticReadinessScenarioMinimum-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessScenarioProfileCore v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSSCENARIOPROFILECORE-001/v0.1.0/README.md) Computes a smallest shared contingency summary preserving the exact budget outcomes of multiple distinct planning profiles. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/07fddee47af4162a409c710ff9de92b574186b56/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSSCENARIOPROFILECORE-001/OrbitTieDiagnosticReadinessScenarioProfileCore-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessScenarioBlockers v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSSCENARIOBLOCKERS-001/v0.1.0/README.md) Explains exact shared scenario cores as minimal blocking sets for every cheaper alternative plan. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/c2d9c32313d92d1deb124f7431443959ea1a257e/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSSCENARIOBLOCKERS-001/OrbitTieDiagnosticReadinessScenarioBlockers-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessScenarioCover v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSSCENARIOCOVER-001/v0.1.0/README.md) Finds the exact minimum blocker-cover scenario subset using forced singletons and a disjoint-blocker lower bound. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/54eb61c68499f3eb3fcc1adbe870b200d6525e08/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSSCENARIOCOVER-001/OrbitTieDiagnosticReadinessScenarioCover-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessScenarioReviewCost v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSSCENARIOREVIEWCOST-001/v0.1.0/README.md) Minimizes explicit readiness scenario review effort rather than the number of scenarios, with exact integer effort and deterministic ties. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/0666e9faa0849c991b152c722e0f382a15c2e1b3/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSSCENARIOREVIEWCOST-001/OrbitTieDiagnosticReadinessScenarioReviewCost-v0.1.0.zip).
- [OrbitTieDiagnosticReadinessScenarioReviewFrontier v0.1.0](../releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSSCENARIOREVIEWFRONTIER-001/v0.1.0/README.md) Exact count-versus-effort readiness review frontier by independent blocker groups and nondominated table combination. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/257fdbf0b57b3c3be1593a0c22a072eef5ef88f8/releases/RE-SPACE-ORBITTIEDIAGNOSTICREADINESSSCENARIOREVIEWFRONTIER-001/OrbitTieDiagnosticReadinessScenarioReviewFrontier-v0.1.0.zip).

- [ATHOS QuotaLoom Classroom Lab v0.2.0](../releases/RE-ATHOS-RESEARCH-03-QUOTALOOM/v0.2.0/README.md) expands historical ATHOS tranche 03 with a bounded exact classroom integer apportionment workflow, ties and consecutive-total rounding comparisons. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/3a2484906af9d35413dff83b005a58fedbb995ed/releases/RE-ATHOS-RESEARCH-03-QUOTALOOM/ATHOS-QuotaLoom-Classroom-Lab-v0.2.0.zip). Supporting educational research only.

- [ATHOS RankAudit Concordance Workshop v0.2.0](../releases/RE-ATHOS-RESEARCH-03-RANKAUDIT/v0.2.0/README.md) extends historical ATHOS tranche 03 with a bounded classroom paired rank comparison, exact tie-adjusted Spearman and Kendall terms, and replayable multi-case evidence. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/be879778856408f7e95fc1f9eea72812c3d2ffab/releases/RE-ATHOS-RESEARCH-03-RANKAUDIT/ATHOS-RankAudit-Concordance-Workshop-v0.2.0.zip). Supporting abstract educational research only; no assessment of people.

- [ATHOS BoundCheck Interval Workshop v0.2.0](../releases/RE-ATHOS-RESEARCH-04-BOUNDCHECK/v0.2.0/README.md) extends historical ATHOS tranche 04 with a bounded abstract classroom interval arithmetic workflow, full-box midpoint partition enclosure and separately finite sample evidence. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/2bc3987340aa5db65984a2944c3e0b2a4305cfd1/releases/RE-ATHOS-RESEARCH-04-BOUNDCHECK/ATHOS-BoundCheck-Interval-Workshop-v0.2.0.zip). Supporting educational mathematics only, not continuous extrema inference or physical control.

- [EclipseBuffer Classroom Cycle Workbook v0.2.0](../releases/RE-SPACE-STORAGE-001/v0.2.0/README.md) is a separate conceptual-lineage standalone finite symbolic arithmetic educational workbook. It compares explicitly supplied toy token credits and debits, prefix flags and return-to-start, without an optimizer or physical inputs. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/ad47e3240baa582327d421ee84361f32276328b8/releases/RE-SPACE-STORAGE-001/EclipseBuffer-Classroom-Cycle-Workbook-v0.2.0.zip). It does not constitute new orbital hardware or flight qualification.

- [SwitchDraft Text Studio v0.3.0](../releases/RE-ACCESS-001/v0.3.0/README.md) expands the explicit keyboard-only assistive drafting workflow to multiline text editing and reproducible approved export. Two-switch multiline text composition with cursor navigation, anchor selection, replace/delete, undo/redo, digest-pinned draft recovery and explicit UTF-8 export. Nine native tests, 14,400 cross-runtime event comparisons, browser-script fixture and independent Unicode/tab CLI restore/review. Graphical browser and physical assistive hardware not qualified.

- [MeasurePath Studio v0.1.0](../releases/RE-QUANTUM-MEASUREPATH-001/v0.1.0/README.md) extends StateRelay and PauliShot into an offline classroom projective-measurement order and conditional-state exercise. Exact classroom one- and two-qubit sequential projective measurement records, conditioned and nonselective density matrices and an ordered comparison. Eight native tests, 1,536 packaged outcome references and 216 additional independent rational branch references passed. Offline ideal mathematical educational model only.

- [ATHOS PolyAlgebra Studio v0.1.0](../releases/RE-ATHOS-RESEARCH-001-POLYALGEBRA/v0.1.0/README.md) extends the classroom CurveSplit lineage to exact polynomial algebra and partition integrals. Exact abstract classroom rational Bernstein polynomial equality, degree elevation, sum, difference, product and additive partition integrals with deterministic replay. Four native tests, 4,200 packaged partition samples and 576 independent exact local sample comparisons passed. Dimensionless educational math only.

- [ReadingChoice Studio v0.1.0](../releases/RE-ACCESS-READINGCHOICE-001/v0.1.0/README.md) extends explicit-input accessibility from composition to read-only fictional lesson choices. Offline two-switch fictional classroom reading and response workflow: read-only passages, editable selections, review, explicit approval, and digest-pinned draft recovery. Four native tests, 512 reachable states, 896 independent transitions, and additional real CLI save/resume/approval verified.

- [TableTrail Studio v0.1.0](../releases/RE-ACCESS-TABLETRAIL-001/v0.1.0/README.md) extends explicit-input accessibility to local table exploration. Offline two-switch fictional table navigation and marking with exact same-unit comparisons, visible review, explicit approval, and digest-pinned replay. Five native tests, 3,120 reachable states, 5,200 independent transitions, 72 packaged and 10 additional pair comparisons passed.

- [ATHOS InterpProof Studio v0.1.0](../releases/RE-ATHOS-RESEARCH-001-INTERPPROOF/v0.1.0/README.md) extends the abstract classroom matrix and polynomial lineage into exact interpolation checks. Exact abstract classroom rational polynomial interpolation identity, additional-node comparison and leave-one-out reconstruction with independent matrix equality and direct Lagrange reference. Five native tests, 150 packaged rational cases, 900 interpolation and 600 leave-one-out comparisons, 24 separate exact CLI comparisons.

- [Chronology Studio v0.1.0](../releases/RE-ARCHIVE-CHRONOLOGY-001/v0.1.0/README.md) extends the fictional archive education and metadata track into pairwise unknown-date exercises. Fictional booklet collection calendar-precision classroom worksheet: year/month/day bounds, possible and required pairwise relations, concrete date witnesses, explicit editorial statements and conservative reading layers. Five native tests, 256 ordered pairs, 1,646,089 packaged literal assignments and 36,609 additional independent assignments passed.

- [ATHOS Ferrers Studio v0.1.0](../releases/RE-ATHOS-RESEARCH-001-FERRERS/v0.1.0/README.md) extends the abstract partition research programme into shape conjugation and diagonal hooks. Abstract integer partition shape classroom worksheet: exact Ferrers diagrams, conjugation, Durfee square distribution and diagonal-hook bijection. Five integrated and three original native tests; 65,536 ordered compositions, 915 partitions, 68 rectangular lessons and 720 independent partition records.

- [SeasonPattern Studio v0.1.0](../releases/RE-ENSO-SEASONPATTERN-001/v0.1.0/README.md) extends the archived climate education programme into fictional rule-sensitivity lessons. Fictional classroom decimal sequence episode-rule sensitivity: threshold and minimum-length comparisons, exact included positions, maximal runs and boundary flags, reference/alternative position changes. Eleven integrated/original tests; 6,561 rule comparisons, 39,366 membership cells and 371 additional independent checks.

- [ToneGrid Studio v0.1.0](../releases/RE-ARCHIVE-TONEGRID-001/v0.1.0/README.md) Invented numeric-grid classroom comparison: frequency versus arrangement equality, changed cells, row/column and adjacent-difference sums. Eight native tests, 256 binary pairs, 180 additional depth/dimension cases and 38 independent coordinate cells. No actual image or recognition.

- [ATHOS ZigzagEnds Studio v0.1.0](../releases/RE-ATHOS-RESEARCH-001-ZIGZAGENDS/v0.1.0/README.md) Pure abstract alternating-permutation endpoint-conditioned matrix and lexicographic lesson, exact counts and conditional retrieval. Eight native tests, 408 endpoint cells, 3,486 conditional arrangements and 162 additional independent size-nine cells.

- [BookletForge Studio v0.1.0](../releases/RE-ARCHIVE-BOOKLETFORGE-001/v0.1.0/README.md) extends media/publication education from reading to text-only local authoring. Offline fictional classroom text-only EPUB authoring with explicit chapter order, actual EPUB3 zip container, escaped chapter XHTML, table of contents and spine, exact source-pinned verification. Five native tests, 24 chapter order permutations and 96 parsed text comparisons; six additional independent builds and 18 parsed chapter comparisons.

- [LegendPrint Studio v0.1.0](../releases/RE-ACCESS-LEGENDPRINT-001/v0.1.0/README.md) extends educational artifact authoring with fictional color-independent category legends. Offline fictional classroom printable semantic HTML category legends with independent letter and text labels, contrast-measured black/white swatch ink, literal-text protection, print fallback and deterministic packet verification. Five native tests, 648 independent Decimal contrast measurements, 18 additional contrast references and six parsed cards.

- [EnsembleLens Studio v0.1.0](../releases/RE-QUANTUM-ENSEMBLELENS-001/v0.1.0/README.md) Pure abstract one-qubit classroom ensemble comparison, exact density/purity/axis probabilities and named component weights versus state equality. Five native tests, 1,540 paired ensemble cases, 9,240 probability comparisons, 15 additional exact pair checks.

- [ATHOS BlockProfile Studio v0.1.0](../releases/RE-ATHOS-RESEARCH-001-BLOCKPROFILE/v0.1.0/README.md) Pure labeled tile grouping profile counts and profile-local lexicographic witness retrieval classroom exercise. Eight native tests, 511 allowed-size subsets, 228,292 grouped memberships and 168 additional independent witness requests.


- [TextTable Studio v0.1.0](../releases/RE-ARCHIVE-TEXTTABLE-001/v0.1.0/README.md) Fictional classroom text-table authoring and verified UTF-8 CSV export, preserving literal permitted content, line endings, quotes and leading zeros. Nine integrated/original native tests, 1,000 reference cases and independent CLI verification; compatibility-prefix rejection and deterministic archive checks passed. No spreadsheet execution or real records.


- [OutlineCraft Studio v0.1.0](../releases/RE-A11Y-OUTLINECRAFT-001/v0.1.0/README.md) Fictional classroom lesson authoring with explicit heading repair, static before/after HTML, corrected nested TOC and preserved literal title/paragraph text. Actual original OutlineProof structural audit; twelve native tests, 14 hierarchy references and independent actual nine-section HTML replay with 20 local links and nine ancestor checks. No real documents, external sites, browser/AT or WCAG conformance claim.


- [ATHOS CircleChord Studio v0.1.0](../releases/RE-ATHOS-RESEARCH-001-CIRCLECHORD/v0.1.0/README.md) Exact abstract classroom circle-chord geometry: midpoint, squared distances, perpendicularity, diameter and equal-length worksheet, deterministic CLI replay. Four integrated and three original tests; 1,575 exact chord results, 2,430 original triples, 180 separate rational chord witnesses. Pure dimensionless classroom mathematics only.


- [ExhibitBag Studio v0.1.0](../releases/RE-ARCHIVE-EXHIBITBAG-001/v0.1.0/README.md) Fictional archival authoring with a bounded BagIt text archive and exact trusted-source replay restoration of declared exhibits. Eight original/integrated tests, 216 independent fictional collections, separate exact Unicode restoration and altered-inventory rejection, deterministic package. No arbitrary extraction or real records.


- [ATHOS PartitionTiles Studio v0.1.0](../releases/RE-ATHOS-RESEARCH-001-PARTITIONTILES/v0.1.0/README.md) Fictional dimensionless classroom comparison of authored partitions over the same numerical tiles, exact within/between contributions and invariant total and mean. Five integrated and two original synthetic tests; 1,134 rational partition cases, 150 independent examples, shared output bound and prior 1.9 MB replay regression verified. No physical, real group, optimization or inference claim.


- [BookCode Studio v0.1.0](../releases/RE-ARCHIVE-BOOKCODE-001/v0.1.0/README.md) Fictional masked placeholder digit teaching, exact checksum replacement tuples, separate worksheet and answer-key outputs with replay. Five integrated and four original tests; 275 weighted references and 1,722 independent assignments. No actual registry, lookup or completed/catalogued identifiers.


- [ATHOS MedianTrace Studio v0.1.0](../releases/RE-ATHOS-RESEARCH-001-MEDIANTRACE/v0.1.0/README.md) Pure dimensionless classroom weighted number-line examples for absolute-deviation function values, one-sided slopes, linear portions and declared probes. Four integrated and three original native tests; 702 exact cases, 5,616 probe witnesses and 240 independent rational cases with 3,240 further probes. No applied optimization, physical, target or system claim.


- [ATHOS FractionNeighbors Studio v0.1.0](../releases/RE-ATHOS-RESEARCH-001-FRACTIONNEIGHBORS/v0.1.0/README.md) Elementary bounded classroom fraction sequence and neighboring mediant worksheet (orders 1–40) with separate answer packet and exact replay. Four integrated plus three original tests, 40 independent literal consecutive sequences and 6,979 gap witnesses. Pure ordinary classroom arithmetic, no cryptographic, physical or operational application.


- [CueFolio Studio v0.1.0](../releases/RE-ACCESS-CUEFOLIO-001/v0.1.0/README.md) Fictional text-only classroom caption rehearsal, authored word list and explicit before/after hypothetical timing/layout, original and revised VTT text and resolved/remaining/new findings. Five integrated and eleven original tests, 432 reference layouts and separate 160 fictional multi-cue cases. No recordings, media, actual transcript or audio generation.

- [ATHOS RatioOrder Studio v0.1.0](../releases/RE-ATHOS-RESEARCH-001-RATIOORDER/v0.1.0/README.md) Elementary abstract ordered rational quartet and equal-ratio grouping worksheet with 24 orders, six generic values and separate answer key. Five integrated plus three original tests, 3,024 builder and 840 separate direct rational comparisons, manifest path regression and exact rebuild. No applied geometry, cryptography or actual records.

- [ClockCards Studio v0.1.0](../releases/RE-ARCHIVE-CLOCKCARDS-001/v0.1.0/README.md) Invented January 2000 classroom offset notation matching, exact UTC equivalence groups and signed rational differences, separate learner worksheet and answer key. Five integrated plus four original tests, 144 builder and 120 independent arithmetic comparisons, exact rebuild. No actual logs, tracking or event attribution.

- [GrayStep Studio v0.1.0](../releases/RE-ARCHIVE-GRAYSTEP-001/v0.1.0/README.md) Invented small classroom numerical grids, exact floor and half-up rational rounding at explicit target maxima, worksheet and answer key, synthetic PGM data with exact replay. Five integrated and three original tests, 9,200 builder reference comparisons and 72 separate arithmetic/byte witnesses. No real images, recognition or models.

- [ATHOS PolynomialNorms Studio v0.1.0](../releases/RE-ATHOS-RESEARCH-001-POLYNOMIALNORMS/v0.1.0/README.md) Invented abstract rational polynomial basis expansion with exact squared-integral contribution identity, Gram matrix, separate classroom worksheet and answer key. Five integrated and three original tests, 108 builder references plus 81 independent degree-six rational cases. No fitting, truncation, physical interpretation, applied optimization or actual data.

- [HeaderCards Studio v0.1.0](../releases/RE-A11Y-HEADERCARDS-001/v0.1.0/README.md) Fictional classroom before-and-after static rectangular-table worksheet with explicit row/column header relationships, original native structural findings and valid-but-unexpected header associations, separate answer report. Five integrated plus seven original tests, 248 builder and 648 independent parsed-cell relationships. No actual records, arbitrary markup, browser/assistive-technology certification or network.

- [ATHOS SumTiles Studio v0.1.0](../releases/RE-ATHOS-RESEARCH-001-SUMTILES/v0.1.0/README.md) Abstract classroom enumeration of labeled tile tuples and grouping by signed integer sum, exact fractional counts and arithmetic worksheets with separate answer key. Five integrated and four original tests, 162 builder nested references and 648 independent tuple witnesses over 27 invented examples. No random selection, wagering, real data, physical or applied optimization.

- [NormalizationCards Studio v0.1.0](../releases/RE-ARCHIVE-NORMALIZATIONCARDS-001/v0.1.0/README.md) Fictional classroom Unicode canonical composition and text-card code point, byte-count and all-pair classification worksheets with separate answers. Five integrated and six original tests, 55 builder and 105 independent pair witnesses. NFC teaching only; no identity comparison, spoofing, actual path actions or real data.

- [ATHOS RootCards Studio v0.1.0](../releases/RE-ATHOS-RESEARCH-001-ROOTCARDS/v0.1.0/README.md) Abstract classroom declared rational factor multiplicity and interval classification, exact polynomial multiplication and separate worksheet/answer key. Five integrated and three original tests, 630 builder intervals and 192 separate exact interval plus 192 evaluation witnesses. No unknown root search, applied engineering, optimization, cryptography or actual data.

- [PercentileCards Studio v0.1.0](../releases/RE-QUANT-PERCENTILECARDS-001/v0.1.0/README.md) Fictional classroom signed/tied numerical lists, exact fractional rank and interpolation steps across three methods, separate literal worksheet and answer. Five integrated and six original tests, 2,520 builder method witnesses and 3,240 separate exact comparisons; no real data, selection, financial or applied optimization.

- [ATHOS PartLength Studio v0.1.0](../releases/RE-ATHOS-RESEARCH-001-PARTLENGTH/v0.1.0/README.md) Abstract unordered classroom summand count by length in repeated and distinct modes, independent exact finite multiplicity profiles, separate plain worksheet and key. Five integrated and three original tests, 228 builder and 210 separate exact profiles. No cryptography, applied optimization, real or physical data or operations.

- [RowBoundary Cards Studio v0.1.0](../releases/RE-ARCHIVE-ROWBOUNDARYCARDS-001/v0.1.0/README.md) Invented classroom quoted row encodings and logical-record versus physical-line boundary comparisons, inert JSON-string depiction and plain-text worksheet and answer. Five integrated and three original tests, 256 builder formatting/512 span witnesses and 80 separate manual comparisons. Literal escape notation corrected and replayed. No executable CSV export, actual records or network.

- [ATHOS TriangleArea Cards v0.1.0](../releases/RE-ATHOS-RESEARCH-001-TRIANGLEAREA/v0.1.0/README.md) Abstract fictional rational classroom vertices and points, exact orientation, signed subarea identity, fractions and absolute area distinction, separate literal worksheet/key and source-bound replay. Five native tests, 918 builder exact cases and 24 independent signed-part/fraction comparisons on four points. Pure two-function upstream arithmetic and rights preserved; no real geometry, applied engineering, optimization or network.

- [WeekBoundary Cards Studio v0.1.0](../releases/RE-ARCHIVE-WEEKBOUNDARY-001/v0.1.0/README.md) Invented classroom ISO week-year boundaries, 52/53-week counts, bidirectional date rows and separate literal worksheet/key. Five native tests, 5,600 builder date labels and independent 2,800 additional boundary dates, 200 year counts and 400 endpoints; exact pure source fragments and original rights. No actual scheduling, records or network.

- [ATHOS TreeSubset Cards v0.1.0](../releases/RE-ATHOS-RESEARCH-001-TREESUBSET/v0.1.0/README.md) Abstract invented classroom subsets over two to five numbered vertices, unweighted edge enumeration, symbolic component counts and exact cofactor count reconciliation, separate worksheet/key. Five native tests, 1,098 builder rosters and 13,607 subset witnesses, plus 70 independently checked subsets via 2,240 label assignments. Pure determinant fragment and original rights; no weighted routing, real network or operational optimization.

- [WeightStatus Cards Studio v0.1.0](../releases/RE-LEARN-WEIGHTSTATUS-001/v0.1.0/README.md) Invented classroom group number cards, exact weighted rational contributions, blank-omitted versus blank-as-zero treatment and renormalized active denominator, separate literal worksheet and key. Five native tests, 384 builder convention cases, 5,760 grouped field witnesses and 1,536 separate weighted rational cases. Exact pure source fragments and original rights; no actual student/grade records, target solver, inference, optimization or network.

- [ATHOS BandEquation Cards v0.1.0](../releases/RE-ATHOS-RESEARCH-001-BANDEQUATION/v0.1.0/README.md) Invented elementary 2–6 row rational substitution cards with authored candidate values, three signed products, exact row sum, difference and equality, separate literal worksheet/key. Four native tests, 1,440 builder dense arithmetic witnesses and 12 independent signed row comparisons; exact pure residual expression and original rights. No solver, inverse, optimization, ranking, applied equations or network.

- [CenterShift Cards Studio v0.1.0](../releases/RE-NUMSTAB-CENTERSHIFT-001/v0.1.0/README.md) Invented rational classroom affine transformation lists: means, centered deviations, sum of squares and sample variance before and after stated scale/shift, including negative and zero scale; separate literal worksheet and key. Five native tests, 1,125 builder combinations/2,250 independently computed references and 972 separate statistics comparisons. Exact pure center/variance arithmetic and original rights; no actual measurements, fitting, optimization or network.

- [ATHOS MomentCards Studio v0.1.0](../releases/RE-ATHOS-RESEARCH-02-MOMENTCARDS/v0.1.0/README.md) Invented complete two-row classroom number cards, 2–8 positions, exact per-position multiplication by 1, i and i², signed sums and differences, separate literal worksheet/key. Four native tests, 6,561 builder arithmetic comparisons and 135 separate product/delta assertions. Exact isolated pure controls expression, original rights; no missing-number reconstruction, actual data validation or security process, applied use or network.

- [FrameFraction Cards Studio v0.1.0](../releases/RE-ARCHIVE-FRAMEFRACTION-001/v0.1.0/README.md) Invented token grouping and remainder, exact rational complete-group interval at a declared abstract unit rate, zero and incomplete cases; separate literal worksheet and key. Five native tests, 1,640 builder repeated-subtraction/repeated-sum references and 1,968 independent grouping/rational witnesses. Exact pure two-line formula and original rights; no audio/media, playback, signal, hardware, actual duration, parser/data or network.

- [ATHOS ColorCount Cards v0.1.0](../releases/RE-ATHOS-RESEARCH-001-COLORCOUNT/v0.1.0/README.md) Invented classroom at most twelve labeled color cards, three-color feasible subset compositions, exact binomial counts and grouped count reconciliation, separate literal worksheet/key. Four native tests, 874 builder cases and 29,790 literal subset witnesses, 31 separate labeled witnesses and nine composition rows. Exact isolated three arithmetic assignments and original rights; no random draw, probabilities, selection recommendations, data, optimization or network.

- [TagShape Cards Studio v0.1.0](../releases/RE-LANGTAG-TAGSHAPE-001/v0.1.0/README.md) Fictional tag-shape classroom notation with lexical roles and casing, duplicate and private-prefix examples, and separate literal worksheets and keys. Five native tests, 120 builder lexical comparisons and 114 independent shape/casing witnesses. Exact isolated lexical fragments and original rights; no actual language, registry validity, translation, production metadata or network.

- [ATHOS BeadRun Cards v0.1.0](../releases/RE-ATHOS-RESEARCH-001-BEADRUN/v0.1.0/README.md) Fictional authored 1–12 R/B bead rows, consecutive run endpoints and lengths, per-color maxima and counts, and signed count differences. Separate literal worksheet/key. Five native tests, 8,190 individual and 256 paired builder references, plus 512 independent paired references. Exact pure increment and maximum fragments, original rights; no probability, actual trials, optimization, real records or network.

- [ShareCards Studio v0.1.0](../releases/RE-FRACTION-SHARECARDS-001/v0.1.0/README.md) Fictional count-card rows with exact part-to-whole fractions and signed differences, cross-products and separate equal-total, equal-count and equal-proportion flags; literal worksheet/key. Four native tests, 3,969 builder paired rows and 11,907 position references, plus 764 independent paired rows and 3,056 position witnesses. Exact pure rational share expression and original rights; no physical/chemical program, applied allocation, optimization, actual records or network.

- [ATHOS DeltaBalance Cards v0.1.0](../releases/RE-ATHOS-RESEARCH-04-DELTABALANCE/v0.1.0/README.md) Fictional signed 1–8 number-row cards, per-position subtraction and sign, positive and negative magnitude sums, signed and absolute total, exact mean, zero total versus unchanged; separate literal worksheet/key. Four native tests, 15,625 builder comparisons and 46,875 positions, 1,875 independent signed row comparisons. Exact elementary integer fragments and original rights; no statistical inference, randomization, real records, model, optimization or operational use.

- [DecimalView Cards Studio v0.1.0](../releases/RE-SURVEY-DECIMALVIEW-001/v0.1.0/README.md) Invented rational fraction pairs with 2/4/12 decimal-place ties-to-even displays, signed rounding differences, exact versus displayed numerical and literal equality, tiny values and signed zero cases; separate worksheet/key. Five native tests, 1,836 builder exact references and 984 independent high-precision rounding witnesses. Exact pure display helper and original rights; no surveying units/constants, actual data, finance, optimization or network.

- [ATHOS MeanStrip Cards v0.1.0](../releases/RE-ATHOS-RESEARCH-04-MEANSTRIP/v0.1.0/README.md) Fictional paper number cards with authored repeat counts, two signed numbers, exact pair mean, repeated sum and expanded roster mean; separate literal worksheet and key. Four native tests, 5,625 builder expanded references and 2,025 independent signed repeated-card cases. Exact two-line arithmetic fragment and original rights; no physical sampling, geometry, integration, optimization, actual records or network.

- [LetterPair Cards Studio v0.1.0](../releases/RE-EDIT-LETTERPAIR-001/v0.1.0/README.md) Fictional equal-length A/B/C paper strips, matching and unequal positions, exact matching fractions, count-versus-identity distinction, ordered nine-cell pair table; separate literal worksheet and key. Four native tests, 7,380 builder strip references and 66,420 table-cell comparisons, 2,187 independent strip pairs. Exact original pure conditional and rights; no edit optimization, real text or records, identification, model or network.

- [ATHOS TripleCards Studio v0.1.0](../releases/RE-ATHOS-RESEARCH-03-TRIPLECARDS/v0.1.0/README.md) Fictional signed three-slot integer cards ±9, sum and difference, reversal, zero slots and equality flags, separate literal worksheet and key. Four native tests, 15,625 builder triple pairs and 46,875 position witnesses, 625 independent signed triple pairs. Exact pure tuple arithmetic expression and original rights; no parser, dimensions, units, physical or operational formulas, actual records, optimization or network.

- [FourFill Cards Studio v0.1.0](../releases/RE-LAYOUT-FOURFILL-001/v0.1.0/README.md) Fictional four-slot token cards, authored integer counts 0–32, group and empty-slot counts, equality versus equal group count, separate versus summed counts, explicit zero and no-last-group cases. Four native tests, 1,089 builder count pairs/3,267 direct references and 1,089 independent explicit slot comparisons. Exact pure original arithmetic expression and rights; no physical layout, packing search, optimization, printing, document processing, actual records or network.

- [ATHOS GapRatio Cards v0.1.0](../releases/RE-ATHOS-RESEARCH-04-GAPRATIO/v0.1.0/README.md) Fictional signed target and two paper number cards ±12, exact subtraction, magnitudes, right-to-left quotient, zero denominator and zero numerator distinction and equal gap versus equal value, separate literal worksheets and keys. Four native tests, 15,625 builder triples and 2,197 independent exact rational references covering all zero cases. Exact original pure quotient assignment and rights; no actual data, refinement, error control, model, optimization or network.

- [FieldCards Classroom Studio v0.1.0](../releases/RE-CITE-FIELDCARDS-001/v0.1.0/README.md) Fictional fixed six-word label vocabulary, three authored fields, exact same/different/unfilled status and totals, raw preservation, case, whitespace and composed/decomposed acute accent. Separate literal worksheet/key. Four native tests, 175,616 builder combinations and 5,184 independent label pairs. Exact original pure normalization function and rights; no actual citation, registry, identity, audit, records or network.

- [ATHOS CommonFactor Cards v0.1.0](../releases/RE-ATHOS-RESEARCH-05-COMMONFACTOR/v0.1.0/README.md) Fictional signed integer pairs ±24, elementary common divisors and greatest common divisor where defined, both-zero and one-zero cases, reduced signed pair and literal worksheet/key. Four native tests, 2,401 builder signed integer pairs and 2,401 independent multiplication-factor references. Exact original pure arithmetic expression and rights; no geometric/physical/lattice calculation, cryptography, model, operations or real data.

- [GlyphRows Cards Studio v0.1.0](../releases/RE-ACCESS-GLYPHROWS-001/v0.1.0/README.md) Fictional fixed symbol rows, codepoint and UTF-8 byte counts, exact totals/maxima and all ties, no-row versus empty-row distinction, original raw strings retained; separate literal worksheet/key. Four native tests, 4,096 builder four-row comparisons/16,384 individual witnesses, 7,300 independent Unicode count references. Exact original pure max-length assignment and rights; no glyph rendering/recognition, actual caption/audio/media, timing, actual text or data.

- [ATHOS SignedDivide Cards v0.1.0](../releases/RE-ATHOS-RESEARCH-05-SIGNEDDIVIDE/v0.1.0/README.md) Fictional signed numerators ±48 and positive denominators 1–12; floor and toward-zero whole values, nonnegative versus signed remainders, exact rational reconstruction and equality flags, separate literal worksheet/key. Four native tests and 1,164 independent repeated-subtraction references. Exact original pure arithmetic and preserved rights; no actual data, models or operational use.

- [LevelJump Cards Studio v0.1.0](../releases/RE-A11Y-LEVELJUMP-001/v0.1.0/README.md) Fictional ordered paper numbers 1–6, up-one/up-jump/same/down, literal omitted integers on upward jumps, omitted occurrence versus distinct count, net change and singleton, with separate literal worksheet/key. Four native tests, 7,776 builder sequence references and 3,888 independent step-classification witnesses. Exact original pure comparison and rights; no actual headings, documents, HTML, sequence repair, optimization, accessibility claim or actual data.

- [ATHOS SquareSplit Cards v0.1.0](../releases/RE-ATHOS-VARPART-SQUARESPLIT-001/v0.1.0/README.md) Fictional two signed paper-number rows with exact local squared gaps, row-size-weighted squared mean offsets and direct total, equality and zero flags, separate literal worksheet/key. Four native tests, 24,025 builder algebra references and 3,125 independent asymmetric pairwise references. Exact original pure arithmetic and preserved rights; no actual data, statistical inference, model, optimization or physical application.

- [RoundBand Cards Studio v0.1.0](../releases/RE-DATE-ROUNDBAND-001/v0.1.0/README.md) Invented signed integer millionths, fixed three-decimal floor/ceiling/half-even display, exact rational endpoint gaps and grid/halfway flags, canonical zero including negative ties; separate literal worksheet/key. Four native tests, 20,005 builder grid references and 6,318 independent fractional-grid witnesses. Exact original pure decimal display helper and preserved rights; no real dating, physical formula, actual data, uncertainty estimation or model.

- [ATHOS ScaleSubtract Cards v0.1.0](../releases/RE-ATHOS-BASIS-SCALESUBTRACT-001/v0.1.0/README.md) Fictional equal paper-number rows and authored multipliers, signed products and subtractions, add-back reconstruction, total identity, unchanged versus zero slots; separate literal worksheet/key. Four native tests, 109,375 builder arithmetic cases and 3,500 independent signed-row references. Exact original pure arithmetic assignment and preserved rights; no basis construction, solver, fitting, model, optimization or actual data.

- [FractionBlend Cards Studio v0.1.0](../releases/RE-LEARN-FRACTIONBLEND-001/v0.1.0/README.md) Fictional fractions with authored copy counts, exact per-row and per-copy means, zero total copies explicitly undefined, comparison and literal worksheet/key. Four native tests, 18,225 builder repeated-card cases and 2,187 independent three-row expanded-roster references. Exact original pure arithmetic and preserved rights; no actual grades, student data, prediction, model, optimization or actual records.

- [ATHOS DivideChain Cards v0.1.0](../releases/RE-ATHOS-RESEARCH-04-DIVIDECHAIN/v0.1.0/README.md) Fictional signed paper-number rows and two authored nonzero signed divisors, exact chained fractions, product divisor and reversed order, multiply-back and total identities; separate literal worksheet/key. Four native tests, 18,000 builder references and 4,500 independent signed fraction comparisons. Exact original pure single-row arithmetic and preserved rights; no matrix solver, actual data, model or optimization.

- [MonthStrip Cards Studio v0.1.0](../releases/RE-CALENDAR-MONTHSTRIP-001/v0.1.0/README.md) Invented twelve-group paper strips with three authored length conventions, valid group/slot, exact ordinal and remaining count, null invalid position and valid-only comparisons; separate literal worksheet/key. Four native tests, 372 exhaustive group/slot pairs and 1,116 independent position comparisons. Exact original pure length tuple and prefix sum, preserved rights; no actual dates, calendar interpretation, climate data, scheduling or model.

- [ATHOS CoefficientStep Cards v0.1.0](../releases/RE-ATHOS-STURM-COEFFICIENTSTEP-001/v0.1.0/README.md) Invented signed coefficient cards, formal first and second coefficient derivatives, term mapping, actual and declared degree, zero/constant/trailing slots; separate literal worksheet/key. Four native tests, 19,530 builder references and 3,279 independent coefficient-row comparisons. Exact original pure symbolic expression and preserved rights; no root counting, polynomial evaluation, physical model, optimization or actual data.

- [HexPlace Cards Studio v0.1.0](../releases/RE-ACCESS-HEXPLACE-001/v0.1.0/README.md): Fictional two-symbol uppercase hexadecimal paper cards with place contributions, decimal value, swapped digits, reversal difference and leading zeros; separate literal worksheet and key. Four native tests, 256 independently checked cards and 512 numeric references. Exact original pure arithmetic expression and preserved rights; classroom mathematics only. [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/ae76c1db0ebbdb8b7423cc2a220c6a7745ed60aa/releases/RE-ACCESS-HEXPLACE-001/HexPlace-Cards-Studio-v0.1.0.zip).

- [ATHOS NestedCount Cards v0.1.0](../releases/RE-ATHOS-RANGE-NESTEDCOUNT-001/v0.1.0/README.md): Fictional numbered paper rosters with authored prefixes and subset sizes, exact inside and outside counts, fraction of subsets wholly inside, and empty subset convention; separate literal worksheet and key. Four native tests, 506 independently checked toy count cases and 20,481 builder subset references. Exact original pure count expression and preserved rights; classroom counting only. [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/e857319b74a7f98941b0fc02fe63fe3b16429483/releases/RE-ATHOS-RANGE-NESTEDCOUNT-001/ATHOS-NestedCount-Cards-v0.1.0.zip).

- [LabelOrder Cards Studio v0.1.0](../releases/RE-ARCHIVE-LABELORDER-001/v0.1.0/README.md): Fictional paper symbol-to-color labels, ordered sequences with repeats, positional lookup, distinct labels and unused keys; separate literal worksheet and key. Four native tests and 11,520 independent finite mapping cases. Exact original pure list lookup/append expression and preserved rights; no actual archive, document, link or record processing. [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/a464738d27b19a0efecf8a9ce0edfe9a60d5327d/releases/RE-ARCHIVE-LABELORDER-001/LabelOrder-Cards-Studio-v0.1.0.zip).

- [ATHOS AdjacentMean Cards v0.1.0](../releases/RE-ATHOS-RANGE-ADJACENTMEAN-001/v0.1.0/README.md): Fictional signed paper-number rows, single-pass adjacent pair means, reverse order, endpoint-sum identity and source mean versus adjacent mean, singleton undefined adjacent mean; separate literal worksheet and key. Four native tests, 19,530 builder references and 9,840 independent signed row comparisons. Exact original pure arithmetic and preserved rights; classroom arithmetic only. [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/dbf9fc6f19f4db7e12047b1c050c2a5816c1ab61/releases/RE-ATHOS-RANGE-ADJACENTMEAN-001/ATHOS-AdjacentMean-Cards-v0.1.0.zip).

- [NeighborProduct Cards Studio v0.1.0](../releases/RE-NUMSTAB-NEIGHBORPRODUCT-001/v0.1.0/README.md): Fictional signed paper-number row pairs, adjacent products and sums, sign counts, reversal and same-multiset versus same-order comparisons; separate literal worksheet and key. Four native tests, 15,625 builder row pairs and 7,380 independent comparisons. Exact original pure arithmetic expression and preserved rights; classroom arithmetic only. [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/edf3a7b3c64723d3b351745e3473399c72797c14/releases/RE-NUMSTAB-NEIGHBORPRODUCT-001/NeighborProduct-Cards-Studio-v0.1.0.zip).

- [ATHOS EvenPair Cards v0.1.0](../releases/RE-ATHOS-RESEARCH-001-EVENPAIR/v0.1.0/README.md): Fictional signed paper-number rows, even and odd sums for ordered left/right position pairs, four parity groups, reconciled totals and zero/repeated values; separate literal worksheet and key. Four native tests, 2,401 builder row cases and 15,625 independent signed row pairs. Exact original pure parity predicate and preserved rights; classroom arithmetic only. [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/82df543afb4e854be6ac02b593d58c4a211e00c0/releases/RE-ATHOS-RESEARCH-001-EVENPAIR/ATHOS-EvenPair-Cards-v0.1.0.zip).

- [EvenStrip Cards Studio v0.1.0](../releases/RE-ARCHIVE-EVENSTRIP-001/v0.1.0/README.md): Fictional paper strip rows with authored counts, odd rows receive a spacer, explicit occupied and spacer positions, empty rows and reconciled totals; separate literal worksheet and key. Four native tests, 6,561 builder cases and 9,840 independent paper-strip comparisons. Exact original pure count arithmetic and preserved rights; no audio, media, file parser or actual data. [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/18f51cb8dbaf5d0b624e0e2283dce3096372a2d3/releases/RE-ARCHIVE-EVENSTRIP-001/EvenStrip-Cards-Studio-v0.1.0.zip).

- [ATHOS SignSkip Cards v0.1.0](../releases/RE-ATHOS-STURM-SIGNSKIP-001/v0.1.0/README.md): Fictional paper signs plus, zero and minus; raw neighboring symbol changes versus nonzero sign flips, original paired positions, intervening zeros and all-zero/singleton distinctions. Separate literal worksheet and key. Four native tests, 9,840 builder rows and 59,049 independent length-ten rows. Exact original pure sign-count expression and preserved rights; elementary classroom arithmetic only. [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/864107f1408dd42a621855962924227a331f47ea/releases/RE-ATHOS-STURM-SIGNSKIP-001/ATHOS-SignSkip-Cards-v0.1.0.zip).

- [CountSquare Cards Studio v0.1.0](../releases/RE-ECO-COUNTSQUARE-001/v0.1.0/README.md): Fictional signed paper-number rows, frequency-weighted sum of squares versus square of sum, distinct-position pair products and doubled cross-term identity, equality and all-zero flags; separate literal worksheet and key. Four native tests, 3,905 builder rows and 9,840 independent arithmetic cases. Exact original pure expression and preserved rights; classroom algebra only. [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/97a55cb32725513945972c6da05906d0c60bd510/releases/RE-ECO-COUNTSQUARE-001/CountSquare-Cards-Studio-v0.1.0.zip).

- [ATHOS DiffStep Cards v0.1.0](../releases/RE-ATHOS-NEWTON-DIFFSTEP-001/v0.1.0/README.md): Fictional signed rows of paper numbers, first and second adjacent subtraction differences, restore source and first row using retained start values, endpoint reconciliation and empty versus all-zero flags. Separate literal worksheet and key. Four native tests, 19,530 builder rows and 9,840 independent arithmetic comparisons. Exact original pure subtraction and preserved rights; classroom arithmetic only. [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/c5e9473966daf789e392af827df6d881234a715b/releases/RE-ATHOS-NEWTON-DIFFSTEP-001/ATHOS-DiffStep-Cards-v0.1.0.zip).

- [ZeroEdge Cards Studio v0.1.0](../releases/RE-ROOT-ZEROEDGE-001/v0.1.0/README.md): Fictional signed paper-number rows, copied left/right/both-edge zero trims, retained interior zeros and positions, original input preservation and all-zero overlap counts. Separate literal worksheet and key. Four native tests, 19,530 builder cases and 9,840 independent rows. Exact original pure list trim function and preserved rights; classroom arithmetic only. [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/2768094ed06dc538fa1b626f981ba9ecc9b3e703/releases/RE-ROOT-ZEROEDGE-001/ZeroEdge-Cards-Studio-v0.1.0.zip).

- [ATHOS MirrorPower Cards v0.1.0](../releases/RE-ATHOS-STURM-MIRRORPOWER-001/v0.1.0/README.md): Fictional signed polynomial coefficient cards and authored integer argument, even/odd split, mirrored values, half-sum and half-difference identities and distinction between value coincidence and coefficient parity. Separate worksheet and key. Four native tests, 27,335 builder cases and 7,644 independent arithmetic comparisons. Exact pure evaluator and preserved rights; classroom algebra only. [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/49aca4491953de55efed97d4447f7a4d8a31b1c6/releases/RE-ATHOS-STURM-MIRRORPOWER-001/ATHOS-MirrorPower-Cards-v0.1.0.zip).

- [ExtremaCards Studio v0.1.0](../releases/RE-ACCESS-EXTREMACARDS-001/v0.1.0/README.md): Fictional signed number strips, explicit blanks versus zero, all minimum and maximum ties at original one-based positions, spread and all-blank undefined extrema. Separate worksheet and key. Four native tests and 87,380 independent arithmetic comparisons with assertions enabled. Exact pure source comprehension and preserved rights; classroom arithmetic only. [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/7aa3edf756f09e0be640fcb4307ae640db881fba/releases/RE-ACCESS-EXTREMACARDS-001/ExtremaCards-Studio-v0.1.0.zip).

- [ATHOS WholeCheck Cards v0.1.0](../releases/RE-ATHOS-RESEARCH-05-WHOLECHECK/v0.1.0/README.md): Fictional fractional number strips under, exactly equal to, or over one whole, exact totals and missing or excess quantity. Separate worksheet and key. Four native tests with assertions enabled and optimized, 20,439 independent arithmetic cases with assertions enabled. Exact pure fractional conversion and comparison expressions with preserved rights; classroom arithmetic only. [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/dbce08889881f54f5e8aaeff5cc6d4ccde60599f/releases/RE-ATHOS-RESEARCH-05-WHOLECHECK/ATHOS-WholeCheck-Cards-v0.1.0.zip).

- [UnitLead Cards Studio v0.1.0](../releases/RE-ROOT-UNITLEAD-001/v0.1.0/README.md): Fictional signed number strips, positive magnitude versus signed leading divider, exact restoration, sign preservation or reversal, separate worksheet and key. Four native tests in both Python modes and 2,912 assertion-enabled independent arithmetic cases. Exact pure arithmetic expression and preserved rights; classroom arithmetic only. [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/c31be224264ba61181fbb98387fd04b2b15dddda/releases/RE-ROOT-UNITLEAD-001/UnitLead-Cards-Studio-v0.1.0.zip).

- [DomesticWater Historical Ledger v0.1.0](https://github.com/mitty93-lang/TheRiversEra/blob/acdb65e0cda6618388d8d1a99f0da71499507730/releases/RE-HABITAT-001-DOMESTICWATER/v0.1.0/README.md): Historical USGS national domestic-water aggregates 2010–2015, six published rounded figures, exact symmetric two-factor accounting and transparent rounding sensitivity. Published totals 27.3→26.6 billion US gal/day; exact rounded difference −0.7; inferred per-capita decline. Four native tests, 256 builder algebra references and 16 rounding corner references, independent exact QA PASS. Official rendered search evidence, direct PDF bytes unavailable (HTTP 403), transcription only. Descriptive civilian aggregate accounting, no household/crew sizing, treatment, hardware, controls, design or forecast. [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/acdb65e0cda6618388d8d1a99f0da71499507730/releases/RE-HABITAT-001-DOMESTICWATER/DomesticWater-Historical-Ledger-v0.1.0.zip).
