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

import warnings
warnings.filterwarnings("ignore")

parser = argparse.ArgumentParser(description='Process clockwork_request_log.tsv and clockwork_action_log.tsv')
parser.add_argument('-i', "--inputdir", metavar="INPUTDIR", type=str, default="/local", help="Path to a directory containing clockwork_request_log.tsv and clockwork_action_log.tsv.  Uses /local by default")
parser.add_argument('-o', "--outputdir", metavar="OUTPUTDIR", type=str, default=".", help="Directory to put the processed output.  Directory will be created if it does not exist.")
parser.add_argument('-l', "--leadin", metavar="LEADIN", type=int, default=600, help="Exclude the first LEADIN seconds of data.  Default 600 (10 minutes).")
parser.add_argument('-d', "--duration", metavar="DURATION", type=int, default=-1, help="Include the first DURATION seconds of data.  Set to -1 to include all data.  Default -1.")
parser.add_argument('-b', "--bucketsize", metavar="BUCKETSIZE", type=int, default=60, help="Interval size for time series data.  Default 60 (1 minute).")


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



def plot_request_latency_cdf(df):

    make_cdf_data(df)

    plt.clf()
    ax = plt.gca()

    for i in range(len(dfs)):
        df = dfs[i]
        slo = slos[i]

        df["latency_ms"] = df.latency / 1000000.0

        df["completion_error"] = 100 * df.latency / df.deadline

        x = df.latency_ms.plot(kind='hist',cumulative=True,label=("%d SLO" % slo), density=True, histtype="step", bins=10000, ax=ax)
        x.patches[i].set_xy(x.patches[i].get_xy()[:-1]) # PLT bug sets last point to 0; delete it

    ax.legend().set_visible(True)
    plt.title("Request completion time CDF (relative to deadline)")
    plt.xlabel("Completion time (as % of deadline)")
    plt.ylabel("CDF")
    plt.xscale("log")
    plt.savefig("%s/%s.pdf" % (outputdir, "client_latency_cdf"))

    num_points = 1000
    num_elements = 10000000000000
    for i in range(len(dfs)):
        num_elements = min(len(df), num_elements)

    quantiles = 1 - 1 / np.logspace(0, np.log10(num_elements), num=num_points)
    ys = np.linspace(0, np.log10(num_elements), num=num_points)


    data = {
        "y": ys, 
        "quantile": quantiles,    
    }

    toplot = []
    for i in range(len(dfs)):
        df = dfs[i]
        series = "SLO-%d" % slos[i]
        df["latency_ms"] = df.latency / 1000000.0
        data[series] = df.latency_ms.quantile(quantiles)
        toplot.append(series)


    taildata = pd.DataFrame(data)

    print(taildata.columns)


    def format_fn(tick_val, tick_pos):
        percentile = (100 - math.pow(10, 2-tick_val))
        return "%s" % str(percentile)

    plt.clf()
    ax = plt.gca()

    ax.yaxis.set_major_formatter(FuncFormatter(format_fn))
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))

    for v in toplot:
        taildata.plot(kind='line',y='y', x=v, title=v, ax=ax)

    plt.title("Request Latency CDF, tail")
    plt.ylabel("Percentile")
    plt.xlabel("Request Latency (ms)")
    plt.xscale("log")
    plt.savefig("%s/%s.pdf" % (outputdir, "client_latency_cdf_tail"))

    taildata.to_csv("%s/%s.tsv" % (outputdir, "client_tail_cdf_data"), sep="\t", index=False)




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
    data["coldstart"] = requests[(requests.result == 0) & (requests.arrival_count == 0)].groupby("bucket").is_coldstart.count()
    data["warmstart"] = requests[(requests.result == 0) & (requests.arrival_count > 0)].groupby("bucket").is_coldstart.count()
    data["coldmodel"] = requests[(requests.result == 0) & (requests.arrival_count == 0)].groupby("bucket").model_id.nunique()
    data["models"] = requests.groupby("bucket").model_id.nunique()
    data["latency_median"] = requests.groupby("bucket").latency.quantile(0.5)
    data["latency_p99"] = requests.groupby("bucket").latency.quantile(0.99)
    data["latency_max"] = requests.groupby("bucket").latency.max()
    data["warmmodel"] = requests[(requests.result == 0) & (requests.arrival_count > 0)].groupby("bucket").model_id.nunique()

    datadf = pd.DataFrame(data)
    datadf = datadf.fillna(0)
    return datadf


def process(args):
    inputdir = args.inputdir
    outputdir = args.outputdir

    requestfile = "%s/clockwork_request_log.tsv" % (inputdir,)
    actionsfile = "%s/clockwork_action_log.tsv" % (inputdir,)
    requests = load_log(requestfile, args.leadin, args.duration)
    actions = load_log(actionsfile, args.leadin, args.duration)
    cdfdata = make_regular_cdf(actions, requests)
    taildata = make_tail_cdf(actions, requests)
    timeseriesdata = make_timeseries(requests, actions, args.bucketsize)
    cdfdata.to_csv("%s/%s.tsv" % (outputdir, "client_cdf_data"), sep="\t", index=False)
    taildata.to_csv("%s/%s.tsv" % (outputdir, "client_tail_cdf_data"), sep="\t", index=False)
    timeseriesdata.to_csv("%s/%s.tsv" % (outputdir, "timeseries_data"), sep="\t", index=False)



if __name__ == '__main__':
    args = parser.parse_args()
    exit(process(args))