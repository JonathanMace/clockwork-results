# Running an Experiment

## Start the Experiment

`./run_in_background.sh`

## Log Directory

Logs are stored in `./logs/[YYYY]-[MM]-[DD]-[HH]-[mm]-[ss]/`

Example log directory: `./logs/2020-05-19-01-26-25/`

## Check Progress

`tail -f logs/2020-05-19-01-26-25/run.log`

## Generate Graphs

`python plotter2.py -l [LOGDIR]`

Example: `python plotter2.py -l ./logs/2020-05-19-01-26-25/`

# Experiment Log

## 2020-05-17-18-09-08

Snippets from `./log/2020-05-17-18-09-08/run.log`: `Starting Exp. slo-exp-2 with resnet50_v2 models`

### Graphs produced:

`exp=clockwork-slo-exp-2_num-models=dist=fixed-rate_rate-fg=250_num-bg=0_concurrency-bg=1ts-2020-05-19-01-26-25.png`

`exp=clockwork-slo-exp-2_num-models=dist=fixed-rate_rate-fg=250_num-bg=2_concurrency-bg=32ts-2020-05-19-01-26-25.png`

`exp=clockwork-slo-exp-2_num-models=dist=fixed-rate_rate-fg=250_num-bg=64_concurrency-bg=1ts-2020-05-19-01-26-25.png`

`exp=clockwork-slo-exp-2_num-models=dist=fixed-rate_rate-fg=500_num-bg=0_concurrency-bg=1ts-2020-05-19-01-26-25.png`

`exp=clockwork-slo-exp-2_num-models=dist=fixed-rate_rate-fg=500_num-bg=2_concurrency-bg=32ts-2020-05-19-01-26-25.png`

`exp=clockwork-slo-exp-2_num-models=dist=fixed-rate_rate-fg=500_num-bg=64_concurrency-bg=1ts-2020-05-19-01-26-25.png`

`exp=clockwork-slo-exp-2_num-models=dist=poisson_rate-fg=250_num-bg=0_concurrency-bg=1ts-2020-05-19-01-26-25.png`

`exp=clockwork-slo-exp-2_num-models=dist=poisson_rate-fg=250_num-bg=2_concurrency-bg=32ts-2020-05-19-01-26-25.png`

`exp=clockwork-slo-exp-2_num-models=dist=poisson_rate-fg=250_num-bg=64_concurrency-bg=1ts-2020-05-19-01-26-25.png`

`exp=clockwork-slo-exp-2_num-models=dist=poisson_rate-fg=500_num-bg=0_concurrency-bg=1ts-2020-05-19-01-26-25.png`

`exp=clockwork-slo-exp-2_num-models=dist=poisson_rate-fg=500_num-bg=2_concurrency-bg=32ts-2020-05-19-01-26-25.png`

`exp=clockwork-slo-exp-2_num-models=dist=poisson_rate-fg=500_num-bg=64_concurrency-bg=1ts-2020-05-19-01-26-25.png`
