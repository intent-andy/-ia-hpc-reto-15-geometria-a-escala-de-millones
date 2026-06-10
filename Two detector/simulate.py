import os
import subprocess
import time
import csv
import argparse
import numpy as np

from geometry import (
    DetectorPlane,
    MuNRA,
)


parser = argparse.ArgumentParser()

parser.add_argument(
    "--n",
    type=int,
    default=10000,
)

parser.add_argument(
    "--seed",
    type=int,
    default=1000,
)

parser.add_argument(
    "--detector-angle",
    type=float,
    default=90.0,
)

parser.add_argument(
    "--save-events",
    action="store_true",
)

parser.add_argument(
    "--output-dir",
    type=str,
    default="results",
)

parser.add_argument(
    "--tag",
    type=str,
    default="",
)

args = parser.parse_args()

DETECTOR_DISTANCE = 52.0

GEN_X_MIN = -100.0
GEN_X_MAX = 100.0

GEN_Y_MIN = -100.0
GEN_Y_MAX = 100.0

GEN_AREA = (
    (GEN_X_MAX - GEN_X_MIN)
    *
    (GEN_Y_MAX - GEN_Y_MIN)
)

alpha = np.radians(
    args.detector_angle
)

dx_detector = (
    -DETECTOR_DISTANCE
    * np.cos(alpha)
)

dz_detector = (
    DETECTOR_DISTANCE
    * np.sin(alpha)
)

job_id = os.getenv(
    "SLURM_JOB_ID",
    "local"
)

cpus = os.getenv(
    "SLURM_CPUS_PER_TASK",
    "1"
)

node = os.getenv(
    "SLURMD_NODENAME",
    "local"
)

try:
    commit_hash = (
        subprocess.check_output(
            [
                "git",
                "rev-parse",
                "--short",
                "HEAD",
            ], 
		stderr=subprocess.DEVNULL,
        )
        .decode()
        .strip()
    )
except Exception:
    commit_hash = "unknown"


np.random.seed(args.seed)


detector = MuNRA(
    top=DetectorPlane(
        lx=50,
        ly=50,
	x=0.0,
        z=0.0,
	thickness=10,
    ),

    bottom=DetectorPlane(
        lx=50,
        ly=50,
	x=dx_detector,
        z=-dz_detector,
	thickness=10,
    ),
)


def sample_theta():

    while True:

        theta = np.random.uniform(
            0,
            np.pi/2,
        )

        y = np.random.uniform(
            0,
            1,
        )

        if y < np.cos(theta)**2:
            return theta

def sample_phi():

    return np.random.uniform(
        0,
        2*np.pi,
    )

def simulate_event():

    x0 = np.random.uniform(
        GEN_X_MIN,
        GEN_X_MAX,
    )

    y0 = np.random.uniform(
        GEN_Y_MIN,
        GEN_Y_MAX,
    )

    theta = sample_theta()
    phi = sample_phi()

    event = detector.intersects(
        x0,
        y0,
        theta,
        phi,
    )

    if event is None:
        return None

    return event

start_timestamp = time.time()

t0 = time.time()
cpu0 = time.process_time()

N_coinc = 0
N_top_only = 0
N_bottom_only = 0
N_miss = 0

if args.save_events:
    events = []

for _ in range(args.n):

    event = simulate_event()

    if event is None:

        N_miss += 1

        continue

    if args.save_events:
        events.append(event)    

    if event["event_type"] == "coinc":

        N_coinc += 1

    elif event["event_type"] == "top_only":

        N_top_only += 1

    else:

        N_bottom_only += 1

t1 = time.time()
cpu1 = time.process_time()

acceptance = N_coinc / args.n

end_timestamp = time.time()

runtime = t1 - t0

cpu_time = cpu1 - cpu0

muons_per_second = (
    args.n / runtime
)

print("seed:", args.seed)
print("N:", args.n)
print("N_coinc:", N_coinc)
print("N_top_only:", N_top_only)
print("N_bottom_only:", N_bottom_only)
print("N_miss:", N_miss)
print("acceptance:", acceptance)
print("runtime:", runtime)
print("muons_per_second:",muons_per_second)
print("job_id:", job_id)
print("cpus:", cpus)
print("node:", node)
print("commit:", commit_hash)

os.makedirs(
    args.output_dir,
    exist_ok=True,
)

angle_tag = (
    f"{int(args.detector_angle):03d}"
)

angle_dir = (
    f"{args.output_dir}/{args.tag}/angle_{angle_tag}"
)

os.makedirs(
    f"{angle_dir}/summary",
    exist_ok=True,
) 

with open(
    f"{angle_dir}/summary/summary_seed_{args.seed}.csv","w",
    newline=""
) as f:

    writer = csv.writer(f)

    writer.writerow([
        "seed",
        "detector_angle",
        "detector_distance",
        "generation_area_cm2",
        "dx_detector",
        "dz_detector",
        "N_total",
        "N_coinc",
        "N_top_only",
        "N_bottom_only",
        "N_miss",
        "acceptance",
        "cpu_time",
        "runtime",
        "start_timestamp",
        "end_timestamp",
        "muons_per_second",
        "job_id",
        "cpus",
        "node",
        "commit_hash",
    ])

    writer.writerow([
        args.seed,
        args.detector_angle,
        DETECTOR_DISTANCE,
        GEN_AREA,
        dx_detector,
        dz_detector,
        args.n,
        N_coinc,
        N_top_only,
        N_bottom_only,
        N_miss,
        acceptance,
        cpu_time,
        runtime,
        start_timestamp,
        end_timestamp,
        muons_per_second,
        job_id,
        cpus,
        node,
        commit_hash,
    ])
