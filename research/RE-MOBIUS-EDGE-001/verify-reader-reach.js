"use strict";
const assert = require("node:assert/strict");

const mod = (x,n) => ((x%n)+n)%n;
function modeledWait(n, topology, start, target) {
  if (topology === "ordinary") {
    if (Math.floor(start/n) !== Math.floor(target/n)) return null;
    return mod(target% n - start%n,n);
  }
  return mod(target-start,2*n);
}
function literalWalk(n, topology, start) {
  let serial = start%n, edge = Math.floor(start/n), k = 0;
  const visits = new Map();
  while (!visits.has(edge*n+serial)) {
    visits.set(edge*n+serial,k++);
    serial++;
    if (serial===n) {
      serial=0;
      if (topology==="half-twist") edge=1-edge;
    }
  }
  return visits;
}
function checkWitness(expected, position, side, n) {
  if (!Number.isInteger(position) || position<0 || position>=n || (side!==0 && side!==1)) return null;
  const candidate=side*n+position;
  return candidate===expected?candidate:null;
}
function run() {
  let waits=0, seamVisits=0, correctReads=0, heldFaults=0, phaseAmbiguity=0;
  const illustrative={};
  for (let n=1;n<=160;n++) {
    for (const topology of ["ordinary","half-twist"]) {
      for (let start=0;start<2*n;start++) {
        const positions=literalWalk(n,topology,start);
        assert.equal(positions.size,topology==="ordinary"?n:2*n);
        const counterpart= (1-Math.floor(start/n))*n + start%n;
        assert.equal(positions.get(counterpart)??null,topology==="ordinary"?null:n);
        seamVisits++;
        for (let dst=0;dst<2*n;dst++) {
          assert.equal(modeledWait(n,topology,start,dst),positions.get(dst)??null);
          waits++;
        }
      }
      if (n===24) {
        const seq=Array.from(literalWalk(n,topology,0).values());
        illustrative[topology]={cells_per_coupon:2*n,reachable:seq.length,
          worst_forward_ticks:Math.max(...seq),mean_reachable_ticks:seq.reduce((a,b)=>a+b,0)/seq.length};
      }
    }
    for (let expected=0;expected<2*n;expected++) {
      const p=expected%n,side=Math.floor(expected/n);
      assert.equal(checkWitness(expected,p,side,n),expected);correctReads++;
      for (const [observedP,observedSide] of [[p,null],[null,side],[p,1-side],[n,side],[p,2]]) {
        assert.equal(checkWitness(expected,observedP,observedSide,n),null);heldFaults++;
      }
      const other=(1-side)*n+p;
      assert.notEqual(expected,other);assert.equal(expected%n,other%n);phaseAmbiguity++;
    }
  }
  return {longitudinal_cell_counts_tested:160,all_start_target_checks:waits,opposite_edge_after_one_lap:seamVisits,
          matching_witness_reads:correctReads,rejected_witness_controls:heldFaults,
          same_position_two_addresses:phaseAmbiguity,example:illustrative,
          unit:"cell ticks in a forward-only ideal graph"};
}
if (require.main===module) {
  if (process.argv.length!==2) {
    console.error("Usage: node verify-reader-reach.js");
    process.exitCode=2;
  } else console.log(JSON.stringify(run(),null,2));
}
module.exports={run};
