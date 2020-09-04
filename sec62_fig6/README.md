# Section 6.2 Does Clockwork Scale Up?

This experiment reproduces **Figure 6** from Section 6.2

## Overview

This experiment uses 3 machines in total (1 with GPUs). The workload runs for approximately 1.5 hours.  Afterwards, logs are collected from the machines and processed to produce figures presented in the paper.

## Requirements

* This experiment requires 1 worker with GPUs, a non-GPU machine for the controller, and a non-GPU machine for the client
* ==TODO:== This experiment requires 10Gbit networking between controller and worker machines
* ==TODO==: **Suitability for Workers with 16GB GPU Memory**
* ==TODO==: **Suitability for Workers with low RAM**

This experiment takes approximately 1.5 hours to run.

The experiment will be initiated remotely over SSH by a master node.  The experiments assume that a password-free SSH connection can be used to execute commands remotely.

All machines should have Clockwork checked out under the same path.  On the master node, set `CLOCKWORK_BUILD` to the path to Clockwork's build directory (e.g. such that `${CLOCKWORK_BUILD}/worker` can be invoked).

## Experiment Configuration

Modify the following variables in `run.sh`:

* `client` hostname of machine that will run the client
* `controller` hostname of machine that will run the controller
* `worker` hostname of machine that will run the workers
* `username` username to use when SSH'ing
* `logdir` a path to send process outputs and logs
	* This directory will be created on all machines
	* At the end of the experiment, outputs will be copied back from machines to the master node from which the experiment was initiated
	* Currently, `logdir` is set to `/local/clockwork/bursty_experiment/log/[TIMESTAMP]`, based on the timestamp at which the experiment starts

Set `CLOCKWORK_BUILD` to Clockwork's build directory.  All nodes must check out Clockwork at the same location.

Set `CLOCKWORK_DISABLE_INPUTS=0`. This will cause inputs to be generated at the clients. In this case, the `generate_inputs_opt` variable in `run.sh` does not matter.

## Experiment Workflow

### Run the experiment

1. Ensure you have followed the basic Clockwork build, setup, and test steps described in the main Clockwork repository
1. Configure the experiment as described above
2. From this directory `sh ./run_in_background.sh` will execute `run.sh` in the background
3. On any machines, you can `tail` the respective logfiles `{logdir}/*.log`
4. On the master node form which the experiment was initiated, you can check experiment progress by tailing `{logdir}/run.log`
5. The experiment is over once `run.log` has output `Exiting`.
6. The experiment duration is roughly 1.5 hours.

### Process the results

Upon completion, all necessary logs will be copied remotely back to the master node that initiated the experiment.

Run `python3 process_request_log.py -i {logdir}/file=controller_request.tsv -o {logdir}` and `python3 process_action_log.py -i {logdir}/file=controller_action.tsv  -o {logdir}` to plot the experiment graphs. This will output all graphs to `{logdir}`. Plotting takes approximately 10 minutes.

A total of 5 graphs are produced corresponding to Figure 6:

 * `6a-goodput.pdf`
 * `6b-latency.pdf`
 * `6c-coldstarts.pdf`
 * `6d-pci.pdf`
 * `6e-gpu.pdf`

## Experiment Customization

