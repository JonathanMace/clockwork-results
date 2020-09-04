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

In general, before starting each experiment, update `client`, `controller`, `workers`, and `username` variables in all files of type `./[EXPDIR]/run.sh` (see the table below) with the appropriate hostnames and username.

#### Setting up a Clockwork Environment on a Machine via Docker

A Docker container is provided that contains the source code, environment and dependencies for each of the Clockwork main processes.

First, run the attached `setup/host_setup.sh' script on your machine. We assume the image runs Ubuntu 18.04 (or greater) and that it has NVIDIA drivers already installed.
We have run the script on an Amazon Web Services (AWS) `p3.2xlarge' GPU instance using the following image (AMI):
* Deep Learning Base AMI (Ubuntu 18.04) Version 28.0 - ami-0aead1ac269860fdd
Please ensure that TCP ports 2200, 12345 and 12346 are accessible by other Clockwork nodes.
This script will set up a variant of Docker with native GPU support.

Next, set up the Docker environment using the following script on each machine:
`setup/host_docker.sh'
When first run, it will grab and run the Clockwork Docker image from Docker Hub.
The image retrieved large (over 17GB) since it contains pre-compiled models and trace files.
It will launch a Docker environment reachable via ssh on port 2200 with the same authorized ssh keys
as the user on the host machine.


### Software Dependencies

The data analysis and plotting scripts are written in Python. They require `Python 3.x` and depend on `numpy`, `panda`, `matplotlib`, and `seaborn` libraries.

### Workloads

==TODO== 

### Organization

The repository is structured based on the Evaluation section in the paper. The following table summarizes different experiments in the paper and the directory containing the respective experiment scripts. The READMEs in the respective experiment directories explain the experiment in detail.

| Experiment Name / Section / Paragraph | Related Figures | Experiment Directory  |
| :------------- | :---------- | :----------- |
| 6.1. How does Clockwork Compare? | Figure 5 | [sec61_fig5](sec61_fig5) |
| 6.2. Does Clockwork Scale Up? | Figure 6 | [sec62_fig6](sec62_fig6) |
| 6.3. How Low Can Clockwork Go? | Figure 7 (Left) | [sec63_fig7left](sec63_fig7left) |
| 6.4. Can Clockwork Isolate Performance? | Figure 7 (Right) | [sec64_fig7right](sec64_fig7right) |
| 6.5. Is Clockwork Predictable? Paragraphs *Clockwork with realistic workloads* and *Predictable executions*. | Figures 8 and 9| [sec65_fig89](sec65_fig89) |
| 6.5. Is Clockwork Predictable? Paragraph *Tighter SLOs at large scale*. | Table | [sec65_table](sec65_table) |