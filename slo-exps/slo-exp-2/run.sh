#!/usr/bin/bash

echo "Compile Clockwork binaries"
make clean -C ${CLOCKWORK_BUILD}/
if [[ $? -ne 0 ]] ; then
    exit 1
fi
make -j40 -C ${CLOCKWORK_BUILD}/
if [[ $? -ne 0 ]] ; then
    exit 1
fi

EXP_DIR="/home/arpanbg/dev/my/clockwork-results/slo-exps/slo-exp-2"
timestamp=`date "+%Y-%m-%d-%H-%M-%S"`
logdir="${EXP_DIR}/logs/${timestamp}"
if [ $# -gt 0 ]
then
	logdir=${1}
fi
mkdir -p ${logdir}

username="arpanbg"
worker="volta08"
controller="volta06"

exp_name="slo-exp-2"
model="resnet50_v2"

echo "Starting Exp. ${exp_name} with ${model} models"
echo "The experiment log directory is ${logdir}"

################################################################################

declare -a dists=("poisson" "fixed-rate")
declare -a num_bgs=(0 2 64)

# Latency-sensitive (foreground or FG) workload
num_fg=2
rate_fg_min=250
rate_fg_max=500
slo_fg_start=1
slo_fg_end=100
slo_inc_by=1.5
slo_op="mul"
period=30

# Batch (background or BG) workload
slo_bg=0 # is assigned by the scheduler to YEAR_NS

echo "Sleeping 10s"
sleep 10s

################################################################################

echo "Starting experiment"

for dist in "${dists[@]}"
do

	rate_fg=${rate_fg_min}
	until [ ${rate_fg} -gt ${rate_fg_max} ]
	do

		for num_bg in "${num_bgs[@]}"
		do
			if [[ ${num_bg} -eq 0 ]]
			then
				concurrency_bg=1
			else
				((concurrency_bg=64 / num_bg))
			fi

			config="dist=${dist}_rate-fg=${rate_fg}_num-bg=${num_bg}_concurrency-bg=${concurrency_bg}"
			echo "Config: ${config}" # Needed for Plotter script

			echo "Start Clockwork worker remotely on host ${worker}"
			logfile="${logdir}/file=worker_${config}.log"
			remote_cmd="nohup ${CLOCKWORK_BUILD}/worker > ${logfile} 2>&1 < /dev/null & echo \$!"
			WORKER_PID=$(ssh -o StrictHostKeyChecking=no -l ${username} ${worker} "${remote_cmd}")
			echo "Worker process's PID ${WORKER_PID}"
			
			echo "Sleeping 10s"
			sleep 10s
			
			echo "Start Clockwork controller remotely on host ${controller}"
			logfile="${logdir}/file=controller_${config}.log"
			telemetryfile="${logdir}/file=controller_${config}_"
			remote_cmd="nohup ${CLOCKWORK_BUILD}/controller SIMPLE ${worker}:12345 ${telemetryfile} > ${logfile} 2>&1 < /dev/null & echo \$!"
			CONTROLLER_PID=$(ssh -o StrictHostKeyChecking=no -l ${username} ${controller} "${remote_cmd}")
			echo "Controller process's PID ${CONTROLLER_PID}"
			
			echo "Sleeping 10s"
			sleep 10s
			
			#./client volta06:12346 slo-exp-2 resnet50_v2    2 poisson 500  100 200 2 mul 100000    0 32 100000
			echo "Starting Clockwork poisson-open-loop client locally"
			logfile="${logdir}/file=client_${config}.log"
			${CLOCKWORK_BUILD}/client ${controller}:12346 ${exp_name} ${model} \
				${num_fg} ${dist} ${rate_fg} ${slo_fg_start} ${slo_fg_end} ${slo_inc_by} ${slo_op} ${period} \
				${num_bg} ${concurrency_bg} ${slo_bg} > ${logfile} 2>&1 &
			CLIENT_PID=$!
			echo "Client process's PID ${CLIENT_PID}" 
			echo "Waiting for the Client process to finish"
			wait ${CLIENT_PID}
			
			echo "Stop Clockwork controller on host ${controller}"
			remote_cmd="kill -2 ${CONTROLLER_PID}"
			ssh -o StrictHostKeyChecking=no -l ${username} ${controller} "${remote_cmd}"
			
			echo "Stop Clockwork worker on host ${worker}"
			remote_cmd="kill -9 ${WORKER_PID}"
			ssh -o StrictHostKeyChecking=no -l ${username} ${worker} "${remote_cmd}"
			
			echo "Sleeping 10s"
			sleep 10s

		done # until [ ${num_bg} -gt ${num_bg_max} ]
	
		((rate_fg=rate_fg * 2))

	done # until [ ${rate_fg} -gt ${rate_fg_max} ]

done # for dist in "${dists[@]}"

	
echo "Exiting"
