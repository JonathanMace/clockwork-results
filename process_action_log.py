import json
import subprocess
import argparse
import time
import numpy as np
import math
import pandas as pd
import matplotlib.pyplot as plt
import pandas as pd


parser = argparse.ArgumentParser(description='Process an action log file')
parser.add_argument('-i', "--inputfile", metavar="INPUTFILE", type=str, default="/local/clockwork_action_log.tsv", help="Path to a clockwork_action_log.tsv file.  Uses /local/clockwork_action_log.tsv by default.")
parser.add_argument('-o', "--outputdir", metavar="OUTPUTDIR", type=str, default="output", help="Directory to put the processed output.  Directory will be created if it does not exist.")

def process(args):
    outputdir = args.outputdir

    # Read raw data
    df = pd.read_csv(args.inputfile, sep="\t", header=0)

    # Drop NaN values which come from incomplete final row output
    df = df.dropna() 

    # Drop error actions
    df = df[df.status == 0]

    # Add a bucket column per second and minute
    df["t_sec"] = ((df.t - min(df.t)) / 1000000000).astype("int64")
    df["t_min"] = ((df.t - min(df.t)) / 60000000000).astype("int64")

    # Prediction errors
    df["exec_error_absolute"] = df.expected_exec_duration - df.worker_exec_duration
    df["exec_error_relative"] = df.exec_error_absolute / df.worker_exec_duration
    df["exec_error_relative_sq"] = df.exec_error_relative * df.exec_error_relative
    df["exec_error_absolute_magnitude"] = df.exec_error_absolute.abs()
    df["exec_error_relative_magnitude"] = df.exec_error_relative.abs()

    df["completion_error_absolute"] = df.expected_exec_complete - df.worker_exec_complete
    df["completion_error_relative"] = df.completion_error_absolute / df.worker_exec_complete
    df["completion_error_relativeto_exec"] = df.completion_error_absolute / df.worker_exec_duration
    df["completion_error_absolute_magnitude"] = df.completion_error_absolute.abs()
    df["completion_error_relative_magnitude"] = df.completion_error_relative.abs()

    # This is all queueing time (e.g. 20ms scheduling buffer) + network time
    df["non_exec_duration"] = df.controller_action_duration - df.worker_exec_duration

    # Clocks
    df["clock_change"] = df.worker_gpu_clock - df.expected_gpu_clock
    df["clock_change_abs"] = (df.worker_gpu_clock - df.expected_gpu_clock).abs()
    df["clock_change_relative"] = df.clock_change / df.expected_gpu_clock

    # Unroll batch size
    df["b1"] = df.batch_size == 1
    df["b2"] = df.batch_size == 2
    df["b4"] = df.batch_size == 4
    df["b8"] = df.batch_size == 8
    df["b16"] = df.batch_size == 16

    gpu_count = len(df.groupby(["gpu_id", "worker_id"]))

    grouped = df.groupby("t_min")

    # Create timeseries
    bucket_duration = 60
    ts = grouped.count()[[]]
    ts["actions_per_second"] = grouped.t.count() / bucket_duration
    ts["utilization"] = 100 * grouped.worker_exec_duration.sum() / (bucket_duration * 1000000000) / gpu_count
    ts["goodput"] = 100 * grouped.goodput.sum() / (bucket_duration * 1000000000) / gpu_count
    ts["max_overpredict"] = grouped.exec_error_absolute.max() / 1000000.0
    ts["max_overpredict_relative"] = 100 * grouped.exec_error_relative.max()
    ts["max_underpredict"] = -grouped.exec_error_absolute.min() / 1000000.0
    ts["max_underpredict_relative"] = -100 * grouped.exec_error_relative.min()
    ts["max_completion_overpredict"] = grouped.completion_error_absolute.max() / 1000000.0
    ts["max_completion_overpredict_relative"] = 100 * grouped.completion_error_relative.max()
    ts["max_completion_underpredict"] = -grouped.completion_error_absolute.min() / 1000000.0
    ts["max_completion_underpredict_relative"] = -100 * grouped.completion_error_relative.min()
    ts["mean_error"] = grouped.exec_error_absolute_magnitude.mean() / 1000000.0
    ts["mean_error_relative"] = 100 * grouped.exec_error_relative_magnitude.mean()
    ts["p99_error"] = grouped.exec_error_absolute_magnitude.quantile(q=0.99) / 1000000.0
    ts["p99_error_relative"] = 100 * grouped.exec_error_relative_magnitude.quantile(q=0.99)
    ts["mean_completion_error"] = grouped.completion_error_absolute_magnitude.mean() / 1000000.0
    ts["mean_completion_error_relative"] = 100 * grouped.exec_error_relative_magnitude.mean()
    ts["p99_completion_error"] = grouped.completion_error_absolute_magnitude.quantile(q=0.99) / 1000000.0
    ts["p99_completion_error_relative"] = 100 * grouped.exec_error_relative_magnitude.quantile(q=0.99)
    ts["rmse"] = (grouped.exec_error_relative_sq.sum() / grouped.exec_error_relative_sq.count())**(1/2)
    ts["b1"] = grouped.b1.sum()
    ts["b2"] = grouped.b2.sum()
    ts["b4"] = grouped.b4.sum()
    ts["b8"] = grouped.b8.sum()
    ts["b16"] = grouped.b16.sum()
    ts["min_clock"] = grouped.worker_gpu_clock.min()
    ts["mean_clock"] = grouped.worker_gpu_clock.mean()
    ts["max_clock"] = grouped.worker_gpu_clock.max()
    ts["min_clock_delta"] = -grouped.clock_change.min()
    ts["mean_clock_delta"] = grouped.clock_change_abs.mean()
    ts["p99_clock_delta"] = grouped.clock_change_abs.quantile(q=0.99)
    ts["max_clock_delta"] = grouped.clock_change.max()
    ts["non_exec_duration_max"] = grouped.non_exec_duration.max() / 1000000.0
    ts["non_exec_duration_mean"] = grouped.non_exec_duration.mean() / 1000000.0



    plt.clf()
    ax = plt.gca()
    ts.plot(kind='line',y='utilization',ax=ax, label="GPU utilization")
    ts.plot(kind='line',y='goodput', color='red', ax=ax, label="GPU utilization goodput")
    plt.title("GPU utilization and goodput")
    plt.xlabel("Time (minutes)")
    plt.ylabel("Utilization (%)")
    plt.savefig("%s/%s.pdf" % (outputdir, "utilization"))

    plt.clf()
    ax = plt.gca()
    ts.plot(kind='line',y='non_exec_duration_max',ax=ax, label="Max")
    ts.plot(kind='line',y='non_exec_duration_mean',ax=ax, label="Mean")
    plt.title("Action RTT excluding exec time")
    plt.xlabel("Time (minutes)")
    plt.ylabel("RTT (ms)")
    plt.savefig("%s/%s.pdf" % (outputdir, "action_rtt"))

    plt.clf()
    ax = plt.gca()
    fig, axs = plt.subplots(2)
    fig.suptitle("GPU clock speed")
    ts.plot(kind='line',y='min_clock', ax=axs[0], label="Min")
    ts.plot(kind='line',y='mean_clock', ax=axs[0], label="Mean")
    ts.plot(kind='line',y='max_clock', ax=axs[0], label="Max")
    axs[0].set(xlabel="", ylabel="Clock Speed (MHz)")
    #axs[0].set_ylim(ymin=0)
    ts.plot(kind='line',y='min_clock_delta', ax=axs[1], label="Down")
    ts.plot(kind='line',y='mean_clock_delta', ax=axs[1], label="Mean")
    ts.plot(kind='line',y='p99_clock_delta', ax=axs[1], label="p99")
    ts.plot(kind='line',y='max_clock_delta', ax=axs[1], label="Up")
    axs[1].set(xlabel="Time (minutes)", ylabel="Clock Delta (MHz)")
    axs[1].set_ylim(ymin=0)
    plt.savefig("%s/%s.pdf" % (outputdir, "clock"))

    plt.clf()
    ax = plt.gca()
    fig, axs = plt.subplots(4)
    fig.suptitle("Execution Time Prediction Error")
    ts.plot(kind='line',y='max_overpredict_relative', ax=axs[0], label="Overpredict")
    ts.plot(kind='line',y='max_underpredict_relative', ax=axs[0], label="Underpredict")
    axs[0].set(xlabel="", ylabel="Max Error (%)")
    axs[0].set_ylim(ymin=0)
    ts.plot(kind='line',y='max_overpredict', ax=axs[1], label="Overpredict")
    ts.plot(kind='line',y='max_underpredict', ax=axs[1], label="Underpredict")
    axs[1].set(xlabel="Time (minutes)", ylabel="Max Error (ms)")
    axs[1].set_ylim(ymin=0)
    ts.plot(kind='line',y='mean_error_relative', ax=axs[2], label="Mean")
    ts.plot(kind='line',y='p99_error_relative', ax=axs[2], label="P99")
    axs[2].set(xlabel="Time (minutes)", ylabel="Error (%)")
    axs[2].set_ylim(ymin=0)
    ts.plot(kind='line',y='mean_error', ax=axs[3], label="Mean")
    ts.plot(kind='line',y='p99_error', ax=axs[3], label="P99")
    axs[3].set(xlabel="Time (minutes)", ylabel="Error (ms)")
    axs[3].set_ylim(ymin=0)
    plt.savefig("%s/%s.pdf" % (outputdir, "prediction_error"))

    plt.clf()
    ax = plt.gca()
    fig, axs = plt.subplots(4)
    fig.suptitle("Completion Time Prediction Error")
    ts.plot(kind='line',y='max_completion_overpredict_relative', ax=axs[0], label="Overpredict")
    ts.plot(kind='line',y='max_completion_underpredict_relative', ax=axs[0], label="Underpredict")
    axs[0].set(xlabel="", ylabel="Max Error (%)")
    axs[0].set_ylim(ymin=0)
    ts.plot(kind='line',y='max_completion_overpredict', ax=axs[1], label="Overpredict")
    ts.plot(kind='line',y='max_completion_underpredict', ax=axs[1], label="Underpredict")
    axs[1].set(xlabel="Time (minutes)", ylabel="Max Error (ms)")
    axs[1].set_ylim(ymin=0)
    ts.plot(kind='line',y='mean_completion_error_relative', ax=axs[2], label="Mean")
    ts.plot(kind='line',y='p99_completion_error_relative', ax=axs[2], label="P99")
    axs[2].set(xlabel="Time (minutes)", ylabel="Error (%)")
    axs[2].set_ylim(ymin=0)
    ts.plot(kind='line',y='mean_completion_error', ax=axs[3], label="Mean")
    ts.plot(kind='line',y='p99_completion_error', ax=axs[3], label="P99")
    axs[3].set(xlabel="Time (minutes)", ylabel="Error (ms)")
    axs[3].set_ylim(ymin=0)
    plt.savefig("%s/%s.pdf" % (outputdir, "completion_error"))

    duration = (df["t"].max() - df["t"].min()) / 1000000000

    # Create scatter plots
    grouped = df.groupby("model_id")

    models = grouped.count()[[]]
    models["throughput"] = grouped.batch_size.sum() / duration
    models["batchsize_mean"] = grouped.batch_size.mean()

    plt.clf()
    ax = plt.gca()
    models.plot(kind='scatter',x='batchsize_mean', y='throughput',ax=ax)
    plt.title("Model throughput vs. average batch size")
    plt.ylabel("Model throughput")
    plt.xlabel("Average batch size")
    plt.savefig("%s/%s.pdf" % (outputdir, "throughput_batchsize_scatter"))


    grouped = df.groupby(["t_sec", "model_id"])

    windowed_data = grouped.count()[[]]
    windowed_data["throughput"] = grouped.batch_size.sum()
    windowed_data["batchsize_mean"] = grouped.batch_size.mean()
    windowed_data = windowed_data.reset_index()

    plt.clf()
    ax = plt.gca()
    windowed_data.plot(kind='scatter',x='batchsize_mean', y='throughput',ax=ax, s=.1)
    plt.title("Model throughput vs. average batch size, per model, per 1sec window")
    plt.ylabel("Model throughput")
    plt.xlabel("Average batch size")
    plt.savefig("%s/%s.pdf" % (outputdir, "throughput_batchsize_scatter_windowed"))



if __name__ == '__main__':
    args = parser.parse_args()
    exit(process(args))