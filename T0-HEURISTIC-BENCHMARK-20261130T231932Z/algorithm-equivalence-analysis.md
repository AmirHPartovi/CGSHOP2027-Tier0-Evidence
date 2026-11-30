# Algorithm Equivalence and Fallback Analysis

- `local`: returned the partition-based incumbent with `lns_termination_reason=single_cutter`; no relocation phase ran.

- `lns`: initialized from Frederickson and returned `algorithm_implementation=frederickson` with `lns_termination_reason=single_cutter`; no improvement phase ran.

- `hybrid`: selected Frederickson as the constructive portfolio winner and returned `lns_termination_reason=single_cutter`; no single-cutter relocation improvement ran.

- `decompose`: returned a partition fallback. Its metadata records `candidate_source=partition_fallback`, `algorithm_implementation=partition`, and `decomposition_fallback_reason=merged candidate did not improve the validated partition incumbent`; the route is exactly the partition route.

- `stc` and `mstc`: identical route SHA-256 and makespan 18,934.

- `region-partition` and `boustrophedon`: identical route SHA-256 and makespan 10,574. `connected-growth` also has the same route SHA-256 and makespan.

- `partition`, `local`, and `decompose`: identical route SHA-256 and makespan 10,368.

- `tsp-cov`, `frederickson`, `lns`, and `hybrid`: identical route SHA-256 and makespan 9,770.

- Exact route SHA-256 values are listed in `solution.route.sha256.txt` beside each solution.

- `strip`: `c91b43f219f42031f62656ec26cf24da48cacb7ca5af35e28ae1669ca4b96493`
- `partition`: `04d6d5939e1c53b967f7652ea50ac011d35b4b67e4a6cc0e15fe60c794f233fd`
- `anchor-cover`: `043a8b6365d49dc50db6c3cf5c42344031c21f6374372da1305a1496d533bd3e`
- `balanced-greedy`: `ac4e5265197fdeadbce9ee809da2d208928f5fab5e6c3950a0e9ee5c37e89175`
- `boustrophedon`: `50406eba7e4f1423a9d77fcfc5507361f289da8acde9a884095276334c653c7c`
- `stc`: `e5a6b0257a9e98f1b116ea4a66f0afc862d981619f9188335454c95c45128bdf`
- `tsp-cov`: `bcab9c32440fb78cf4030f8671ab561fc3246c3f83fe26cd2725f1799a04bac4`
- `frederickson`: `bcab9c32440fb78cf4030f8671ab561fc3246c3f83fe26cd2725f1799a04bac4`
- `mstc`: `e5a6b0257a9e98f1b116ea4a66f0afc862d981619f9188335454c95c45128bdf`
- `region-partition`: `50406eba7e4f1423a9d77fcfc5507361f289da8acde9a884095276334c653c7c`
- `connected-growth`: `50406eba7e4f1423a9d77fcfc5507361f289da8acde9a884095276334c653c7c`
- `local`: `04d6d5939e1c53b967f7652ea50ac011d35b4b67e4a6cc0e15fe60c794f233fd`
- `lns`: `bcab9c32440fb78cf4030f8671ab561fc3246c3f83fe26cd2725f1799a04bac4`
- `hybrid`: `bcab9c32440fb78cf4030f8671ab561fc3246c3f83fe26cd2725f1799a04bac4`
- `decompose`: `04d6d5939e1c53b967f7652ea50ac011d35b4b67e4a6cc0e15fe60c794f233fd`
