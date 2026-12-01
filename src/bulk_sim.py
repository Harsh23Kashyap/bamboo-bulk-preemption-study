"""Bamboo simulator with an optional bulk-preemption model.

Imports the released simulator (MIT, Copyright (c) 2022 UCLASystem,
https://github.com/uclasystem/bamboo commit 80809293) from the shared cache.
With bulk_size == 1 the released method runs unchanged.
"""
import datetime
import heapq
import logging
import os
import sys

BAMBOO_COMMIT = "80809293289419d40a870b4a9ccb8df0082ce3fb"
SIMULATOR_SHA256 = "0e0b1fdcf91eeb13224a395854856eb8982ac459b1dbba825aac2715a3c2c17d"
BAMBOO_DIR = os.environ.get(
    "BAMBOO_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "cache", "repos", "bamboo"),
)
if BAMBOO_DIR not in sys.path:
    sys.path.insert(0, os.path.abspath(BAMBOO_DIR))

from project_pactum.simulation.simulator import Simulator  # noqa: E402

logging.getLogger("project_pactum.simulation.simulator").setLevel(logging.WARNING)


class BulkSimulator(Simulator):
    def __init__(self, *args, bulk_size=1, **kwargs):
        super().__init__(*args, **kwargs)
        self.bulk_size = bulk_size
        self.bulk_events = 0
        self.bulk_deltas = set()
        self.fatal_at_bulk = 0

    def simulate_fatal_failure(self, delta, name):
        if delta in self.bulk_deltas:
            self.fatal_at_bulk += 1
        return super().simulate_fatal_failure(delta, name)

    def generate_spot_instance_events(self, start, delta):
        if self.bulk_size == 1:
            return super().generate_spot_instance_events(start, delta)
        # Released method, except running nodes share one removal draw and time per group of bulk_size.
        current_delta = delta * self.millisecond
        self.create_spot_instance_generate_event(current_delta + self.hour)
        current_instances = {name: current_delta for name in self.spot_instances}
        current_time = start + current_delta

        names = list(current_instances)
        self.r.shuffle(names)
        removed_instances = []
        for i in range(0, len(names), self.bulk_size):
            group = names[i:i + self.bulk_size]
            d = self.generate_spot_instance_removal_delta(current_time, current_delta)
            if d is None:
                continue
            if len(group) > 1:
                self.bulk_events += 1
                self.bulk_deltas.add(d // self.millisecond)
            removed_instances.extend((d, name) for name in group)
        heapq.heapify(removed_instances)

        possible_added_deltas = []
        requested_capacity = self.spot_instance_desired_capacity - len(current_instances) + len(removed_instances)
        for _ in range(requested_capacity):
            d = self.generate_spot_instance_addition_delta(current_time, current_delta)
            if d is not None:
                possible_added_deltas.append(d)
        heapq.heapify(possible_added_deltas)

        while removed_instances or possible_added_deltas:
            if removed_instances and (not possible_added_deltas or removed_instances[0][0] < possible_added_deltas[0]):
                d, name = heapq.heappop(removed_instances)
                self.create_spot_instance_remove_event(d, name)
                del current_instances[name]
            else:
                d = heapq.heappop(possible_added_deltas)
                if len(current_instances) == self.spot_instance_desired_capacity:
                    continue
                event = self.create_spot_instance_add_event(d)
                name = event.data["name"]
                current_instances[name] = d
                # Nodes added inside the hour keep the released independent draw.
                rd = self.generate_spot_instance_removal_delta(current_time, current_delta)
                if rd is None or rd < current_instances[name]:
                    continue
                heapq.heappush(removed_instances, (rd, name))


def run_one(args):
    rate, seed, bulk_size = args
    sim = BulkSimulator(seed=seed, start_hour=0, generate_addition_probabilities=True,
                        removal_probability=rate, bulk_size=bulk_size)
    res = sim.simulate()
    return {
        "rate": rate, "seed": seed, "bulk_size": bulk_size,
        "preemptions": res.num_preemptions, "interval_hr": res.preemption_mean,
        "life_hr": res.lifetime_mean, "fatal_failures": res.num_fatal_failures,
        "nodes": res.average_instances, "throughput": res.average_performance,
        "cost_per_hr": res.average_cost, "value": res.average_value,
        "steps": res.num_steps_complete, "bulk_events": sim.bulk_events,
        "fatal_at_bulk": sim.fatal_at_bulk,
    }
