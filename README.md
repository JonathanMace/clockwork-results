# Clockwork Experiments

## Setup

### Environment Variables

The experiment scripts assume the following environment variables:

* `CLOCKWORK_BUILD` points to the location of the Clockwork build directory
* `CLOCKWORK_MODEL_DIR` points to the location of the modelzoo (e.g. `clockwork-modelzoo-volta`)
* `CLOCKWORK_DISABLE_INPUTS` denotes whether inputs are generated at the client
	* If set to `1`, inputs are not generated at clients, but at the controller or at the workers

### Machines

Clockwork relies on three main processes: `client`, `controller`, and `worker`, which we run on separate machines. Typical configuration consists of one client, one controller, and one or more workers each with at least one [NVIDIA TESLA V100 GPU](https://images.nvidia.com/content/technologies/volta/pdf/tesla-volta-v100-datasheet-letter-fnl-web.pdf). We specify the number of workers and GPUs required for each experiment in the respective experiment section.

The experiments assume that each worker is correctly configured, i.e., the Clockwork profiler invoked using `./profile [check]` does not report any failures, and that `CLOCKWORK_BUILD` points to the location of the Clockwork build directory containing the `worker` process binary.

The experiments also assume that a password-free SSH connection can be set up to execute commands on each machine remotely. For example, if your username is `alice`, and `cluster01` is one of the worker machines, then `ssh -o StrictHostKeyChecking=no -l alice cluster01 "${CLOCKWORK_BUILD}/worker"` should seamlessly start the `worker` process on machine `cluster01`.

### Software Dependencies

The data analysis and plotting scripts are written in Python. They require `Python 3.x` and depend on `numpy`, `panda`, `matplotlib`, and `seaborn` libraries.

### Workloads

==TODO== 

### Organization

The repository is structured based on the Evaluation section in the paper. The following table summarizes different experiments in the paper and the directory containing the respective experiment scripts. The subsequent sections in this README explain the experiment in detail.

| Experiment Name / Section / Paragraph | Related Figures | Scripts Location |
| :------------- | :---------- | :----------- |
| 6.1. How does Clockwork Compare? | Figure 5 | `./single-worker-exp/baseline-comparison/` |
| 6.2. Does Clockwork Scale Up? | Figure 6 | `./single-worker-exp/bursty_experiment/` |
| 6.3. How Low Can Clockwork Go? | Figure 7 (Left) | `./slo-exps/slo-exp-1/` |
| 6.4. Can Clockwork Isolate Performance? | Figure 7 (Right) | `./slo-exps/slo-exp-2./` |
| 6.5. Is Clockwork Predictable? Paragraphs *Clockwork with realistic workloads* and *Predictable executions*. | Figures 8 and 9| `./maf-exps/maf-exp-1-and-2/` |
| 6.5. Is Clockwork Predictable? Paragraph *Tighter SLOs at large scale*. | Table | `./maf-exps/maf-exp-3/` |

## Section 6.1: How does Clockwork Compare?

==TODO==

## Section 6.2: Does Clockwork Scale Up?

==TODO==

## Section 6.3 and 6.4

### *How Low Can Clockwork Go?*

Requirements:

* `CLOCKWORK_DISABLE_INPUTS = 1`
* six workers

Experiment scripts:

* `./slo-exps/slo-exp-1/run.sh` is the main experiment script
* `./slo-exps/slo-exp-1/run_in_background.sh` executes `run.sh` in the background
* `./slo-exps/slo-exp-1/plotter.py` is the main plotting script

Experiment steps:

* Go to the experiment directory: `cd ./slo-exps/slo-exp-1/`
* Update `client`, `controller`, `workers`, and `username` variables in `./slo-exps/slo-exp-1/run.sh` with the appropriate hostnames and username
* Start the experiment: `./run_in_background.sh`
* The log directory for all machines is set to `/local/clockwork/slo-exp-1/log/[TIMESTAMP]`
	* `[TIMESTAMP]` is the experiment start time and is formatted as `[YYYY]-[MM]-[DD]-[HH]-[mm]-[ss]`
* Check the progress of the experiment: `tail -f /local/cloclwork/slo-exp-1/logs/[TIMESTAMP]/run.log`
* The experiment is over once `run.log` has output `Exiting` (the experiment duration is roughly 40 minutes)

The experiment scripts copies back all necessary logs from other machines to the local log directory. Thus, in order to plot the graphs, simply run `python3 plotter.py -l /local/clockwork/slo-exp-1/log/[TIMESTAMP]`. Plotting takes Aroughly 10 minutes. The final graph used in Figure 7 (Left) is generated at `./slo-exps/slo-exp-1/graphs/`.

### *Can Clockwork Isolate Performance?*

The requirements and procedure are exactly same as that of Section 6.3 experiments (above). Simply replace `slo-exp-1` with `slo-exp-2` everywhere. The final graph used in Figure 7 (Right) is generated at `./slo-exps/slo-exp-2/graphs/`.

## Section 6.5: Is Clockwork Predictable?

### *Clockwork with realistic workloads* and *Predictable executions*

Requirements:

* `CLOCKWORK_DISABLE_INPUTS = 1`
* six workers

Experiment scripts:

* `./maf-exps/maf-exp-1-and-2/run.sh` is the main experiment script
* `./maf-exps/maf-exp-1-and-2/run_in_background.sh` executes `run.sh` in the background
* `./maf-exps/maf-exp-1-and-2/process.py` is the main plotting script

Experiment steps:

* Go to the experiment directory: `cd ./maf-exps/maf-exp-1-and-2/`
* Update `client`, `controller`, `workers`, and `username` variables in `./maf-exps/maf-exp-1-and-2/run.sh` with the appropriate hostnames and username
* Start the experiment: `./run_in_background.sh`
* The log directory for all machines is set to `/local/clockwork/maf-exp-1-and-2/log/[TIMESTAMP]`
	* `[TIMESTAMP]` is the experiment start time and is formatted as `[YYYY]-[MM]-[DD]-[HH]-[mm]-[ss]`
* Check the progress of the experiment: `tail -f /local/cloclwork/maf-exp-1-and-2/logs/[TIMESTAMP]/run.log`
* The experiment is over once `run.log` has output `Exiting`

The experiment duration can be changed by modifying the `timeout_duration` variable in `./maf-exps/maf-exp-1-and-2/run.sh`. Currently, it is set to `140m` to account for the experiment duration (roughly 2 hours) and the experiment setup/teardown time (roughly 20 minutes). Althopugh Figures 8 and 9 in the paper report results from an 8-hour experiment, a 2-hour experiment should be sufficient to infer the same set of trends.

==TODO==: How to plot paper-like graphs?
<!--* Generate graphs using `python3 process.py -i [LOGDIR] -o [OUTPUTDIR]`.-->

### *Tighter SLOs at Larger Scale*

Requirements:

* `CLOCKWORK_DISABLE_INPUTS = 1`
* ten workers

Experiment scripts:

* `maf-exps/maf-exp-3/run.sh` is the main experiment script
* `maf-exps/maf-exp-3/run_in_background.sh` executes `run.sh` in the background
* `maf-exps/maf-exp-3/generates_stats.py` is the script to generate the final stats

Experiment steps:

* Make sure the environment variables and the machines are setup as described above
* Go to the experiment directory: `cd maf-exps/maf-exp-3/`.
* Start the experiment: `./run_in_background.sh`.
* Process logs are stored at `/local/clockwork/maf-exp-3/log/[YYYY]-[MM]-[DD]-[HH]-[mm]-[ss]`.
	* The timestamp `[YYYY]-[MM]-[DD]-[HH]-[mm]-[ss]` denotes the experiment start time.
	* An example log directory is `/local/cloclwork/maf-exp-3/logs/2020-05-22-19-34-27/`.
* Check the progress of the experiment by tailing the `run.log` file in the log directory.
	* For example, use: `tail -f /local/cloclwork/maf-exp-3/logs/2020-05-22-19-34-27/run.log`.
* The experiment takes roughly 40 minutes. It is over once `run.log` has output `Exiting`.
* Generate stats using `python3 generate_stats.py -l [LOGDIR]`.
	* For example, `python3 generate_stats.py -l /local/cloclwork/slo-exp-1/logs/2020-05-22-19-34-27/`.
	* Stats generation takes roughly 10 minutes.
	* The stats are stored in files `[LOGDIR]/stats.tsv` and `[LOGDIR]/stats_transposed.tsv`.

File `[LOGDIR]/stats_transposed.tsv` contains a table in the following form:

			0	1
	models	2444.0	2444.0
	n_gpus	20.0	20.0
	min_throughput	4835.0	760.0
	max_throughput	8049.0	8052.0
	median_throughput	6119.0	6118.5
	total_successful	20501366.0	20522110.0
	total_unsuccessful	75194.0	62525.0
	max_unsuccessful	115.0	170.0
	total_slo_violations	145.0	0.0
	max_slo_violations	25.0	
	mean_throughput	6194.628564538235	6194.5224270689
	mean_goodput	6171.991209203724	6175.7068146107495
	avg_cold_models_each_min	1041.375	1041.625
	cold_requests_%	1.1758476635550354	1.179909189548418
	p50_lcy_ms	2.851071	2.889489
	p99_lcy_ms	11.02145	12.108310120000013
	p99.9_lcy_ms	20.005127	25.779250732002065
	p99.99_lcy_ms	20.306911540499687	36.930650823196785
	p100_lcy_ms	92.65693	81.168453
	avg_batch_size	1.096844890914413	1.0961553346335593
	underfull_batch	0.0	0.0

In the paper, we report the following attributes:

1. **SLO**, which is 25ms and 100ms for columns labeled `0` and `1`, respectively,
2. **Goodput**, which is reported in the row labeled `mean_goodput`,
3. **Missed SLO**, which is reported in the row labeled `total_slo_violations`,
4. **P50**, which is the 50th percentile latency and is reported in the row labeled `p50_lcy_ms`,
5. **P99.99**, which is the 99.99th percentile latency and is reported in the row labeled `p99.99_lcy_ms`.

Unlike in the paper, the Azure trace was scaled down by 0.625x (and not scaled up by 1.5x). Note that this difference is only to compensate for the new updated Azure trace with higher request rates, it does not alter the workload on the servers.