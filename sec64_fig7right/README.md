# Section 6.4 Can Clockwork Isolate Performance?

This experiment reproduces **Figure 7 (Right)** from Section 6.4

## Overview

This experiment has a similar setup to [sec63_fig7left](../sec63_fig7left).
This experiment uses 8 machines in total (6 with GPUs).  The workload runs for approximately 60 minutes.  Afterwards, logs are collected from the machines and processed to produce figures presented in the paper.

## Requirements

* This experiment requires 6 workers with GPUs, a non-GPU machine for the controller, and a non-GPU machine for the client
* This experiment requires 10Gbit networking between controller and worker machines
* **This experiment is suitable for Workers with 16GB GPU Memory**  Please see "Experiment Customization" below.
* **This experiment is suitable for Workers with low RAM**

This experiment takes approximately 60 minutes to run.

The experiment will be initiated remotely over SSH by a master node.  The experiments assume that a password-free SSH connection can be used to execute commands remotely.

All machines should have Clockwork checked out under the same path.  On the master node, set `CLOCKWORK_BUILD` to the path to Clockwork's build directory (e.g. such that `${CLOCKWORK_BUILD}/worker` can be invoked).

## Experiment Configuration

Modify the following variables in `run.sh`:
* `client` hostname of machine that will run the client
* `controller` hostname of machine that will run the controller
* `workers` hostnames of 6 machines that will run the workers
* `username` username to use when SSH'ing
* `logdir` a path to send process outputs and logs.  This directory will be created on all machines.  At the end of the experiment, outputs will be copied back from machines to the master node from which the experiment was initiated.

Set `CLOCKWORK_BUILD` to Clockwork's build directory.  All nodes must check out Clockwork at the same location.

Set `CLOCKWORK_DISABLE_INPUTS=1`.  This will cause inputs to be generated at the controller instead of at the clients.

## Experiment Workflow

### Run the experiment

1. Ensure you have followed the basic Clockwork build, setup, and test steps described in the main Clockwork repository
1. Configure the experiment as described above
2. From this directory `sh ./run_in_background.sh` will execute `run.sh` in the background
3. On any machines, you can `tail` the processes at `{logdir}/slo-exp-2/log/[TIMESTAMP]`
4. On the master node form which the experiment was initiated, you can check progress by tailing `{logdir}/slo-exp-2/log/[TIMESTAMP]/run.log`
5. The experiment is over once `run.log` has output `Exiting`.  Experiment duration is roughly 40 minutes.

### Process the results

Upon completion, all necessary logs will be copied remotely back to the master node that initiated the experiment.

Run `python3 plotter.py -l {logdir}/slo-exp-2/log/[TIMESTAMP]` to plot the experiment graphs.

Plotting takes approximately 10 minutes.  Graphs are output to `./slo-exps/slo-exp-2/graphs/`

The graph produced is the one used in **Figure 7 (Left)**.

## Experiment Customization

### Workers with less than 32GB GPU Memory

Clockwork's experiments used 32GB Tesla v100 GPUs.  Some cloud providers offer v100 GPUs with less memory (e.g. 16GB).

This experiment does not fully utilize GPU memory, so it is possible to use GPUs with less memory and reproduce the same results.  To do this, Clockwork must be configured to expect less GPU memory.

On all worker machines, edit `config/default.cfg` and change `weights_cache_size` to `10737418240L`.

Common error messages that can happen when using different GPU configurations with different memory limits include:

```
  what():  [20:58:09] /home/jcmace/clockwork/src/clockwork/cache.cpp:237: Check failed: e == cudaSuccess || e == cudaErrorCudartUnloading: CUDA: out of memory
```
```
  what():  [21:03:51] /home/jcmace/clockwork/src/clockwork/model/cuda.cpp:80: cuModuleLoadData Error: CUDA_ERROR_OUT_OF_MEMORY
```

If the above errors occur, then consult the main README for how to adjust your configuration.

