from flask import Flask, render_template, request, jsonify, session, send_file
import secrets
import io
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from datetime import datetime

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

VALID_USERNAME = "Aurora"
VALID_PASSWORD = "123456"

# Process class definition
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

# FCFS Scheduling
def fcfs_scheduling(processes):
    processes_copy = []
    for p in processes:
        processes_copy.append(Process(p.pid, p.name, p.arrival_time, p.burst_time))
    
    processes_copy.sort(key=lambda p: p.arrival_time)
    result = []
    gantt = []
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
        
        gantt.append({
            'pid': p.pid,
            'name': p.name,
            'start': current_time,
            'end': p.completion_time
        })
        
        result.append(p)
        current_time = p.completion_time
    
    return result, gantt

# SJF Scheduling (Non-preemptive)
def sjf_scheduling(processes):
    processes_copy = []
    for p in processes:
        processes_copy.append(Process(p.pid, p.name, p.arrival_time, p.burst_time))
    
    processes_copy.sort(key=lambda p: p.arrival_time)
    result = []
    gantt = []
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
            
            gantt.append({
                'pid': p.pid,
                'name': p.name,
                'start': current_time,
                'end': p.completion_time
            })
            
            result.append(p)
            current_time = p.completion_time
            completed += 1
        else:
            if i < n:
                current_time = processes_copy[i].arrival_time
    
    return result, gantt

# Round Robin Scheduling
def round_robin_scheduling(processes, quantum):
    processes_copy = []
    for p in processes:
        processes_copy.append(Process(p.pid, p.name, p.arrival_time, p.burst_time))
    
    processes_copy.sort(key=lambda p: p.arrival_time)
    result = []
    gantt = []
    ready_queue = []
    current_time = 0
    i = 0
    n = len(processes_copy)
    completed = 0
    remaining_burst = {}
    first_response = {}
    
    for p in processes_copy:
        remaining_burst[p.pid] = p.burst_time
    
    while completed < n:
        while i < n and processes_copy[i].arrival_time <= current_time:
            ready_queue.append(processes_copy[i])
            i += 1
        
        if ready_queue:
            p = ready_queue.pop(0)
            
            if p.pid not in first_response:
                first_response[p.pid] = current_time - p.arrival_time
                p.response_time = first_response[p.pid]
            
            if remaining_burst[p.pid] > quantum:
                gantt.append({
                    'pid': p.pid,
                    'name': p.name,
                    'start': current_time,
                    'end': current_time + quantum
                })
                current_time += quantum
                remaining_burst[p.pid] -= quantum
                ready_queue.append(p)
            else:
                gantt.append({
                    'pid': p.pid,
                    'name': p.name,
                    'start': current_time,
                    'end': current_time + remaining_burst[p.pid]
                })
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
    
    result.sort(key=lambda p: p.pid)
    return result, gantt

# Global storage
processes = []
next_pid = 1

def reset_pid():
    global next_pid
    next_pid = 1

@app.route('/')
def login():
    return render_template('login.html')

from flask import make_response

@app.route('/dashboard')
def dashboard():
    if 'logged_in' in session:
        resp = make_response(render_template('index.html'))
        resp.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        resp.headers['Pragma'] = 'no-cache'
        resp.headers['Expires'] = '0'
        return resp
    return render_template('login.html')

@app.route('/login_user', methods=['POST'])
def login_user():
    global processes
    data = request.get_json()
    if data.get('username') == VALID_USERNAME and data.get('password') == VALID_PASSWORD:
        session['logged_in'] = True
        processes = []
        reset_pid()
        return jsonify({'success': True})
    return jsonify({'success': False})

@app.route('/logout')
def logout():
    global processes
    session.clear()
    processes = []
    reset_pid()
    return jsonify({'success': True})

@app.route('/get_processes')
def get_processes():
    process_list = []
    for p in processes:
        process_list.append({
            'pid': p.pid,
            'name': p.name,
            'arrival': p.arrival_time,
            'burst': p.burst_time
        })
    return jsonify({'processes': process_list})

@app.route('/add_process', methods=['POST'])
def add_process():
    global next_pid, processes
    data = request.get_json()
    p = Process(f"P{next_pid}", data['name'], int(data['arrival']), int(data['burst']))
    processes.append(p)
    next_pid += 1
    return jsonify({'success': True, 'pid': p.pid})

@app.route('/delete_process', methods=['POST'])
def delete_process():
    global processes, next_pid
    pid = request.get_json()['pid']
    processes = [p for p in processes if p.pid != pid]
    if len(processes) == 0:
        reset_pid()
    return jsonify({'success': True})

@app.route('/clear_all', methods=['POST'])
def clear_all():
    global processes, next_pid
    processes = []
    reset_pid()
    return jsonify({'success': True})

@app.route('/simulate_all')
def simulate_all():
    if not processes:
        return jsonify({'error': 'No processes to simulate'})
    
    quantum = int(request.args.get('quantum', 2))
    results = {}
    
    # Run all algorithms
    fcfs_result, fcfs_gantt = fcfs_scheduling(processes)
    sjf_result, sjf_gantt = sjf_scheduling(processes)
    rr_result, rr_gantt = round_robin_scheduling(processes, quantum)
    
    # Process FCFS results
    total_wait = sum(p.waiting_time for p in fcfs_result)
    total_tat = sum(p.turnaround_time for p in fcfs_result)
    max_time = max(p.completion_time for p in fcfs_result)
    results['FCFS'] = {
        'metrics': {
            'avg_waiting': round(total_wait / len(fcfs_result), 2),
            'avg_turnaround': round(total_tat / len(fcfs_result), 2),
            'cpu_usage': 100,
            'throughput': round(len(fcfs_result) / max_time, 3),
            'total_time': max_time
        },
        'processes': [{
            'pid': p.pid, 'name': p.name, 'arrival': p.arrival_time,
            'burst': p.burst_time, 'completion': p.completion_time,
            'turnaround': p.turnaround_time, 'waiting': p.waiting_time,
            'response': p.response_time if p.response_time != -1 else 0
        } for p in fcfs_result],
        'gantt': fcfs_gantt
    }
    
    # Process SJF results
    total_wait = sum(p.waiting_time for p in sjf_result)
    total_tat = sum(p.turnaround_time for p in sjf_result)
    max_time = max(p.completion_time for p in sjf_result)
    results['SJF'] = {
        'metrics': {
            'avg_waiting': round(total_wait / len(sjf_result), 2),
            'avg_turnaround': round(total_tat / len(sjf_result), 2),
            'cpu_usage': 100,
            'throughput': round(len(sjf_result) / max_time, 3),
            'total_time': max_time
        },
        'processes': [{
            'pid': p.pid, 'name': p.name, 'arrival': p.arrival_time,
            'burst': p.burst_time, 'completion': p.completion_time,
            'turnaround': p.turnaround_time, 'waiting': p.waiting_time,
            'response': p.response_time if p.response_time != -1 else 0
        } for p in sjf_result],
        'gantt': sjf_gantt
    }
    
    # Process Round Robin results
    total_wait = sum(p.waiting_time for p in rr_result)
    total_tat = sum(p.turnaround_time for p in rr_result)
    max_time = max(p.completion_time for p in rr_result)
    results['Round Robin'] = {
        'metrics': {
            'avg_waiting': round(total_wait / len(rr_result), 2),
            'avg_turnaround': round(total_tat / len(rr_result), 2),
            'cpu_usage': 100,
            'throughput': round(len(rr_result) / max_time, 3),
            'total_time': max_time
        },
        'processes': [{
            'pid': p.pid, 'name': p.name, 'arrival': p.arrival_time,
            'burst': p.burst_time, 'completion': p.completion_time,
            'turnaround': p.turnaround_time, 'waiting': p.waiting_time,
            'response': p.response_time if p.response_time != -1 else 0
        } for p in rr_result],
        'gantt': rr_gantt
    }
    
    # Find best algorithms
    best_wait = min(results.items(), key=lambda x: x[1]['metrics']['avg_waiting'])
    best_tat = min(results.items(), key=lambda x: x[1]['metrics']['avg_turnaround'])
    
    return jsonify({
        'results': results,
        'best': {
            'waiting': {'algorithm': best_wait[0], 'value': best_wait[1]['metrics']['avg_waiting']},
            'turnaround': {'algorithm': best_tat[0], 'value': best_tat[1]['metrics']['avg_turnaround']}
        }
    })

@app.route('/simulate_single')
def simulate_single():
    if not processes:
        return jsonify({'error': 'No processes to simulate'})
    
    algo = request.args.get('algorithm', 'fcfs')
    quantum = int(request.args.get('quantum', 2))
    
    if algo == 'fcfs':
        result, gantt = fcfs_scheduling(processes)
        name = 'FCFS'
    elif algo == 'sjf':
        result, gantt = sjf_scheduling(processes)
        name = 'SJF'
    else:
        result, gantt = round_robin_scheduling(processes, quantum)
        name = 'Round Robin'
    
    total_wait = sum(p.waiting_time for p in result)
    total_tat = sum(p.turnaround_time for p in result)
    max_time = max(p.completion_time for p in result)
    
    return jsonify({
        'algorithm': name,
        'metrics': {
            'avg_waiting': round(total_wait / len(result), 2),
            'avg_turnaround': round(total_tat / len(result), 2),
            'cpu_usage': 100,
            'throughput': round(len(result) / max_time, 3),
            'total_time': max_time
        },
        'processes': [{
            'pid': p.pid, 'name': p.name, 'arrival': p.arrival_time,
            'burst': p.burst_time, 'completion': p.completion_time,
            'turnaround': p.turnaround_time, 'waiting': p.waiting_time,
            'response': p.response_time if p.response_time != -1 else 0
        } for p in result],
        'gantt': gantt
    })

@app.route('/export_pdf')
def export_pdf():
    if not processes:
        return jsonify({'error': 'No processes to export'})
    
    quantum = int(request.args.get('quantum', 2))
    
    fcfs_result, _ = fcfs_scheduling(processes)
    sjf_result, _ = sjf_scheduling(processes)
    rr_result, _ = round_robin_scheduling(processes, quantum)
    
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(letter))
    styles = getSampleStyleSheet()
    story = []
    
    title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=24, alignment=TA_CENTER, spaceAfter=30)
    story.append(Paragraph("Online Examination System - CPU Scheduler Report", title_style))
    story.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
    story.append(Spacer(1, 20))
    
    story.append(Paragraph("Process List", styles['Heading2']))
    process_data = [['PID', 'Student Name', 'Arrival Time', 'Burst Time']]
    for p in processes:
        process_data.append([p.pid, p.name, str(p.arrival_time), str(p.burst_time)])
    process_table = Table(process_data)
    process_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    story.append(process_table)
    story.append(Spacer(1, 20))
    
    story.append(Paragraph("Comparative Analysis", styles['Heading2']))
    comp_data = [['Algorithm', 'Avg WT (ms)', 'Avg TAT (ms)', 'CPU Util %', 'Throughput', 'Total Time']]
    
    for name, result in [('FCFS', fcfs_result), ('SJF', sjf_result), ('Round Robin', rr_result)]:
        total_wait = sum(p.waiting_time for p in result)
        total_tat = sum(p.turnaround_time for p in result)
        max_time = max(p.completion_time for p in result)
        comp_data.append([
            name,
            str(round(total_wait / len(result), 2)),
            str(round(total_tat / len(result), 2)),
            "100%",
            str(round(len(result) / max_time, 3)),
            str(max_time)
        ])
    
    comp_table = Table(comp_data)
    comp_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
    ]))
    story.append(comp_table)
    story.append(Spacer(1, 20))
    
    story.append(Paragraph("FCFS - Process Details", styles['Heading2']))
    fcfs_data = [['PID', 'Student', 'AT', 'BT', 'CT', 'TAT', 'WT', 'RT']]
    for p in fcfs_result:
        fcfs_data.append([p.pid, p.name, str(p.arrival_time), str(p.burst_time), 
                         str(p.completion_time), str(p.turnaround_time), 
                         str(p.waiting_time), str(p.response_time if p.response_time != -1 else 0)])
    fcfs_table = Table(fcfs_data)
    fcfs_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
    ]))
    story.append(fcfs_table)
    story.append(Spacer(1, 20))
    
    story.append(Paragraph("SJF - Process Details", styles['Heading2']))
    sjf_data = [['PID', 'Student', 'AT', 'BT', 'CT', 'TAT', 'WT', 'RT']]
    for p in sjf_result:
        sjf_data.append([p.pid, p.name, str(p.arrival_time), str(p.burst_time), 
                         str(p.completion_time), str(p.turnaround_time), 
                         str(p.waiting_time), str(p.response_time if p.response_time != -1 else 0)])
    sjf_table = Table(sjf_data)
    sjf_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
    ]))
    story.append(sjf_table)
    story.append(Spacer(1, 20))
    
    story.append(Paragraph("Round Robin - Process Details", styles['Heading2']))
    rr_data = [['PID', 'Student', 'AT', 'BT', 'CT', 'TAT', 'WT', 'RT']]
    for p in rr_result:
        rr_data.append([p.pid, p.name, str(p.arrival_time), str(p.burst_time), 
                        str(p.completion_time), str(p.turnaround_time), 
                        str(p.waiting_time), str(p.response_time if p.response_time != -1 else 0)])
    rr_table = Table(rr_data)
    rr_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
    ]))
    story.append(rr_table)
    
    doc.build(story)
    buffer.seek(0)
    
    return send_file(buffer, download_name=f'cpu_scheduler_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf', as_attachment=True, mimetype='application/pdf')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
