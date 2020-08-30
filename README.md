# Clockwork Experiments

## Section 6.3: How Low Can Clockwork Go?

#### Environment Variables

The experiment script assumes that

* `CLOCKWORK_BUILD` points to the location of the Clockwork build directory,
* `CLOCKWORK_MODEL_DIR` points to the location of the modelzoo (e.g. `clockwork-modelzoo-volta`), and
* `CLOCKWORK_DISABLE_INPUTS` is not set to 1, i.e., client-side sending of inputs is enabled.

#### Machines

The experiment script assumes that

* there are at least six worker machines with at least one compatible GPU in each machine;
* Some of these values can be checked by running the Clockwork profiler with:
* the worker machines are correctly configured, i.e., the Clockwork profiler invoked using `./profile [check]` does not report any failures
* the controller and client processes do not require GPUs (while we run these on separate machines, this is not absolutely necessary); and
* the user (specified by `username` in the `run.sh` script) can `ssh` into all machines without requiring a password.

#### Experiment Scripts

The experiment uses the following three files:

* `slo-exps/slo-exp-1/run_in_background.sh` executes `run.sh` in the background,
* `slo-exps/slo-exp-1/run.sh` is the main experiment script, and
* `slo-exps/slo-exp-1/plotter.py` is the main plotting script.

#### Run Experiment and Generate Graph (1 Hour)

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
	* For example, `python plotter.py -l /local/cloclwork/slo-exp-1/logs/2020-05-22-19-34-27/`.
	* Plotting takes roughly 10 minutes.

## Section 6.4: Can Clockwork Isolate Performance?

The setup and procedure is exactly same as that of Section 6.3 experiments. Simply relpace `slo-exp-1` with `slo-exp-2` everywhere. 