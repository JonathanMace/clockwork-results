# Section 6.5 Is Clockwork Predictable?

This experiment reproduces **Figures 8 and 9** from Section 6.5

## Overview

This experiment uses 8 machines in total (6 with GPUs). The workload runs for approximately 8 hours.  Afterwards, logs are collected from the machines and processed to produce figures presented in the paper.

## Requirements

* This experiment requires 6 workers with GPUs, a non-GPU machine for the controller, and a non-GPU machine for the client
* ==TODO:== This experiment requires 10Gbit networking between controller and worker machines
* ==TODO==: **Suitability for Workers with 16GB GPU Memory**
* ==TODO==: **Suitability for Workers with low RAM**

This experiment takes approximately 8 hours to run.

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
	* Currently, `logdir` is set to `/local/clockwork/maf-exp-1-and-2/log/[TIMESTAMP]`, based on the timestamp at which the experiment starts

Set `CLOCKWORK_BUILD` to Clockwork's build directory.  All nodes must check out Clockwork at the same location.

Set `CLOCKWORK_DISABLE_INPUTS=1`. This will cause inputs to be generated at the controller/worker instead of at the clients. In this experiment, we generate inputs at the controller. This is determined by the `generate_inputs_opt` variable in `run.sh`.

## Experiment Workflow

### Run the experiment

1. Ensure you have followed the basic Clockwork build, setup, and test steps described in the main Clockwork repository
1. Configure the experiment as described above
2. From this directory `sh ./run_in_background.sh` will execute `run.sh` in the background
3. On any machines, you can `tail` the respective logfiles `{logdir}/*.log`
4. On the master node form which the experiment was initiated, you can check experiment progress by tailing `{logdir}/run.log`
5. The experiment is over once `run.log` has output `Exiting`.
6. The experiment duration is roughly 8 hours.

### Process the results

Upon completion, all necessary logs will be copied remotely back to the master node that initiated the experiment.

Run `python3 process.py --inputdir {logdir} --outputdir {logdir}` to plot the experiment graphs. This will output all graphs to `{logdir}`. Plotting takes approximately 10 minutes.

A total of 9 graphs are produced corresponding to Figures 8 and 9:

 * `8a_throughput.pdf`
 * `8b_timeseries_latency.pdf`
 * `8c_timeseries_batchsize.pdf`
 * `8d_timeseries_coldmodels.pdf`
 * `8e_timeseries_coldstarts.pdf`
 * `9_bl_infer_completion_error.pdf`
 * `9_br_load_completion_error.pdf`
 * `9_tl_infer_prediction_error.pdf`
 * `9_tr_load_prediction_error.pdf`

## Experiment Customization

### Experiment duration

Running the experiment for 2 hours is sufficient to infer the trends reported in the paper. In order to do so, update the `timeout_duration` variable in `run.sh` to slightly more than 2 hours, e.g., `145m`, so that the controller gets around 15 minutes to load the models in the beginning on each worker.

