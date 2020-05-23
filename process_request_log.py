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


parser = argparse.ArgumentParser(description='Process a request log file')
parser.add_argument('-i', "--inputfile", metavar="INPUTFILE", type=str, default="/local/clockwork_request_log.tsv", help="Path to a clockwork_request_log.tsv file.  Uses /local/clockwork_request_log.tsv by default.")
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

def plot_request_timeseries(args, df):

    df["success"] = (df.result == 0) & (df.deadline_met == 1)
    df["failed"] = (df.result != 0) | (df.deadline_met != 1)
    df["deadline_missed"] = (df.result == 0) & (df.deadline_met == 0)
    df["timed_out"] = (df.result == 4) | (df.result == 7) | (df.result == 8)
    df["errors"] = (df.result != 0) & (df.timed_out == False)

    bucketsize = df.bucketsize.mean() # should all be the same

    grouped = df.groupby("bucket")
    ts = grouped.count()[[]]

    ts["success"] = 1000000000 * grouped.success.sum() / bucketsize
    ts["failed"] = 1000000000 * grouped.failed.sum() / bucketsize
    ts["missed"] = 1000000000 * grouped.deadline_missed.sum() / bucketsize
    ts["timeouts"] = 1000000000 * grouped.timed_out.sum() / bucketsize
    ts["errors"] = 1000000000 * grouped.errors.sum() / bucketsize

    plt.clf()
    ax = plt.gca()
    ts.plot(kind='line',y='success',ax=ax, label="Completed Requests")
    ts.plot(kind='line',y='failed',ax=ax, label="All Failed Requests")
    ts.plot(kind='line',y='missed',ax=ax, label="Fail: SLO violation")
    ts.plot(kind='line',y='timeouts',ax=ax, label="Fail: Timeout")
    ts.plot(kind='line',y='errors',ax=ax, label="Fail: Internal Error")
    plt.title("Client Requests")
    plt.xlabel("Time (minutes)")
    plt.ylabel("Throughput (r/s)")
    plt.savefig("%s/%s.pdf" % (args.outputdir, "client_throughput"))

def plot_latency_timeseries(args, df):
    pass

    # df["category"] = "error"
    # df.loc[(df.result == 0) & (df.deadline_met == 1), "category"] = "success"
    # df.loc[(df.result == 4) | (df.result == 7) | (df.result == 8), "category"] = "timeout"
    # df.loc[(df.result == 0) & (df.deadline_met == 0), "category"] = "deadline_miss"


    # bucketsize = df.bucketsize.mean() # should all be the same

    # grouped = df.groupby(["bucket", "category"])
    # preexec = percentiles(grouped, grouped.pre_exec)
    # preoutput = percentiles(grouped, grouped.worker_pre_output)
    # preresult = percentiles(grouped, grouped.worker_pre_completion)

    # ts["success"] = 1000000000 * grouped.success.sum() / bucketsize
    # ts["failed"] = 1000000000 * grouped.failed.sum() / bucketsize
    # ts["missed"] = 1000000000 * grouped.deadline_missed.sum() / bucketsize
    # ts["timeouts"] = 1000000000 * grouped.timed_out.sum() / bucketsize
    # ts["errors"] = 1000000000 * grouped.errors.sum() / bucketsize

    # plt.clf()
    # ax = plt.gca()
    # ts.plot(kind='line',y='success',ax=ax, label="Completed Requests")
    # ts.plot(kind='line',y='failed',ax=ax, label="All Failed Requests")
    # ts.plot(kind='line',y='missed',ax=ax, label="Fail: SLO violation")
    # ts.plot(kind='line',y='timeouts',ax=ax, label="Fail: Timeout")
    # ts.plot(kind='line',y='errors',ax=ax, label="Fail: Internal Error")
    # plt.title("Client Requests")
    # plt.xlabel("Time (minutes)")
    # plt.ylabel("Throughput (r/s)")
    # plt.savefig("%s/%s.pdf" % (args.outputdir, "client_latency"))



def plot_request_latency_cdf(args, df):
    pass




def process(args):
    outputdir = args.outputdir

    # Read raw data
    print("Loading %s" % args.inputfile)
    df = pd.read_csv(args.inputfile, sep="\t", header=0)
    print("Loaded %d rows" % (len(df)))

    # Drop NaN values which come from incomplete final row output
    df = df.dropna() 

    # Add a bucket column per second and minute
    df["t_sec"] = ((df.t - min(df.t)) / 1000000000).astype("int64")
    df["t_min"] = ((df.t - min(df.t)) / 60000000000).astype("int64")

    total_duration = df.t.max() - df.t.min()
    num_buckets = 100
    bucket_size = total_duration / num_buckets

    # Bucket scales to minutes
    df["bucket"] = (((df.t - df.t.min()) / bucket_size).astype("int64") * bucket_size) / 60000000000
    df["bucketsize"] = bucket_size

    print("Plotting")

    plot_request_timeseries(args, df)
    plot_request_latency_cdf(args, df)
    plot_latency_timeseries(args, df)




if __name__ == '__main__':
    args = parser.parse_args()
    exit(process(args))