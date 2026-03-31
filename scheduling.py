# scheduling.py
from copy import deepcopy

class Process:
    def __init__(self, pid, name, arrival_time, burst_time):
        self.pid = pid
        self.name = name
        self.arrival_time = arrival_time
        self.burst_time = burst_time
        self.remaining_time = burst_time
        self.completion_time = 0
        self.turnaround_time = 0
        self.waiting_time = 0
        self.response_time = -1
        self.start_time = 0

def fcfs_scheduling(processes):
    """First Come First Serve Scheduling"""
    processes_copy = deepcopy(processes)
    processes_copy.sort(key=lambda p: p.arrival_time)
    result = []
    current_time = 0
    
    for p in processes_copy:
        if current_time < p.arrival_time:
            current_time = p.arrival_time
        
        if p.response_time == -1:
            p.response_time = current_time - p.arrival_time
        
        p.start_time = current_time
        p.completion_time = current_time + p.burst_time
        p.turnaround_time = p.completion_time - p.arrival_time
        p.waiting_time = p.turnaround_time - p.burst_time
        result.append(p)
        current_time = p.completion_time
    
    return result

def sjf_scheduling(processes):
    """Shortest Job First (Non-preemptive) Scheduling"""
    processes_copy = deepcopy(processes)
    processes_copy.sort(key=lambda p: p.arrival_time)
    result = []
    current_time = 0
    ready_queue = []
    i = 0
    n = len(processes_copy)
    completed = 0
    
    while completed < n:
        while i < n and processes_copy[i].arrival_time <= current_time:
            ready_queue.append(processes_copy[i])
            i += 1
        
        if ready_queue:
            ready_queue.sort(key=lambda p: p.burst_time)
            p = ready_queue.pop(0)
            
            if p.response_time == -1:
                p.response_time = current_time - p.arrival_time
            
            p.start_time = current_time
            p.completion_time = current_time + p.burst_time
            p.turnaround_time = p.completion_time - p.arrival_time
            p.waiting_time = p.turnaround_time - p.burst_time
            result.append(p)
            current_time = p.completion_time
            completed += 1
        else:
            if i < n:
                current_time = processes_copy[i].arrival_time
    
    return result

def round_robin_scheduling(processes, quantum):
    """Round Robin Scheduling"""
    processes_copy = deepcopy(processes)
    processes_copy.sort(key=lambda p: p.arrival_time)
    result = []
    ready_queue = []
    current_time = 0
    i = 0
    n = len(processes_copy)
    completed = 0
    remaining_burst = {p.pid: p.burst_time for p in processes_copy}
    
    while completed < n:
        while i < n and processes_copy[i].arrival_time <= current_time:
            ready_queue.append(processes_copy[i])
            i += 1
        
        if ready_queue:
            p = ready_queue.pop(0)
            
            if p.response_time == -1:
                p.response_time = current_time - p.arrival_time
            
            if remaining_burst[p.pid] > quantum:
                current_time += quantum
                remaining_burst[p.pid] -= quantum
                ready_queue.append(p)
            else:
                current_time += remaining_burst[p.pid]
                p.completion_time = current_time
                p.turnaround_time = p.completion_time - p.arrival_time
                p.waiting_time = p.turnaround_time - p.burst_time
                result.append(p)
                completed += 1
                remaining_burst[p.pid] = 0
        else:
            if i < n:
                current_time = processes_copy[i].arrival_time
    
    return result
