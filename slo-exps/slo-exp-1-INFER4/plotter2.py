import matplotlib.pyplot as plt
import argparse
import os

expdir = os.path.dirname(os.path.realpath(__file__))
graphdir = expdir + "/graphs/"
if not os.path.exists(graphdir): os.makedirs(graphdir)

parser = argparse.ArgumentParser()
parser.add_argument('-l', '--logdir', help='Path to the log files', \
	type=str, required=True, dest='logdir')
args = parser.parse_args()
experiment_key = args.logdir.split("/")[-2]

exp_name = "slo-exp-1"
model_name = "Resnet50-v2"
distributions = ["poisson", "fixed-rate"]
rates = [200, 400, 800, 1600]
num_models_vals = [4, 16]

def get_lines_from_file(filename):
	try:
		with open(filename) as f:
			lines = f.readlines()
			return [x.strip() for x in lines]
	except:
		print("Reading " + filename + " failed")
		exit()

#def get_b1_latency_from_controller_log(filename):
#	lines = get_lines_from_file(logfile)
#
#	for line in lines:
#		if "b1=" in line:
#			return float(line.split()[10].split("=")[1])
#
#	print("Parsing " + logfile + " failed")
#	exit()

## Parse run.log file for experiment configs
#logfile = args.logdir + "/run.log"
#lines = get_lines_from_file(logfile)
#configs = []
#for line in lines:
#	if "Config:" in line: configs.append(line.split()[1])

def get_slo_violation_line(num_models, rate):
	# Parse controller request_telemetry to get the data
	config = "dist=" + distribution + "_rate=" + str(rate) + "_num-models=" + str(num_models)
	logfile = args.logdir + "/file=controller_" + config + "_request.csv"
	lines = get_lines_from_file(logfile)

	# Sliding window for SLO violation (0 counts as failure, 1 as successful)
	window_size = 4000
	sliding_window = [0] * window_size
	slo_violation_rate = []
	slo_violation_timestamp = []

	# Some sentinels
	first_relative_timestamp = 0
	first_absolute_timestamp = -1
	last_relative_timestamp = -1
	prev_slo_factor = -1

	# We ignore the header line of the request telemetry file
	for line in lines[1:]:

		try:
			tokens = line.split()
			timestamp = int(tokens[0])
			request_id = int(tokens[1])
			result = int(tokens[2])
			user_id = int(tokens[3])
			model_id = int(tokens[4])
			slo_factor = float(tokens[5])
			latency = int(tokens[6]) / 1000000.0 # convert from ns to ms
			deadline = int(tokens[7]) / 1000000.0 # convert from ns to ms
			deadline_met = int(tokens[8])
		except:
			if line == lines[-1]:
				continue # last line may not be flushed entirely, hence failed
			else:
				print("Parsing " + logfile + " failed")
				print("Parsing " + line + " failed")
				exit()
			
		# Update timestamps
		if first_absolute_timestamp == -1:
			first_absolute_timestamp = timestamp
		relative_timestamp = timestamp - first_absolute_timestamp
		last_relative_timestamp = relative_timestamp

		# Update SLO violate sliding window and rates
		# This logic might be slightly BUGGY if the timestamps are not in order!
		sliding_window = sliding_window[1:] + [deadline_met] # queue pop & push
		slo_violation_rate.append(sliding_window.count(0) / float(window_size))
		slo_violation_timestamp.append(relative_timestamp)

	return [slo_violation_timestamp, slo_violation_rate]

def get_slo_change_ts_and_labels(num_models, rate):
	# Parse controller request_telemetry to get the data
	config = "dist=" + distribution + "_rate=" + str(rate) + "_num-models=" + str(num_models)
	logfile = args.logdir + "/file=controller_" + config + "_request.csv"
	lines = get_lines_from_file(logfile)

	# Vectors to store SLO change timestamps
	slo_change_label = []
	slo_change_timestamp = []

	# Some sentinels
	first_relative_timestamp = 0
	first_absolute_timestamp = -1
	last_relative_timestamp = -1
	prev_slo_factor = -1

	# We ignore the header line of the request telemetry file
	for line in lines[1:]:

		try:
			tokens = line.split()
			timestamp = int(tokens[0])
			request_id = int(tokens[1])
			result = int(tokens[2])
			user_id = int(tokens[3])
			model_id = int(tokens[4])
			slo_factor = float(tokens[5])
			latency = int(tokens[6]) / 1000000.0 # convert from ns to ms
			deadline = int(tokens[7]) / 1000000.0 # convert from ns to ms
			deadline_met = int(tokens[8])
		except:
			if line == lines[-1]:
				continue # last line may not be flushed entirely, hence failed
			else:
				print("Parsing " + logfile + " failed")
				print("Parsing " + line + " failed")
				exit()
			
		# Update timestamps
		if first_absolute_timestamp == -1:
			first_absolute_timestamp = timestamp
		relative_timestamp = timestamp - first_absolute_timestamp
		last_relative_timestamp = relative_timestamp

		if user_id == 0 and slo_factor != prev_slo_factor \
			and slo_factor > prev_slo_factor: # since sometimes, requests are not ordered
			label = "{:05.2f}".format(slo_factor)
			if prev_slo_factor == -1: # if this is the first change
				label = label + "-->"
			else: # if this is not the first change
				label = "{:05.2f}".format(prev_slo_factor) + "-->" + label
			prev_slo_factor = slo_factor
			slo_change_label.append(label)
			slo_change_timestamp.append(relative_timestamp)

	slo_change_timestamp.append(last_relative_timestamp)
	slo_change_label.append("<--" + "{:05.2f}".format(slo_factor))

	return [slo_change_timestamp, slo_change_label]

for distribution in distributions:
	for num_models in num_models_vals:
		print("Plotting for " + str(num_models) + " models")

		try:
			# Plot graphs for this experiment run/config
			fig = plt.figure(figsize=(5, 2.5))
			ax = fig.add_subplot(111)
			
			#ax.set_yscale('log')
			#ax.set_xlim((0, last_relative_timestamp))
			#ax.set_ylim([1e-2, 1e2]) # HARD-CODED
			
			title = str(num_models) + " " + model_name + " models, " + distribution + \
				" open-loop client"
			ax.set_title(title)
			
			#logfile = args.logdir + "/file=controller_" + configs[0] + ".log"
			#b1_latency_ms = get_b1_latency_from_controller_log(logfile)
			
			xlabel = "SLO factor (deadline = SLO factor x single request latency for batch size 1)"
			plt.xlabel(xlabel)
			
			ax.set_ylabel('SLO violation rate', color="black")
			
			[A, B] = get_slo_change_ts_and_labels(num_models, rates[0])
			for a in A: plt.axvline(x=a, color='black', linewidth=1, linestyle='--')

			
			for rate in rates:
				try:
					print("Plotting for rate " + str(rate))
					[X, Y] = get_slo_violation_line(num_models, rate)
					plt.plot(X, Y, label=(str(rate) + " reqs/s"));
					print("Plotting for rate " + str(rate) + " done")
				except:
					print("Plotting for rate " + str(rate) + " failed")
					continue
			
			ax.legend(loc="center left", ncol=1, frameon=True, markerscale=8)
			plt.xticks(A, B, rotation=45, fontsize=7)

			plotfile = "exp=clockwork-" + exp_name + "_num-models=" + str(num_models) + \
				"_dist=" + distribution + "_rate=" + str(rate) + "-rps_ts-" + experiment_key + ".pdf"
			print("Generating " + plotfile)
			plt.savefig(graphdir + plotfile, bbox_inches='tight', transparent=False)
		except:
			print("Plotting for " + str(num_models) + " models failed")
			continue
	
plt.show()
exit()
