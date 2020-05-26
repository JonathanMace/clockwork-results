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

# Data is on volta03

inputdir = "."
#inputdir = "/local/"
outputdir = "."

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




def load_request_log(filename, leadin=10, leadout=1):
    df = pd.read_csv(filename, sep="\t", header=0)
    df = df.dropna()


    leadin_ns = 60 * leadin * 1000000000
    leadout_ns = 60 * leadout * 1000000000

    t_min = df.t.min() + leadin_ns
    t_max = df.t.max() - leadout_ns
    df = df[(df.t >= t_min) & (df.t <= t_max)]

    print("Results: %f to %f" % (t_min / 1000000000, t_max / 1000000000))

    return df



def make_timeseries(requests, actions, buckets=1000):
    t_min = max(requests.t.min(), actions.t.min())
    t_max = min(requests.t.max(), actions.t.max())
    bucketsize = (t_max - t_min) / buckets
    actions["bucket"] = ((actions.t - t_min) / bucketsize).astype("int64")
    actions["batch_size_sum"] = actions.batch_size * actions.batch_size
    requests["bucket"] = ((requests.t - t_min) / bucketsize).astype("int64")
    data = {
    "bucket": requests.bucket.unique()
    }
    data["t"] = data["bucket"] * bucketsize
    data["throughput"] = requests[(requests.result == 0) & (requests.deadline_met == True)].groupby("bucket").t.count() / (bucketsize / 1000000000)
    data["batchsize"] = actions[(actions.action_type == 2)].groupby("bucket").batch_size_sum.sum() / actions[(actions.action_type == 2)].groupby("bucket").batch_size.sum()
    data["coldstart"] = requests[requests.arrival_count == 0].groupby("bucket").is_coldstart.count()
    data["coldmodel"] = requests[requests.arrival_count == 0].groupby("bucket").model_id.nunique()
    datadf = pd.DataFrame(data)
    datadf = datadf.fillna(0)
    return datadf


def process():

    requestfile = "%s/clockwork_request_log.tsv" % (inputdir,)
    actionsfile = "%s/clockwork_action_log.tsv" % (inputdir,)
    requests = load_request_log(requestfile)
    actions = load_request_log(actionsfile)
    #cdfdata = make_regular_cdf(actions, requests)
    #taildata = make_tail_cdf(actions, requests)
    timeseriesdata = make_timeseries(requests, actions)
    #cdfdata.to_csv("%s/%s.tsv" % (outputdir, "client_cdf_data"), sep="\t", index=False)
    #taildata.to_csv("%s/%s.tsv" % (outputdir, "client_tail_cdf_data"), sep="\t", index=False)
    timeseriesdata.to_csv("%s/%s.tsv" % (outputdir, "timeseries_data"), sep="\t", index=False)



if __name__ == '__main__':
    process()