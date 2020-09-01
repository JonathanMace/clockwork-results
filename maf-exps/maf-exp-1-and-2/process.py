import json
import subprocess
import argparse
import time
import numpy as np
import math
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MaxNLocator
import seaborn as sns
import os.path

import warnings
warnings.filterwarnings("ignore")

parser = argparse.ArgumentParser(description='Process clockwork_request_log.tsv and clockwork_action_log.tsv')
parser.add_argument('-i', "--inputdir", metavar="INPUTDIR", type=str, default="/local", help="Path to a directory containing clockwork_request_log.tsv and clockwork_action_log.tsv.  Uses /local by default")
parser.add_argument('-o', "--outputdir", metavar="OUTPUTDIR", type=str, default=".", help="Directory to put the processed output.  Directory will be created if it does not exist.")
parser.add_argument('-l', "--leadin", metavar="LEADIN", type=int, default=600, help="Exclude the first LEADIN seconds of data.  Default 600 (10 minutes).")
parser.add_argument('-d', "--duration", metavar="DURATION", type=int, default=-1, help="Include the first DURATION seconds of data.  Set to -1 to include all data.  Default -1.")
parser.add_argument('-b', "--bucketsize", metavar="BUCKETSIZE", type=int, default=60, help="Interval size for time series data.  Default 60 (1 minute).")

def get_logfiles(logdir):
    logfiles = []
    config = 0
    while True:
        config += 1
        requestfile = logdir + "/" + "file=controller_" + str(config) + "_request.tsv"
        actionsfile = logdir + "/" + "file=controller_" + str(config) + "_action.tsv"
        if (os.path.isfile(actionsfile) and os.path.isfile(requestfile)):
            logfiles.append([config, requestfile, actionsfile])
        else:
            break
    return logfiles

def load_log(filename, leadin, duration):
    df = pd.read_csv(filename, sep="\t", header=0)
    df = df.dropna()


    leadin_ns = leadin * 1000000000
    duration_ns = duration * 1000000000

    t_min = df.t.min() + leadin_ns
    t_max = df.t.max()
    if duration != -1:
        t_max = min(df.t.max(), t_min+duration_ns)

    df = df[(df.t >= t_min) & (df.t <= t_max)]

    print("Results: %f to %f" % (t_min / 1000000000, t_max / 1000000000))

    return df


def make_regular_cdf(actions, requests):
    num_points = 1000
    quantiles = np.linspace(0, 1, num=num_points)

    return make_cdf_data(actions, requests, quantiles)


def make_tail_cdf(actions, requests):
    num_points = 1000
    num_elements = max(len(actions), len(requests))

    quantiles = 1 - 1 / np.logspace(0, np.log10(num_elements), num=num_points)
    ys = np.linspace(0, np.log10(num_elements), num=num_points)

    data = make_cdf_data(actions, requests, quantiles)
    data["y"] = ys

    return data


def make_cdf_data(actions, requests, quantiles):

    actions["prediction_error"] = actions.worker_exec_duration - actions.expected_exec_duration
    actions["prediction_error_ratio"] = actions.prediction_error / actions.worker_exec_duration
    actions["completion_error"] = actions.worker_exec_complete - actions.expected_exec_complete
    actions["completion_error_ratio"] = actions.completion_error / actions.worker_exec_complete

    data = {
    "quantile": quantiles
    }

    metrics = [
        "prediction_error",
        "prediction_error_ratio",
        "completion_error",
        "completion_error_ratio",
    ]
    actiontypes = {
        "load": 1,
        "infer": 2
    }

    for metric in metrics:
        for action, actiontype in actiontypes.items():
            filtered = actions[actions.action_type == actiontype]

            outputname = "%s_%s_over" % (action, metric)
            data[outputname] = filtered[filtered[metric] >= 0][metric].quantile(quantiles)

            outputname = "%s_%s_under" % (action, metric)
            data[outputname] = (filtered[filtered[metric] <=0][metric] * -1).quantile(quantiles)

    data["latency"] = requests.latency.quantile(quantiles)
    data["cold"] = requests[requests.arrival_count == 0].latency.quantile(quantiles)
    data["hot"] = requests[requests.arrival_count > 0].latency.quantile(quantiles)


    return pd.DataFrame(data)


def make_timeseries(requests, actions, intervalsize):
    t_min = max(requests.t.min(), actions.t.min())
    t_max = min(requests.t.max(), actions.t.max())
    bucketsize = intervalsize * 1000000000
    actions["bucket"] = ((actions.t - t_min) / bucketsize).astype("int64")
    actions["batch_size_sum"] = actions.batch_size * actions.batch_size
    requests["bucket"] = ((requests.t - t_min) / bucketsize).astype("int64")
    data = {
    "bucket": requests.bucket.unique()
    }
    data["t"] = data["bucket"] * intervalsize / 60.0  # time in minutes
    data["throughput"] = requests.groupby("bucket").t.count() / intervalsize
    data["goodput"] = requests[(requests.result == 0) & (requests.deadline_met == True)].groupby("bucket").t.count() / intervalsize
    data["batchsize"] = actions[(actions.action_type == 2)].groupby("bucket").batch_size_sum.sum() / actions[(actions.action_type == 2)].groupby("bucket").batch_size.sum()
    data["coldstart"] = requests[(requests.result == 0) & (requests.arrival_count == 0)].groupby("bucket").is_coldstart.count() / intervalsize
    data["warmstart"] = requests[(requests.result == 0) & (requests.arrival_count > 0)].groupby("bucket").is_coldstart.count() / intervalsize
    data["coldmodel"] = requests[(requests.result == 0) & (requests.arrival_count == 0)].groupby("bucket").model_id.nunique()
    data["models"] = requests.groupby("bucket").model_id.nunique()
    data["latency_median"] = requests.groupby("bucket").latency.quantile(0.5)
    data["latency_p99"] = requests.groupby("bucket").latency.quantile(0.99)
    data["latency_max"] = requests.groupby("bucket").latency.max()
    data["warmmodel"] = requests[(requests.result == 0) & (requests.arrival_count > 0)].groupby("bucket").model_id.nunique()

    datadf = pd.DataFrame(data)
    datadf = datadf.fillna(0)
    return datadf


def plot_regular_cdf(df, outputfile):
    plt.clf()
    ax = plt.gca()

    df.plot(kind='line',y='quantile', x="latency", ax=ax)
    plt.title("Request Latency CDF")
    plt.ylabel("Percentile")
    plt.xlabel("Request Latency (nanos)")
    plt.savefig(outputfile)


def plot_tail_cdf(df, outputfile):
    plt.clf()
    ax = plt.gca()

    def format_fn(tick_val, tick_pos):
        percentile = (100 - math.pow(10, 2-tick_val))
        return "%s" % str(percentile)

    ax.yaxis.set_major_formatter(FuncFormatter(format_fn))
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))

    df.plot(kind='line',y='y', x="latency", ax=ax)
    plt.title("Request Latency CDF")
    plt.ylabel("Percentile")
    plt.xlabel("Request Latency (nanos)")
    plt.savefig(outputfile)


def plot_throughput(df, outputfile):
    plt.clf()
    ax = plt.gca()
    df.plot(kind='line',x='t',y='goodput',ax=ax)
    df.plot(kind='line',x='t',y='throughput',ax=ax)
    plt.title("Throughput & Goodput")
    plt.xlabel("Time (min)")
    plt.ylabel("Requests/second")
    plt.savefig(outputfile)


def plot_latency(df, outputfile):
    plt.clf()
    ax = plt.gca()
    df.plot(kind='line',x='t',y='latency_median',ax=ax)
    df.plot(kind='line',x='t',y='latency_p99',ax=ax)
    df.plot(kind='line',x='t',y='latency_max',ax=ax)
    plt.title("Request Latency")
    plt.xlabel("Time (min)")
    plt.ylabel("Latency (ns)")
    plt.savefig(outputfile)


def plot_batchsize(df, outputfile):
    plt.clf()
    ax = plt.gca()
    df.plot(kind='line',x='t',y='batchsize',ax=ax)
    plt.title("Mean Batchsize")
    plt.xlabel("Time (min)")
    plt.ylabel("Batchsize")
    plt.savefig(outputfile)


def plot_coldmodels(df, outputfile):
    plt.clf()
    ax = plt.gca()
    df.plot(kind='line',x='t',y='coldmodel',ax=ax)
    plt.title("Cold Models")
    plt.xlabel("Time (min)")
    plt.ylabel("# Cold Models")
    plt.savefig(outputfile)


def plot_coldstarts(df, outputfile):
    plt.clf()
    ax = plt.gca()
    df.plot(kind='line',x='t',y='coldstart',ax=ax)
    plt.title("Cold Starts")
    plt.xlabel("Time (min)")
    plt.ylabel("# Cold Starts")
    plt.savefig(outputfile)



def process(args):
    inputdir = args.inputdir
    outputdir = args.outputdir

    for config, requestfile, actionsfile in get_logfiles(inputdir):
        print(config, requestfile, actionsfile)
        requests = load_log(requestfile, args.leadin, args.duration)
        actions = load_log(actionsfile, args.leadin, args.duration)
        cdfdata = make_regular_cdf(actions, requests)
        taildata = make_tail_cdf(actions, requests)
        timeseriesdata = make_timeseries(requests, actions, args.bucketsize)
        cdfdata.to_csv("%s/%s.tsv" % (outputdir, "client_cdf_data"), sep="\t", index=False)
        taildata.to_csv("%s/%s.tsv" % (outputdir, "client_tail_cdf_data"), sep="\t", index=False)
        timeseriesdata.to_csv("%s/%s.tsv" % (outputdir, "timeseries_data"), sep="\t", index=False)

        plot_tail_cdf(taildata, "%s/%s.pdf" % (args.outputdir, "cdf_latency_magnified"))
        plot_regular_cdf(cdfdata, "%s/%s.pdf" % (args.outputdir, "cdf_latency"))
        plot_throughput(timeseriesdata, "%s/%s.pdf" % (args.outputdir, "timeseries_throughput"))
        plot_latency(timeseriesdata, "%s/%s.pdf" % (args.outputdir, "timeseries_latency"))
        plot_batchsize(timeseriesdata, "%s/%s.pdf" % (args.outputdir, "timeseries_batchsize"))
        plot_coldmodels(timeseriesdata, "%s/%s.pdf" % (args.outputdir, "timeseries_coldmodels"))
        plot_coldstarts(timeseriesdata, "%s/%s.pdf" % (args.outputdir, "timeseries_coldstarts"))


if __name__ == '__main__':
    args = parser.parse_args()
    exit(process(args))
