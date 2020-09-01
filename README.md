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

## Section 6.5: Is Clockwork Predictable? Tighter SLOs at Larger Scale

### Environment Variables

Same as that for Section 6.3 (above), except that inputs in this experiment are generated on the worker side, and therefore, we set the environment variable `CLOCKWORK_DISABLE_INPUTS` to 1.

### Machines

Same as that for Section 6.3 (above).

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
	* Stats generation takes roughly 5 minutes.
	* The stats are stored in `stats.tsv` and ` stats_transposed.tsv` files

### Parsing Stats

TODO