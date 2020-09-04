# Section 6.5 Is Clockwork Predictable?

This experiment reproduces the **table** provided in the paragraph **Tighter SLOs at Larger Scale** in Section 6.5.

## Overview

This experiment uses 12 machines in total (10 with GPUs).  The workload runs for approximately 3 hours. Afterwards, logs are collected from the machines and processed to produce the table presented in the paper.

## Requirements

* This experiment requires 10 workers with GPUs, a non-GPU machine for the controller, and a non-GPU machine for the client
* ==TODO==: This experiment requires 10Gbit networking between controller and worker machines
* ==TODO==: **Suitability for Workers with 16GB GPU Memory**
* ==TODO==: **Suitability for Workers with low RAM**

This experiment takes approximately 180 minutes to run.

The experiment will be initiated remotely over SSH by a master node.  The experiments assume that a password-free SSH connection can be used to execute commands remotely.

All machines should have Clockwork checked out under the same path.  On the master node, set `CLOCKWORK_BUILD` to the path to Clockwork's build directory (e.g. such that `${CLOCKWORK_BUILD}/worker` can be invoked).

## Experiment Configuration

Modify the following variables in `run.sh`:

* `client` hostname of machine that will run the client
* `controller` hostname of machine that will run the controller
* `workers` hostnames of 10 machines that will run the workers
* `username` username to use when SSH'ing
* `logdir` a path to send process outputs and logs
	* This directory will be created on all machines
	* At the end of the experiment, outputs will be copied back from machines to the master node from which the experiment was initiated
	* Currently, `logdir` is set to `/local/clockwork/maf-exp-3/log/[TIMESTAMP]`, based on the timestamp at which the experiment starts

Set `CLOCKWORK_BUILD` to Clockwork's build directory.  All nodes must check out Clockwork at the same location.

Set `CLOCKWORK_DISABLE_INPUTS=1`. This will cause inputs to be generated at the controller/worker instead of at the clients. In this experiment, we generate inputs at the worker. This is determined by the `generate_inputs_opt` variable in `run.sh`.

## Experiment Workflow

### Run the experiment

1. Ensure you have followed the basic Clockwork build, setup, and test steps described in the main Clockwork repository
1. Configure the experiment as described above
2. From this directory `sh ./run_in_background.sh` will execute `run.sh` in the background
3. On any machines, you can `tail` the respective logfiles `{logdir}/*.log`
4. On the master node form which the experiment was initiated, you can check experiment progress by tailing `{logdir}/run.log`
5. The experiment is over once `run.log` has output `Exiting`.
6. The experiment scripts run two configurations (for 75 minutes each)
	* Config 0: The controller is configured with a target SLO of 25ms
	* Config 1: The controller is configured with a target SLO of 100ms

### Process the results

Upon completion, all necessary logs will be copied remotely back to the master node that initiated the experiment.

Run `python3 generate_stats.py -l {logdir}` to generate the aggregate statistics. This takes roughly 10 minutes. The results are stored in files `/{logdir}/stats.tsv` and `{logdir}/stats_transposed.tsv` (both contain the same data, differently represented).

File `{logdir}/stats_transposed.tsv` contains a table with three columns.

* The first column lists all attributes
* The second columns lists the attribute values for Config 0 (with 25ms target SLO)
* The third columns lists the attribute value for Config 1 (with 100ms target SLO)

For example, `{logdir}/stats_transposed.tsv` contains:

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


In the table in Section 6.5, we report the following attributes:

1. **SLO**, which is 25ms and 100ms for columns labeled `0` and `1`, respectively,
2. **Goodput**, which is reported in the row labeled `mean_goodput`,
3. **Missed SLO**, which is reported in the row labeled `total_slo_violations`,
4. **P50**, which is the 50th percentile latency and is reported in the row labeled `p50_lcy_ms`,
5. **P99.99**, which is the 99.99th percentile latency and is reported in the row labeled `p99.99_lcy_ms`.

### Clean the log directories

This is a long-running experiment and the logfiles can get quite big. Therefore, we also provide a simple `clean.sh` script to remove the `{logdir}` from all expeeriment machines. Configure the `logdir`, `nodes`, and `username` variables inside `clean.sh`, and then `sh clean.sh`.

## Experiment Customization

### Increasing the Azure trace load / number of workers

The experiment duration for each configuration may be reduced (or increased) by updating the `timeout_duration` variable in `run.sh`.

In `run.sh`, all arguments to the client and the controller processes are configurable. Currently, only the target SLO for the controller (`default_slo_opt`) is varied. In order to try other configurations, simply add an extra value to the respective array. However, not that this may increase the total number of configurations significantly.

In particular, the Azure trace could be configured to produce a higher load by updating the load factor argument to the client. For example, update `load_factor_opt` to include load factors `"0.75"`, `"1"`, `"1.25"`, or `"1.5"`.

The memory load factor argument allows configuring the Azure trace to use different number of models relative to the worker GPU memory. It provides four different configurations. To try out each of these configurations, update `memory_load_factor_opt` to include `1`, `2`, `3`, and `4`.

Finally, you may also experiment with more workers. For example, in order to experiment with 12 workers, each with 2 GPUs, update `num_workers_opt` and `max_gpus_opt` variables.

