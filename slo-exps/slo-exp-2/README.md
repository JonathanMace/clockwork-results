# Running an Experiment

## Start the Experiment

`./run_in_background.sh`

## Log Directory

Logs are stored in `./logs/[YYYY]-[MM]-[DD]-[HH]-[mm]-[ss]/`

Example log directory: `./logs/2020-05-22-21-28-14/`

## Check Progress

`tail -f logs/2020-05-22-21-28-14/run.log`

## Generate Graphs

`python plotter2.py -l [LOGDIR]`

Example: `python plotter2.py -l ./logs/2020-05-22-21-28-14/`

# Experiment Log

## 2020-05-22-21-28-14

### Graphs produced:

`exp=clockwork-slo-exp-2_dist=poisson_ts-2020-05-22-21-28-14.pdf`
