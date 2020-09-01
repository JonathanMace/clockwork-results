# Clockwork Experiments

## Section 6.3: How Low Can Clockwork Go?

### Environment Variables

The experiment script assumes that

* `CLOCKWORK_BUILD` points to the location of the Clockwork build directory,
* `CLOCKWORK_MODEL_DIR` points to the location of the modelzoo (e.g. `clockwork-modelzoo-volta`), and
* `CLOCKWORK_DISABLE_INPUTS` is not set to 1, i.e., client-side sending of inputs is enabled.

### Machines

The experiment script assumes that

* there are at least six worker machines with at least one compatible GPU in each machine;
* Some of these values can be checked by running the Clockwork profiler with:
* the worker machines are correctly configured, i.e., the Clockwork profiler invoked using `./profile [check]` does not report any failures
* the controller and client processes do not require GPUs (while we run these on separate machines, this is not absolutely necessary); and
* the user (specified by `username` in the `run.sh` script) can `ssh` into all machines without requiring a password.

### Experiment Scripts

The experiment uses the following three files:

* `slo-exps/slo-exp-1/run_in_background.sh` executes `run.sh` in the background,
* `slo-exps/slo-exp-1/run.sh` is the main experiment script, and
* `slo-exps/slo-exp-1/plotter.py` is the main plotting script.

### Run Experiment and Generate Graph (1 Hour)

To obtain the left graph in Figure 7, follow these steps:

* Make sure the environment variables and the machines are setup as described above
* Go to the experiment directory: `cd slo-exps/slo-exp-1/`.
* Start the experiment: `./run_in_background.sh`.
* Process logs are stored at `/local/clockwork/slo-exp-1/log/[YYYY]-[MM]-[DD]-[HH]-[mm]-[ss]`.
	* The timestamp `[YYYY]-[MM]-[DD]-[HH]-[mm]-[ss]` denotes the experiment start time.
	* An example log directory is `/local/cloclwork/slo-exp-1/logs/2020-05-22-19-34-27/`.
* Check the progress of the experiment by tailing the `run.log` file in the log directory.
	* For example, use: `tail -f /local/cloclwork/slo-exp-1/logs/2020-05-22-19-34-27/run.log`.
* The experiment takes roughly 40 minutes. It is over once `run.log` has output `Exiting`.
* Plot graphs using `python3 plotter.py -l [LOGDIR]`.
	* For example, `python3 plotter.py -l /local/cloclwork/slo-exp-1/logs/2020-05-22-19-34-27/`.
	* Plotting takes roughly 10 minutes.

## Section 6.4: Can Clockwork Isolate Performance?

The setup and procedure is exactly same as that of Section 6.3 experiments (above). Simply relpace `slo-exp-1` with `slo-exp-2` everywhere.

## Section 6.5: Is Clockwork Predictable? Clockwork with realistic workloads and Predictable executions

### Environment Variables

Same as that for Section 6.3 (above), except that inputs in this experiment are generated on the controller side, and therefore, we set the environment variable `CLOCKWORK_DISABLE_INPUTS` to 1.

### Machines

Same as that for Section 6.3 (above).

### Experiment Scripts

The experiment uses the following three files:

* `maf-exps/maf-exp-1-and-2/run_in_background.sh` executes `run.sh` in the background,
* `maf-exps/maf-exp-1-and-2/run.sh` is the main experiment script, and
* `maf-exps/maf-exp-1-and-2/process.py` is the main plotting script.

### Run Experiment and Generate Graphs (3 Hours)

To obtain the graphs in Figures 8 and 9, follow these steps:

* Make sure the environment variables and the machines are setup as described above
* Go to the experiment directory: `cd maf-exps/maf-exp-1-and-2/`.
* Start the experiment: `./run_in_background.sh`.
* Process logs are stored at `/local/clockwork/maf-exp-1-and-2/log/[YYYY]-[MM]-[DD]-[HH]-[mm]-[ss]`.
* Check the progress of the experiment by tailing the `run.log` file in the log directory.
* The experiment takes roughly 3 hours. It is over once `run.log` has output `Exiting`.
* Generate graphs using `python3 process.py -i [LOGDIR] -o [OUTPUTDIR]`.

### Other Information

While Figures 8 and 9 in the paper report results from an 8-hour experiment, a 2-hour experiment should be sufficient to infer the same set of trends.

## Section 6.5: Is Clockwork Predictable? Tighter SLOs at Larger Scale

### Environment Variables

Same as that for Section 6.3 (above), except that inputs in this experiment are generated on the worker side, and therefore, we set the environment variable `CLOCKWORK_DISABLE_INPUTS` to 1.

### Machines

Same as that for Section 6.3 (above), except that ten worker machines are needed.

### Experiment Scripts

The experiment uses the following three files:

* `maf-exps/maf-exp-3/run_in_background.sh` executes `run.sh` in the background,
* `maf-exps/maf-exp-3/run.sh` is the main experiment script, and
* `maf-exps/maf-exp-3/generates_stats.py` is the script to generate the final stats.

### Run Experiment and Generate Stats (3 Hours)

To obtain the left graph in Figure 7, follow these steps:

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

### Parsing Stats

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

### Other Information

Unlike in the paper, the Azure trace was scaled down by 0.625x (and not scaled up by 1.5x). Note that this difference is only to compensate for the new updated Azure trace with higher request rates, it does not alter the workload on the servers.