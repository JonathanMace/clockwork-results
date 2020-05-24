# Running an Experiment

## Start the Experiment

`./run_in_background.sh`

## Log Directory

Logs are stored in `./logs/[YYYY]-[MM]-[DD]-[HH]-[mm]-[ss]/`

Example log directory: `./logs/2020-05-22-19-34-27/`

## Check Progress

`tail -f logs/2020-05-22-19-34-27/run.log`

## Generate Graphs

`python plotter3.py -l [LOGDIR]`

Example: `python plotter3.py -l ./logs/2020-05-22-19-34-27/`

# Experiment Log

## 2020-05-22-19-34-27

### Commit Details

Commit hash: `641cf61337a8f34e3ecd4d3cf1e3ab97052b0d00`

Commit message: `Tweak to infer batchsize calculation`

### Graphs produced:

`exp=clockwork-slo-exp-1_num-models=_dist=poisson_ts-2020-05-22-19-34-27.pdf`
