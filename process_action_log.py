import json
import subprocess
import argparse
import time
import numpy as np
import math
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

import warnings
warnings.filterwarnings("ignore")


parser = argparse.ArgumentParser(description='Process an action log file')
parser.add_argument('-i', "--inputfile", metavar="INPUTFILE", type=str, default="/local/clockwork_action_log.tsv", help="Path to a clockwork_action_log.tsv file.  Uses /local/clockwork_action_log.tsv by default.")
parser.add_argument('-o', "--outputdir", metavar="OUTPUTDIR", type=str, default=".", help="Directory to put the processed output.  Directory will be created if it does not exist.")


def percentiles(df, series):
    ts = df.count()[[]]
    ts["max"] = series.max()
    ts["p99"] = series.quantile(0.99)
    ts["p90"] = series.quantile(0.9)
    ts["p50"] = series.quantile(0.5)
    ts["p10"] = series.quantile(0.1)
    ts["p01"] = series.quantile(0.01)
    ts["min"] = series.min()
    return ts

def plot_percentiles(series, ax):
    series.plot(kind='line',y='max',ax=ax)
    series.plot(kind='line',y='p99',ax=ax)
    series.plot(kind='line',y='p90',ax=ax)
    series.plot(kind='line',y='p50',ax=ax)
    series.plot(kind='line',y='p10',ax=ax)
    series.plot(kind='line',y='p01',ax=ax)
    series.plot(kind='line',y='min',ax=ax)

def plot_utilization_and_goodput_timeseries(args, df):
    gpu_count = len(df.groupby(["gpu_id", "worker_id"]))
    bucket_duration = 60 * 1000000000

    grouped = df.groupby("t_min")
    ts = grouped.count()[[]]

    ts["actions_per_second"] = grouped.t.count() / bucket_duration
    ts["utilization"] = 100 * grouped.worker_exec_duration.sum() / (bucket_duration) / gpu_count
    ts["goodput"] = 100 * grouped.goodput.sum() / (bucket_duration) / gpu_count

    plt.clf()
    ax = plt.gca()
    ts.plot(kind='line',y='utilization',ax=ax, label="GPU utilization")
    ts.plot(kind='line',y='goodput', color='red', ax=ax, label="GPU utilization goodput")
    plt.title("GPU utilization and goodput")
    plt.xlabel("Time (minutes)")
    plt.ylabel("Utilization (%)")
    plt.savefig("%s/%s.pdf" % (args.outputdir, "utilization"))


def plot_action_duration_timeseries(args, df):
    df["non_exec_duration"] = (df.controller_action_duration - df.worker_exec_duration) / 1000000.0

    grouped = df.groupby("t_min")
    ts = percentiles(grouped, grouped.non_exec_duration)

    plt.clf()
    ax = plt.gca()

    plot_percentiles(ts, ax)

    plt.title("Action RTT excluding exec time")
    plt.xlabel("Time (minutes)")
    plt.ylabel("RTT (ms)")
    plt.savefig("%s/%s.pdf" % (args.outputdir, "action_rtt"))

def plot_clocks(args, df):

    df["clock_delta"] = df.worker_gpu_clock - df.expected_gpu_clock

    grouped = df.groupby("t_min")
    ts1 = percentiles(grouped, grouped.worker_gpu_clock)
    ts2 = percentiles(grouped, grouped.clock_delta)

    plt.clf()
    ax = plt.gca()
    fig, axs = plt.subplots(2)
    fig.suptitle("GPU clock speed")

    plot_percentiles(ts1, axs[0])

    axs[0].set(xlabel="", ylabel="Clock Speed (MHz)")
    #axs[0].set_ylim(ymin=0)

    plot_percentiles(ts2, axs[1])

    axs[1].set(xlabel="Time (minutes)", ylabel="Clock Delta (MHz)")
    plt.savefig("%s/%s.pdf" % (args.outputdir, "clock"))

def plot_execution_time_predictions(args, df):

    # Prediction errors
    df["exec_error"] = df.expected_exec_duration - df.worker_exec_duration
    df["exec_error_relative"] = 100 * df.exec_error / df.worker_exec_duration

    grouped = df.groupby("t_min")
    ts1 = percentiles(grouped, grouped.exec_error)
    ts2 = percentiles(grouped, grouped.exec_error_relative)

    plt.clf()
    ax = plt.gca()
    fig, axs = plt.subplots(3)
    fig.suptitle("Execution Time Error (Predicted - Actual)")
    plot_percentiles(ts1, axs[0])
    axs[0].set(xlabel="", ylabel="Error (ms)")
    plot_percentiles(ts2, axs[1])
    axs[1].set(xlabel="Time (minutes)", ylabel="Error (%)")
    plot_percentiles(ts2, axs[2])
    axs[2].set(xlabel="Time (minutes)", ylabel="Error (%)")
    axs[2].set_ylim(ymin=-5, ymax=5)
    plt.savefig("%s/%s.pdf" % (args.outputdir, "prediction_error"))

def plot_completion_time_predictions(args, df):

    df["completion_error"] = df.expected_exec_complete - df.worker_exec_complete
    df["completion_error_relative"] = 100 * df.completion_error / df.worker_exec_complete

    grouped = df.groupby("t_min")
    ts1 = percentiles(grouped, grouped.completion_error)
    ts2 = percentiles(grouped, grouped.completion_error_relative)

    plt.clf()
    ax = plt.gca()
    fig, axs = plt.subplots(3)
    fig.suptitle("Completion Time Error (Predicted - Actual)")
    plot_percentiles(ts1, axs[0])
    axs[0].set(xlabel="", ylabel="Error (ms)")
    plot_percentiles(ts2, axs[1])
    axs[1].set(xlabel="Time (minutes)", ylabel="Error (%)")
    plot_percentiles(ts2, axs[2])
    axs[2].set(xlabel="Time (minutes)", ylabel="Error (%)")
    axs[2].set_ylim(ymin=-5, ymax=5)
    plt.savefig("%s/%s.pdf" % (args.outputdir, "completion_error"))

def plot_throughput_batchsize_scatter(args, df):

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
    plt.savefig("%s/%s.pdf" % (args.outputdir, "throughput_batchsize_scatter"))

def plot_throughput_batchsize_scatter_windowed(args, df):

    grouped = df.groupby(["t_sec", "model_id"])

    windowed_data = grouped.count()[[]]
    windowed_data["throughput"] = grouped.batch_size.sum()
    windowed_data["batchsize_mean"] = grouped.batch_size.mean()
    windowed_data = windowed_data.reset_index()

    plt.clf()
    ax = plt.gca()
    plt.hist2d(windowed_data.batchsize_mean, windowed_data.throughput, weights=windowed_data.batchsize_mean, bins=100, cmap='Blues')
    # windowed_data.plot(kind='scatter',x='batchsize_mean', y='throughput',ax=ax, s=.1)
    # sns.kdeplot(windowed_data.batchsize_mean, windowed_data.throughput, cmap="Reds", shade=True)
    plt.title("Model throughput vs. average batch size, per model, per 1sec window")
    plt.ylabel("Model throughput")
    plt.xlabel("Average batch size")
    plt.savefig("%s/%s.pdf" % (args.outputdir, "throughput_batchsize_scatter_windowed"))



def process(args):
    outputdir = args.outputdir

    # Read raw data
    print("Loading %s" % args.inputfile)
    df = pd.read_csv(args.inputfile, sep="\t", header=0)
    print("Loaded %d rows" % (len(df)))

    # Drop NaN values which come from incomplete final row output
    df = df.dropna() 

    # Drop error actions
    df = df[df.status == 0]

    # Add a bucket column per second and minute
    df["t_sec"] = ((df.t - min(df.t)) / 1000000000).astype("int64")
    df["t_min"] = ((df.t - min(df.t)) / 60000000000).astype("int64")

    print("Plotting")

    plot_utilization_and_goodput_timeseries(args, df)
    plot_action_duration_timeseries(args, df)
    plot_clocks(args, df)
    plot_execution_time_predictions(args, df)
    plot_completion_time_predictions(args, df)
    plot_throughput_batchsize_scatter(args, df)
    plot_throughput_batchsize_scatter_windowed(args, df)




if __name__ == '__main__':
    args = parser.parse_args()
    exit(process(args))